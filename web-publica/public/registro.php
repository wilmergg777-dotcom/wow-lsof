<?php
/**
 * MC4 — Web pública · Crear cuenta
 * Aquí los jugadores crean el usuario y contraseña que luego usan en la APK.
 */

require_once __DIR__ . '/../includes/funciones.php';
$db = db();

$errores  = [];
$usuario  = '';
$correo   = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!verificar_csrf($_POST['csrf'] ?? null)) {
        $errores[] = 'Sesión caducada: envía el formulario de nuevo.';
    }
    $usuario  = trim($_POST['usuario'] ?? '');
    $correo   = trim($_POST['correo'] ?? '');
    $clave    = $_POST['clave'] ?? '';
    $clave2   = $_POST['clave2'] ?? '';

    if (!usuario_valido($usuario)) {
        $errores[] = 'El usuario debe tener entre 3 y 20 caracteres: letras, números o guion bajo.';
    }
    if ($correo !== '' && !correo_valido($correo)) {
        $errores[] = 'El correo no parece válido (déjalo vacío si no quieres ponerlo).';
    }
    if (!clave_valida($clave)) {
        $errores[] = 'La contraseña debe tener al menos 6 caracteres.';
    }
    if ($clave !== $clave2) {
        $errores[] = 'Las dos contraseñas no coinciden.';
    }

    if (!$errores) {
        $st = $db->prepare('SELECT id FROM cuentas WHERE usuario = ? LIMIT 1');
        $st->execute([$usuario]);
        if ($st->fetch()) {
            $errores[] = 'Ese usuario ya está cogido. Prueba con otro.';
        } elseif ($correo !== '') {
            $st = $db->prepare('SELECT id FROM cuentas WHERE correo = ? LIMIT 1');
            $st->execute([$correo]);
            if ($st->fetch()) {
                $errores[] = 'Ya existe una cuenta con ese correo.';
            }
        }
    }

    if (!$errores) {
        $st = $db->prepare(
            'INSERT INTO cuentas (usuario, correo, contrasena) VALUES (?, ?, ?)'
        );
        $st->execute([$usuario, $correo !== '' ? $correo : null, password_hash($clave, PASSWORD_DEFAULT)]);

        iniciar_sesion();
        session_regenerate_id(true);
        $_SESSION['cuenta_id'] = (int) $db->lastInsertId();
        registrar_intento($usuario, ip_cliente(), true);
        header('Location: perfil.php');
        exit;
    }
}

$titulo = 'Crear cuenta · MC4';
require __DIR__ . '/../includes/cabecera.php';
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">REGISTRO DEL SERVIDOR</p>
    <h1>CREAR <span class="acento">CUENTA</span></h1>
    <p class="nota">Con este usuario y contraseña entrarás también desde la APK del juego.</p>
  </div>
</section>

<section class="bloque formulario">
  <?php if ($errores): ?>
    <div class="aviso error">
      <ul><?php foreach ($errores as $e) echo '<li>' . limpiar($e) . '</li>'; ?></ul>
    </div>
  <?php endif; ?>

  <form method="post" action="registro.php">
    <?= campo_csrf() ?>
    <label>USUARIO *<br>
      <input type="text" name="usuario" required maxlength="20" minlength="3"
             pattern="[A-Za-z0-9_]{3,20}" value="<?= limpiar($usuario) ?>"
             placeholder="ej.: Soldado_MX" autocomplete="username">
    </label>
    <label>CORREO (opcional)<br>
      <input type="email" name="correo" maxlength="120" value="<?= limpiar($correo) ?>"
             placeholder="tucorreo@ejemplo.com" autocomplete="email">
    </label>
    <label>CONTRASEÑA * (mínimo 6)<br>
      <input type="password" name="clave" required minlength="6" maxlength="72" autocomplete="new-password">
    </label>
    <label>REPITE LA CONTRASEÑA *<br>
      <input type="password" name="clave2" required minlength="6" maxlength="72" autocomplete="new-password">
    </label>
    <button class="btn btn-grande" type="submit">CREAR CUENTA</button>
    <p class="nota">¿Ya tienes cuenta? <a class="enlace" href="login.php">Entra aquí</a>.</p>
  </form>
</section>

<?php require __DIR__ . '/../includes/pie.php';
