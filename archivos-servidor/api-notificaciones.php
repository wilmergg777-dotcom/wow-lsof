<?php
/**
 * API mínima para la app Android (KlikCuba) — notificaciones en tiempo real.
 *
 * La APK (servicio en segundo plano) consulta este archivo cada minuto con la
 * MISMA cookie de sesión que usa el WebView. Respuesta en JSON, muy pequeña:
 *  - ok: true
 *  - mayor: id más alto de TODAS las notificaciones del usuario (leído o no),
 *    para que la app sepa hasta dónde llegó y no repita avisos viejos.
 *  - items: las notificaciones SIN leer (máximo 20, la más vieja primero).
 *
 * Si no hay sesión válida responde 401 y la app simplemente espera al
 * siguiente ciclo (no gasta datos ni reintenta de forma agresiva).
 */
require_once __DIR__ . '/includes/auth.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, no-cache, must-revalidate');

$u = current_user();
if (!$u) {
    http_response_code(401);
    echo json_encode(['ok' => false, 'err' => 'sesion'], JSON_UNESCAPED_UNICODE);
    exit;
}

$uid = (int)$u['id'];

// Las sin leer (máximo 20, la más vieja primero: se notifican en orden)
$st = db()->prepare('SELECT id, title, body, created_at FROM notifications WHERE user_id = ? AND is_read = 0 ORDER BY id ASC LIMIT 20');
$st->execute([$uid]);
$items = [];
$mayor = 0;
foreach ($st->fetchAll() as $r) {
    $mayor = max($mayor, (int)$r['id']);
    $items[] = [
        'id'     => (int)$r['id'],
        'titulo' => (string)$r['title'],
        'cuerpo' => (string)($r['body'] ?? ''),
        'fecha'  => (string)$r['created_at'],
    ];
}

// El id más alto que EXISTE para este usuario (incluye los ya leídos),
// para que la APK ponga su puntero ahí y no repita avisos antiguos.
$st2 = db()->prepare('SELECT COALESCE(MAX(id), 0) m FROM notifications WHERE user_id = ?');
$st2->execute([$uid]);
$mayorTodos = (int)($st2->fetch()['m'] ?? 0);

echo json_encode([
    'ok'      => true,
    'sin_leer' => count($items),
    'mayor'   => max($mayor, $mayorTodos),
    'items'   => $items,
], JSON_UNESCAPED_UNICODE);
