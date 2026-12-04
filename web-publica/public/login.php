<?php
/**
 * MC4 — Web pública · Entrar
 */

require_once __DIR__ . '/../includes/funciones.php';
$db = db();

$errores = [];
$usuario = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!verificar_csrf($_POST['csrf'] ?? null)) {
        $errores[] = 'Sesión caducada: envía el formulario de nuevo.';
    }
    $usuario = trim($_POST['usuario'] ?? '');
    $clave   = $_POST['clave'] ?? '';
    $ip      = ip_cliente();

    if (!$errores && login_bloqueado($usuario, $ip)) {
        $errores[] = 'Demasiados intentos fallidos. Espera 10 minutos y prueba otra vez.';
    }

    if (!$errores && $usuario !== '' && $clave !== '') {
        $st = $db->prepare('SELECT id, contrasena, estado FROM cuentas WHERE usuario = ? LIMIT 1');
        $st->execute([$usuario]);
        $c = $st->fetch();

        if ($c && password_verify($clave, $c['contrasena']) && $c['estado'] === 'activo') {
            iniciar_sesion();
            session_regenerate_id(true);
            $_SESSION['cuenta_id'] = (int) $c['id'];
            $db->prepare('UPDATE cuentas SET ultimo_acceso = NOW() WHERE id = ?')
               ->execute([$c['id']]);
            registrar_intento($usuario, $ip, true);
            header('Location: perfil.php');
            exit;
        }
        registrar_intento($usuario, $ip, false);
        $errores[] = 'Usuario o contraseña incorrectos.';
    } elseif (!$errores) {
        $errores[] = 'Rellena usuario y contraseña.';
    }
}

$titulo = 'Entrar · MC4';
require __DIR__ . '/../includes/cabecera.php';
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">ACCESO DE JUGADORES</p>
    <h1>ENTRAR</h1>
    <p class="nota">Estas mismas credenciales sirven para entrar en el juego (APK).</p>
  </div>
</section>

<section class="bloque formulario">
  <?php if ($errores): ?>
    <div class="aviso error">
      <ul><?php foreach ($errores as $e) echo '<li>' . limpiar($e) . '</li>'; ?></ul>
    </div>
  <?php endif; ?>

  <form method="post" action="login.php">
    <?= campo_csrf() ?>
    <label>USUARIO<br>
      <input type="text" name="usuario" required maxlength="20"
             value="<?= limpiar($usuario) ?>" autocomplete="username">
    </label>
    <label>CONTRASEÑA<br>
      <input type="password" name="clave" required maxlength="72" autocomplete="current-password">
    </label>
    <button class="btn btn-grande" type="submit">ENTRAR</button>
    <p class="nota">¿No tienes cuenta? <a class="enlace" href="registro.php">Créala aquí</a>.</p>
  </form>
</section>

<?php require __DIR__ . '/../includes/pie.php';
