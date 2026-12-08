<?php
/**
 * Admin: Seguridad anti-bot (Cloudflare Turnstile)
 * ------------------------------------------------
 * Aquí el administrador de la tienda:
 *  - pega el Site Key y el Secret Key que saca de Cloudflare,
 *  - activa o desactiva la protección manualmente,
 *  - puede descargar las claves a un archivo de texto,
 *  - y puede probar con claves de prueba de Cloudflare (modo demo).
 *
 * Cómo conseguir las claves (gratis):
 *  1. Entra en https://dash.cloudflare.com → Turnstile (menú lateral).
 *  2. Pulsa "Add site" y pon el dominio de la tienda
 *     (por ejemplo: tu-dominio.com).
 *  3. Elige el widget "Managed" (recomendado) o "Invisible".
 *  4. Copia el Site Key (público) y el Secret Key (privado) que te da.
 *  5. Pégalos aquí abajo y guarda. ¡Listo!
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
$page_title = 'Seguridad anti-bot — Administración';

// ---- Guardar cambios ----
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? 'guardar';

    if ($accion === 'descargar') {
        // Descargar las claves a un archivo .txt
        $site = turnstile_site_key();
        $secret = turnstile_secret_key();
        $enabled = setting_get('turnstile_enabled', '0');
        $txt  = "=== CLOUDFLARE TURNSTILE — " . SITE_NAME . " ===\n";
        $txt .= "Generado: " . date('Y-m-d H:i:s') . "\n";
        $txt .= "Dominio de la tienda: " . ($_SERVER['HTTP_HOST'] ?? '—') . "\n\n";
        $txt .= "Site Key (público):   $site\n";
        $txt .= "Secret Key (privado): $secret\n";
        $txt .= "Activado: " . ($enabled === '1' ? 'SÍ' : 'NO') . "\n\n";
        $txt .= "Panel de Cloudflare: https://dash.cloudflare.com/?to=/:account/turnstile\n";
        header('Content-Type: text/plain; charset=utf-8');
        header('Content-Disposition: attachment; filename="klikcuba-turnstile-claves.txt"');
        echo $txt;
        exit;
    }

    if ($accion === 'toggle') {
        // Activar / desactivar manualmente (botón grande)
        $nuevo = turnstile_enabled() ? '0' : '1';
        setting_set('turnstile_enabled', $nuevo);
        sec_log('turnstile_toggle', 'Turnstile ' . ($nuevo === '1' ? 'ACTIVADO' : 'DESACTIVADO') . ' por el admin', (int)$admin['id']);
        flash('Protección anti-bot ' . ($nuevo === '1' ? 'ACTIVADA' : 'DESACTIVADA') . '.', $nuevo === '1' ? 'ok' : 'info');
        redirect('seguridad-turnstile.php');
    }

    if ($accion === 'guardar') {
        $site = trim($_POST['site_key'] ?? '');
        $secret = trim($_POST['secret_key'] ?? '');
        $testMode = ($_POST['test_mode'] ?? '0') === '1' ? '1' : '0';
        $enabled = ($_POST['enabled'] ?? '0') === '1' ? '1' : '0';
        $tiendaUrl = trim($_POST['tienda_url_publica'] ?? '');
        $captchaImg = ($_POST['captcha_image_enabled'] ?? '1') === '1' ? '1' : '0';
        $emailVerify = ($_POST['email_verify_on_register'] ?? '1') === '1' ? '1' : '0';

        $errores = [];
        if ($enabled === '1' && $testMode === '0') {
            if ($site === '' || $secret === '') {
                $errores[] = 'Para activar la protección necesitas pegar el Site Key y el Secret Key (o activar el modo prueba).';
            }
            if (!preg_match('/^0x[0-9a-zA-Z]{8,}$/', $site) && $site !== '') {
                $errores[] = 'El Site Key de Turnstile suele empezar por "0x" y tiene letras y números.';
            }
            if (!preg_match('/^0x[0-9a-zA-Z]{8,}$/', $secret) && $secret !== '') {
                $errores[] = 'El Secret Key de Turnstile suele empezar por "0x" y tiene letras y números.';
            }
        }
        // Validar la URL pública de la tienda si se rellenó
        if ($tiendaUrl !== '' && !filter_var($tiendaUrl, FILTER_VALIDATE_URL)) {
            $errores[] = 'La URL pública de la tienda no es válida. Debe empezar por http:// o https://';
        }

        if ($errores) {
            foreach ($errores as $er) flash($er, 'err');
        } else {
            // Si el admin pega claves nuevas, las guardamos. Si deja vacío un campo,
            // conservamos el valor anterior (para no borrar por error al desactivar).
            if ($site !== '')   setting_set('turnstile_site_key', $site);
            if ($secret !== '') setting_set('turnstile_secret_key', $secret);
            setting_set('turnstile_test_mode', $testMode);
            setting_set('turnstile_enabled', $enabled);
            if ($tiendaUrl !== '') setting_set('tienda_url_publica', $tiendaUrl);
            setting_set('captcha_image_enabled', $captchaImg);
            setting_set('email_verify_on_register', $emailVerify);
            sec_log('seguridad_guardado', 'Config de seguridad guardada (turnstile=' . $enabled . ', captcha=' . $captchaImg . ', verify_email=' . $emailVerify . ')', (int)$admin['id']);
            flash('Configuración de seguridad guardada.', 'ok');
            redirect('seguridad-turnstile.php');
        }
    }
}

$enabled  = setting_get('turnstile_enabled', '0') === '1';
$testMode = setting_get('turnstile_test_mode', '0') === '1';
$siteKey  = turnstile_site_key();
$secretKey = turnstile_secret_key();
$tiendaUrl = setting_get('tienda_url_publica', '');
$captchaImgOn = setting_get('captcha_image_enabled', '1') === '1';
$emailVerifyOn = setting_get('email_verify_on_register', '1') === '1';
$captchaGd = extension_loaded('gd') && function_exists('imagecreatetruecolor');
// Mostrar el secret como puntos (solo los últimos 4 caracteres) para no exponerlo en pantalla
$secretMasked = $secretKey === '' ? '' : (str_repeat('•', max(0, strlen($secretKey) - 4)) . substr($secretKey, -4));

include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('shield', 26) ?> Seguridad anti-bot (Cloudflare Turnstile)</h1>
<p class="muted mb">Protege el registro, el inicio de sesión y la recuperación de contraseña contra bots y ataques automáticos. Turnstile es gratis y no requiere que el usuario resuelva captchas en la mayoría de los casos.</p>

<!-- Estado actual + activar/desactivar manual -->
<div class="card mb" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;justify-content:space-between">
  <div>
    <div style="font-size:15px;font-weight:700;color:var(--violet-dark)">Estado actual de la protección</div>
    <div class="mt" style="display:flex;align-items:center;gap:8px">
      <span class="badge <?= $enabled ? 'b-ok' : 'b-warn' ?>" style="font-size:14px">
        <?= $enabled ? 'ACTIVADA' : 'DESACTIVADA' ?>
      </span>
      <?php if ($testMode): ?><span class="badge b-info">Modo prueba</span><?php endif; ?>
      <?php if ($enabled && $siteKey === '' && !$testMode): ?><span class="badge b-err">Faltan claves</span><?php endif; ?>
    </div>
  </div>
  <form method="post" onsubmit="return confirm('¿<?= $enabled ? 'Desactivar' : 'Activar' ?> la protección anti-bot ahora mismo?')">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="toggle">
    <button class="btn <?= $enabled ? 'btn-outline' : 'btn-yellow' ?>" type="submit">
      <?= icon('shield', 16) ?> <?= $enabled ? 'Desactivar ahora' : 'Activar ahora' ?>
    </button>
  </form>
</div>

<?php if (!$enabled): ?>
  <div class="flash flash-warn mb">La protección anti-bot está <b>desactivada</b>. Cualquiera puede intentar registrarse, entrar o recuperar contraseñas de forma automática. Actívala pegando tus claves de Cloudflare abajo.</div>
<?php endif; ?>

<!-- Formulario de configuración -->
<div class="card" style="max-width:680px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('key', 18) ?> Configurar claves de Turnstile</h2>
  <p class="help mb">Consigue tus claves gratis en <a href="https://dash.cloudflare.com/?to=/:account/turnstile" target="_blank" rel="noopener">Cloudflare → Turnstile</a>. Añade el dominio de tu tienda (ej: <code>tu-dominio.com</code>), elige el widget "Managed" y copia las dos claves que te da.</p>

  <form method="post" class="form form-wide">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="guardar">

    <div>
      <label class="f">Site Key (clave pública) *</label>
      <input class="input" name="site_key" placeholder="0x1ABCD..." value="<?= e($siteKey) ?>" autocomplete="off">
      <p class="help">La clave pública. Va en el código de la página (no es secreta). Empieza por <code>0x</code>.</p>
    </div>

    <div>
      <label class="f">Secret Key (clave privada) *</label>
      <input class="input" name="secret_key" type="password" placeholder="0x2WXYZ..." value="" autocomplete="off">
      <p class="help">La clave privada. <?php if ($secretMasked): ?>Guardada actualmente como <code><?= e($secretMasked) ?></code>. Déjalo vacío para conservarla.<?php else: ?>Pégala aquí.<?php endif; ?></p>
    </div>

    <div>
      <label class="f">URL pública de la tienda</label>
      <input class="input" name="tienda_url_publica" type="url" placeholder="https://tu-dominio.com/index.php" value="<?= e($tiendaUrl) ?>">
      <p class="help">La dirección pública de tu tienda (la que ven los usuarios fuera del panel). Se usa en la página <a href="../ir-tienda.php" target="_blank">"Ir a la tienda"</a>: solo se muestra si el usuario tiene conexión a Internet. Déjala vacía para conservar la actual.</p>
    </div>

    <div class="row" style="gap:16px;align-items:flex-start;margin-top:8px">
      <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer;flex:1">
        <input type="checkbox" name="enabled" value="1" <?= $enabled ? 'checked' : '' ?> style="margin-top:3px">
        <span><b>Activar protección anti-bot (Turnstile)</b><br><span class="help">Si lo marcas, el widget aparece en registro, login y recuperación. Si no, está desactivado aunque pongas claves.</span></span>
      </label>
      <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer;flex:1">
        <input type="checkbox" name="test_mode" value="1" <?= $testMode ? 'checked' : '' ?> style="margin-top:3px">
        <span><b>Modo prueba</b><br><span class="help">Usa las claves de prueba de Cloudflare (siempre pasan) para probar el widget sin tener claves reales. No protege de verdad.</span></span>
      </label>
    </div>

    <!-- Captcha de imagen (letras y números) -->
    <div class="card mt" style="background:var(--violet-bg);padding:16px;border-radius:10px">
      <div class="row" style="gap:16px;align-items:flex-start">
        <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer;flex:1">
          <input type="checkbox" name="captcha_image_enabled" value="1" <?= $captchaImgOn ? 'checked' : '' ?> style="margin-top:3px">
          <span><b>🔢 Captcha de imagen (letras y números)</b><br>
          <span class="help">Muestra una imagen con un código que el usuario debe teclear en registro, login y recuperación. No necesita servicios externos (funciona con la librería GD del servidor).
          <?php if (!$captchaGd): ?><br><b style="color:#b91c1c">⚠ Tu servidor NO tiene la extensión GD de PHP activa.</b> El captcha usará un fallback en SVG (menos seguro). Activa php-gd para mejor protección.<?php endif; ?>
          </span></span>
        </label>
        <div style="flex:0 0 auto;text-align:center">
          <img src="<?= e(SITE_URL) ?>/captcha.php?ts=<?= time() ?>&prev=1" alt="Ejemplo captcha" width="180" height="58" style="border-radius:8px;border:1px solid #ddd;background:#fff"><br>
          <span class="help" style="font-size:11px">Vista previa</span>
        </div>
      </div>
    </div>

    <!-- Verificación de correo al registrarse -->
    <div class="card mt" style="background:var(--violet-bg);padding:16px;border-radius:10px">
      <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer">
        <input type="checkbox" name="email_verify_on_register" value="1" <?= $emailVerifyOn ? 'checked' : '' ?> style="margin-top:3px">
        <span><b>📨 Verificación de correo al crear cuenta</b><br>
        <span class="help">Cuando un usuario se registra, le enviamos un código de 6 dígitos a su correo y la cuenta queda inactiva hasta que lo introduce. Así nos aseguramos de que el correo es real (y podemos usarlo para recuperar la contraseña).
        <br>Si el envío de correo no está configurado (panel de administración → Correo (SMTP)), el código se muestra en pantalla (modo demo) para que puedas probar.</span></span>
      </label>
    </div>

    <div class="row mt" style="gap:10px">
      <button class="btn btn-violet" type="submit"><?= icon('save', 16) ?> Guardar configuración</button>
      <button class="btn btn-outline" type="submit" name="accion" value="descargar" formnovalidate><?= icon('save', 16) ?> Descargar claves (.txt)</button>
    </div>
  </form>
</div>

<!-- Resumen de dónde se aplica -->
<div class="card mt" style="max-width:680px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('check', 18) ?> ¿Dónde se aplica la protección?</h2>
  <ul class="help" style="line-height:1.9">
    <li><b>Crear cuenta</b> (registro.php): el widget valida que eres humano antes de crear la cuenta.</li>
    <li><b>Iniciar sesión</b> (login.php): bloquea intentos automáticos de adivinar contraseñas.</li>
    <li><b>Recuperar contraseña</b> (recuperar.php, paso 1): evita que un bot sature el envío de códigos.</li>
  </ul>
  <p class="help mt">Si tu servidor no tiene salida a Internet, la verificación fallará cerrado (no dejará pasar). En ese caso, desactiva Turnstile desde el botón de arriba hasta que el servidor pueda hablar con Cloudflare.</p>
</div>
