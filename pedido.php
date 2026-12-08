<?php
/** Detalle de un pedido del comprador: datos, pago y acciones. */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('pedidos.php');

$id = (int)($_GET['id'] ?? 0);
$st = db()->prepare('SELECT * FROM orders WHERE id = ?');
$st->execute([$id]);
$o = $st->fetch();

// El pedido lo ve el comprador; también un vendedor con productos en él o un administrador.
$isBuyer = $o && (int)$o['buyer_id'] === (int)$u['id'];
$isStaff = false;
if ($o && !$isBuyer) {
    if ($u['role'] === 'admin') {
        $isStaff = true;
    } else {
        $chk = db()->prepare('SELECT COUNT(*) c FROM order_items WHERE order_id = ? AND store_id IN (SELECT id FROM stores WHERE owner_id = ?)');
        $chk->execute([$id, $u['id']]);
        $isStaff = (int)$chk->fetch()['c'] > 0;
    }
}
if (!$o || (!$isBuyer && !$isStaff)) { flash('No encontramos ese pedido.', 'err'); redirect('pedidos.php'); }

$sti = db()->prepare('SELECT oi.*, s.name AS store_name, s.id AS sid FROM order_items oi LEFT JOIN stores s ON s.id = oi.store_id WHERE oi.order_id = ?');
$sti->execute([$id]);
$items = $sti->fetchAll();

// Tiendas distintas que participan en el pedido (para las valoraciones)
$storesInOrder = [];
foreach ($items as $it) {
    if (!empty($it['sid']) && !isset($storesInOrder[(int)$it['sid']])) {
        $storesInOrder[(int)$it['sid']] = ['id' => (int)$it['sid'], 'name' => $it['store_name']];
    }
}

// Totales del pedido por moneda (CUP / USD / ZEL): cada producto se cobra
// en la moneda que eligió su vendedor al crear la venta.
$totalesPedido = [];
foreach ($items as $it) {
    $cur = in_array($it['currency'] ?? 'CUP', ['CUP', 'USD', 'ZEL'], true) ? $it['currency'] : 'CUP';
    $totalesPedido[$cur] = ($totalesPedido[$cur] ?? 0) + ((int)$it['price_cup'] * (int)$it['qty']);
}

