<?php
/**
 * API · cuentas_servidor — Exporta las cuentas de la web (SQL) para el
 * SERVIDOR DE JUEGO (Go). Protegido con la clave de servidor (X-Server-Key).
 *
 * GET /api/cuentas_servidor.php   (cabecera X-Server-Key)
 *
 * Devuelve:
 * {
 *   "ok": true,
 *   "total": 5,
 *   "cuentas": [
 *     { "usuario": "wilmer", "hash": "$2y$10$...", "creado_unix_ms": 1764700000000 }
 *   ]
 * }
 *
 * El hash es bcrypt, el MISMO formato que usa el servidor de juego
 * (golang.org/x/crypto/bcrypt), así las cuentas de la web sirven tal cual
 * en el juego. La sincronización la hace agente/sincronizar_cuentas.py.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    json_respuesta(['ok' => false, 'error' => 'Usa GET'], 405);
}
if (!clave_servidor_valida()) {
    json_respuesta(['ok' => false, 'error' => 'Clave de servidor no válida'], 401);
}

$db = db();
$st = $db->query(
    "SELECT usuario, contrasena AS hash, UNIX_TIMESTAMP(creado) * 1000 AS creado_unix_ms
     FROM cuentas
     WHERE estado = 'activo' AND usuario <> ''
     ORDER BY id ASC"
);

$cuentas = [];
foreach ($st->fetchAll() as $f) {
    $cuentas[] = [
        'usuario'        => $f['usuario'],
        'hash'           => $f['hash'],
        'creado_unix_ms' => (int) $f['creado_unix_ms'],
    ];
}

json_respuesta([
    'ok'      => true,
    'total'   => count($cuentas),
    'cuentas' => $cuentas,
]);
