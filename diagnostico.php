<?php
/**
 * DIAGNÓSTICO — ejecuta esto y mira la salida.
 * Bórralo cuando termines. No carga nada de la tienda.
 */
header('Content-Type: text/plain; charset=utf-8');
echo "=== DIAGNÓSTICO PHP ===\n";
echo "PHP version: " . PHP_VERSION . "\n";
echo "SAPI: " . php_sapi_name() . "\n";
echo "Server: " . ($_SERVER['SERVER_SOFTWARE'] ?? 'n/a') . "\n";
echo "Document root: " . ($_SERVER['DOCUMENT_ROOT'] ?? 'n/a') . "\n";
echo "Script: " . __FILE__ . "\n\n";

echo "=== Extensiones ===\n";
echo "pdo: " . (extension_loaded('pdo') ? 'SÍ' : 'NO') . "\n";
echo "pdo_mysql: " . (extension_loaded('pdo_mysql') ? 'SÍ' : 'NO') . "\n";
echo "pdo_sqlite: " . (extension_loaded('pdo_sqlite') ? 'SÍ' : 'NO') . "\n";
echo "curl: " . (extension_loaded('curl') ? 'SÍ' : 'NO') . "\n";
echo "mbstring: " . (extension_loaded('mbstring') ? 'SÍ' : 'NO') . "\n";
echo "gd: " . (extension_loaded('gd') ? 'SÍ' : 'NO') . "\n";
echo "fileinfo: " . (extension_loaded('fileinfo') ? 'SÍ' : 'NO') . "\n\n";

echo "=== display_errors / error_reporting ===\n";
echo "display_errors: " . ini_get('display_errors') . "\n";
echo "error_reporting: " . ini_get('error_reporting') . "\n";
echo "log_errors: " . ini_get('log_errors') . "\n";
echo "error_log: " . ini_get('error_log') . "\n\n";

echo "=== config.php existe? ===\n";
$cfg = __DIR__ . '/includes/config.php';
echo "Ruta esperada: $cfg\n";
echo "Existe: " . (file_exists($cfg) ? 'SÍ' : 'NO') . "\n";
if (file_exists($cfg)) {
    echo "Legible: " . (is_readable($cfg) ? 'SÍ' : 'NO') . "\n";
    echo "Permisos: " . decoct(fileperms($cfg) & 0777) . "\n";
}

echo "\n=== Archivos clave existe? ===\n";
foreach (['includes/auth.php','includes/functions.php','includes/turnstile.php','includes/db.php','includes/header.php','includes/footer.php','descargar-app.php','admin/app-apk.php','apk/.htaccess','.htaccess'] as $f) {
    $p = __DIR__ . '/' . $f;
    echo "$f: " . (file_exists($p) ? 'SÍ (' . decoct(fileperms($p) & 0777) . ')' : 'NO') . "\n";
}

echo "\n=== Probar cargar auth.php (capturando error) ===\n";
set_error_handler(function($no, $str, $file, $line) {
    echo "ERROR PHP [$no]: $str en $file:$line\n";
    return true;
});
register_shutdown_function(function() {
    $e = error_get_last();
    if ($e) echo "FATAL: " . $e['message'] . " en " . $e['file'] . ":" . $e['line'] . "\n";
});
try {
    @include __DIR__ . '/includes/auth.php';
    echo "auth.php cargado OK\n";
} catch (Throwable $t) {
    echo "EXCEPCIÓN: " . $t->getMessage() . " en " . $t->getFile() . ":" . $t->getLine() . "\n";
}

echo "\n=== FIN DIAGNÓSTICO ===\n";
