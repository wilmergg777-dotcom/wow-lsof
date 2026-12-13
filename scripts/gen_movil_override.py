#!/usr/bin/env python3
"""Genera styles/resource/css/ingame/movil-override.css (data-driven, v7.55):
- MOVIL <=768: clamp max-width:100% de las clases de pagina con ancho fijo
  (>340px) detectadas en los <style> embebidos de las plantillas.
- TABLET 769-1024: mismos clamps + contenedores fluidos + tablas con scroll
  interno (mismo patron que el bloque <=768 del tema) + mata el min-width
  1000px del PC sin tocar el PC (>=1025 intacto).
- Guardas globales de media (img/video/canvas/svg) y corte de palabras.
Ademas: enlaza el CSS el ULTIMO en los 4 heads (game/adm/login/install) y
aplica los fixes de anchos inline en plantillas concretas.
Idempotente: se puede re-ejecutar."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS_PATH = os.path.join(ROOT, 'styles/resource/css/ingame/movil-override.css')
data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'wide_classes.json')))

# ---- clasificacion ----
BOARDS = {  # tableros: clamp + scroll interno (no aplastar celdas)
    'astrotopo_board', 'astronavidad_board', 'cp_box_tablero', 'cp_mov_box',
    'cp_grid', 'w3d-arena-inline',
}
CANVASES = {'astrocrash_canvas', 'astropac_canvas'}  # tamaño lo gestiona JS/DPR

# grids/flex: leer la auditoria de plantillas (grids_flex.json + flex_all.json)
_gf = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'grids_flex.json')))
_fa = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'flex_all.json')))

def _tpl_familia_excluida(tpls):
    """True si TODAS las plantillas de la clase pertenecen a paginas que ya
    tienen sus propias media queries (minijuegos, war, tutorial, ajedrez,
    galaxy 3d): no tocarlas para no romper su diseno medido."""
    import re as _re
    pat = _re.compile(r'minijuego|war[A-Z\W]|page\.war|tutorial|cueva\.(ajedrez|partida)|page\.galaxy\.default|navidad|topo|pachinko|crash')
    return bool(tpls) and all(pat.search(t) for t in tpls)

# exclusiones explicitas: tableros/celdas pequenas que deben seguir en fila
GRID_EXCL = {
    'astronavidad_board', 'astronavidad_stats', 'astrotopo_board',
    'astrotopo_stats', 'astrocrash_bets', 'astropac_balls', 'astropac_bets',
    'astropac_steps', 'astrowar_chest_grid', 'astrowar_report_bonus_grid',
    'astrowar_report_round_grid', 'astrowar_report_totales_grid',
    'tut-cards2', 'tut-foto-grid', 'tut-foto-grid3', 'tut-res-grid',
    'acciones', 'astrolot_grid', 'stockgrid', 'ranking', 'astrorap_vs',
    'astro_wb_window', 'wcfg_grid2', 'astromkt_trends_grid',
}
grid_cls = sorted(c for c in _gf['bad_grids'] if c not in GRID_EXCL)
# flex: TODAS las clases display:flex sin flex-wrap, menos las de las
# familias con media queries propias
flex_cls = sorted(
    c for c, tpls in _fa.items()
    if c not in GRID_EXCL and not _tpl_familia_excluida(tpls)
)
# grids con pistas fijas px + fr mezcladas: no pueden envolver ni encoger
_gm = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'grids_mixtos.json')))
grid_mixto_cls = sorted(
    c for c, tpls in _gm.items()
    if c not in GRID_EXCL and not _tpl_familia_excluida(tpls)
)
# grids anidados que Chromium dimensiona mal (cuenta de pistas por
# max-content del padre): columna unica en movil y tablet
GRID_1COL = {'rf-stats-grid', 'astrorap_vs', 'astroshopadmin_form'}

width_cls, minw_cls, board_cls = [], [], []
for c, v in data['wide_classes'].items():
    if c in CANVASES:
        continue
    if c in BOARDS:
        board_cls.append(c)
        continue
    if v['w']:
        width_cls.append(c)
    if v['minw']:
        minw_cls.append(c)

base_fixed = ['.content_page', '.table569', '.table519', '#contentPlanet',
              '.table519', '.table569']
base_fixed = sorted(set(base_fixed))

def sel_list(classes):
    return ',\n  '.join('.' + c for c in sorted(classes))

css = []
css.append("""/* ═══════════════════════════════════════════════════════════════════
   ASTROIO v7.55 — OVERRIDE MOVIL/TABLET GLOBAL (generado por
   scripts/gen_movil_override.py a partir de la auditoria de las 293
   plantillas; ver docs/cambios-v7.55.txt)

   PROBLEMA: 204 clases de pagina definen su ancho fijo (400-1400px) en
   los <style> embebidos de cada plantilla, la mayoria sin media queries
   propias -> scroll horizontal en movil y tablet en todos los apartados.
   Ademas el PC fuerza body min-width:1000px desde 769px -> las tablets
   verticales (769-1024) nunca encajan.

   SOLUCION (todas las reglas viven en media queries: el PC >=1025 NO
   cambia; el bloque <=768 del tema gow/ingame.css sigue mandando en el
   movil y este archivo solo anade lo que faltaba):
   1) Guardas globales de media (img/video/canvas/svg no desbordan).
   2) <=768 y 769-1024: max-width:100% en las 204 clases (con !important,
      gana tambien a los style="width:900px" inline) y min-width:0 en las
      de min-width fijo.
   3) 769-1024 (tablet, CON sidebar): contenedores fluidos y tablas con
      scroll interno, mismo patron que usa el movil en el tema.
   4) Tableros (ajedrez/topo/navidad/war3d): max-width 100% + scroll
      interno, para que las celdas se deslicen y no se aplasten.
   Se carga EL ULTIMO (despues de astroio-ui.css) en game, adm, login e
   install. Generado: no editar a mano; regenerar con el script.
   ═══════════════════════════════════════════════════════════════════ */

