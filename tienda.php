<?php
/** Mini tienda pública del vendedor. */
require_once __DIR__ . '/includes/auth.php';

$id = (int)($_GET['id'] ?? 0);
$st = db()->prepare('SELECT s.*, u.name AS owner_name FROM stores s LEFT JOIN users u ON u.id = s.owner_id WHERE s.id = ?');
$st->execute([$id]);
$store = $st->fetch();

if (!$store) {
    $page_title = 'Tienda no encontrada';
    include __DIR__ . '/includes/header.php';
    echo '<div class="card empty"><div class="big">' . icon('leaf', 44) . '</div>Esa tienda no existe.<div class="mt"><a class="btn btn-violet" href="tiendas.php">Ver todas las tiendas</a></div></div>';
    include __DIR__ . '/includes/footer.php';
    exit;
}

$status = store_status($store);
$me = current_user();
$isOwnerOrAdmin = $me && ($me['role'] === 'admin' || (int)$me['id'] === (int)$store['owner_id']);
$visible = $status !== 'suspendida' || $isOwnerOrAdmin;

// Suscribirse / dejar de seguir esta tienda (solo usuarios con sesión).
// El dueño no puede suscribirse a su propia tienda: sus ventas ya le llegan a él.
$isOwnStore = $me && (int)$me['id'] === (int)$store['owner_id'];
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $me) {
    csrf_check();
    if (!rate_limit('suscripcion', 30, 300)) { flash('Espera un momento antes de volver a intentarlo.', 'err'); }
    else {
        $accion = $_POST['accion'] ?? '';
        if ($accion === 'suscribir' && !$isOwnStore) {
            if (store_subscribe((int)$store['id'], (int)$me['id'])) {
                flash('Te suscribiste a «' . $store['name'] . '»: recibirás un aviso cada vez que publique una oferta. Puedes dejar de seguirlo cuando quieras desde Mis suscripciones.', 'ok');
            } else {
                flash('No se pudo completar la suscripción.', 'err');
            }
        } elseif ($accion === 'desuscribir') {
            store_unsubscribe((int)$store['id'], (int)$me['id']);
            flash('Dejaste de seguir «' . $store['name'] . '». Ya no recibirás más avisos de esta tienda.', 'info');
        }
    }
    redirect('tienda.php?id=' . (int)$store['id']);
}
$isSubscribed = $me && store_subscribed((int)$store['id'], (int)$me['id']);

$page_title = $store['name'] . ' — Mini Tienda en ' . SITE_NAME;
include __DIR__ . '/includes/header.php';

$items = [];
if ($visible) {
    $st2 = db()->prepare('SELECT p.* FROM products p WHERE p.store_id = ? AND p.status = "active" AND p.stock > 0 ORDER BY p.id DESC LIMIT 60');
    $st2->execute([$id]);
    $items = $st2->fetchAll();
}
?>
<div class="store-hero">
  <img src="<?= e($store['photo'] ?: 'assets/img/no-foto.svg') ?>" alt="<?= e($store['name']) ?>">
  <div style="flex:1;min-width:240px">
    <h1><?= icon('store', 26) ?> <?= e($store['name']) ?></h1>
    <p><?= e($store['description'] ?: 'Tienda de la comunidad de KlikCuba.') ?></p>
    <div class="row" style="margin-top:8px">
      <?= store_status_badge($store) ?>
      <span class="badge b-info">Vendedor: <?= e($store['owner_name']) ?></span>
      <?php if ((int)$store['rating_count'] > 0): ?>
        <span class="badge b-info"><?= stars_html(store_rating_avg($store), (int)$store['rating_count']) ?> valoración de compradores</span>
      <?php endif; ?>
    </div>
    <?php if (!empty($store['province']) || !empty($store['address'])): ?>
    <!-- Ubicación completa de la tienda: provincia, municipio, dirección y mapa -->
    <div class="row" style="margin-top:8px">
      <?php if (!empty($store['province'])): ?>
        <span class="badge badge-loc"><?= icon('map-pin', 14) ?> <?= e(province_name($store['province'])) ?><?= municipality_name($store['province'], $store['municipality']) !== '—' ? ' · ' . e(municipality_name($store['province'], $store['municipality'])) : '' ?></span>
      <?php endif; ?>
      <?php if (!empty($store['address'])): ?>
        <span class="badge badge-loc"><?= e($store['address']) ?></span>
      <?php endif; ?>
      <?php if (!empty($store['lat']) && !empty($store['lng'])): ?>
        <a class="badge badge-loc" href="https://www.google.com/maps/search/?api=1&query=<?= e($store['lat']) ?>,<?= e($store['lng']) ?>" target="_blank" rel="noopener"><?= icon('map-pin', 14) ?> Ver en Google Maps</a>
      <?php endif; ?>
      <?php if (!empty($store['contact_phone'])): ?>
        <!-- Teléfono de contacto público: el dueño lo define en Mi Tienda -->
        <a class="badge badge-loc" href="tel:<?= e(preg_replace('/[^+0-9]/', '', (string)$store['contact_phone'])) ?>"><?= icon('phone', 13) ?> Llamar: <?= e($store['contact_phone']) ?></a>
      <?php endif; ?>
    </div>
    <?php elseif (!empty($store['contact_phone'])): ?>
    <div class="row" style="margin-top:8px">
      <a class="badge badge-loc" href="tel:<?= e(preg_replace('/[^+0-9]/', '', (string)$store['contact_phone'])) ?>"><?= icon('phone', 13) ?> Llamar: <?= e($store['contact_phone']) ?></a>
    </div>
    <?php endif; ?>

    <?php if ($visible): ?>
    <!-- Suscripción estilo canal: solo los suscritos reciben avisos de esta tienda -->
    <div class="row" style="margin-top:10px;gap:8px;flex-wrap:wrap">
      <?php $nSubs = store_subscribers_count((int)$store['id']); ?>
      <?php if ($me && !$isOwnStore): ?>
        <form method="post" style="display:inline"><?= csrf_field() ?>
          <input type="hidden" name="accion" value="<?= $isSubscribed ? 'desuscribir' : 'suscribir' ?>">
          <button class="btn <?= $isSubscribed ? 'btn-outline' : 'btn-yellow' ?> btn-sm" type="submit">
            <?= $isSubscribed ? icon('check', 15) . ' Suscrito — dejar de seguir' : icon('bell', 15) . ' Suscribirse a sus ofertas' ?>
          </button>
        </form>
      <?php elseif (!$me): ?>
        <a class="btn btn-yellow btn-sm" href="login.php"><?= icon('bell', 15) ?> Suscribirse para recibir sus ofertas</a>
      <?php endif; ?>
      <span class="badge b-info"><?= icon('users', 13) ?> <?= $nSubs ?> suscriptor<?= $nSubs === 1 ? '' : 'es' ?></span>
    </div>
    <?php endif; ?>
  </div>
