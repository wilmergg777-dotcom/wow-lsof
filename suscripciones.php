<?php
/** Mis suscripciones: las tiendas que el usuario sigue (recibe sus avisos). */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('suscripciones.php');
$page_title = 'Mis suscripciones — ' . SITE_NAME;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    if (!rate_limit('suscripcion', 30, 300)) { flash('Espera un momento antes de volver a intentarlo.', 'err'); }
    elseif (($_POST['accion'] ?? '') === 'desuscribir') {
        $sid = (int)($_POST['store_id'] ?? 0);
        store_unsubscribe($sid, (int)$u['id']);
        flash('Dejaste de seguir la tienda. Ya no recibirás sus avisos.', 'info');
    }
    redirect('suscripciones.php');
}

// Tiendas que sigo, con lo básico para pintar cada tarjeta
$st = db()->prepare('SELECT s.id, s.name, s.slug, s.description, s.photo, s.province, s.municipality, s.trial_until, s.subscription_until, s.admin_exempt, ss.created_at AS suscrito_el
                     FROM store_subscriptions ss
                     JOIN stores s ON s.id = ss.store_id
                     WHERE ss.user_id = ?
                     ORDER BY ss.created_at DESC');
$st->execute([(int)$u['id']]);
$subscripciones = $st->fetchAll();

include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('bell', 26) ?> Mis suscripciones</h1>
<p class="muted mb">Estas son las mini tiendas que sigues. Cuando cualquiera de ellas publique una oferta, te llega un aviso aquí y en la app. Las tiendas que <b>no</b> sigues no te mandan nada: así la bandeja se queda limpia aunque haya muchas tiendas publicando.</p>

<?php if (!$subscripciones): ?>
  <div class="card empty"><div class="big"><?= icon('bell', 44) ?></div>Todavía no sigues ninguna mini tienda.<div class="mt">Busca tiendas que te gusten y toca «Suscribirse a sus ofertas» para recibir sus avisos.</div><div class="mt"><a class="btn btn-violet" href="tiendas.php"><?= icon('store', 18) ?> Ver las mini tiendas</a></div></div>
<?php else: ?>
  <div class="grid grid-stores">
    <?php foreach ($subscripciones as $s): ?>
      <div class="store-card">
        <img class="logo" src="<?= e($s['photo'] ?: 'assets/img/no-foto.svg') ?>" alt="">
        <h3><?= e($s['name']) ?></h3>
        <p><?= e(mb_substr($s['description'] ?? '', 0, 110)) ?></p>
        <div class="row mb" style="justify-content:center">
          <?= store_status_badge($s) ?>
          <span class="badge b-info"><?= icon('bell', 12) ?> Desde <?= e(fdate($s['suscrito_el'])) ?></span>
        </div>
        <form method="post" style="margin-bottom:8px"><?= csrf_field() ?>
          <input type="hidden" name="store_id" value="<?= (int)$s['id'] ?>">
          <input type="hidden" name="accion" value="desuscribir">
          <button class="btn btn-outline btn-sm" type="submit" style="width:100%"><?= icon('x', 14) ?> Dejar de seguir</button>
        </form>
        <a class="btn btn-violet btn-sm" href="tienda.php?id=<?= (int)$s['id'] ?>">Visitar la tienda</a>
      </div>
    <?php endforeach; ?>
  </div>
<?php endif; ?>

<div class="card mt" style="text-align:center">
  <h2 style="color:var(--violet-dark)">¿Buscas más tiendas?</h2>
  <p class="muted mb">Entra al listado de mini tiendas, visita las que te interesen y suscríbete con un toque. Puedes dejar de seguir cuando quieras desde aquí.</p>
  <a class="btn btn-yellow" href="tiendas.php"><?= icon('store', 18) ?> Ver las mini tiendas</a>
</div>

<?php include __DIR__ . '/includes/footer.php'; ?>
