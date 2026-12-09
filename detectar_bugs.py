#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 Detector de bugs: edit_message_text sobre mensajes con foto
Escanea todos los .py y clasifica cada llamada a edit_message_text.
"""

import os
import re

BASE_DIR = "/storage/emulated/0/termux"

# ═══ PATRONES ═══
# Línea EXACTA del bug que ya conocemos
PATRON_BUG_CONOCIDO = re.compile(
    r'await\s+query\.edit_message_text\s*\(\s*f?"🔄\s*Procesando'
)

# edit_message_text en general
PATRON_EDIT_TEXT = re.compile(r'(?:query|update\.callback_query)\.edit_message_text\s*\(')

# edit_message_caption (fix aplicado)
PATRON_EDIT_CAPTION = re.compile(r'\.edit_message_caption\s*\(')

# Helpers conocidos que manejan el caso foto/texto internamente
PATRON_HELPER_SEGURO = re.compile(
    r'(?:_safe_edit_or_caption|_safe_edit\s*\(|_editar_mensaje_seguro)'
)

# Excluir archivos
EXCLUIR = {'.bak', '__pycache__', '.git'}


def es_excluido(ruta):
    partes = ruta.split(os.sep)
    return any(e in p for p in partes for e in EXCLUIR)


def analizar_archivo(ruta):
    """Devuelve (bug_conocido, edit_text_total, caption_total, helper_total, lineas_bug)"""
    with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
        contenido = f.read()
    lineas = contenido.split("\n")

    bug_conocido_lineas = []
    edit_text_lineas = []
    caption_count = len(PATRON_EDIT_CAPTION.findall(contenido))
    helper_count = len(PATRON_HELPER_SEGURO.findall(contenido))

    for i, linea in enumerate(lineas, 1):
        # Ignorar comentarios puros
        stripped = linea.strip()
        if stripped.startswith("#"):
            continue
        if PATRON_BUG_CONOCIDO.search(linea):
            bug_conocido_lineas.append(i)
        if PATRON_EDIT_TEXT.search(linea):
            edit_text_lineas.append(i)

    return (
        bug_conocido_lineas,
        edit_text_lineas,
        caption_count,
        helper_count,
    )


def main():
    print("=" * 70)
    print("🔍 DETECTOR DE BUGS: edit_message_text sobre mensajes con foto")
    print("=" * 70)
    print()

    bugs_confirmados = []
    sospechosos = []
    limpios = []
    con_fix = []

    for root, dirs, files in os.walk(BASE_DIR):
        # Omitir carpetas excluidas
        dirs[:] = [d for d in dirs if d not in EXCLUIR and not d.startswith(".")]
        for archivo in files:
            if not archivo.endswith(".py"):
                continue
            ruta = os.path.join(root, archivo)
            if es_excluido(ruta):
                continue

            try:
                bug_lineas, edit_lineas, caption_cnt, helper_cnt = analizar_archivo(ruta)
            except Exception as e:
                print(f"⚠️  Error leyendo {archivo}: {e}")
                continue

            rel = os.path.relpath(ruta, BASE_DIR)

            if bug_lineas:
                bugs_confirmados.append((rel, bug_lineas))
            elif helper_cnt > 0 or caption_cnt > 0:
                con_fix.append((rel, edit_lineas, caption_cnt, helper_cnt))
            elif edit_lineas:
                sospechosos.append((rel, edit_lineas))
            else:
                limpios.append(rel)

    # ═══ REPORTE ═══
    print("🔴 BUGS CONFIRMADOS (mismo patrón que ya arreglamos):")
    print("-" * 70)
    if bugs_confirmados:
        for archivo, lineas in bugs_confirmados:
            print(f"   ❌ {archivo}")
            for ln in lineas:
                print(f"       → línea {ln}")
    else:
        print("   ✅ Ninguno — todo limpio")

    print()
    print("🟡 SOSPECHOSOS (tienen edit_message_text sin fix ni caption):")
    print("-" * 70)
    if sospechosos:
        for archivo, lineas in sospechosos:
            print(f"   ⚠️  {archivo} ({len(lineas)} llamadas)")
            for ln in lineas[:5]:
                print(f"       → línea {ln}")
            if len(lineas) > 5:
                print(f"       ... y {len(lineas)-5} más")
    else:
        print("   ✅ Ninguno")

    print()
    print("🟢 YA TIENEN FIX APLICADO (helper o edit_message_caption):")
    print("-" * 70)
    if con_fix:
        for archivo, edit_lineas, cap, helper in con_fix:
            print(f"   ✅ {archivo}  (captions: {cap}, helpers: {helper})")
    else:
        print("   (ninguno)")

    print()
    print("⚪ ARCHIVOS LIMPIOS (sin edit_message_text):")
    print("-" * 70)
    print(f"   ✅ {len(limpios)} archivos sin problemas")

    print()
    print("=" * 70)
    print("📊 RESUMEN")
    print("=" * 70)
    print(f"   🔴 Bugs confirmados:  {len(bugs_confirmados)}")
    print(f"   🟡 Sospechosos:       {len(sospechosos)}")
    print(f"   🟢 Con fix aplicado:  {len(con_fix)}")
    print(f"   ⚪ Limpios:           {len(limpios)}")
    print("=" * 70)
    print()
    if bugs_confirmados:
        print("💡 Para arreglar los bugs confirmados, corre:")
        print("   python aplicar_fix.py")
    else:
        print("✅ No hay bugs confirmados que arreglar.")


if __name__ == "__main__":
    main()
