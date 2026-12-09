#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sqlite_store.py — v7.33 · BACKEND SQLite PARA EL BOT DE MENSAJERÍA
══════════════════════════════════════════════════════════════════════
MEJORA DE ROBUSTEZ pedida por el propietario: con mucha población los
archivos .json se corrompían (escrituras concurrentes, procesos cortados
a mitad de dump). Ahora TODA la persistencia pasa por SQLite:

  · Una única base de datos: data/botdata.db
      tabla docs(universo INTEGER, archivo TEXT, contenido TEXT,
                 actualizado TEXT, PRIMARY KEY(universo, archivo))
      universo = 0  →  archivos GLOBALES (usuarios_global.json, etc.)
      universo = N  →  archivos del universo_N
  · Modo WAL + synchronous=NORMAL + busy_timeout: lecturas y escrituras
    concurrentes sin corromper nada.
  · Escrituras ATÓMICAS por transacción (nunca un archivo a medias).
  · Los .json antiguos se IMPORTAN automáticamente la primera vez que se
    leen; el original queda archivado en json_original/ como respaldo
    inmutable (no se borra nunca).
  · API 100% compatible: load_json / save_json con las mismas firmas que
    database.py usaba con JSON — los 82 módulos no cambian una línea.
  · Utilidades: verificar_integridad(), exportar_todo_json(),
    estadisticas(), backup_seguro().
