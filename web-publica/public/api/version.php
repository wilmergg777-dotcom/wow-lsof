<?php
/**
 * API · version — SISTEMA DE VERSIONES DE LOS DATOS DEL JUEGO (para la APK).
 *
 * GET /api/version.php
 *
 * Respuesta:
 * {
 *   "ok": true,
 *   "version": "1.2.4",            ← versión de los datos en el servidor
 *   "archivo": "http://82.29.53.143/api/datos.php",   ← paquete a descargar
 *   "tamano": 1234567890,          ← bytes del paquete (0 si se desconoce)
 *   "md5": "…"                     ← suma del paquete ("" si no se publicó)
 * }
 *
 * La APK compara «version» con la que trae (1.2.3 en la v0.3) y, si el
 * servidor tiene una MÁS NUEVA, descarga «archivo» y cambia los datos del
 * juego sin reinstalar la APK (mapas y armas nuevos = subir un paquete aquí
 * y tocar la versión; el jugador solo descarga la APK una vez).
 *
 * Cómo publicar una actualización (por FTP o consola, carpeta datos/):
 *   1. Sube el paquete nuevo, p. ej. datos/datos-1.2.4.zip
 *   2. Edita datos/version.json con la versión y el nombre del archivo
 *   3. (Opcional, recomendado) calcula el MD5:  md5sum datos/datos-1.2.4.zip
 *      y ponlo en version.json — la APK lo comprueba antes de instalar.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET' && $_SERVER['REQUEST_METHOD'] !== 'HEAD') {
    json_respuesta(['ok' => false, 'error' => 'Usa GET'], 405);
}

$rutaJson = dirname(__DIR__) . '/datos/version.json';
$version  = ['version' => '1.2.3', 'archivo' => '', 'tamano' => 0, 'md5' => ''];

if (is_readable($rutaJson)) {
    $leido = json_decode((string) file_get_contents($rutaJson), true);
    if (is_array($leido)) {
        $version = array_merge($version, $leido);
    }
}

// tamaño real del paquete (si existe, manda sobre lo escrito en el json)
$rutaPaquete = dirname(__DIR__) . '/datos/' . basename((string) $version['archivo']);
if ($version['archivo'] !== '' && is_readable($rutaPaquete)) {
    $version['tamano'] = (int) filesize($rutaPaquete);
}

// URL absoluta del paquete para que la APK la pueda descargar de una vez
$version['archivo'] = ($version['archivo'] === '')
    ? ''
    : base_url() . '/api/datos.php';

json_respuesta([
    'ok'      => true,
    'version' => (string) $version['version'],
    'archivo' => (string) $version['archivo'],
    'tamano'  => (int) $version['tamano'],
    'md5'     => (string) $version['md5'],
]);
