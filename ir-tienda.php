<?php
/**
 * Ir a la tienda — verifica la conexión del usuario antes de mostrar la URL pública.
 *
 * Si el navegador del usuario NO tiene conexión a Internet, NO se le muestra
 * la URL de la tienda: se le pide que verifique su conexión.
 *
 * Si SÍ tiene conexión, se le revela la URL y un botón para entrar.
 *
 * La URL pública de la tienda se configura en Administración → Anti-bot
 * (o el valor por defecto: https://astroio.duckdns.org/violetero/index.php).
 */
require_once __DIR__ . '/includes/auth.php';
$u = current_user();
$page_title = 'Ir a la tienda — ' . SITE_NAME;

// URL pública de la tienda (configurable por el admin; por defecto la conocida)
$tiendaUrl = setting_get('tienda_url_publica', 'https://astroio.duckdns.org/violetero/index.php');

include __DIR__ . '/includes/header.php';
?>
<div class="form-page">
  <div class="card" style="max-width:560px">
    <h1><?= icon('store', 26) ?> Ir a la tienda</h1>

    <!-- Caso 1: con conexión → se revela la URL y el botón -->
    <div id="con-conexion" style="display:none">
      <div class="flash flash-ok mb"><?= icon('check', 18) ?> Tienes conexión. Aquí está el enlace a la tienda:</div>
      <div class="card" style="background:var(--violet-bg);padding:14px 16px;margin-bottom:12px">
        <div style="font-size:13px;color:var(--muted);margin-bottom:4px">Dirección de la tienda</div>
        <div style="font-weight:700;word-break:break-all;color:var(--violet-dark)"><?= e($tiendaUrl) ?></div>
      </div>
      <a class="btn btn-violet" href="<?= e($tiendaUrl) ?>" target="_blank" rel="noopener" style="width:100%">
        <?= icon('home', 18) ?> Entrar a la tienda
      </a>
      <p class="help mt">Se abre en una pestaña nueva. Guarda el enlace en favoritos para no perderlo.</p>
    </div>

    <!-- Caso 2: sin conexión → NO se muestra la URL, solo el mensaje -->
    <div id="sin-conexion" style="display:none">
      <div class="flash flash-warn mb"><?= icon('alert', 20) ?> <b>Sin conexión a Internet.</b></div>
      <p class="mt">No podemos mostrarte la dirección de la tienda porque tu dispositivo no tiene conexión.</p>
      <p class="help mt">Por favor <b>verifica tu conexión</b> a Internet (Wi-Fi o datos móviles) y vuelve a cargar esta página. Mientras no tengas conexión, no podemos darte el enlace de la tienda.</p>
      <div class="row mt" style="gap:8px;flex-wrap:wrap">
        <button class="btn btn-violet" type="button" onclick="comprobarDeNuevo()"><?= icon('history', 16) ?> Volver a comprobar</button>
        <a class="btn btn-outline" href="index.php">Volver al inicio</a>
      </div>
    </div>

    <!-- Caso 3: comprobando → spinner -->
    <div id="comprobando" style="text-align:center;padding:30px 0">
      <div style="font-size:15px;color:var(--muted)"><?= icon('search', 22) ?> Comprobando tu conexión…</div>
      <p class="help mt">Un momento, por favor.</p>
    </div>
  </div>
</div>

<script>
// URL pública de la tienda (la revelamos SOLO si hay conexión)
var TIENDA_URL = <?= json_encode($tiendaUrl) ?>;

// Comprueba si el navegador está online Y si de verdad llega al servidor.
// navigator.onLine puede mentir (dice true aunque no haya ruta), así que
// hacemos también un ping real a un recurso de la propia tienda.
function hayConexion(callback) {
  if (typeof navigator !== 'undefined' && navigator.onLine === false) {
    callback(false);
    return;
  }
  // Ping real: pedimos el favicon de la tienda con un timestamp para evitar caché.
  // Si carga en menos de 8 s, hay conexión. Si falla o se agota, no la hay.
  var img = new Image();
  var ok = false;
  var timer = setTimeout(function() { if (!ok) { ok = true; callback(false); } }, 8000);
  img.onload  = function() { if (!ok) { ok = true; clearTimeout(timer); callback(true); } };
  img.onerror = function() {
    // onerror puede saltar aunque haya conexión (favicon inválido, CORS, etc.).
    // Si el navegador dice que está online, confiamos: hay ruta, el problema es el recurso.
    if (!ok) { ok = true; clearTimeout(timer); callback(navigator.onLine === true); }
  };
  // Usamos el favicon de la propia tienda para que el ping sea al dominio correcto
  var base = TIENDA_URL.replace(/\/index\.php.*$/, '').replace(/\/$/, '');
  img.src = base + '/assets/img/icon-256.png?v=' + Date.now();
}

function mostrar(seccion) {
  ['con-conexion','sin-conexion','comprobando'].forEach(function(id){
    document.getElementById(id).style.display = (id === seccion) ? '' : 'none';
  });
}

function comprobarDeNuevo() {
  mostrar('comprobando');
  setTimeout(function(){
    hayConexion(function(on) {
      mostrar(on ? 'con-conexion' : 'sin-conexion');
    });
  }, 300);
}

// Escucha cambios de conexión en tiempo real (si el usuario recupera red)
window.addEventListener('online',  function() { comprobarDeNuevo(); });
window.addEventListener('offline', function() { mostrar('sin-conexion'); });

// Arranque: comprobar al cargar
comprobarDeNuevo();
</script>
<?php include __DIR__ . '/includes/footer.php'; ?>
