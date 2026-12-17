<?php
/** Crear o editar la mini tienda del usuario (gratis, con prueba de 5 días). */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('mi-tienda.php');
$page_title = 'Mi Mini Tienda — ' . SITE_NAME;

$store = null;
try {
    $st = db()->prepare('SELECT * FROM stores WHERE owner_id = ? LIMIT 1');
    $st->execute([$u['id']]);
    $store = $st->fetch();
} catch (Throwable $e) {}

// Datos bancarios del vendedor (obligatorios para vender: así el admin puede pagarte)
$misBancos = [];
try {
    $st = db()->prepare('SELECT * FROM user_bank_accounts WHERE user_id = ?');
    $st->execute([$u['id']]);
    $misBancos = $st->fetchAll();
} catch (Throwable $e) {}
$sinBanco = count($misBancos) === 0;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    if (!rate_limit('tienda', 10, 600)) { flash('Espera un momento.', 'err'); redirect('mi-tienda.php'); }

    // Borrar una foto de la biblioteca (el vendedor libera espacio de su cuota)
    if (isset($_POST['biblio_borrar'])) {
        if (!$store) redirect('mi-tienda.php');
        $path = trim((string)($_POST['path'] ?? ''));
        $row = null;
        if (str_starts_with($path, 'uploads/products/') && !str_contains($path, '..')) {
            $st = db()->prepare('SELECT * FROM media WHERE seller_id = ? AND path = ?');
            $st->execute([$u['id'], $path]);
            $row = $st->fetch();
        }
        if (!$row) { flash('Esa foto ya no está en tu biblioteca.', 'err'); redirect('mi-tienda.php#biblioteca'); }
        $usa = media_product_uses((int)$u['id'], $path);
        if ($usa > 0) {
            flash('No puedes borrar esa foto: la están usando ' . $usa . ($usa === 1 ? ' producto. Quítala primero del producto (Editar → botón ✕ en la foto → Guardar).' : ' productos. Quítalas primero de esos productos (Editar → botón ✕ en la foto → Guardar).'), 'err');
            redirect('mi-tienda.php#biblioteca');
        }
        delete_upload($path);
        db()->prepare('DELETE FROM media WHERE id = ?')->execute([(int)$row['id']]);
        flash('Foto borrada de tu biblioteca. Espacio liberado: ' . fmt_bytes((int)$row['bytes']) . '.', 'ok');
        redirect('mi-tienda.php#biblioteca');
    }

    $name = trim($_POST['name'] ?? '');
    $desc = mb_substr(trim($_POST['description'] ?? ''), 0, 600);
    $province = trim($_POST['province'] ?? '');
    $municipality = trim($_POST['municipality'] ?? '');
    $address = mb_substr(trim($_POST['address'] ?? ''), 0, 240);
    $lat = trim($_POST['lat'] ?? '');
    $lng = trim($_POST['lng'] ?? '');
    // Teléfono de contacto PÚBLICO de la tienda (opcional): lo verán los
    // compradores en la ficha de la tienda para llamar directo al dueño.
    $contactPhone = trim(preg_replace('/[^0-9+\s()\-]/', '', (string)($_POST['contact_phone'] ?? '')));
    $contactPhone = mb_substr($contactPhone, 0, 40);
    $latVal = ($lat !== '' && is_numeric($lat)) ? $lat : null;
    $lngVal = ($lng !== '' && is_numeric($lng)) ? $lng : null;
    // Valida que la provincia y municipio existan en el catálogo de Cuba
    $provs = cuba_provinces();
    if ($province !== '' && !isset($provs[$province])) { $province = ''; $municipality = ''; }
    if ($province !== '' && $municipality !== '' && !isset($provs[$province]['municipalities'][$municipality])) {
        $municipality = '';
    }
    $photo = $store['photo'] ?? null;

    if (isset($_POST['photo_choice'])) {
        $choice = $_POST['photo_choice'];
        if ($choice === 'subida') {
            $up = upload_image($_FILES['photo_file'] ?? [], 'stores');
            if ($up) $photo = $up;
            elseif (!empty($_FILES['photo_file']['name'])) flash('No pudimos subir esa foto: usa JPG, PNG o WebP de hasta ' . MAX_UPLOAD_MB . ' MB.', 'err');
        } elseif (str_starts_with($choice, 'uploads/gallery/')) {
            $photo = $choice;
        }
    }

    if (mb_strlen($name) < 3) {
        flash('El nombre de la tienda necesita al menos 3 letras.', 'err');
    } elseif ($province === '') {
        flash('Selecciona la provincia donde está ubicada tu tienda (necesario para que te encuentren los compradores de tu zona).', 'err');
    } elseif ($contactPhone !== '' && mb_strlen(preg_replace('/[^0-9]/', '', $contactPhone)) < 8) {
        flash('El teléfono de contacto necesita al menos 8 números (o déjalo vacío si prefieres no mostrarlo).', 'err');
    } else {
        // Datos bancarios obligatorios si el usuario todavía no tiene ninguna cuenta
        $bancoOk = true;
        if ($sinBanco) {
            $bLabel = trim($_POST['bank_label'] ?? '');
            $bBank = trim($_POST['bank_name'] ?? '');
            $bAcc = trim($_POST['bank_account'] ?? '');
            $bHolder = trim($_POST['bank_holder'] ?? '');
            $bPhone = trim($_POST['bank_phone'] ?? '');
            $bAccNorm = card16_normalize($bAcc);
            if (mb_strlen($bLabel) < 3 || mb_strlen($bBank) < 3 || !$bAccNorm || mb_strlen($bHolder) < 3) {
                flash('Tus datos bancarios son obligatorios: etiqueta, banco, tarjeta de 16 dígitos y titular. Con ellos tus clientes te transfieren DIRECTO el dinero de sus compras.', 'err');
                $bancoOk = false;
            }
        }
        if ($bancoOk) {
            if ($sinBanco) {
                db()->prepare('INSERT INTO user_bank_accounts (user_id, label, bank_name, account_number, holder, phone, is_active, created_at) VALUES (?,?,?,?,?,?,1,?)')
                    ->execute([$u['id'], $bLabel, $bBank, $bAccNorm, $bHolder, $bPhone ?: null, date('Y-m-d H:i:s')]);
                sec_log('banco_usuario_guardado', 'Cuenta al crear tienda: ' . $bLabel . ' (' . $bBank . ')', (int)$u['id']);
            }
            if ($store) {
                db()->prepare('UPDATE stores SET name = ?, description = ?, photo = ?, province = ?, municipality = ?, address = ?, lat = ?, lng = ?, contact_phone = ? WHERE id = ?')
                    ->execute([$name, $desc, $photo, $province, $municipality, $address ?: null, $latVal, $lngVal, $contactPhone !== '' ? $contactPhone : null, $store['id']]);
                flash('Datos de tu tienda actualizados.', 'ok');
            } else {
            $slug = slug($name);
            $st2 = db()->prepare('SELECT id FROM stores WHERE slug = ?');
            $st2->execute([$slug]);
            if ($st2->fetch()) $slug .= '-' . bin2hex(random_bytes(2));
            $esAdmin = ($u['role'] ?? '') === 'admin';
            // La prueba gratis de 5 días solo se concede UNA VEZ por usuario.
            // Si ya creó una mini tienda antes (la borró y perdió la prueba y la
            // suscripción pagada), la nueva tienda abre SUSPENDIDA hasta pagar la
            // suscripción desde el primer día. Los administradores están exentos.
            $yaUsoPrueba = user_trial_used((int)$u['id']);
            $trial = $yaUsoPrueba ? null : date('Y-m-d', time() + TRIAL_DAYS * 86400);
            $adminExempt = $esAdmin ? 1 : 0;
            db()->prepare('INSERT INTO stores (owner_id, name, slug, description, photo, province, municipality, address, lat, lng, contact_phone, trial_until, subscription_until, admin_exempt, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,NULL,?,?,?)')
                ->execute([$u['id'], $name, $slug, $desc, $photo, $province, $municipality, $address ?: null, $latVal, $lngVal, $contactPhone !== '' ? $contactPhone : null, $trial, $adminExempt, date('Y-m-d H:i:s')]);
            // La prueba queda marcada como usada desde la PRIMERA tienda del usuario
            if (!$esAdmin) mark_trial_used((int)$u['id']);
            // Si ya es admin no le bajamos el rol; si era cliente, pasa a vendedor
            if (!$esAdmin) {
                try {
                    db()->prepare("UPDATE users SET role = 'seller' WHERE id = ?")->execute([$u['id']]);
                } catch (Throwable $e) {
                    // La tienda YA está creada: un fallo aquí nunca puede dar pantalla de error
                }
            }
            // Avisos por notificación interna. Todo el bloque va en try/catch:
            // la tienda YA está creada en la base de datos, así que un fallo de
            // correo o de notificación nunca puede dar pantalla de error aquí
            // (antes un fallo aquí dejaba la tienda creada y el usuario veía un
            // error al crearla; al refrescar, la tienda aparecía bien).
            try {
                if ($esAdmin) {
                    notify((int)$u['id'], '¡Tu mini tienda está abierta!', 'Como administrador, tu tienda está exenta del pago de suscripción mensual. Publica productos y empieza a vender.', 'vender.php');
                } elseif ($yaUsoPrueba) {
                    notify((int)$u['id'], '¡Tu mini tienda está abierta, pero está suspendida!', 'Ya usaste tu prueba gratis de ' . TRIAL_DAYS . ' días al crear tu primera mini tienda, así que esta no tiene otra prueba: paga la suscripción de ' . money(SUBSCRIPTION_CUP) . ' al mes con tu saldo desde Suscripción para que el público vea tus productos.', 'suscripcion.php');
                } else {
                    notify((int)$u['id'], '¡Tu mini tienda está abierta!', 'Tienes ' . TRIAL_DAYS . ' días de prueba gratis (hasta el ' . $trial . '). Publica productos y empieza a vender. Después, la suscripción cuesta ' . money(SUBSCRIPTION_CUP) . ' al mes.', 'vender.php');
                }
                $stAdm = db()->prepare("SELECT id FROM users WHERE role = 'admin' AND id != ?");
                $stAdm->execute([$u['id']]);
                foreach ($stAdm->fetchAll() as $adm) {
                    notify((int)$adm['id'], 'Nueva mini tienda', $u['name'] . ' abrió la tienda «' . $name . '» en ' . province_name($province) . (municipality_name($province, $municipality) !== '—' ? ', ' . municipality_name($province, $municipality) : '') . ($esAdmin ? ' (admin, exenta de suscripción)' : ($yaUsoPrueba ? ' (sin prueba gratis: ya la usó antes)' : ' (prueba hasta ' . $trial . ')')) . '.', 'admin/tiendas.php');
                }
            } catch (Throwable $e) {
                sec_log('aviso_tienda_fallo', 'La tienda se creó pero falló un aviso: ' . $e->getMessage(), (int)$u['id']);
            }
            sec_log('tienda_creada', 'Nueva mini tienda: ' . $name . ' en ' . $province . ($esAdmin ? ' (admin exenta)' : ($yaUsoPrueba ? ' (sin prueba, ya usada antes)' : '')), (int)$u['id']);
            flash('¡Tu mini tienda está abierta! ' . (!$esAdmin && $yaUsoPrueba ? 'Ojo: como ya usaste tu prueba gratis antes, esta tienda abre SUSPENDIDA — paga la suscripción en <a href="suscripcion.php">Suscripción</a> para que el público la vea.' : 'Ahora publica tu primer producto.'), 'ok');
            redirect('vender.php');
        }
        redirect('mi-tienda.php');
        }
    }
}

