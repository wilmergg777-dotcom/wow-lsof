<?php
/** Sube UNA foto de producto al vuelo (XHR desde publicar.php) y devuelve la
 *  ruta en JSON. Mismo patrón que la subida del logo de la mini tienda, que
 *  funciona siempre: un archivo por petición, comprimido por el navegador,
 *  sin formularios gigantes ni envíos de varios archivos a la vez. */
require_once __DIR__ . '/includes/auth.php';
$u = require_seller();

/* Respuesta JSON uniforme */
function subir_json(array $data, int $code = 200): void {
    http_response_code($code);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($data);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    subir_json(['ok' => false, 'msg' => 'Solo se admite POST.'], 405);
}

/* CSRF manual (para poder responder JSON y no una pantalla de error) */
vlt_session_start();
$t = $_POST['csrf'] ?? '';
if (!$t || !hash_equals($_SESSION['csrf'] ?? '', $t)) {
    subir_json(['ok' => false, 'msg' => 'Sesión caducada: recarga la página y vuelve a intentarlo.'], 419);
}

/* Solo el dueño de una tienda (vendedor o admin) puede subir fotos */
$st = db()->prepare('SELECT id FROM stores WHERE owner_id = ? LIMIT 1');
$st->execute([$u['id']]);
$store = $st->fetch();
if (!$store) subir_json(['ok' => false, 'msg' => 'Primero crea tu mini tienda.'], 403);

media_ensure(); // biblioteca de fotos (idempotente)

$f = $_FILES['foto'] ?? null;
if (!$f || is_array($f['name'])) {
    subir_json(['ok' => false, 'msg' => 'Envía una sola foto por vez.'], 400);
}

/* Errores de PHP con mensajes claros (la foto de la cámara puede pasar del
   límite del servidor si el navegador no la redujo) */
if ((int)$f['error'] === UPLOAD_ERR_INI_SIZE || (int)$f['error'] === UPLOAD_ERR_FORM_SIZE) {
    subir_json(['ok' => false, 'msg' => 'La foto supera el límite de ' . (int)MAX_UPLOAD_MB . ' MB del servidor. Elige una foto más ligera.']);
}
if ((int)$f['error'] !== UPLOAD_ERR_OK) {
    subir_json(['ok' => false, 'msg' => 'La foto no llegó completa al servidor. Vuelve a intentarlo.']);
}
if (trim((string)$f['name']) === '' || (int)$f['size'] <= 0) {
    subir_json(['ok' => false, 'msg' => 'No se recibió ninguna foto.']);
}

/* ¿Ya la tiene guardada? Mismo contenido → se reutiliza sin gastar cuota */
$sid = (int)$u['id'];
if ($dup = media_find_dup($sid, $f['tmp_name'])) {
    subir_json(['ok' => true, 'path' => $dup, 'kb' => (int)round(((int)$f['size']) / 1024), 'reusada' => true]);
}

/* Cuota por tienda (500 MB por defecto) */
$usado = media_used_bytes($sid);
if ($usado + (int)$f['size'] > media_quota_bytes()) {
    subir_json(['ok' => false, 'msg' => 'Tu biblioteca de fotos llegó al tope. Libera espacio en Mi Tienda → Biblioteca de fotos.']);
}

$up = upload_image($f, 'products');
if (!$up) {
    subir_json(['ok' => false, 'msg' => 'No pudimos guardar esa foto: usa JPG, PNG o WebP (hasta ' . (int)MAX_UPLOAD_MB . ' MB).']);
}
media_register($sid, $up);
sec_log('foto_producto_subida', 'Subida al vuelo: ' . $up, $sid);
subir_json(['ok' => true, 'path' => $up, 'kb' => (int)round(((int)$f['size']) / 1024)]);
