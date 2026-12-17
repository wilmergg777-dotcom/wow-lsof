<?php
/** Panel del vendedor: resumen de su mini tienda. */
require_once __DIR__ . '/includes/auth.php';
$u = require_seller();
$page_title = 'Panel del Vendedor — ' . SITE_NAME;

$st = db()->prepare('SELECT * FROM stores WHERE owner_id = ? LIMIT 1');
$st->execute([$u['id']]);
$store = $st->fetch();

if (!$store) {
    flash('Primero crea tu mini tienda (es gratis).', 'info');
    redirect('mi-tienda.php');
}
$status = store_status($store);

/* ---------- Eliminar la mini tienda (el dueño, desde su panel) ----------
   Borra la tienda por completo de la base de datos, TODOS sus productos/ofertas
   y todas las fotos que subió (productos, logo y biblioteca). Los pedidos ya
   hechos se conservan como historial del comprador: los datos del artículo
   quedan copiados en order_items (mismo criterio que cuando el admin elimina
   una tienda en admin/usuarios.php). */
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['eliminar_tienda'])) {
    csrf_check();
    if (!rate_limit('eliminar_tienda', 5, 600)) { flash('Espera un momento e inténtalo de nuevo.', 'err'); redirect('vender.php'); }

    $nombreTienda = $store['name'];
    $nProd = 0;
    $nFotos = 0;

    // 1) Productos de la tienda: sus fotos y sus filas (y los carritos que los tenían)
    $stP = db()->prepare('SELECT id, photos FROM products WHERE store_id = ?');
    $stP->execute([$store['id']]);
    $prods = $stP->fetchAll();
    $nProd = count($prods);
    foreach ($prods as $p) {
        foreach (photos_of($p['photos']) as $f) {
            $nFotos++;
            // Si un pedido antiguo muestra esa foto, se conserva el archivo para no romper el historial
            $chk = db()->prepare('SELECT COUNT(*) c FROM order_items WHERE photo = ?');
            $chk->execute([$f]);
            if (!(int)$chk->fetch()['c']) delete_upload($f);
        }
        db()->prepare('DELETE FROM cart_items WHERE product_id = ?')->execute([(int)$p['id']]);
        db()->prepare('DELETE FROM products WHERE id = ?')->execute([(int)$p['id']]);
    }

    // 2) Logo / foto de la tienda
    if (!empty($store['photo'])) delete_upload($store['photo']);

    // 3) Biblioteca de fotos del vendedor: archivos (salvo los que muestra un pedido) y registros
    try {
        $stM = db()->prepare('SELECT path FROM media WHERE seller_id = ?');
        $stM->execute([(int)$u['id']]);
        foreach ($stM->fetchAll() as $m) {
            $chk = db()->prepare('SELECT COUNT(*) c FROM order_items WHERE photo = ?');
            $chk->execute([$m['path']]);
            if (!(int)$chk->fetch()['c']) delete_upload($m['path']);
        }
        db()->prepare('DELETE FROM media WHERE seller_id = ?')->execute([(int)$u['id']]);
    } catch (Throwable $e) {}

    // 4) Reseñas, ofertas de mensajería y SUSCRIPCIONES ligadas a esta tienda
    try { db()->prepare('DELETE FROM store_reviews WHERE store_id = ?')->execute([$store['id']]); } catch (Throwable $e) {}
    try {
        db()->prepare('DELETE FROM messenger_applications WHERE offer_id IN (SELECT id FROM messenger_offers WHERE store_id = ?)')->execute([$store['id']]);
        db()->prepare('DELETE FROM messenger_offers WHERE store_id = ?')->execute([$store['id']]);
    } catch (Throwable $e) {}
    // Los usuarios que la seguían pierden la suscripción junto con la tienda
    try { db()->prepare('DELETE FROM store_subscriptions WHERE store_id = ?')->execute([$store['id']]); } catch (Throwable $e) {}

    // 5) La tienda, por completo
    db()->prepare('DELETE FROM stores WHERE id = ?')->execute([$store['id']]);

    // 5b) Marca: este usuario YA usó su prueba gratis de 5 días. Si crea otra
    //     mini tienda, abrirá SIN días gratis (suscripción desde el primer
    //     día). Al borrar la tienda se pierden la prueba y la suscripción pagada.
    if (($u['role'] ?? '') !== 'admin') mark_trial_used((int)$u['id']);

    // 6) Deja de ser vendedor (un administrador sigue siendo administrador)
    if (($u['role'] ?? '') === 'seller') {
        db()->prepare("UPDATE users SET role = 'customer' WHERE id = ?")->execute([$u['id']]);
    }

    // 7) Avisos: SIEMPRE al final y en try/catch, para que un fallo de correo
    //    no deje el borrado a medias ni muestre un error falso
    try {
        notify((int)$u['id'], 'Mini tienda eliminada', 'Tu mini tienda «' . $nombreTienda . '» se eliminó por completo: ' . $nProd . ' producto(s), ' . $nFotos . ' foto(s) y todos sus datos. Puedes abrir otra cuando quieras en Mi Mini Tienda.', 'mi-tienda.php');
        foreach (db()->query("SELECT id FROM users WHERE role = 'admin'")->fetchAll() as $adm) {
            notify((int)$adm['id'], 'Mini tienda eliminada', $u['name'] . ' eliminó su mini tienda «' . $nombreTienda . '» (' . $nProd . ' productos borrados).', 'admin/tiendas.php');
        }
    } catch (Throwable $e) {}
    sec_log('tienda_eliminada_dueno', 'El dueño eliminó su mini tienda: ' . $nombreTienda . ' (' . $nProd . ' productos, ' . $nFotos . ' fotos)', (int)$u['id']);
    flash('Tu mini tienda «' . $nombreTienda . '» fue eliminada por completo, con sus ' . $nProd . ' producto(s) y ' . $nFotos . ' foto(s).', 'ok');
    redirect('mi-tienda.php');
}