// Enviar el ID de la transferencia más tarde (solo el comprador)
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['accion'] ?? '') === 'transfer' && $isBuyer) {
    csrf_check();
    $tid = mb_substr(trim($_POST['transfer_id'] ?? ''), 0, 80);
    if (mb_strlen($tid) < 4) {
        flash('Escribe el ID completo de la transferencia (aparece en el comprobante del banco).', 'err');
    } else {
        db()->prepare('UPDATE orders SET transfer_id = ? WHERE id = ?')->execute([$tid, $id]);
        // Avisa a los DUEÑOS de las tiendas implicadas: ellos revisan el ID
        // con su banco y confirman (o rechazan) la transferencia. No hay
        // intermediario: el dinero va directo del comprador al vendedor.
        $stOw = db()->prepare('SELECT DISTINCT s.owner_id, s.name FROM order_items oi JOIN stores s ON s.id = oi.store_id WHERE oi.order_id = ? AND oi.store_id IS NOT NULL');
        $stOw->execute([$id]);
        foreach ($stOw->fetchAll() as $ow) {
            notify((int)$ow['owner_id'], 'ID de transferencia para revisar', 'El comprador envió el ID «' . $tid . '» para el pedido ' . $o['code'] . ' (tienda ' . $ow['name'] . '). Revísalo con tu banco y confirma o rechaza la transferencia en Ventas recibidas.', 'ventas.php');
        }
        foreach (db()->query("SELECT id FROM users WHERE role = 'admin'")->fetchAll() as $adm) {
            notify((int)$adm['id'], 'ID de transferencia enviado', 'El cliente envió el ID de la transferencia del pedido ' . $o['code'] . ': ' . $tid, 'admin/pedidos.php');
        }
        sec_log('transferencia_enviada', 'Pedido ' . $o['code'] . ': ID ' . $tid, (int)$u['id']);
        flash('¡Listo! Guardamos el ID de tu transferencia. El dueño de la tienda la revisará y te avisará si queda confirmada.', 'ok');
        redirect('pedido.php?id=' . $id);
    }
}
// ── Vendedor/administrador: revisar la transferencia del comprador ──
// El dueño de la tienda comprueba el ID con su banco: si es correcto la
// CONFIRMA (pedido → confirmado); si no, la RECHAZA (pide el ID bueno).
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $isStaff && in_array($_POST['accion'] ?? '', ['confirmar_transfer', 'rechazar_transfer'], true)) {
    csrf_check();
    if ($o['payment_method'] === 'transferencia' && $o['status'] === 'pendiente' && !empty($o['transfer_id'])) {
        if ($_POST['accion'] === 'confirmar_transfer') {
            db()->prepare('UPDATE orders SET status = "confirmado" WHERE id = ?')->execute([$id]);
            notify((int)$o['buyer_id'], 'Transferencia confirmada ✓', 'El dueño de la tienda revisó y CONFIRMÓ la transferencia del pedido ' . $o['code'] . ' (ID: ' . $o['transfer_id'] . '). Tu pedido ya se prepara para la entrega.', 'pedido.php?id=' . $id);
            sec_log('transferencia_confirmada', 'Pedido ' . $o['code'] . ': transferencia ' . $o['transfer_id'] . ' confirmada', (int)$u['id']);
            flash('Transferencia CONFIRMADA: el comprador recibió el aviso y el pedido pasa a «confirmado».', 'ok');
        } else {
            db()->prepare('UPDATE orders SET transfer_id = NULL WHERE id = ?')->execute([$id]);
            notify((int)$o['buyer_id'], 'Transferencia sin confirmar', 'El dueño de la tienda no pudo confirmar el ID «' . $o['transfer_id'] . '» del pedido ' . $o['code'] . '. Coordinar por teléfono y enviar de nuevo el ID correcto desde este pedido.', 'pedido.php?id=' . $id);
            sec_log('transferencia_rechazada', 'Pedido ' . $o['code'] . ': ID ' . $o['transfer_id'] . ' rechazado', (int)$u['id']);
            flash('Transferencia NO confirmada: el comprador recibió un aviso para enviar el ID correcto.', 'ok');
        }
        redirect('pedido.php?id=' . $id);
    }
    redirect('pedido.php?id=' . $id);
}
// Cancelar el pedido si sigue pendiente (solo el comprador)
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['accion'] ?? '') === 'cancelar' && $isBuyer) {
    csrf_check();
    if ($o['status'] === 'pendiente') {
        db()->prepare('UPDATE orders SET status = "cancelado" WHERE id = ?')->execute([$id]);
        foreach ($items as $it) if (!empty($it['product_id'])) {
            db()->prepare('UPDATE products SET stock = stock + ? WHERE id = ?')->execute([(int)$it['qty'], (int)$it['product_id']]);
        }
        notify((int)$u['id'], 'Pedido ' . $o['code'] . ' cancelado', 'Cancelaste tu pedido. El stock de los productos volvió a la tienda.', 'pedidos.php');
        sec_log('pedido_cancelado', 'Pedido ' . $o['code'], (int)$u['id']);
        flash('Pedido cancelado. Los productos volvieron al inventario.', 'ok');
        redirect('pedido.php?id=' . $id);
    }
}

