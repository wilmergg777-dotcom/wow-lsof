<?php
/**
 * API · ping — el agente del VPS reporta jugadores conectados y salas activas.
 *
 * POST /api/ping.php   (cabecera X-Server-Key o campo clave_servidor)
 * { "jugadores": 3, "salas": [ {"nombre": "mc4-9b1a7e38", "jugadores": 3} ] }
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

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
// guarda o actualiza cada clave (compatible con MySQL y SQLite):
// primero UPDATE; si no tocó filas, INSERT.
$guardar_clave = static function (string $clave, string $valor) use ($db): void {
    $st = $db->prepare('UPDATE estado_servidor SET valor = ?, actualizada = CURRENT_TIMESTAMP WHERE clave = ?');
    $st->execute([$valor, $clave]);
    if ($st->rowCount() === 0) {
        try {
            $st = $db->prepare('INSERT INTO estado_servidor (clave, valor) VALUES (?, ?)');
            $st->execute([$clave, $valor]);
        } catch (PDOException $e) {
            // otra petición la creó al mismo tiempo: sin importancia
        }
    }
};
$guardar_clave('jugadores', (string) $jugadores);
$guardar_clave('salas', json_encode($salas, JSON_UNESCAPED_UNICODE));

json_respuesta([
    'ok'        => true,
    'guardado'  => ['jugadores' => $jugadores, 'salas' => count($salas)],
    'timestamp' => date('c'),
]);
