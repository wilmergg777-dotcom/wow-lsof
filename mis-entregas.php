<?php
/**
 * Mis Entregas — panel del mensajero aprobado.
 * - Entregas disponibles en su zona (mismo municipio primero, luego provincia): puede cogerlas.
 * - Entregas asignadas por los dueños de tienda o el administrador, con el mapa de Google
 *   del destino y los datos de contacto.
 * - Al entregar, el comprador recibe el aviso para confirmar la recepción y valorar con estrellas.
 */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('mis-entregas.php');
$page_title = 'Mis Entregas — ' . SITE_NAME;

$messenger = approved_messenger((int)$u['id']);
if (!$messenger) {
    include __DIR__ . '/includes/header.php';
    echo '<h1 style="color:var(--violet-dark)">' . icon('bike', 26) . ' Mis Entregas</h1>';
    echo '<div class="card empty"><div class="big">' . icon('bike', 44) . '</div>Necesitas un <b>perfil de mensajero aprobado</b> para ver y coger entregas.'
       . '<div class="mt"><a class="btn btn-violet" href="mensajero-kyc.php">Enviar mi perfil de mensajero</a></div></div>';
    include __DIR__ . '/includes/footer.php';
    exit;
}

/* ---------- Acciones ---------- */
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $oid = (int)($_POST['order_id'] ?? 0);
    $accion = $_POST['accion'] ?? '';

    if ($accion === 'coger') {
        if (!rate_limit('coger_entrega', 20, 600)) { flash('Espera un momento.', 'err'); redirect('mis-entregas.php'); }
        $st = db()->prepare("SELECT o.*, u.name AS buyer_name FROM orders o LEFT JOIN users u ON u.id = o.buyer_id
            WHERE o.id = ? AND o.status = 'confirmado' AND o.delivery_state = 'pendiente' AND o.messenger_id IS NULL");
        $st->execute([$oid]);
        $o = $st->fetch();
        if ($o) {
            db()->prepare("UPDATE orders SET messenger_id = ?, delivery_state = 'asignada' WHERE id = ?")->execute([(int)$u['id'], $oid]);
            notify((int)$o['buyer_id'], 'Un mensajero cogió tu pedido ' . $o['code'],
                $messenger['full_name'] . ' (' . ($messenger['vehicle'] ?: 'mensajero') . ', tel. ' . $messenger['phone'] . ') llevará tu pedido a: ' . ($o['address'] ?: '—') . '.', 'pedido.php?id=' . $oid);
            // Avisar a los dueños de las tiendas del pedido
            $sts = db()->prepare('SELECT DISTINCT s.owner_id, s.name FROM order_items oi JOIN stores s ON s.id = oi.store_id WHERE oi.order_id = ?');
            $sts->execute([$oid]);
            foreach ($sts->fetchAll() as $t) {
                notify((int)$t['owner_id'], 'Entrega cogida por un mensajero', 'El mensajero ' . $messenger['full_name'] . ' cogió la entrega del pedido (tienda ' . $t['name'] . ').', 'ventas.php');
            }
            sec_log('entrega_cogida', 'Pedido ' . $o['code'] . ' cogido por ' . $messenger['full_name'], (int)$u['id']);
            flash('Entrega cogida: pedido ' . $o['code'] . '. Ya la tienes en «Mis entregas activas» con el mapa.', 'ok');
        } else {
            flash('Esa entrega ya la cogió otro mensajero o ya no está disponible.', 'err');
        }
        redirect('mis-entregas.php');
    }

    if ($accion === 'entregada') {
        $st = db()->prepare("SELECT o.*, u.name AS buyer_name FROM orders o LEFT JOIN users u ON u.id = o.buyer_id
            WHERE o.id = ? AND o.messenger_id = ? AND o.delivery_state = 'asignada'");
        $st->execute([$oid, (int)$u['id']]);
        $o = $st->fetch();
        if ($o) {
            db()->prepare("UPDATE orders SET delivery_state = 'entregada', status = 'entregado' WHERE id = ?")->execute([$oid]);
            notify((int)$o['buyer_id'], 'Tu pedido ' . $o['code'] . ' fue entregado',
                'El mensajero ' . $messenger['full_name'] . ' te entregó el pedido. Entra AHORA para CONFIRMAR que lo recibiste y valorar la tienda con estrellas ⭐.', 'pedido.php?id=' . $oid);
            $sts = db()->prepare('SELECT DISTINCT s.owner_id FROM order_items oi JOIN stores s ON s.id = oi.store_id WHERE oi.order_id = ?');
            $sts->execute([$oid]);
            foreach ($sts->fetchAll() as $t) {
                notify((int)$t['owner_id'], 'Pedido entregado por el mensajero', 'El mensajero ' . $messenger['full_name'] . ' entregó el pedido. Espera a que el cliente lo confirme y te valore con estrellas.', 'ventas.php');
            }
            sec_log('entrega_completada', 'Pedido ' . $o['code'] . ' entregado por ' . $messenger['full_name'], (int)$u['id']);
            flash('¡Entrega marcada! El comprador recibió el aviso para confirmar y valorar con estrellas.', 'ok');
        } else {
            flash('No encontramos esa entrega activa a tu nombre.', 'err');
        }
        redirect('mis-entregas.php');
    }
}

/* ---------- Consultas ---------- */
// Disponibles: confirmados, sin mensajero; primero mismo municipio, luego misma provincia
$st = db()->prepare("SELECT o.*, u.name AS buyer_name,
        (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.id) AS nitems
    FROM orders o LEFT JOIN users u ON u.id = o.buyer_id
    WHERE o.status = 'confirmado' AND o.delivery_state = 'pendiente' AND o.messenger_id IS NULL
    ORDER BY (o.municipality = ?) DESC, (o.province = ?) DESC, o.id DESC LIMIT 40");
$st->execute([$messenger['municipality'] ?? '', $messenger['province'] ?? '']);
$disponibles = $st->fetchAll();

// Mis entregas activas
$st = db()->prepare("SELECT o.*, u.name AS buyer_name,
        (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.id) AS nitems
    FROM orders o LEFT JOIN users u ON u.id = o.buyer_id
    WHERE o.messenger_id = ? AND o.delivery_state = 'asignada' ORDER BY o.id DESC LIMIT 40");
$st->execute([(int)$u['id']]);
$activas = $st->fetchAll();

// Historial reciente
$st = db()->prepare("SELECT o.*, u.name AS buyer_name,
        (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.id) AS nitems
    FROM orders o LEFT JOIN users u ON u.id = o.buyer_id
    WHERE o.messenger_id = ? AND o.delivery_state = 'entregada' ORDER BY o.id DESC LIMIT 20");
$st->execute([(int)$u['id']]);
$historial = $st->fetchAll();

/* Artículos y tiendas de un pedido (con contacto del vendedor) */
function entrega_items(int $oid): array {
    $st = db()->prepare('SELECT oi.*, s.name AS store_name, u.name AS owner_name, u.phone AS owner_phone
        FROM order_items oi
        LEFT JOIN stores s ON s.id = oi.store_id
        LEFT JOIN users u ON u.id = s.owner_id
        WHERE oi.order_id = ?');
    $st->execute([$oid]);
    return $st->fetchAll();
}

/* Tarjeta de una entrega: datos + mapa de Google + acciones */
function entrega_card(array $o, string $modo): void {
    $items = entrega_items((int)$o['id']);
    $destino = (!empty($o['delivery_lat']) && !empty($o['delivery_lng']))
        ? $o['delivery_lat'] . ',' . $o['delivery_lng']
        : trim(($o['address'] ?: '') . ', ' . municipality_name($o['province'] ?? null, $o['municipality'] ?? null) . ', ' . province_name($o['province'] ?? null) . ', Cuba', ', ');
    $dirLink = 'https://www.google.com/maps/dir/?api=1&destination=' . urlencode($destino);
    ?>
    <div class="card mb">
      <div class="row-between">
        <div>
          <b style="font-size:16px"><?= e($o['code']) ?></b>
          <span class="badge <?= $modo === 'activa' ? 'b-info' : ($modo === 'disponible' ? 'b-warn' : 'b-ok') ?>" style="margin-left:8px"><?= $modo === 'activa' ? 'En curso' : ($modo === 'disponible' ? 'Disponible' : 'Entregada') ?></span>
          <div class="help"><?= e(fdate($o['created_at'])) ?> · <?= $o['payment_method'] === 'transferencia' ? icon('landmark', 14) . ' Pagado por transferencia' : icon('banknote', 14) . ' <b>Cobrar ' . money($o['total_cup']) . ' en efectivo</b>' ?></div>
        </div>
        <div style="text-align:right">
          <div class="help">Artículos</div>
          <div style="font-weight:800"><?= (int)$o['nitems'] ?></div>
        </div>
      </div>

      <div class="row mt" style="gap:8px;flex-wrap:wrap">
        <span class="badge b-info"><?= icon('user', 14) ?> <?= e($o['buyer_name'] ?? 'Cliente') ?></span>
        <span class="badge b-info"><?= icon('phone', 14) ?> <?= e($o['phone']) ?></span>
        <span class="badge b-info"><?= icon('map-pin', 14) ?> <?= e($o['address']) ?><?php if (!empty($o['province'])): ?> · <?= e(province_name($o['province'])) ?><?= !empty($o['municipality']) ? ', ' . e(municipality_name($o['province'], $o['municipality'])) : '' ?><?php endif; ?></span>
        <?php if ($o['note']): ?><span class="badge b-info"><?= icon('message-circle', 14) ?> <?= e($o['note']) ?></span><?php endif; ?>
        <a class="badge b-ok" href="<?= e($dirLink) ?>" target="_blank" rel="noopener"><?= icon('map-pin', 14) ?> Cómo llegar</a>
      </div>

      <div class="grid mt" style="grid-template-columns:1fr;gap:10px">
        <?= google_maps_embed($o['delivery_lat'] ?? null, $o['delivery_lng'] ?? null, $o['address'] ?? null, $o['province'] ?? null, $o['municipality'] ?? null, 260) ?>
      </div>

      <div class="table-wrap mt"><table class="tbl">
        <tr><th>Producto</th><th>Tienda</th><th>Contacto vendedor</th><th>Importe</th></tr>
        <?php foreach ($items as $it): ?>
        <tr>
          <td class="t-title"><?= (int)$it['qty'] ?> × <?= e($it['title']) ?></td>
          <td><?= $it['store_name'] ? e($it['store_name']) : '<span class="badge b-info">KlikCuba (oficial)</span>' ?></td>
          <td class="help"><?= $it['owner_name'] ? e($it['owner_name']) . ' · ' . e($it['owner_phone'] ?: '—') : '—' ?></td>
          <td style="white-space:nowrap"><?= money((int)$it['qty'] * (int)$it['price_cup']) ?></td>
        </tr>
        <?php endforeach; ?>
      </table></div>

      <div class="row mt" style="gap:8px">
        <?php if ($modo === 'disponible'): ?>
          <form method="post" onsubmit="return confirmDel('¿Coger esta entrega? Quedará asignada a ti y verás el mapa en «Mis entregas activas».')"><?= csrf_field() ?>
            <input type="hidden" name="accion" value="coger">
            <input type="hidden" name="order_id" value="<?= (int)$o['id'] ?>">
            <button class="btn btn-violet" type="submit"><?= icon('bike', 16) ?> Coger esta entrega</button>
          </form>
        <?php elseif ($modo === 'activa'): ?>
          <form method="post" onsubmit="return confirmDel('¿Ya entregaste el pedido <?= e($o['code']) ?> al cliente? Le llegará el aviso para confirmar la recepción y valorar la tienda.')"><?= csrf_field() ?>
            <input type="hidden" name="accion" value="entregada">
            <input type="hidden" name="order_id" value="<?= (int)$o['id'] ?>">
            <button class="btn btn-green" type="submit" style="font-weight:800"><?= icon('check', 16) ?> ENTREGADO al cliente</button>
          </form>
        <?php else: ?>
          <span class="help">Entrega completada<?= !empty($o['confirmed_at']) ? ' y confirmada por el cliente el ' . e(fdate($o['confirmed_at'])) : '. Esperando la confirmación del cliente.' ?></span>
        <?php endif; ?>
        <a class="btn btn-outline btn-sm" href="pedido.php?id=<?= (int)$o['id'] ?>">Ver pedido</a>
      </div>
    </div>
    <?php
}

include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('bike', 26) ?> Mis Entregas</h1>
<p class="muted mb">Hola <b><?= e($messenger['full_name']) ?></b> — mensajero aprobado en <b><?= e(province_name($messenger['province'])) ?><?= !empty($messenger['municipality']) ? ', ' . e(municipality_name($messenger['province'], $messenger['municipality'])) : '' ?></b> (<?= e($messenger['vehicle'] ?: '—') ?>). Las entregas de tu municipio y provincia aparecen primero.</p>

<?php if ($activas): ?>
  <div class="section-title"><h2>Entregas asignadas a mí (<?= count($activas) ?>)</h2></div>
  <?php foreach ($activas as $o): entrega_card($o, 'activa'); endforeach; ?>
<?php endif; ?>

<div class="section-title"><h2>Entregas disponibles en mi zona (<?= count($disponibles) ?>)</h2></div>
<?php if (!$disponibles): ?>
  <div class="card empty">Ahora mismo no hay entregas abiertas en tu zona. Vuelve más tarde: cuando un cliente confirme un pago, la entrega aparecerá aquí o te la asignarán.</div>
<?php else: ?>
  <?php foreach ($disponibles as $o): entrega_card($o, 'disponible'); endforeach; ?>
<?php endif; ?>

<?php if ($historial): ?>
  <div class="section-title"><h2>Entregas completadas (<?= count($historial) ?>)</h2></div>
  <?php foreach ($historial as $o): entrega_card($o, 'historial'); endforeach; ?>
<?php endif; ?>

<?php include __DIR__ . '/includes/footer.php'; ?>