// Pre-selección para el formulario (lo que vino del POST o lo guardado)
$formProv = $_POST['province'] ?? ($store['province'] ?? '');
$formMuni = $_POST['municipality'] ?? ($store['municipality'] ?? '');
$formAddress = $_POST['address'] ?? ($store['address'] ?? '');
$formLat = $_POST['lat'] ?? ($store['lat'] ?? '');
$formLng = $_POST['lng'] ?? ($store['lng'] ?? '');
$mapCenter = $formProv ? province_center($formProv) : ['lat' => 21.5, 'lng' => -77.7];

$galeria = array_slice(gallery_photos(), 0, 24);
include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('store', 26) ?> <?= $store ? 'Editar mi mini tienda' : 'Abrir mi mini tienda' ?></h1>

<?php if ($store): ?>
  <div class="flash flash-info mb">Ya tienes tu mini tienda «<b><?= e($store['name']) ?></b>». Cada usuario puede tener <b>una sola tienda</b>: aquí puedes editarla, cambiar la foto, la ubicación o los datos bancarios. Para abrir otra distinta, primero elimina esta desde el panel del vendedor.</div>
<?php else: ?>
  <?php if (user_trial_used((int)$u['id'])): ?>
  <div class="flash flash-warn mb">Al abrir esta tienda <b>no tienes otra prueba gratis</b>: ya usaste tus <?= TRIAL_DAYS ?> días al crear tu primera mini tienda (al borrar una tienda se pierden la prueba y la suscripción pagada). La tienda abre <b>suspendida</b>: paga la suscripción de <b><?= money(SUBSCRIPTION_CUP) ?> al mes</b> con tu saldo desde <a href="suscripcion.php">Suscripción</a> (acredita saldo invirtiendo desde <a href="invertir.php">Saldo e inversiones</a>). Cada usuario puede tener <b>una sola mini tienda</b>.</div>
  <?php else: ?>
  <div class="flash flash-info mb">¡Es gratis! Al abrirla tienes <b><?= TRIAL_DAYS ?> días de prueba</b> para publicar y vender. Después la suscripción cuesta <b><?= money(SUBSCRIPTION_CUP) ?> al mes</b> (se paga con tu saldo, que acreditas invirtiendo desde <a href="invertir.php">Saldo e inversiones</a>). Ojo: si <b>eliminas</b> esta tienda y creas otra, la nueva <b>ya no tendrá días gratis</b> — tendrás que pagar la suscripción desde el primer día. Cada usuario puede tener <b>una sola mini tienda</b>.</div>
  <?php endif; ?>
