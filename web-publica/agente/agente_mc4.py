#!/usr/bin/env python3
"""
MC4 — Agente del VPS
====================

Vive en el VPS, pregunta cada cierto tiempo a la consola de gestión del
supernodo n2n (UDP local, por defecto 127.0.0.1:5645) cuántos jugadores
(edges) hay conectados y en qué salas (comunidades), y lo reporta a la
web pública vía /api/ping.php con la clave de servidor.

Así la web muestra en DIRECTO: jugadores conectados y salas activas.

Uso manual:
    python3 agente_mc4.py --clave CLAVE_DE_SERVIDOR
Uso en systemd (ver agente/mc4-agente.service).

Solo usa la biblioteca estándar de Python (sin dependencias).
"""

import argparse
import json
import re
import socket
import sys
import time
import urllib.request

RE_IP = re.compile(r"\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b")
RE_COMUNIDAD = re.compile(r"[A-Za-z0-9_\-]{4,}")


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


def main():
    ap = argparse.ArgumentParser(description="Agente MC4: supernodo → web pública")
    ap.add_argument("--consola", default="127.0.0.1:5645",
                    help="consola de gestión UDP del supernodo (host:puerto)")
    ap.add_argument("--api", default="http://127.0.0.1/api",
                    help="base de la API de la web pública")
    ap.add_argument("--clave", required=True, help="clave de servidor (X-Server-Key)")
    ap.add_argument("--intervalo", type=int, default=15, help="segundos entre consultas")
    args = ap.parse_args()

    print(f"[agente] supernodo {args.consola} → API {args.api} cada {args.intervalo} s")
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
        time.sleep(max(5, args.intervalo))


if __name__ == "__main__":
    main()
