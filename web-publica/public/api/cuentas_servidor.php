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
    "SELECT usuario, contrasena AS hash, creado
     FROM cuentas
     WHERE estado = 'activo' AND usuario <> ''
     ORDER BY id ASC"
);

$cuentas = [];
foreach ($st->fetchAll() as $f) {
    // portable: strtotime funciona igual con TIMESTAMP de MySQL y con SQLite
    $cuentas[] = [
        'usuario'        => $f['usuario'],
        'hash'           => $f['hash'],
        'creado_unix_ms' => (int) (strtotime((string) $f['creado']) * 1000),
    ];
}

// Bajas recientes (7 días): cuentas eliminadas por el admin para que la
// sincronización borre también su archivo del servidor de juego. Si la
// migración no está importada todavía, responde sin bajas y sin fallar.
$borradas = [];
try {
    $b = $db->query(
        "SELECT DISTINCT usuario FROM cuentas_borradas
         WHERE momento > " . ($db->getAttribute(PDO::ATTR_DRIVER_NAME) === 'sqlite'
            ? "datetime('now', '-7 day')"
            : 'CURRENT_TIMESTAMP - INTERVAL 7 DAY')
    )->fetchAll();
    foreach ($b as $f) {
        $borradas[] = $f['usuario'];
    }
} catch (PDOException $e) {
    // tabla aún no creada: sin importancia para esta respuesta
}

json_respuesta([
    'ok'       => true,
    'total'    => count($cuentas),
    'cuentas'  => $cuentas,
    'borradas' => $borradas,
]);