<?php endif; ?>

<div class="card" style="max-width:640px">
  <form method="post" class="form form-wide" enctype="multipart/form-data">
    <?= csrf_field() ?>
    <div><label class="f">Nombre de la tienda *</label>
      <input class="input" name="name" required value="<?= e($store['name'] ?? '') ?>" placeholder="Ej: Cosas de María"></div>
    <div><label class="f">Descripción</label>
      <textarea class="input" name="description" placeholder="¿Qué vendes? ¿Cómo entregas? ¿Horarios?"><?= e($store['description'] ?? '') ?></textarea></div>

    <!-- Teléfono de contacto público: el comprador lo ve en la ficha de la tienda -->
    <div><label class="f"><?= icon('phone', 16) ?> Teléfono de contacto de la tienda (opcional)</label>
      <input class="input" name="contact_phone" inputmode="tel" value="<?= e($_POST['contact_phone'] ?? ($store['contact_phone'] ?? '')) ?>" placeholder="Ej: +53 5 123 4567">
      <p class="help">Si lo pones, los compradores verán un botón «Llamar» en tu tienda y en tus productos para contactarte directo. Déjalo vacío si prefieres no mostrarlo. Se puede cambiar aquí cuando quieras.</p></div>

    <div class="row" style="gap:12px;align-items:flex-start">
      <div style="flex:1;min-width:200px">
        <label class="f">Provincia donde está tu tienda *</label>
        <select class="input" name="province" id="store-province" required onchange="fillMunis(this.value, 'store-municipality', {allLabel:'— Cualquiera de la provincia —'}); recentrarMapaTienda()">
          <option value="">— Selecciona tu provincia —</option>
          <?php foreach (province_options() as $slug => $nm): ?>
            <option value="<?= e($slug) ?>" <?= $formProv === $slug ? 'selected' : '' ?>><?= e($nm) ?></option>
          <?php endforeach; ?>
        </select>
      </div>
      <div style="flex:1;min-width:200px">
        <label class="f">Municipio (opcional)</label>
        <select class="input" name="municipality" id="store-municipality">
          <option value="">— Cualquiera de la provincia —</option>
        </select>
      </div>
    </div>
    <p class="help">Tu tienda aparece primero en las búsquedas de quienes están en tu municipio y provincia. Si en tu zona no hay ventas, el sistema busca en las provincias cercanas.</p>

    <!-- Ubicación exacta de la tienda en el mapa (para que compradores y mensajeros la encuentren) -->
    <div>
      <label class="f">Dirección de la tienda (calle, número, reparto)</label>
      <input class="input" name="address" value="<?= e($formAddress) ?>" placeholder="Ej: Calle 23, No 45, entre 1ra y 3ra, Vedado">
    </div>
    <div>
      <label class="f"><?= icon('map-pin', 16) ?> Ubicación exacta de tu tienda en el mapa</label>
      <div id="mapa-tienda" style="height:280px;border-radius:10px;overflow:hidden;border:1px solid var(--violet-border)"></div>
      <p class="help">Arrastra el marcador 📍 hasta la puerta de tu tienda. Así los compradores y el mensajero la encontrarán fácil.</p>
      <input type="hidden" name="lat" id="store_lat" value="<?= e($formLat) ?>">
      <input type="hidden" name="lng" id="store_lng" value="<?= e($formLng) ?>">
      <a id="gmaps-link-tienda" href="https://www.google.com/maps" target="_blank" rel="noopener" class="btn btn-outline btn-sm mt" style="display:none"><?= icon('map-pin', 14) ?> Ver en Google Maps</a>
    </div>

    <?php if ($sinBanco): ?>
      <!-- Datos bancarios obligatorios para poder venderte -->
      <div class="flash flash-warn">Para poder <b>pagarte tus ventas</b>, necesitamos tus datos bancarios. Es obligatorio y solo los verá el administrador.</div>
      <div class="row" style="gap:12px">
        <div style="flex:1;min-width:180px"><label class="f">Etiqueta de tu cuenta *</label>
          <input class="input" name="bank_label" required value="<?= e($_POST['bank_label'] ?? 'Principal') ?>" placeholder="Ej: BPA principal"></div>
        <div style="flex:1;min-width:180px"><label class="f">Banco *</label>
          <input class="input" name="bank_name" required value="<?= e($_POST['bank_name'] ?? '') ?>" placeholder="Ej: Banco Popular de Ahorro"></div>
      </div>
      <div class="row" style="gap:12px">
        <div style="flex:1;min-width:180px"><label class="f">Número de tarjeta *</label>
          <input class="input" name="bank_account" required inputmode="numeric" pattern="[0-9 ]{16,20}" title="16 dígitos" value="<?= e($_POST['bank_account'] ?? '') ?>" placeholder="16 dígitos, ej: 9227 0688 1234 5678"></div>
        <div style="flex:1;min-width:180px"><label class="f">Titular *</label>
          <input class="input" name="bank_holder" required value="<?= e($_POST['bank_holder'] ?? '') ?>" placeholder="Dueño de la cuenta"></div>
      </div>
      <p class="help">La tarjeta bancaria cubana tiene <b>16 dígitos</b>. Tus clientes transferirán DIRECTO a esta tarjeta cuando te compren: no hay intermediario.</p>
      <div><label class="f">Teléfono de la cuenta (opcional)</label>
        <input class="input" name="bank_phone" value="<?= e($_POST['bank_phone'] ?? '') ?>" placeholder="Ej: +53 5 123 4567"></div>
    <?php else: ?>
      <div class="flash flash-ok">Cobrarás tus ventas con <?= count($misBancos) ?> cuenta(s) bancaria(s) guardada(s). Gestiónalas en <a href="cuenta.php?tab=banco">Mi Cuenta → Mis datos bancarios</a>.</div>
    <?php endif; ?>

    <div>
      <label class="f">Foto / logo de la tienda</label>
      <input type="hidden" name="photo_choice" id="photo_choice" value="<?= $store ? e($store['photo']) : '' ?>">
      <div class="row">
        <label class="btn btn-outline" for="photo_file" style="cursor:pointer;font-weight:600">Subir una foto</label>
        <input class="input" style="width:auto" type="file" name="photo_file" id="photo_file" accept=".jpg,.jpeg,.png,.webp,.gif">
      </div>
      <p class="help mb">O elige una de la galería incluida (toca la foto):</p>
      <div class="photo-pick">
        <?php foreach ($galeria as $i => $g): ?>
          <img src="<?= e($g) ?>" data-src="<?= e($g) ?>" onclick="
            document.getElementById('photo_choice').value='<?= e($g) ?>';
            document.querySelectorAll('.photo-pick img').forEach(function(x){x.classList.remove('on')});
            this.classList.add('on');
          " <?= $store && $store['photo'] === $g ? 'class="on"' : '' ?> alt="">
        <?php endforeach; ?>
      </div>
    </div>
    <button class="btn btn-violet" type="submit"><?= $store ? 'Guardar cambios' : icon('store', 18) . ' Abrir mi mini tienda gratis' ?></button>
    <?php if ($store): ?><a class="btn btn-outline" href="tienda.php?id=<?= (int)$store['id'] ?>">Ver mi tienda</a><?php endif; ?>
  </form>
