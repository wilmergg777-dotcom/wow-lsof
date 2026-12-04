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

require_once __DIR__ . '/../../includes/funciones.php';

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

$st = $db->prepare(
    "INSERT INTO partidas (clave, nombre, mapa, modo, jugadores, max_jugadores, ip_red, jugadores_lista, estado)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'en_curso')
     ON DUPLICATE KEY UPDATE
        nombre        = VALUES(nombre),
        mapa          = VALUES(mapa),
        modo          = VALUES(modo),
        jugadores     = VALUES(jugadores),
        max_jugadores = VALUES(max_jugadores),
        ip_red        = VALUES(ip_red),
        jugadores_lista = VALUES(jugadores_lista),
        estado        = 'en_curso',
        actualizada   = NOW()"
);
$st->execute([
    $clave,
    recortar((string) ($datos['nombre'] ?? ''), 80) ?: 'Partida sin nombre',
    recortar((string) ($datos['mapa'] ?? ''), 60),
    recortar((string) ($datos['modo'] ?? ''), 40),
    max(0, (int) ($datos['jugadores'] ?? 0)),
    max(1, (int) ($datos['max_jugadores'] ?? 12)),
    recortar((string) ($datos['ip_red'] ?? ''), 64),
    $listaSql,
]);

mantenimiento_rapido();

$id = $db->prepare('SELECT id FROM partidas WHERE clave = ? LIMIT 1');
$id->execute([$clave]);

json_respuesta(['ok' => true, 'id' => (int) ($id->fetchColumn() ?: 0), 'estado' => 'en_curso']);
