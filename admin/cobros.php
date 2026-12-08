<?php
/**
 * Admin: página de aviso. Los "Datos de cobro" globales quedaron obsoletos:
 * las ventas por transferencia se pagan DIRECTO al vendedor con los datos que
 * él configura en Mi Cuenta → Mis datos bancarios. La plataforma solo cobra la
 * suscripción mensual de la mini tienda (desde el saldo). Las cuentas donde se
 * acredita el saldo de los usuarios (inversiones) se gestionan en Mis bancos.
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
$page_title = 'Dinero y cobros — Administración';
include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('landmark', 26) ?> Dinero y cobros</h1>

<div class="card" style="max-width:720px">
  <p style="font-size:15px;line-height:1.8">En KlikCuba el dinero de las ventas <b>es del vendedor</b>: cuando un cliente paga por transferencia, lo hace directo a la cuenta que cada vendedor configuró en <b>Mi Cuenta → Mis datos bancarios</b>. La plataforma no intermedia el pago de las ventas.</p>
  <p style="font-size:15px;line-height:1.8">Lo único que cobra la plataforma es la <b>suscripción mensual de la mini tienda</b> (<?= money(SUBSCRIPTION_CUP) ?> al mes), y se paga desde el saldo del vendedor, no por transferencia.</p>
  <p class="help mb">La antigua página «Datos de cobro (transferencias)» quedó obsoleta y fue retirada del menú: no hace falta una tarjeta de la plataforma para las ventas.</p>
  <a class="btn btn-violet" href="mis-bancos.php"><?= icon('credit-card', 16) ?> Gestionar Mis bancos (donde se acredita el saldo)</a>
</div>

<?php include __DIR__ . '/admin-footer.php'; ?>
