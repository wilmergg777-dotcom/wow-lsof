<?php
/** Listado de mini tiendas de la comunidad. */
require_once __DIR__ . '/includes/auth.php';
$page_title = 'Mini Tiendas — ' . SITE_NAME;

// Suscribirse / dejar de seguir desde la tarjeta (solo usuarios con sesión)
$me = current_user();
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $me) {
    csrf_check();
    if (!rate_limit('suscripcion', 30, 300)) { flash('Espera un momento antes de volver a intentarlo.', 'err'); }
    else {
        $sid = (int)($_POST['store_id'] ?? 0);
        if (($_POST['accion'] ?? '') === 'suscribir') {
            if (store_subscribe($sid, (int)$me['id'])) flash('Suscripción hecha: te avisamos cuando esa tienda publique ofertas.', 'ok');
            else flash('No se pudo completar la suscripción (¿la tienda es tuya?).', 'err');
        } elseif (($_POST['accion'] ?? '') === 'desuscribir') {
            store_unsubscribe($sid, (int)$me['id']);
            flash('Dejaste de seguir la tienda.', 'info');
        }
    }
    redirect('tiendas.php');
}
// Todas las suscripciones del usuario de una vez (1 consulta, no una por tarjeta)
$misSubs = [];
if ($me) {
    $stSubs = db()->prepare('SELECT store_id FROM store_subscriptions WHERE user_id = ?');
    $stSubs->execute([(int)$me['id']]);
    foreach ($stSubs->fetchAll() as $r) $misSubs[(int)$r['store_id']] = true;
}

$stores = db()->query('SELECT s.*, (SELECT COUNT(*) FROM products p WHERE p.store_id = s.id AND p.status = "active") AS nprod FROM stores s ORDER BY s.id DESC')->fetchAll();
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('store', 26) ?> Mini Tiendas de la comunidad</h1>
<p class="muted mb">Vendedores independientes de KlikCuba. Cada tienda tiene 5 días de prueba gratis y luego una suscripción de <?= money(SUBSCRIPTION_CUP) ?> al mes.</p>

<?php if (!$stores): ?>
  <div class="card empty"><div class="big"><?= icon('leaf', 44) ?></div>Todavía no hay mini tiendas.<div class="mt"><a class="btn btn-violet" href="mi-tienda.php">Abrir mi mini tienda gratis</a></div></div>
<?php else: ?>
  <div class="grid grid-stores">
    <?php foreach ($stores as $s): ?>
      <?php $st = store_status($s); if ($st === 'suspendida'): ?>
        <div class="store-card" style="opacity:.55">
          <img class="logo" src="<?= e($s['photo'] ?: 'assets/img/no-foto.svg') ?>" alt="">
          <h3><?= e($s['name']) ?></h3>
          <p>Esta tienda está suspendida temporalmente.</p>
          <?= store_status_badge($s) ?>
        </div>
      <?php else: ?>
        <div class="store-card">
          <img class="logo" src="<?= e($s['photo'] ?: 'assets/img/no-foto.svg') ?>" alt="">
          <h3><?= e($s['name']) ?></h3>
          <p><?= e(mb_substr($s['description'] ?? '', 0, 110)) ?></p>
          <div class="row mb" style="justify-content:center">
            <?= store_status_badge($s) ?>
            <span class="badge b-info"><?= (int)$s['nprod'] ?> productos</span>
          </div>
          <?php if (!empty($s['province'])): ?>
          <div class="row mb" style="justify-content:center">
            <span class="badge b-info"><?= icon('map-pin', 12) ?> <?= e(province_name($s['province'])) ?><?= municipality_name($s['province'], $s['municipality']) !== '—' ? ' · ' . e(municipality_name($s['province'], $s['municipality'])) : '' ?></span>
          </div>
          <?php endif; ?>
          <?php if ($me && (int)$me['id'] !== (int)$s['owner_id']): ?>
            <form method="post" style="margin-bottom:8px"><?= csrf_field() ?>
              <input type="hidden" name="store_id" value="<?= (int)$s['id'] ?>">
              <input type="hidden" name="accion" value="<?= isset($misSubs[(int)$s['id']]) ? 'desuscribir' : 'suscribir' ?>">
              <button class="btn <?= isset($misSubs[(int)$s['id']]) ? 'btn-outline' : 'btn-yellow' ?> btn-sm" type="submit" style="width:100%">
                <?= isset($misSubs[(int)$s['id']]) ? icon('check', 14) . ' Suscrito' : icon('bell', 14) . ' Suscribirse' ?>
              </button>
            </form>
          <?php endif; ?>
          <a class="btn btn-violet btn-sm" href="tienda.php?id=<?= (int)$s['id'] ?>">Visitar la tienda</a>
        </div>
      <?php endif; ?>
    <?php endforeach; ?>
  </div>
<?php endif; ?>

<div class="card mt" style="text-align:center">
  <h2 style="color:var(--violet-dark)">¿Quieres vender lo tuyo?</h2>
  <p class="muted mb">Abre tu mini tienda gratis: publicas productos con fotos, recibes los pedidos aquí mismo y las gestionas desde tu panel.</p>
  <a class="btn btn-yellow" href="mi-tienda.php"><?= icon('store', 18) ?> Abrir mi mini tienda</a>
</div>

<?php include __DIR__ . '/includes/footer.php'; ?>
