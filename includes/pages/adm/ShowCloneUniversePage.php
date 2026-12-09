<?php

if (!allowedTo(str_replace(array(dirname(__FILE__), '\\', '/', '.php'), '', __FILE__))) throw new Exception("Permission error!");

require_once ROOT_PATH . 'includes/classes/AstroioUniverseHelper.class.php';

function ShowCloneUniversePage()
{
    global $LNG;

    $message = '';

    // Si el formulario fue enviado
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] == 'clone') {
        $destino = (int)$_POST['destino'];

        if (empty($destino) || $destino === 1) {
            $message = "<div style='color:#ff4444; font-weight:bold; padding:10px; background:#2a0000; border:1px solid #ff4444; border-radius:5px;'> El número del universo destino debe ser distinto de 1 (uni1 es la referencia con TODOS los cambios).</div>";
        } else {
            // Quitamos el límite de tiempo para que no se caiga el servidor
            set_time_limit(0);
            ini_set('memory_limit', '512M');

            $message = procesarCreacion($destino);
        }
    }

    $template = new template();
    $template->assign_vars(array(
        'message'   => $message,
        'actionUrl' => 'admin.php?page=cloneuniverse'
    ));

    $template->show('page.admin.cloneuniverse.tpl');
}

/**
 * AstroIO v7.31 — CREA/REPARA un universo con la estructura COMPLETA de uni1.
 * ═══════════════════════════════════════════════════════════════
 * Antes: copiaba la estructura de un universo ORIGEN elegido y solo las
 * tablas conocidas → los universos nuevos (uni3/4/5) quedaron con 6 tablas
 * de 228 y les faltaban naves/vars, norio, ediciones, talentos, etc.
 *
 * Ahora: estructura SIEMPRE desde uni1 (referencia), catálogos estáticos
 * copiados desde uni1 y TODAS las tablas dinámicas vacías — un universo
 * nuevo idéntico al universo 1 pero listo para empezar de cero.
 * Tambiém REPARA universos incompletos: si el destino ya existía (uni2..5),
 * se recrea cada tabla completa desde uni1.
 * ═══════════════════════════════════════════════════════════════
 */
function procesarCreacion($destino)
{
    // --- OBTENER CREDENCIALES ---
    // Intentamos usar las credenciales del formulario o las globales del juego
    $dbHost = !empty($_POST['db_host']) ? $_POST['db_host'] : (isset($GLOBALS['database']['host']) ? $GLOBALS['database']['host'] : '');
    $dbUser = !empty($_POST['db_user']) ? $_POST['db_user'] : (isset($GLOBALS['database']['user']) ? $GLOBALS['database']['user'] : '');
    $dbPass = !empty($_POST['db_pass']) ? $_POST['db_pass'] : (isset($GLOBALS['database']['password']) ? $GLOBALS['database']['password'] : '');
    $dbName = !empty($_POST['db_name']) ? $_POST['db_name'] : (isset($GLOBALS['database']['databasename']) ? $GLOBALS['database']['databasename'] : '');

    if (empty($dbHost) || empty($dbUser) || empty($dbName)) {
        return "<div style='color:#ff4444; padding:10px; background:#2a0000; border:1px solid #ff4444; border-radius:5px;'> No se pudieron obtener las credenciales de la base de datos. Por favor, rellena los campos de conexión en el formulario.</div>";
    }

    try {
        $pdo = new PDO("mysql:host=$dbHost;dbname=$dbName;charset=utf8mb4", $dbUser, $dbPass);
        $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    } catch (PDOException $e) {
        return "<div style='color:#ff4444; padding:10px; background:#2a0000; border:1px solid #ff4444; border-radius:5px;'> Error de conexión a la BD: " . $e->getMessage() . "</div>";
    }

    $log  = "<h3 style='color:#00e0ff;'>Creando Universo $destino con la estructura COMPLETA de uni1...</h3>";
    $log .= "<div style='max-height:400px; overflow-y:auto; background:#000; padding:15px; border:1px solid #00e0ff; font-family:monospace; font-size:12px; border-radius:5px;'>";

    try {
        $res = AstroioUniverseHelper::crearEstructuraDesdeUni1($pdo, $destino);
    } catch (Exception $e) {
        return "<div style='color:#ff4444; padding:10px; background:#2a0000; border:1px solid #ff4444; border-radius:5px;'> " . $e->getMessage() . "</div>";
    }

    $log .= "<div style='color:#00ff00;'> Tablas creadas/recreadas desde uni1: " . $res['creadas'] . "</div>";
    $log .= "<div style='color:#ffff00;'> Catálogos estáticos copiados con datos: " . $res['estaticas'] . "</div>";
    $log .= "<div style='color:#8aa0b5;'> Tablas dinámicas (usuarios, planetas, flotas, wallets, logs...) dejadas VACÍAS</div>";
    if (!empty($res['errores'])) {
        $log .= "<div style='color:#ff4444;'><b>Errores (" . count($res['errores']) . "):</b></div>";
        foreach ($res['errores'] as $err) {
            $log .= "<div style='color:#ff4444;'> " . htmlspecialchars($err) . "</div>";
        }
    }

    // El universo se crea desactivado para que el propietario lo revise antes de abrirlo
    try {
        $pdo->exec("UPDATE uni" . (int)$destino . "_config SET game_disable = 1");
        $log .= "<div style='color:#00e0ff;'> Universo " . $destino . " creado DESACTIVADO (game_disable = 1): actívalo en el panel de universos cuando lo revises.</div>";
    } catch (Exception $e) {
        $log .= "<div style='color:#ff4444;'> Aviso: no se pudo poner game_disable: " . htmlspecialchars($e->getMessage()) . "</div>";
    }

    $log .= "</div>";

    $log .= "<div style='margin-top:20px; padding:15px; background:rgba(0,224,255,0.1); border:1px solid #00e0ff; border-radius:8px;'>";
    $log .= "<h4 style='color:#00e0ff; margin-top:0;'> Resumen</h4>";
    $log .= "<p style='color:#00ff00;'>El universo <b>$destino</b> tiene ahora <b>TODAS</b> las tablas del universo 1 con los últimos cambios (naves/vars, norio, ediciones/mejoras, talentos, contenedores, war, wallet...) y sus catálogos. Aparecerá en el login porque ya tiene su fila de configuración.</p>";
    if (!empty($res['errores'])) {
        $log .= "<p style='color:#ff4444;'><b> Tablas con errores:</b> " . count($res['errores']) . "</p>";
    }
    $log .= "</div>";

    return $log;
}
