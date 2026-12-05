<?php
/**
 * Admin: Seguridad anti-bot — ELEGIR SISTEMA
 * ------------------------------------------------
 * Aquí el administrador elige cómo proteger el registro, el login y la
 * recuperación de contraseña contra bots. Hay dos sistemas y puede
 * activar LOS DOS o SOLO UNO:
 *
 *   1. 🔢 Captcha de imagen (letras y números) — propio, sin Internet,
 *      genera una imagen que el usuario debe teclear.
 *   2. ☁️ Cloudflare Turnstile — widget de Cloudflare (necesita claves).
 *
 * Opciones: ambos · solo imagen · solo Turnstile · ninguno.
 * También se puede cambiar por SQL directo (ver ACTIVAR-ANTIBOT.sql).
 *
 * Cómo conseguir las claves de Turnstile (gratis):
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

/* Modo actual según los dos interruptores guardados en settings. */
function antibot_modo_actual(): string {
    $captcha = setting_get('captcha_image_enabled', '1') === '1';
    $ts = setting_get('turnstile_enabled', '0') === '1';
    if ($captcha && $ts) return 'ambos';
    if ($captcha) return 'imagen';
    if ($ts) return 'turnstile';
    return 'ninguno';
}

/* Nombre bonito del modo (para flashes y log). */
function antibot_modo_nombre(string $modo): string {
    return [
        'ambos'     => 'Los dos (captcha de imagen + Cloudflare Turnstile)',
        'imagen'    => 'Solo captcha de imagen (letras y números)',
        'turnstile' => 'Solo Cloudflare Turnstile',
        'ninguno'   => 'Ninguno (sin protección anti-bot)',
    ][$modo] ?? $modo;
}

// ---- Guardar cambios ----
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? 'guardar';

    if ($accion === 'descargar') {
        // Descargar el estado de la protección a un archivo .txt
        $modo = antibot_modo_actual();
        $txt  = "=== SEGURIDAD ANTI-BOT — " . SITE_NAME . " ===\n";
        $txt .= "Generado: " . date('Y-m-d H:i:s') . "\n";
        $txt .= "Dominio de la tienda: " . ($_SERVER['HTTP_HOST'] ?? '—') . "\n\n";
        $txt .= "Sistema elegido: " . antibot_modo_nombre($modo) . "\n";
        $txt .= "Captcha de imagen: " . (setting_get('captcha_image_enabled', '1') === '1' ? 'ACTIVO' : 'apagado') . "\n";
        $txt .= "Cloudflare Turnstile: " . (setting_get('turnstile_enabled', '0') === '1' ? 'ACTIVADO' : 'desactivado') . "\n";
        $txt .= "Modo prueba Turnstile: " . (setting_get('turnstile_test_mode', '0') === '1' ? 'SÍ' : 'no') . "\n\n";
        $txt .= "Site Key (público):   " . turnstile_site_key() . "\n";
        $txt .= "Secret Key (privado): " . turnstile_secret_key() . "\n\n";
        $txt .= "Panel de Cloudflare: https://dash.cloudflare.com/?to=/:account/turnstile\n";
        header('Content-Type: text/plain; charset=utf-8');
        header('Content-Disposition: attachment; filename="klikcuba-antibot-config.txt"');
        echo $txt;
        exit;
    }

    if ($accion === 'guardar') {
        // ELECCIÓN DEL SISTEMA (lo que pide el dueño): ambos / imagen / turnstile / ninguno
        $modo = $_POST['modo'] ?? 'imagen';
        if (!in_array($modo, ['ambos', 'imagen', 'turnstile', 'ninguno'], true)) {
            $modo = 'imagen';
        }
        $site = trim($_POST['site_key'] ?? '');
        $secret = trim($_POST['secret_key'] ?? '');
        $testMode = ($_POST['test_mode'] ?? '0') === '1' ? '1' : '0';
        $tiendaUrl = trim($_POST['tienda_url_publica'] ?? '');
        $emailVerify = ($_POST['email_verify_on_register'] ?? '1') === '1' ? '1' : '0';

        $quiereTurnstile = in_array($modo, ['ambos', 'turnstile'], true);
        $captchaOn = in_array($modo, ['ambos', 'imagen'], true);

        $errores = [];
        if ($quiereTurnstile && $testMode === '0') {
            // Para usar Turnstile de verdad hacen falta las dos claves
            // (si el admin no escribe ninguna, se conserva la guardada)
            $siteEf = $site !== '' ? $site : turnstile_site_key();
            $secretEf = $secret !== '' ? $secret : turnstile_secret_key();
            if ($siteEf === '' || $secretEf === '') {
                $errores[] = 'Para activar Cloudflare Turnstile necesitas pegar el Site Key y el Secret Key (o activar el modo prueba).';
            }
            if ($site !== '' && !preg_match('/^0x[0-9a-zA-Z]{8,}$/', $site)) {
                $errores[] = 'El Site Key de Turnstile suele empezar por "0x" y tiene letras y números.';
            }
            if ($secret !== '' && !preg_match('/^0x[0-9a-zA-Z]{8,}$/', $secret)) {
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
            setting_set('captcha_image_enabled', $captchaOn ? '1' : '0');
            setting_set('turnstile_enabled', $quiereTurnstile ? '1' : '0');
            setting_set('turnstile_test_mode', $testMode);
            // Si el admin pega claves nuevas, las guardamos. Si deja vacío un campo,
            // conservamos el valor anterior (para no borrar por error).
            if ($site !== '')   setting_set('turnstile_site_key', $site);
            if ($secret !== '') setting_set('turnstile_secret_key', $secret);
            if ($tiendaUrl !== '') setting_set('tienda_url_publica', $tiendaUrl);
            setting_set('email_verify_on_register', $emailVerify);
            sec_log('antibot_modo', 'Sistema anti-bot elegido: ' . antibot_modo_nombre($modo), (int)$admin['id']);
            flash('Protección anti-bot actualizada: <b>' . e(antibot_modo_nombre($modo)) . '</b>.', 'ok');
            redirect('seguridad-turnstile.php');
        }
    }
}

