<?php
/** Mi Cuenta: datos personales, contraseña y sesiones activas. */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('cuenta.php');
$page_title = 'Mi Cuenta — ' . SITE_NAME;
$tab = $_GET['tab'] ?? 'datos';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? '';

    if ($accion === 'datos') {
        if (!rate_limit('perfil', 15, 600)) { flash('Espera un momento antes de volver a guardar.', 'err'); }
        else {
            $name = trim($_POST['name'] ?? '');
            $phone = trim($_POST['phone'] ?? '');
            $email = strtolower(trim($_POST['email'] ?? ''));
            if (mb_strlen($name) < 3) flash('El nombre es demasiado corto.', 'err');
            elseif (mb_strlen($phone) < 8) flash('Escribe un teléfono válido.', 'err');
            elseif (!filter_var($email, FILTER_VALIDATE_EMAIL)) flash('Escribe un correo válido.', 'err');
            else {
                $st = db()->prepare('SELECT id FROM users WHERE email = ? AND id != ?');
                $st->execute([$email, $u['id']]);
                if ($st->fetch()) {
                    flash('Ese correo ya lo usa otra cuenta.', 'err');
                } else {
                    db()->prepare('UPDATE users SET name = ?, phone = ?, email = ? WHERE id = ?')->execute([$name, $phone, $email, $u['id']]);
                    sec_log('perfil_actualizado', 'Datos personales actualizados', (int)$u['id']);
                    flash('Datos guardados correctamente.', 'ok');
                }
            }
        }
        redirect('cuenta.php?tab=' . e($tab));
    }

    if ($accion === 'avatar') {
        if (!rate_limit('perfil', 15, 600)) { flash('Espera un momento antes de volver a guardar.', 'err'); }
        else {
            $up = upload_image($_FILES['avatar_file'] ?? [], 'avatars');
            if ($up) {
                if (!empty($u['avatar'])) delete_upload($u['avatar']);
                db()->prepare('UPDATE users SET avatar = ? WHERE id = ?')->execute([$up, $u['id']]);
                sec_log('avatar_actualizado', 'Foto de perfil actualizada', (int)$u['id']);
                flash('Avatar actualizado. Ya aparece junto a tu nombre en la barra superior.', 'ok');
            } else {
                flash('No pudimos subir esa imagen: usa JPG, PNG, WebP o GIF de hasta ' . MAX_UPLOAD_MB . ' MB.', 'err');
            }
        }
        redirect('cuenta.php?tab=datos');
    }
    if ($accion === 'avatar_quitar') {
        if (!empty($u['avatar'])) delete_upload($u['avatar']);
        db()->prepare('UPDATE users SET avatar = NULL WHERE id = ?')->execute([$u['id']]);
        flash('Avatar eliminado. Volvemos a mostrar la inicial de tu nombre.', 'ok');
        redirect('cuenta.php?tab=datos');
    }

    if ($accion === 'password') {
        $cur = $_POST['current'] ?? '';
        $new = $_POST['password'] ?? '';
        $new2 = $_POST['password2'] ?? '';
        if (mb_strlen($new) < 8) flash('La contraseña nueva necesita al menos 8 caracteres.', 'err');
        elseif ($new !== $new2) flash('Las contraseñas nuevas no coinciden.', 'err');
        elseif (!change_password((int)$u['id'], $cur, $new)) {
            sec_log('password_change_fallido', 'Contraseña actual incorrecta', (int)$u['id']);
            flash('La contraseña actual no es correcta.', 'err');
        } else {
            flash('Contraseña cambiada. Cerramos las demás sesiones por seguridad.', 'ok');
        }
        redirect('cuenta.php?tab=seguridad');
    }

    if ($accion === 'cerrar_otra') {
        $token = $_POST['token'] ?? '';
        db()->prepare('DELETE FROM user_sessions WHERE user_id = ? AND token = ?')->execute([$u['id'], $token]);
        flash('Sesión cerrada en ese dispositivo.', 'ok');
        redirect('cuenta.php?tab=seguridad');
    }
    if ($accion === 'cerrar_otras') {
        db()->prepare('DELETE FROM user_sessions WHERE user_id = ? AND token != ?')->execute([$u['id'], session_id()]);
        sec_log('sesiones_cerradas', 'Cerró manualmente las demás sesiones', (int)$u['id']);
        flash('Cerramos las sesiones de los demás dispositivos.', 'ok');
        redirect('cuenta.php?tab=seguridad');
    }

    if ($accion === 'ubicacion') {
        if (!rate_limit('perfil', 15, 600)) { flash('Espera un momento antes de volver a guardar.', 'err'); }
        else {
            $province = trim($_POST['default_province'] ?? '');
            $municipality = trim($_POST['default_municipality'] ?? '');
            $provs = cuba_provinces();
            if ($province !== '' && !isset($provs[$province])) { $province = ''; $municipality = ''; }
            if ($province !== '' && $municipality !== '' && !isset($provs[$province]['municipalities'][$municipality])) {
                $municipality = '';
            }
            db()->prepare('UPDATE users SET default_province = ?, default_municipality = ? WHERE id = ?')
                ->execute([$province ?: null, $municipality ?: null, $u['id']]);
            sec_log('ubicacion_actualizada', 'Ubicación por defecto: ' . province_name($province) . ' / ' . municipality_name($province, $municipality), (int)$u['id']);
            flash('Tu ubicación de búsqueda se guardó. Verás primero las ventas de tu zona.', 'ok');
        }
        redirect('cuenta.php?tab=datos');
    }

    if ($accion === 'banco_guardar') {
        if (!rate_limit('perfil', 15, 600)) { flash('Espera un momento antes de volver a guardar.', 'err'); }
        else {
            $label = trim($_POST['label'] ?? '');
            $bank = trim($_POST['bank_name'] ?? '');
            $acc = trim($_POST['account_number'] ?? '');
            $holder = trim($_POST['holder'] ?? '');
            $phone = trim($_POST['phone'] ?? '');
            $active = isset($_POST['is_active']) ? 1 : 0;
            $accNorm = card16_normalize($acc);
            if (mb_strlen($label) < 3) flash('Pon una etiqueta (ej: "BPA principal").', 'err');
            elseif (mb_strlen($bank) < 3) flash('Escribe el nombre del banco.', 'err');
            elseif (!$accNorm) flash('La tarjeta debe tener exactamente 16 dígitos (acepta espacios si quieres). Ej: 9227 0688 1234 5678.', 'err');
            elseif (mb_strlen($holder) < 3) flash('Escribe el titular de la cuenta.', 'err');
            else {
                db()->prepare('INSERT INTO user_bank_accounts (user_id, label, bank_name, account_number, holder, phone, is_active, created_at) VALUES (?,?,?,?,?,?,?,?)')
                    ->execute([$u['id'], $label, $bank, $accNorm, $holder, $phone ?: null, $active, date('Y-m-d H:i:s')]);
                sec_log('banco_usuario_guardado', 'Cuenta: ' . $label . ' (' . $bank . ')', (int)$u['id']);
                flash('Cuenta bancaria guardada. Tus clientes verán estos datos para transferirte el pago de sus compras.', 'ok');
            }
        }
        redirect('cuenta.php?tab=banco');
    }
    if ($accion === 'banco_eliminar') {
        $id = (int)($_POST['id'] ?? 0);
        db()->prepare('DELETE FROM user_bank_accounts WHERE id = ? AND user_id = ?')->execute([$id, $u['id']]);
        flash('Cuenta bancaria eliminada.', 'ok');
        redirect('cuenta.php?tab=banco');
    }
    if ($accion === 'banco_toggle') {
        $id = (int)($_POST['id'] ?? 0);
        db()->prepare('UPDATE user_bank_accounts SET is_active = 1 - is_active WHERE id = ? AND user_id = ?')->execute([$id, $u['id']]);
        flash('Estado de la cuenta cambiado.', 'ok');
        redirect('cuenta.php?tab=banco');
    }
}

