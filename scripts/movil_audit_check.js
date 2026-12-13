// Auditoria movil/tablet v7.55: mide overflow horizontal de TODAS las
// paginas del harness (288) en 5 anchos. Modo ANTES: bloquea
// movil-override.css para medir el estado previo con el mismo codigo.
// Uso: NODE_PATH=$(npm root -g) node scripts/movil_audit_check.js antes|despues
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const MODO = process.argv[2] || 'despues';
const SALIDA = path.join(__dirname, 'resultados');
fs.mkdirSync(SALIDA, { recursive: true });
const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, 'auditoria_movil/manifest.json'), 'utf8'));
const BASE = 'http://127.0.0.1:8010/';

const VISTAS = [
  { w: 360, mov: true }, { w: 390, mov: true }, { w: 768, mov: true },
  { w: 820, mov: false }, { w: 1024, mov: false }, { w: 1440, mov: false },
];

const MEDIR = () => {
  const ov = [];
  const root = document.scrollingElement || document.documentElement;
  const pageOver = root.scrollWidth - root.clientWidth;
  if (pageOver > 1) ov.push({ el: ':page', over: pageOver });
  const vw = root.clientWidth;
  const malos = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 2 && r.right > vw + 1 && r.left >= 0) {
      // ignorar si un ancestro tiene overflow-x scroll (se desplaza por dentro)
      let p = el.parentElement, contenido = false;
      while (p && p !== document.body) {
        const s = getComputedStyle(p);
        if (/(auto|scroll)/.test(s.overflowX)) { contenido = true; break; }
        p = p.parentElement;
      }
      if (!contenido) malos.push({ el: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(/\s+/).slice(0, 3).join('.') : ''), over: Math.round(r.right - vw) });
    }
  });
  malos.sort((a, b) => b.over - a.over);
  return { pageOver: Math.round(pageOver), malos: malos.slice(0, 5) };
};

(async () => {
  const browser = await chromium.launch();
  const fallos = {};
  let n = 0;
  for (const v of VISTAS) {
    const ctx = await browser.newContext({
      viewport: { width: v.w, height: 800 },
      isMobile: v.mov, hasTouch: v.mov,
      deviceScaleFactor: v.mov ? 2 : 1,
    });
    const pg = await ctx.newPage();
    if (MODO === 'antes') {
      await pg.route('**/movil-override.css*', r => r.abort());
    }
    fallos[v.w] = {};
    for (const p of manifest) {
      try {
        await pg.goto(BASE + p.html, { waitUntil: 'domcontentloaded', timeout: 15000 });
        await pg.waitForTimeout(30);
        const r = await pg.evaluate(MEDIR);
        if (r.pageOver > 1) fallos[v.w][p.tpl] = r;
      } catch (e) {
        fallos[v.w][p.tpl] = { pageOver: -1, malos: [], err: String(e).slice(0, 80) };
      }
      n++;
    }
    await ctx.close();
    const k = Object.keys(fallos[v.w]).length;
    console.log(`[${v.w}px${v.mov ? ' movil' : ' desk'}] paginas con overflow: ${k}/${manifest.length}`);
  }
  fs.writeFileSync(path.join(SALIDA, `overflow-${MODO}.json`), JSON.stringify(fallos, null, 1));
  console.log(`paginas medidas: ${n} (x${VISTAS.length} anchos) -> resultados/overflow-${MODO}.json`);
  await browser.close();
})().catch(e => { console.error('FALLO:', e); process.exit(1); });
