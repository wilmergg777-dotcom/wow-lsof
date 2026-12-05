<?php
/**
 * Carrito de compras con RESERVA DE STOCK.
 * Al agregar al carrito el stock se descontó ya (reserva). Aquí:
 *  - subir cantidad  → descuenta la diferencia del stock;
 *  - bajar cantidad  → devuelve la diferencia al stock;
 *  - quitar          → devuelve TODAS las unidades reservadas;
 *  - al cumplir 24 h sin comprar → cart_expire_old() (auth.php) devuelve
 *    el stock y borra el item sin dejar rastro (compra cancelada sola).
 */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('carrito.php');
$page_title = 'Mi Carrito — ' . SITE_NAME;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? '';
    $pid = (int)($_POST['product_id'] ?? 0);
    if ($accion === 'quitar' && $pid) {
        // Devuelve al stock las unidades reservadas de este item
        $st = db()->prepare('SELECT ci.qty, ci.created_at FROM cart_items ci WHERE ci.user_id = ? AND ci.product_id = ?');
        $st->execute([$u['id'], $pid]);
        $row = $st->fetch();
        if ($row) {
            if (!empty($row['created_at'])) {
                db()->prepare('UPDATE products SET stock = stock + ? WHERE id = ?')->execute([(int)$row['qty'], $pid]);
            }
            db()->prepare('DELETE FROM cart_items WHERE user_id = ? AND product_id = ?')->execute([$u['id'], $pid]);
            flash('Producto quitado del carrito y su stock devuelto a la tienda.', 'ok');
        }
    }
    if ($accion === 'cantidad' && $pid) {
        $qty = max(0, min((int)($_POST['qty'] ?? 1), 99));
        $st = db()->prepare('SELECT ci.qty, ci.created_at FROM cart_items ci WHERE ci.user_id = ? AND ci.product_id = ?');
        $st->execute([$u['id'], $pid]);
        $row = $st->fetch();
        if ($row) {
            $actual = (int)$row['qty'];
            $legacy = empty($row['created_at']); // item viejo (sin reserva)
            if ($qty === 0) {
                if (!$legacy) db()->prepare('UPDATE products SET stock = stock + ? WHERE id = ?')->execute([$actual, $pid]);
                db()->prepare('DELETE FROM cart_items WHERE user_id = ? AND product_id = ?')->execute([$u['id'], $pid]);
                flash('Producto quitado del carrito.', 'ok');
            } else {
                $delta = $qty - $actual;
                if ($legacy) {
                    // Item de la versión anterior (su stock nunca se descontó).
                    // Si el usuario AGREGA unidades, reservamos TODO lo que quedará
                    // en el carrito (delta + lo que ya había) y el item pasa a ser
                    // una reserva normal con sus 24 horas.
                    if ($delta > 0) {
                        $totalReserva = $qty;
                        $st3 = db()->prepare('UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?');
                        $st3->execute([$totalReserva, $pid, $totalReserva]);
                        if ($st3->rowCount() === 0) {
                            $st4 = db()->prepare('SELECT stock FROM products WHERE id = ?');
                            $st4->execute([$pid]);
                            flash('Solo quedan ' . (int)$st4->fetch()['stock'] . ' unidad(es) disponibles de ese producto.', 'err');
                            redirect('carrito.php');
                        }
                        db()->prepare('UPDATE cart_items SET qty = ?, created_at = ? WHERE user_id = ? AND product_id = ?')
                            ->execute([$qty, date('Y-m-d H:i:s'), $u['id'], $pid]);
                        flash('Carrito actualizado.', 'ok');
                    } else {
                        // Bajar cantidad o dejarla igual: no toca el stock (nunca se descontó)
                        db()->prepare('UPDATE cart_items SET qty = ? WHERE user_id = ? AND product_id = ?')
                            ->execute([$qty, $u['id'], $pid]);
                        flash('Carrito actualizado.', 'ok');
                    }
                } else {
                if ($delta > 0) {
                    // Reserva unidades nuevas: solo si hay stock disponible
                    $st3 = db()->prepare('UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?');
                    $st3->execute([$delta, $pid, $delta]);
                    if ($st3->rowCount() === 0) {
                        $st4 = db()->prepare('SELECT stock FROM products WHERE id = ?');
                        $st4->execute([$pid]);
                        flash('Solo quedan ' . (int)$st4->fetch()['stock'] . ' unidad(es) disponibles de ese producto.', 'err');
                        redirect('carrito.php');
                    }
                } elseif ($delta < 0) {
                    // Devuelve las unidades que ya no quiere
                    db()->prepare('UPDATE products SET stock = stock + ? WHERE id = ?')->execute([-$delta, $pid]);
                }
                db()->prepare('UPDATE cart_items SET qty = ?, created_at = ? WHERE user_id = ? AND product_id = ?')
                    ->execute([$qty, date('Y-m-d H:i:s'), $u['id'], $pid]);
                flash('Carrito actualizado.', 'ok');
                }
            }
        }
    }
    redirect('carrito.php');
}

