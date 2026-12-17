<?php
/** Detalle de producto + agregar al carrito. */
require_once __DIR__ . '/includes/auth.php';

$id = (int)($_GET['id'] ?? 0);
$st = db()->prepare('SELECT p.*, s.name AS store_name, s.slug AS store_slug, s.owner_id AS store_owner, s.province AS store_province, s.municipality AS store_municipality, s.address AS store_address, s.lat AS store_lat, s.lng AS store_lng, s.contact_phone AS store_contact_phone, s.trial_until, s.subscription_until, s.rating_sum, s.rating_count, c.name AS cat_name, c.slug AS cat_slug, c.emoji AS cat_emoji
                     FROM products p
                     LEFT JOIN stores s ON s.id = p.store_id
                     LEFT JOIN categories c ON c.id = p.category_id
                     WHERE p.id = ?');
$st->execute([$id]);
$p = $st->fetch();
if (!$p || $p['status'] !== 'active') {
    $page_title = 'Producto no encontrado';
    include __DIR__ . '/includes/header.php';
    echo '<div class="card empty"><div class="big">' . icon('leaf', 44) . '</div>Este producto no existe o ya no está disponible.<div class="mt"><a class="btn btn-violet" href="productos.php">Ver el catálogo</a></div></div>';
    include __DIR__ . '/includes/footer.php';
    exit;
}
// Tiendas suspendidas: el público no puede ver sus productos
if (!empty($p['store_id']) && store_status(['trial_until' => $p['trial_until'], 'subscription_until' => $p['subscription_until']]) === 'suspendida') {
    $me = current_user();
    $canView = $me && ($me['role'] === 'admin' || (int)$me['id'] === (int)$p['store_owner']);
    if (!$canView) {
        flash('La tienda de este producto está suspendida temporalmente. Vuelve más tarde.', 'warn');
        redirect('productos.php');
    }
}

db()->prepare('UPDATE products SET views = views + 1 WHERE id = ?')->execute([$id]);

$photos = photos_of($p['photos']);
$off = !empty($p['old_price_cup']) && (int)$p['old_price_cup'] > (int)$p['price_cup'];
$pct = $off ? round((1 - $p['price_cup'] / $p['old_price_cup']) * 100) : 0;

// Agregar al carrito: la cantidad queda RESERVADA (se descuenta del stock
// en el acto). Si en 24 h no se completa la compra, la reserva caduca y el
// stock vuelve a la tienda solo (cart_expire_old() en auth.php).
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['accion'] ?? '') === 'agregar') {
    csrf_check();
    $u = require_login('producto.php?id=' . $id);
    $qty = max(1, min((int)($_POST['qty'] ?? 1), 99));
    if ((int)$p['stock'] <= 0) {
        flash('Este producto está agotado.', 'err');
    } else {
        // Cuántas unidades tiene ya reservadas este usuario en el carrito
        $hay = db()->prepare('SELECT qty FROM cart_items WHERE user_id = ? AND product_id = ?');
        $hay->execute([$u['id'], $id]);
        $actual = (int)($hay->fetch()['qty'] ?? 0);
        // Lo que queremos reservar ahora no puede superar el stock disponible
        $nueva = min($actual + $qty, (int)$p['stock']);
        $delta = $nueva - $actual; // unidades nuevas a reservar
        if ($delta > 0) {
            // Descuenta del stock SOLO si sigue habiendo disponible (atómico)
            $st3 = db()->prepare('UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?');
            $st3->execute([$delta, $id, $delta]);
            if ($st3->rowCount() === 0) {
                flash('Ya no queda stock suficiente de «' . $p['title'] . '».', 'err');
                redirect('producto.php?id=' . $id);
            }
        }
        if ($actual > 0) {
            db()->prepare('UPDATE cart_items SET qty = ?, created_at = ? WHERE user_id = ? AND product_id = ?')
                ->execute([$nueva, date('Y-m-d H:i:s'), $u['id'], $id]);
        } else {
            db()->prepare('INSERT INTO cart_items (user_id, product_id, qty, created_at) VALUES (?,?,?,?)')
                ->execute([$u['id'], $id, $nueva, date('Y-m-d H:i:s')]);
        }
        flash('Agregado al carrito: ' . $p['title'] . ' (reservado por ' . cart_reserve_hours() . ' horas)', 'ok');
        redirect('carrito.php');
    }
}

