<?php
/**
 * ============================================================
 * CORRECCIÓN DE UN SOLO USO: restos del nombre «Violetero»
 * ============================================================
 * Sube este archivo a la carpeta raíz de la tienda (junto a
 * index.php), entra como ADMINISTRADOR y ábrelo en el navegador.
 * Hace tres cosas:
 *   1. Corrige includes/config.php (el título de la pestaña y el
 *      «© Violetero» del pie salen de ahí) y guarda una copia de
 *      seguridad.
 *   2. Limpia los textos viejos de la base de datos
 *      (notificaciones, soporte, registros) reemplazando
 *      «Violetero» por «KlikCuba».
 *   3. Se borra solo del servidor al terminar.
 * Si el nombre viejo vive en la carpeta del servidor
 * (/violetero/ en la dirección), eso es aparte: es el nombre de
 * la carpeta donde está instalada la tienda, no un texto suelto.
 * ============================================================
 */
require_once __DIR__ . '/includes/functions.php';
require_once __DIR__ . '/includes/auth.php';

vlt_session_start();
security_headers();
$u = current_user();
if (!$u || ($u['role'] ?? '') !== 'admin') {
    header('Location: login.php?volver=' . urlencode(basename(__FILE__)));
    exit;
}
header('Content-Type: text/html; charset=utf-8');
echo '<!doctype html><html lang="es"><head><meta charset="utf-8">'
   . '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Corrección de nombre</title></head>'
   . '<body style="font-family:sans-serif;max-width:660px;margin:40px auto;padding:0 16px;color:#222">'
   . '<h2>Corrección de nombre: Violetero → KlikCuba</h2><pre style="background:#f4f4f5;padding:12px;border-radius:8px;white-space:pre-wrap">';

// 1) includes/config.php — título de la pestaña, © del pie y remitente del correo
$cfgPath = __DIR__ . '/includes/config.php';
if (is_file($cfgPath)) {
    $src = file_get_contents($cfgPath);
    if ($src === false) {
        echo "[!] No pude leer includes/config.php (revisa permisos).\n";
    } elseif (str_contains($src, 'Violetero')) {
        $copia = __DIR__ . '/includes/config.php.viejo.php'; // .php para que nadie pueda leerlo desde el navegador
        @copy($cfgPath, $copia);
        if (@file_put_contents($cfgPath, str_replace('Violetero', 'KlikCuba', $src)) !== false) {
            echo "[OK] includes/config.php corregido. Copia de seguridad: includes/config.php.viejo.php\n";
        } else {
            echo "[!] No pude escribir includes/config.php (revisa permisos: debe poder escribirse).\n";
        }
    } else {
        echo "[—] includes/config.php ya no contiene 'Violetero', no se tocó.\n";
    }
} else {
    echo "[!] No encontré includes/config.php junto a este archivo.\n";
}

// 2) Textos viejos guardados en la base de datos
$limpio = [
    ['notifications', 'title'],
    ['notifications', 'body'],
    ['support_tickets', 'subject'],
    ['support_replies', 'body'],
    ['security_log', 'detail'],
    ['settings', 'value'],
    ['users', 'name'],
];
foreach ($limpio as [$tabla, $col]) {
    try {
        $st = db()->prepare("UPDATE $tabla SET $col = REPLACE($col, 'Violetero', 'KlikCuba') WHERE $col LIKE '%Violetero%'");
        $st->execute();
        $n = $st->rowCount();
        echo $n > 0 ? "[OK] $tabla.$col: $n texto(s) corregido(s)\n" : "[—] $tabla.$col: sin restos\n";
    } catch (Throwable $e) {
        echo "[!] $tabla.$col: omitido\n";
    }
}

echo '</pre>';

// 3) Autodestrucción del archivo de corrección
if (@unlink(__FILE__)) {
    echo '<p style="color:#15803d"><b>Listo: este archivo de corrección se borró solo del servidor.</b> '
       . 'Cierra esta página, recarga la tienda (Ctrl+F5) y verás «KlikCuba» en el título y el pie.</p>';
} else {
    echo '<p style="color:#b91c1c"><b>Importante:</b> borra manualmente el archivo <b>arreglar-nombre.php</b> del servidor.</p>';
}
echo '</body></html>';
