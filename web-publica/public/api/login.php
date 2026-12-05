<?php
/**
 * API · login — ENTRAR DESDE LA APK CON LAS CUENTAS DE LA WEB.
 *
 * POST /api/login.php
 *   usuario   (obligatorio)
 *   contrasena (obligatorio)
 *   (acepta JSON o formulario)
 *
 * Respuesta OK:
 * {
 *   "ok": true,
 *   "token": "hex de 64 caracteres (sesión de juego, válida 7 días)",
 *   "expira": "2026-12-11 20:00:00",
 *   "jugador": { "id": 1, "usuario": "...", "bajas": 0, "muertes": 0, "partidas": 0, "rol": "jugador" }
 *              (rol: "jugador" | "admin" — los admins ven el PANEL ADMIN en la web)
 * }
 *
 * La APK guarda el token y lo envía en las demás llamadas
 * (cabecera X-Token o parámetro token) para identificarse.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa POST con usuario y contrasena'], 405);
}

$datos      = leer_cuerpo();
$usuario    = trim((string) ($datos['usuario'] ?? ''));
$contrasena = (string) ($datos['contrasena'] ?? '');
$ip         = ip_cliente();

if ($usuario === '' || $contrasena === '') {
    json_respuesta(['ok' => false, 'error' => 'Faltan usuario o contrasena'], 400);
}

if (login_bloqueado($usuario, $ip)) {
    json_respuesta(['ok' => false, 'error' => 'Demasiados intentos fallidos. Espera 10 minutos.'], 429);
}

$db = db();
$st = $db->prepare('SELECT id, contrasena, estado FROM cuentas WHERE usuario = ? LIMIT 1');
$st->execute([$usuario]);
$c = $st->fetch();

if (!$c || !password_verify($contrasena, $c['contrasena']) || $c['estado'] !== 'activo') {
    registrar_intento($usuario, $ip, false);
    // mismo mensaje para cuenta inexistente y clave mala (no filtrar información)
    json_respuesta(['ok' => false, 'error' => 'Usuario o contrasena incorrectos'], 401);
}

// crear token de sesión de juego
$token     = bin2hex(random_bytes(32));
$expiraSql = date('Y-m-d H:i:s', time() + 7 * 86400);

$st = $db->prepare('INSERT INTO sesiones_api (token, cuenta_id, ip, expira) VALUES (?, ?, ?, ?)');
$st->execute([$token, (int) $c['id'], $ip, $expiraSql]);

$db->prepare('UPDATE cuentas SET ultimo_acceso = CURRENT_TIMESTAMP WHERE id = ?')->execute([$c['id']]);
registrar_intento($usuario, $ip, true);
mantenimiento_rapido();

$st = $db->prepare(
    'SELECT id, usuario, bajas, muertes, partidas_jugadas, rol FROM cuentas WHERE id = ? LIMIT 1'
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
        'rol'      => $j['rol'] ?? 'jugador',
    ],
]);