</div>

<?php if ($status === 'suspendida' && $isOwnerOrAdmin): ?>
  <div class="flash flash-warn">Tu tienda está suspendida para el público. Paga la suscripción de <?= money(SUBSCRIPTION_CUP) ?> desde <a href="suscripcion.php">Suscripción</a> para que tus productos vuelvan a verse.</div>
<?php endif; ?>

<?php if (!$visible): ?>
  <div class="card empty"><div class="big"><?= icon('leaf', 44) ?></div>Esta tienda está suspendida temporalmente. Vuelve más tarde.</div>
<?php elseif (!$items): ?>
  <div class="card empty"><div class="big"><?= icon('shopping-cart', 44) ?></div>Esta tienda todavía no tiene productos publicados.</div>
<?php else: ?>
  <div class="section-title"><h2>Productos de la tienda (<?= count($items) ?>)</h2></div>
  <div class="grid grid-products grid-listado">
    <?php foreach ($items as $p): $p['store_name'] = $store['name']; include __DIR__ . '/includes/product-card.php'; endforeach; ?>
  </div>
<?php endif; ?>

<?php if ($visible): ?>
  <?php
    $stR = db()->prepare('SELECT r.*, u.name AS author FROM store_reviews r LEFT JOIN users u ON u.id = r.user_id WHERE r.store_id = ? ORDER BY r.id DESC LIMIT 12');
    $stR->execute([$id]);
    $resenas = $stR->fetchAll();
  ?>
  <div class="section-title"><h2>Valoraciones con estrellas (<?= (int)$store['rating_count'] ?>)</h2></div>
  <?php if (!$resenas): ?>
    <div class="card empty">Esta tienda todavía no tiene valoraciones. ¡Sé el primero en comprar y valorala con estrellas después de confirmar tu entrega!</div>
  <?php else: ?>
    <div class="card">
      <?php foreach ($resenas as $r): ?>
        <div class="mt" style="padding:10px 0;border-bottom:1px dashed var(--violet-border)">
          <div class="row" style="gap:10px">
            <b><?= e($r['author'] ?? 'Cliente') ?></b>
            <?= stars_html((float)$r['rating']) ?>
            <span class="help"><?= e(fdate($r['created_at'])) ?></span>
          </div>
          <?php if (!empty($r['comment'])): ?><p style="margin-top:4px"><?= e($r['comment']) ?></p><?php endif; ?>
        </div>
      <?php endforeach; ?>
    </div>
  <?php endif; ?>
<?php endif; ?>

<?php include __DIR__ . '/includes/footer.php'; ?>
