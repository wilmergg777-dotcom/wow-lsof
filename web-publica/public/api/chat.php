<?php
/**
 * API · chat — mensajes internos de la web (solo usuarios conectados).
 *
 * GET  /api/chat.php?accion=leer&ultimo=N   → { ok, mensajes: [...], ultimo }
 *       (N = último id que ya tiene el navegador; devuelve solo los nuevos,
 *        o los últimos 50 si N=0)
 * POST /api/chat.php  accion=enviar, texto=…  → publica (máx. 1 mensaje cada 3 s)
 * POST /api/chat.php  accion=borrar, id=…    → SOLO admin (oculta el mensaje)
 *
 * El CSRF llega como campo del formulario o en la cabecera X-CSRF.
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

$cuenta = exigir_cuenta();          // sin sesión no se lee ni se escribe
$db     = db();
$accion = $_REQUEST['accion'] ?? 'leer';
$csrf   = $_POST['csrf'] ?? $_SERVER['HTTP_X_CSRF'] ?? null;

/** Devuelve un mensaje tal y como lo pinta el navegador. */
function chat_mensaje_json(array $m): array
{
    return [
        'id'      => (int) $m['id'],
        'usuario' => (string) $m['usuario'],
        'rol'     => (string) ($m['rol'] ?? 'jugador'),
        'avatar'  => avatar_url($m['avatar'] ?? null),
        'texto'   => (string) $m['mensaje'],
        'cuando'  => (string) $m['momento'],
        'borrado' => ($m['estado'] ?? 'visible') === 'borrado',
    ];
}

if ($accion === 'leer') {
    $ultimo = max(0, (int) ($_GET['ultimo'] ?? 0));
    if ($ultimo > 0) {
        $st = $db->prepare(
            'SELECT ch.id, cu.usuario, cu.rol, cu.avatar, ch.mensaje, ch.estado, ch.momento
             FROM chat ch JOIN cuentas cu ON cu.id = ch.cuenta_id
             WHERE ch.id > ? ORDER BY ch.id ASC LIMIT 100'
        );
        $st->execute([$ultimo]);
    } else {
        $st = $db->prepare(
            'SELECT * FROM (
                SELECT ch.id, cu.usuario, cu.rol, cu.avatar, ch.mensaje, ch.estado, ch.momento
                FROM chat ch JOIN cuentas cu ON cu.id = ch.cuenta_id
                ORDER BY ch.id DESC LIMIT 50
             ) ultimos ORDER BY id ASC'
        );
        $st->execute();
    }
    json_respuesta([
        'ok'       => true,
        'mensajes' => array_map('chat_mensaje_json', $st->fetchAll()),
        'ultimo'   => $ultimo,
        'ahora'    => date('Y-m-d H:i:s'),
    ]);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    json_respuesta(['ok' => false, 'error' => 'Usa GET accion=leer o POST'], 405);
}

if ($accion === 'enviar') {
    if (!verificar_csrf(is_string($csrf) ? $csrf : null)) {
        json_respuesta(['ok' => false, 'error' => 'Sesión caducada: recarga la página.'], 403);
    }

    $texto = trim((string) ($_POST['texto'] ?? ''));
    if ($texto === '') {
        json_respuesta(['ok' => false, 'error' => 'Escribe algo antes de enviar.'], 400);
    }
    if (mb_strlen($texto) > 500) {
        $texto = mb_substr($texto, 0, 500);
    }

    // anti-spam: máximo 1 mensaje cada 3 segundos por cuenta
    $st = $db->prepare('SELECT momento FROM chat WHERE cuenta_id = ? ORDER BY id DESC LIMIT 1');
    $st->execute([$cuenta['id']]);
    $ultimoMomento = $st->fetchColumn();
    if ($ultimoMomento && strtotime((string) $ultimoMomento) > time() - 3) {
        json_respuesta(['ok' => false, 'error' => 'Un momento entre mensajes…'], 429);
    }

    $st = $db->prepare('INSERT INTO chat (cuenta_id, mensaje) VALUES (?, ?)');
    $st->execute([$cuenta['id'], $texto]);
    $id = (int) $db->lastInsertId();

    $st = $db->prepare(
        'SELECT ch.id, cu.usuario, cu.rol, cu.avatar, ch.mensaje, ch.estado, ch.momento
         FROM chat ch JOIN cuentas cu ON cu.id = ch.cuenta_id
         WHERE ch.id = ? LIMIT 1'
    );
    $st->execute([$id]);
    $m = $st->fetch();

    json_respuesta(['ok' => true, 'mensaje' => chat_mensaje_json($m)]);
}

if ($accion === 'borrar') {
    if (($cuenta['rol'] ?? '') !== 'admin') {
        json_respuesta(['ok' => false, 'error' => 'Solo un administrador puede borrar mensajes.'], 403);
    }
    if (!verificar_csrf(is_string($csrf) ? $csrf : null)) {
        json_respuesta(['ok' => false, 'error' => 'Sesión caducada: recarga la página.'], 403);
    }
    $id = (int) ($_POST['id'] ?? 0);
    if ($id <= 0) {
        json_respuesta(['ok' => false, 'error' => 'Falta el mensaje a borrar.'], 400);
    }
    $st = $db->prepare("UPDATE chat SET estado = 'borrado' WHERE id = ?");
    $st->execute([$id]);
    json_respuesta(['ok' => true, 'borrado' => $id]);
}

json_respuesta(['ok' => false, 'error' => 'Acción desconocida'], 400);