if ($_SERVER['REQUEST_METHOD'] === 'POST' && in_array($_POST['accion'] ?? '', ['suscribir_tienda', 'desuscribir_tienda'], true)) {
    // Suscribirse / dejar de seguir la tienda de este producto (solo con sesión)
    csrf_check();
    $u = require_login('producto.php?id=' . $id);
    if (!rate_limit('suscripcion', 30, 300)) {
        flash('Espera un momento antes de volver a intentarlo.', 'err');
    } elseif (!empty($p['store_id'])) {
        $esMia = (int)$p['store_owner'] === (int)$u['id'];
        if ($_POST['accion'] === 'suscribir_tienda') {
            if ($esMia) {
                flash('Esa tienda es tuya: los avisos de sus ventas ya te llegan a ti.', 'info');
            } elseif (store_subscribe((int)$p['store_id'], (int)$u['id'])) {
                flash('Te suscribiste a «' . $p['store_name'] . '»: te avisaremos cada vez que publique una oferta.', 'ok');
            } else {
                flash('No se pudo completar la suscripción.', 'err');
            }
        } else {
            store_unsubscribe((int)$p['store_id'], (int)$u['id']);
            flash('Dejaste de seguir «' . $p['store_name'] . '». Ya no recibirás sus avisos.', 'info');
        }
    }
    redirect('producto.php?id=' . $id);
}

$page_title = $p['title'] . ' — ' . SITE_NAME;
include __DIR__ . '/includes/header.php';
?>
<div class="breadcrumb">
  <a href="index.php">Inicio</a> ›
  <?php if (!empty($p['cat_name'])): ?><a href="productos.php?cat=<?= e($p['cat_slug']) ?>"><?= e($p['cat_emoji'] . ' ' . $p['cat_name']) ?></a> ›<?php endif; ?>
  <?= e(mb_substr($p['title'], 0, 40)) ?>
</div>