// ── Confirmar la entrega (comprador) y valorar las tiendas con estrellas ──
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['accion'] ?? '') === 'confirmar' && $isBuyer) {
    csrf_check();
    if ($o['status'] === 'entregado' && (int)$o['buyer_confirmed'] === 0) {
        db()->prepare('UPDATE orders SET buyer_confirmed = 1, confirmed_at = ? WHERE id = ?')
            ->execute([date('Y-m-d H:i:s'), $id]);
        $nResenas = 0;
        foreach ($storesInOrder as $sInfo) {
            $sid = $sInfo['id'];
            $rating = (int)($_POST['rating_' . $sid] ?? 0);
            if ($rating < 1 || $rating > 5) continue;
            $comment = mb_substr(trim($_POST['comment_' . $sid] ?? ''), 0, 600);
            save_store_review($sid, $id, (int)$u['id'], $rating, $comment);
            $nResenas++;
            $own = db()->prepare('SELECT owner_id, name FROM stores WHERE id = ?');
            $own->execute([$sid]);
            if ($t = $own->fetch()) {
                notify((int)$t['owner_id'], 'Nueva valoración: ' . $rating . '★ en ' . $t['name'],
                    $u['name'] . ' valoró tu tienda con ' . $rating . ' de 5 estrellas' . ($comment ? ': «' . $comment . '»' : '.') . ' (pedido ' . $o['code'] . '). Con más estrellas tus productos ganan prioridad en el catálogo.',
                    'tienda.php?id=' . $sid);
            }
        }
        // Avisa al mensajero (si lo hay) de que el cliente confirmó la entrega
        if (!empty($o['messenger_id'])) {
            notify((int)$o['messenger_id'], 'Entrega confirmada', 'El cliente confirmó la recepción del pedido ' . $o['code'] . '. ¡Buen trabajo!', 'mis-entregas.php');
        }
        sec_log('entrega_confirmada', 'Pedido ' . $o['code'] . ' confirmado por el comprador' . ($nResenas ? ' con ' . $nResenas . ' valoración(es)' : ''), (int)$u['id']);
        flash('¡Gracias! Confirmamos tu entrega' . ($nResenas ? ' y guardamos tus valoraciones con estrellas' : '') . '.', 'ok');
        redirect('pedido.php?id=' . $id);
    }
    redirect('pedido.php?id=' . $id);
}

// ── Asignar / liberar mensajero (vendedor con productos en el pedido o administrador) ──
if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['accion'] ?? '') === 'mensajero' && $isStaff) {
    csrf_check();
    $mid = (int)($_POST['messenger_id'] ?? 0);
    if ($mid > 0) {
        $mst = db()->prepare("SELECT m.*, u.name AS uname FROM messengers m JOIN users u ON u.id = m.user_id WHERE m.id = ? AND m.status = 'aprobado' LIMIT 1");
        $mst->execute([$mid]);
        $m = $mst->fetch();
        if ($m) {
            db()->prepare("UPDATE orders SET messenger_id = ?, delivery_state = 'asignada' WHERE id = ?")
                ->execute([(int)$m['user_id'], $id]);
            notify((int)$m['user_id'], 'Te asignaron una entrega',
                'El pedido ' . $o['code'] . ' te fue asignado. Entrega en: ' . ($o['address'] ?: '—') . ' (' . province_name($o['province'] ?? null) . ($o['municipality'] ? ', ' . municipality_name($o['province'] ?? null, $o['municipality']) : '') . '). Abre «Mis entregas» para ver el mapa de Google y los datos de contacto.',
                'mis-entregas.php');
            notify((int)$o['buyer_id'], 'Mensajero asignado a tu pedido ' . $o['code'],
                $m['uname'] . ' (' . ($m['vehicle'] ?: 'mensajero') . ') llevará tu pedido. Si algo cambia, coordina por el teléfono ' . $m['phone'] . '.', 'pedido.php?id=' . $id);
            sec_log('mensajero_asignado', 'Pedido ' . $o['code'] . ' → mensajero ' . $m['uname'], (int)$u['id']);
            flash('Mensajero asignado: ' . $m['uname'] . '. Ya ve la entrega con el mapa de Google en su panel «Mis entregas».', 'ok');
        }
    } else {
        db()->prepare("UPDATE orders SET messenger_id = NULL, delivery_state = 'pendiente' WHERE id = ?")->execute([$id]);
        flash('Entrega liberada: quedó abierta para que cualquier mensajero de la zona la coja.', 'ok');
    }
    redirect('pedido.php?id=' . $id);
}

