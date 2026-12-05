<?php
/**
 * API · comandos — cola de órdenes del PANEL ADMIN · SERVIDOR.
 *
 * El admin apunta órdenes desde admin.php (REINICIAR JUEGO, PARAR, ARRANCAR,
 * REINICIAR SUPERNODO, LOGS). El agente del VPS (agente_mc4.py) las recoge
 * aquí con su clave de servidor, las ejecuta SOLO si están en su lista
 * blanca y devuelve el resultado por el mismo sitio.
 *
 * GET  /api/comandos.php   (X-Server-Key)  → órdenes pendientes y las marca «enviado»
 * POST /api/comandos.php   (X-Server-Key)  → resultados del agente
 *      { "resultados": [ { "id": 3, "ok": true, "salida": "…" } ] }
 */

define('MC4_JSON', true);
require_once __DIR__ . '/../boot.php';

if (!clave_servidor_valida()) {
    json_respuesta(['ok' => false, 'error' => 'Clave de servidor no válida'], 403);
}

$db = db();

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    try {
        $pendientes = $db->query(
            "SELECT id, comando FROM comandos WHERE estado = 'pendiente' ORDER BY id ASC LIMIT 10"
        )->fetchAll();
    } catch (PDOException $e) {
        json_respuesta(['ok' => false, 'error' => 'Falta la tabla comandos: importa sql/migracion_panel_admin.sql'], 500);
    }

    if ($pendientes) {
        $ids = implode(',', array_map(static fn ($p) => (int) $p['id'], $pendientes));
        $db->exec("UPDATE comandos SET estado = 'enviado' WHERE id IN ($ids)");
    }

    json_respuesta([
        'ok'       => true,
        'comandos' => array_map(static fn ($p) => [
            'id'      => (int) $p['id'],
            'comando' => $p['comando'],
        ], $pendientes),
    ]);
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $datos     = leer_cuerpo();
    $resultado = $datos['resultados'] ?? null;
    if (!is_array($resultado)) {
        json_respuesta(['ok' => false, 'error' => 'Falta resultados[]'], 400);
    }

    $act = $db->prepare(
        "UPDATE comandos SET estado = ?, resultado = ?, ejecutada = CURRENT_TIMESTAMP WHERE id = ?"
    );
    $tocados = 0;
    foreach ($resultado as $r) {
        $id     = (int) ($r['id'] ?? 0);
        $salida = (string) ($r['salida'] ?? '');
        if ($id <= 0) {
            continue;
        }
        $act->execute([
            !empty($r['ok']) ? 'ejecutado' : 'error',
            mb_substr($salida, 0, 8000),
            $id,
        ]);
        $tocados += $act->rowCount() > 0 ? 1 : 0;
    }
    json_respuesta(['ok' => true, 'guardados' => $tocados]);
}

json_respuesta(['ok' => false, 'error' => 'Usa GET o POST'], 405);