</div>

<?php if ($store):
  media_ensure();
  $biblio = media_list((int)$u['id']);
  $biblioUsado = media_used_bytes((int)$u['id']);
  $biblioCuota = media_quota_bytes();
  $biblioPct = min(100, (int)round($biblioUsado / max(1, $biblioCuota) * 100));
  $biblioUsos = [];
  foreach ($biblio as $b) $biblioUsos[$b['path']] = media_product_uses((int)$u['id'], $b['path']);
?>
<div class="card" id="biblioteca">
  <h2 style="margin-top:0"><?= icon('camera', 20) ?> Biblioteca de fotos</h2>
  <p class="help">Las fotos que subes para tus productos se quedan guardadas aquí aunque borres un producto, y al publicar puedes reutilizarlas sin volver a subirlas (no gastan espacio de nuevo). Tienes guardado <b><?= fmt_bytes($biblioUsado) ?></b> de un máximo de <b><?= fmt_bytes($biblioCuota) ?></b> por tienda. Cuando llegues al tope, borra aquí las fotos que ya no uses para poder subir nuevas.</p>
  <div class="quota-bar" role="progressbar" aria-valuenow="<?= $biblioPct ?>" aria-valuemin="0" aria-valuemax="100"><div class="quota-fill" style="width:<?= $biblioPct ?>%"></div></div>
  <p class="help mb"><?= $biblioPct ?>% de tu espacio usado<?= $biblioPct >= 100 ? ' — ¡límite alcanzado! Borra fotos para poder subir nuevas.' : '' ?></p>
  <?php if (!$biblio): ?>
    <p class="help">Todavía no tienes fotos guardadas: se guardan solas cuando subes fotos al publicar un producto.</p>
  <?php else: ?>
  <div class="medialib-grid">
    <?php foreach ($biblio as $b): $usos = (int)($biblioUsos[$b['path']] ?? 0); ?>
      <figure class="ml-card">
        <img src="<?= e($b['path']) ?>" loading="lazy" alt="foto guardada">
        <figcaption>
          <span class="ml-size"><?= fmt_bytes((int)$b['bytes']) ?></span>
          <?php if ($usos > 0): ?>
            <span class="ml-badge" title="La están usando <?= $usos ?> producto(s)">En uso (<?= $usos ?>)</span>
          <?php else: ?>
            <form method="post" class="ml-del" onsubmit="return confirm('¿Borrar esta foto de tu biblioteca? Liberas <?= fmt_bytes((int)$b['bytes']) ?> de espacio.')">
              <input type="hidden" name="csrf" value="<?= e(csrf_token()) ?>">
              <input type="hidden" name="biblio_borrar" value="1">
              <input type="hidden" name="path" value="<?= e($b['path']) ?>">
              <button class="btn btn-sm btn-danger" type="submit"><?= icon('trash', 13) ?> Borrar</button>
            </form>
          <?php endif; ?>
        </figcaption>
      </figure>
    <?php endforeach; ?>
  </div>
  <?php endif; ?>
