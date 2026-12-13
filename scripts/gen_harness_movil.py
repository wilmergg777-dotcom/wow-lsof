#!/usr/bin/env python3
"""Genera el harness de auditoria movil/tablet v7.55.
Para cada plantilla con riesgos crea scripts/auditoria_movil/<nombre>.html con:
- la MISMA cadena de CSS que el juego (incluido movil-override.css, que el
  checker puede bloquear para medir el ANTES),
- los <style> embebidos VERBATIM de la plantilla,
- el markup de la plantilla con las etiquetas Smarty despojadas (foreach/if
  se despliegan una vez; scripts eliminados: el overflow es solo CSS).
Salida: HTMLs + manifest.json con la lista de paginas."""
import os, re, glob, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'auditoria_movil')
os.makedirs(OUTDIR, exist_ok=True)

CSS_CHAIN = """
<link rel="stylesheet" type="text/css" href="/styles/resource/css/base/boilerplate.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/ingame/main.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/ingame/all.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/base/jquery.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/base/jquery.fancybox.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/base/validationEngine.jquery.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/theme/gow/ingame.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/fontawesome-free-5.0.6/fontawesome-free-5.0.6/web-fonts-with-css/css/fontawesome-all.min.css?v=harness">
<link rel="stylesheet" type="text/css" href="/styles/resource/css/ingame/astroio-ui.css?v=harness">
<link id="ovr" rel="stylesheet" type="text/css" href="/styles/resource/css/ingame/movil-override.css?v=harness">
"""

SHELL_PRE = """<div id="main_header">
  <a href="#" class="mh_left">&#9664;</a>
  <div class="mh_center"><strong id="namePlanet">Planeta Principal [1:1:1]</strong><span id="newmes">3</span></div>
  <div class="mh_right">
    <button id="astroio_bell" type="button" aria-label="Mensajes">campana</button>
    <button id="astroio_nav_toggle" type="button" aria-label="Men&uacute;">menu</button>
  </div>
</div>
<div id="page"><div id="content">
"""
SHELL_POST = "</div></div>"

rx_literal = re.compile(r'\{literal\}(.*?)\{/literal\}', re.S | re.I)
rx_style = re.compile(r'<style[^>]*>(.*?)</style>', re.S | re.I)
rx_script = re.compile(r'<script[^>]*>.*?</script>', re.S | re.I)
rx_comment = re.compile(r'\{\*.*?\*\}', re.S)
rx_include = re.compile(r'^\s*\{include[^\}]*\}\s*$', re.M | re.I)
rx_nocache = re.compile(r'\{/?nocache\}', re.I)

def strip_smarty(html):
    # 0) comentarios Smarty PRIMERO (pueden contener llaves y tiras de ═)
    html = rx_comment.sub('', html)
    # 1) literal: conservar interior marcado para no tocarlo
    lits = []
    def keep(m):
        lits.append(m.group(1))
        return '\x00LIT%d\x00' % (len(lits) - 1)
    html = rx_literal.sub(keep, html)
    # 2) scripts fuera
    html = rx_script.sub('', html)
    # 3) pares de bloques: desplegar interior una vez
    for tag in ('foreach', 'for', 'section'):
        html = re.sub(r'\{' + tag + r'[^}]*\}(.*?)\{/' + tag + r'\}', r'\1', html, flags=re.S | re.I)
    html = re.sub(r'\{if\s[^}]*\}(.*?)\{/if\}', r'\1', html, flags=re.S | re.I)
    html = re.sub(r'\{block\s[^}]*\}(.*?)\{/block\}', r'\1', html, flags=re.S | re.I)
    html = re.sub(r'\{capture[^\}]*\}(.*?)\{/capture\}', '', html, flags=re.S | re.I)
    # 4) cualquier etiqueta Smarty restante
    html = re.sub(r'\{[^{}]*\}', '', html)
    # 5) comentarios Smarty ya fuera; includes; nocache
    html = rx_include.sub('', html)
    html = rx_nocache.sub('', html)
    # 6) devolver literales
    def back(m):
        return lits[int(m.group(1))]
    html = re.sub(r'\x00LIT(\d+)\x00', back, html)
    return html

def page_name(rel):
    return re.sub(r'[^a-z0-9._-]', '_', rel.replace('styles/templates/', ''))[:-4] + '.html'

pages = []
for f in sorted(glob.glob(ROOT + '/styles/templates/**/*.tpl', recursive=True)):
    rel = os.path.relpath(f, ROOT)
    txt = open(f, encoding='utf-8', errors='replace').read()
    own_styles = '\n'.join(m.group(0) for m in rx_style.finditer(txt))
    has_table = '<table' in txt.lower()
    is_page = '/page.' in rel or '/ins_' in rel or 'Admin' in rel or '/error' in rel
    if not (own_styles or has_table) and not is_page:
        continue
    body = strip_smarty(txt)
    body = re.sub(r'<style[^>]*>.*?</style>', '', body, flags=re.S | re.I)
    # el markup incrustado NO debe traer meta/titulo ni duplicar envolturas:
    # un <meta viewport> propio pisaria el viewport del contexto Playwright
    body = re.sub(r'<meta[^>]*>', '', body, flags=re.I)
    body = re.sub(r'<title[^>]*>.*?</title>', '', body, flags=re.S | re.I)
    body = re.sub(r'</?html[^>]*>|</?head[^>]*>|</?body[^>]*>', '', body, flags=re.I)
    # rutas relativas de <link>/<img> del tpl: en produccion las paginas viven
    # en la raiz; en el harness viven en /scripts/auditoria_movil/ -> absolutas
    body = body.replace('href="styles/', 'href="/styles/').replace('src="styles/', 'src="/styles/')
    if not body.strip():
        continue
    name = page_name(rel)
    # los FRAGMENTOS (main.*, footer, shared.*, layout.*) en produccion no
    # viven dentro de #page (topnav, raport, popups): medirlos sin el shell
    # con margin-left de la sidebar, que los haria desbordar en falso
    es_fragmento = re.search(r'/(main\.|footer\.|shared\.|layout\.)', rel)
    if es_fragmento:
        cuerpo = body
    else:
        cuerpo = SHELL_PRE + body + SHELL_POST
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{rel}</title>
{CSS_CHAIN}
<!-- estilos EMBEBIDOS de {rel} -->
{own_styles}
</head><body class="full">
{cuerpo}
</body></html>"""
    open(os.path.join(OUTDIR, name), 'w', encoding='utf-8').write(html)
    pages.append({'tpl': rel, 'html': 'scripts/auditoria_movil/' + name})

json.dump(pages, open(os.path.join(OUTDIR, 'manifest.json'), 'w'), indent=1)
print('harness: %d paginas en %s' % (len(pages), OUTDIR))
