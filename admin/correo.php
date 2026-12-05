<?php
/**
 * ============================================================
 * ADMIN: CORREO (SMTP) — configuración del envío de correos
 * ============================================================
 * Aquí el administrador conecta la tienda con su servidor de
 * correo (Gmail, Yahoo, el de su hosting…) para que los correos
 * de la web salgan de verdad: código de verificación, código
 * para recuperar la contraseña, contraseñas temporales y las
 * notificaciones (respuestas del soporte, pedidos, etc.).
 *
 * Los valores se guardan en la tabla settings y los aplica
 * includes/mailer.php (cliente SMTP en PHP puro, sin
 * dependencias: admite SSL 465, STARTTLS 587 y AUTH LOGIN).
 *
 * Ejemplo con Gmail:
 *   Servidor: smtp.gmail.com · Puerto: 587 · Seguridad: STARTTLS
 *   Usuario: tu cuenta de Gmail · Clave: "contraseña de
 *   aplicación" (no la normal: se crea en
 *   https://myaccount.google.com/apppasswords con el 2FA activo)
 * ============================================================
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
$page_title = 'Correo (SMTP) — Administración';

$seguridades = [
    'tls'     => 'STARTTLS (normal en el puerto 587) — recomendado',
    'ssl'     => 'SSL / TLS directo (normal en el puerto 465)',
    'ninguno' => 'Ninguna (sin cifrar — solo para pruebas locales)',
];

/* ---------- Acciones ---------- */
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? 'guardar';

    if ($accion === 'guardar') {
        $host     = trim($_POST['smtp_host'] ?? '');
        $puerto   = (int)($_POST['smtp_puerto'] ?? 587);
        $seg      = $_POST['smtp_seguridad'] ?? 'tls';
        $usuario  = trim($_POST['smtp_usuario'] ?? '');
        $clave    = (string)($_POST['smtp_clave'] ?? '');
        $deEmail  = strtolower(trim($_POST['smtp_de_email'] ?? ''));
        $deNombre = trim($_POST['smtp_de_nombre'] ?? '');
        $enabled  = ($_POST['enabled'] ?? '0') === '1' ? '1' : '0';
        $notif    = ($_POST['smtp_notificar'] ?? '0') === '1' ? '1' : '0';
        $noTls    = ($_POST['smtp_no_verificar_tls'] ?? '0') === '1' ? '1' : '0';

        $errores = [];
        if ($enabled === '1' && $host === '') {
            $errores[] = 'Para activar el envío por SMTP necesitas el servidor (ej: smtp.gmail.com).';
        }
        if ($host !== '' && (str_contains($host, '@') || str_contains($host, ':'))) {
            $errores[] = 'En «Servidor» va el nombre del servidor de correo, no un correo (ej: smtp.gmail.com). Tu correo va en «Usuario SMTP».';
        }
        if ($puerto < 1 || $puerto > 65535) $errores[] = 'El puerto debe ser un número entre 1 y 65535 (normal: 587 con STARTTLS o 465 con SSL).';
        if (!isset($seguridades[$seg])) $errores[] = 'Elige un tipo de seguridad válido.';
        if ($deEmail !== '' && !filter_var($deEmail, FILTER_VALIDATE_EMAIL)) {
            $errores[] = 'El correo del remitente no es válido (ej: notificaciones@tu-dominio.com).';
        }

        if ($errores) {
            foreach ($errores as $er) flash($er, 'err');
        } else {
            setting_set('smtp_enabled', $enabled);
            setting_set('smtp_host', $host);
            setting_set('smtp_puerto', (string)$puerto);
            setting_set('smtp_seguridad', $seg);
            // Usuario y clave: solo se sobreescriben si el admin los escribió
            // (así cambiar otros casillas no borra la clave por accidente)
            if ($usuario !== '') setting_set('smtp_usuario', $usuario);
            if ($clave !== '')   setting_set('smtp_clave', $clave);
            if ($deEmail !== '') setting_set('smtp_de_email', $deEmail);
            setting_set('smtp_de_nombre', $deNombre);
            setting_set('smtp_notificar', $notif);
            setting_set('smtp_no_verificar_tls', $noTls);
            sec_log('smtp_guardado', 'Config SMTP guardada (enabled=' . $enabled . ', host=' . $host . ':' . $puerto . ', seg=' . $seg . ', notificar=' . $notif . ')', (int)$admin['id']);
            flash($enabled === '1' ? 'Configuración del correo guardada y ACTIVADA. Prueba el envío con el botón de abajo.' : 'Configuración del correo guardada (desactivada: la web usará la función mail() del servidor).', 'ok');
            redirect('correo.php');
        }
    }

    if ($accion === 'probar') {
        $para = trim($_POST['probar_email'] ?? '');
        if (!filter_var($para, FILTER_VALIDATE_EMAIL)) {
            flash('Escribe un correo de destino válido para la prueba.', 'err');
        } else {
            $cuerpo = "Este es un correo de prueba de " . SITE_NAME . ".\n\n";
            $cuerpo .= "Si estás leyendo esto, el envío de correos funciona y todas las\nnotificaciones de la tienda también llegarán a este buzón.\n\n";
            $cuerpo .= 'Fecha de la prueba: ' . date('d/m/Y H:i') . "\n\n— " . SITE_NAME;
            $r = send_mail($para, SITE_NAME . ' — Correo de prueba', $cuerpo);
            sec_log('correo_prueba', 'Envío de prueba a ' . $para . ' (' . ($r['ok'] ? 'OK por ' . $r['via'] : 'FALLO: ' . $r['error']) . ')', (int)$admin['id']);
            if ($r['ok']) {
                flash('✔ Correo de prueba ENVIADO a ' . e($para) . ' (por ' . e($r['via']) . '). Revisa la bandeja y la carpeta de spam.', 'ok');
            } else {
                flash('✘ No se pudo enviar: ' . e($r['error']), 'err');
            }
        }
        redirect('correo.php');
    }
}