$modo = antibot_modo_actual();
$captchaOn = setting_get('captcha_image_enabled', '1') === '1';
$tsOn = setting_get('turnstile_enabled', '0') === '1';
$testMode = setting_get('turnstile_test_mode', '0') === '1';
$siteKey  = turnstile_site_key();
$secretKey = turnstile_secret_key();
$tiendaUrl = setting_get('tienda_url_publica', '');
$emailVerifyOn = setting_get('email_verify_on_register', '1') === '1';
$captchaGd = extension_loaded('gd') && function_exists('imagecreatetruecolor');
$tsFunciona = $tsOn && ($siteKey !== '' || $testMode); // ¿el widget se va a mostrar?
// Mostrar el secret como puntos (solo los últimos 4 caracteres) para no exponerlo en pantalla
$secretMasked = $secretKey === '' ? '' : (str_repeat('•', max(0, strlen($secretKey) - 4)) . substr($secretKey, -4));

include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('shield', 26) ?> Seguridad anti-bot</h1>
<p class="muted mb">Protege el registro, el inicio de sesión y la recuperación de contraseña contra bots y ataques automáticos. Elige <b>un</b> sistema o <b>los dos</b>; puedes cambiarlo cuando quieras.</p>

<!-- Estado actual de cada sistema -->
<div class="card mb">
  <div style="font-size:15px;font-weight:700;color:var(--violet-dark);margin-bottom:8px">Estado actual</div>
  <div class="row" style="gap:10px;flex-wrap:wrap;align-items:center">
    <span style="font-weight:700">Sistema elegido: <?= e(antibot_modo_nombre($modo)) ?></span>
  </div>
  <div class="row mt" style="gap:8px;flex-wrap:wrap">
    <span class="badge <?= $captchaOn ? 'b-ok' : '' ?>">🔢 Captcha de imagen: <?= $captchaOn ? 'ACTIVO' : 'apagado' ?></span>
    <?php if ($tsOn && $tsFunciona && $testMode): ?>
      <span class="badge b-warn">☁️ Turnstile: ACTIVO (modo prueba, no protege de verdad)</span>
    <?php elseif ($tsOn && $tsFunciona): ?>
      <span class="badge b-ok">☁️ Turnstile: ACTIVO (widget visible)</span>
    <?php elseif ($tsOn): ?>
      <span class="badge b-off">☁️ Turnstile: activado pero FALTAN CLAVES (el widget no se muestra)</span>
    <?php else: ?>
      <span class="badge" style="background:#e5e7eb;color:#374151">☁️ Turnstile: desactivado</span>
    <?php endif; ?>
    <?php if ($modo === 'ninguno'): ?>
      <span class="badge b-off">⚠ SIN PROTECCIÓN ANTI-BOT</span>
    <?php endif; ?>
  </div>