</div>
<?php endif; ?>
<script>
// Selector provincia/municipio: helper global fillMunis() + window.CUBA_MUNIS (footer + app.js).
const SELECTED_MUNI = <?= json_encode($formMuni) ?>;
// Al cargar, llena los municipios de la provincia ya elegida
(function(){
  const p = document.getElementById('store-province');
  if (p && p.value) fillMunis(p.value, 'store-municipality', {allLabel:'— Cualquiera de la provincia —', selected: SELECTED_MUNI});
})();
document.getElementById('photo_file').addEventListener('change', function () {
  if (this.value) document.getElementById('photo_choice').value = 'subida';
});
</script>

<!-- Mapa para ubicar la tienda (Leaflet + OpenStreetMap, sin API key) -->
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
        integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script>
const TIENDA_CENTER = <?= json_encode($mapCenter) ?>;
const TIENDA_INIT_LAT = <?= json_encode($formLat) ?>;
const TIENDA_INIT_LNG = <?= json_encode($formLng) ?>;
const PROV_CENTER = <?= json_encode(array_map(fn($p) => ['lat'=>$p['lat'],'lng'=>$p['lng']], cuba_provinces())) ?>;

let mapaTienda, marcadorTienda;
function initMapaTienda() {
  const start = (TIENDA_INIT_LAT !== '' && TIENDA_INIT_LNG !== '') ? [parseFloat(TIENDA_INIT_LAT), parseFloat(TIENDA_INIT_LNG)] : [TIENDA_CENTER.lat, TIENDA_CENTER.lng];
  mapaTienda = L.map('mapa-tienda').setView(start, 13);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '© OpenStreetMap'
  }).addTo(mapaTienda);
  marcadorTienda = L.marker(start, { draggable: true }).addTo(mapaTienda);
  marcadorTienda.on('dragend', function(e) {
    const ll = e.target.getLatLng();
    guardaCoordsTienda(ll.lat, ll.lng);
  });
  mapaTienda.on('click', function(e) {
    marcadorTienda.setLatLng(e.latlng);
    guardaCoordsTienda(e.latlng.lat, e.latlng.lng);
  });
  if (TIENDA_INIT_LAT !== '' && TIENDA_INIT_LNG !== '') guardaCoordsTienda(parseFloat(TIENDA_INIT_LAT), parseFloat(TIENDA_INIT_LNG));
  setTimeout(function(){ if (mapaTienda) mapaTienda.invalidateSize(); }, 200);
}
function guardaCoordsTienda(lat, lng) {
  document.getElementById('store_lat').value = lat.toFixed(6);
  document.getElementById('store_lng').value = lng.toFixed(6);
  const link = document.getElementById('gmaps-link-tienda');
  link.href = 'https://www.google.com/maps/search/?api=1&query=' + lat.toFixed(6) + ',' + lng.toFixed(6);
  link.style.display = 'inline-flex';
}
function recentrarMapaTienda() {
  const prov = document.getElementById('store-province').value;
  if (!prov || !mapaTienda) return;
  const c = PROV_CENTER[prov];
  if (c) { mapaTienda.setView([c.lat, c.lng], 12); }
}
initMapaTienda();
</script>

<?php include __DIR__ . '/includes/footer.php'; ?>
