<?php
/**
 * API · reportar — dar de alta o actualizar una partida EN CURSO.
 *
 * POST /api/reportar.php   (cabecera X-Server-Key o campo clave_servidor)
 * {
 *   "clave":  "id-único-de-la-partida",       (obligatorio)
 *   "nombre": "Partida de Wilmer",
 *   "mapa":   "La Havana",
 *   "modo":   "Combate en equipo",
 *   "jugadores": 5,
 *   "max_jugadores": 12,
 *   "ip_red": "192.168.191.4",                 (opcional, IP en la red virtual)
 *   "lista":  ["Wilmer", "Soldado_MX"],        (opcional, nombres dentro)
 *   "finalizada": false                        (true → la marca como terminada)
 * }
 *
 * Las partidas sin actividad durante 10 minutos se marcan solas como finalizadas.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if (!clave_servidor_valida()) {
    json_respuesta(['ok' => false, 'error' => 'Clave de servidor no válida'], 403);
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa POST'], 405);
}

$datos = leer_cuerpo();
$clave = trim((string) ($datos['clave'] ?? ''));
if ($clave === '' || strlen($clave) > 64) {
    json_respuesta(['ok' => false, 'error' => 'Falta la clave única de la partida (máx. 64)'], 400);
}

$db      = db();
$lista   = $datos['lista'] ?? [];
$listaSql = is_array($lista) ? json_encode(array_slice(array_map('strval', $lista), 0, 12), JSON_UNESCAPED_UNICODE) : null;

if (!empty($datos['finalizada'])) {
    $st = $db->prepare("UPDATE partidas SET estado = 'finalizada' WHERE clave = ?");
    $st->execute([$clave]);
    json_respuesta(['ok' => true, 'estado' => 'finalizada']);
}

// alta o actualización compatible con MySQL y SQLite:
// primero UPDATE; si no tocó ninguna fila, INSERT (si pierde una carrera con
// otra petición, el duplicado se ignora: la partida ya está actualizada).
// Los campos que no vienen en el reporte (nombre, mapa, modo, ip, lista)
// conservan su valor anterior (CASE WHEN funciona igual en MySQL y SQLite).
$nombre = recortar((string) ($datos['nombre'] ?? ''), 80);
$mapa   = recortar((string) ($datos['mapa'] ?? ''), 60);
$modo   = recortar((string) ($datos['modo'] ?? ''), 40);
$jug    = max(0, (int) ($datos['jugadores'] ?? 0));
$maxj   = max(1, (int) ($datos['max_jugadores'] ?? 12));
$ip     = recortar((string) ($datos['ip_red'] ?? ''), 64);

$st = $db->prepare(
    "UPDATE partidas SET
        nombre          = CASE WHEN ? != '' THEN ? ELSE nombre END,
        mapa            = CASE WHEN ? != '' THEN ? ELSE mapa END,
        modo            = CASE WHEN ? != '' THEN ? ELSE modo END,
        jugadores       = ?,
        max_jugadores   = ?,
        ip_red          = CASE WHEN ? != '' THEN ? ELSE ip_red END,
        jugadores_lista = CASE WHEN ? IS NOT NULL THEN ? ELSE jugadores_lista END,
        estado          = 'en_curso',
        actualizada     = CURRENT_TIMESTAMP
     WHERE clave = ?"
);
$st->execute([
    $nombre, $nombre,
    $mapa, $mapa,
    $modo, $modo,
    $jug,
    $maxj,
    $ip, $ip,
    $listaSql, $listaSql,
    $clave,
]);

if ($st->rowCount() === 0) {
    try {
        $st = $db->prepare(
            "INSERT INTO partidas (clave, nombre, mapa, modo, jugadores, max_jugadores, ip_red, jugadores_lista, estado)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'en_curso')"
        );
        $st->execute([
            $clave,
            $nombre !== '' ? $nombre : 'Partida sin nombre',
            $mapa,
            $modo,
            $jug,
            $maxj,
            $ip,
            $listaSql,
        ]);
    } catch (PDOException $e) {
        // ya existía (duplicado): se toma como actualización correcta
    }
}

mantenimiento_rapido();

$id = $db->prepare('SELECT id FROM partidas WHERE clave = ? LIMIT 1');
$id->execute([$clave]);

json_respuesta(['ok' => true, 'id' => (int) ($id->fetchColumn() ?: 0), 'estado' => 'en_curso']);
