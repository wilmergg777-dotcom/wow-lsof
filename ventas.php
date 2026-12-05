<?php
/** Ventas recibidas del vendedor: pedidos que incluyen productos de su tienda. */
require_once __DIR__ . '/includes/auth.php';
$u = require_seller();
$page_title = 'Ventas Recibidas — ' . SITE_NAME;

$st = db()->prepare('SELECT * FROM stores WHERE owner_id = ? LIMIT 1');
$st->execute([$u['id']]);
$store = $st->fetch();
if (!$store) { flash('Primero crea tu mini tienda.', 'info'); redirect('mi-tienda.php'); }
$sid = (int)$store['id'];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $orderId = (int)($_POST['order_id'] ?? 0);
    $new = $_POST['status'] ?? '';
    // El vendedor solo puede tocar pedidos donde participan sus productos
    $chk = db()->prepare('SELECT COUNT(*) c FROM order_items WHERE order_id = ? AND store_id = ?');
    $chk->execute([$orderId, $sid]);
    if ((int)$chk->fetch()['c'] === 0) { flash('Ese pedido no tiene productos de tu tienda.', 'err'); redirect('ventas.php'); }

    // ── Revisión de la transferencia del comprador ──
    // El dueño de la tienda comprueba el ID con su banco: si recibió el dinero,
    // CONFIRMA (pedido → confirmado); si no, RECHAZA y el comprador envía el ID bueno.
    $accionVenta = $_POST['accion_venta'] ?? '';
    if (in_array($accionVenta, ['confirmar_transfer', 'rechazar_transfer'], true)) {
        $stO = db()->prepare('SELECT * FROM orders WHERE id = ?');
        $stO->execute([$orderId]);
        $o = $stO->fetch();
        if ($o && $o['payment_method'] === 'transferencia' && $o['status'] === 'pendiente' && !empty($o['transfer_id'])) {
            if ($accionVenta === 'confirmar_transfer') {
                db()->prepare('UPDATE orders SET status = "confirmado" WHERE id = ?')->execute([$orderId]);
                notify((int)$o['buyer_id'], 'Transferencia confirmada ✓', 'El dueño de la tienda revisó y CONFIRMÓ la transferencia del pedido ' . $o['code'] . ' (ID: ' . $o['transfer_id'] . '). Tu pedido ya se prepara para la entrega.', 'pedido.php?id=' . $orderId);
                sec_log('transferencia_confirmada', 'Pedido ' . $o['code'] . ': transferencia ' . $o['transfer_id'] . ' confirmada por ' . $store['name'], (int)$u['id']);
                flash('Transferencia del pedido ' . $o['code'] . ' CONFIRMADA. El comprador recibió el aviso.', 'ok');
            } else {
                db()->prepare('UPDATE orders SET transfer_id = NULL WHERE id = ?')->execute([$orderId]);
                notify((int)$o['buyer_id'], 'Transferencia sin confirmar', 'El dueño de la tienda no pudo confirmar el ID «' . $o['transfer_id'] . '» del pedido ' . $o['code'] . '. Coordina por teléfono y envía de nuevo el ID correcto desde el detalle del pedido.', 'pedido.php?id=' . $orderId);
                sec_log('transferencia_rechazada', 'Pedido ' . $o['code'] . ': ID ' . $o['transfer_id'] . ' rechazado por ' . $store['name'], (int)$u['id']);
                flash('ID de transferencia del pedido ' . $o['code'] . ' rechazado: el comprador deberá enviar el correcto.', 'ok');
            }
        }
        redirect('ventas.php');
    }

    $validos = ['pendiente' => 'pendiente', 'confirmado' => 'confirmado', 'entregado' => 'entregado'];
    if (isset($validos[$new])) {
        // Cambia el estado global del pedido (el comprador lo ve)
        db()->prepare('UPDATE orders SET status = ? WHERE id = ?')->execute([$new, $orderId]);
        $st2 = db()->prepare('SELECT o.*, u.id AS buyer_id FROM orders o JOIN users u ON u.id = o.buyer_id WHERE o.id = ?');
        $st2->execute([$orderId]);
        $o = $st2->fetch();
        if ($o) {
            $txt = ['confirmado' => 'El vendedor confirmó tu pedido ' . $o['code'] . '. Prepara el pago o espera la verificación de la transferencia.',
                    'entregado' => 'Tu pedido ' . $o['code'] . ' fue entregado. Entra al pedido, CONFIRMA que lo recibiste y valora la tienda con estrellas ⭐.',
                    'pendiente' => 'Tu pedido ' . $o['code'] . ' volvió a pendiente.'];
            notify((int)$o['buyer_id'], 'Tu pedido ' . $o['code'] . ': ' . ucfirst($new), $txt[$new], 'pedido.php?id=' . $orderId);
            if ($new === 'entregado') sec_log('pedido_entregado', 'Pedido ' . $o['code'] . ' marcado entregado por ' . $store['name'], (int)$u['id']);
        }
        flash($new === 'entregado'
            ? 'Pedido marcado como ENTREGADO. El comprador recibió el aviso para confirmar la recepción y valorar tu tienda con estrellas.'
            : 'Pedido actualizado a «' . ucfirst($new) . '». El comprador recibió un aviso.', 'ok');
    }
    redirect('ventas.php');
}