$st = db()->prepare('SELECT ci.qty, ci.created_at, p.id, p.title, p.price_cup, p.currency, p.old_price_cup, p.stock, p.photos, p.store_id, s.name AS store_name, s.trial_until, s.subscription_until
                     FROM cart_items ci
                     JOIN products p ON p.id = ci.product_id
                     LEFT JOIN stores s ON s.id = p.store_id
                     WHERE ci.user_id = ? ORDER BY ci.id DESC');
$st->execute([$u['id']]);
$items = $st->fetchAll();

// Quita de la vista los productos agotados o de tiendas suspendidas
$valid = [];
$removed = [];
foreach ($items as $it) {
    $suspended = !empty($it['store_id']) && store_status(['trial_until' => $it['trial_until'], 'subscription_until' => $it['subscription_until']]) === 'suspendida';
    if ((int)$it['stock'] < 0 || $suspended) { $removed[] = $it['title']; continue; }
    $valid[] = $it;
}
// Totales por moneda (CUP / USD / ZEL)
$totales = [];
foreach ($valid as $it) {
    $cur = in_array($it['currency'] ?? 'CUP', ['CUP', 'USD', 'ZEL'], true) ? $it['currency'] : 'CUP';
    $totales[$cur] = ($totales[$cur] ?? 0) + ((int)$it['price_cup'] * (int)$it['qty']);
}
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('shopping-cart', 26) ?> Mi Carrito</h1>

<div class="flash flash-info">Al poner un producto en el carrito sus unidades quedan <b>reservadas</b> a tu nombre (el stock se descuenta en el acto). Tienes <b><?= cart_reserve_hours() ?> horas</b> para completar la compra: si pasa ese tiempo sin pagar, la reserva caduca sola, el stock vuelve a la tienda y el producto sale del carrito (como una compra cancelada).</div>

<?php if ($removed): ?>
  <div class="flash flash-warn">Quitamos del carrito: <?= e(implode(', ', $removed)) ?> (agotado o tienda suspendida).</div>
<?php endif; ?>

<?php if (!$valid): ?>
  <div class="card empty"><div class="big"><?= icon('shopping-cart', 44) ?></div>Tu carrito está vacío.<div class="mt"><a class="btn btn-violet" href="productos.php">Ver productos</a></div></div>
<?php else: ?>
  <div class="card">
    <div class="table-wrap"><table class="tbl">
      <tr><th>Producto</th><th>Precio</th><th>Cantidad</th><th>Subtotal</th><th></th></tr>
      <?php foreach ($valid as $it): ?>
      <tr>
        <td class="row" style="gap:10px">
          <img class="thumb-sm" src="<?= e(photo_of($it['photos'])) ?>" alt="">
          <a class="t-title" href="producto.php?id=<?= (int)$it['id'] ?>"><?= e($it['title']) ?></a>
        </td>
        <td><b><?= e(price_label($it['price_cup'], $it['currency'] ?? 'CUP')) ?></b></td>
        <td>
          <form method="post" class="row" style="gap:6px"><?= csrf_field() ?>
            <input type="hidden" name="accion" value="cantidad">
            <input type="hidden" name="product_id" value="<?= (int)$it['id'] ?>">
            <input type="number" class="input" style="width:66px;padding:6px" name="qty" value="<?= (int)$it['qty'] ?>" min="1" max="<?= (int)$it['stock'] + (int)$it['qty'] ?>">
            <button class="btn btn-outline btn-sm" type="submit">OK</button>
          </form>
          <div class="help">Reservado: <?= (int)$it['qty'] ?> · Disponible: <?= max(0, (int)$it['stock']) ?></div>
        </td>
        <td><b style="color:var(--violet-dark)"><?= e(price_label($it['price_cup'] * $it['qty'], $it['currency'] ?? 'CUP')) ?></b></td>
        <td>
          <form method="post"><?= csrf_field() ?>
            <input type="hidden" name="accion" value="quitar">
            <input type="hidden" name="product_id" value="<?= (int)$it['id'] ?>">
            <button class="btn btn-red btn-sm" type="submit">Quitar</button>
          </form>
        </td>
      </tr>
      <?php endforeach; ?>
      <tr>
        <td colspan="3" style="text-align:right;font-weight:700">Total a pagar:</td>
        <td style="font-size:18px;font-weight:800;color:var(--violet-dark)">
          <?php foreach ($totales as $cur => $t): ?><?= e(price_label($t, $cur)) ?><br><?php endforeach; ?>
        </td>
        <td></td>
      </tr>
    </table></div>
    <div class="row mt" style="justify-content:flex-end">
      <a class="btn btn-outline" href="productos.php">Seguir comprando</a>
      <a class="btn btn-yellow" href="checkout.php">Continuar al pago →</a>
    </div>
  </div>
<?php endif; ?>

<?php include __DIR__ . '/includes/footer.php'; ?>
