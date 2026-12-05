#!/usr/bin/env python3
"""
MC4 — Agente del VPS
====================

Vive en el VPS y hace DOS cosas cada cierto tiempo:

1. Pregunta a la consola de gestión del supernodo n2n (UDP local, por
   defecto 127.0.0.1:5645) cuántos jugadores (edges) hay conectados y en
   qué salas (comunidades), y lo reporta a la web pública vía /api/ping.php
   con la clave de servidor. Así la web muestra en DIRECTO jugadores y salas.

2. Recoge las ÓRDENES del PANEL ADMIN · SERVIDOR (admin web → /api/comandos.php)
   y las ejecuta en el VPS: reiniciar/arrancar/parar el servidor de juego,
   reiniciar el supernodo y sacar los últimos logs. La salida vuelve a la web
   y se muestra en el panel. SOLO ejecuta órdenes de la lista blanca de abajo;
   la web nunca manda texto libre.

Uso manual:
    python3 agente_mc4.py --clave CLAVE_DE_SERVIDOR
Uso en systemd (ver agente/mc4-agente.service).

Solo usa la biblioteca estándar de Python (sin dependencias).
"""

import argparse
import json
import re
import socket
import subprocess
import sys
import time
import urllib.request

RE_IP = re.compile(r"\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b")
RE_COMUNIDAD = re.compile(r"[A-Za-z0-9_\-]{4,}")

# ── Lista blanca de órdenes del PANEL ADMIN · SERVIDOR ──────────────
# La web solo envía el NOMBRE (p. ej. «reiniciar_juego»); aquí se decide
# el comando real que se ejecuta en el VPS.
# AJUSTA los nombres de servicio si en tu VPS se llaman distinto:
#   systemctl list-units --type=service | grep mc4
# Puedes sobreescribir cualquiera de estas órdenes (o añadir otras) con un
# archivo JSON {"nombre": "comando"} pasado con --comandos RUTA.
COMANDOS = {
    "reiniciar_juego":     "systemctl restart mc4-servidor.service",
    "arrancar_juego":      "systemctl start mc4-servidor.service",
    "parar_juego":         "systemctl stop mc4-servidor.service",
    "reiniciar_supernodo": "systemctl restart mc4-supernode.service",
    "logs_juego":          "journalctl -u mc4-servidor.service -n 60 --no-pager",
}


def preguntar_supernodo(consola: str, timeout: float = 2.0) -> str:
    """Envía «edges» a la consola de gestión del supernodo y devuelve la respuesta."""
    host, _, puerto = consola.partition(":")
    destino = (host or "127.0.0.1", int(puerto or 5645))
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(b"edges\n", destino)
        recibido = b""
        # el supernodo puede partir la respuesta en varios paquetes
        fin = time.time() + timeout
        while time.time() < fin:
            try:
                datos, _ = sock.recvfrom(65535)
                recibido += datos
                if len(recibido) > 200_000:
                    break
            except socket.timeout:
                break
        return recibido.decode("utf-8", errors="replace")
    finally:
        sock.close()


def interpretar(texto: str):
    """Saca (jugadores_totales, salas) de la respuesta de la consola.

    Formato típico de la respuesta de n2n a «edges» (una línea por edge):
        comunidad | MAC | ip | puerto
    Se interpreta de forma tolerante: comunidad = primer token de la
    línea, ip = primer IPv4 de la línea.
    """
    por_sala = {}
    vistos = set()
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith(("Welcome", "Unknown", ">")):
            continue
        primera = linea.split("|")[0].split()[0] if linea else ""
        comunidad = None
        for token in RE_COMUNIDAD.findall(primera):
            if "." not in token and ":" not in token:
                comunidad = token
                break
        ip = RE_IP.search(linea)
        if comunidad and ip:
            clave = (comunidad, ip.group(1))
            if clave not in vistos:
                vistos.add(clave)
                por_sala.setdefault(comunidad, set())
                por_sala[comunidad].add(ip.group(1))
    salas = [
        {"nombre": c, "jugadores": len(ips)} for c, ips in sorted(por_sala.items())
    ]
    total = len({ip for _c, ip in vistos})
    return total, salas


