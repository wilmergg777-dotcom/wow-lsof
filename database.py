# database.py
# -*- coding: utf-8 -*-
import os
import json
import threading
import logging
from typing import Optional, Any

from config import DATA_DIR, UNIVERSOS_DIR

# ═════════════════════════════════════════════════════════════════════
# v7.33 — PERSISTENCIA EN SQLITE (anti-corrupción con mucha población)
#   load_json / save_json AHORA delegan en sqlite_store.py (data/botdata.db,
#   modo WAL, escrituras atómicas). La API y la semántica multi-universo
#   son IDÉNTICAS: los 82 módulos siguen llamando load_json/save_json.
#   Los .json antiguos se importan solos al primer acceso y quedan
#   archivados en data/json_original/ como respaldo inmutable.
# ═════════════════════════════════════════════════════════════════════
import sqlite_store

# Control de migración: si se pone BOT_BACKEND_JSON=1 se vuelve al modo
# JSON clásico (útil para diagnóstico; por defecto SIEMPRE SQLite).
_USAR_SQLITE = os.environ.get("BOT_BACKEND_JSON", "0") != "1"

# Configurar logger
logger = logging.getLogger(__name__)

# Contexto de universo por hilo
_thread_local = threading.local()

def set_current_universo(universo_id: int):
    """
    Establece el universo activo para el hilo actual.
    Solo acepta enteros o None. Si se pasa un valor no numérico, se ignora.
    """
    if universo_id is not None:
        try:
            universo_id = int(universo_id)
        except (ValueError, TypeError):
            logger.error(f"❌ set_current_universo: '{universo_id}' no es un entero válido. Ignorando.")
            return
    _thread_local.universo_id = universo_id

def get_current_universo() -> int:
    """
    Obtiene el universo activo del hilo actual.
    Si no se ha establecido, retorna 1 (universo por defecto).
    Si el valor almacenado no es un entero válido, lo limpia y retorna 1.
    NUNCA retorna None ni una cadena.
    """
    universo_id = getattr(_thread_local, 'universo_id', None)
    if universo_id is None:
        return 1  # Universo por defecto
    
    # Intentar convertir a entero para asegurar tipo
    try:
        return int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ get_current_universo: valor corrupto '{universo_id}'. Limpiando y usando 1.")
        # Limpiar el valor corrupto
        if hasattr(_thread_local, 'universo_id'):
            delattr(_thread_local, 'universo_id')
        return 1

def clear_current_universo():
    """Limpia el universo activo"""
    if hasattr(_thread_local, 'universo_id'):
        delattr(_thread_local, 'universo_id')