</div>

<?php if ($modo === 'ninguno'): ?>
  <div class="flash flash-warn mb">Estás <b>sin protección anti-bot</b>: cualquiera puede intentar registrarse, entrar o recuperar contraseñas de forma automática (solo queda el bloqueo tras 5 intentos fallidos). Elige un sistema abajo.</div>
<?php endif; ?>

<!-- Formulario: elegir sistema + configuración -->
<div class="card" style="max-width:720px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('check', 18) ?> Elegir sistema anti-bot</h2>
  <form method="post" class="form form-wide">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="guardar">

    <?php $radio = function (string $val, string $emoji, string $titulo, string $ayuda) use ($modo) { ?>
      <label style="display:flex;align-items:flex-start;gap:10px;cursor:pointer;padding:12px;border:1px solid <?= $modo === $val ? 'var(--violet-border)' : '#e5e7eb' ?>;border-radius:10px;background:<?= $modo === $val ? 'var(--violet-bg)' : 'transparent' ?>">
        <input type="radio" name="modo" value="<?= e($val) ?>" <?= $modo === $val ? 'checked' : '' ?> style="margin-top:4px">
        <span><b><?= $emoji ?> <?= e($titulo) ?></b><br><span class="help"><?= $ayuda ?></span></span>
      </label>
    <?php }; ?>

    <?= $radio('imagen', '🔢', 'Solo captcha de imagen (letras y números)',
        'RECOMENDADO. Imagen con un código de letras y números que el usuario teclea en registro, login y recuperación. Funciona sin Internet y sin servicios externos: tú lo controlas todo. Un solo uso por código y caduca a los 10 minutos.') ?>

    <?= $radio('ambos', '🛡️', 'Los dos (captcha de imagen + Cloudflare Turnstile)',
        'Doble capa: primero se valida el captcha de imagen y además el widget de Cloudflare. Máxima protección; para Turnstile necesitas tus claves (abajo) o el modo prueba.') ?>

    <?= $radio('turnstile', '☁️', 'Solo Cloudflare Turnstile',
        'Solo el widget de Cloudflare (sin captcha de imagen). Necesita claves. OJO: si el servidor o la visita no logra hablar con Cloudflare, el envío se rechaza sin token. Si tu conexión es mala, prefiere el captcha de imagen.') ?>

    <?= $radio('ninguno', '⛔', 'Ninguno (sin protección)',
        'NO recomendado: quitas el captcha y el widget. Solo quedan el bloqueo tras 5 intentos y el límite por hora. Úsalo solo para pruebas.') ?>

    <!-- Claves de Turnstile (solo importan si se eligió Turnstile) -->
    <div class="card mt" style="background:var(--violet-bg);padding:16px;border-radius:10px">
      <h3 style="font-size:15px;margin:0 0 4px">☁️ Claves de Cloudflare Turnstile</h3>
      <p class="help mb">Consigue tus claves gratis en <a href="https://dash.cloudflare.com/?to=/:account/turnstile" target="_blank" rel="noopener">Cloudflare → Turnstile</a>: añade el dominio de tu tienda (ej: <code>tu-dominio.com</code>), elige el widget "Managed" y copia las dos claves. Solo hacen falta si eliges "Los dos" o "Solo Cloudflare Turnstile".</p>

      <div>
        <label class="f">Site Key (clave pública)</label>
        <input class="input" name="site_key" placeholder="0x1ABCD..." value="<?= e($siteKey) ?>" autocomplete="off">
        <p class="help">La clave pública. Va en el código de la página (no es secreta). Empieza por <code>0x</code>.</p>
      </div>

      <div>
        <label class="f">Secret Key (clave privada)</label>
        <input class="input" name="secret_key" type="password" placeholder="0x2WXYZ..." value="" autocomplete="off">
        <p class="help">La clave privada. <?php if ($secretMasked): ?>Guardada actualmente como <code><?= e($secretMasked) ?></code>. Déjalo vacío para conservarla.<?php else: ?>Pégala aquí.<?php endif; ?></p>
      </div>

      <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer;margin-top:8px">
        <input type="checkbox" name="test_mode" value="1" <?= $testMode ? 'checked' : '' ?> style="margin-top:3px">
        <span><b>Modo prueba</b><br><span class="help">Usa las claves de prueba de Cloudflare (siempre pasan) para probar el widget sin tener claves reales. No protege de verdad.</span></span>
      </label>
    </div>

    <!-- Vista previa del captcha de imagen -->
    <?php if ($captchaGd): ?>
    <div class="card mt" style="background:var(--violet-bg);padding:16px;border-radius:10px;display:flex;gap:16px;align-items:center;flex-wrap:wrap">
      <div style="flex:1">
        <b style="font-size:15px">🔢 Vista previa del captcha de imagen</b>
        <p class="help">Así se ve el código de letras y números que verán tus usuarios (estilo oscuro, caracteres rotados y de colores, sin 0/O ni 1/I/L para no confundir). Se genera en tu propio servidor con GD: no depende de nadie.</p>
        <?php if (!$captchaGd): ?><b style="color:#b91c1c">⚠ Tu servidor NO tiene la extensión GD de PHP activa. Instala php-gd.</b><?php endif; ?>
      </div>
      <div style="flex:0 0 auto;text-align:center">
        <img src="../captcha.php?ts=<?= time() ?>" alt="Ejemplo captcha (letras y números)" width="180" height="60" style="border-radius:8px;border:1px solid var(--violet-border)">
        <br><span class="help" style="font-size:11px">Vista previa</span>
      </div>
    </div>
    <?php endif; ?>

    <!-- Verificación de correo al registrarse -->
    <div class="card mt" style="background:var(--violet-bg);padding:16px;border-radius:10px">
      <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer">
        <input type="checkbox" name="email_verify_on_register" value="1" <?= $emailVerifyOn ? 'checked' : '' ?> style="margin-top:3px">
        <span><b>📨 Verificación de correo al crear cuenta</b><br>
        <span class="help">Cuando un usuario se registra, le enviamos un código de 6 dígitos a su correo y la cuenta queda inactiva hasta que lo introduce. Así nos aseguramos de que el correo es real (y podemos usarlo para recuperar la contraseña).
        <br>Si el envío de correo no está configurado (panel de administración → Correo (SMTP)), el código se muestra en pantalla (modo demo) para que puedas probar.</span></span>
      </label>
    </div>

    <div>
      <label class="f">URL pública de la tienda</label>
      <input class="input" name="tienda_url_publica" type="url" placeholder="https://tu-dominio.com/index.php" value="<?= e($tiendaUrl) ?>">
      <p class="help">La dirección pública de tu tienda (la que ven los usuarios fuera del panel). Se usa en la página <a href="../ir-tienda.php" target="_blank">"Ir a la tienda"</a>: solo se muestra si el usuario tiene conexión a Internet. Déjala vacía para conservar la actual.</p>
    </div>

    <div class="row mt" style="gap:10px">
      <button class="btn btn-violet" type="submit"><?= icon('save', 16) ?> Guardar elección</button>
      <button class="btn btn-outline" type="submit" name="accion" value="descargar" formnovalidate><?= icon('save', 16) ?> Descargar estado (.txt)</button>
    </div>
  </form>
