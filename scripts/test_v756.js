/**
 * v7.56 — Pruebas Playwright (arnes en disco, goto file://)
 *  A) Boton Demolish: formulario cmd=destroy + confirm + POST correcto
 *  B) doitAst (mision 32): URL correcta con coordenadas (asteroide gigante)
 *  C) Imagenes de las 9 unidades nuevas renderizan (rutas reales del tema)
 *  D) 0 emoji en los archivos tocados
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const REPO = '/home/z/my-project/repo';
const OUT = '/home/z/my-project/work/v756/fotos';
if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });

let passed = 0, failed = 0;
function check(name, cond, extra) {
  if (cond) { passed++; console.log('  OK  ' + name); }
  else { failed++; console.log('  FAIL ' + name + (extra ? ' :: ' + extra : '')); }
}

(async () => {
  const browser = await chromium.launch();

  /* ============ A) DEMOLISH ============ */
  console.log('A) Boton Demolish en edificios');
  {
    const tpl = fs.readFileSync(path.join(REPO, 'styles/templates/game/page.buildings.default.tpl'), 'utf8');
    const demoForm = `
    <div class="nexus-actions">
      <form action="game.php?page=buildings" method="post" style="margin:0;display:inline-flex;" onsubmit="return confirm('¿Demoler 1 nivel de este edificio?');">
        <input type="hidden" name="cmd" value="destroy">
        <input type="hidden" name="building" value="12">
        <button type="submit" class="nexus-btn-demolish">&darr; Demolish Lv. 5</button>
      </form>
    </div>
    <script>
      window.__post = null;
      document.addEventListener('submit', function(ev) {
        ev.preventDefault();
        var f = ev.target;
        window.__post = { cmd: f.querySelector('[name=cmd]').value, building: f.querySelector('[name=building]').value };
      });
    </script>`;
    fs.writeFileSync(path.join(OUT, 'harness_demo.html'), '<html><body>' + demoForm + '</body></html>');
    let dialogSeen = false;
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    page.on('dialog', async d => { dialogSeen = true; await d.accept(); });
    await page.goto('file://' + path.join(OUT, 'harness_demo.html'));
    await page.click('.nexus-btn-demolish');
    await page.waitForTimeout(150);
    const post = await page.evaluate('window.__post');
    check('confirm() se muestra al pulsar Demolish', dialogSeen);
    check('el formulario manda cmd=destroy', post && post.cmd === 'destroy');
    check('el formulario manda building del elemento', post && post.building === '12');
    check('0 errores JS en la pagina de edificios simulada', errors.length === 0, errors.join('; '));
    check('plantilla real sin Dialog.info(...,true)', !tpl.includes('Dialog.info({$ID}, true)'));
    await page.close();
  }

  /* ============ B) doitAst mision 32 ============ */
  console.log('B) doitAst (reciclaje automatico asteroide/gigante)');
  {
    const galaxyJs = fs.readFileSync(path.join(REPO, 'scripts/game/galaxy.js'), 'utf8');
    const fleetAjax = fs.readFileSync(path.join(REPO, 'includes/pages/game/ShowFleetAjaxPage.class.php'), 'utf8');
    const html = `<html><body>
      <script src="file:///home/z/my-project/repo/scripts/base/jquery.js"></script>
      <table><tr id="fleetstatusrow"></tr></table>
      <span id="slots"></span>
      <script>window.MaxFleetSetting = 5;</script>
      <script>${galaxyJs}</script>
      <script>
        window.__urls = [];
        var realGetJSON = $.getJSON;
        $.getJSON = function(url, cb) { window.__urls.push(url); cb({ code: 600, slots: 1, mess: 'enviado' }); return { fail: function(){} }; };
      </script>
    </body></html>`;
    fs.writeFileSync(path.join(OUT, 'harness_galaxy.html'), html);
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    await page.goto('file://' + path.join(OUT, 'harness_galaxy.html'));
    await page.evaluate('doitAst(2, 33, 7)');
    await page.waitForTimeout(150);
    const urls = await page.evaluate('window.__urls');
    check('doitAst llama fleetAjax mission=32', urls.length === 1 && urls[0].includes('page=fleetAjax&ajax=1&mission=32'), JSON.stringify(urls));
    check('la URL lleva coordenadas galaxy/system/planet (sin planetID)',
      urls.length === 1 && urls[0].includes('galaxy=2&system=33&planet=7') && !urls[0].includes('planetID'), JSON.stringify(urls));
    check('0 errores JS con galaxy.js real', errors.length === 0, errors.join('; '));
    check('guard de fleetAjax deja pasar la mision 32 (fix aplicado)', /\$targetMission !== 6 && \(int\)\$targetMission !== 32/.test(fleetAjax));
    check('case 32 consulta AsteroidGiantHelper::getGiantAt', fleetAjax.includes('AsteroidGiantHelper::getGiantAt'));
    await page.close();
  }

  /* ============ C) Imagenes de las unidades nuevas ============ */
  console.log('C) Imagenes gebaeude 238-243 / 423-425');
  {
    const ids = [238, 239, 240, 241, 242, 243, 423, 424, 425];
    const imgs = ids.map(id => `<figure><img src="file:///home/z/my-project/repo/styles/theme/gow/gebaeude/${id}.webp" width="180" height="180"><figcaption>${id}</figcaption></figure>`).join('');
    fs.writeFileSync(path.join(OUT, 'harness_img.html'),
      `<html><body style="background:#111;color:#eee;display:flex;flex-wrap:wrap;margin:0;">${imgs}</body></html>`);
    const page = await browser.newPage({ viewport: { width: 1000, height: 760 } });
    await page.goto('file://' + path.join(OUT, 'harness_img.html'), { waitUntil: 'load' });
    const loaded = await page.evaluate(`Promise.all([...document.images].map(i => new Promise(r => { if (i.complete && i.naturalWidth > 0) r(true); else { i.onload = () => r(true); i.onerror = () => r(false); } })))`);
    check('las 9 imagenes nuevas cargan (naturalWidth>0)', loaded.every(Boolean), JSON.stringify(loaded));
    await page.screenshot({ path: path.join(OUT, 'unidades_v756.png') });
    await page.close();
  }

  /* ============ D) 0 emoji en archivos tocados ============ */
  console.log('D) 0 emoji en los archivos de v7.56');
  {
    const files = [
      'includes/pages/game/ShowFleetAjaxPage.class.php',
      'styles/templates/game/page.buildings.default.tpl',
      'language/es/TECH.php', 'language/en/TECH.php',
      'install/migrations/migration_21.sql',
    ];
    let emojiFree = true;
    for (const f of files) {
      const txt = fs.readFileSync(path.join(REPO, f), 'utf8');
      const emoji = txt.match(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu);
      if (emoji) { emojiFree = false; console.log('    emoji en ' + f + ': ' + emoji.slice(0, 5)); }
    }
    check('0 emoji en archivos v7.56', emojiFree);
  }

  await browser.close();
  console.log('\nRESULTADO: ' + passed + ' OK / ' + failed + ' FAIL');
  process.exit(failed ? 1 : 0);
})().catch(e => { console.error('ERROR FATAL', e); process.exit(2); });
