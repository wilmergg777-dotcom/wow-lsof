<?php
/**
 * API · ping — el agente del VPS reporta jugadores conectados y salas activas.
 *
 * POST /api/ping.php   (cabecera X-Server-Key o campo clave_servidor)
 * { "jugadores": 3, "salas": [ {"nombre": "mc4-9b1a7e38", "jugadores": 3} ] }
 */

require_once __DIR__ . '/../../includes/funciones.php';

if (!clave_servidor_valida()) {
    json_respuesta(['ok' => false, 'error' => 'Clave de servidor no válida'], 403);
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa POST'], 405);
}

$datos     = leer_cuerpo();
$jugadores = max(0, (int) ($datos['jugadores'] ?? 0));
$salas     = $datos['salas'] ?? [];

if (!is_array($salas)) {
    $salas = [];
}

$db = db();
$st = $db->prepare(
    'INSERT INTO estado_servidor (clave, valor) VALUES (?, ?)
     ON DUPLICATE KEY UPDATE valor = VALUES(valor), actualizada = NOW()'
);
$st->execute(['jugadores', (string) $jugadores]);
$st->execute(['salas', json_encode($salas, JSON_UNESCAPED_UNICODE)]);

json_respuesta([
    'ok'        => true,
    'guardado'  => ['jugadores' => $jugadores, 'salas' => count($salas)],
    'timestamp' => date('c'),
]);