// Filtro por provincia/municipio
$fProv = trim($_GET['prov'] ?? '');
$fMuni = trim($_GET['muni'] ?? '');
$provs = cuba_provinces();
if ($fProv !== '' && !isset($provs[$fProv])) { $fProv = ''; $fMuni = ''; }
if ($fProv !== '' && $fMuni !== '' && !isset($provs[$fProv]['municipalities'][$fMuni])) { $fMuni = ''; }

$sql = 'SELECT DISTINCT o.*, (SELECT COALESCE(SUM(qty * price_cup),0) FROM order_items oi WHERE oi.order_id = o.id AND oi.store_id = ?) AS mi_parte,
            (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.id AND oi.store_id = ?) AS mis_items,
            (SELECT mu.name FROM users mu WHERE mu.id = o.messenger_id) AS messenger_name
         FROM orders o JOIN order_items oi ON oi.order_id = o.id
         WHERE oi.store_id = ?';
$params = [$sid, $sid, $sid];
if ($fProv !== '') { $sql .= ' AND o.province = ?'; $params[] = $fProv; }
if ($fMuni !== '') { $sql .= ' AND o.municipality = ?'; $params[] = $fMuni; }
$sql .= ' ORDER BY o.id DESC LIMIT 200';
$orders = db()->prepare($sql);
$orders->execute($params);
$pedidos = $orders->fetchAll();
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('receipt', 26) ?> Ventas recibidas — <?= e($store['name']) ?></h1>
<p class="muted mb">Pedidos de la comunidad que incluyen productos tuyos. Cambia el estado para avisar al comprador. Filtra por municipio para ver dónde te compran más.</p>

<!-- Filtro por provincia/municipio -->
<div class="card mb" style="padding:14px 16px">
  <form method="get" class="row" style="gap:8px;flex-wrap:wrap;align-items:flex-end">
    <div>
      <label class="f" style="font-size:12px"><?= icon('map-pin', 14) ?> Filtrar por provincia</label>
      <select class="input" name="prov" id="ventas-prov" onchange="fillMunis(this.value, 'ventas-muni', {allLabel:'— Toda la provincia —'}); this.form.submit()" style="width:auto;padding:8px 12px">
        <option value="">— Todas —</option>
        <?php foreach (province_options() as $slug => $nm): ?>
          <option value="<?= e($slug) ?>" <?= $fProv === $slug ? 'selected' : '' ?>><?= e($nm) ?></option>
        <?php endforeach; ?>
      </select>
    </div>
    <div>
      <label class="f" style="font-size:12px">Municipio</label>
      <select class="input" name="muni" id="ventas-muni" onchange="this.form.submit()" style="width:auto;padding:8px 12px" <?= $fProv === '' ? 'disabled' : '' ?>>
        <option value=""><?= $fProv ? 'Toda la provincia' : '—' ?></option>
        <?php if ($fProv): foreach (municipality_options($fProv) as $slug => $nm): ?>
          <option value="<?= e($slug) ?>" <?= $fMuni === $slug ? 'selected' : '' ?>><?= e($nm) ?></option>
        <?php endforeach; endif; ?>
      </select>
    </div>
    <?php if ($fProv || $fMuni): ?>
      <a class="btn btn-outline" href="ventas.php" style="padding:8px 14px"><?= icon('x', 14) ?> Quitar filtro</a>
    <?php endif; ?>
  </form>
  <?php if ($pedidos): ?>
    <p class="help mt" style="margin-bottom:0">
      <?php if ($fMuni): ?>Mostrando <b><?= count($pedidos) ?></b> venta(s) en <b><?= e(municipality_name($fProv, $fMuni)) ?></b>, <?= e(province_name($fProv)) ?>.
      <?php elseif ($fProv): ?>Mostrando <b><?= count($pedidos) ?></b> venta(s) en <b><?= e(province_name($fProv)) ?></b>.
      <?php else: ?>Mostrando <b><?= count($pedidos) ?></b> venta(s) en total.
      <?php endif; ?>
    </p>
  <?php endif; ?>
