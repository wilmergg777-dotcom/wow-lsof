#!/usr/bin/env python3
"""Auditoria estatica de riesgos de vista movil/tablet en AstroIO (XNova).
Escanear: plantillas .tpl (anchos fijos inline, tablas, nowrap) y la cadena
CSS real del juego (anchos px fijos fuera de media queries, breakpoints
existentes, grids sin minmax(0,1fr)). Salida: reporte legible + JSON."""
import re, os, json, glob
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)

# Cadena CSS real del juego (orden de main.header.tpl)
GAME_CSS = [
    'styles/resource/css/base/boilerplate.css',
    'styles/resource/css/ingame/main.css',
    'styles/resource/css/ingame/all.css',
    'styles/resource/css/base/jquery.css',
    'styles/resource/css/base/jquery.fancybox.css',
    'styles/resource/css/base/validationEngine.jquery.css',
    'styles/theme/gow/ingame.css',
    'styles/resource/css/ingame/astroio-ui.css',
    'styles/resource/css/ingame/unified.css',          # lo carga 1 tpl
    'styles/theme/gow/war/war3d.css',                  # cargado por tpls war
    'styles/theme/gow/war/war3d-adapt.css',
]
LOGIN_CSS = [
    'styles/theme/gow/ultimate/css/style.css',
    'styles/theme/gow/ultimate/css/login.css',
    'styles/theme/gow/ultimate/css/fonts.css',
]

tpl_files = sorted(glob.glob(ROOT + '/styles/templates/**/*.tpl', recursive=True))

# ---------- 1. Escaneo de plantillas ----------
tpl_hazards = {}           # file -> list of issues
cls_usage = defaultdict(set)  # class name -> set of template files
WIDTH_MIN = 340            # umbral: mayor que la pantalla movil mas pequena usable

rx_inline_w = re.compile(r'style="([^"]*)"', re.I)
rx_w_decl = re.compile(r'(min-width|max-width|width)\s*:\s*(\d+(?:\.\d+)?)px', re.I)
rx_w_attr = re.compile(r'width="(\d{3,})"')
rx_class = re.compile(r'class="([^"]+)"')
rx_nowrap = re.compile(r'white-space\s*:\s*nowrap', re.I)

for f in tpl_files:
    rel = os.path.relpath(f, ROOT)
    try:
        txt = open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    issues = []
    for m in rx_inline_w.finditer(txt):
        for d in rx_w_decl.finditer(m.group(1)):
            prop, px = d.group(1).lower(), float(d.group(2))
            if px > WIDTH_MIN and prop in ('width', 'min-width'):
                issues.append(('inline-%s' % prop, int(px), m.group(0)[:120]))
    for m in rx_w_attr.finditer(txt):
        px = int(m.group(1))
        if px > WIDTH_MIN:
            issues.append(('attr-width', px, txt[max(0, m.start()-40):m.end()+40].replace('\n', ' ')[:120]))
    n_tables = len(re.findall(r'<table', txt, re.I))
    if n_tables:
        issues.append(('table', n_tables, ''))
    for m in rx_nowrap.finditer(txt):
        ctx = txt[max(0, m.start()-80):m.end()+40].replace('\n', ' ')
        issues.append(('inline-nowrap', 0, ctx[:140]))
    if issues:
        tpl_hazards[rel] = issues
    for m in rx_class.finditer(txt):
        for c in m.group(1).split():
            cls_usage[c].add(rel)

# ---------- 2. Escaneo de CSS ----------
rx_decl_w = re.compile(r'(^|[;{\s])(min-)?width\s*:\s*(\d+(?:\.\d+)?)px', re.I)
rx_grid = re.compile(r'grid-template-columns\s*:\s*([^;]+);')
rx_media = re.compile(r'@media([^{]+)')

def parse_blocks(txt):
    """Divide CSS en bloques: lista de (header, body).
    header = texto antes de '{'; body = contenido entre llaves (nivel top)."""
    out = []
    depth = 0
    block_start = 0   # inicio del texto del header del bloque actual
    header = ''
    header_start = 0
    i = 0; n = len(txt)
    while i < n:
        c = txt[i]
        if c == '{':
            if depth == 0:
                header = txt[block_start:i].strip()
                header_start = i
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                body = txt[header_start + 1:i]
                out.append((header, body))
                block_start = i + 1
        i += 1
    return out

def walk(txt, media=None, rules=None):
    if rules is None:
        rules = []
    for header, body in parse_blocks(txt):
        if header.startswith('@media'):
            m = rx_media.match(header)
            cond = (m.group(1) if m else header[6:]).strip()
            walk(body, cond, rules)
        elif header.startswith('@'):
            continue  # keyframes/font-face
        else:
            rules.append((header, body, media))
    return rules

