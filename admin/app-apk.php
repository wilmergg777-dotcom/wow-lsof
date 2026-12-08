<?php
/**
 * Admin: App Android (gestión de la APK)
 * ---------------------------------------
 * Aquí el administrador puede:
 *  - ver la APK que hay ahora mismo (versión, tamaño, fecha),
 *  - subir una APK nueva (sustituye la anterior),
 *  - cambiar el número de versión que se muestra a los usuarios,
 *  - descargar la APK actual,
 *  - ver cuántas descargas ha habido.
 *
 * La APK se guarda en /apk/klikcuba-tienda.apk (se crea el dir si no existe).
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
$page_title = 'App Android — Administración';

$apkDir = __DIR__ . '/../apk';
$apkFile = $apkDir . '/klikcuba-tienda.apk';
$apkVersion = setting_get('app_version', '1.0');
$apkCode = trim((string) setting_get('app_version_code', ''));
if ($apkCode === '') {
    // Sugerencia derivada de la versión: "1.3" -> 103 (la APK compara este número)
    if (preg_match('/^(\d+)\.(\d+)/', $apkVersion, $m)) $apkCode = (string)(((int)$m[1]) * 100 + (int)$m[2]);
}
$descargas = (int) setting_get('app_descargas', '0');

if (!is_dir($apkDir)) @mkdir($apkDir, 0775, true);

// ---- Procesar acciones ----
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? '';

    if ($accion === 'subir') {
        // Subir APK nueva
        if (empty($_FILES['apkfile']) || $_FILES['apkfile']['error'] !== UPLOAD_ERR_OK) {
            $code = $_FILES['apkfile']['error'] ?? -1;
            $msgs = [
                UPLOAD_ERR_INI_SIZE   => 'El archivo es más grande de lo que permite el servidor (php.ini).',
                UPLOAD_ERR_FORM_SIZE  => 'El archivo es más grande del límite del formulario.',
                UPLOAD_ERR_PARTIAL    => 'La subida se interrumpió a medias.',
                UPLOAD_ERR_NO_FILE    => 'No seleccionaste ningún archivo.',
            ];
            flash($msgs[$code] ?? 'Error al subir el archivo (código ' . $code . ').', 'err');
        } else {
            $f = $_FILES['apkfile'];
            // Validar: extensión .apk, tamaño razonable (máx 100 MB), tipo MIME
            $ext = strtolower(pathinfo($f['name'], PATHINFO_EXTENSION));
            $mime = function_exists('mime_content_type') ? mime_content_type($f['tmp_name']) : '';
            $okExt = $ext === 'apk';
            $okMime = $mime === 'application/vnd.android.package-archive' || $mime === 'application/zip' || $mime === '';
            $okSize = $f['size'] > 0 && $f['size'] <= 100 * 1024 * 1024;
            if (!$okExt) {
                flash('El archivo debe tener extensión .apk', 'err');
            } elseif (!$okMime) {
                flash('El archivo no parece un APK válido (tipo MIME: ' . e($mime) . ').', 'err');
            } elseif (!$okSize) {
                flash('El APK pesa más de 100 MB o está vacío.', 'err');
            } else {
                // Mover con nombre fijo
                if (move_uploaded_file($f['tmp_name'], $apkFile)) {
                    // Actualizar versión si se indicó
                    $nv = trim($_POST['version'] ?? '');
                    if ($nv !== '') {
                        setting_set('app_version', $nv);
                        $apkVersion = $nv;
                    }
                    // Código de versión entero (opcional): la APK lo usa para
                    // detectar que existe una actualización y avisar al usuario
                    $nc = trim($_POST['version_code'] ?? '');
                    if ($nc !== '' && preg_match('/^\d+$/', $nc)) {
                        setting_set('app_version_code', $nc);
                        $apkCode = $nc;
                    }
                    sec_log('apk_subida', 'APK nueva subida: ' . basename($f['name']) . ' (' . round($f['size']/1024/1024, 2) . ' MB)', (int)$admin['id']);
                    flash('APK actualizada correctamente. Los usuarios ya pueden descargarla desde "App Android".', 'ok');
                    redirect('app-apk.php');
                } else {
                    flash('No se pudo guardar el APK en el servidor (revisa permisos de la carpeta apk/).', 'err');
                }
            }
        }
    }

    if ($accion === 'descargar') {
        if (is_file($apkFile)) {
            $nombre = 'klikcuba-tienda-v' . $apkVersion . '.apk';
            header('Content-Type: application/vnd.android.package-archive');
            header('Content-Disposition: attachment; filename="' . $nombre . '"');
            header('Content-Length: ' . filesize($apkFile));
            readfile($apkFile);
            exit;
        }
        flash('No hay APK para descargar.', 'err');
        redirect('app-apk.php');
    }

    if ($accion === 'version') {
        $nv = trim($_POST['version'] ?? '');
        if ($nv === '') {
            flash('Escribe un número de versión (ej: 1.1).', 'err');
        } else {
            setting_set('app_version', $nv);
            $apkVersion = $nv;
            // Código entero opcional que la APK compara para avisar actualización
            $nc = trim($_POST['version_code'] ?? '');
            if ($nc !== '' && preg_match('/^\d+$/', $nc)) {
                setting_set('app_version_code', $nc);
                $apkCode = $nc;
            }
            flash('Versión actualizada a ' . e($nv) . '.', 'ok');
            redirect('app-apk.php');
        }
    }

    if ($accion === 'reset_descargas') {
        setting_set('app_descargas', '0');
        flash('Contador de descargas reiniciado a 0.', 'info');
        redirect('app-apk.php');
    }
}

$hayApk = is_file($apkFile);
$apkSize = $hayApk ? filesize($apkFile) : 0;
$apkMtime = $hayApk ? filemtime($apkFile) : 0;

include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)">📱 App Android de KlikCuba</h1>
<p class="muted mb">Gestiona la APK que los usuarios descargan desde la página <a href="../descargar-app.php" target="_blank">"App Android"</a> de la tienda.</p>

<!-- Estado actual -->
<div class="card mb" style="display:flex;align-items:center;gap:16px;flex-wrap:wrap;justify-content:space-between">
  <div>
    <div style="font-size:15px;font-weight:700;color:var(--violet-dark)">APK actual</div>
    <?php if ($hayApk): ?>
      <div class="mt" style="display:flex;gap:12px;flex-wrap:wrap;align-items:center">
        <span class="badge b-ok">Disponible</span>
        <span class="muted">Versión <b><?= e($apkVersion) ?></b></span>
        <span class="muted">Código: <b><?= e($apkCode ?: '—') ?></b></span>
        <span class="muted"><?= round($apkSize/1024/1024, 2) ?> MB</span>
        <span class="muted">Subida: <?= e(date('d/m/Y H:i', $apkMtime)) ?></span>
        <span class="muted">Descargas: <b><?= $descargas ?></b></span>
      </div>
    <?php else: ?>
      <div class="mt"><span class="badge b-err">No hay APK</span> <span class="muted">Sube una APK abajo para que los usuarios puedan descargarla.</span></div>
    <?php endif; ?>
  </div>
  <?php if ($hayApk): ?>
  <form method="post">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="descargar">
    <button class="btn btn-outline" type="submit">Descargar APK actual</button>
  </form>
  <?php endif; ?>
</div>

<!-- Subir APK nueva -->
<div class="card" style="max-width:680px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px">Subir APK nueva</h2>
  <p class="help mb">Selecciona el archivo <code>.apk</code> compilado y pulsa "Subir". Sustituye a la anterior. Máximo 100 MB.</p>
  <form method="post" enctype="multipart/form-data" class="form">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="subir">
    <div>
      <label class="f">Archivo APK (.apk) *</label>
      <input class="input" type="file" name="apkfile" accept=".apk,application/vnd.android.package-archive" required style="padding:8px">
    </div>
    <div>
      <label class="f">Versión (opcional, se muestra a los usuarios)</label>
      <input class="input" name="version" placeholder="ej: 1.1" value="<?= e($apkVersion) ?>" style="max-width:160px">
      <p class="help">Cámbialo cada vez que subas una versión nueva para que los usuarios sepan cuál tienen.</p>
    </div>
    <div>
      <label class="f">Código de versión (opcional, entero que crece: 102, 103, 104…)</label>
      <input class="input" name="version_code" inputmode="numeric" pattern="[0-9]*" placeholder="ej: 103" value="<?= e($apkCode) ?>" style="max-width:160px">
      <p class="help">La APK lo compara con su número interno: si el de aquí es mayor, le avisa al usuario que hay actualización. Si lo dejas vacío se calcula solo desde la versión (1.3 → 103).</p>
    </div>
    <button class="btn btn-violet" type="submit"><?= icon('save', 16) ?> Subir APK</button>
  </form>
</div>

<!-- Cambiar versión / resetear contador -->
<div class="card mt" style="max-width:680px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px">Otras acciones</h2>
  <div class="row" style="gap:24px;flex-wrap:wrap">
    <form method="post" class="form" style="flex:1;min-width:220px">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="version">
      <div><label class="f">Cambiar solo la versión</label>
        <input class="input" name="version" value="<?= e($apkVersion) ?>" style="max-width:160px">
        <input class="input mt" name="version_code" inputmode="numeric" pattern="[0-9]*" placeholder="Código (ej: <?= e($apkCode ?: '103') ?>)" value="<?= e($apkCode) ?>" style="max-width:160px">
      </div>
      <button class="btn btn-outline btn-sm mt" type="submit" style="margin-top:8px">Guardar versión</button>
    </form>
    <form method="post" onsubmit="return confirm('¿Reiniciar el contador de descargas a 0?')" style="flex:1;min-width:220px">
      <?= csrf_field() ?>
      <input type="hidden" name="accion" value="reset_descargas">
      <div style="font-size:14px;margin-bottom:8px">Contador de descargas: <b><?= $descargas ?></b></div>
      <button class="btn btn-outline btn-sm" type="submit">Reiniciar contador</button>
    </form>
  </div>
</div>

<!-- Notas -->
<div class="card mt" style="max-width:680px">
  <h2 style="color:var(--violet-dark);font-size:18px;margin-bottom:6px">Notas</h2>
  <ul class="help" style="line-height:1.8">
    <li>La APK se guarda en <code>apk/klikcuba-tienda.apk</code> dentro de la tienda.</li>
    <li>Los usuarios la descargan desde <a href="../descargar-app.php" target="_blank">descargar-app.php</a>.</li>
    <li>Para que la nueva versión se instale encima de la anterior, <b>el certificado de firma debe ser el mismo</b>. Si cambias de keystore, los usuarios tendrán que desinstalar la app vieja antes.</li>
    <li>La página pública ya trae instrucciones de instalación para el usuario.</li>
  </ul>
</div>