def reportar(api: str, clave: str, jugadores: int, salas) -> bool:
    cuerpo = json.dumps({
        "jugadores": jugadores,
        "salas": salas,
    }).encode("utf-8")
    peticion = urllib.request.Request(
        api.rstrip("/") + "/ping.php",
        data=cuerpo,
        headers={
            "Content-Type": "application/json",
            "X-Server-Key": clave,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=8) as r:
            datos = json.loads(r.read().decode("utf-8", errors="replace"))
            return bool(datos.get("ok"))
    except Exception as e:
        print(f"[agente] error reportando: {e}", file=sys.stderr)
        return False


# ── Órdenes del PANEL ADMIN · SERVIDOR ───────────────────────────────

def pedir_comandos(api: str, clave: str) -> list:
    """GET /api/comandos.php → lista de órdenes pendientes [{id, comando}]."""
    peticion = urllib.request.Request(
        api.rstrip("/") + "/comandos.php",
        headers={"X-Server-Key": clave},
        method="GET",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=8) as r:
            datos = json.loads(r.read().decode("utf-8", errors="replace"))
            return datos.get("comandos", []) if datos.get("ok") else []
    except Exception as e:
        print(f"[agente] error pidiendo órdenes: {e}", file=sys.stderr)
        return []


def devolver_resultados(api: str, clave: str, resultados: list) -> bool:
    cuerpo = json.dumps({"resultados": resultados}).encode("utf-8")
    peticion = urllib.request.Request(
        api.rstrip("/") + "/comandos.php",
        data=cuerpo,
        headers={
            "Content-Type": "application/json",
            "X-Server-Key": clave,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=8) as r:
            datos = json.loads(r.read().decode("utf-8", errors="replace"))
            return bool(datos.get("ok"))
    except Exception as e:
        print(f"[agente] error devolviendo resultados: {e}", file=sys.stderr)
        return False


def ejecutar_orden(nombre: str, tabla: dict) -> tuple:
    """Ejecuta una orden de la lista blanca. Devuelve (ok, salida)."""
    comando = tabla.get(nombre)
    if not comando:
        return False, f"«{nombre}» no está en la lista blanca del agente: no se ejecuta."
    try:
        hecho = subprocess.run(
            comando, shell=True, capture_output=True, text=True, timeout=90,
        )
        salida = ((hecho.stdout or "") + (hecho.stderr or "")).strip()
        return hecho.returncode == 0, salida[-8000:] if salida else "(sin salida)"
    except subprocess.TimeoutExpired:
        return False, "El comando tardó demasiado y se cortó (90 s)."
    except Exception as e:
        return False, f"Error ejecutando: {e}"


def procesar_comandos(api: str, clave: str, tabla: dict) -> int:
    """Recoge y ejecuta las órdenes pendientes; devuelve cuántas atendió."""
    pendientes = pedir_comandos(api, clave)
    if not pendientes:
        return 0
    resultados = []
    for orden in pendientes:
        oid = int(orden.get("id") or 0)
        nombre = str(orden.get("comando") or "")
        ok, salida = ejecutar_orden(nombre, tabla)
        resultados.append({"id": oid, "ok": ok, "salida": salida})
        estado = "ejecutada" if ok else "con ERROR"
        resumen = (salida or "").splitlines()
        print(f"[agente] orden #{oid} «{nombre}» {estado}: "
              + (resumen[-1][:120] if resumen else "(sin salida)"))
    devolver_resultados(api, clave, resultados)
    return len(resultados)


def main():
    ap = argparse.ArgumentParser(description="Agente MC4: supernodo → web pública + órdenes del panel")
    ap.add_argument("--consola", default="127.0.0.1:5645",
                    help="consola de gestión UDP del supernodo (host:puerto)")
    ap.add_argument("--api", default="http://127.0.0.1/api",
                    help="base de la API de la web pública")
    ap.add_argument("--clave", required=True, help="clave de servidor (X-Server-Key)")
    ap.add_argument("--intervalo", type=int, default=15, help="segundos entre consultas")
    ap.add_argument("--comandos", default=None,
                    help="JSON opcional que amplía o cambia la lista blanca de órdenes")
    args = ap.parse_args()

    tabla = dict(COMANDOS)
    if args.comandos:
        try:
            with open(args.comandos, encoding="utf-8") as f:
                extra = json.load(f)
            if isinstance(extra, dict):
                tabla.update({str(k): str(v) for k, v in extra.items()})
                print(f"[agente] lista blanca ampliada con {args.comandos} ({len(extra)} órdenes)")
        except (OSError, ValueError) as e:
            print(f"[agente] no pude leer {args.comandos}: {e}", file=sys.stderr)

    print(f"[agente] supernodo {args.consola} → API {args.api} cada {args.intervalo} s · "
          f"{len(tabla)} órdenes en la lista blanca")
    while True:
        respuesta = ""
        try:
            respuesta = preguntar_supernodo(args.consola)
            total, salas = interpretar(respuesta)
            if not respuesta.strip():
                print("[agente] la consola no respondió (¿supernodo sin gestión UDP?)")
        except Exception as e:
            total, salas = 0, []
            print(f"[agente] fallo consultando al supernodo: {e}", file=sys.stderr)
        ok = reportar(args.api, args.clave, total if respuesta.strip() else 0, salas)
        estado = "reportado" if ok else "NO reportado"
        print(f"[agente] jugadores={total} salas={len(salas)} → {estado}")
        try:
            atendidas = procesar_comandos(args.api, args.clave, tabla)
            if atendidas:
                print(f"[agente] {atendidas} orden(es) del panel atendidas")
        except Exception as e:
            print(f"[agente] fallo procesando órdenes: {e}", file=sys.stderr)
        time.sleep(max(5, args.intervalo))


if __name__ == "__main__":
    main()