$s       = mail_settings();
$claveMasked = $s['clave'] === '' ? '' : (str_repeat('•', max(0, strlen($s['clave']) - 4)) . substr($s['clave'], -4));
[$fromDefault] = mail_from();

include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('mail', 26) ?> Correo (SMTP)</h1>
<p class="muted mb">Conecta la tienda con tu servidor de correo para que los correos salgan de verdad: verificación de cuenta, recuperación de contraseña y las <b>notificaciones al correo</b> (respuestas del soporte, cambios de pedidos…).</p>

<!-- Estado actual -->
<div class="card mb" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;justify-content:space-between">
  <div>
    <div style="font-size:15px;font-weight:700;color:var(--violet-dark)">Estado del envío de correo</div>
    <div class="mt" style="display:flex;align-items:center;gap:8px">
      <span class="badge <?= $s['enabled'] && $s['host'] !== '' ? 'b-ok' : 'b-warn' ?>" style="font-size:14px">
        <?= $s['enabled'] && $s['host'] !== '' ? 'SMTP ACTIVADO' : 'SIN SMTP (usa mail() del servidor)' ?>
      </span>
      <?php if ($s['enabled'] && $s['host'] !== ''): ?>
        <span class="badge b-info"><?= e($s['host']) ?>:<?= (int)$s['puerto'] ?> · <?= e($s['seguridad']) ?></span>
      <?php endif; ?>
    </div>
    <p class="help mt" style="margin-bottom:0">Remitente de los correos: <code><?= e($fromDefault) ?></code> (cámbialo abajo).</p>
  </div>
</div>

<?php if (!$s['enabled']): ?>
  <div class="flash flash-warn mb">El envío por SMTP está <b>desactivado</b>: la web intenta enviar con la función <code>mail()</code> del servidor, que en muchos hostings no está configurada (los códigos se mostrarían en pantalla en modo demo). Configura tu SMTP abajo y actívalo.</div>
<?php endif; ?>

