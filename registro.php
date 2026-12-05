<?php
/** Registro de cuenta nueva con verificación por correo + captcha de imagen. */
require_once __DIR__ . '/includes/auth.php';

if (current_user()) redirect('index.php');

$errores = [];
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    if (!rate_limit('registro', 8, 3600)) {
        $errores[] = 'Demasiados registros desde esta conexión. Espera un rato.';
    } elseif (!captcha_check_post()) {
        $errores[] = 'El código de la imagen no es correcto. Inténtalo otra vez.';
        sec_log('registro_captcha_fallido', 'Captcha incorrecto en registro');
    } elseif (!turnstile_check_post()) {
        $errores[] = 'No pudimos verificar que eres humano (anti-bot). Recarga la página e inténtalo otra vez.';
        sec_log('registro_turnstile_fallido', 'Verificación anti-bot fallida en registro');
    } else {
        $name = trim($_POST['name'] ?? '');
        $email = strtolower(trim($_POST['email'] ?? ''));
        $phone = trim($_POST['phone'] ?? '');
        $pass = $_POST['password'] ?? '';
        $pass2 = $_POST['password2'] ?? '';

        if (mb_strlen($name) < 3) $errores[] = 'Escribe tu nombre (mínimo 3 letras).';
        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) $errores[] = 'Escribe un correo electrónico válido.';
        if (mb_strlen($phone) < 8) $errores[] = 'Escribe un teléfono de contacto válido.';
        if (mb_strlen($pass) < 8) $errores[] = 'La contraseña necesita al menos 8 caracteres.';
        if ($pass !== $pass2) $errores[] = 'Las dos contraseñas no coinciden.';

        if (!$errores) {
            $st = db()->prepare('SELECT id FROM users WHERE email = ?');
            $st->execute([$email]);
            if ($st->fetch()) {
                $errores[] = 'Ya existe una cuenta con ese correo. <a href="login.php">Inicia sesión</a> o <a href="recuperar.php">recupera tu contraseña</a>.';
            } else {
                // Creamos la cuenta. Si la verificación de correo está activada,
                // la creamos con email_verified=0; el usuario deberá verificar.
                $hash = password_hash($pass, PASSWORD_DEFAULT);
                $verified = email_verification_enabled() ? 0 : 1;
                db()->prepare('INSERT INTO users (name, email, phone, password_hash, role, email_verified, created_at) VALUES (?,?,?,?,?,?,?)')
                    ->execute([$name, $email, $phone, $hash, 'customer', $verified, date('Y-m-d H:i:s')]);
                $id = (int)db()->lastInsertId();
                sec_log('registro', 'Nueva cuenta: ' . $name . ' <' . $email . '>' . ($verified ? ' (verificada)' : ' (pendiente de verificar)'), $id);
                notify($id, '¡Bienvenido a KlikCuba!', 'Ya puedes comprar en toda la tienda. Cuando quieras vender, abre tu mini tienda gratis desde el menú.', 'mi-tienda.php');

                if (!$verified) {
                    // ===== Flujo de verificación por correo =====
                    // Generamos un código de 6 dígitos y lo enviamos por correo.
                    $code = create_email_verification_code($id);
                    $enviado = false;
                    if (!empty($email)) {
                        $asunto = 'Verifica tu cuenta en ' . SITE_NAME;
                        $cuerpo = "Hola {$name},\n\nGracias por crear tu cuenta en " . SITE_NAME . ".\n\n";
                        $cuerpo .= "Tu código de verificación es: {$code}\n\n";
                        $cuerpo .= "Este código vence en 24 horas. Introúcelo en la página de verificación para activar tu cuenta.\n\n";
                        $cuerpo .= "Si no creaste esta cuenta, ignora este mensaje.\n\n— " . SITE_NAME;
                        $r = send_mail($email, $asunto, $cuerpo, $name);
                        $enviado = $r['ok'];
                    }
                    // Guardamos el user_id en sesión para la página de verificación
                    $_SESSION['verify_uid'] = $id;
                    $_SESSION['verify_email'] = $email;
                    if (!$enviado && defined('DEMO_CODES') && DEMO_CODES) {
                        // Modo demo: mostramos el código en la página de verificación
                        $_SESSION['verify_demo_code'] = $code;
                    } else {
                        unset($_SESSION['verify_demo_code']);
                    }
                    // NO iniciamos sesión todavía: primero debe verificar el correo
                    redirect('verificar-correo.php');
                } else {
                    // Verificación desactivada: entramos directo
                    $st = db()->prepare('SELECT * FROM users WHERE id = ?');
                    $st->execute([$id]);
                    login_user($st->fetch());
                    flash('¡Cuenta creada! ¡Bienvenido, ' . $name . '!', 'ok');
                    redirect('index.php');
                }
            }
        }
    }
}
$page_title = 'Crear cuenta — ' . SITE_NAME;
include __DIR__ . '/includes/header.php';
?>
<div class="form-page">
  <div class="card">
    <h1>Crear mi cuenta</h1>
    <p class="help mb">Mirar es gratis. Con cuenta puedes comprar, guardar tu carrito, seguir tus pedidos y abrir tu mini tienda.</p>
    <?php foreach ($errores as $er): ?><div class="flash flash-err"><?= $er ?></div><?php endforeach; ?>
    <form method="post" class="form">
      <?= csrf_field() ?>
      <div><label class="f">Nombre y apellidos</label>
        <input class="input" name="name" placeholder="Ej: Wilmer García" required value="<?= e($_POST['name'] ?? '') ?>"></div>
      <div><label class="f">Correo electrónico</label>
        <input class="input" type="email" name="email" placeholder="tucorreo@ejemplo.com" required value="<?= e($_POST['email'] ?? '') ?>">
        <p class="help">Te enviaremos un código de verificación a este correo.</p></div>
      <div><label class="f">Teléfono</label>
        <input class="input" name="phone" placeholder="+53 5xxx xxxx" required value="<?= e($_POST['phone'] ?? '') ?>"></div>
      <div><label class="f">Contraseña (mínimo 8)</label>
        <input class="input" type="password" name="password" minlength="8" required></div>
      <div><label class="f">Repite la contraseña</label>
        <input class="input" type="password" name="password2" minlength="8" required></div>
      <?php captcha_field('cap-registro'); ?>
      <?php turnstile_field('ts-registro'); ?>
      <button class="btn btn-yellow" type="submit" style="width:100%">Crear mi cuenta</button>
    </form>
    <p class="mt" style="font-size:14px">¿Ya tienes cuenta? <a href="login.php"><b>Inicia sesión</b></a></p>
  </div>
</div>
<?php captcha_scripts(); ?>
<?php turnstile_scripts(); ?>
<?php include __DIR__ . '/includes/footer.php'; ?>
