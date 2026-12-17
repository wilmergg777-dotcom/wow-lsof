<?php
/** Publicar o editar un producto de la mini tienda (con fotos y precio en CUP). */
require_once __DIR__ . '/includes/auth.php';
$u = require_seller();
$page_title = 'Publicar producto — ' . SITE_NAME;

$st = db()->prepare('SELECT * FROM stores WHERE owner_id = ? LIMIT 1');
$st->execute([$u['id']]);
$store = $st->fetch();
if (!$store) { flash('Primero crea tu mini tienda.', 'info'); redirect('mi-tienda.php'); }
media_ensure(); // crea/actualiza la biblioteca de fotos (idempotente)

$editing = null;
$pid = (int)($_GET['id'] ?? 0);
if ($pid) {
    $st = db()->prepare('SELECT * FROM products WHERE id = ? AND store_id = ?');
    $st->execute([$pid, $store['id']]);
    $editing = $st->fetch();
    if (!$editing && $u['role'] === 'admin') {
        $st = db()->prepare('SELECT * FROM products WHERE id = ?');
        $st->execute([$pid]);
        $editing = $st->fetch();
    }
    if (!$editing) { flash('No encontramos ese producto en tu tienda.', 'err'); redirect('mis-productos.php'); }
}

$cats = db()->query('SELECT * FROM categories ORDER BY id')->fetchAll();
$galeria = gallery_photos();
$existing = $editing ? photos_of($editing['photos']) : [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    if (!rate_limit('publicar', 30, 600)) { flash('Demasiadas publicaciones seguidas. Espera un momento.', 'err'); redirect('publicar.php'); }

    $title = trim($_POST['title'] ?? '');
    $desc = mb_substr(trim($_POST['description'] ?? ''), 0, 2000);
    $price = (int)($_POST['price_cup'] ?? 0);
    $oldPrice = (int)($_POST['old_price_cup'] ?? 0);
    $currency = in_array($_POST['currency'] ?? '', ['CUP', 'USD', 'ZEL'], true) ? $_POST['currency'] : 'CUP';
    $paymentMethod = in_array($_POST['payment_method'] ?? '', ['efectivo', 'transferencia', 'ambos'], true)
        ? $_POST['payment_method'] : 'efectivo';
    $stock = max(0, (int)($_POST['stock'] ?? 0));
    $catId = (int)($_POST['category_id'] ?? 0) ?: null;

    // Fotos: las elegidas (JSON) + las subidas ahora
    $photos = [];
    $chosen = json_decode($_POST['photos'] ?? '[]', true);
    if (is_array($chosen)) {
        foreach ($chosen as $c) {
            $c = trim((string)$c);
            if (str_starts_with($c, 'uploads/') && !str_contains($c, '..') && file_exists(__DIR__ . '/' . $c)) $photos[] = $c;
        }
    }
    $biblioLlenas = 0;
    $fotosGrande = 0;
    $fotosMal = 0;
    if (!empty($_FILES['photo_files']) && is_array($_FILES['photo_files']['name'])) {
        $n = count($_FILES['photo_files']['name']);
        $sid = (int)$store['owner_id'];
        $usado = media_used_bytes($sid);
        $cuota = media_quota_bytes();
        $biblioLlena = 0;
        for ($i = 0; $i < min($n, 6); $i++) {
            $f = ['name' => $_FILES['photo_files']['name'][$i], 'type' => $_FILES['photo_files']['type'][$i], 'tmp_name' => $_FILES['photo_files']['tmp_name'][$i], 'error' => $_FILES['photo_files']['error'][$i], 'size' => $_FILES['photo_files']['size'][$i]];
            // Sin archivo en esa posición
            if ($f['error'] === UPLOAD_ERR_NO_FILE || trim((string)$f['name']) === '') continue;
            // Demasiado grande (el navegador ya las reduce solas, así que esto
            // solo pasa si el archivo llegó entero por encima del límite del
            // servidor): en vez de saltarla en silencio, se cuenta para avisar
            // al vendedor con un mensaje claro.
            if ($f['error'] === UPLOAD_ERR_INI_SIZE || $f['error'] === UPLOAD_ERR_FORM_SIZE || (int)$f['size'] > MAX_UPLOAD_MB * 1024 * 1024) { $fotosGrande++; continue; }
            if ($f['error'] !== UPLOAD_ERR_OK) { $fotosMal++; continue; }
            // ¿Ya la tiene guardada? (mismo contenido) → se reutiliza sin gastar cuota
            if ($dup = media_find_dup($sid, $f['tmp_name'])) { $photos[] = $dup; continue; }
            // Cuota por tienda (500 MB por defecto): si no cabe, se pide borrar fotos
            if ($usado + (int)$f['size'] > $cuota) { $biblioLlena++; continue; }
            $up = upload_image($f, 'products');
            if ($up) {
                $photos[] = $up;
                media_register($sid, $up);
                $usado += (int)$f['size'];
            } else {
                $fotosMal++;
            }
        }
        $biblioLlenas = $biblioLlena; // se informa después de iniciar $errores
    }
    $photos = array_slice(array_values(array_unique($photos)), 0, 6);

    $errores = [];
    if (mb_strlen($title) < 3) $errores[] = 'Escribe el nombre del producto.';
    if ($price <= 0) $errores[] = 'El precio debe ser mayor que 0 CUP.';
    if ($oldPrice > 0 && $oldPrice <= $price) $errores[] = 'El precio anterior (tachado) debe ser MAYOR que el precio actual, así se ve el descuento.';
    if (!$photos) {
        if ($fotosGrande > 0) {
            $errores[] = 'No se pudo subir ' . ($fotosGrande === 1 ? 'la foto' : $fotosGrande . ' fotos') . ': supera el límite de ' . (int)MAX_UPLOAD_MB . ' MB del servidor. Normalmente el navegador las reduce solas; vuelve a intentarlo o elige una foto más ligera.';
        } elseif ($fotosMal > 0) {
            $errores[] = 'No se pudo subir ' . ($fotosMal === 1 ? 'la foto' : $fotosMal . ' fotos') . ' (archivo dañado o formato no admitido: usa JPG, PNG o WebP).';
        } else {
            $errores[] = 'Elige al menos una foto: sube una o elige de la galería incluida.';
        }
    } else {
        // Se subieron unas sí y otras no: se avisa sin bloquear la publicación
        if ($fotosGrande > 0) flash('Ojo: ' . $fotosGrande . ($fotosGrande === 1 ? ' foto no se subió' : ' fotos no se subieron') . ' por tamaño (máx ' . (int)MAX_UPLOAD_MB . ' MB). El resto se guardó bien.', 'warn');
        elseif ($fotosMal > 0) flash('Ojo: ' . $fotosMal . ($fotosMal === 1 ? ' foto no se subió' : ' fotos no se subieron') . ' (archivo dañado o formato no admitido). El resto se guardó bien.', 'warn');
    }
    // Cuota de la biblioteca: fotos que no cupieron por falta de espacio
    if (!empty($biblioLlenas)) {
        $errores[] = 'Tu biblioteca de fotos llegó al tope de ' . (int)setting_get('photo_quota_mb', '500') . ' MB y ' . $biblioLlenas . ($biblioLlenas === 1 ? ' foto no cupo.' : ' fotos no cupieron.') . ' Libera espacio borrando fotos en Mi Tienda → Biblioteca de fotos.';
    }

    if ($errores) {
        foreach ($errores as $er) flash($er, 'err');
        $existing = $photos;
    } else {
        if ($editing) {
            db()->prepare('UPDATE products SET title=?, description=?, price_cup=?, old_price_cup=?, currency=?, payment_method=?, stock=?, category_id=?, photos=? WHERE id=?')
                ->execute([$title, $desc, $price, $oldPrice > 0 ? $oldPrice : null, $currency, $paymentMethod, $stock, $catId, json_encode($photos), $editing['id']]);
            if ((int)$editing['stock'] <= 0 && $stock > 0) {
                db()->prepare('UPDATE products SET status = "active" WHERE id = ?')->execute([$editing['id']]);
            }
            flash('Producto actualizado.', 'ok');
        } else {
            db()->prepare('INSERT INTO products (store_id, category_id, title, description, price_cup, old_price_cup, currency, payment_method, stock, photos, status, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)')
                ->execute([$store['id'], $catId, $title, $desc, $price, $oldPrice > 0 ? $oldPrice : null, $currency, $paymentMethod, $stock, json_encode($photos), 'active', date('Y-m-d H:i:s')]);
            // Aviso SOLO a los suscriptores de ESTA tienda (estilo canal de
            // YouTube): quien no está suscrito a la tienda no recibe nada,
            // aunque haya muchas tiendas publicando (antes se avisaba a todos
            // los administradores y con el tiempo era una aluvión de avisos).
            // El bloque va blindado: un fallo de aviso nunca rompe la publicación.
            $nAvisados = 0;
            try {
                $pidNuevo = (int)db()->lastInsertId();
                $stSub = db()->prepare('SELECT user_id FROM store_subscriptions WHERE store_id = ?');
                $stSub->execute([$store['id']]);
                foreach ($stSub->fetchAll() as $sub) {
                    notify((int)$sub['user_id'], 'Nueva oferta en ' . $store['name'],
                        '«' . $title . '» por ' . money($price) . ' en la tienda ' . $store['name'] . ' que sigues. ¡Entra y míralo antes de que se agote!',
                        'producto.php?id=' . $pidNuevo);
                    $nAvisados++;
                }
                sec_log('producto_publicado', '«' . $title . '» en ' . $store['name'] . ' (' . $nAvisados . ' suscriptores avisados)', (int)$u['id']);
            } catch (Throwable $e) { /* el producto YA está publicado */ }
            flash('¡Producto publicado! Ya se ve en tu tienda y en el catálogo.' . ($nAvisados > 0 ? ' Se avisó a tus ' . $nAvisados . ' suscriptor(es).' : ''), 'ok');
        }
        redirect('mis-productos.php');
    }
}