</div>

<?php if (!$pedidos): ?>
  <div class="card empty"><div class="big"><?= icon('receipt', 44) ?></div>Todavía no te han comprado. Publica más productos y comparte tu tienda.<div class="mt"><a class="btn btn-violet" href="publicar.php">Publicar producto</a></div></div>
<?php else: ?>
  <?php foreach ($pedidos as $o): ?>
    <?php
    $sti = db()->prepare('SELECT oi.*, u.name AS buyer_name, u.phone AS buyer_phone, u.email AS buyer_email FROM order_items oi JOIN orders o ON o.id = oi.order_id JOIN users u ON u.id = o.buyer_id WHERE oi.order_id = ? AND oi.store_id = ?');
    $sti->execute([(int)$o['id'], $sid]);
    $mis = $sti->fetchAll();
    ?>
    <div class="card mb">
      <div class="row-between">
        <div>
          <b style="font-size:16px"><?= e($o['code']) ?></b>
          <span class="state st-<?= e($o['status']) ?>" style="margin-left:8px"><?= e(ucfirst($o['status'])) ?></span>
          <div class="help"><?= e(fdate($o['created_at'])) ?> · <?= $o['payment_method'] === 'transferencia' ? icon('landmark', 14) . ' Transferencia' . (!empty($o['transfer_id']) ? ' (ID: ' . e($o['transfer_id']) . ')' : ' (sin ID aún)') : icon('banknote', 14) . ' Efectivo' ?></div>
        </div>
        <div style="text-align:right">
          <div class="help">Tu parte</div>
          <div style="font-weight:800;color:var(--violet-dark)">
            <?php
              $misTot = [];
              foreach ($mis as $mi) {
                  $c2 = in_array($mi['currency'] ?? 'CUP', ['CUP', 'USD', 'ZEL'], true) ? $mi['currency'] : 'CUP';
                  $misTot[$c2] = ($misTot[$c2] ?? 0) + ((int)$mi['qty'] * (int)$mi['price_cup']);
              }
              foreach ($misTot as $c2 => $t2) echo e(price_label($t2, $c2)) . '<br>';
            ?>
          </div>
        </div>
      </div>
      <div class="table-wrap mt"><table class="tbl">
        <tr><th>Producto</th><th>Cant.</th><th>Importe</th></tr>
        <?php foreach ($mis as $it): ?>
        <tr><td class="t-title"><?= e($it['title']) ?></td><td><?= (int)$it['qty'] ?></td><td><?= money((int)$it['qty'] * (int)$it['price_cup']) ?></td></tr>
        <?php endforeach; ?>
      </table></div>
      <div class="row mt" style="gap:8px">
        <span class="badge b-info"><?= icon('user', 14) ?> <?= e($mis[0]['buyer_name'] ?? 'Cliente') ?></span>
        <span class="badge b-info"><?= icon('phone', 14) ?> <?= e($o['phone']) ?></span>
        <span class="badge b-info"><?= icon('map-pin', 14) ?> <?= e($o['address']) ?><?php if (!empty($o['province'])): ?> · <?= e(province_name($o['province'])) ?><?php if (!empty($o['municipality'])): ?>, <?= e(municipality_name($o['province'], $o['municipality'])) ?><?php endif; endif; ?></span>
        <a class="badge b-ok" href="<?= e(maps_link($o['delivery_lat'] ?? null, $o['delivery_lng'] ?? null, $o['address'] ?? null, $o['province'] ?? null, $o['municipality'] ?? null)) ?>" target="_blank" rel="noopener"><?= icon('map-pin', 14) ?> Cómo llegar (Google Maps)</a>
        <?php if ($o['note']): ?><span class="badge b-info"><?= icon('message-circle', 14) ?> <?= e($o['note']) ?></span><?php endif; ?>
      </div>
      <div class="row mt" style="gap:8px;flex-wrap:wrap">
        <?php if (!empty($o['messenger_name'])): ?>
          <span class="badge b-ok"><?= icon('bike', 14) ?> Mensajero: <b><?= e($o['messenger_name']) ?></b></span>
        <?php else: ?>
          <span class="badge b-warn"><?= icon('bike', 14) ?> Sin mensajero asignado</span>
        <?php endif; ?>
        <?php if ((int)$o['buyer_confirmed'] === 1): ?>
          <span class="badge b-ok"><?= icon('check', 14) ?> Entrega confirmada por el cliente</span>
        <?php elseif ($o['status'] === 'entregado'): ?>
          <span class="badge b-info">★ Esperando que el cliente confirme y valore</span>
        <?php endif; ?>
        <?php if ($o['payment_method'] === 'transferencia' && $o['status'] === 'pendiente'): ?>
          <?php if (!empty($o['transfer_id'])): ?>
            <span class="badge b-info">ID enviado: <?= e($o['transfer_id']) ?> — en revisión</span>
          <?php else: ?>
            <span class="badge b-warn">Esperando el ID de la transferencia del comprador</span>
          <?php endif; ?>
        <?php endif; ?>
      </div>

      <?php /* Revisión de la transferencia: el dueño confirma o rechaza con su banco */ ?>
      <?php if ($o['payment_method'] === 'transferencia' && $o['status'] === 'pendiente' && !empty($o['transfer_id'])): ?>
        <div class="card mt" style="border:2px solid var(--yellow-dark);padding:12px">
          <b><?= icon('landmark', 16) ?> Transferencia pendiente de revisar (ID: <?= e($o['transfer_id']) ?>)</b>
          <p class="help mb">Comprueba en tu banco que recibiste el pago con este ID. Si coincide, confírmala para que el pedido avance; si no, recházala y el comprador enviará el ID correcto.</p>
          <div class="row" style="gap:8px;flex-wrap:wrap">
            <form method="post" onsubmit="return confirmDel('¿Confirmar que recibiste la transferencia con el ID <?= e($o['transfer_id']) ?>?')"><?= csrf_field() ?>
              <input type="hidden" name="order_id" value="<?= (int)$o['id'] ?>">
              <input type="hidden" name="accion_venta" value="confirmar_transfer">
              <button class="btn btn-green" type="submit" style="font-weight:800"><?= icon('check', 15) ?> Confirmar transferencia</button>
            </form>
            <form method="post" onsubmit="return confirmDel('¿Rechazar este ID? El comprador tendrá que revisar y enviar el correcto.')"><?= csrf_field() ?>
              <input type="hidden" name="order_id" value="<?= (int)$o['id'] ?>">
              <input type="hidden" name="accion_venta" value="rechazar_transfer">
              <button class="btn btn-red btn-sm" type="submit"><?= icon('x', 14) ?> No coincide / rechazar</button>
            </form>
          </div>
        </div>
      <?php endif; ?>
      <div class="row mt" style="gap:8px;flex-wrap:wrap">
        <form method="post" class="row"><?= csrf_field() ?>
          <input type="hidden" name="order_id" value="<?= (int)$o['id'] ?>">
          <label class="f" style="margin:0">Cambiar estado:</label>
          <select class="input" name="status" style="width:auto;padding:7px">
            <option value="pendiente" <?= $o['status'] === 'pendiente' ? 'selected' : '' ?>>Pendiente</option>
            <option value="confirmado" <?= $o['status'] === 'confirmado' ? 'selected' : '' ?>>Confirmado</option>
          </select>
          <button class="btn btn-violet btn-sm" type="submit">Actualizar</button>
        </form>
        <?php if ($o['status'] !== 'entregado' && $o['status'] !== 'cancelado'): ?>
          <form method="post" onsubmit="return confirmDel('¿El pedido <?= e($o['code']) ?> ya fue ENTREGADO al cliente? Le llegará un aviso para confirmar la recepción y valorar tu tienda.')"><?= csrf_field() ?>
            <input type="hidden" name="order_id" value="<?= (int)$o['id'] ?>">
            <input type="hidden" name="status" value="entregado">
            <button class="btn btn-green" type="submit" style="font-weight:800"><?= icon('check', 16) ?> ENTREGADO</button>
          </form>
        <?php endif; ?>
        <a class="btn btn-outline btn-sm" href="pedido.php?id=<?= (int)$o['id'] ?>">Detalles y mensajero</a>
      </div>
    </div>
  <?php endforeach; ?>
<?php endif; ?>

<script>
// Inicializa el select de municipio del filtro si ya hay provincia elegida.
// fillMunis() y window.CUBA_MUNIS vienen del <head> (includes/header.php).
(function(){
  var p = document.getElementById('ventas-prov');
  if (p && p.value) fillMunis(p.value, 'ventas-muni', {allLabel:'Toda la provincia', selected: '<?= e($fMuni) ?>'});
})();
</script>
<?php include __DIR__ . '/includes/footer.php'; ?>
