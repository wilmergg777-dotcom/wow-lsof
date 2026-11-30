<?php
/**
 * ShowAsteroidEventsAdminPage.php
 * -------------------------------------------------------------------
 * AstroIO v2.4.15 — Panel admin de los EVENTOS DE ASTEROIDE
 * -------------------------------------------------------------------
 *  - EVENTO 1: Asteroide Gigante Automático (cada N días, 1 a la vez)
 *  - EVENTO 2: Sistema PVE — Asteroide con Flota NPC (zona PVE)
 *
 * Cada evento tiene su bloque INDEPENDIENTE (config, acciones y estado).
 * Se pueden activar/desactivar por separado sin afectarse.
 * Patrón idéntico a ShowWeekendBoostAdminPage.
 */

if (!defined('INSIDE') && !defined('MODE')) {
    die('Hacking attempt');
}

function ShowAsteroidEventsAdmin()
{
    global $LNG, $USER;

    require_once ROOT_PATH . 'includes/classes/AsteroidGiantHelper.class.php';
    require_once ROOT_PATH . 'includes/classes/AsteroidPveHelper.class.php';

    $db      = Database::get();
    $message = '';
    $error   = '';

    // ═══════════════════════════════════════════════════════════════
    // PROCESAR ACCIONES POST
    // ═══════════════════════════════════════════════════════════════
    if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action'])) {

        $action = (string) $_POST['action'];

        // ─── EVENTO 1: GUARDAR ───
        if ($action === 'save_giant') {
            try {
                AsteroidGiantHelper::saveConfig(array(
                    'enabled'        => isset($_POST['g_enabled']) ? 1 : 0,
                    'interval_days'  => (int) ($_POST['g_interval_days']  ?? 16),
                    'duration_days'  => (int) ($_POST['g_duration_days']  ?? 7),
                    'min_metal'      => (int) ($_POST['g_min_metal']      ?? 5000000),
                    'max_metal'      => (int) ($_POST['g_max_metal']      ?? 50000000),
                    'crystal_pct_min'=> (int) ($_POST['g_crystal_min']    ?? 60),
                    'crystal_pct_max'=> (int) ($_POST['g_crystal_max']    ?? 90),
                    'deut_pct_min'   => (int) ($_POST['g_deut_min']       ?? 20),
                    'deut_pct_max'   => (int) ($_POST['g_deut_max']       ?? 40),
                    'bonus_percent'  => (int) ($_POST['g_bonus']          ?? 50),
                    'drop_chance'    => (int) ($_POST['g_drop_chance']    ?? 25),
                    'drop_min'       => (int) ($_POST['g_drop_min']       ?? 100),
                    'drop_max'       => (int) ($_POST['g_drop_max']       ?? 1000),
                ));
                AsteroidGiantHelper::getConfig(true);
                $message = '✅ EVENTO 1 (Asteroide Gigante): configuración guardada.';
            } catch (Exception $e) {
                $error = '❌ Error al guardar el Evento 1: ' . $e->getMessage();
            }
        }

        // ─── EVENTO 1: GENERAR AHORA ───
        elseif ($action === 'spawn_giant') {
            $message = '🪨 ' . AsteroidGiantHelper::adminSpawnNow();
        }

        // ─── EVENTO 1: ELIMINAR ACTIVO ───
        elseif ($action === 'clear_giant') {
            $message = '🗑️ ' . AsteroidGiantHelper::adminClearActive();
        }

        // ─── EVENTO 1: REINICIAR AGENDA ───
        elseif ($action === 'reset_giant') {
            $message = '⏱️ ' . AsteroidGiantHelper::adminResetSchedule();
        }

        // ─── EVENTO 1: FIJAR FECHA/HORA DE ACTIVACIÓN (v2.4.18) ───
        elseif ($action === 'schedule_giant') {
            $message = '📅 ' . AsteroidGiantHelper::adminSetNextSpawn((string) ($_POST['g_datetime'] ?? ''));
        }

        // ─── EVENTO 2: GUARDAR ───
        elseif ($action === 'save_pve') {
            try {
                AsteroidPveHelper::saveConfig(array(
                    'enabled'          => isset($_POST['p_enabled']) ? 1 : 0,
                    'interval_days'    => (int) ($_POST['p_interval_days']    ?? 3),
                    'duration_hours'   => (int) ($_POST['p_duration_hours']   ?? 48),
                    'max_simultaneous' => (int) ($_POST['p_max_simultaneous'] ?? 3),
                    'pve_galaxies'     => (string) ($_POST['p_galaxies']      ?? ''),
                    'min_metal'        => (int) ($_POST['p_min_metal']        ?? 10000000),
                    'max_metal'        => (int) ($_POST['p_max_metal']        ?? 80000000),
                    'bonus_percent'    => (int) ($_POST['p_bonus']            ?? 100),
                    'guaranteed_drop'  => isset($_POST['p_guaranteed_drop']) ? 1 : 0,
                    'npc_regen_hours'  => (int) ($_POST['p_regen_hours']      ?? 2),
                    'npc_regen_percent'=> (int) ($_POST['p_regen_percent']    ?? 50),
                    'npc_tech_attack'  => (int) ($_POST['p_tech_attack']      ?? 8),
                    'npc_tech_shield'  => (int) ($_POST['p_tech_shield']      ?? 8),
                    'npc_tech_armor'   => (int) ($_POST['p_tech_armor']       ?? 8),
                    'fleet_easy'       => (string) ($_POST['p_fleet_easy']    ?? ''),
                    'fleet_medium'     => (string) ($_POST['p_fleet_medium']  ?? ''),
                    'fleet_hard'       => (string) ($_POST['p_fleet_hard']    ?? ''),
                ));
                AsteroidPveHelper::getConfig(true);
                $message = '✅ EVENTO 2 (Asteroide PVE): configuración guardada.';
            } catch (Exception $e) {
                $error = '❌ Error al guardar el Evento 2: ' . $e->getMessage();
            }
        }

        // ─── EVENTO 2: GENERAR AHORA ───
        elseif ($action === 'spawn_pve') {
            $message = '⚔️ ' . AsteroidPveHelper::adminSpawnNow();
        }

        // ─── EVENTO 2: BORRAR SPAWN CONCRETO ───
        elseif ($action === 'delete_pve_spawn') {
            $message = '🗑️ ' . AsteroidPveHelper::adminDeleteSpawn((int) ($_POST['spawn_id'] ?? 0));
        }

        // ─── EVENTO 2: REINICIAR AGENDA ───
        elseif ($action === 'reset_pve') {
            $message = '⏱️ ' . AsteroidPveHelper::adminResetSchedule();
        }

        // ─── EVENTO 2: FIJAR FECHA/HORA DE ACTIVACIÓN (v2.4.18) ───
        elseif ($action === 'schedule_pve') {
            $message = '📅 ' . AsteroidPveHelper::adminSetNextSpawn((string) ($_POST['p_datetime'] ?? ''));
        }
    }

    // ═══════════════════════════════════════════════════════════════
    // CARGAR DATOS PARA LA VISTA
    // ═══════════════════════════════════════════════════════════════
    $giantCfg    = AsteroidGiantHelper::getConfig(true);
    $giantActive = AsteroidGiantHelper::getActiveGiant();
    $giantBanner = AsteroidGiantHelper::getBannerInfo();

    $pveCfg    = AsteroidPveHelper::getConfig(true);
    $pveSpawns = AsteroidPveHelper::getAllActive();
    if (!is_array($pveSpawns)) $pveSpawns = array();

    // Estado legible de cada asteroide PVE
    foreach ($pveSpawns as $k => $row) {
        $pveSpawns[$k]['npc_status']       = AsteroidPveHelper::npcStatus($row);
        $pveSpawns[$k]['expires_at_str']   = date('d/m/Y H:i', (int) $row['expires_at']);
        $pveSpawns[$k]['regen_at_str']     = ((int) $row['npc_regen_at'] > 0)
            ? date('d/m/Y H:i', (int) $row['npc_regen_at']) : '—';
        $pveSpawns[$k]['claimed_by_str']   = ((int) $row['claimed_by'] > 0)
            ? 'Usuario #' . (int) $row['claimed_by'] : '—';
    }

    $nextGiantStr = (!empty($giantCfg['next_spawn_at']))
        ? date('d/m/Y H:i', (int) $giantCfg['next_spawn_at']) : '—';

    // Fecha por defecto del próximo ciclo del Evento 2
    $nextPveStr = (!empty($pveCfg['next_spawn_at']))
        ? date('d/m/Y H:i', (int) $pveCfg['next_spawn_at']) : '—';

    // ASTROIO v2.4.18 — valor para los inputs datetime-local del panel
    $giantNextInput = (!empty($giantCfg['next_spawn_at']) && (int) $giantCfg['next_spawn_at'] > 0)
        ? date('Y-m-d\TH:i', (int) $giantCfg['next_spawn_at']) : '';
    $pveNextInput   = (!empty($pveCfg['next_spawn_at']) && (int) $pveCfg['next_spawn_at'] > 0)
        ? date('Y-m-d\TH:i', (int) $pveCfg['next_spawn_at']) : '';

    $template = new Template();
    $template->assign_vars(array(
        'message'            => $message,
        'error'              => $error,
        'giant_cfg'          => $giantCfg,
        'giant_active'       => $giantActive,
        'giant_banner'       => $giantBanner,
        'next_giant_str'     => $nextGiantStr,
        'pve_cfg'            => $pveCfg,
        'pve_spawns'         => $pveSpawns,
        'pve_spawns_count'   => count($pveSpawns),
        'next_pve_str'       => $nextPveStr,
        'giant_next_input'   => $giantNextInput,
        'pve_next_input'     => $pveNextInput,
    ));

    $template->show('asteroidEventsAdminPage.tpl');
}