$sessions = [];
try {
    $st = db()->prepare('SELECT * FROM user_sessions WHERE user_id = ? ORDER BY last_seen DESC');
    $st->execute([$u['id']]);
    $sessions = $st->fetchAll();
} catch (Throwable $e) { /* tabla sin crear todavía: la crea ensure_core_tables */ }

$myStore = null;
try {
    $st = db()->prepare('SELECT * FROM stores WHERE owner_id = ? LIMIT 1');
    $st->execute([$u['id']]);
    $myStore = $st->fetch();
} catch (Throwable $e) {}

// Datos bancarios del usuario (tabla opcional: si falla, mostramos vacío)
$misBancos = [];
try {
    $st = db()->prepare('SELECT * FROM user_bank_accounts WHERE user_id = ? ORDER BY is_active DESC, id DESC');
    $st->execute([$u['id']]);
    $misBancos = $st->fetchAll();
} catch (Throwable $e) {}
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('user', 26) ?> Mi Cuenta</h1>
<p class="muted mb">Hola, <?= e($u['name']) ?>.<?php if ($myStore): ?> Tu saldo: <b><?= money($u['balance_cup']) ?></b> · <a href="invertir.php">Ver saldo e inversiones</a><?php else: ?> Si abres tu mini tienda, aquí gestionarás el saldo para pagar su suscripción mensual.<?php endif; ?></p>

