// Verificacion de la vista movil AstroIO con los CSS REALES del juego.
// Uso: NODE_PATH=$(npm root -g) node movil_check.js antes|despues
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const ETIQUETA = process.argv[2] || 'antes';
const SALIDA = path.join(__dirname, 'resultados');
fs.mkdirSync(SALIDA, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const resultados = {};

  // Contexto MOVIL real: iPhone-ish 390x844, touch, DPR 3
  const mov = await browser.newContext({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 3,
    userAgent: 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36 AstroIOMobile/1.0'
  });
  const pm = await mov.newPage();
  const erroresMovil = [];
  pm.on('console', m => { if (m.type() === 'error') erroresMovil.push(m.text()); });
  pm.on('pageerror', e => erroresMovil.push(String(e)));
  await pm.goto('http://127.0.0.1:8010/scripts/movil_harness.html', { waitUntil: 'load' });
  await pm.waitForTimeout(600);
  resultados.movil = await pm.evaluate(() => window.__recolectar());
  await pm.screenshot({ path: path.join(SALIDA, `movil-${ETIQUETA}-390.png`), fullPage: true });

  // Contexto DESKTOP: 1440x900 — el ordenador NO debe cambiar
  const desk = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const pd = await desk.newPage();
  await pd.goto('http://127.0.0.1:8010/scripts/movil_harness.html', { waitUntil: 'load' });
  await pd.waitForTimeout(600);
  resultados.desktop = await pd.evaluate(() => window.__recolectar());
  await pd.screenshot({ path: path.join(SALIDA, `desktop-${ETIQUETA}-1440.png`), fullPage: true });

  // Vista horizontal estrecha (regresion tipica)
  const mov2 = await browser.newContext({
    viewport: { width: 360, height: 740 },
    isMobile: true,
    hasTouch: true,
    deviceScaleFactor: 3
  });
  const pm2 = await mov2.newPage();
  await pm2.goto('http://127.0.0.1:8010/scripts/movil_harness.html', { waitUntil: 'load' });
  await pm2.waitForTimeout(600);
  resultados.movil360 = await pm2.evaluate(() => window.__recolectar());
  await pm2.screenshot({ path: path.join(SALIDA, `movil-${ETIQUETA}-360.png`), fullPage: true });

  resultados.erroresJsMovil = erroresMovil;
  fs.writeFileSync(path.join(SALIDA, `${ETIQUETA}.json`), JSON.stringify(resultados, null, 2));
  console.log(JSON.stringify(resultados, null, 2));
  await browser.close();
})().catch(e => { console.error('FALLO:', e); process.exit(1); });
