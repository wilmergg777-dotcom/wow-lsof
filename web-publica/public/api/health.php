<?php
/**
 * API · health — comprobar que la web pública y su base de datos responden.
 * GET /api/health.php
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

$cfg = require __DIR__ . '/../../includes/config.php';
$datos = ['status' => 'ok', 'servicio' => 'web-publica-mc4', 'tiempo' => date('c')];

try {
    db()->query('SELECT 1');
    $datos['db'] = 'conectada';
} catch (Throwable $e) {
    $datos['db'] = 'sin conexion';
}

json_respuesta($datos);
