<?php
/**
 * ShowWarConfigAdminPage - Panel admin de CONFIGURACION del sistema WAR
 * AstroIO v1.0 — WAR 3D
 *
 * IMPORTANTE: es una FUNCION, no una clase (como ShowWarAdminPage).
 * Se llama desde admin.php?page=warconfig
 *
 * Complementa al panel de batallas (admin.php?page=war) con:
 *  - Temporada: crear (nombre + duracion manual), cerrar, pausar hasta una
 *    fecha (reanudacion automatica) y reanudar ahora.
 *  - Canje: dias de la ventana (default 3), pool de NTX-20, ampliar canje,
 *    cerrar canje. El boton de canje de los jugadores solo aparece con la
 *    ventana abierta y desaparece solo al empezar otra temporada.
 *  - Reglas: multiplicadores de resultado (victoria/empate/derrota),
 *    factor de Monedas de Guerra, base de participacion, maximo de puntos,
 *    probabilidad de cartas, tope de bonos y declarantes maximos.
 *  - Inscripcion: gratis por defecto (D6) — el admin fija modo, recurso y
 *    monto ANTES de abrir la temporada.
 *  - Tienda WAR: CRUD de articulos.
 *  - Emblemas: catalogo de los 20 emblemas 3D.
 *  - Logs: ultimas acciones del sistema WAR.
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';
require_once 'includes/classes/WarShopHelper.class.php';
require_once 'includes/classes/WarEmblemHelper.class.php';

function ShowWarConfigAdmin()
{
    global $USER, $LNG;

    if ((int)$USER['authlevel'] < 1) {
        message('Sin permisos', 'No eres administrador.', 'admin.php', false);
        return;
    }

    $p  = DB_PREFIX;
    $db = Database::get();
    $mode = HTTP::_GP('mode', '');
    $tab  = HTTP::_GP('tab', 'temporada');
    if (!in_array($tab, array('temporada', 'canje', 'reglas', 'inscripcion', 'tienda', 'emblemas', 'logs'))) {
        $tab = 'temporada';
    }

    // ============================================================
    // ACCIONES
    // ============================================================
    if ($mode !== '') {
        $msg = '';
        switch ($mode) {

            case 'create':
                // Crear (o abrir) temporada: nombre + duracion manual
                $nombre     = HTTP::_GP('nombre', 'Guerra WAR');
                $horas      = (int)HTTP::_GP('horas', 168);
                $durBatalla = (int)HTTP::_GP('dur_batalla', 7);
                $cooldown   = (int)HTTP::_GP('cooldown', 7);
                if ($horas < 1)      $horas = 168;
                if ($horas > 840)    $horas = 840;
                if ($durBatalla < 1) $durBatalla = 7;
                if ($durBatalla > 168) $durBatalla = 168;
                if ($cooldown < 0)   $cooldown = 0;
                if ($cooldown > 168) $cooldown = 168;
                WarHelper::activateSeason($nombre, $horas, $durBatalla, $cooldown);
                WarHelper::log((int)$USER['id'], 'season_activated', "Nombre: {$nombre}, Horas: {$horas}, Batalla: {$durBatalla}h, Cooldown: {$cooldown}h");
                $msg = 'Temporada creada y activada: ' . htmlspecialchars($nombre) . ' (' . $horas . ' h).';
                break;

            case 'close':
                WarHelper::closeSeason();
                WarHelper::log((int)$USER['id'], 'season_closed', 'Temporada cerrada por admin');
                $msg = 'Temporada cerrada. La ventana de canje quedo abierta.';
                break;

            case 'pause_until':
                // Pausar la temporada hasta una fecha (reanudacion automatica)
                $hasta = trim(HTTP::_GP('pausa_hasta', ''));
                $ts = $hasta !== '' ? (int)strtotime($hasta) : 0;
                if ($ts <= (int)TIMESTAMP) {
                    $msg = 'La fecha de reanudacion debe ser posterior a ahora (formato: 2026-01-31 20:00).';
                } else {
                    WarHelper::pauseSeason($ts);
                    WarHelper::log((int)$USER['id'], 'season_paused', 'Pausada hasta ' . $hasta . ' (ts ' . $ts . ')');
                    $msg = 'Temporada pausada hasta ' . htmlspecialchars($hasta) . '. Se reanuda sola y la fecha de fin se desplaza.';
                }
                break;

            case 'pause':
                WarHelper::pauseSeason();
                WarHelper::log((int)$USER['id'], 'season_paused', 'Pausada indefinidamente');
                $msg = 'Temporada pausada indefinidamente.';
                break;

            case 'resume':
                WarHelper::resumeSeason();
                WarHelper::log((int)$USER['id'], 'season_resumed', 'Reanudada por admin');
                $msg = 'Temporada reanudada (el tiempo pausado se compensa en la fecha de fin).';
                break;

            case 'canje_save':
                $canjeDias = (int)HTTP::_GP('canje_dias', 3);
                $pool      = (int)HTTP::_GP('pool_ntx20', 0);
                if ($canjeDias < 1) $canjeDias = 3;
                if ($canjeDias > 30) $canjeDias = 30;
                if ($pool < 0)      $pool = 0;
                $now = (int)TIMESTAMP;
                $db->query(
                    "UPDATE `{$p}war_seasons`
                     SET `canje_dias` = {$canjeDias}, `pool_ntx20` = {$pool}, `updated_at` = {$now}
                     WHERE `id` = 1"
                );
                WarHelper::log((int)$USER['id'], 'canje_config', "Dias: {$canjeDias}, Pool: {$pool}");
                $msg = 'Configuracion de canje guardada: ventana de ' . $canjeDias . ' dias, pool ' . $pool . ' NTX-20.';
                break;

            case 'canje_extend':
                $dias = (int)HTTP::_GP('dias', 3);
                WarHelper::extendCanje($dias);
                WarHelper::log((int)$USER['id'], 'canje_extend', "Canje ampliado {$dias} dias");
                $msg = 'Ventana de canje ampliada ' . $dias . ' dia(s) mas.';
                break;

            case 'canje_close':
                WarHelper::cerrarCanje();
                WarHelper::log((int)$USER['id'], 'canje_close', 'Canje cerrado por admin');
                $msg = 'Ventana de canje cerrada: el boton ya no se ve para los jugadores.';
                break;

            case 'reglas_save':
                $mv = max(0, min(500, (int)HTTP::_GP('mult_victoria', 100)));
                $me = max(0, min(500, (int)HTTP::_GP('mult_empate', 50)));
                $md = max(0, min(500, (int)HTTP::_GP('mult_derrota', 25)));
                $fm = max(0, min(200, (int)HTTP::_GP('factor_monedas', 50)));
                $bp = max(0, min(50, (int)HTTP::_GP('base_participacion', 2)));
                $mp = max(1, min(1000, (int)HTTP::_GP('max_puntos_guerra', 20)));
                $pc = max(0, min(100, (int)HTTP::_GP('prob_cartas', 10)));
                $tb = max(0, min(100, (int)HTTP::_GP('tope_bonos', 15)));
                $dm = max(0, min(10, (int)HTTP::_GP('declarantes_max', 2)));
                $now = (int)TIMESTAMP;
                $db->query(
                    "UPDATE `{$p}war_seasons`
                     SET `multiplicador_victoria` = {$mv}, `multiplicador_empate` = {$me},
                         `multiplicador_derrota` = {$md}, `factor_monedas` = {$fm},
                         `base_participacion` = {$bp}, `max_puntos_guerra` = {$mp},
                         `prob_cartas` = {$pc}, `tope_bonos` = {$tb}, `declarantes_max` = {$dm},
                         `updated_at` = {$now}
                     WHERE `id` = 1"
                );
                WarHelper::log((int)$USER['id'], 'reglas_save', "V {$mv} / E {$me} / D {$md}, monedas {$fm}%, base {$bp}, max {$mp}, cartas {$pc}%, tope {$tb}%");
                $msg = 'Reglas de la temporada guardadas.';
                break;

            case 'inscripcion_save':
                $modo    = HTTP::_GP('inscripcion_modo', 'gratis');
                if (!in_array($modo, array('gratis', 'recursos', 'ntx20'))) $modo = 'gratis';
                $recurso = HTTP::_GP('inscripcion_recurso', 'metal');
                if (!in_array($recurso, array('metal', 'crystal', 'deuterium'))) $recurso = 'metal';
                $monto   = max(0, (int)HTTP::_GP('inscripcion_monto', 0));
                $now = (int)TIMESTAMP;
                $db->query(
                    "UPDATE `{$p}war_seasons`
                     SET `inscripcion_modo` = '{$modo}', `inscripcion_recurso` = '{$recurso}', `inscripcion_monto` = {$monto}, `updated_at` = {$now}
                     WHERE `id` = 1"
                );
                WarHelper::log((int)$USER['id'], 'inscripcion_save', "Modo: {$modo}, recurso: {$recurso}, monto: {$monto}");
                $msg = $modo === 'gratis'
                    ? 'Inscripcion marcada como GRATIS (por defecto).'
                    : 'Inscripcion guardada: ' . $monto . ' (' . ($modo === 'ntx20' ? 'NTX-20' : $recurso) . ') por alianza al declarar guerra.';
                break;

            case 'shop_save':
                $id   = (int)HTTP::_GP('shop_id', 0);
                $nom  = trim(HTTP::_GP('shop_nombre', ''));
                $des  = trim(HTTP::_GP('shop_desc', ''));
                $tipo = HTTP::_GP('shop_tipo', 'escudo');
                if (!in_array($tipo, array('escudo', 'potenciador', 'cofre_alianza', 'lote_naves', 'contenedor', 'cofre'))) $tipo = 'escudo';
                $itemId  = trim(HTTP::_GP('shop_item_id', ''));
                $cantidad = max(1, (int)HTTP::_GP('shop_cantidad', 1));
                $valor   = max(0, (int)HTTP::_GP('shop_valor', 0));
                $precio  = max(0, (int)HTTP::_GP('shop_precio', 100));
                $activo  = (int)HTTP::_GP('shop_activo', 1);
                $orden   = max(0, (int)HTTP::_GP('shop_orden', 0));
                if ($nom === '') {
                    $msg = 'El nombre del articulo es obligatorio.';
                    break;
                }
                $nom = addslashes($nom);
                $des = addslashes($des);
                $itemId = addslashes($itemId);
                $now = (int)TIMESTAMP;
                if ($id > 0) {
                    $db->query(
                        "UPDATE `{$p}war_shop_items`
                         SET `nombre` = '{$nom}', `descripcion` = '{$des}', `tipo` = '{$tipo}',
                             `item_id` = '{$itemId}', `cantidad` = {$cantidad}, `valor` = {$valor},
                             `precio` = {$precio}, `activo` = {$activo}, `orden` = {$orden}
                         WHERE `id` = {$id}"
                    );
                    $msg = 'Articulo actualizado.';
                } else {
                    $codigo = 'custom_' . $now;
                    $db->query(
                        "INSERT INTO `{$p}war_shop_items`
                            (`codigo`, `nombre`, `descripcion`, `tipo`, `item_id`, `cantidad`, `valor`, `precio`, `icono`, `activo`, `orden`)
                         VALUES
                            ('{$codigo}', '{$nom}', '{$des}', '{$tipo}', '{$itemId}', {$cantidad}, {$valor}, {$precio}, '', {$activo}, {$orden})"
                    );
                    $msg = 'Articulo creado.';
                }
                WarHelper::log((int)$USER['id'], 'shop_save', 'Item WAR guardado');
                break;

            case 'shop_delete':
                $id = (int)HTTP::_GP('shop_id', 0);
                if ($id > 0) {
                    $db->query("DELETE FROM `{$p}war_shop_items` WHERE `id` = {$id}");
                    $msg = 'Articulo eliminado.';
                }
                break;

            case 'shop_toggle':
                $id = (int)HTTP::_GP('shop_id', 0);
                if ($id > 0) {
                    $db->query("UPDATE `{$p}war_shop_items` SET `activo` = 1 - `activo` WHERE `id` = {$id}");
                    $msg = 'Estado del articulo cambiado.';
                }
                break;
        }

        if ($msg !== '') {
            HTTP::redirectTo('admin.php?page=warconfig&tab=' . $tab . '&msg=' . rawurlencode($msg));
        }
        HTTP::redirectTo('admin.php?page=warconfig&tab=' . $tab);
        return;
    }

    // ============================================================
    // DATOS
    // ============================================================
    $season = WarHelper::getSeason();
    $canjeDisp = WarHelper::canjeDisponible();
    $canjeLeft = WarHelper::canjeTimeLeft();

    $shopItems = WarShopHelper::getItems(false);
    if (!$shopItems) $shopItems = array();

    $emblems = WarEmblemHelper::getCatalog();
    if (!$emblems) $emblems = array();

    $logs = $db->select(
        "SELECT `id`, `user_id`, `battle_id`, `accion`, `detalle`, `fecha`
         FROM `{$p}war_log`
         ORDER BY `id` DESC
         LIMIT 50"
    );
    if (!$logs) $logs = array();

    // Resumen de canjes de la temporada
    $canjesResumen = array(
        'total_canjeado' => 0,
        'jugadores'      => 0,
    );
    $rowC = $db->selectSingle(
        "SELECT COALESCE(SUM(`ntx_entregado`), 0) AS t, COUNT(*) AS c FROM `{$p}war_canjes`"
    );
    if (!empty($rowC)) {
        $canjesResumen['total_canjeado'] = (int)$rowC['t'];
        $canjesResumen['jugadores']      = (int)$rowC['c'];
    }

    $msg = HTTP::_GP('msg', '');

    // ============================================================
    // RENDER
    // ============================================================
    $template = new Template();
    $template->assign_vars(array(
        'wcfg_season'      => $season,
        'wcfg_tab'         => $tab,
        'wcfg_canje_disp'  => $canjeDisp,
        'wcfg_canje_left'  => $canjeLeft,
        'wcfg_shop_items'  => $shopItems,
        'wcfg_emblems'     => $emblems,
        'wcfg_logs'        => $logs,
        'wcfg_canjes_res'  => $canjesResumen,
        'wcfg_msg'         => $msg,
    ));
    $template->show('warConfigAdminPage.tpl');
}