// Mensajero actual del pedido y catálogo de mensajeros aprobados (ordenados por zona)
$curMessenger = null;
if (!empty($o['messenger_id'])) {
    $stm = db()->prepare("SELECT m.*, u.name AS uname FROM messengers m JOIN users u ON u.id = m.user_id WHERE m.user_id = ? LIMIT 1");
    $stm->execute([(int)$o['messenger_id']]);
    $curMessenger = $stm->fetch() ?: null;
}
$messengers = [];
if ($isStaff) {
    $mst2 = db()->prepare("SELECT m.id, m.user_id, m.full_name, m.vehicle, m.phone, m.province, m.municipality
        FROM messengers m WHERE m.status = 'aprobado'
        ORDER BY (m.municipality = ?) DESC, (m.province = ?) DESC, m.full_name ASC LIMIT 200");
    $mst2->execute([$o['municipality'] ?? '', $o['province'] ?? '']);
    $messengers = $mst2->fetchAll();
}

$pay = payment_data();

// Datos para transferir por tienda: el dinero de la venta va directo al vendedor
$storesPay = [];
$stPay = db()->prepare('SELECT DISTINCT oi.store_id, s.name AS store_name FROM order_items oi LEFT JOIN stores s ON s.id = oi.store_id WHERE oi.order_id = ? AND oi.store_id IS NOT NULL');
$stPay->execute([$id]);
foreach ($stPay->fetchAll() as $sp) {
    $storesPay[] = ['name' => $sp['store_name'], 'data' => store_pay_data((int)$sp['store_id'])];
}
$page_title = 'Pedido ' . $o['code'] . ' — ' . SITE_NAME;
include __DIR__ . '/includes/header.php';
?>
<div class="breadcrumb">
  <?php if ($isStaff): ?>
    <a href="<?= $u['role'] === 'admin' ? 'admin/pedidos.php' : 'ventas.php' ?>"><?= $u['role'] === 'admin' ? 'Administración · Pedidos' : 'Mis ventas' ?></a> › Pedido <?= e($o['code']) ?>
    <span class="badge b-info" style="margin-left:6px">Vista del <?= $u['role'] === 'admin' ? 'administrador' : 'vendedor' ?></span>
  <?php else: ?>
    <a href="pedidos.php">Mis Pedidos</a> › Pedido <?= e($o['code']) ?>
  <?php endif; ?>
</div>
<h1 style="color:var(--violet-dark)"><?= icon('package', 26) ?> Pedido <?= e($o['code']) ?>
  <span class="state st-<?= e($o['status']) ?>" style="vertical-align:middle;margin-left:8px"><?= e(ucfirst($o['status'])) ?></span>
  <?php if ($isBuyer && (int)$o['buyer_confirmed'] === 1): ?>
    <span class="badge b-ok" style="vertical-align:middle;margin-left:8px"><?= icon('check', 14) ?> Entrega confirmada</span>
  <?php endif; ?>
</h1>
<p class="muted mb">Creado el <?= e(fdate($o['created_at'])) ?></p>

<div class="grid grid-cols-2">
  <div class="card">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:10px">Artículos</h2>
    <div class="table-wrap"><table class="tbl">
      <?php foreach ($items as $it): ?>
      <tr>
        <td class="row" style="gap:10px">
          <img class="thumb-sm" src="<?= e($it['photo'] ?: 'assets/img/no-foto.svg') ?>" alt="">
          <div>
            <b><?= e($it['title']) ?></b><br>
            <?php if (!empty($it['sid'])): ?><a class="help" href="tienda.php?id=<?= (int)$it['sid'] ?>">Tienda: <?= e($it['store_name']) ?></a><?php endif; ?>
          </div>
        </td>
        <td style="white-space:nowrap"><?= (int)$it['qty'] ?> × <?= e(price_label($it['price_cup'], $it['currency'] ?? 'CUP')) ?></td>
      </tr>
      <?php endforeach; ?>
      <tr><td style="text-align:right;font-weight:800">TOTAL</td><td style="font-weight:800;color:var(--violet-dark)">
        <?php foreach ($totalesPedido as $cur => $t): ?><?= e(price_label($t, $cur)) ?><br><?php endforeach; ?>
      </td></tr>
    </table></div>
  </div>

  <div class="card">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:10px">Entrega y pago</h2>
    <div class="row"><b>Dirección:</b><span><?= e($o['address']) ?></span></div>
    <div class="row"><b>Ubicación:</b><span><?= e(province_name($o['province'] ?? null)) ?><?= $o['municipality'] ? ' · ' . e(municipality_name($o['province'] ?? null, $o['municipality'])) : '' ?></span></div>
    <?php
      $glink = maps_link($o['delivery_lat'] ?? null, $o['delivery_lng'] ?? null, $o['address'] ?? null, $o['province'] ?? null, $o['municipality'] ?? null);
    ?>
    <div class="row"><b>Mapa:</b><a href="<?= e($glink) ?>" target="_blank" rel="noopener" class="btn btn-outline btn-sm"><?= icon('map-pin', 14) ?> Ver en Google Maps</a></div>
    <div class="row"><b>Mensajero:</b>
      <?php if ($curMessenger): ?>
        <span><?= icon('bike', 14) ?> <b><?= e($curMessenger['uname']) ?></b> · <?= e($curMessenger['phone']) ?> · <?= e($curMessenger['vehicle'] ?: '—') ?>
          <span class="badge <?= ($o['delivery_state'] ?? 'pendiente') === 'entregada' ? 'b-ok' : 'b-info' ?>"><?= e(ucfirst($o['delivery_state'] ?? 'pendiente')) ?></span>
        </span>
      <?php else: ?>
        <span class="help">Sin asignar todavía — el vendedor puede asignar uno aquí o cualquier mensajero de la zona puede coger la entrega en «Mis entregas».</span>
      <?php endif; ?>
    </div>
    <?php if (($o['delivery_lat'] ?? null) && ($o['delivery_lng'] ?? null)): ?>
      <div id="mapa-pedido" style="height:240px;border-radius:10px;overflow:hidden;border:1px solid var(--violet-border);margin:10px 0"></div>
    <?php endif; ?>
    <div class="row"><b>Teléfono:</b><span><?= e($o['phone']) ?></span></div>
    <?php if ($o['note']): ?><div class="row"><b>Nota:</b><span><?= e($o['note']) ?></span></div><?php endif; ?>
    <div class="row"><b>Método:</b><span><?= $o['payment_method'] === 'transferencia' ? icon('landmark', 14) . ' Transferencia bancaria' : icon('banknote', 14) . ' Efectivo' ?></span></div>

    <?php if ($o['payment_method'] === 'transferencia'): ?>
      <?php if ($storesPay): foreach ($storesPay as $spp): ?>
        <div class="paydata">
          <h3>Datos para transferir a la tienda <?= e($spp['name']) ?></h3>
          <?php if ($spp['data']): ?>
            <div class="row"><b>Banco:</b><span><?= e($spp['data']['bank']['bank_name']) ?></span></div>
            <div class="row"><b>Tarjeta/Cuenta:</b><span><?= e(card_format($spp['data']['bank']['account_number'])) ?></span></div>
            <div class="row"><b>Titular:</b><span><?= e($spp['data']['bank']['holder']) ?></span></div>
            <div class="row"><b>Teléfono:</b><span><?= e($spp['data']['bank']['phone'] ?? '—') ?></span></div>
          <?php else: ?>
            <p class="help">Esta tienda todavía no configuró sus datos de transferencia. Coordina el pago directamente con el vendedor o elige efectivo en tu próxima compra.</p>
          <?php endif; ?>
        </div>
      <?php endforeach; ?>
        <p class="help">El dinero de la transferencia va DIRECTO del comprador al dueño de la tienda: no hay intermediario. La plataforma solo cobra la suscripción mensual de la mini tienda.</p>
      <?php else: ?>
        <div class="paydata">
          <h3>Datos para transferir</h3>
          <div class="row"><b>Banco:</b><span><?= e($pay['bank_name'] ?? '—') ?></span></div>
          <div class="row"><b>Tarjeta:</b><span><?= e(card_format($pay['card_number'] ?? null)) ?></span></div>
          <div class="row"><b>Titular:</b><span><?= e($pay['holder'] ?? '—') ?></span></div>
          <div class="row"><b>Teléfono:</b><span><?= e($pay['phone'] ?? '—') ?></span></div>
        </div>
      <?php endif; ?>
      <div class="row mb">
        <b>ID de la transferencia:</b>
        <span><?= $o['transfer_id'] ? '<span class="badge b-ok">' . e($o['transfer_id']) . '</span>' : '<span class="badge b-warn">Sin enviar</span>' ?></span>
        <?php if ($o['transfer_id'] && $o['status'] === 'pendiente'): ?>
          <span class="badge b-info"><?= icon('eye', 13) ?> En revisión del dueño de la tienda</span>
        <?php elseif ($o['transfer_id'] && $o['status'] === 'confirmado'): ?>
          <span class="badge b-ok"><?= icon('check', 13) ?> Transferencia confirmada por el dueño</span>
        <?php endif; ?>
      </div>
      <?php if ($isBuyer && !$o['transfer_id'] && $o['status'] === 'pendiente'): ?>
        <form method="post"><?= csrf_field() ?>
          <input type="hidden" name="accion" value="transfer">
          <label class="f">Envía el ID de tu transferencia</label>
          <div class="row">
            <input class="input" name="transfer_id" placeholder="Ej: TB 0012345678" required style="max-width:280px">
            <button class="btn btn-violet" type="submit">Guardar ID</button>
          </div>
          <p class="help mt">El ID aparece en el comprobante del banco o de la app de transferencia (Transfermóvil, EnZona…). Al enviarlo, el dueño de la tienda recibe un aviso y la revisa.</p>
        </form>
      <?php endif; ?>
      <?php /* Vendedor / administrador: confirmar o rechazar la transferencia */ ?>
      <?php if ($isStaff && $o['transfer_id'] && $o['status'] === 'pendiente'): ?>
        <div class="card mt" style="border:2px solid var(--yellow-dark);padding:12px">
          <b><?= icon('landmark', 16) ?> Revisión de la transferencia</b>
          <p class="help mb">Comprueba en tu banco que recibiste el importe del pedido con el ID «<?= e($o['transfer_id']) ?>». Si coincide, confírmala; si no, recházala y el comprador deberá enviar el ID correcto.</p>
          <div class="row" style="gap:8px;flex-wrap:wrap">
            <form method="post" onsubmit="return confirmDel('¿Confirmar que recibiste la transferencia con el ID <?= e($o['transfer_id']) ?>?')"><?= csrf_field() ?>
              <input type="hidden" name="accion" value="confirmar_transfer">
              <button class="btn btn-green" type="submit" style="font-weight:800"><?= icon('check', 15) ?> Confirmar transferencia</button>
            </form>
            <form method="post" onsubmit="return confirmDel('¿Rechazar este ID? El comprador tendrá que revisar y enviar el correcto.')"><?= csrf_field() ?>
              <input type="hidden" name="accion" value="rechazar_transfer">
              <button class="btn btn-red btn-sm" type="submit"><?= icon('x', 14) ?> No coincide / rechazar</button>
            </form>
          </div>
        </div>
      <?php endif; ?>
    <?php endif; ?>

    <?php if ($isBuyer && $o['status'] === 'pendiente'): ?>
      <hr class="sep">
      <form method="post" onsubmit="return confirmDel('¿Seguro que quieres cancelar este pedido?')"><?= csrf_field() ?>
        <input type="hidden" name="accion" value="cancelar">
        <button class="btn btn-red btn-sm" type="submit">Cancelar pedido</button>
        <span class="help">Solo puedes cancelar mientras esté pendiente.</span>
      </form>
    <?php endif; ?>
  </div>
</div>

<?php /* ── Comprador: confirmar la entrega y valorar con estrellas ── */ ?>
<?php if ($isBuyer && $o['status'] === 'entregado' && (int)$o['buyer_confirmed'] === 0): ?>
  <div class="card mt" style="border:2px solid var(--yellow-dark)">
    <h2 style="color:var(--violet-dark);font-size:18px">★ ¿Recibiste tu pedido <?= e($o['code']) ?>?</h2>
    <p class="muted">Confirma que la entrega se realizó<?php if ($storesInOrder): ?> y valora a las tiendas con estrellas: cuantas más estrellas, más prioridad tendrán sus productos en el catálogo<?php endif; ?>.</p>
    <form method="post">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="confirmar">
      <?php foreach ($storesInOrder as $sInfo): ?>
        <div class="mt" style="padding:12px 0;border-top:1px dashed var(--violet-border)">
          <b><?= icon('store', 16) ?> Tienda: <?= e($sInfo['name']) ?></b>
          <div class="rating-input" style="margin-top:6px">
            <?php for ($i = 5; $i >= 1; $i--): ?>
              <input type="radio" id="r_<?= $sInfo['id'] ?>_<?= $i ?>" name="rating_<?= $sInfo['id'] ?>" value="<?= $i ?>" required>
              <label for="r_<?= $sInfo['id'] ?>_<?= $i ?>" title="<?= $i ?> est<?= $i === 1 ? 'rella' : 'rellas' ?>">★</label>
            <?php endfor; ?>
          </div>
          <textarea class="input mt" name="comment_<?= $sInfo['id'] ?>" rows="2" maxlength="600" placeholder="Comentario sobre esta tienda (opcional)"></textarea>
        </div>
      <?php endforeach; ?>
      <button class="btn btn-green mt" type="submit"><?= icon('check', 16) ?> Confirmar entrega<?= $storesInOrder ? ' y enviar mi valoración' : '' ?></button>
    </form>
  </div>
<?php endif; ?>

<?php /* ── Comprador: ver su valoración ya enviada ── */ ?>
<?php if ($isBuyer && (int)$o['buyer_confirmed'] === 1 && $storesInOrder): ?>
  <?php
    $myRev = db()->prepare('SELECT * FROM store_reviews WHERE order_id = ? AND user_id = ?');
    $myRev->execute([$id, $u['id']]);
    $myResenas = $myRev->fetchAll();
  ?>
  <?php if ($myResenas): ?>
    <div class="card mt">
      <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:8px">★ Tu valoración de esta compra</h2>
      <?php foreach ($myResenas as $r): ?>
        <div class="row" style="gap:10px;margin-bottom:6px">
          <b><?= e($storesInOrder[(int)$r['store_id']]['name'] ?? 'Tienda') ?>:</b>
          <?= stars_html((float)$r['rating']) ?>
          <?php if (!empty($r['comment'])): ?><span class="help">«<?= e($r['comment']) ?>»</span><?php endif; ?>
        </div>
      <?php endforeach; ?>
      <p class="help">Gracias por valorar: tus estrellas ayudan a estas tiendas a ganar prioridad en el catálogo de KlikCuba.</p>
    </div>
  <?php endif; ?>
<?php endif; ?>

<?php /* ── Vendedor / administrador: asignar mensajero ── */ ?>
<?php if ($isStaff && $o['status'] !== 'cancelado'): ?>
  <div class="card mt">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:8px"><?= icon('bike', 20) ?> Entrega con mensajero</h2>
    <p class="help mb">Asigna la entrega a un mensajero aprobado (se listan primero los del municipio y la provincia del cliente). También puedes dejarla abierta para que cualquier mensajero de la zona la coja desde su panel «Mis entregas».</p>
    <form method="post" class="row" style="gap:8px;flex-wrap:wrap">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="mensajero">
      <select class="input" name="messenger_id" style="max-width:420px">
        <option value="0">— Sin mensajero (entrega abierta a la zona) —</option>
        <?php foreach ($messengers as $m): ?>
          <option value="<?= (int)$m['id'] ?>" <?= (int)($o['messenger_id'] ?? 0) === (int)$m['user_id'] ? 'selected' : '' ?>><?= e($m['full_name']) ?> (<?= e($m['vehicle'] ?: '—') ?> · <?= e(province_name($m['province'])) ?><?= !empty($m['municipality']) ? ', ' . e(municipality_name($m['province'], $m['municipality'])) : '' ?>)</option>
        <?php endforeach; ?>
      </select>
      <button class="btn btn-violet btn-sm" type="submit"><?= icon('save', 14) ?> Asignar / actualizar</button>
      <a class="btn btn-outline btn-sm" href="<?= e(maps_link($o['delivery_lat'] ?? null, $o['delivery_lng'] ?? null, $o['address'] ?? null, $o['province'] ?? null, $o['municipality'] ?? null)) ?>" target="_blank" rel="noopener"><?= icon('map-pin', 14) ?> Destino en Google Maps</a>
    </form>
    <?php if ($curMessenger): ?>
      <p class="help mt">Actualmente asignado a <b><?= e($curMessenger['uname']) ?></b> (<?= e($curMessenger['phone']) ?>). Estado: <?= e(ucfirst($o['delivery_state'] ?? 'pendiente')) ?>.</p>
    <?php endif; ?>
  </div>
<?php endif; ?>

<?php if (($o['delivery_lat'] ?? null) && ($o['delivery_lng'] ?? null)): ?>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>
<script>
(function(){
  const lat = <?= (float)$o['delivery_lat'] ?>, lng = <?= (float)$o['delivery_lng'] ?>;
  const m = L.map('mapa-pedido').setView([lat, lng], 15);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap' }).addTo(m);
  L.marker([lat, lng], { draggable: false }).addTo(m).bindTooltip('Ubicación de entrega').openTooltip();
  setTimeout(function(){ m.invalidateSize(); }, 200);
})();
</script>
<?php endif; ?>

<?php include __DIR__ . '/includes/footer.php'; ?>