def get_universo_path(universo_id: int = None) -> str:
    """Obtiene la ruta de la carpeta data del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    # Asegurar que sea entero
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ get_universo_path: universo_id no válido '{universo_id}', usando 1")
        universo_id = 1
    
    if universo_id:
        return os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    return DATA_DIR

def is_global_file(filename: str) -> bool:
    """
    Verifica si un archivo es GLOBAL (compartido entre todos los universos)
    
    Archivos GLOBALES (NO dependen del universo):
    - usuarios_global.json    → Datos de cuenta de usuarios (login, password)
    - sesiones.json           → Sesiones activas
    - authorized_users.json   → Usuarios autorizados (sistema legacy)
    - admins_globales.json    → Administradores globales
    - config_global.json      → Configuracion global del bot
    - config.json             → Configuracion legacy
    - admin.json              → Datos de admin legacy
    - noticias_global.json    → 📢 NOTICIAS GLOBALES
    - reportes_bugs.json      → 🐞 REPORTES DE BUGS GLOBALES
    
    Archivos POR UNIVERSO (NO son globales):
    - usuarios.json           → Usuarios del universo
    - recursos.json           → Recursos del universo
    - minas.json              → Niveles de minas del universo
    - edificios_usuario.json  → Edificios del universo
    - flota_usuario.json      → Flota del universo
    - defensa_usuario.json    → Defensas del universo
    - colas_edificios.json    → Colas de construccion del universo
    - colas_flota.json        → Colas de flota del universo
    - colas_defensa.json      → Colas de defensa del universo
    - investigaciones.json    → Investigaciones del universo
    - oficiales.json          → 👑 OFICIALES (por universo)
    - estadisticas.json       → 📊 ESTADISTICAS (por universo)
    - galaxia.json            → 🌌 GALAXIA (por universo)
    - campos.json             → 🪐 CAMPOS (por universo)
    """
    global_files = [
        "usuarios_global.json",
        "sesiones.json",
        "authorized_users.json",
        "admins_globales.json",
        "config_global.json",
        "config.json",
        "admin.json",
        "noticias_global.json",
        "reportes_bugs.json",  # <-- AÑADIDO para que sea global
    ]
    
    clean_filename = os.path.basename(filename)
    return clean_filename in global_files

def load_json(filename: str, default: Any = None, universo_id: int = None) -> Any:
    """
    Carga un archivo (SQLite desde v7.33; JSON solo con BOT_BACKEND_JSON=1)
    """
    if not _USAR_SQLITE:
        return _load_json_legado(filename, default, universo_id)
    # Delegado 100% en SQLite: mismas reglas de global/universo
    return sqlite_store.load_json(filename, default, universo_id)


def _load_json_legado(filename: str, default: Any = None, universo_id: int = None) -> Any:
    """
    Carga un archivo JSON (soporta multi-universo) — CAMINO LEGADO JSON
    """
    if default is None:
        default = {}
    
    # 🔒 FIX: inicializar filepath para que el except nunca lance NameError
    filepath = None
    
    clean_filename = os.path.basename(filename)
    
    if is_global_file(clean_filename):
        filepath = os.path.join(DATA_DIR, clean_filename)
    else:
        uid = universo_id if universo_id is not None else get_current_universo()
        # Asegurar que uid sea entero
        try:
            uid = int(uid)
        except (ValueError, TypeError):
            logger.warning(f"⚠️ load_json: universo_id no válido '{uid}', usando 1")
            uid = 1
        if uid:
            filepath = os.path.join(UNIVERSOS_DIR, f"universo_{uid}", "data", clean_filename)
        else:
            filepath = os.path.join(DATA_DIR, clean_filename)
    
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
    except Exception:
        pass
    
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error decodificando JSON en {filepath}: {e}")
        try:
            backup_path = filepath + ".backup"
            if os.path.exists(filepath):
                import shutil
                shutil.copy(filepath, backup_path)
                print(f"📁 Backup creado: {backup_path}")
        except Exception:
            pass
        return default
    except Exception as e:
        print(f"Error cargando {filepath}: {e}")
    
    return default

def save_json(filename: str, data: Any, universo_id: int = None) -> bool:
    """
    Guarda un archivo (SQLite desde v7.33; JSON solo con BOT_BACKEND_JSON=1)
    """
    if not _USAR_SQLITE:
        return _save_json_legado(filename, data, universo_id)
    return sqlite_store.save_json(filename, data, universo_id)


def _save_json_legado(filename: str, data: Any, universo_id: int = None) -> bool:
    """
    Guarda un archivo JSON (soporta multi-universo) — CAMINO LEGADO JSON
    """
    # 🔒 FIX: inicializar filepath para que el except nunca lance NameError
    filepath = None
    try:
        clean_filename = os.path.basename(filename)
        
        if is_global_file(clean_filename):
            filepath = os.path.join(DATA_DIR, clean_filename)
        else:
            uid = universo_id if universo_id is not None else get_current_universo()
            # Asegurar que uid sea entero
            try:
                uid = int(uid)
            except (ValueError, TypeError):
                logger.warning(f"⚠️ save_json: universo_id no válido '{uid}', usando 1")
                uid = 1
            if uid:
                filepath = os.path.join(UNIVERSOS_DIR, f"universo_{uid}", "data", clean_filename)
            else:
                filepath = os.path.join(DATA_DIR, clean_filename)
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        temp_filepath = filepath + ".tmp"
        with open(temp_filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        os.replace(temp_filepath, filepath)
        return True
    except Exception as e:
        # 🔒 FIX: {filepath!r} muestra None o el valor real de forma clara
        print(f"Error guardando {filepath!r}: {e}")
        return False

def _load_json_file(filename: str, default: Any = None, universo_id: int = None) -> Any:
    return load_json(filename, default, universo_id)

def _save_json_file(filename: str, data: Any, universo_id: int = None) -> bool:
    return save_json(filename, data, universo_id)

def listar_archivos_universo(universo_id: int = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()
    # Asegurar que sea entero
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ listar_archivos_universo: universo_id no válido '{universo_id}', usando 1")
        universo_id = 1
    if not universo_id:
        return []
    # v7.33: listar los documentos del universo en SQLite (y los .json sueltos)
    archivos = set()
    try:
        import sqlite_store
        for universo, archivo in sqlite_store._con().execute(
                "SELECT universo, archivo FROM docs WHERE universo=?", (universo_id,)):
            archivos.add(archivo)
    except Exception as e:
        logger.debug(f"listar_archivos_universo sqlite: {e}")
    data_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    if os.path.exists(data_path):
        for file in os.listdir(data_path):
            if file.endswith('.json'):
                archivos.add(file)
    return sorted(archivos)

def backup_universo(universo_id: int) -> bool:
    try:
        import shutil
        from datetime import datetime
        # Asegurar que sea entero
        try:
            universo_id = int(universo_id)
        except (ValueError, TypeError):
            logger.error(f"❌ backup_universo: universo_id no válido '{universo_id}'")
            return False
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # v7.33: con SQLite, el backup = copia física de la DB + export JSON
        # de los documentos del universo (legible) en la carpeta del backup.
        try:
            import sqlite_store
            ruta_db = sqlite_store.backup_seguro(os.path.join(
                DATA_DIR, f"botdata_backup_{timestamp}.db"))
            logger.info(f"✅ Backup SQLite completo: {ruta_db}")
        except Exception as e:
            logger.warning(f"⚠️ Backup físico de la DB falló: {e}")
        universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}")
        if os.path.exists(universo_path):
            backup_path = os.path.join(UNIVERSOS_DIR, f"backup_universo_{universo_id}_{timestamp}")
            shutil.copytree(universo_path, backup_path)
            print(f"✅ Backup del universo {universo_id} creado en {backup_path}")
            return True
        return False
    except Exception as e:
        print(f"❌ Error creando backup del universo {universo_id}: {e}")
        return False

def limpiar_temporales(universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    # Asegurar que sea entero
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ limpiar_temporales: universo_id no válido '{universo_id}', usando 1")
        universo_id = 1
    if not universo_id:
        return 0
    data_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    eliminados = 0
    if os.path.exists(data_path):
        for file in os.listdir(data_path):
            if file.endswith('.tmp'):
                try:
                    os.remove(os.path.join(data_path, file))
                    eliminados += 1
                except Exception:
                    pass
    for file in os.listdir(DATA_DIR):
        if file.endswith('.tmp'):
            try:
                os.remove(os.path.join(DATA_DIR, file))
                eliminados += 1
            except Exception:
                pass
    if eliminados > 0:
        print(f"🧹 Limpiados {eliminados} archivos temporales")
    return eliminados

__all__ = [
    'set_current_universo',
    'get_current_universo',
    'clear_current_universo',
    'get_universo_path',
    'is_global_file',
    'load_json',
    'save_json',
    '_load_json_file',
    '_save_json_file',
    'listar_archivos_universo',
    'backup_universo',
    'limpiar_temporales'
]
