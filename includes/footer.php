<?php if (!function_exists('e')) require_once __DIR__ . '/auth.php';
$__up = base_up();
?>
</main>
<footer class="footer">
  <div class="footer-inner">
    <div class="footer-brand">
      <img src="<?= $__up ?>assets/img/icon.svg" alt="KlikCuba" width="40" height="40">
      <div>
        <b>Klik<span style="color:var(--yellow)">Cuba</span></b>
        <p>Tu tienda online de confianza. Todo en pesos cubanos (CUP), pago en efectivo o por transferencia.</p>
      </div>
    </div>
    <div class="footer-cols">
      <div>
        <h4>Comprar</h4>
        <a href="<?= $__up ?>productos.php">Todo el catálogo</a>
        <a href="<?= $__up ?>productos.php?ofertas=1">Ofertas</a>
        <a href="<?= $__up ?>tiendas.php">Mini Tiendas</a>
        <a href="<?= $__up ?>pedidos.php">Mis Pedidos</a>
      </div>
      <div>
        <h4>Vender</h4>
        <a href="<?= $__up ?>mi-tienda.php">Abrir mi mini tienda</a>
        <a href="<?= $__up ?>vender.php">Panel del vendedor</a>
        <a href="<?= $__up ?>suscripcion.php">Suscripción</a>
      </div>
      <div>
        <h4>Ayuda</h4>
        <a href="<?= $__up ?>soporte.php">Soporte, bugs y sugerencias</a>
        <a href="<?= $__up ?>cuenta.php">Mi Cuenta</a>
        <a href="<?= $__up ?>invertir.php">Saldo e inversiones</a>
        <a href="<?= $__up ?>recuperar.php">¿Olvidaste tu contraseña?</a>
      </div>
    </div>
  </div>
  <div class="footer-copy">© <?= date('Y') ?> <?= e(SITE_NAME) ?> — Todo en CUP. Hecho para Cuba.</div>
</footer>
<?php /* Versión automática del JS (misma idea que el CSS en header.php): los móviles cargan siempre el app.js nuevo. */ ?>
<script src="<?= $__up ?>assets/app.js?v=<?= @filemtime(__DIR__ . '/../assets/app.js') ?: time() ?>"></script>
</body>
</html>