</div>

<!-- Resumen de dónde se aplica y cómo se comporta cada modo -->
<div class="card mt" style="max-width:720px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('check', 18) ?> ¿Dónde se aplica y cómo se comporta cada modo?</h2>
  <ul class="help" style="line-height:1.9">
    <li><b>Crear cuenta</b> (registro.php), <b>iniciar sesión</b> (login.php) y <b>recuperar contraseña</b> (recuperar.php): se aplican los sistemas que hayas elegido.</li>
    <li><b>Con captcha de imagen</b>: el usuario teclea las letras y números de la imagen. Si falla, no pasa (y queda anotado en el log de seguridad).</li>
    <li><b>Con Turnstile</b>: si el POST llega sin token (Cloudflare sin cargar o sin conexión) y el captcha de imagen está ACTIVO, se deja pasar — el muro es el captcha. Si el captcha de imagen está APAGADO (modo "solo Turnstile"), sin token NO se pasa.</li>
    <li>El <b>modo prueba</b> de Turnstile usa las claves de demostración de Cloudflare: sirve para ver el widget, no protege de verdad.</li>
  </ul>
  <p class="help mt">También puedes cambiar de sistema sin entrar al panel, con SQL directo: mira el archivo <code>ACTIVAR-ANTIBOT.sql</code> que viene con la entrega.</p>
</div>
