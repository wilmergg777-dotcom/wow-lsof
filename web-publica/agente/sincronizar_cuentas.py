#!/usr/bin/env python3
"""
MC4 — Sincronizador de cuentas (SQL web ↔ servidor de juego)
============================================================

Hace que la web, phpMyAdmin y el servidor de juego (Go) trabajen con las
MISMAS cuentas:

  DESCARGA:  cuentas de MySQL (tabla `cuentas`, via /api/cuentas_servidor.php)
             → crea/actualiza los .json que espera el servidor Go
             (<dir>/cuentas/USUARIO.json, mismo formato, hash bcrypt).
             NO toca los personajes ni el creado local: solo alta y hash.

  SUBIDA:    cuentas creadas DENTRO del juego que aún no están en la web
             → POST /api/importar_cuentas.php (entran en MySQL con rol
             'jugador'; aparecen en phpMyAdmin y pueden entrar en la web).

Los hashes son bcrypt en ambos lados (PHP password_hash y Go
golang.org/x/crypto/bcrypt son compatibles), así que una misma contraseña
funciona igual en la web y en el juego.

Uso manual (en el VPS):
    python3 sincronizar_cuentas.py \
        --web http://82.29.53.143 \
        --clave CLAVE_DE_SERVIDOR \
        --dir /ruta/datos/cuentas
    (añade --intervalo 300 para que quede corriendo cada 5 min)

En systemd: ver agente/mc4-cuentas.service.

Solo usa la biblioteca estándar de Python (sin dependencias).
"""

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

NOMBRE = "mc4-sync"


def log(mensaje: str) -> None:
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [{NOMBRE}] {mensaje}", flush=True)


def sanitizar(usuario: str) -> str:
    """Misma regla que el servidor Go para el nombre de archivo."""
    return "".join(c if c.isascii() and (c.isalnum() or c == "_") else "_" for c in usuario)


def peticion(url: str, clave: str, cuerpo: dict | None = None) -> dict:
    req = urllib.request.Request(url, method="POST" if cuerpo is not None else "GET")
    req.add_header("X-Server-Key", clave)
    if cuerpo is not None:
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(cuerpo).encode("utf-8")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def escribir_json(ruta: str, datos: dict) -> None:
    """Escritura atómica igual que el servidor Go: .tmp + rename."""
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)
    os.replace(tmp, ruta)


def cargar_json(ruta: str) -> dict | None:
    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        return datos if isinstance(datos, dict) else None
    except (OSError, ValueError):
        return None