/* ---------- 0. GUARDAS GLOBALES DE MEDIA ---------- */
img, video { max-width: 100%; } /* sin height:auto: hay imgs estiradas (bars) que se deformarian */
canvas, svg { max-width: 100%; }""")

# ---------- 1. MOVIL <=768 ----------
css.append("""
/* ---------- 1. MOVIL (<=768): clamps de las clases de pagina ---------- */
@media screen and (max-width: 768px) {""")
css.append("""  /* ancho fijo -> fluido (gana tambien a style="width:900px" inline) */
  %s {
    max-width: 100%% !important;
    box-sizing: border-box !important;
  }""" % sel_list(width_cls))
css.append("""  /* contenedores base del juego con ancho/min-width fijo */
  .content_page, .table569, .table519, #contentPlanet {
    max-width: 100%% !important;
    min-width: 0 !important;
    box-sizing: border-box !important;
  }
  /* min-width fijos grandes -> 0 */
  %s {
    min-width: 0 !important;
  }""" % sel_list(minw_cls))
if board_cls:
    css.append("""  /* tableros: encajan en pantalla y se desplazan por dentro */
  %s {
    max-width: 100%% !important;
    overflow-x: auto !important;
    -webkit-overflow-scrolling: touch;
    box-sizing: border-box !important;
  }""" % sel_list(board_cls))
css.append("""  /* cadenas largas sin espacios (nombres, enlaces, coordenadas) */
  #content td, #content th, #content p, #content li, #content div,
  #content span, #content h1, #content h2, #content h3, #content h4,
  #content h5, #content a, #content label, #content button {
    overflow-wrap: break-word;
  }
  /* body con padding propio de algunas plantillas: el padding debe contar
     DENTRO del 100%% (content-box desplazaba todo +6px y desbordaba) */
  body, html {
    box-sizing: border-box !important;
  }
  /* inputs/controles al 100%% con padding: sin border-box desbordan 4-22px */
  input, select, textarea {
    box-sizing: border-box !important;
  }
  /* grids de columnas fijas (1fr 1fr ...): no pueden envolver ni encoger;
     auto-fit con suelo de 140px (FIJO: min(100%%,Npx) falla dentro de
     grids anidados en Chromium) conserva columnas si caben y envuelve
     si no caben */
  %s {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)) !important;
  }
  /* cabeceras flex space-between: en movil sueltan el segundo elemento a
     la siguiente linea en vez de empujar la pagina */
  %s {
    flex-wrap: wrap !important;
  }
  /* los items de esos flex/grid no encogen bajo su min-content: con
     min-width 0 el texto puede partirse (overflow-wrap ya activo) */
  %s > * {
    min-width: 0 !important;
  }
  /* grids con pistas fijas px mezcladas y grids anidados que no encogen:
     columna unica en movil */
  %s, %s {
    grid-template-columns: minmax(0, 1fr) !important;
  }
}""" % (sel_list(grid_cls), sel_list(flex_cls), sel_list(flex_cls + grid_cls),
         sel_list(grid_mixto_cls), sel_list(GRID_1COL)))

# ---------- 2. TABLET 769-1024 ----------
css.append("""
/* ---------- 2. TABLET (769-1024, con sidebar visible) ---------- */
@media screen and (min-width: 769px) and (max-width: 1024px) {
  /* mata el min-width 1000px del PC (theme ingame.css lo aplica desde 769) */
  body {
    min-width: 100%% !important;
  }
  /* contenedores fluidos SIN tocar margin-left del #page (sidebar intacta) */
  #content, .content, .wrapper, #wrapper, .container, #container, .page {
    width: auto !important;
    max-width: 100%% !important;
    float: none !important;
    box-sizing: border-box !important;
  }
  /* tablas: mismo patron de scroll interno que el movil */
  table {
    width: 100%% !important;
    max-width: 100%% !important;
    display: block !important;
    overflow-x: auto !important;
    -webkit-overflow-scrolling: touch !important;
  }
  .content_page, .table569, .table519, #contentPlanet {
    max-width: 100%% !important;
    min-width: 0 !important;
    box-sizing: border-box !important;
  }
  /* clamps de pagina (la sidebar resta ~276px al ancho util) */
  %s {
    max-width: 100%% !important;
    box-sizing: border-box !important;
  }
  %s {
    min-width: 0 !important;
  }""" % (sel_list(width_cls), sel_list(minw_cls)))
if board_cls:
    css.append("""  %s {
    max-width: 100%% !important;
    overflow-x: auto !important;
    box-sizing: border-box !important;
  }""" % sel_list(board_cls))
css.append("""  #content td, #content th, #content p, #content li, #content div,
  #content span, #content h1, #content h2, #content h3, #content h4,
  #content h5, #content a, #content label, #content button {
    overflow-wrap: break-word;
  }
  body, html { box-sizing: border-box !important; }
  input, select, textarea { box-sizing: border-box !important; }
  /* grids envolventes (suelo fijo 140px) y flex con wrap tambien en tablet */
  %s {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)) !important;
  }
  %s {
    flex-wrap: wrap !important;
  }
  %s > * {
    min-width: 0 !important;
  }
  /* y en tablet, donde la sidebar deja ~544px utiles */
  %s, %s {
    grid-template-columns: minmax(0, 1fr) !important;
  }
}""" % (sel_list(grid_cls), sel_list(flex_cls), sel_list(flex_cls + grid_cls),
         sel_list(grid_mixto_cls), sel_list(GRID_1COL)))

css_text = '\n'.join(css) + '\n'
open(CSS_PATH, 'w', encoding='utf-8').write(css_text)
print('CSS generado: %s (%d lineas, %d clases width, %d min-width, %d tableros)'
      % (CSS_PATH, css_text.count('\n'), len(width_cls), len(minw_cls), len(board_cls)))

# ---------- 3. Enlace en los heads ----------
LINK = '<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/movil-override.css?v={$REV}">'
MARK = 'movil-override.css'
heads = [
    ('styles/templates/game/main.header.tpl',
     '<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/astroio-ui.css?v={$REV}">'),
    ('styles/templates/adm/overall_header.tpl', None),
    ('styles/templates/login/main.header.tpl', None),
    ('styles/templates/install/ins_header.tpl', None),
]
for path, anchor in heads:
    p = os.path.join(ROOT, path)
    txt = open(p, encoding='utf-8', errors='replace').read()
    if MARK in txt:
        print('ya enlazado: %s' % path)
        continue
    if anchor and anchor in txt:
        txt = txt.replace(anchor, anchor + '\n\t' + LINK + '\n\t<!-- v7.55: override movil/tablet SIEMPRE el ultimo de la cadena -->', 1)
    else:
        # insertar antes de </head>
        txt = txt.replace('</head>', '\t' + LINK + '\n</head>', 1)
    open(p, 'w', encoding='utf-8').write(txt)
    print('enlazado: %s' % path)

# ---------- 4. Fixes inline en plantillas ----------
FIXES = [
    ('styles/templates/adm/MultiIPs.tpl',
     'style="width:960px"', 'style="width:100%;max-width:960px"', 1),
    ('styles/templates/install/ins_header.tpl',
     '<table width="960">', '<table width="960" style="max-width:100%">', 1),
    ('styles/templates/adm/LoginPage.tpl',
     'style="width:569px;margin-top:30px;"',
     'style="width:100%;max-width:569px;margin-top:30px;"', 1),
    ('styles/templates/game/page.trader.default.tpl',
     'style="width:519px;"', 'style="width:100%;max-width:519px;"', 2),
    ('styles/templates/game/page.bugtrack.default.tpl',
     'style="min-width:424px;width:60%;"', 'style="width:60%;"', 1),
]
for path, old, new, expected in FIXES:
    p = os.path.join(ROOT, path)
    txt = open(p, encoding='utf-8', errors='replace').read()
    n = txt.count(old)
    if n == 0:
        print('AVISO: no encontrado (%d/%d): %s :: %s' % (n, expected, path, old))
        continue
    txt = txt.replace(old, new)
    open(p, 'w', encoding='utf-8').write(txt)
    print('inline fix (%d/%d): %s :: %s -> %s' % (n, expected, path.split('/')[-1], old[:40], new[:40]))