<div class="pill-tabs">
  <a href="cuenta.php?tab=datos" class="<?= $tab === 'datos' ? 'on' : '' ?>">Datos personales</a>
  <a href="cuenta.php?tab=banco" class="<?= $tab === 'banco' ? 'on' : '' ?>">Mis datos bancarios<?= $misBancos ? ' (' . count($misBancos) . ')' : '' ?></a>
  <a href="cuenta.php?tab=seguridad" class="<?= $tab === 'seguridad' ? 'on' : '' ?>">Seguridad y sesiones</a>
  <?php if ($myStore): ?><a href="cuenta.php?tab=tienda" class="<?= $tab === 'tienda' ? 'on' : '' ?>">Mi mini tienda</a><?php endif; ?>
</div>

<?php if ($tab === 'datos'): ?>
  <div class="card" style="max-width:560px">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:10px"><?= icon('camera', 20) ?> Mi foto de perfil (avatar)</h2>
    <div class="row" style="gap:18px;align-items:center">
      <?php if (!empty($u['avatar'])): ?>
        <img class="avatar-big" src="<?= e($u['avatar']) ?>" alt="Mi avatar">
      <?php else: ?>
        <span class="avatar-big avatar-letter"><?= e(mb_substr($u['name'], 0, 1)) ?></span>
      <?php endif; ?>
      <div style="flex:1;min-width:220px">
        <form method="post" enctype="multipart/form-data" class="row" style="gap:8px">
          <?= csrf_field() ?>
          <input type="hidden" name="accion" value="avatar">
          <input class="input" style="max-width:280px" type="file" name="avatar_file" accept=".jpg,.jpeg,.png,.webp,.gif" required>
          <button class="btn btn-violet btn-sm" type="submit"><?= icon('save', 15) ?> Subir avatar</button>
        </form>
        <p class="help mt">JPG, PNG, WebP o GIF de hasta <?= MAX_UPLOAD_MB ?> MB. Tu avatar se muestra junto a tu nombre en la barra superior y aquí.</p>
        <?php if (!empty($u['avatar'])): ?>
          <form method="post" class="mt">
            <?= csrf_field() ?>
            <input type="hidden" name="accion" value="avatar_quitar">
            <button class="btn btn-outline btn-sm" type="submit"><?= icon('trash', 14) ?> Quitar avatar</button>
          </form>
        <?php endif; ?>
      </div>
    </div>
  </div>

  <div class="card mt" style="max-width:560px">
    <form method="post" class="form">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="datos">
      <div><label class="f">Nombre</label><input class="input" name="name" value="<?= e($u['name']) ?>" required></div>
      <div><label class="f">Correo electrónico</label><input class="input" type="email" name="email" value="<?= e($u['email']) ?>" required></div>
      <div><label class="f">Teléfono</label><input class="input" name="phone" value="<?= e($u['phone']) ?>" required></div>
      <div><label class="f">Miembro desde</label><input class="input" value="<?= e(fdate($u['created_at'])) ?>" disabled></div>
      <button class="btn btn-violet" type="submit">Guardar datos</button>
    </form>
  </div>

  <div class="card mt" style="max-width:560px">
    <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:6px"><?= icon('map-pin', 20) ?> Mi ubicación de búsqueda</h2>
    <p class="help mb">Elige dónde compras normalmente. En la portada y el catálogo verás primero las ventas de tu municipio, luego de tu provincia y, si no hay, de las provincias cercanas.</p>
    <form method="post" class="form">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="ubicacion">
      <div><label class="f">Provincia</label>
        <select class="input" name="default_province" id="user-province" onchange="fillMunis(this.value, 'user-municipality', {allLabel:'— Toda la provincia —'})">
          <option value="">— Toda Cuba (sin preferencia) —</option>
          <?php foreach (province_options() as $slug => $nm): ?>
            <option value="<?= e($slug) ?>" <?= ($u['default_province'] ?? '') === $slug ? 'selected' : '' ?>><?= e($nm) ?></option>
          <?php endforeach; ?>
        </select>
      </div>
      <div><label class="f">Municipio (opcional)</label>
        <select class="input" name="default_municipality" id="user-municipality">
          <option value="">— Toda la provincia —</option>
        </select>
      </div>
      <button class="btn btn-violet" type="submit"><?= icon('check', 16) ?> Guardar ubicación</button>
    </form>
  </div>
  <script>
  // Selector provincia/municipio: helper global fillMunis() + window.CUBA_MUNIS (footer + app.js).
  const SEL_USER_MUNI = <?= json_encode($u['default_municipality'] ?? '') ?>;
  (function(){ const p = document.getElementById('user-province'); if (p && p.value) fillMunis(p.value, 'user-municipality', {allLabel:'— Toda la provincia —', selected: SEL_USER_MUNI}); })();
  </script>