def una_pasada(web: str, clave: str, dir_cuentas: str) -> None:
    os.makedirs(dir_cuentas, exist_ok=True)

    # ── 1. DESCARGA: SQL → archivos .json del juego ─────────────────────
    datos = peticion(f"{web}/api/cuentas_servidor.php", clave)
    if not datos.get("ok"):
        log(f"la web respondió error: {datos.get('error', '?')}")
        return
    altas = actualizadas = 0
    usuarios_sql = set()
    for c in datos.get("cuentas", []):
        usuario = str(c.get("usuario", "")).strip()
        hash_web = str(c.get("hash", ""))
        creado = int(c.get("creado_unix_ms") or 0)
        if not usuario or not hash_web.startswith("$2"):
            continue
        usuarios_sql.add(usuario)
        ruta = os.path.join(dir_cuentas, sanitizar(usuario) + ".json")
        local = cargar_json(ruta)
        if local is None:
            escribir_json(ruta, {
                "usuario": usuario,
                "hash_password": base64.b64encode(hash_web.encode("utf-8")).decode("ascii"),
                "personajes": [],
                "creado_unix_ms": creado or int(time.time() * 1000),
            })
            altas += 1
        else:
            nuevo_hash = base64.b64encode(hash_web.encode("utf-8")).decode("ascii")
            if local.get("hash_password") != nuevo_hash:
                # la contraseña cambió en la web: se actualiza aquí también
                local["hash_password"] = nuevo_hash
                escribir_json(ruta, local)
                actualizadas += 1
    log(f"DESCARGA: {len(usuarios_sql)} cuentas en la web → {altas} nuevas en el juego, {actualizadas} hashes actualizados")

    # ── 1b. BAJAS: cuentas ELIMINADAS en la web → quitar su .json del juego ──
    # La web devuelve en «borradas» los nombres eliminados por el admin en los
    # últimos 7 días (tabla cuentas_borradas). Solo se borran archivos de esas
    # cuentas concretas: jamás toca las cuentas que existan solo en el juego.
    bajas = 0
    for usuario in datos.get("borradas", []):
        ruta_baja = os.path.join(dir_cuentas, sanitizar(str(usuario)) + ".json")
        if os.path.isfile(ruta_baja):
            try:
                os.remove(ruta_baja)
                bajas += 1
            except OSError as e:
                log(f"no pude borrar {ruta_baja}: {e}")
    if bajas:
        log(f"BAJAS: {bajas} cuenta(s) eliminada(s) del juego (borradas en la web)")

    # ── 2. SUBIDA: cuentas del juego que faltan en la web ───────────────
    por_subir = []
    for nombre in sorted(os.listdir(dir_cuentas)):
        if not nombre.endswith(".json"):
            continue
        local = cargar_json(os.path.join(dir_cuentas, nombre))
        if not local:
            continue
        usuario = str(local.get("usuario", "")).strip()
        hash_b64 = str(local.get("hash_password", ""))
        if not usuario or usuario in usuarios_sql or not hash_b64:
            continue
        try:
            hash_juego = base64.b64decode(hash_b64, validate=True).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            continue
        if not hash_juego.startswith("$2"):
            continue
        por_subir.append({
            "usuario": usuario,
            "hash": hash_juego,
            "creado_unix_ms": int(local.get("creado_unix_ms") or 0),
        })

    if por_subir:
        try:
            r = peticion(f"{web}/api/importar_cuentas.php", clave, {"cuentas": por_subir})
            if r.get("ok"):
                log(f"SUBIDA: {r.get('insertados', 0)} cuentas nuevas en la web "
                    f"({r.get('ya_existian', 0)} ya existían, {r.get('rechazadas', 0)} rechazadas)")
            else:
                log(f"SUBIDA rechazada por la web: {r.get('error', '?')}")
        except (urllib.error.URLError, urllib.error.HTTPError) as e:
            log(f"SUBIDA falló (se reintenta en la próxima pasada): {e}")
    else:
        log("SUBIDA: todo sincronizado (ninguna cuenta nueva que subir)")


def main() -> None:
    ap = argparse.ArgumentParser(description="MC4 — sincroniza cuentas web (SQL) ↔ juego")
    ap.add_argument("--web", default=os.environ.get("WEB_URL", "http://82.29.53.143"),
                    help="URL de la web pública")
    ap.add_argument("--clave", default=os.environ.get("CLAVE_SERVIDOR", ""),
                    help="clave de servidor (la misma de config.php)")
    ap.add_argument("--dir", default=os.environ.get("DIR_CUENTAS", ""),
                    help="directorio de cuentas del servidor Go (…/datos/cuentas)")
    ap.add_argument("--intervalo", type=int,
                    default=int(os.environ.get("INTERVALO", "0") or 0),
                    help="segundos entre pasadas (0 = una sola pasada)")
    args = ap.parse_args()

    if not args.clave:
        log("FALTA --clave (la clave de servidor de config.php)")
        sys.exit(2)
    if not args.dir:
        log("FALTA --dir (directorio de cuentas del servidor, p. ej. /var/lib/mc4/datos/cuentas)")
        sys.exit(2)

    log(f"arrancando: web={args.web} dir={args.dir} intervalo={args.intervalo or 'una pasada'}")
    while True:
        try:
            una_pasada(args.web, args.clave, args.dir)
        except urllib.error.HTTPError as e:
            log(f"la web respondió {e.code}: revisa la clave de servidor")
        except urllib.error.URLError as e:
            log(f"no puedo llegar a la web: {e}")
        except Exception as e:  # noqa: BLE001 — el bucle no debe morir
            log(f"error inesperado: {e}")
        if args.intervalo <= 0:
            return
        time.sleep(args.intervalo)


if __name__ == "__main__":
    main()
