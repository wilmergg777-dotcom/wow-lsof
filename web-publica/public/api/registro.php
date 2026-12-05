<?php
/**
 * API · registro — crear cuenta desde fuera de la web (APK).
 * Por plan de trabajo, las cuentas se crean SOLO en la web pública;
 * este endpoint está desactivado por defecto (config.php → 'registro_api' => false).
 *
 * POST /api/registro.php  { usuario, contrasena, correo? }
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

$cfg = require __DIR__ . '/../../includes/config.php';
if (empty($cfg['registro_api'])) {
    json_respuesta([
        'ok'    => false,
        'error' => 'El registro desde el juego está desactivado. Crea tu cuenta en la web pública.',
    ], 403);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa POST'], 405);
}

$datos      = leer_cuerpo();
$usuario    = trim((string) ($datos['usuario'] ?? ''));
$contrasena = (string) ($datos['contrasena'] ?? '');
$correo     = trim((string) ($datos['correo'] ?? ''));
$ip         = ip_cliente();

if (!usuario_valido($usuario)) {
    json_respuesta(['ok' => false, 'error' => 'Usuario no válido (3-20: letras, números, _)'], 400);
}
if (!clave_valida($contrasena)) {
    json_respuesta(['ok' => false, 'error' => 'Contraseña demasiado corta (mínimo 6)'], 400);
}
if ($correo !== '' && !correo_valido($correo)) {
    json_respuesta(['ok' => false, 'error' => 'Correo no válido'], 400);
}

$db = db();
$st = $db->prepare('SELECT id FROM cuentas WHERE usuario = ? LIMIT 1');
$st->execute([$usuario]);
if ($st->fetch()) {
    json_respuesta(['ok' => false, 'error' => 'Ese usuario ya existe'], 409);
}

$st = $db->prepare('INSERT INTO cuentas (usuario, correo, contrasena) VALUES (?, ?, ?)');
$st->execute([$usuario, $correo !== '' ? $correo : null, password_hash($contrasena, PASSWORD_DEFAULT)]);

json_respuesta(['ok' => true, 'mensaje' => 'Cuenta creada. Ya puedes entrar en el juego.']);