<?php elseif ($tab === 'seguridad'): ?>
  <div class="grid grid-cols-2">
    <div class="card">
      <h2 style="color:var(--violet-dark);font-size:17px">Cambiar contraseña</h2>
      <p class="help mb">Al cambiarla, se cierran automáticamente las sesiones de los demás dispositivos.</p>
      <form method="post" class="form" style="max-width:none">
        <?= csrf_field() ?>
        <input type="hidden" name="accion" value="password">
        <div><label class="f">Contraseña actual</label><input class="input" type="password" name="current" required></div>
        <div><label class="f">Contraseña nueva (mínimo 8)</label><input class="input" type="password" name="password" minlength="8" required></div>
        <div><label class="f">Repite la nueva</label><input class="input" type="password" name="password2" minlength="8" required></div>
        <button class="btn btn-violet" type="submit">Cambiar contraseña</button>
      </form>
    </div>

    <div class="card">
      <div class="row-between mb">
        <h2 style="color:var(--violet-dark);font-size:17px">Sesiones activas (<?= count($sessions) ?>)</h2>
        <form method="post"><?= csrf_field() ?>
          <input type="hidden" name="accion" value="cerrar_otras">
          <button class="btn btn-red btn-sm" type="submit" onclick="return confirmDel('¿Cerrar las sesiones de TODOS los demás dispositivos?')">Cerrar las demás</button>
        </form>
      </div>
      <div class="table-wrap"><table class="tbl">
        <tr><th>Dispositivo</th><th>Último uso</th><th></th></tr>
        <?php foreach ($sessions as $s): $esActual = $s['token'] === session_id(); ?>
        <tr>
          <td>
            <?= $esActual ? '<span class="badge b-ok">Este dispositivo</span>' : '<span class="badge b-info">Otro dispositivo</span>' ?><br>
            <span class="help"><?= e(mb_substr($s['user_agent'] ?? 'Dispositivo', 0, 60)) ?></span><br>
            <span class="help">IP: <?= e($s['ip']) ?></span>
          </td>
          <td class="muted" style="white-space:nowrap"><?= e(fdate($s['last_seen'])) ?></td>
          <td>
            <?php if (!$esActual): ?>
              <form method="post"><?= csrf_field() ?>
                <input type="hidden" name="accion" value="cerrar_otra">
                <input type="hidden" name="token" value="<?= e($s['token']) ?>">
                <button class="btn btn-outline btn-sm" type="submit">Cerrar</button>
              </form>
            <?php endif; ?>
          </td>
        </tr>
        <?php endforeach; ?>
      </table></div>
    </div>
  </div>

