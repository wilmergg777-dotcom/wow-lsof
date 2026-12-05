<?php
/**
 * API · partidas — lista de partidas en vivo (JSON).
 * La usa la web (auto-refresco) y en el futuro la APK.
 *
 * GET /api/partidas.php            → { ok, servidor: {...}, partidas: [...] }
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

$db = db();
mantenimiento_rapido();

$estado   = estado_servidor($db);
$jugadores = (int) ($estado['jugadores']['valor'] ?? 0);
$agente    = $estado['jugadores']['actualizada'] ?? null;

$salas = [];
if (!empty($estado['salas']['valor'])) {
    $salas = json_decode($estado['salas']['valor'], true) ?: [];
}

$st = $db->prepare(
    "SELECT id, clave, nombre, mapa, modo, jugadores, max_jugadores, estado,
            iniciada, actualizada
     FROM partidas WHERE estado = 'en_curso'
     ORDER BY jugadores DESC, actualizada DESC LIMIT 100"
);
$st->execute();

json_respuesta([
    'ok' => true,
    'servidor' => [
        'online'      => (bool) $agente && (time() - strtotime($agente)) < 90,
        'jugadores'   => $jugadores,
        'salas'       => $salas,
        'agente_hace' => hace_cuanto($agente),
    ],
    'partidas' => $st->fetchAll(),
]);
