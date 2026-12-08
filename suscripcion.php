<?php
/** Suscripción de la mini tienda: 5 días de prueba gratis, luego SUBSCRIPTION_CUP (350 CUP por defecto) al mes con el saldo. */
require_once __DIR__ . '/includes/auth.php';
$u = require_seller();
$page_title = 'Suscripción — ' . SITE_NAME;

$st = db()->prepare('SELECT * FROM stores WHERE owner_id = ? LIMIT 1');
$st->execute([$u['id']]);
$store = $st->fetch();
if (!$store) { flash('Primero crea tu mini tienda.', 'info'); redirect('mi-tienda.php'); }

// Los admins están exentos de pagar la suscripción de su tienda
if (!empty($store['admin_exempt'])) {
    include __DIR__ . '/includes/header.php';
    ?>
    <h1 style="color:var(--violet-dark)"><?= icon('wallet', 26) ?> Suscripción de mi mini tienda</h1>
    <div class="card" style="max-width:620px">
      <div class="row-between mb">
        <h2 style="color:var(--violet-dark);font-size:18px"><?= e($store['name']) ?></h2>
        <span class="badge b-ok">Exenta (administrador)</span>
      </div>
      <div class="flash flash-ok">Tu tienda es de administrador, así que <b>no paga suscripción</b>. Está siempre activa mientras mantengas el rol de administrador.</div>
      <p class="help">Si en algún momento dejas de ser administrador, la tienda pasará al régimen normal (prueba de <?= TRIAL_DAYS ?> días y luego <?= money(SUBSCRIPTION_CUP) ?> al mes).</p>
    </div>
    <?php
    include __DIR__ . '/includes/footer.php';
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['accion'] ?? '') === 'pagar') {
    csrf_check();
    if ((int)$u['balance_cup'] < SUBSCRIPTION_CUP) {
        flash('No tienes saldo suficiente. Invierte primero para acreditar saldo (necesitas ' . money(SUBSCRIPTION_CUP) . ').', 'err');
        redirect('invertir.php');
    }
    // Paga la suscripción con el saldo y extiende 30 días
    db()->prepare('UPDATE users SET balance_cup = balance_cup - ? WHERE id = ?')->execute([SUBSCRIPTION_CUP, $u['id']]);
    $base = !empty($store['subscription_until']) && strtotime($store['subscription_until']) > time() ? strtotime($store['subscription_until']) : time();
    $until = date('Y-m-d', $base + SUBSCRIPTION_DAYS * 86400);
    db()->prepare('UPDATE stores SET subscription_until = ? WHERE id = ?')->execute([$until, $store['id']]);
    notify((int)$u['id'], 'Suscripción pagada', 'Tu tienda «' . $store['name'] . '» está al día hasta el ' . $until . '. ¡A vender!', 'vender.php');
    foreach (db()->query("SELECT id FROM users WHERE role = 'admin'")->fetchAll() as $adm) {
        notify((int)$adm['id'], 'Suscripción pagada', $store['name'] . ' pagó ' . money(SUBSCRIPTION_CUP) . ' de suscripción (hasta ' . $until . ').', 'admin/tiendas.php');
    }
    sec_log('suscripcion_pagada', 'Tienda ' . $store['name'] . ': ' . money(SUBSCRIPTION_CUP) . ' hasta ' . $until, (int)$u['id']);
    flash('¡Pago realizado! Tu suscripción está al día hasta el ' . $until . '.', 'ok');
    redirect('suscripcion.php');
}

$estado = store_status($store);
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('wallet', 26) ?> Suscripción de mi mini tienda</h1>

<div class="card" style="max-width:620px">
  <div class="row-between mb">
    <h2 style="color:var(--violet-dark);font-size:18px"><?= e($store['name']) ?></h2>
    <?= store_status_badge($store) ?>
  </div>

  <?php if ($estado === 'activa'): ?>
    <div class="flash flash-ok">Tu suscripción está al día hasta el <b><?= e($store['subscription_until']) ?></b>. Si la renuevas ahora, los días se suman al final del período actual.</div>
  <?php elseif ($estado === 'prueba'): ?>
    <div class="flash flash-info">Estás en la <b>prueba gratis</b> hasta el <b><?= e($store['trial_until']) ?></b>. Puedes pagar la suscripción ahora mismo y los 30 días se suman al terminar la prueba.</div>
  <?php else: ?>
    <?php if (empty($store['trial_until'])): ?>
    <div class="flash flash-warn">Ya usaste tu <b>prueba gratis</b> al crear tu primera mini tienda (al eliminar una tienda se pierden la prueba y la suscripción pagada). Tu tienda está <b>suspendida para el público</b> hasta que pagues la suscripción desde el primer día.</div>
    <?php else: ?>
    <div class="flash flash-warn">¡Tu prueba terminó! Tu tienda está <b>suspendida para el público</b> hasta que pagues la suscripción.</div>
    <?php endif; ?>
  <?php endif; ?>

  <div class="paydata">
    <h3>Plan mensual</h3>
    <div class="row"><b>Precio:</b><span><?= money(SUBSCRIPTION_CUP) ?> al mes</span></div>
    <div class="row"><b>Duración:</b><span><?= SUBSCRIPTION_DAYS ?> días por cada pago</span></div>
    <div class="row"><b>Tu saldo disponible:</b><span><?= money($u['balance_cup']) ?></span></div>
    <div class="row"><b>Se paga con:</b><span>Tu saldo (<a href="invertir.php">invertir para acreditar</a>)</span></div>
  </div>

  <?php if ((int)$u['balance_cup'] >= SUBSCRIPTION_CUP): ?>
    <form method="post" onsubmit="return confirmDel('¿Pagar <?= money(SUBSCRIPTION_CUP) ?> de tu saldo para la suscripción mensual?')"><?= csrf_field() ?>
      <input type="hidden" name="accion" value="pagar">
      <button class="btn btn-yellow" type="submit" style="width:100%">Pagar <?= money(SUBSCRIPTION_CUP) ?> con mi saldo</button>
    </form>
  <?php else: ?>
    <div class="flash flash-err">Te faltan <b><?= money(SUBSCRIPTION_CUP - (int)$u['balance_cup']) ?></b> de saldo. Invierte dinero en la plataforma para acreditar saldo y poder pagar la suscripción.</div>
    <a class="btn btn-violet" href="invertir.php" style="width:100%">Ir a invertir y acreditar saldo</a>
  <?php endif; ?>

  <hr class="sep">
  <p class="help">La suscripción mantiene tu tienda visible en KlikCuba. Si se vence, tus productos no se muestran al público (no se borran: cuando pagues, vuelven a verse igual que estaban).</p>
</div>

<?php include __DIR__ . '/includes/footer.php'; ?>