<?php elseif ($tab === 'banco'): ?>
  <div class="grid grid-cols-2">
    <div class="card">
      <h2 style="color:var(--violet-dark);font-size:17px">Añadir cuenta bancaria</h2>
      <p class="help mb">¿Para qué sirven? Cuando vendas en KlikCuba, tus clientes transfieren DIRECTO a estas cuentas el dinero de sus compras. El dinero de tus ventas es tuyo: la plataforma no intermedia el pago, solo cobra la suscripción mensual de la mini tienda.</p>
      <form method="post" class="form" style="max-width:none">
        <?= csrf_field() ?>
        <input type="hidden" name="accion" value="banco_guardar">
        <div><label class="f">Etiqueta *</label>
          <input class="input" name="label" required placeholder="Ej: BPA principal, Bandec, etc."></div>
        <div><label class="f">Banco *</label>
          <input class="input" name="bank_name" required placeholder="Ej: Banco Popular de Ahorro"></div>
        <div><label class="f">Número de tarjeta *</label>
          <input class="input" name="account_number" required inputmode="numeric" pattern="[0-9 ]{16,20}" title="16 dígitos" placeholder="16 dígitos, ej: 9227 0688 1234 5678">
          <p class="help">Las tarjetas bancarias de Cuba tienen <b>16 dígitos</b>. Puedes escribirlos con o sin espacios.</p></div>
        <div><label class="f">Titular *</label>
          <input class="input" name="holder" required placeholder="Nombre completo del dueño de la cuenta"></div>
        <div><label class="f">Teléfono (opcional)</label>
          <input class="input" name="phone" placeholder="Ej: +53 5 123 4567"></div>
        <label class="row" style="gap:8px;align-items:center">
          <input type="checkbox" name="is_active" checked>
          <span>Activa (tus clientes pueden transferir a esta cuenta)</span>
        </label>
        <button class="btn btn-violet" type="submit"><?= icon('save', 16) ?> Guardar cuenta</button>
      </form>
    </div>

    <div class="card">
      <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:10px">Mis cuentas (<?= count($misBancos) ?>)</h2>
      <?php if (!$misBancos): ?>
        <div class="empty"><div class="big"><?= icon('landmark', 44) ?></div>Todavía no has añadido cuentas bancarias.<br><span class="help">Estas son las cuentas donde tus clientes te pagarán por transferencia. Añade al menos una antes de abrir tu mini tienda.</span></div>
      <?php else: foreach ($misBancos as $c): ?>
        <div class="card mt" style="border:1px solid var(--violet-border);padding:12px">
          <div class="row-between">
            <div>
              <b><?= e($c['label']) ?></b>
              <span class="badge <?= $c['is_active'] ? 'b-ok' : 'b-warn' ?>"><?= $c['is_active'] ? 'Activa' : 'Inactiva' ?></span>
            </div>
          </div>
          <div class="row mt" style="gap:12px;flex-wrap:wrap">
            <div><span class="help">Banco:</span><br><b><?= e($c['bank_name']) ?></b></div>
            <div><span class="help">Tarjeta:</span><br><b><?= e(card_format($c['account_number'])) ?></b></div>
            <div><span class="help">Titular:</span><br><b><?= e($c['holder']) ?></b></div>
            <?php if ($c['phone']): ?><div><span class="help">Tel:</span><br><b><?= e($c['phone']) ?></b></div><?php endif; ?>
          </div>
          <div class="row mt" style="gap:6px">
            <form method="post" style="display:inline"><?= csrf_field() ?>
              <input type="hidden" name="accion" value="banco_toggle">
              <input type="hidden" name="id" value="<?= (int)$c['id'] ?>">
              <button class="btn btn-outline btn-sm" type="submit"><?= $c['is_active'] ? 'Desactivar' : 'Activar' ?></button>
            </form>
            <form method="post" style="display:inline"><?= csrf_field() ?>
              <input type="hidden" name="accion" value="banco_eliminar">
              <input type="hidden" name="id" value="<?= (int)$c['id'] ?>">
              <button class="btn btn-red btn-sm" type="submit" onclick="return confirmDel('¿Eliminar esta cuenta bancaria?')"><?= icon('trash', 14) ?> Eliminar</button>
            </form>
          </div>
        </div>
      <?php endforeach; endif; ?>
    </div>
  </div>

<?php else: ?>
  <div class="card">
    <h2 style="color:var(--violet-dark);font-size:17px">Mi mini tienda: <?= e($myStore['name']) ?></h2>
    <div class="row mb"><?= store_status_badge($myStore) ?></div>
    <?php $estado = store_status($myStore); ?>
    <?php if ($estado === 'suspendida'): ?>
      <?php if (empty($myStore['trial_until'])): ?>
      <div class="flash flash-warn">Ya usaste tu prueba gratis al crear tu primera mini tienda (al eliminar una tienda se pierden la prueba y la suscripción pagada). Tus productos no se ven al público hasta que pagues la suscripción de <?= money(SUBSCRIPTION_CUP) ?> al mes desde <a href="suscripcion.php">Suscripción</a>.</div>
      <?php else: ?>
      <div class="flash flash-warn">Tu prueba terminó y la suscripción no está pagada. Tus productos no se ven al público. Paga la suscripción de <?= money(SUBSCRIPTION_CUP) ?> al mes desde <a href="suscripcion.php">Suscripción</a>.</div>
      <?php endif; ?>
    <?php elseif ($estado === 'prueba'): ?>
      <div class="flash flash-info">Estás en la prueba gratis hasta el <b><?= e($myStore['trial_until']) ?></b>. Después, la suscripción cuesta <?= money(SUBSCRIPTION_CUP) ?> al mes y se paga con tu saldo.</div>
    <?php else: ?>
      <div class="flash flash-ok">Suscripción al día hasta el <b><?= e($myStore['subscription_until']) ?></b>. ¡Gracias por apoyar la comunidad!</div>
    <?php endif; ?>
    <div class="row">
      <a class="btn btn-violet" href="vender.php">Ir al panel del vendedor</a>
      <a class="btn btn-outline" href="tienda.php?id=<?= (int)$myStore['id'] ?>">Ver mi tienda</a>
    </div>
  </div>
<?php endif; ?>

<?php include __DIR__ . '/includes/footer.php'; ?>