$stats = db()->prepare('SELECT
    (SELECT COUNT(*) FROM products WHERE store_id = ? AND status = "active") AS activos,
    (SELECT COUNT(*) FROM products WHERE store_id = ? AND stock <= 0) AS agotados,
    (SELECT COALESCE(SUM(qty * price_cup), 0) FROM order_items oi JOIN orders o ON o.id = oi.order_id WHERE oi.store_id = ? AND o.status = "pendiente") AS pendiente,
    (SELECT COALESCE(SUM(qty * price_cup), 0) FROM order_items oi JOIN orders o ON o.id = oi.order_id WHERE oi.store_id = ? AND o.status = "entregado") AS vendido');
$stats->execute([$store['id'], $store['id'], $store['id'], $store['id']]);
$s = $stats->fetch();
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('store', 26) ?> <?= e($store['name']) ?></h1>
<div class="row mb">
  <?= store_status_badge($store) ?>
  <?php if ($status === 'prueba'): ?><span class="help">Prueba gratis hasta el <?= e($store['trial_until']) ?></span><?php endif; ?>
  <?php if ($status === 'activa'): ?><span class="help">Suscripción al día hasta el <?= e($store['subscription_until']) ?></span><?php endif; ?>
</div>
<!-- Información completa de la tienda: se ve SIEMPRE aquí (también justo
     después de crearla): ubicación, provincia, municipio y mapa -->
<div class="row mb">
  <?php if (!empty($store['province'])): ?>
    <span class="badge b-info"><?= icon('map-pin', 13) ?> <?= e(province_name($store['province'])) ?><?= municipality_name($store['province'], $store['municipality']) !== '—' ? ' · ' . e(municipality_name($store['province'], $store['municipality'])) : '' ?></span>
  <?php endif; ?>
  <?php if (!empty($store['address'])): ?>
    <span class="badge b-info"><?= icon('home', 13) ?> <?= e($store['address']) ?></span>
  <?php endif; ?>
  <?php if (!empty($store['lat']) && !empty($store['lng'])): ?>
    <a class="badge b-info" href="https://www.google.com/maps/search/?api=1&query=<?= e($store['lat']) ?>,<?= e($store['lng']) ?>" target="_blank" rel="noopener"><?= icon('map-pin', 13) ?> Ver en Google Maps</a>
  <?php endif; ?>
  <a class="badge b-info" href="mi-tienda.php"><?= icon('store', 13) ?> Editar estos datos</a>
</div>

<?php if ($status === 'suspendida'): ?>
  <?php if (empty($store['trial_until'])): ?>
  <div class="flash flash-warn"><b>Ya usaste tu prueba gratis</b> al crear tu primera mini tienda (al eliminar una tienda se pierden la prueba y la suscripción pagada), así que esta tienda abre suspendida para el público. Paga la suscripción de <b><?= money(SUBSCRIPTION_CUP) ?> al mes</b> con tu saldo (tienes <?= money($u['balance_cup']) ?>) desde <a href="suscripcion.php">Suscripción</a>.</div>
  <?php else: ?>
  <div class="flash flash-warn"><b>¡Tu prueba de <?= TRIAL_DAYS ?> días terminó!</b> Tu tienda está suspendida para el público. Paga la suscripción de <b><?= money(SUBSCRIPTION_CUP) ?> al mes</b> con tu saldo (tienes <?= money($u['balance_cup']) ?>) desde <a href="suscripcion.php">Suscripción</a>.</div>
  <?php endif; ?>
<?php endif; ?>

<div class="stat-grid">
  <div class="stat"><div class="n"><?= (int)$s['activos'] ?></div><div class="l">Productos a la venta</div></div>
  <div class="stat"><div class="n"><?= (int)$s['agotados'] ?></div><div class="l">Productos agotados</div></div>
  <div class="stat"><div class="n"><?= money($s['pendiente']) ?></div><div class="l">Ventas por cobrar (pedidos pendientes)</div></div>
  <div class="stat"><div class="n"><?= money($s['vendido']) ?></div><div class="l">Total vendido y entregado</div></div>
</div>

<div class="grid grid-cols-2">
  <div class="card">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:10px">Gestionar</h2>
    <div class="row">
      <a class="btn btn-yellow" href="publicar.php"><?= icon('shopping-cart', 16) ?> Publicar producto</a>
      <a class="btn btn-violet" href="mis-productos.php"><?= icon('package', 16) ?> Inventario</a>
      <a class="btn btn-outline" href="ventas.php"><?= icon('receipt', 16) ?> Ventas recibidas</a>
    </div>
    <div class="row mt">
      <a class="btn btn-outline" href="mi-tienda.php"><?= icon('store', 16) ?> Datos de mi tienda</a>
      <a class="btn btn-outline" href="suscripcion.php"><?= icon('wallet', 16) ?> Suscripción</a>
      <a class="btn btn-outline" href="tienda.php?id=<?= (int)$store['id'] ?>"><?= icon('search', 16) ?> Ver mi tienda</a>
    </div>
  </div>
  <div class="card">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:10px">Cómo funciona la venta</h2>
    <ol style="margin-left:18px;font-size:14.5px;line-height:1.9">
      <li>Publicas productos con fotos y precio en CUP.</li>
      <li>Alguien compra: te llega un aviso y ves la venta en <b>Ventas recibidas</b>.</li>
      <li>El pago llega en efectivo o por transferencia (transfieren DIRECTO a tu cuenta: ponla en <b>Mi Cuenta → Mis datos bancarios</b>). El dinero de tus ventas es tuyo; la plataforma solo cobra la suscripción mensual de la mini tienda.</li>
      <li>Entregas y marcas el pedido como <b>entregado</b>.</li>
      <li>El stock se descuenta solo al comprar y vuelve si se cancela.</li>
    </ol>
  </div>
</div>

<!-- Zona de peligro: el dueño puede eliminar su mini tienda con sus ofertas y fotos -->
<div class="card danger-zone mt" id="zona-peligro">
  <h2><?= icon('trash', 18) ?> Eliminar mi mini tienda</h2>
  <p>Si eliminas tu mini tienda se borran <b>TODOS tus productos y ofertas publicadas</b>, <b>todas las fotos que subiste</b> y la tienda por completo de la base de datos. Esta acción no se puede deshacer. Además: <b>si tu suscripción estaba pagada, se pierde</b>, y si creas otra mini tienda más adelante <b>ya no tendrás otros <?= TRIAL_DAYS ?> días gratis</b> — la nueva tienda abre suspendida hasta pagar la suscripción desde el primer día.</p>
  <button type="button" class="btn btn-red" onclick="document.getElementById('confirmar-borrar').classList.add('open'); this.style.display='none'">Eliminar mi mini tienda…</button>
  <form method="post" class="danger-confirm" id="confirmar-borrar">
    <?= csrf_field() ?>
    <input type="hidden" name="eliminar_tienda" value="1">
    <h3>¿Seguro que deseas eliminar tu mini tienda «<?= e($store['name']) ?>»?</h3>
    <p>Al pulsar <b>Sí</b> se borrarán: las <?= (int)$s['activos'] ?> ofertas a la venta y todos los demás productos de la tienda, todas las fotos subidas (incluida la biblioteca de fotos) y la mini tienda completa. Los pedidos ya entregados se conservan solo como historial del comprador. <b>Perderás también la prueba gratis para siempre</b>: si creas otra mini tienda, abrirá suspendida hasta pagar la suscripción (<?= money(SUBSCRIPTION_CUP) ?>/mes).</p>
    <div class="danger-actions">
      <button class="btn btn-red" type="submit">Sí, eliminar mi mini tienda y todas sus ofertas</button>
      <button class="btn btn-outline" type="button" onclick="document.getElementById('confirmar-borrar').classList.remove('open'); document.querySelector('#zona-peligro .btn-red').style.display=''">No, mantener mi tienda</button>
    </div>
  </form>
</div>

<?php include __DIR__ . '/includes/footer.php'; ?>