"""
import os
import re
import json
import shutil
import sqlite3
import threading
import logging
from datetime import datetime, timezone
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Rutas ──────────────────────────────────────────────────────────────
try:
    from config import DATA_DIR, UNIVERSOS_DIR
except Exception:                                    # arranque mínimo
    DATA_DIR = os.environ.get("BOT_DATA_DIR", "data")
    UNIVERSOS_DIR = os.path.join(DATA_DIR, "universos")

DB_PATH = os.environ.get("BOT_SQLITE_DB", os.path.join(DATA_DIR, "botdata.db"))
CARPETA_ORIGINALES = os.path.join(DATA_DIR, "json_original")   # respaldo inmutable

# ── Validación de nombre de archivo (seguridad: nada de rutas) ────────
_RE_ARCHIVO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{0,120}$")

# ── Conexión por hilo (SQLite y los hilos de Telegram) ────────────────
_local = threading.local()
_escritura = threading.RLock()          # serializa escrituras lógicas
_SET_WEB = None


def _con() -> sqlite3.Connection:
    """Conexión sqlite del hilo actual (con PRAGMAs robustos)."""
    con = getattr(_local, "con", None)
    if con is None:
        os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
        con = sqlite3.connect(DB_PATH, timeout=15.0, check_same_thread=False)
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA synchronous=NORMAL")
        con.execute("PRAGMA busy_timeout=15000")
        con.execute("PRAGMA foreign_keys=ON")
        _local.con = con
    return con


def _crear_tablas(con: sqlite3.Connection) -> None:
    con.execute("""
        CREATE TABLE IF NOT EXISTS docs (
            universo    INTEGER NOT NULL,
            archivo     TEXT    NOT NULL,
            contenido   TEXT    NOT NULL,
            actualizado TEXT    NOT NULL,
            PRIMARY KEY (universo, archivo)
        )""")
    con.execute("""
        CREATE TABLE IF NOT EXISTS kv_seguridad (
            clave  TEXT PRIMARY KEY,
            valor  TEXT NOT NULL,
            actualizado TEXT NOT NULL
        )""")
    con.execute("""
        CREATE TABLE IF NOT EXISTS rate_limit (
            usuario  INTEGER NOT NULL,
            bucket   TEXT    NOT NULL,
            ventana  INTEGER NOT NULL,
            hits     INTEGER NOT NULL,
            PRIMARY KEY (usuario, bucket, ventana)
        )""")
    con.execute("""
        CREATE TABLE IF NOT EXISTS auditoria (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha      TEXT    NOT NULL,
            usuario    INTEGER,
            evento     TEXT    NOT NULL,
            detalle    TEXT
        )""")
    con.commit()


def _asegurar_esquema() -> None:
    con = _con()
    _crear_tablas(con)
    global _SET_WEB
    if _SET_WEB is None:
        _SET_WEB = True


_asegurar_esquema()


# ── Utilidades internas ───────────────────────────────────────────────
def _validar_nombre(filename: str) -> str:
    """Solo el basename y solo caracteres seguros (anti path-traversal)."""
    clean = os.path.basename(str(filename or ""))
    if not _RE_ARCHIVO.match(clean):
        raise ValueError(f"Nombre de archivo de datos no válido: {filename!r}")
    return clean


def _universo_seguro(universo_id, filename: str = None) -> int:
    """universo_id → entero 0..99999 (0 = global). Nunca explota.
    Los archivos GLOBALES (usuarios_global.json, sesiones.json, etc.) SIEMPRE
    van al universo 0, se pase el universo que se pase — igual que en el
    sistema JSON original (database.is_global_file)."""
    if filename is not None:
        try:
            from database import is_global_file
            if is_global_file(filename):
                return 0
        except Exception:
            pass
    if universo_id is None:
        from database import get_current_universo      # import tardío (evita ciclo)
        universo_id = get_current_universo()
    try:
        uid = int(universo_id)
    except (TypeError, ValueError):
        uid = 1
    return max(0, min(uid, 99999))


def _ruta_json_universo(universo: int, archivo: str) -> str:
    """Ruta del .json ORIGINAL en disco (para importar/migrar)."""
    if universo == 0:
        return os.path.join(DATA_DIR, archivo)
    return os.path.join(UNIVERSOS_DIR, f"universo_{universo}", "data", archivo)


def _importar_json_si_existe(universo: int, archivo: str) -> Optional[Any]:
    """
    Migra un .json clásico a SQLite la primera vez que se pide.
    El original se ARCHIVA en data/json_original/ (nunca se borra).
    """
    ruta = _ruta_json_universo(universo, archivo)
    if not os.path.exists(ruta):
        return None
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except Exception as e:
        # JSON corrupto: archivar y seguir con el default (no tumba al bot)
        logger.error(f"❌ JSON corrupto al importar {ruta}: {e}")
        try:
            os.makedirs(CARPETA_ORIGINALES, exist_ok=True)
            destino = os.path.join(CARPETA_ORIGINALES, f"{archivo}.corrupto.{int(datetime.now().timestamp())}")
            shutil.copy(ruta, destino)
            logger.warning(f"📁 JSON corrupto archivado: {destino}")
        except Exception:
            pass
        return None
    _guardar_doc(universo, archivo, datos, comentario="import json")
    try:
        os.makedirs(CARPETA_ORIGINALES, exist_ok=True)
        nombre_unico = archivo
        destino = os.path.join(CARPETA_ORIGINALES, nombre_unico)
        n = 0
        while os.path.exists(destino):
            n += 1
            destino = os.path.join(CARPETA_ORIGINALES, f"{os.path.splitext(archivo)[0]}.{n}{os.path.splitext(archivo)[1]}")
        shutil.copy(ruta, destino)
        logger.info(f"📥 Migrado {archivo} (universo {universo}) → SQLite · original en {destino}")
    except Exception as e:
        logger.warning(f"⚠️ No se pudo archivar el original de {archivo}: {e}")
    return datos


def _guardar_doc(universo: int, archivo: str, datos: Any, comentario: str = "") -> bool:
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _escritura:
        con = _con()
        con.execute(
            "INSERT INTO docs (universo, archivo, contenido, actualizado) VALUES (?,?,?,?) "
            "ON CONFLICT(universo, archivo) DO UPDATE SET contenido=excluded.contenido, actualizado=excluded.actualizado",
            (universo, archivo, texto, ahora),
        )
        con.commit()
    return True


# ── API COMPATIBLE (las usan los 82 módulos vía database.py) ──────────
def load_json(filename: str, default: Any = None, universo_id: int = None) -> Any:
    """
    Carga un documento (antes un .json) desde SQLite.
    Soporta multi-universo y archivos globales EXACTAMENTE como database.py.
    Si el documento no existe pero sí existe su .json antiguo, lo importa.
    """
    if default is None:
        default = {}
    try:
        archivo = _validar_nombre(filename)
        universo = _universo_seguro(universo_id, archivo)
        fila = _con().execute(
            "SELECT contenido FROM docs WHERE universo=? AND archivo=?", (universo, archivo)
        ).fetchone()
        if fila is not None:
            try:
                return json.loads(fila[0])
            except Exception as e:
                logger.error(f"❌ Contenido corrupto en SQLite ({universo}/{archivo}): {e}")
                return default
        datos = _importar_json_si_existe(universo, archivo)
        if datos is not None:
            return datos
        return default
    except ValueError as e:
        logger.error(f"🚫 {e}")
        return {} if default == {} else default
    except Exception as e:
        logger.error(f"❌ load_json({filename}) falló: {e}")
        return default


def save_json(filename: str, data: Any, universo_id: int = None) -> bool:
    """Guarda un documento (antes un .json) en SQLite de forma atómica."""
    try:
        archivo = _validar_nombre(filename)
        universo = _universo_seguro(universo_id, archivo)
        return _guardar_doc(universo, archivo, data)
    except (ValueError, TypeError) as e:
        logger.error(f"🚫 save_json({filename!r}): {e}")
        return False
    except Exception as e:
        logger.error(f"❌ save_json({filename}) falló: {e}")
        return False


def borrar_doc(filename: str, universo_id: int = None) -> bool:
    """Elimina un documento de la base (equivalente a borrar el .json)."""
    try:
        archivo = _validar_nombre(filename)
        universo = _universo_seguro(universo_id, archivo)
        with _escritura:
            _con().execute("DELETE FROM docs WHERE universo=? AND archivo=?", (universo, archivo))
            _con().commit()
        return True
    except Exception as e:
        logger.error(f"❌ borrar_doc({filename}): {e}")
        return False


def existe_doc(filename: str, universo_id: int = None) -> bool:
    try:
        archivo = _validar_nombre(filename)
        universo = _universo_seguro(universo_id, archivo)
        return _con().execute(
            "SELECT 1 FROM docs WHERE universo=? AND archivo=?", (universo, archivo)
        ).fetchone() is not None
    except Exception:
        return False


# ── Mantenimiento / respaldo ──────────────────────────────────────────
def verificar_integridad() -> dict:
    """Chequeo rápido de la base: filas, JSON válido y Quick check SQLite."""
    con = _con()
    total, mal = 0, 0
    for universo, archivo, contenido in con.execute("SELECT universo, archivo, contenido FROM docs"):
        total += 1
        try:
            json.loads(contenido)
        except Exception:
            mal += 1
    try:
        resultado = con.execute("PRAGMA quick_check").fetchone()[0]
    except Exception:
        resultado = "error"
    return {"documentos": total, "corruptos": mal, "sqlite_quick_check": resultado}


def exportar_todo_json(destino: str = None) -> int:
    """Exporta TODO (global + universos) a árboles .json legibles (para backup)."""
    if destino is None:
        destino = os.path.join(DATA_DIR, f"export_json_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    n = 0
    for universo, archivo, contenido in _con().execute("SELECT universo, archivo, contenido FROM docs"):
        base = destino if universo == 0 else os.path.join(destino, f"universo_{universo}")
        os.makedirs(base, exist_ok=True)
        with open(os.path.join(base, archivo), "w", encoding="utf-8") as f:
            f.write(json.dumps(json.loads(contenido), indent=2, ensure_ascii=False))
        n += 1
    logger.info(f"📤 Exportados {n} documentos a {destino}")
    return n


def backup_seguro(destino: str = None) -> str:
    """Copia física segura de la DB (backup API de SQLite, sin cerrar el bot)."""
    if destino is None:
        destino = os.path.join(DATA_DIR, f"botdata_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
    with _escritura:
        origen = _con()
        dst = sqlite3.connect(destino)
        with dst:
            origen.backup(dst)
        dst.close()
    logger.info(f"💾 Backup físico de la DB: {destino}")
    return destino


def estadisticas() -> dict:
    """Resumen por universo (para /panel de administración)."""
    filas = _con().execute(
        "SELECT universo, COUNT(*), SUM(LENGTH(contenido)) FROM docs GROUP BY universo ORDER BY universo"
    ).fetchall()
    return {f"universo_{u}" if u else "global": {"docs": c, "bytes": (b or 0)} for u, c, b in filas}


def auditoria(usuario: Optional[int], evento: str, detalle: str = "") -> None:
    """Registro de eventos sensibles (login, admin, banco…) dentro de la DB."""
    try:
        with _escritura:
            _con().execute(
                "INSERT INTO auditoria (fecha, usuario, evento, detalle) VALUES (?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(timespec="seconds"), usuario, evento, detalle[:500]),
            )
            _con().commit()
    except Exception as e:
        logger.debug(f"auditoria: {e}")


__all__ = [
    "load_json", "save_json", "borrar_doc", "existe_doc",
    "verificar_integridad", "exportar_todo_json", "backup_seguro",
    "estadisticas", "auditoria", "DB_PATH",
]