<div class="card product-detail">
  <div>
    <div class="gallery-main"><img id="gal-main" src="<?= e($photos[0] ?? 'assets/img/no-foto.svg') ?>" alt="<?= e($p['title']) ?>"></div>
    <?php if (count($photos) > 1): ?>
      <div class="gallery-thumbs">
        <?php foreach ($photos as $n => $ph): ?>
          <img src="<?= e($ph) ?>" class="<?= $n === 0 ? 'on' : '' ?>" onclick="galShow('<?= e($ph) ?>', this)" alt="Foto <?= $n + 1 ?>">
        <?php endforeach; ?>
      </div>
    <?php endif; ?>
  </div>

  <div class="detail-box">
    <h1><?= e($p['title']) ?></h1>
    <?php if (!empty($p['cat_name'])): ?><span class="badge b-info"><?= e($p['cat_emoji'] . ' ' . $p['cat_name']) ?></span><?php endif; ?>

    <div class="detail-price">
      <?= e(price_label($p['price_cup'], $p['currency'] ?? 'CUP')) ?>
      <?php if ($off): ?>
        <span class="price-old" style="font-size:16px"><?= e(price_label($p['old_price_cup'], $p['currency'] ?? 'CUP')) ?></span>
        <span class="pct" style="font-size:15px">Ahorra <?= $pct ?>%</span>
      <?php endif; ?>
    </div>

    <div class="row mb" style="gap:8px;flex-wrap:wrap">
      <span class="badge b-info"><?= icon('banknote', 14) ?> <?= e(payment_label($p['payment_method'] ?? 'efectivo')) ?></span>
      <span class="badge b-ok"><?= e(($p['currency'] ?? 'CUP') === 'USD' ? 'Cobro en USD' : (($p['currency'] ?? 'CUP') === 'ZEL' ? 'Cobro en ZEL' : 'Cobro en CUP')) ?></span>
    </div>

    <div class="row mb">
      <?php if ((int)$p['stock'] > 0): ?>
        <span class="stock-ok"><?= icon('check', 15) ?> Disponible: <?= (int)$p['stock'] ?> unidad<?= (int)$p['stock'] === 1 ? '' : 'es' ?></span>
      <?php else: ?>
        <span class="stock-out"><?= icon('x', 15) ?> Agotado</span>
      <?php endif; ?>
    </div>

    <form method="post" class="qty-row" <?php if ((int)$p['stock'] <= 0) echo 'style="opacity:.5"'; ?>>
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="agregar">
      <input type="number" name="qty" value="1" min="1" max="<?= max(1, (int)$p['stock']) ?>" <?= (int)$p['stock'] <= 0 ? 'disabled' : '' ?>>
      <button class="btn btn-yellow" type="submit" <?= (int)$p['stock'] <= 0 ? 'disabled' : '' ?>><?= icon('shopping-cart', 18) ?> Agregar al carrito</button>
      <a class="btn btn-outline" href="carrito.php">Ir al carrito</a>
    </form>

    <hr class="sep">
    <h3 style="color:var(--violet-dark);margin-bottom:6px">Descripción</h3>
    <p class="desc"><?= e($p['description'] ?: 'Sin descripción.') ?></p>

    <div class="detail-seller">
      <?php if (!empty($p['store_id'])): ?>
        Vendido por <b><a href="tienda.php?id=<?= (int)$p['store_id'] ?>"><?= e($p['store_name']) ?></a></b><br>
        <?php if (!empty($p['store_province'])): ?>
          <span style="font-size:13px;color:var(--muted)"><?= icon('map-pin', 13) ?> <?= e(province_name($p['store_province'])) ?><?= municipality_name($p['store_province'], $p['store_municipality']) !== '—' ? ' · ' . e(municipality_name($p['store_province'], $p['store_municipality'])) : '' ?></span><br>
        <?php endif; ?>
        <?php if (!empty($p['store_contact_phone'])): ?>
          <!-- Teléfono de contacto público del dueño de la tienda -->
          <span style="font-size:13px;color:var(--muted)"><?= icon('phone', 13) ?> <a href="tel:<?= e(preg_replace('/[^+0-9]/', '', (string)$p['store_contact_phone'])) ?>"><?= e($p['store_contact_phone']) ?></a></span><br>
        <?php endif; ?>
        <?php if ((int)($p['rating_count'] ?? 0) > 0): ?>
          <div class="mt-sm"><?= stars_html(store_rating_avg($p), (int)$p['rating_count']) ?> <span class="muted" style="font-size:13px">valoración de los compradores</span></div>
        <?php endif; ?>
        <?php
          $__me = current_user();
          $__suscrito = $__me && store_subscribed((int)$p['store_id'], (int)$__me['id']);
          $__mia = $__me && (int)$__me['id'] === (int)$p['store_owner'];
        ?>
        <?php if ($__me && !$__mia): ?>
          <form method="post" class="mt-sm"><?= csrf_field() ?>
            <input type="hidden" name="accion" value="<?= $__suscrito ? 'desuscribir_tienda' : 'suscribir_tienda' ?>">
            <button class="btn <?= $__suscrito ? 'btn-outline' : 'btn-yellow' ?> btn-sm" type="submit">
              <?= $__suscrito ? icon('check', 14) . ' Suscrito a esta tienda' : icon('bell', 14) . ' Suscribirse para ver sus ofertas' ?>
            </button>
          </form>
        <?php endif; ?>
        <span class="muted">Al comprar, el vendedor recibe un aviso y te contacta para coordinar la entrega.</span>
      <?php else: ?>
        Vendido por <b>KlikCuba</b> (tienda oficial)<br>
        <span class="muted">Al comprar recibes un aviso con el resumen de tu pedido.</span>
      <?php endif; ?>
      <div class="mt" style="font-size:13.5px;color:var(--muted)"><?= icon('wallet', 15) ?> Pago: efectivo o transferencia bancaria — todo en CUP.</div>
    </div>
  </div>
</div>

<?php include __DIR__ . '/includes/footer.php'; ?>