include __DIR__ . '/includes/header.php';
?>
<h1 style="color:var(--violet-dark)"><?= $editing ? icon('save', 24) . ' Editar producto' : icon('shopping-cart', 24) . ' Publicar producto' ?></h1>
<p class="muted mb">Tienda: <b><?= e($store['name']) ?></b> · Define la moneda y la forma de cobro de cada producto</p>

<div class="card" style="max-width:680px">
  <form method="post" id="form-publicar" class="form form-wide" enctype="multipart/form-data">
    <?= csrf_field() ?>
    <div><label class="f">Nombre del producto *</label>
      <input class="input" name="title" required value="<?= e($editing['title'] ?? ($_POST['title'] ?? '')) ?>" placeholder="Ej: Audífonos inalámbricos TWS"></div>
    <div><label class="f">Descripción</label>
      <textarea class="input" name="description" placeholder="Detalles, medidas, cómo se entrega…"><?= e($editing['description'] ?? ($_POST['description'] ?? '')) ?></textarea></div>
    <div class="row">
      <div style="flex:1;min-width:130px"><label class="f">Precio actual *</label>
        <input class="input" type="number" name="price_cup" min="1" required value="<?= e($editing['price_cup'] ?? ($_POST['price_cup'] ?? '')) ?>"></div>
      <div style="flex:1;min-width:130px"><label class="f">Precio anterior (opcional)</label>
        <input class="input" type="number" name="old_price_cup" min="0" value="<?= e($editing['old_price_cup'] ?? ($_POST['old_price_cup'] ?? '')) ?>">
        <p class="help">Si lo pones mayor al actual, se muestra tachado con el % de descuento.</p></div>
    </div>
    <div class="row">
      <div style="flex:1;min-width:140px">
        <label class="f">Moneda en la que cobras *</label>
        <select class="input" name="currency" required>
          <?php $cur = $editing['currency'] ?? ($_POST['currency'] ?? 'CUP'); ?>
          <option value="CUP" <?= $cur === 'CUP' ? 'selected' : '' ?>>CUP (pesos cubanos)</option>
          <option value="USD" <?= $cur === 'USD' ? 'selected' : '' ?>>USD (dólares)</option>
          <option value="ZEL" <?= $cur === 'ZEL' ? 'selected' : '' ?>>ZEL (Zelle)</option>
        </select>
        <p class="help">Elige en qué moneda vas a cobrar este producto: CUP, USD o ZEL.</p>
      </div>
      <div style="flex:1;min-width:200px">
        <label class="f">Forma de cobro *</label>
        <select class="input" name="payment_method" required>
          <?php $pm = $editing['payment_method'] ?? ($_POST['payment_method'] ?? 'efectivo'); ?>
          <option value="efectivo" <?= $pm === 'efectivo' ? 'selected' : '' ?>>Efectivo al entregar</option>
          <option value="transferencia" <?= $pm === 'transferencia' ? 'selected' : '' ?>>Transferencia bancaria</option>
          <option value="ambos" <?= $pm === 'ambos' ? 'selected' : '' ?>>Ambas (efectivo o transferencia)</option>
        </select>
        <p class="help">Cómo vas a aceptar el pago de este producto.</p>
      </div>
    </div>
    <div class="row">
      <div style="flex:1;min-width:130px"><label class="f">Cantidad en stock *</label>
        <input class="input" type="number" name="stock" min="0" required value="<?= e($editing['stock'] ?? ($_POST['stock'] ?? '1')) ?>"></div>
      <div style="flex:1;min-width:180px"><label class="f">Categoría</label>
        <select class="input" name="category_id">
          <option value="">— Sin categoría —</option>
          <?php foreach ($cats as $c): ?>
            <option value="<?= (int)$c['id'] ?>" <?= ((int)($editing['category_id'] ?? 0)) === (int)$c['id'] ? 'selected' : '' ?>><?= e($c['emoji'] . ' ' . $c['name']) ?></option>
          <?php endforeach; ?>
        </select></div>
    </div>

    <div>
      <label class="f">Fotos del producto * (hasta 6)</label>
      <input type="hidden" name="photos" id="photos_input" value="<?= e(json_encode($existing)) ?>">
      <!-- Subida AL VUELO de una foto por vez: el mismo patrón de la foto del
         logo de la mini tienda (una sola foto, una petición), que funciona
         siempre en el teléfono. Cada foto elegida se comprime y se sube
         inmediatamente; la miniatura y su ruta (JSON) aparecen al momento. -->
      <div class="row" style="gap:10px;flex-wrap:wrap">
        <label class="btn btn-outline" for="foto_una" style="cursor:pointer;font-weight:600">Elegir una foto</label>
        <input type="file" name="foto_una" id="foto_una" accept=".jpg,.jpeg,.png,.webp,.gif" data-xhr-foto="1" class="input-foto-oculto">
      </div>
      <div class="upload-list" id="preview-nuevas" style="margin-top:8px"></div>
      <p class="help">Toca «Elegir una foto» las veces que quieras para agregar hasta 6. Cada una se ajusta sola al tamaño correcto (aunque pese varios MB) y se sube al momento: aquí se ve la miniatura enseguida. Máximo <?= (int)MAX_UPLOAD_MB ?> MB por foto si tu navegador no las reduce.</p>
      <?php if (!$editing): ?><noscript><div class="help mb" style="margin-top:6px">Sin JavaScript: usa este selector para subir varias fotos juntas.</div><input class="input" style="width:auto" type="file" name="photo_files[]" accept=".jpg,.jpeg,.png,.webp,.gif" multiple></noscript><?php endif; ?>

      <?php if ($existing): ?>
        <p class="help mb">Fotos actuales (botón ✕ para quitar):</p>
        <div class="upload-list" id="upload-list">
          <?php foreach ($existing as $ph): ?>
            <div class="up"><img src="<?= e($ph) ?>" data-src="<?= e($ph) ?>" alt=""><button type="button" class="del" onclick="removeUpload(this)" aria-label="Quitar"><?= icon('x', 12) ?></button></div>
          <?php endforeach; ?>
        </div>
        <p class="help">Si quitas fotos, pulsa en el botón ✕ y guarda; se eliminan del producto.</p>
      <?php endif; ?>

      <p class="help mb" style="margin-top:8px">O toca las fotos de la galería incluida para usarlas:</p>
      <div class="photo-pick">
        <?php foreach ($galeria as $g): ?>
          <img src="<?= e($g) ?>" data-src="<?= e($g) ?>" onclick="togglePhoto(this, 'photos_input')" alt="">
        <?php endforeach; ?>
      </div>

      <?php $misFotos = media_list((int)$store['owner_id']); ?>
      <?php if ($misFotos): ?>
      <p class="help mb" style="margin-top:10px">O reutiliza una foto guardada de tu biblioteca (no vuelve a ocupar espacio):</p>
      <div class="photo-pick medialib">
        <?php foreach ($misFotos as $m): ?>
          <img class="ml-thumb" src="<?= e($m['path']) ?>" data-src="<?= e($m['path']) ?>" onclick="togglePhoto(this, 'photos_input')" loading="lazy" alt="foto guardada">
        <?php endforeach; ?>
      </div>
      <?php endif; ?>
      <p class="help">Biblioteca de fotos: <b><?= fmt_bytes(media_used_bytes((int)$store['owner_id'])) ?></b> de <b><?= fmt_bytes(media_quota_bytes()) ?></b> usados · gestiona y borra en <a href="mi-tienda.php#biblioteca">Mi Tienda → Biblioteca de fotos</a></p>
    </div>

    <button class="btn btn-yellow" type="submit"><?= $editing ? 'Guardar cambios' : icon('package', 18) . ' Publicar producto' ?></button>
    <a class="btn btn-outline" href="mis-productos.php">Cancelar</a>
  </form>
</div>
<script>
// Marca en el input JSON las fotos actuales al cargar
(function () {
  var inp = document.getElementById('photos_input');
  if (!inp) return;
  try {
    var arr = JSON.parse(inp.value || '[]');
    document.querySelectorAll('#upload-list img').forEach(function (im) {
      var s = im.getAttribute('data-src');
      if (arr.indexOf(s) === -1) arr.push(s);
    });
    inp.value = JSON.stringify(arr);
  } catch (e) { inp.value = '[]'; }
})();
</script>
<?php include __DIR__ . '/includes/footer.php'; ?>
