// Depura UNA pagina del harness: lista los elementos que extienden el
// scrollWidth (incluye left<0 y sin excluir scroll containers).
// Uso: NODE_PATH=$(npm root -g) node scripts/movil_debug_page.js <url> <ancho>
const { chromium } = require('playwright');
const url = process.argv[2];
const w = parseInt(process.argv[3] || '360', 10);

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: w, height: 800 }, isMobile: true, hasTouch: true });
  const pg = await ctx.newPage();
  await pg.goto(url, { waitUntil: 'domcontentloaded' });
  await pg.waitForTimeout(120);
  const r = await pg.evaluate(() => {
    const root = document.scrollingElement;
    const vw = root.clientWidth;
    const out = [];
    document.querySelectorAll('body *').forEach(el => {
      const rc = el.getBoundingClientRect();
      if (rc.width > 2 && (rc.right > vw + 1 || rc.left < -1)) {
        const cs = getComputedStyle(el);
        out.push({
          el: el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className ? '.' + el.className.split(/\s+/).slice(0, 4).join('.') : ''),
          left: Math.round(rc.left), right: Math.round(rc.right), width: Math.round(rc.width),
          pos: cs.position, disp: cs.display, wcss: cs.width, mw: cs.maxWidth,
          chain: (() => { let s = [], p = el.parentElement; while (p && p !== document.body) { s.unshift(p.tagName.toLowerCase() + (p.className && typeof p.className === 'string' ? '.' + p.className.split(/\s+/).slice(0, 2).join('.') : '')); p = p.parentElement; } return s.join(' > '); })()
        });
      }
    });
    out.sort((a, b) => Math.max(b.right, 0) - Math.max(a.right, 0));
    return { vw, scrollW: root.scrollWidth, clientW: root.clientWidth, top: out.slice(0, 12) };
  });
  console.log(JSON.stringify(r, null, 1));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
