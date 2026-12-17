<?php
/**
 * API de avisos para la app Android (KlikCuba).
 * ----------------------------------------------------
 * La APK consulta este endpoint una vez por minuto con la cookie de sesión
 * guardada y muestra cada notificación NUEVA del usuario como aviso del
 * sistema (MainActivity.java → pedirAvisosRed()).
 *
 * Respuesta JSON esperada por la APK:
 *  {
 *    "ok": true,
 *    "mayor": 123,                            <- id más alto del usuario
 *    "items": [ {"id":123,"titulo":"...","cuerpo":"..."} ]
 *  }
 *
 * Seguridad: solo devuelve las notificaciones del usuario de la sesión
 * (nunca de otros usuarios). Sin sesión → 401 y la APK simplemente reintenta
 * en el próximo ciclo.
 */
require_once __DIR__ . '/includes/auth.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, no-cache, must-revalidate');

$u = current_user();
if (!$u) {
    http_response_code(401);
    echo json_encode(['ok' => false], JSON_UNESCAPED_UNICODE);
    exit;
}

// Las 30 notificaciones más recientes del usuario (la APK solo dispara las
// que tengan id mayor que el último visto; la primera vez solo se ancla).
$st = db()->prepare('SELECT id, title, body FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 30');
$st->execute([(int)$u['id']]);
$items = [];
$mayor = -1;
foreach ($st->fetchAll() as $n) {
    $nid = (int)$n['id'];
    if ($nid > $mayor) $mayor = $nid;
    $items[] = ['id' => $nid, 'titulo' => (string)$n['title'], 'cuerpo' => mb_substr((string)$n['body'], 0, 300)];
}

echo json_encode(['ok' => true, 'mayor' => $mayor, 'items' => $items], JSON_UNESCAPED_UNICODE);
