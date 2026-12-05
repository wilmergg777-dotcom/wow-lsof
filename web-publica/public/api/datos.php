<?php
/**
 * API · datos — SIRVE EL PAQUETE DE ACTUALIZACIÓN DE LOS DATOS DEL JUEGO.
 *
 * GET /api/datos.php
 *
 * Manda el paquete declarado en datos/version.json (p. ej. datos-1.2.4.zip)
 * por trozos, con Content-Length y soporte de rangos (Range:) para que la
 * APK pueda reanudar una descarga cortada. No pide sesión: el paquete es
 * público, igual que la APK; lo que protege el servidor es el login.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET' && $_SERVER['REQUEST_METHOD'] !== 'HEAD') {
    json_respuesta(['ok' => false, 'error' => 'Usa GET'], 405);
}

$rutaJson    = dirname(__DIR__) . '/datos/version.json';
$nombreArchivo = '';
if (is_readable($rutaJson)) {
    $leido = json_decode((string) file_get_contents($rutaJson), true);
    if (is_array($leido)) {
        $nombreArchivo = (string) ($leido['archivo'] ?? '');
    }
}

if ($nombreArchivo === '' || strpos($nombreArchivo, "\0") !== false) {
    json_respuesta(['ok' => false, 'error' => 'No hay paquete de datos publicado'], 404);
}

$ruta = dirname(__DIR__) . '/datos/' . basename($nombreArchivo);   // basename: sin travesías de ruta
if (!is_readable($ruta)) {
    json_respuesta(['ok' => false, 'error' => 'Paquete no disponible ahora mismo'], 404);
}

$tamano  = (int) filesize($ruta);
$inicio  = 0;
$fin     = $tamano - 1;   // inclusivo
$codigo  = 200;

// reanudación de descargas: Range: bytes=inicio-fin
if (isset($_SERVER['HTTP_RANGE']) && preg_match('/^bytes=(\d*)-(\d*)$/i', (string) $_SERVER['HTTP_RANGE'], $m)) {
    if ($m[1] !== '') {
        $inicio = (int) $m[1];
    }
    if ($m[2] !== '') {
        $fin = min((int) $m[2], $tamano - 1);
    }
    if ($inicio > $fin || $inicio >= $tamano) {
        header('HTTP/1.1 416 Range Not Satisfiable');
        header("Content-Range: bytes */$tamano");
        exit;
    }
    $codigo = 206;
    header('HTTP/1.1 206 Partial Content');
    header("Content-Range: bytes $inicio-$fin/$tamano");
}

header('Content-Type: application/zip');
header('Content-Disposition: attachment; filename="' . basename($nombreArchivo) . '"');
header('Accept-Ranges: bytes');
header('X-Content-Type-Options: nosniff');
header('Content-Length: ' . ($fin - $inicio + 1));

if ($_SERVER['REQUEST_METHOD'] === 'HEAD') {
    exit;
}

set_time_limit(0);
while (ob_get_level() > 0) {
    ob_end_flush();
}

$fh = fopen($ruta, 'rb');
if ($fh === false) {
    exit;
}
fseek($fh, $inicio);
$restante = $fin - $inicio + 1;
$trozo    = 1024 * 1024;   // 1 MB por lectura: bajo consumo de memoria
while ($restante > 0 && !feof($fh)) {
    $buf = fread($fh, (int) min($trozo, $restante));
    if ($buf === false || $buf === '') {
        break;
    }
    echo $buf;
    $restante -= strlen($buf);
    flush();
}
fclose($fh);
