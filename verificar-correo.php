<?php
/**
 * Verificar correo tras el registro.
 * El usuario acaba de crear la cuenta y recibió un código de 6 dígitos
 * por correo. Aquí lo introduce para activar su cuenta.
 *
 * Modo demostración: si el servidor no tiene correo configurado, el código
 * se muestra en pantalla (para pruebas).
 */
require_once __DIR__ . '/includes/auth.php';

// Si ya tiene sesión y su correo está verificado, no tiene nada que hacer aquí
$u = current_user();
if ($u && (int)($u['email_verified'] ?? 1) === 1) redirect('index.php');

// El user_id pendiente de verificar viene en sesión (lo puso registro.php)
$verifyUid = (int)($_SESSION['verify_uid'] ?? 0);
$verifyEmail = $_SESSION['verify_email'] ?? '';
$demoCode = $_SESSION['verify_demo_code'] ?? null;

if (!$verifyUid) {
    // Llegó aquí sin pasar por registro: si hay sesión, recuperamos su id
    if ($u) { $verifyUid = (int)$u['id']; $verifyEmail = $u['email'] ?? ''; }
    else { flash('Para verificar tu correo, primero crea una cuenta.', 'info'); redirect('registro.php'); }
}

$error = '';
$ok = false;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? '';

    if ($accion === 'verificar') {
        $code = trim($_POST['code'] ?? '');
        if (!rate_limit('verify_email', 10, 600)) {
            $error = 'Demasiados intentos. Espera un momento.';
        } elseif (mb_strlen($code) < 4) {
            $error = 'Escribe el código de 6 dígitos que te enviamos por correo.';
        } else {
            if (verify_email_code($verifyUid, $code)) {
                // Marcamos el correo como verificado en la tabla users
                db()->prepare('UPDATE users SET email_verified = 1 WHERE id = ?')->execute([$verifyUid]);
                sec_log('email_verificado', 'Correo verificado tras registro', $verifyUid);
                // Limpiamos la sesión de verificación
                unset($_SESSION['verify_uid'], $_SESSION['verify_email'], $_SESSION['verify_demo_code']);
                // Iniciamos sesión con la cuenta recién verificada
                $st = db()->prepare('SELECT * FROM users WHERE id = ?');
                $st->execute([$verifyUid]);
                login_user($st->fetch());
                flash('¡Correo verificado! Tu cuenta está activa. ¡Bienvenido!', 'ok');
                redirect('index.php');
            } else {
                sec_log('email_verificacion_fallida', 'Código incorrecto o expirado', $verifyUid);
                $error = 'Ese código no es correcto o ya expiró. Puedes pedir uno nuevo abajo.';
            }
        }
    }

    if ($accion === 'reenviar') {
        if (!rate_limit('verify_email_resend', 3, 600)) {
            $error = 'Demasiados reenvíos. Espera unos minutos.';
        } else {
            $code = create_email_verification_code($verifyUid);
            $enviado = false;
            if (!empty($verifyEmail)) {
                $asunto = 'Tu nuevo código de verificación en ' . SITE_NAME;
                $cuerpo = "Hola,\n\nTu nuevo código de verificación es: {$code}\n\nVence en 24 horas.\n\n— " . SITE_NAME;
                $r = send_mail($verifyEmail, $asunto, $cuerpo);
                $enviado = $r['ok'];
            }
            if (!$enviado && defined('DEMO_CODES') && DEMO_CODES) {
                $_SESSION['verify_demo_code'] = $code;
                $demoCode = $code;
                flash('Te generamos un código nuevo. (Modo demo: está visible abajo.)', 'info');
            } else {
                flash('Te enviamos un código nuevo a ' . e($verifyEmail) . '. Revisa tu correo.', 'ok');
            }
            sec_log('email_reenvio', 'Reenvío de código de verificación', $verifyUid);
            redirect('verificar-correo.php');
        }
    }
}

$page_title = 'Verifica tu correo — ' . SITE_NAME;
include __DIR__ . '/includes/header.php';
?>
<div class="form-page">
  <div class="card">
    <h1>📨 Verifica tu correo</h1>
    <p class="muted mb">Para activar tu cuenta, escribe el código de 6 dígitos que te enviamos a <b><?= e($verifyEmail) ?></b>.</p>

    <?php if ($error): ?><div class="flash flash-err"><?= e($error) ?></div><?php endif; ?>

    <?php if ($demoCode !== null): ?>
      <div class="flash flash-warn">
        <b>Modo demostración:</b> el servidor no pudo enviar el correo. Tu código es:
        <div style="font-size:26px;font-weight:700;letter-spacing:6px;color:var(--violet-dark);margin:8px 0"><?= e($demoCode) ?></div>
        (En producción esto se envía por correo y no se muestra aquí.)
      </div>
    <?php endif; ?>

    <form method="post" class="form">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="verificar">
      <div><label class="f">Código de verificación</label>
        <input class="input" type="text" name="code" placeholder="000000" required maxlength="8" autofocus
               style="text-align:center;font-size:24px;letter-spacing:8px;font-weight:700;max-width:280px"></div>
      <button class="btn btn-violet" type="submit" style="width:100%">Activar mi cuenta</button>
    </form>

    <form method="post" class="mt">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="reenviar">
      <p style="font-size:14px;text-align:center">
        ¿No te llegó el correo? <button type="submit" class="btn-link" style="background:none;border:none;color:var(--violet);text-decoration:underline;cursor:pointer;font-size:14px">Reenviar código</button>
      </p>
    </form>

    <p class="mt" style="font-size:13px;text-align:center">
      <a href="login.php">Volver a iniciar sesión</a>
    </p>
  </div>
</div>
<?php include __DIR__ . '/includes/footer.php'; ?>
