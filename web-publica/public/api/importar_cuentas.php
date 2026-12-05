<?php
/**
 * API · importar_cuentas — Da de alta en la web (SQL) las cuentas creadas
 * DENTRO del juego (servidor Go). Protegido con X-Server-Key.
 *
 * POST /api/importar_cuentas.php   (cabecera X-Server-Key, cuerpo JSON)
 * {
 *   "cuentas": [
 *     { "usuario": "pepito", "hash": "$2y$10$...", "creado_unix_ms": 1764700000000 }
 *   ]
 * }
 *
 * Respuesta: { "ok": true, "insertados": 2, "ya_existian": 1, "rechazadas": 0 }
 *
 * Los hashes llegan en bcrypt (el mismo formato que genera el juego),
 * así la cuenta funciona igual en web y juego. Las cuentas admin y las
 * estadísticas se gestionan en la web/admin.php o por phpMyAdmin.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa POST con JSON'], 405);
}
if (!clave_servidor_valida()) {
    json_respuesta(['ok' => false, 'error' => 'Clave de servidor no válida'], 401);
}

$datos = leer_cuerpo();
$lista = $datos['cuentas'] ?? [];
if (!is_array($lista) || count($lista) > 5000) {
    json_respuesta(['ok' => false, 'error' => 'Cuerpo inválido'], 400);
}

$db         = db();
$insertados = 0;
$existentes = 0;
$rechazadas = 0;

// inserta; si el usuario ya existía, lo cuenta como tal (compatible con
// MySQL y SQLite — sin INSERT IGNORE ni FROM_UNIXTIME)
$st = $db->prepare(
    "INSERT INTO cuentas (usuario, contrasena, rol, creado)
     VALUES (?, ?, 'jugador', ?)"
);

foreach ($lista as $c) {
    $usuario = trim((string) ($c['usuario'] ?? ''));
    $hash    = (string) ($c['hash'] ?? '');
    $creado  = (int) ($c['creado_unix_ms'] ?? 0);
    if ($creado <= 0) {
        $creado = time() * 1000;
    }
    // Usuario con el mismo formato que valida la web y hash bcrypt ($2a/$2b/$2y)
    if (!usuario_valido($usuario) || !preg_match('/^\$2[aby]\$/', $hash) || strlen($hash) > 255) {
        $rechazadas++;
        continue;
    }
    try {
        $st->execute([$usuario, $hash, date('Y-m-d H:i:s', (int) round($creado / 1000))]);
        $insertados++;
    } catch (PDOException $e) {
        $existentes++;      // usuario duplicado
    }
}

json_respuesta([
    'ok'          => true,
    'insertados'  => $insertados,
    'ya_existian' => $existentes,
    'rechazadas'  => $rechazadas,
]);
