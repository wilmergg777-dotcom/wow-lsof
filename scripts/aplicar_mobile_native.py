#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplica el baseline mobile-native (skill emilkowalski) a AstroIO:
1. Puerta (gate) de TODAS las reglas :hover de los CSS globales y de la
   cabecera persistente -> @media (hover: hover) and (pointer: fine).
   Si un selector comparte lista con selectores sin hover, se divide.
   Recursivo: tambien procesa reglas dentro de @media/@supports.
2. Baseline CSS nuevo (tap-highlight, touch-action, user-select,
   inputs 16px en pointer:coarse, :active, overscroll) en ingame.css del tema.
3. 100vh -> fallback + 100svh en los min-height de body/html.
"""
import re, io

RAIZ = '/home/z/my-project/wow-lsof'

CSS_FILES = [
    'styles/resource/css/base/boilerplate.css',
    'styles/resource/css/ingame/main.css',
    'styles/resource/css/ingame/all.css',
    'styles/resource/css/ingame/astroio-ui.css',
    'styles/theme/gow/ingame.css',
]
TPL_FILES = [
    'styles/templates/game/main.navigation_header.tpl',
]

GATE = '@media (hover: hover) and (pointer: fine)'

def dividir_selectores(sel):
    partes, prof, act = [], 0, []
    for ch in sel:
        if ch == '(':
            prof += 1
        elif ch == ')':
            prof -= 1
        if ch == ',' and prof == 0:
            partes.append(''.join(act).strip())
            act = []
        else:
            act.append(ch)
    ultimo = ''.join(act).strip()
    if ultimo:
        partes.append(ultimo)
    return [p for p in partes if p]

def cuerpo_balanceado(css, j):
    """Desde la llave j('{'), devuelve indice tras la '}' de cierre."""
    n = len(css)
    prof, k = 1, j + 1
    while k < n and prof > 0:
        if css[k] == '{':
            prof += 1
        elif css[k] == '}':
            prof -= 1
        k += 1
    return k

def procesar_css(css, stats=None):
    if stats is None:
        stats = {'gated': 0, 'split': 0}
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find('{', i)
        if j == -1:
            out.append(css[i:])
            break
        region = css[i:j]                       # texto previo a la llave
        k = cuerpo_balanceado(css, j)
        cuerpo = css[j:k]                       # { ... } completo
        sel_limpio = re.sub(r'/\*.*?\*/', '', region, flags=re.S)
        sel_recortado = sel_limpio.strip()

        es_media = re.match(r'^@media\b', sel_recortado) is not None
        es_supports = re.match(r'^@supports\b', sel_recortado) is not None
        es_keyframes = re.match(r'^@(-[a-z]+-)?keyframes\b', sel_recortado) is not None

        # separa el blanco de apertura (indentacion) del selector real
        m = re.match(r'^(\s*)(.*)$', region, flags=re.S)
        prev, seltext = m.group(1), m.group(2)

        if es_keyframes:
            out.append(region + cuerpo)
            i = k
            continue
        if es_media or es_supports:
            interior = cuerpo[1:-1]
            nuevo_interior = procesar_css(interior, stats)
            out.append(region + '{' + nuevo_interior + '}')
            i = k
            continue
        if ':hover' in sel_limpio:
            sels = dividir_selectores(sel_limpio)
            hovers = [s for s in sels if ':hover' in s]
            otros = [s for s in sels if ':hover' not in s]
            indent = prev if prev.strip() == '' and prev != '' else '\n'
            ind2 = indent + '  '
            bloque = []
            if otros:
                bloque.append(indent + ',\n'.join(otros) + ' ' + cuerpo)
            bloque.append(indent + GATE + ' {')
            hov_txt = ind2 + ',\n'.join(hovers) + ' ' + cuerpo
            bloque.append(hov_txt)
            bloque.append(indent + '}')
            out.append(prev)
            out.append('\n'.join(bloque))
            stats['gated'] += 1
            if otros:
                stats['split'] += 1
            i = k
            continue
        out.append(region + cuerpo)
        i = k
    return ''.join(out)

def procesar_tpl(path):
    with io.open(path, 'r', encoding='utf-8') as f:
        original = f.read()
    info = []
    def reemplazo(m):
        entero, apertura, contenido, cierre = m.group(0), m.group(1), m.group(2), m.group(3)
        hay_literal = '{literal}' in contenido
        css = contenido.replace('{literal}', '').replace('{/literal}', '')
        sospechosos = re.findall(r'\{(if|foreach|for|assign|block|\$)', css)
        if sospechosos:
            info.append(f'SKIP bloque con Smarty ({len(sospechosos)} tags)')
            return entero
        stats = {'gated': 0, 'split': 0}
        nuevo = procesar_css(css, stats)
        if hay_literal:
            nuevo = '{literal}' + nuevo + '{/literal}'
        if stats['gated']:
            info.append(f"gated={stats['gated']} split={stats['split']}")
        return apertura + nuevo + cierre
    resultado = re.sub(r'(<style[^>]*>)(.*?)(</style>)', reemplazo, original, flags=re.S | re.I)
    return resultado, info

BASELINE = '''
/* ============================================================== */
/* === ASTROIO — MOBILE-NATIVE BASELINE (skill emilkowalski) ==== */
/* Capa de plataforma: tap, zoom, scroll y areas seguras.         */
/* ============================================================== */
html {
        -webkit-tap-highlight-color: transparent;
        -webkit-text-size-adjust: 100%;
        text-size-adjust: 100%;
}
html, body {
        overscroll-behavior: none;
}
button, a, [role="button"], input[type="submit"], input[type="button"],
input[type="reset"], select, label[for] {
        touch-action: manipulation;
}
button, [role="button"], input[type="submit"], input[type="button"],
input[type="reset"] {
        -webkit-user-select: none;
        user-select: none;
        -webkit-touch-callout: none;
}
/* iOS hace zoom si el input baja de 16px; solo en puntero grueso (movil) */
@media (pointer: coarse) {
        input, textarea, select {
                font-size: 16px !important;
        }
}
/* Presion nativa: respuesta inmediata al tocar (feedback en :active) */
button:active, input[type="submit"]:active, input[type="button"]:active,
input[type="reset"]:active {
        filter: brightness(0.82);
        transition: filter 100ms ease-out;
}
/* Areas seguras (notch/barra home) solo en pantallas moviles */
@media screen and (max-width: 768px) {
        #main_header {
                padding-top: calc(5px + env(safe-area-inset-top, 0px)) !important;
        }
        body {
                padding-bottom: calc(90px + env(safe-area-inset-bottom, 0px)) !important;
        }
}
'''

def main():
    aplicados = []
    for rel in CSS_FILES:
        p = f'{RAIZ}/{rel}'
        with io.open(p, 'r', encoding='utf-8') as f:
            css = f.read()
        stats = {'gated': 0, 'split': 0}
        nuevo = procesar_css(css, stats)
        if stats['gated']:
            with io.open(p, 'w', encoding='utf-8') as f:
                f.write(nuevo)
            aplicados.append(f"{rel}: {stats['gated']} reglas hover gated ({stats['split']} divididas)")
    for rel in TPL_FILES:
        p = f'{RAIZ}/{rel}'
        nuevo, info = procesar_tpl(p)
        with io.open(p, 'w', encoding='utf-8') as f:
            f.write(nuevo)
        aplicados.append(f'{rel}: ' + (' | '.join(info) if info else 'sin cambios'))
    p = f'{RAIZ}/styles/theme/gow/ingame.css'
    with io.open(p, 'r', encoding='utf-8') as f:
        css = f.read()
    if 'MOBILE-NATIVE BASELINE' not in css:
        css = css.rstrip() + '\n' + BASELINE
        aplicados.append('styles/theme/gow/ingame.css: baseline mobile-native + safe areas')
    css = css.replace(
        'min-height: 100vh !important;',
        'min-height: 100vh !important;\n        min-height: 100svh !important;'
    )
    with io.open(p, 'w', encoding='utf-8') as f:
        f.write(css)
    aplicados.append('styles/theme/gow/ingame.css: min-height 100vh + 100svh fallback')
    print('\n'.join('- ' + a for a in aplicados))

if __name__ == '__main__':
    main()
