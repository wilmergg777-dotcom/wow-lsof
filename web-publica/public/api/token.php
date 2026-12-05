<?php
/**
 * API · token — VALIDAR LA SESIÓN GUARDADA EN LA APK (entrada automática).
 *
 * POST /api/token.php
 *   token    (obligatorio; también se acepta en la cabecera X-Token)
 *   accion   (opcional: "cerrar" borra la sesión de la BD)
 *
 * Respuesta OK (igual que login.php, para que la APK la trate igual):
 * {
 *   "ok": true,
 *   "token": "...",
 *   "expira": "2026-12-11 20:00:00",
 *   "jugador": { "id": 1, "usuario": "...", "bajas": 0, "muertes": 0, "partidas": 0 }
 * }
 *
 * Cada validación correcta amplía la sesión 7 días más (mientras el jugador
 * siga activo, no tiene que entrar otra vez).
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa POST con el token'], 405);
}

$datos  = leer_cuerpo();
$token  = trim((string) ($datos['token'] ?? ($_SERVER['HTTP_X_TOKEN'] ?? '')));
$accion = (string) ($datos['accion'] ?? '');

if ($token === '') {
    json_respuesta(['ok' => false, 'error' => 'Falta el token'], 400);
}

$db = db();
$st = $db->prepare(
    'SELECT s.cuenta_id, s.expira FROM sesiones_api s
     WHERE s.token = ? AND s.expira > CURRENT_TIMESTAMP LIMIT 1'
);
$st->execute([$token]);
$s = $st->fetch();

if (!$s) {
    json_respuesta(['ok' => false, 'error' => 'Sesión no válida o caducada'], 401);
}

// cerrar sesión (la APK lo usa para salir de la cuenta)
if ($accion === 'cerrar') {
    $db->prepare('DELETE FROM sesiones_api WHERE token = ?')->execute([$token]);
    json_respuesta(['ok' => true, 'cerrada' => true]);
}

// la cuenta debe seguir activa
$st = $db->prepare('SELECT id, usuario, estado FROM cuentas WHERE id = ? LIMIT 1');
$st->execute([(int) $s['cuenta_id']]);
$c = $st->fetch();

if (!$c || $c['estado'] !== 'activo') {
    $db->prepare('DELETE FROM sesiones_api WHERE token = ?')->execute([$token]);
    json_respuesta(['ok' => false, 'error' => 'Cuenta no disponible'], 401);
}

// ampliar la sesión 7 días más (entrada automática mientras siga jugando)
$expiraSql = date('Y-m-d H:i:s', time() + 7 * 86400);
$db->prepare('UPDATE sesiones_api SET expira = ?, ip = ? WHERE token = ?')
   ->execute([$expiraSql, ip_cliente(), $token]);

$st = $db->prepare(
    'SELECT id, usuario, bajas, muertes, partidas_jugadas FROM cuentas WHERE id = ? LIMIT 1'
);
$st->execute([$c['id']]);
$j = $st->fetch();

json_respuesta([
    'ok'      => true,
    'token'   => $token,
    'expira'  => $expiraSql,
    'jugador' => [
        'id'       => (int) $j['id'],
        'usuario'  => $j['usuario'],
        'bajas'    => (int) $j['bajas'],
        'muertes'  => (int) $j['muertes'],
        'partidas' => (int) $j['partidas_jugadas'],
    ],
]);
