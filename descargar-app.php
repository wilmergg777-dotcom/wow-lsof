<?php
/**
 * Descargar la app de KlikCuba (APK para Android)
 * -----------------------------------------------
 * Esta página muestra información de la aplicación oficial de la tienda
 * y un botón para descargar el APK e instalarlo en el teléfono Android.
 *
 * La APK se guarda en /apk/klikcuba-tienda.apk (el admin la puede cambiar
 * desde Administración → App Android).
 */
require_once __DIR__ . '/includes/auth.php';
$u = current_user();
$page_title = 'App KlikCuba para Android — ' . SITE_NAME;

// ---- Buscar el APK disponible ----
$apkDir = __DIR__ . '/apk';
$apkFile = null;
$apkVersion = setting_get('app_version', '1.0');
$apkSize = 0;
$apkMtime = 0;
if (is_dir($apkDir)) {
    // Preferimos klikcuba-tienda.apk; si no, el primer .apk que haya
    $candidatos = [];
    if (is_file($apkDir . '/klikcuba-tienda.apk')) {
        $candidatos[] = $apkDir . '/klikcuba-tienda.apk';
    }
    foreach (glob($apkDir . '/*.apk') as $f) {
        if (!in_array($f, $candidatos, true)) $candidatos[] = $f;
    }
    if ($candidatos) {
        $apkFile = $candidatos[0];
        $apkSize = filesize($apkFile);
        $apkMtime = filemtime($apkFile);
    }
}

// ---- Procesar descarga (botón "Descargar APK") ----
if (isset($_GET['descargar']) && $apkFile) {
    sec_log('apk_descarga', 'Descarga de la app Android solicitada', (int)($u['id'] ?? 0));
    // Incrementar contador de descargas
    $actuales = (int) setting_get('app_descargas', '0');
    setting_set('app_descargas', (string)($actuales + 1));
    $nombre = 'klikcuba-tienda-v' . $apkVersion . '.apk';
    header('Content-Type: application/vnd.android.package-archive');
    header('Content-Disposition: attachment; filename="' . $nombre . '"');
    header('Content-Length: ' . $apkSize);
    header('Cache-Control: no-store, no-cache, must-revalidate');
    readfile($apkFile);
    exit;
}

function formato_bytes($n) {
    if ($n < 1024) return $n . ' B';
    if ($n < 1048576) return round($n / 1024, 1) . ' KB';
    return round($n / 1048576, 2) . ' MB';
}

include __DIR__ . '/includes/header.php';
?>
<div class="form-page" style="max-width:760px">
  <div class="card">

    <h1><?= icon('home', 28) ?> App KlikCuba para Android</h1>
    <p class="muted mb">Lleva toda la tienda a tu teléfono. Compra, vende, sigue tus pedidos y abre tu mini tienda directamente desde la app, sin abrir el navegador.</p>

    <?php if (!$apkFile): ?>
      <!-- No hay APK subida -->
      <div class="flash flash-warn mb"><?= icon('alert', 20) ?> Aún no hay una APK disponible para descargar. Vuelve pronto o avísanos.</div>
    <?php else: ?>

      <!-- Info de la app -->
      <div class="card" style="background:var(--violet-bg);padding:16px;margin-bottom:16px">
        <div class="row" style="align-items:center;gap:16px;flex-wrap:wrap">
          <img src="<?= e(SITE_URL) ?>/assets/img/icon-256.png" alt="KlikCuba" style="width:72px;height:72px;border-radius:16px;box-shadow:0 4px 12px rgba(0,0,0,.15)">
          <div style="flex:1;min-width:180px">
            <div style="font-size:20px;font-weight:700;color:var(--violet-dark)">KlikCuba</div>
            <div class="muted" style="font-size:14px">Versión <?= e($apkVersion) ?> · Android 7.0+ · <?= formato_bytes($apkSize) ?></div>
            <div class="muted" style="font-size:12px;margin-top:2px">Actualizada: <?= e(date('d/m/Y', $apkMtime)) ?></div>
          </div>
          <a class="btn btn-violet" href="?descargar=1" style="font-size:16px;padding:14px 22px">
            ⬇ Descargar APK
          </a>
        </div>
      </div>

      <!-- Cómo instalar -->
      <h2 style="color:var(--violet-dark);font-size:17px;margin:20px 0 8px">Cómo instalar la app</h2>
      <ol style="line-height:1.8;padding-left:24px">
        <li>Pulsa <b>Descargar APK</b> arriba y espera a que termine la descarga.</li>
        <li>Abre el archivo descargado (en el navegador o en la carpeta <b>Descargas</b>).</li>
        <li>Si Android te pide permiso para <b>instalar aplicaciones de fuentes desconocidas</b>, dáselo solo a esta descarga (es seguro, es la app oficial de KlikCuba).</li>
        <li>Pulsa <b>Instalar</b> y, cuando termine, <b>Abrir</b>. ¡Listo!</li>
      </ol>
      <p class="help mt">La app es la tienda completa dentro de un teléfono: same cuenta, mismo carrito, mismos pedidos. Si ya tienes cuenta, entra con tu correo y contraseña normal.</p>

      <!-- Qué hace la app -->
      <h2 style="color:var(--violet-dark);font-size:17px;margin:22px 0 8px">¿Qué puedes hacer con la app?</h2>
      <ul style="line-height:1.8;padding-left:24px">
        <li>🛒 Comprar en toda la tienda y guardar tu carrito.</li>
        <li>📦 Seguir tus pedidos en tiempo real.</li>
        <li>🏪 Abrir y gestionar tu mini tienda (vender productos).</li>
        <li>💰 Ver tu saldo e inversiones.</li>
        <li>🚴 Ser mensajero y aceptar ofertas de mensajería.</li>
        <li>📸 Subir fotos de productos desde la cámara del teléfono.</li>
        <li>📍 Usar mapas y geolocalización para tiendas cercanas.</li>
      </ul>

      <!-- Requisitos -->
      <h2 style="color:var(--violet-dark);font-size:17px;margin:22px 0 8px">Requisitos</h2>
      <ul style="line-height:1.7;padding-left:24px">
        <li>Android 7.0 (API 24) o superior.</li>
        <li>Conexión a Internet (Wi-Fi o datos móviles).</li>
        <li>Unos 5 MB libres en el teléfono (la app pesa poco).</li>
        <li>Permitir instalaciones de fuentes desconocidas (solo la primera vez).</li>
      </ul>

      <!-- Aviso de seguridad -->
      <div class="flash flash-info mt" style="margin-top:18px">
        <b>🔒 Seguridad:</b> esta APK está firmada con el certificado oficial de KlikCuba. No la descargues de otros sitios: solo confíes en la que se ofrece aquí, dentro de la tienda. Si la instalaste desde otro lugar, desinstálala y vuelve a bajarla desde esta página.
      </div>

    <?php endif; ?>

    <p class="mt" style="text-align:center"><a href="index.php">← Volver a la tienda</a></p>
  </div>
</div>
<?php include __DIR__ . '/includes/footer.php'; ?>
