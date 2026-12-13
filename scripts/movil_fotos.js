// Capturas de control visual v7.55 (movil/tablet/PC) sobre 3 paginas.
// Uso: NODE_PATH=$(npm root -g) node scripts/movil_fotos.js antes|final
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
const MODO = process.argv[2] || 'final';
const SALIDA = path.join(__dirname, 'resultados');
fs.mkdirSync(SALIDA, { recursive: true });
const U = 'http://127.0.0.1:8010/';
const PAGS = [
  ['market', 'scripts/auditoria_movil/game_page.market.default.html'],
  ['messages', 'scripts/auditoria_movil/game_page.messages.default.html'],
  ['overview', 'scripts/auditoria_movil/game_page.overview.default.html'],
];
(async () => {
  const b = await chromium.launch();
  for (const [nombre, ruta] of PAGS) {
    for (const [ancho, mov] of [[390, true], [820, false], [1440, false]]) {
      const ctx = await b.newContext({ viewport: { width: ancho, height: 844 }, isMobile: mov, hasTouch: mov });
      const p = await ctx.newPage();
      if (MODO === 'antes') await p.route('**/movil-override.css*', r => r.abort());
      await p.goto(U + ruta, { waitUntil: 'networkidle', timeout: 15000 }).catch(() => {});
      await p.waitForTimeout(300);
      await p.screenshot({ path: path.join(SALIDA, `${MODO}-${nombre}-${ancho}.png`), fullPage: false });
      await ctx.close();
    }
  }
  console.log('capturas', MODO, 'listas en scripts/resultados/');
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