<!-- Formulario de configuración -->
<div class="card" style="max-width:720px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('mail', 18) ?> Servidor de salida (SMTP)</h2>
  <p class="help mb">¿No sabes qué poner? Si usas <b>Gmail</b>: servidor <code>smtp.gmail.com</code>, puerto <code>587</code>, seguridad <code>STARTTLS</code>, usuario tu Gmail y como clave una <b>contraseña de aplicación</b> (se crea en <a href="https://myaccount.google.com/apppasswords" target="_blank" rel="noopener">myaccount.google.com/apppasswords</a>, requiere tener el doble factor activado). Con <b>Yahoo</b>: <code>smtp.mail.yahoo.com</code>, puerto <code>465</code>, seguridad <code>SSL</code>.</p>

  <form method="post" class="form form-wide">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="guardar">

    <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer">
      <input type="checkbox" name="enabled" value="1" <?= $s['enabled'] ? 'checked' : '' ?> style="margin-top:3px">
      <span><b>Activar el envío por SMTP</b><br><span class="help">Si lo desmarcas, la web usa la función mail() del servidor.</span></span>
    </label>

    <div class="row" style="gap:12px;align-items:flex-start">
      <div style="flex:2">
        <label class="f">Servidor *</label>
        <input class="input" name="smtp_host" placeholder="smtp.gmail.com" value="<?= e($s['host']) ?>" autocomplete="off">
      </div>
      <div style="flex:1">
        <label class="f">Puerto *</label>
        <input class="input" name="smtp_puerto" type="number" min="1" max="65535" placeholder="587" value="<?= (int)$s['puerto'] ?>">
      </div>
    </div>

    <div>
      <label class="f">Seguridad *</label>
      <select class="input" name="smtp_seguridad">
        <?php foreach ($seguridades as $k => $txt): ?>
          <option value="<?= $k ?>" <?= $s['seguridad'] === $k ? 'selected' : '' ?>><?= e($txt) ?></option>
        <?php endforeach; ?>
      </select>
    </div>

    <div class="row" style="gap:12px;align-items:flex-start">
      <div style="flex:1">
        <label class="f">Usuario</label>
        <input class="input" name="smtp_usuario" placeholder="tucorreo@gmail.com" value="<?= e($s['usuario']) ?>" autocomplete="off">
      </div>
      <div style="flex:1">
        <label class="f">Clave</label>
        <input class="input" name="smtp_clave" type="password" placeholder="••••••••" value="" autocomplete="new-password">
        <p class="help"><?php if ($claveMasked): ?>Guardada como <code><?= e($claveMasked) ?></code>. Déjalo vacío para conservarla.<?php else: ?>La clave de tu cuenta o la contraseña de aplicación.<?php endif; ?></p>
      </div>
    </div>

    <div class="row" style="gap:12px;align-items:flex-start">
      <div style="flex:1">
        <label class="f">Correo del remitente</label>
        <input class="input" name="smtp_de_email" placeholder="notificaciones@tu-dominio.com" value="<?= e($s['de_email']) ?>">
        <p class="help">Lo que verá el destinatario como «De:». Vacío = <code><?= e($fromDefault) ?></code>.</p>
      </div>
      <div style="flex:1">
        <label class="f">Nombre del remitente</label>
        <input class="input" name="smtp_de_nombre" placeholder="<?= e(SITE_NAME) ?>" value="<?= e($s['de_nombre']) ?>">
      </div>
    </div>

    <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer">
      <input type="checkbox" name="smtp_notificar" value="1" <?= $s['notificar'] ? 'checked' : '' ?> style="margin-top:3px">
      <span><b>Enviar también las notificaciones al correo</b><br>
      <span class="help">Cada notificación interna (campanita) llega además al correo del usuario: respuesta del soporte, cambio de estado del pedido, etc. Las notificaciones de los administradores también se envían a su correo.</span></span>
    </label>

    <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer">
      <input type="checkbox" name="smtp_no_verificar_tls" value="1" <?= $s['sin_verificar_tls'] ? 'checked' : '' ?> style="margin-top:3px">
      <span><b>No verificar el certificado TLS</b><br>
      <span class="help">Solo para servidores de correo propios con certificado autofirmado. Con Gmail, Yahoo o tu hosting déjalo desmarcado.</span></span>
    </label>

    <div class="row mt" style="gap:10px">
      <button class="btn btn-violet" type="submit"><?= icon('save', 16) ?> Guardar configuración</button>
    </div>
  </form>
</div>

<!-- Correo de prueba -->
<div class="card mt" style="max-width:720px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('check', 18) ?> Probar el envío</h2>
  <p class="help mb">Guarda primero la configuración y envía un correo de prueba a tu propia dirección. Si llega, todo el sistema funciona: los códigos y las notificaciones saldrán por el mismo camino.</p>
  <form method="post" class="form" style="max-width:420px">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="probar">
    <div>
      <label class="f">Enviar prueba a</label>
      <input class="input" name="probar_email" type="email" placeholder="tucorreo@ejemplo.com" required value="<?= e($admin['email'] ?? '') ?>">
    </div>
    <div class="row mt" style="gap:10px">
      <button class="btn btn-yellow" type="submit"><?= icon('mail', 16) ?> Enviar correo de prueba</button>
    </div>
  </form>
</div>

<!-- Qué correos envía la tienda -->
<div class="card mt" style="max-width:720px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px"><?= icon('check', 18) ?> Correos que envía la tienda</h2>
  <ul class="help" style="line-height:1.9">
    <li><b>Verificación de cuenta</b> (registro.php): código de 6 dígitos para activar la cuenta nueva.</li>
    <li><b>Recuperar contraseña</b> (recuperar.php): código de 6 dígitos con vigencia de <?= RESET_CODE_MINUTES ?> minutos.</li>
    <li><b>Contraseña temporal</b> (admin → Usuarios → Resetear): el admin se la manda al usuario por correo.</li>
    <li><b>Notificaciones al correo</b> (si activas la casilla de arriba): respuestas del equipo de soporte, cambios de estado de tus tickets, avisos de pedidos y demás avisos internos, tanto a usuarios como a administradores.</li>
  </ul>
  <p class="help mt">Si un envío falla, queda registrado en el registro de seguridad (Seguridad) y los códigos se muestran en pantalla en modo demostración para que nadie se quede bloqueado.</p>
</div>
<?php include __DIR__ . '/admin-footer.php';