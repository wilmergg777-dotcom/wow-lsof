#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
migrar_json_a_sqlite.py — v7.33
MIGRA todos los .json clásicos del bot (global + universo_N) a la base
SQLite data/botdata.db.  USO:

    python3 migrar_json_a_sqlite.py            # migra y ARCHIVA los originales
    python3 migrar_json_a_sqlite.py --verificar # solo verifica la DB resultante
    python3 migrar_json_a_sqlite.py --exportar carpeta   # exporta a .json legibles

Los originales NO se borran: quedan en data/json_original/ como respaldo
inmutable. Idempotente: re-ejecutar no duplica nada.
"""
import sys
import os
import json
import argparse
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DATA_DIR, UNIVERSOS_DIR          # noqa: E402
import sqlite_store                                  # noqa: E402

GLOBALES = {
    "usuarios_global.json", "sesiones.json", "authorized_users.json",
    "admins_globales.json", "config_global.json", "config.json",
    "admin.json", "noticias_global.json", "reportes_bugs.json",
}


def migrar() -> int:
    total = 0
    # 1) globales (universo 0)
    for archivo in sorted(os.listdir(DATA_DIR)) if os.path.isdir(DATA_DIR) else []:
        ruta = os.path.join(DATA_DIR, archivo)
        if os.path.isfile(ruta) and archivo.endswith(".json"):
            datos = _leer(ruta)
            if datos is not None:
                sqlite_store.save_json(archivo, datos, universo_id=0)
                _archivar(archivo, ruta)
                total += 1
    # 2) por universo
    if os.path.isdir(UNIVERSOS_DIR):
        for carpeta in sorted(os.listdir(UNIVERSOS_DIR)):
            if not carpeta.startswith("universo_"):
                continue
            try:
                uid = int(carpeta.split("_")[1])
            except (IndexError, ValueError):
                continue
            data_path = os.path.join(UNIVERSOS_DIR, carpeta, "data")
            if not os.path.isdir(data_path):
                continue
            for archivo in sorted(os.listdir(data_path)):
                if not archivo.endswith(".json"):
                    continue
                datos = _leer(os.path.join(data_path, archivo))
                if datos is not None:
                    sqlite_store.save_json(archivo, datos, universo_id=uid)
                    _archivar(archivo, os.path.join(data_path, archivo), uid)
                    total += 1
    print(f"✅ Migrados {total} archivos JSON → {sqlite_store.DB_PATH}")
    res = sqlite_store.verificar_integridad()
    print(f"   Integridad: {res}")
    return total


def _leer(ruta: str):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️  JSON ilegible ({ruta}): {e} — se archiva sin migrar")
        try:
            sqlite_store.auditoria(None, "json_corrupto", ruta)
        except Exception:
            pass
        _archivar(os.path.basename(ruta), ruta, etiqueta="corrupto")
        return None


def _archivar(archivo: str, ruta: str, uid: int = 0, etiqueta: str = "") -> None:
    os.makedirs(sqlite_store.CARPETA_ORIGINALES, exist_ok=True)
    prefijo = (f"u{uid}_" if uid else "") + (etiqueta + "_" if etiqueta else "")
    destino = os.path.join(sqlite_store.CARPETA_ORIGINALES, prefijo + archivo)
    n = 0
    while os.path.exists(destino):
        n += 1
        base, ext = os.path.splitext(prefijo + archivo)
        destino = os.path.join(sqlite_store.CARPETA_ORIGINALES, f"{base}.{n}{ext}")
    shutil.copy(ruta, destino)


def main() -> None:
    ap = argparse.ArgumentParser(description="Migración JSON → SQLite del bot XNova")
    ap.add_argument("--verificar", action="store_true", help="solo verificar integridad")
    ap.add_argument("--exportar", metavar="CARPETA", help="exportar todo a .json legibles")
    args = ap.parse_args()

    if args.verificar:
        print("Integridad:", sqlite_store.verificar_integridad())
        print("Estadísticas:", json.dumps(sqlite_store.estadisticas(), indent=2))
        return
    if args.exportar:
        n = sqlite_store.exportar_todo_json(args.exportar)
        print(f"✅ {n} documentos exportados a {args.exportar}")
        return
    migrar()


if __name__ == "__main__":
    main()
