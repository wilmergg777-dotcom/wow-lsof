<?php
/**
 * API pública de versión de la app Android (KlikCuba).
 * ----------------------------------------------------
 * La APK consulta este endpoint al abrirse para saber si hay una versión
 * nueva disponible. Respuesta JSON mínima:
 *  {
 *    "ok": true,
 *    "version": "1.3",          <- número de versión que ve el usuario
 *    "code": 103,               <- código entero que SIEMPRE crece con cada APK
 *    "url": "descargar-app.php" <- página donde el usuario descarga la APK
 *  }
 *
 * El código se toma del ajuste 'app_version_code' si el admin lo definió;
 * si no, se deriva del número de versión: major*100 + minor
 * (ej: "1.3" -> 103, "1.10" -> 110, "2.0" -> 200). La APK compara SU
 * versionCode con este: si el del servidor es mayor, avisa de actualización.
 */
require_once __DIR__ . '/includes/auth.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, no-cache, must-revalidate');

$version = trim((string)setting_get('app_version', '1.0'));
$codeOverride = trim((string)setting_get('app_version_code', ''));

if ($codeOverride !== '' && preg_match('/^\d+$/', $codeOverride)) {
    $code = (int)$codeOverride;
} else {
    // Deriva el código desde la versión: "1.3" -> 103, "2.0" -> 200
    if (preg_match('/^(\d+)(?:\.(\d+))?(?:\.(\d+))?/', $version, $m)) {
        $code = ((int)$m[1]) * 100 + (int)($m[2] ?? 0) * 1 + (int)($m[3] ?? 0) / 10;
        $code = (int)floor($code);
    } else {
        $code = 0;
    }
}

echo json_encode([
    'ok'      => true,
    'version' => $version,
    'code'    => $code,
    'url'     => 'descargar-app.php',
    'descarga'=> 'descargar-app.php?descargar=1',
], JSON_UNESCAPED_UNICODE);
