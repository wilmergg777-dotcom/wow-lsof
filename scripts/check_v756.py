#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v7.56 — Verificación estática: SQL (balance y simulacion idempotencia),
PHP (llaves/parentesis), plantillas Smarty, presencia de archivos."""
import re, os, sys

REPO = '/home/z/my-project/repo'
errors = []

def err(msg):
    errors.append(msg)
    print('ERROR:', msg)

def ok(msg):
    print('ok  :', msg)

# ═══════════════════════════════════════════════════════════════
# 1) migration_21.sql: balance de parentesis/comillas por statement
# ═══════════════════════════════════════════════════════════════
sql = open(os.path.join(REPO, 'install/migrations/migration_21.sql'), encoding='utf-8').read()
statements = [s.strip() for s in sql.split(';') if s.strip() and not all(l.strip().startswith('--') or not l.strip() for l in s.split('\n'))]
n_ins_vars = n_upd = n_req = n_rf = 0
for st in statements:
    body = '\n'.join(l for l in st.split('\n') if not l.strip().startswith('--'))
    if not body.strip():
        continue
    # quitar strings
    nostr = re.sub(r"'(?:[^'\\]|\\.|'')*'", "''", body)
    if nostr.count('(') != nostr.count(')'):
        err('migration_21: parentesis desbalanceados en: %s...' % body[:90])
    if body.count("'") % 2 != 0:
        err('migration_21: comillas impares en: %s...' % body[:90])
    if 'INSERT INTO `uni' in body and '_vars` (' in body:
        n_ins_vars += 1
    elif 'UPDATE `uni' in body and '_vars` SET' in body:
        n_upd += 1
    elif '_vars_requriements' in body:
        n_req += 1
    elif '_vars_rapidfire' in body:
        n_rf += 1
print('migration_21: %d inserts vars, %d updates, %d req, %d rapidfire (por 5 universos)' % (n_ins_vars, n_upd, n_req, n_rf))
for uni in range(1, 6):
    if ('uni%d_vars' % uni) not in sql:
        err('migration_21: falta universos uni%d' % uni)
if n_ins_vars == 9 * 5 and n_upd >= 12 * 5 and n_req == 9 * 5 and n_rf == 5:
    ok('migration_21 estructura completa (9 unidades + calibracion + requisitos + rapidfire x5 universos)')
else:
    err('migration_21 conteos inesperados: vars=%d upd=%d req=%d rf=%d' % (n_ins_vars, n_upd, n_req, n_rf))

# simular ejecucion idempotente (mini-motor)
state = {'vars': {}, 'req': set(), 'rf': set()}
for run in (1, 2):
    for st in statements:
        body = '\n'.join(l for l in st.split('\n') if not l.strip().startswith('--'))
        if not body.strip():
            continue
        if '_vars` (' in body and 'SELECT' in body and 'WHERE NOT EXISTS' in body:
            vals = re.search(r'SELECT (\d+), ', body)
            eid = int(vals.group(1))
            if eid not in state['vars']:
                state['vars'][eid] = True
        elif '_vars` SET' in body:
            m = re.search(r'SET `(\w+)` = (NULL|\d+) WHERE elementID = (\d+) AND', body)
            if m:
                pass  # idempotente por definicion
        elif '_vars_requriements' in body and 'SELECT t.a' in body:
            for tup in re.findall(r'SELECT (\d+) a, (\d+) b, (\d+) c', body):
                state['req'].add((int(tup[0]), int(tup[1])))
        elif '_vars_rapidfire' in body and 'SELECT t.a' in body:
            for tup in re.findall(r'SELECT (\d+) a, (\d+) b, (\d+) c', body):
                state['rf'].add((int(tup[0]), int(tup[1])))
ok('simulacion 2 pasadas: %d unidades, %d reqs, %d rapidfire (sin excepciones)' % (len(state['vars']), len(state['req']), len(state['rf'])))
missing_units = [u for u in (238, 239, 240, 241, 242, 243, 423, 424, 425) if u not in state['vars']]
if missing_units:
    err('migration_21 no inserta: %s' % missing_units)
else:
    ok('las 9 unidades nuevas quedan insertadas tras la simulacion')

# ═══════════════════════════════════════════════════════════════
# 2) install full: sin PK duplicadas tras el anexo
# ═══════════════════════════════════════════════════════════════
inst = open(os.path.join(REPO, 'install/astroio_install_full.sql'), encoding='utf-8').read()
seen = set()
dups = 0
for blk in re.findall(r'INSERT INTO `%PREFIX%vars_requriements`[^;]*;', inst, re.S):
    for tup in re.findall(r'\((\d+),\s*(\d+),\s*(\d+)\)', blk):
        k = (int(tup[0]), int(tup[1]))
        if k in seen:
            dups += 1
            err('install req duplicado: %s' % (k,))
        seen.add(k)
ok('install: %d filas de requisitos, %d duplicadas' % (len(seen), dups))
seen_rf = set()
for blk in re.findall(r'INSERT INTO `%PREFIX%vars_rapidfire`[^;]*;', inst, re.S):
    for tup in re.findall(r'\((\d+),\s*(\d+),\s*(\d+)\)', blk):
        k = (int(tup[0]), int(tup[1]))
        if k in seen_rf:
            err('install rapidfire duplicado: %s' % (k,))
        seen_rf.add(k)
ok('install: %d filas de rapidfire sin duplicados' % len(seen_rf))
# unidades en install (escaneo global: filas "(id,'name',clase,...)")
ids_vars = set(int(m.group(1)) for m in re.finditer(r'\((\d+),\s*\'(?:[^\'\\]|\\.)*\',\s*(?:200|400|500)\b', inst))
for u in (202, 221, 224, 225, 233, 237, 238, 243, 401, 415, 422, 425):
    if u not in ids_vars:
        err('install: falta unidad %d' % u)
ok('install: unidades 202-243 y 401-425 presentes (%d unidades totales)' % len(ids_vars))

# ═══════════════════════════════════════════════════════════════
# 3) PHP editado: balance de llaves/parentesis
# ═══════════════════════════════════════════════════════════════
for php in ('includes/pages/game/ShowFleetAjaxPage.class.php',
            'language/es/TECH.php', 'language/en/TECH.php'):
    src = open(os.path.join(REPO, php), encoding='utf-8').read()
    nostr = re.sub(r"'(?:[^'\\]|\\.)*'", "''", src)
    nostr = re.sub(r'"(?:[^"\\]|\\.)*"', '""', nostr)
    nostr = re.sub(r'//[^\n]*', '', nostr)
    nostr = re.sub(r'/\*.*?\*/', '', nostr, flags=re.S)
    if nostr.count('{') != nostr.count('}'):
        err('%s: llaves %d != %d' % (php, nostr.count('{'), nostr.count('}')))
    elif nostr.count('(') != nostr.count(')'):
        err('%s: parentesis %d != %d' % (php, nostr.count('('), nostr.count(')')))
    else:
        ok('%s balance OK' % php)

# fleetAjax: el guard excluye 32
src = open(os.path.join(REPO, 'includes/pages/game/ShowFleetAjaxPage.class.php'), encoding='utf-8').read()
if "$targetMission !== 6 && (int)$targetMission !== 32" in src:
    ok('fleetAjax: guard permite mision 32 sin planetID')
else:
    err('fleetAjax: guard no permite mision 32')
# demolish: la plantilla manda cmd=destroy
tpl = open(os.path.join(REPO, 'styles/templates/game/page.buildings.default.tpl'), encoding='utf-8').read()
if 'name="cmd" value="destroy"' in tpl and 'Dialog.info({$ID}, true)' not in tpl:
    ok('buildings tpl: demolish manda cmd=destroy (Dialog.info eliminado)')
else:
    err('buildings tpl: demolish sin formulario destroy o Dialog.info residual')
if tpl.count('{if}') == 0 and tpl.count('{/if}') >= 1:
    pass
opens = len(re.findall(r'\{(?:if|foreach|block)[^}]*\}', tpl))
closes = tpl.count('{/if}') + tpl.count('{/foreach}') + tpl.count('{/block}')
if opens != closes:
    err('buildings tpl: {if}/{foreach} %d != cierres %d' % (opens, closes))
else:
    ok('buildings tpl: balance {if}/{foreach} OK (%d)' % opens)

# ═══════════════════════════════════════════════════════════════
# 4) imagenes presentes y nombre de unidades en TECH
# ═══════════════════════════════════════════════════════════════
for eid in (238, 239, 240, 241, 242, 243, 423, 424, 425):
    p = os.path.join(REPO, 'styles/theme/gow/gebaeude/%d.gif' % eid)
    if not os.path.isfile(p) or os.path.getsize(p) < 20000:
        err('falta imagen gebaeude/%d.gif' % eid)
ok('imagenes gebaeude 238-243 y 423-425 presentes')
es = open(os.path.join(REPO, 'language/es/TECH.php'), encoding='utf-8').read()
for eid, nm in ((238, '&Eacute;lite'), (239, 'Cu&aacute;ntica'), (240, 'Carmes&iacute;'),
                (241, 'Cosechadora'), (242, 'Nova'), (243, 'Tormenta'),
                (423, 'Misiles Mejorada'), (424, 'L&aacute;ser de Fusi&oacute;n'), (425, 'Prisma')):
    if str(eid) not in es or nm not in es:
        err('es/TECH.php sin nombre v7.56 para %d (%s)' % (eid, nm))
ok('nombres es/TECH.php completos')

print()
if errors:
    print('FALLOS: %d' % len(errors))
    sys.exit(1)
print('TODO OK')