css_report = {}
for rel in GAME_CSS + LOGIN_CSS:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        css_report[rel] = {'missing': True}
        continue
    txt = re.sub(r'/\*.*?\*/', '', open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
    rules = walk(txt)
    wide_top = []      # (selector, prop, px)
    nowrap = 0
    grids_bad = []     # grids con columnas fijas sin minmax
    media_qs = defaultdict(int)
    for sel, decls, media in rules:
        sel = ' '.join(sel.split())
        if media:
            media_qs[media] += 1
        for m in rx_decl_w.finditer(decls):
            prop = ('min-width' if m.group(2) else 'width')
            px = float(m.group(3))
            if px > WIDTH_MIN and not media:
                wide_top.append((sel, prop, int(px)))
        if 'nowrap' in decls:
            nowrap += 1
        for m in rx_grid.finditer(decls):
            cols = m.group(1)
            if re.search(r'\b\d{3,}px\b', cols) or (cols.count('px') and 'minmax' not in cols and 'auto' not in cols and '%' not in cols):
                if not media:
                    grids_bad.append((sel, cols.strip()[:100]))
    css_report[rel] = {
        'wide_top': wide_top, 'nowrap': nowrap, 'grids_bad': grids_bad,
        'media_qs': dict(media_qs), 'n_rules': len(rules),
    }

# ---------- 3. Cross-reference: clases de reglas anchas <-> tpls que las usan ----------
xref = []
for rel, rep in css_report.items():
    if rep.get('missing'):
        continue
    for sel, prop, px in rep['wide_top']:
        classes = set(re.findall(r'\.([A-Za-z0-9_-]+)', sel))
        ids = set(re.findall(r'#([A-Za-z0-9_-]+)', sel))
        used = set()
        for c in classes:
            used |= cls_usage.get(c, set())
        for iid in ids:
            for f, s in cls_usage.items():
                pass
        tag = '%s:%s=%dpx' % (os.path.basename(rel), prop, px)
        xref.append((tag, sel[:90], sorted(used)[:6], len(used)))

# ---------- 4. Reporte ----------
lines = []
lines.append('=' * 70)
lines.append('AUDITORIA MOVIL/TABLET — ASTROIO (estatica)')
lines.append('=' * 70)
lines.append('\n### 1. PLANTILLAS CON RIESGOS (%d de %d)' % (len(tpl_hazards), len(tpl_files)))
for f, iss in sorted(tpl_hazards.items(), key=lambda kv: -len(kv[1])):
    lines.append('\n-- %s (%d)' % (f, len(iss)))
    seen = set()
    for kind, val, ctx in iss:
        k = '%s:%s' % (kind, val)
        if k in seen:
            continue
        seen.add(k)
        lines.append('   [%s %s] %s' % (kind, val, ctx[:110]))

lines.append('\n\n### 2. CSS: ANCHOS FIJOS > %dpx FUERA DE @media (top-level)' % WIDTH_MIN)
for rel, rep in css_report.items():
    if rep.get('missing'):
        lines.append('\n-- %s  (NO EXISTE)' % rel)
        continue
    lines.append('\n-- %s  (%d reglas, %d anchos fijos grandes, %d nowrap, %d grids sin minmax)'
                 % (rel, rep['n_rules'], len(rep['wide_top']), rep['nowrap'], len(rep['grids_bad'])))
    for sel, prop, px in sorted(rep['wide_top'], key=lambda t: -t[2])[:25]:
        lines.append('   %s %s=%dpx  :: %s' % (prop, px, px, sel))
    for sel, cols in rep['grids_bad'][:15]:
        lines.append('   GRID %s :: %s' % (sel, cols))
    lines.append('   MEDIA: ' + '; '.join('%s(%d)' % (k.replace('\n', ' ').strip(), v) for k, v in sorted(rep['media_qs'].items())))

lines.append('\n\n### 3. CROSS-REFERENCE regla-ancha -> plantillas que usan esa clase (top 60)')
for tag, sel, used, nu in sorted(xref, key=lambda t: -t[3])[:60]:
    lines.append('\n[%s] usado por %d tpls' % (tag, nu))
    lines.append('   sel: %s' % sel)
    if used:
        lines.append('   tpls: %s' % ', '.join(u.split('/')[-1] for u in used))

rep = '\n'.join(lines)
open(OUT + '/audit_movil.txt', 'w', encoding='utf-8').write(rep)
json.dump({'tpl_hazards': {k: v for k, v in tpl_hazards.items()},
           'css': {k: v for k, v in css_report.items()}},
          open(OUT + '/audit_movil.json', 'w'), default=str, indent=1)
print(rep[:3500])
print('\n...reporte completo: %s/audit_movil.txt (%d lineas)' % (OUT, len(lines)))
