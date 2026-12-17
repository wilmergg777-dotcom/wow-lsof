<?php
/**
 * AstroIO v2.7 - ShowFleetToolsPage
 * Controlador de Herramientas de Flota
 *
 * NUEVO: Lee $_GET['vel'] para la velocidad de vuelo (1-10)
 * y la pasa al Helper para recalcular tiempo y consumo.
 *
 * NUEVO: reunirFlotas() ahora ENVÍA las flotas de verdad usando
 * FleetFunctions::sendFleet(). Los planetas sin suficiente deuterio
 * se saltan y sus naves se quedan en el planeta.
 *
 * NUEVO: reunirRecursos() ahora ENVÍA las naves de carga (202, 203, 217)
 * con los recursos al planeta actual.
 *
 * NUEVO: distribuirRecursos() ahora ENVÍA los recursos desde el planeta
 * actual a los planetas marcados.
 *
 * NUEVO: multiExpediciones() ahora ENVÍA X flotas a expedición (slot 16)
 * con las MISMAS naves en cada una. El consumo es por expedición.
 *
 * CORREGIDO: multiExpediciones() ya NO resta las naves manualmente.
 * sendFleet() las resta automáticamente. Solo restamos el deuterio.
 *
 * NUEVO: Verificacion de VIP activo para Multi-Expediciones.
 *
 * v2.7 (VIP SLOTS FIX):
 *  - show() y multiExpediciones() ahora usan
 *    FleetFunctions::getExpeditionLimit($USER) para calcular los slots
 *    de expedición, que YA incluye el bonus VIP (+1 o +2 según pack).
 *  - Antes se usaba floor(sqrt(tech124)) puro, ignorando el VIP.
 *  - El template ahora muestra los slots con VIP incluido.
 *
 * v7.42 (FIX HY093 en reunirRecursos):
 *  - Las consultas UPDATE de reunirRecursos() NO tenían WHERE: faltaba
 *    la cláusula "WHERE `id` = :pid", por lo que PDO veía 5 tokens
 *    (:m,:c,:d,:n932,:n933) y 6 parámetros (incluido :pid) ->
 *    "SQLSTATE[HY093]: Invalid parameter number".
 *  - Además, sin WHERE el UPDATE habría restado los recursos a TODOS
 *    los planetas del universo. Corregido en la deducción principal y
 *    en la compensación del catch.
 */
if (!defined('MODE')) exit;

require_once 'includes/classes/FleetToolsHelper.class.php';
require_once 'includes/classes/class.FleetFunctions.php';

class ShowFleetToolsPage extends AbstractGamePage
{
    public function __construct()
    {
        parent::__construct();
    }

    public function show()
    {
        global $USER, $PLANET, $LNG;

        $tab = isset($_GET['tab']) ? $_GET['tab'] : 'dashboard';
        $validTabs = array('dashboard', 'reunir-flotas', 'reunir-recursos', 'distribuir', 'multi-exped');
        if (!in_array($tab, $validTabs)) {
            $tab = 'dashboard';
        }

        // Leer velocidad desde URL (default 10 = 100%)
        $velocidadActual = isset($_GET['vel']) ? (int)$_GET['vel'] : 10;
        if ($velocidadActual < 1 || $velocidadActual > 10) {
            $velocidadActual = 10;
        }

        // Datos comunes
        $navesCarga    = FleetToolsHelper::getShipsByType($PLANET, 'cargo');
        $navesExped    = FleetToolsHelper::getShipsByType($PLANET, 'exped');
        $todosPlanetas = FleetToolsHelper::getPlanetasConRecursos($USER['id']);
        $otrosPlanetas = FleetToolsHelper::getOtrosPlanetas($USER['id'], $PLANET['id']);

        // Planetas con naves desglosadas + tiempo + consumo (para Reunir Flotas)
        $planetasNaves = FleetToolsHelper::getPlanetasConNavesYTiempo(
            $USER['id'],
            $PLANET['id'],
            $USER,
            $velocidadActual
        );

        // Planetas con recursos + naves de carga + tiempo + consumo (para Reunir Recursos)
        $planetasRecursos = FleetToolsHelper::getPlanetasParaReunirRecursos(
            $USER['id'],
            $PLANET['id'],
            $USER,
            $velocidadActual
        );

        // Info para Distribuir Recursos (origen + destinos con tiempo y consumo)
        $distribuirInfo = FleetToolsHelper::getInfoParaDistribuir(
            $USER['id'],
            $PLANET['id'],
            $USER,
            $velocidadActual
        );

        // Info para Multi-Expediciones (slots + naves + tiempo/consumo base)
        $multiExpedInfo = FleetToolsHelper::getInfoParaMultiExpediciones(
            $USER['id'],
            $PLANET['id'],
            $USER,
            $velocidadActual
        );

        // ==========================================
        // VERIFICAR VIP ACTIVO (para Multi-Expediciones)
        // ==========================================
        $prefixVip = defined('DB_PREFIX') ? DB_PREFIX : 'uni1_';
        $dbVip = Database::get();

        $vipActivo = false;
        try {
            $sqlVip = "SELECT `vip_active`, `vip_end` FROM `".$prefixVip."users_vip` WHERE `user_id` = :uid LIMIT 1";
            $vipData = $dbVip->selectSingle($sqlVip, array(':uid' => $USER['id']));

            if (!empty($vipData) && (int)$vipData['vip_active'] === 1 && (int)$vipData['vip_end'] > TIMESTAMP) {
                $vipActivo = true;
            }
        } catch (Exception $e) {
            // Si la tabla no existe, dejamos vip_activo = false
            $vipActivo = false;
        }

        // Totales Reunir Flotas
        $totalPlanetasNaves  = 0;
        $totalNavesGlobal    = 0;
        $totalConsumoGlobal  = 0;
        foreach ($planetasNaves as $pRow) {
            $totalPlanetasNaves++;
            $totalNavesGlobal   += (int)$pRow['total_naves'];
            $totalConsumoGlobal += (int)$pRow['consumo'];
        }

        // Totales Reunir Recursos
        $totalPlanetasRec    = 0;
        $totalRecMetal       = 0;
        $totalRecCrystal     = 0;
        $totalRecDeut        = 0;
        $totalRecNaves       = 0;
        $totalRecConsumo     = 0;
        foreach ($planetasRecursos as $pRow) {
            if ($pRow['es_destino']) {
                continue;
            }
            $totalPlanetasRec++;
            $totalRecMetal   += (int)$pRow['carga_metal'];
            $totalRecCrystal += (int)$pRow['carga_crystal'];
            $totalRecDeut    += (int)$pRow['carga_deuterium'];
            $totalRecNaves   += (int)$pRow['total_naves_carga'];
            $totalRecConsumo += (int)$pRow['consumo'];
        }

        // ============================================
        // ASTROIO v2.7 - Slots de expedicion CON VIP incluido
        // getExpeditionLimit() ya suma el bonus VIP (+1 o +2)
        // ============================================
        $maxSlotsShow = (int) FleetFunctions::getExpeditionLimit($USER);

        $dbShow   = Database::get();
        $usedShow = $dbShow->selectSingle(
            "SELECT COUNT(*) AS total FROM `".DB_PREFIX."fleets`
             WHERE `fleet_owner` = :uid AND `fleet_mission` = 15 AND `fleet_mess` = 0",
            array(':uid' => $USER['id'])
        );
        $usedSlotsShow = !empty($usedShow) ? (int)$usedShow['total'] : 0;
        $slotsLibres   = max(0, $maxSlotsShow - $usedSlotsShow);

        // Sobreescribir multi_exped_info para que el template muestre los valores con VIP
        if (is_array($multiExpedInfo)) {
            $multiExpedInfo['slots_max']    = $maxSlotsShow;
            $multiExpedInfo['slots_libres'] = $slotsLibres;
        }
        // ============================================
        // FIN ASTROIO v2.7
        // ============================================

        // ============================================
        // v7.41 — TOKEN DE UN SOLO USO (anti doble envío): cada render genera
        // un token nuevo guardado en la sesión; la acción POST lo consume.
        // El re-POST del navegador (botón "atrás" o refresco del POST) llega
        // con un token ya usado y NO vuelve a enviar flotas ni a deducir.
        // ============================================
        $ftToken = bin2hex(random_bytes(8));
        if (!isset($_SESSION['fleettools_tokens']) || !is_array($_SESSION['fleettools_tokens'])) {
            $_SESSION['fleettools_tokens'] = array();
        }
        $_SESSION['fleettools_tokens'][] = $ftToken;
        if (count($_SESSION['fleettools_tokens']) > 12) {
            $_SESSION['fleettools_tokens'] = array_slice($_SESSION['fleettools_tokens'], -12);
        }

        // v7.41 — feedback real del envío (antes la plantilla no mostraba nada)
        $ftError    = isset($_GET['error'])    ? (string)$_GET['error']    : '';
        $ftSuccess  = isset($_GET['success'])  ? (string)$_GET['success']  : '';
        $ftEnviadas = isset($_GET['enviadas']) ? (int)$_GET['enviadas']    : 0;
        $ftSaltadas = isset($_GET['saltadas']) ? (int)$_GET['saltadas']    : 0;
        $ftMotivo   = isset($_GET['motivo'])   ? (string)$_GET['motivo']   : '';

        $favoritos     = FleetToolsHelper::getFavoritos($USER['id']);

        $this->assign(array(
            'tab_active'           => $tab,
            'naves_carga'          => $navesCarga,
            'naves_exped'          => $navesExped,
            'todos_planetas'       => $todosPlanetas,
            'otros_planetas'       => $otrosPlanetas,
            'planetas_naves'       => $planetasNaves,
            'total_planetas_naves' => $totalPlanetasNaves,
            'total_naves_global'   => $totalNavesGlobal,
            'total_consumo_global' => $totalConsumoGlobal,
            'planetas_recursos'    => $planetasRecursos,
            'total_planetas_rec'   => $totalPlanetasRec,
            'total_rec_metal'      => $totalRecMetal,
            'total_rec_crystal'    => $totalRecCrystal,
            'total_rec_deut'       => $totalRecDeut,
            'total_rec_naves'      => $totalRecNaves,
            'total_rec_consumo'    => $totalRecConsumo,
            'distribuir_info'      => $distribuirInfo,
            'multi_exped_info'     => $multiExpedInfo,
            'velocidad_actual'     => $velocidadActual,
            'slots_libres'         => $slotsLibres,
            'favoritos'            => $favoritos,
            'ft_token'             => $ftToken,
            'ft_error'             => $ftError,
            'ft_success'           => $ftSuccess,
            'ft_enviadas'          => $ftEnviadas,
            'ft_saltadas'          => $ftSaltadas,
            'ft_motivo'            => $ftMotivo,
            'vip_activo'           => $vipActivo,
            'planeta_actual'       => array(
                'id'     => $PLANET['id'],
                'galaxy' => $PLANET['galaxy'],
                'system' => $PLANET['system'],
                'planet' => $PLANET['planet'],
                'name'   => $PLANET['name'],
            ),
        ));

        $this->display('page.fleettools.default.tpl');
    }

    // =====================================================
    // v7.41 — anti doble envío: valida y CONSUME el token de un solo uso.
    // true = POST original; false = re-POST (atrás/F5) o envío sin token.
    // =====================================================
    private function consumirToken()
    {
        $token = isset($_POST['ft_token']) ? (string)$_POST['ft_token'] : '';
        if ($token === '' || !isset($_SESSION['fleettools_tokens']) || !is_array($_SESSION['fleettools_tokens'])) {
            return false;
        }
        $pos = array_search($token, $_SESSION['fleettools_tokens'], true);
        if ($pos === false) {
            return false;
        }
        unset($_SESSION['fleettools_tokens'][$pos]);
        $_SESSION['fleettools_tokens'] = array_values($_SESSION['fleettools_tokens']);
        return true;
    }

    // =====================================================
    // REUNIR FLOTAS
    // =====================================================

    public function reunirFlotas()
    {
        global $USER, $PLANET, $resource;

        $planetas  = isset($_POST['planetas']) ? (array)$_POST['planetas'] : array();
        $velocidad = isset($_POST['velocidad']) ? (int)$_POST['velocidad'] : 10;

        if ($velocidad < 1 || $velocidad > 10) {
            $velocidad = 10;
        }

        // v7.41 — anti doble envío (atrás/F5 re-lanza el POST)
        if (!$this->consumirToken()) {
            $this->redirectTo('game.php?page=fleettools&tab=reunir-flotas&error=duplicado');
            return;
        }

        if (empty($planetas)) {
            $this->redirectTo('game.php?page=fleettools&tab=reunir-flotas&error=no_planetas');
            return;
        }

        $prefix = DB_PREFIX;
        $db     = Database::get();

        $destino = array(
            'id'     => (int)$PLANET['id'],
            'owner'  => (int)$USER['id'],
            'galaxy' => (int)$PLANET['galaxy'],
            'system' => (int)$PLANET['system'],
            'planet' => (int)$PLANET['planet'],
            'type'   => 1,
        );

        $flyableShipIds = array(202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 213, 214, 215, 219, 220);

        $shipColumns = array(
            'small_ship_cargo', 'big_ship_cargo', 'light_hunter', 'heavy_hunter',
            'crusher', 'battle_ship', 'colonizer', 'recycler', 'spy_sonde',
            'bomber_ship', 'solar_satelit', 'destructor', 'dearth_star',
            'battleship', 'giga_recykler', 'dm_ship'
        );

        $shipIdByColumn = array();
        foreach (FleetToolsHelper::getShipColumns() as $shipId => $col) {
            $shipIdByColumn[$col] = $shipId;
        }

        $gameSpeed = FleetFunctions::GetGameSpeedFactor();

        $enviadas = 0;
        $saltadas = 0;
        $saltDeut = 0;
        $saltNaves = 0;

        foreach ($planetas as $planetaId) {
            $planetaId = (int)$planetaId;
            if ($planetaId <= 0 || $planetaId === $destino['id']) {
                continue;
            }

            $sql = "SELECT * FROM `".$prefix."planets` WHERE `id` = :pid AND `id_owner` = :uid AND `planet_type` = 1";
            $origen = $db->selectSingle($sql, array(':pid' => $planetaId, ':uid' => $USER['id']));
            if (empty($origen)) {
                continue;
            }

            $navesVoladoras = array();
            foreach ($shipColumns as $col) {
                if (!isset($origen[$col]) || $origen[$col] <= 0) {
                    continue;
                }
                $shipId = isset($shipIdByColumn[$col]) ? $shipIdByColumn[$col] : 0;
                if ($shipId > 0 && in_array($shipId, $flyableShipIds)) {
                    $navesVoladoras[$shipId] = (int)$origen[$col];
                }
            }

            if (empty($navesVoladoras)) {
                $saltNaves++;
                continue;
            }

            $maxFleetSpeed = 0;
            foreach ($navesVoladoras as $shipId => $qty) {
                $speed = FleetFunctions::GetFleetMaxSpeed($shipId, $USER);
                if ($speed > 0) {
                    if ($maxFleetSpeed === 0 || $speed < $maxFleetSpeed) {
                        $maxFleetSpeed = $speed;
                    }
                }
            }

            if ($maxFleetSpeed <= 0) {
                continue;
            }

            $start  = array($origen['galaxy'], $origen['system'], $origen['planet']);
            $target = array($destino['galaxy'], $destino['system'], $destino['planet']);
            $distance = FleetFunctions::GetTargetDistance($start, $target);

            $duration  = FleetFunctions::GetMissionDuration($velocidad, $maxFleetSpeed, $distance, $gameSpeed, $USER);
            $duracion  = (int)ceil($duration);
            if ($duracion < 1) {
                $duracion = 1;
            }

            $consumo = 0;
            $checkDiv = ($duracion * $gameSpeed) - 10;
            if ($checkDiv > 0) {
                $consumo = (int)FleetFunctions::GetFleetConsumption(
                    $navesVoladoras,
                    $duracion,
                    $distance,
                    $USER,
                    $gameSpeed
                );
            }

            $deuterioPlaneta = (int)$origen['deuterium'];
            if ($deuterioPlaneta < $consumo) {
                $saltadas++;
                $saltDeut++;
                continue;
            }

            // v7.41 — GREATEST(0,...): la deducción jamás deja deuterio negativo
            if ($consumo > 0) {
                $sql = "UPDATE `".$prefix."planets` SET `deuterium` = GREATEST(0, `deuterium` - :cons) WHERE `id` = :pid";
                $db->update($sql, array(':cons' => $consumo, ':pid' => $planetaId));
            }

            $now          = TIMESTAMP;
            $fleetStart   = $now + $duracion;
            $fleetStay    = $now + $duracion;
            $fleetEnd     = $now + $duracion;

            try {
                FleetFunctions::sendFleet(
                    $navesVoladoras,
                    4,
                    $USER['id'],
                    $origen['id'], $origen['galaxy'], $origen['system'], $origen['planet'], 1,
                    $USER['id'],
                    $destino['id'], $destino['galaxy'], $destino['system'], $destino['planet'], 1,
                    array(901 => 0, 902 => 0, 903 => 0),
                    $fleetStart, $fleetStay, $fleetEnd, 0, 0
                );
            } catch (Exception $e) {
                // v7.41 — compensación: la flota no se creó, devolver el deuterio
                if ($consumo > 0) {
                    $sql = "UPDATE `".$prefix."planets` SET `deuterium` = `deuterium` + :cons WHERE `id` = :pid";
                    $db->update($sql, array(':cons' => $consumo, ':pid' => $planetaId));
                }
                $saltadas++;
                continue;
            }

            $enviadas++;
        }

        FleetToolsHelper::log(
            $USER['id'],
            'reunir_flotas',
            'enviadas=' . $enviadas . ' | saltadas=' . $saltadas . ' | planetas=' . json_encode($planetas)
        );

        if ($enviadas > 0) {
            $this->redirectTo('game.php?page=fleettools&tab=reunir-flotas&success=ok&enviadas=' . $enviadas . '&saltadas=' . $saltadas);
        } else {
            $motivo = '';
            if ($saltDeut > 0) {
                $motivo = '&motivo=sin_deuterio';
            } elseif ($saltNaves > 0) {
                $motivo = '&motivo=sin_naves';
            }
            $this->redirectTo('game.php?page=fleettools&tab=reunir-flotas&error=no_enviadas&saltadas=' . $saltadas . $motivo);
        }
    }

    // =====================================================
    // REUNIR RECURSOS
    // =====================================================

    public function reunirRecursos()
    {
        global $USER, $PLANET, $resource;

        $planetas  = isset($_POST['planetas']) ? (array)$_POST['planetas'] : array();
        $velocidad = isset($_POST['velocidad']) ? (int)$_POST['velocidad'] : 10;

        if ($velocidad < 1 || $velocidad > 10) {
            $velocidad = 10;
        }

        // v7.41 — anti doble envío (atrás/F5 re-lanza el POST)
        if (!$this->consumirToken()) {
            $this->redirectTo('game.php?page=fleettools&tab=reunir-recursos&error=duplicado');
            return;
        }

        if (empty($planetas)) {
            $this->redirectTo('game.php?page=fleettools&tab=reunir-recursos&error=no_planetas');
            return;
        }

        $prefix = DB_PREFIX;
        $db = Database::get();

        $destino = array(
            'id'     => (int)$PLANET['id'],
            'galaxy' => (int)$PLANET['galaxy'],
            'system' => (int)$PLANET['system'],
            'planet' => (int)$PLANET['planet'],
        );

        $cargoShips = FleetToolsHelper::getCargoShips();
        $gameSpeed = FleetFunctions::GetGameSpeedFactor();

        $enviadas = 0;
        $saltadas = 0;
        $saltDeut = 0;
        $saltNaves = 0;

        foreach ($planetas as $planetaId) {
            $planetaId = (int)$planetaId;
            if ($planetaId <= 0 || $planetaId === $destino['id']) {
                continue;
            }

            $sql = "SELECT * FROM `".$prefix."planets` WHERE `id` = :pid AND `id_owner` = :uid AND `planet_type` = 1";
            $origen = $db->selectSingle($sql, array(':pid' => $planetaId, ':uid' => $USER['id']));
            if (empty($origen)) {
                continue;
            }

            $navesPorId = array();
            foreach ($cargoShips as $shipId => $info) {
                $col = $info['column'];
                $qty = isset($origen[$col]) ? (int)$origen[$col] : 0;
                if ($qty > 0) {
                    $navesPorId[$shipId] = $qty;
                }
            }

            if (empty($navesPorId)) {
                $saltNaves++;
                continue;
            }

            // v7.41 — capacidad CON bonus (GetFleetRoomTotal), la MISMA cuenta del
            // envío oficial y del preview; antes se usaba la base y el envío real
            // partía a la mitad cuando el preview decía que cabía todo.
            $capacidadTotal = (int)floor(FleetFunctions::GetFleetRoomTotal($navesPorId, $USER));
            if ($capacidadTotal <= 0) {
                continue;
            }

            $metal = (int)$origen['metal'];
            $crystal = (int)$origen['crystal'];
            $deuterium = (int)$origen['deuterium'];

            // v7.41 — norium/germanium también viajan (igual que el preview y el
            // envío oficial); solo si la migración 17 está aplicada en el universo
            $hayResNuevos    = FleetFunctions::hasNewResCols();
            $noriumOrigen    = ($hayResNuevos && isset($origen['norium']))    ? max(0, (int)$origen['norium'])    : 0;
            $germaniumOrigen = ($hayResNuevos && isset($origen['germanium'])) ? max(0, (int)$origen['germanium']) : 0;

            $maxFleetSpeed = 0;
            foreach ($navesPorId as $shipId => $qty) {
                $speed = FleetFunctions::GetFleetMaxSpeed($shipId, $USER);
                if ($speed > 0) {
                    if ($maxFleetSpeed === 0 || $speed < $maxFleetSpeed) {
                        $maxFleetSpeed = $speed;
                    }
                }
            }
            if ($maxFleetSpeed <= 0) {
                continue;
            }

            $start  = array($origen['galaxy'], $origen['system'], $origen['planet']);
            $target = array($destino['galaxy'], $destino['system'], $destino['planet']);
            $distance = FleetFunctions::GetTargetDistance($start, $target);

            $duration = FleetFunctions::GetMissionDuration($velocidad, $maxFleetSpeed, $distance, $gameSpeed, $USER);
            $duracion = (int)ceil($duration);
            if ($duracion < 1) {
                $duracion = 1;
            }

            $consumo = 0;
            $checkDiv = ($duracion * $gameSpeed) - 10;
            if ($checkDiv > 0) {
                $consumo = (int)FleetFunctions::GetFleetConsumption(
                    $navesPorId,
                    $duracion,
                    $distance,
                    $USER,
                    $gameSpeed
                );
            }

            if ($deuterium < $consumo) {
                $saltadas++;
                $saltDeut++;
                continue;
            }

            $deutParaCarga = $deuterium - $consumo;
            if ($deutParaCarga < 0) {
                $deutParaCarga = 0;
            }

            $totalRecursos = $metal + $crystal + $deutParaCarga + $noriumOrigen + $germaniumOrigen;

            if ($totalRecursos <= 0) {
                $saltadas++;
                continue;
            }

            $cargaMetal = 0;
            $cargaCrystal = 0;
            $cargaDeut = 0;
            $cargaNorium = 0;
            $cargaGermanium = 0;

            if ($capacidadTotal >= $totalRecursos) {
                $cargaMetal = $metal;
                $cargaCrystal = $crystal;
                $cargaDeut = $deutParaCarga;
                $cargaNorium = $noriumOrigen;
                $cargaGermanium = $germaniumOrigen;
            } else {
                $cargaMetal = (int)floor($metal * 0.5);
                $cargaCrystal = (int)floor($crystal * 0.5);
                $cargaDeut = (int)floor($deutParaCarga * 0.5);
                $cargaNorium = (int)floor($noriumOrigen * 0.5);
                $cargaGermanium = (int)floor($germaniumOrigen * 0.5);
                $cargaTotal = $cargaMetal + $cargaCrystal + $cargaDeut + $cargaNorium + $cargaGermanium;

                if ($cargaTotal < $capacidadTotal) {
                    $sobra = $capacidadTotal - $cargaTotal;
                    $restoMetal = $metal - $cargaMetal;
                    $restoCrystal = $crystal - $cargaCrystal;
                    $restoDeut = $deutParaCarga - $cargaDeut;
                    $restoNorium = $noriumOrigen - $cargaNorium;
                    $restoGermanium = $germaniumOrigen - $cargaGermanium;
                    $restoTotal = $restoMetal + $restoCrystal + $restoDeut + $restoNorium + $restoGermanium;

                    if ($restoTotal > 0) {
                        $factor = $sobra / $restoTotal;
                        $cargaMetal += (int)floor($restoMetal * $factor);
                        $cargaCrystal += (int)floor($restoCrystal * $factor);
                        $cargaDeut += (int)floor($restoDeut * $factor);
                        $cargaNorium += (int)floor($restoNorium * $factor);
                        $cargaGermanium += (int)floor($restoGermanium * $factor);
                    }
                } elseif ($cargaTotal > $capacidadTotal) {
                    $factor = $capacidadTotal / $cargaTotal;
                    $cargaMetal = (int)floor($cargaMetal * $factor);
                    $cargaCrystal = (int)floor($cargaCrystal * $factor);
                    $cargaDeut = (int)floor($cargaDeut * $factor);
                    $cargaNorium = (int)floor($cargaNorium * $factor);
                    $cargaGermanium = (int)floor($cargaGermanium * $factor);
                }
            }

            // Cinturón y tirantes: nunca cargar más de lo que hay
            if ($cargaMetal > $metal) $cargaMetal = $metal;
            if ($cargaCrystal > $crystal) $cargaCrystal = $crystal;
            if ($cargaDeut > $deutParaCarga) $cargaDeut = $deutParaCarga;
            if ($cargaNorium > $noriumOrigen) $cargaNorium = $noriumOrigen;
            if ($cargaGermanium > $germaniumOrigen) $cargaGermanium = $germaniumOrigen;

            $deuterioTotalARestar = $consumo + $cargaDeut;

            // ================================================================
            // v7.42 — FIX HY093 (bug reportado):
            // La consulta original NO tenía WHERE (ni :pid), por lo que PDO veía
            // 5 tokens (:m,:c,:d,:n932,:n933) y 6 parámetros (incluido :pid) ->
            // "SQLSTATE[HY093]: Invalid parameter number".
            // Además, sin WHERE el UPDATE habría restado los recursos a TODOS
            // los planetas del universo. Ahora se añade "WHERE `id` = :pid".
            // ================================================================
            // v7.41 — GREATEST(0,...): ninguna deducción deja saldos negativos
            $sqlUpd = "UPDATE `".$prefix."planets` SET `metal` = GREATEST(0, `metal` - :m), `crystal` = GREATEST(0, `crystal` - :c), `deuterium` = GREATEST(0, `deuterium` - :d)";
            $paramsUpd = array(
                ':m'   => $cargaMetal,
                ':c'   => $cargaCrystal,
                ':d'   => $deuterioTotalARestar,
            );
            if ($hayResNuevos) {
                $sqlUpd .= ", `norium` = GREATEST(0, `norium` - :n932), `germanium` = GREATEST(0, `germanium` - :n933)";
                $paramsUpd[':n932'] = $cargaNorium;
                $paramsUpd[':n933'] = $cargaGermanium;
            }
            $sqlUpd .= " WHERE `id` = :pid";
            $paramsUpd[':pid'] = $planetaId;
            $db->update($sqlUpd, $paramsUpd);

            $now = TIMESTAMP;
            $fleetStart = $now + $duracion;
            $fleetStay  = $now + $duracion;
            $fleetEnd   = $now + $duracion;

            $fleetResource = array(901 => $cargaMetal, 902 => $cargaCrystal, 903 => $cargaDeut);
            if ($hayResNuevos) {
                $fleetResource[932] = $cargaNorium;
                $fleetResource[933] = $cargaGermanium;
            }

            try {
                FleetFunctions::sendFleet(
                    $navesPorId,
                    3,
                    $USER['id'],
                    $origen['id'], $origen['galaxy'], $origen['system'], $origen['planet'], 1,
                    $USER['id'],
                    $destino['id'], $destino['galaxy'], $destino['system'], $destino['planet'], 1,
                    $fleetResource,
                    $fleetStart, $fleetStay, $fleetEnd, 0, 0
                );
            } catch (Exception $e) {
                // ============================================================
                // v7.42 — FIX HY093 (mismo bug que arriba): la compensación
                // tampoco tenía WHERE. Se añade "WHERE `id` = :pid".
                // ============================================================
                // v7.41 — compensación: la flota no se creó, devolver TODO lo descontado
                $sqlBack = "UPDATE `".$prefix."planets` SET `metal` = `metal` + :m, `crystal` = `crystal` + :c, `deuterium` = `deuterium` + :d";
                $paramsBack = array(
                    ':m'   => $cargaMetal,
                    ':c'   => $cargaCrystal,
                    ':d'   => $deuterioTotalARestar,
                );
                if ($hayResNuevos) {
                    $sqlBack .= ", `norium` = `norium` + :n932, `germanium` = `germanium` + :n933";
                    $paramsBack[':n932'] = $cargaNorium;
                    $paramsBack[':n933'] = $cargaGermanium;
                }
                $sqlBack .= " WHERE `id` = :pid";
                $paramsBack[':pid'] = $planetaId;
                $db->update($sqlBack, $paramsBack);
                $saltadas++;
                continue;
            }

            $enviadas++;
        }

        FleetToolsHelper::log(
            $USER['id'],
            'reunir_recursos',
            'enviadas=' . $enviadas . ' | saltadas=' . $saltadas . ' | destino=' . $destino['id'] . ' | planetas=' . json_encode($planetas)
        );

        if ($enviadas > 0) {
            $this->redirectTo('game.php?page=fleettools&tab=reunir-recursos&success=ok&enviadas=' . $enviadas . '&saltadas=' . $saltadas);
        } else {
            $motivo = '';
            if ($saltDeut > 0) {
                $motivo = '&motivo=sin_deuterio';
            } elseif ($saltNaves > 0) {
                $motivo = '&motivo=sin_naves';
            }
            $this->redirectTo('game.php?page=fleettools&tab=reunir-recursos&error=no_enviadas&saltadas=' . $saltadas . $motivo);
        }
    }

    // =====================================================
    // DISTRIBUIR RECURSOS
    // =====================================================

    public function distribuirRecursos()
    {
        global $USER, $PLANET, $resource;

        $planetas  = isset($_POST['planetas']) ? (array)$_POST['planetas'] : array();
        $velocidad = isset($_POST['velocidad']) ? (int)$_POST['velocidad'] : 10;
        $metal     = isset($_POST['metal'])     ? (int)$_POST['metal']     : 0;
        $crystal   = isset($_POST['crystal'])   ? (int)$_POST['crystal']   : 0;
        $deuterium = isset($_POST['deuterium']) ? (int)$_POST['deuterium'] : 0;
        $mision    = isset($_POST['mision'])    ? (int)$_POST['mision']    : 3;

        if ($velocidad < 1 || $velocidad > 10) {
            $velocidad = 10;
        }

        // v7.41 — anti doble envío (atrás/F5 re-lanza el POST)
        if (!$this->consumirToken()) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=duplicado');
            return;
        }

        if ($mision != 3 && $mision != 4) {
            $mision = 3;
        }
        if ($metal < 0)     $metal = 0;
        if ($crystal < 0)   $crystal = 0;
        if ($deuterium < 0) $deuterium = 0;

        $totalDistribuir = $metal + $crystal + $deuterium;

        if (empty($planetas)) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=no_planetas');
            return;
        }
        if ($totalDistribuir <= 0) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=no_recursos');
            return;
        }

        $prefix = DB_PREFIX;
        $db = Database::get();

        $sql = "SELECT * FROM `".$prefix."planets` WHERE `id` = :pid AND `id_owner` = :uid AND `planet_type` = 1";
        $origen = $db->selectSingle($sql, array(':pid' => $PLANET['id'], ':uid' => $USER['id']));
        if (empty($origen)) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=no_origen');
            return;
        }

        if ($metal > $origen['metal'] || $crystal > $origen['crystal'] || $deuterium > $origen['deuterium']) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=not_enough_resources');
            return;
        }

        $cargoShips = FleetToolsHelper::getCargoShips();
        $navesPorId = array();
        $capacidadTotal = 0;
        foreach ($cargoShips as $shipId => $info) {
            $col = $info['column'];
            $qty = isset($origen[$col]) ? (int)$origen[$col] : 0;
            if ($qty > 0) {
                $navesPorId[$shipId] = $qty;
                $capacidadTotal += $info['capacity'] * $qty;
            }
        }

        if (empty($navesPorId) || $capacidadTotal <= 0) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=no_ships');
            return;
        }

        if ($totalDistribuir > $capacidadTotal) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=not_enough_capacity');
            return;
        }

        $metalARestar   = 0;
        $crystalARestar = 0;
        $deutARestar    = 0;
        $destinos = array();
        foreach ($planetas as $destinoId) {
            $destinoId = (int)$destinoId;
            if ($destinoId > 0 && $destinoId != $PLANET['id'] && !in_array($destinoId, $destinos)) {
                $destinos[] = $destinoId;
            }
        }

        if (empty($destinos)) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=no_valid_destinos');
            return;
        }

        $numDestinos = count($destinos);

        $factor = $totalDistribuir / $capacidadTotal;
        if ($factor >= 1) {
            $navesUsar = $navesPorId;
        } else {
            $navesUsar = array();
            foreach ($navesPorId as $shipId => $qty) {
                $qtyUsar = (int)floor($qty * $factor);
                if ($qtyUsar > 0) {
                    $navesUsar[$shipId] = $qtyUsar;
                }
            }
            if (empty($navesUsar)) {
                foreach ($navesPorId as $shipId => $qty) {
                    $navesUsar[$shipId] = 1;
                    break;
                }
            }
        }

        $metalPorDestino   = (int)floor($metal / $numDestinos);
        $crystalPorDestino = (int)floor($crystal / $numDestinos);
        $deutPorDestino    = (int)floor($deuterium / $numDestinos);

        $metalResto   = $metal - ($metalPorDestino * $numDestinos);
        $crystalResto = $crystal - ($crystalPorDestino * $numDestinos);
        $deutResto    = $deuterium - ($deutPorDestino * $numDestinos);

        $navesPorDestino = array();
        for ($i = 0; $i < $numDestinos; $i++) {
            $navesPorDestino[$i] = array();
        }
        foreach ($navesUsar as $shipId => $qty) {
            $perPlanet = (int)floor($qty / $numDestinos);
            $resto = $qty - ($perPlanet * $numDestinos);
            for ($i = 0; $i < $numDestinos; $i++) {
                $navesPorDestino[$i][$shipId] = $perPlanet;
            }
            for ($i = 0; $i < $resto; $i++) {
                $navesPorDestino[$i][$shipId]++;
            }
        }

        $gameSpeed = FleetFunctions::GetGameSpeedFactor();
        $deuterioOrigen = (int)$origen['deuterium'];

        $enviadas = 0;
        $saltadas = 0;
        $consumoTotal = 0;

        foreach ($destinos as $index => $destinoId) {
            $sql = "SELECT `id`, `name`, `galaxy`, `system`, `planet` FROM `".$prefix."planets` WHERE `id` = :pid AND `id_owner` = :uid AND `planet_type` = 1";
            $destino = $db->selectSingle($sql, array(':pid' => $destinoId, ':uid' => $USER['id']));
            if (empty($destino)) {
                $saltadas++;
                continue;
            }

            $mD = $metalPorDestino   + ($index < $metalResto   ? 1 : 0);
            $cD = $crystalPorDestino + ($index < $crystalResto ? 1 : 0);
            $dD = $deutPorDestino    + ($index < $deutResto    ? 1 : 0);

            $navesDestino = array();
            foreach ($navesPorDestino[$index] as $shipId => $qty) {
                if ($qty > 0) {
                    $navesDestino[$shipId] = $qty;
                }
            }

            if (empty($navesDestino)) {
                $saltadas++;
                continue;
            }

            $maxFleetSpeed = 0;
            foreach ($navesDestino as $shipId => $qty) {
                $speed = FleetFunctions::GetFleetMaxSpeed($shipId, $USER);
                if ($speed > 0) {
                    if ($maxFleetSpeed === 0 || $speed < $maxFleetSpeed) {
                        $maxFleetSpeed = $speed;
                    }
                }
            }

            if ($maxFleetSpeed <= 0) {
                $saltadas++;
                continue;
            }

            $start  = array($origen['galaxy'], $origen['system'], $origen['planet']);
            $target = array($destino['galaxy'], $destino['system'], $destino['planet']);
            $distance = FleetFunctions::GetTargetDistance($start, $target);

            $duration = FleetFunctions::GetMissionDuration($velocidad, $maxFleetSpeed, $distance, $gameSpeed, $USER);
            $duracion = (int)ceil($duration);
            if ($duracion < 1) {
                $duracion = 1;
            }

            $consumo = 0;
            $checkDiv = ($duracion * $gameSpeed) - 10;
            if ($checkDiv > 0) {
                $consumo = (int)FleetFunctions::GetFleetConsumption(
                    $navesDestino, $duracion, $distance, $USER, $gameSpeed
                );
            }

            if ($mision == 3) {
                $consumo = $consumo * 2;
            }

            if ($deuterioOrigen < ($consumoTotal + $consumo)) {
                $saltadas++;
                continue;
            }

            $now = TIMESTAMP;
            $fleetStart = $now + $duracion;
            $fleetStay  = $now + $duracion;
            $fleetEnd   = $now + $duracion;

            try {
                FleetFunctions::sendFleet(
                    $navesDestino,
                    $mision,
                    $USER['id'],
                    $origen['id'], $origen['galaxy'], $origen['system'], $origen['planet'], 1,
                    $USER['id'],
                    $destino['id'], $destino['galaxy'], $destino['system'], $destino['planet'], 1,
                    array(901 => $mD, 902 => $cD, 903 => $dD),
                    $fleetStart, $fleetStay, $fleetEnd, 0, 0
                );
            } catch (Exception $e) {
                // v7.41 — la flota no salió: esa parte no se descuenta
                $saltadas++;
                continue;
            }

            $consumoTotal += $consumo;
            $metalARestar   += $mD;
            $crystalARestar += $cD;
            $deutARestar    += $dD;
            $enviadas++;
        }

        // v7.41 — se descuenta SOLO lo que salió en flotas (antes se restaba el
        // total pedido aunque parte se hubiera saltado -> recursos desaparecidos)
        $deuterioTotalARestar = $deutARestar + $consumoTotal;

        // v7.41 — GREATEST(0,...): la deducción jamás deja saldos negativos
        $sql = "UPDATE `".$prefix."planets` SET `metal` = GREATEST(0, `metal` - :m), `crystal` = GREATEST(0, `crystal` - :c), `deuterium` = GREATEST(0, `deuterium` - :d) WHERE `id` = :pid";
        $db->update($sql, array(
            ':m'   => $metalARestar,
            ':c'   => $crystalARestar,
            ':d'   => $deuterioTotalARestar,
            ':pid' => $PLANET['id']
        ));

        // v7.41 — FIX PRINCIPAL (el bug reportado): restar TAMBIÉN en $PLANET
        // (memoria). redirectTo() llama a save() -> SavePlanetToDB(), que escribe
        // el planeta ACTUAL con los valores de memoria; sin esta resta, el save
        // DESHACÍA la deducción SQL: el refresco mostraba los recursos intactos
        // y la flota entregaba recursos que nunca se habían descontado. Es el
        // mismo mecanismo que usa el envío oficial (ShowFleetStep3Page).
        $PLANET['metal']     = max(0, (float)$PLANET['metal'] - $metalARestar);
        $PLANET['crystal']   = max(0, (float)$PLANET['crystal'] - $crystalARestar);
        $PLANET['deuterium'] = max(0, (float)$PLANET['deuterium'] - $deuterioTotalARestar);

        FleetToolsHelper::log(
            $USER['id'],
            'distribuir_recursos',
            'enviadas=' . $enviadas . ' | saltadas=' . $saltadas . ' | mision=' . $mision . ' | planetas=' . json_encode($destinos)
        );

        if ($enviadas > 0) {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&success=ok&enviadas=' . $enviadas . '&saltadas=' . $saltadas);
        } else {
            $this->redirectTo('game.php?page=fleettools&tab=distribuir&error=no_enviadas&saltadas=' . $saltadas);
        }
    }

    // =====================================================
    // MULTI-EXPEDICIONES
    // =====================================================

    /**
     * MULTI-EXPEDICIONES - Envia X flotas a expedicion (slot 16) con las
     * MISMAS naves en cada una.
     *
     * REGLAS:
     * - Requiere VIP activo
     * - Las naves se seleccionan como en el Hangar (input por nave)
     * - Las naves se repiten en cada expedicion (no se dividen)
     * - Cantidad de expediciones limitada por slots disponibles (CON VIP)
     * - El consumo se multiplica por cantidad de expediciones
     * - Mision 15 (expedicion)
     * - Destino: mismo sistema, slot 16
     *
     * IMPORTANTE:
     * - Solo restamos el deuterio manualmente (consumo total)
     * - Las naves las resta sendFleet() automaticamente
     * - v2.7: slots calculados con FleetFunctions::getExpeditionLimit($USER)
     *        (incluye bonus VIP: +1 Semanal/Quincenal, +2 Mensual)
     */
    public function multiExpediciones()
    {
        global $USER, $PLANET, $resource;

        // v7.41 — anti doble envío (atrás/F5 re-lanza el POST)
        if (!$this->consumirToken()) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=duplicado');
            return;
        }

        $velocidad     = isset($_POST['velocidad'])       ? (int)$_POST['velocidad']       : 10;
        $cantidad      = isset($_POST['cantidad'])        ? (int)$_POST['cantidad']        : 1;
        $estacionar    = isset($_POST['estacionamiento']) ? (int)$_POST['estacionamiento'] : 1;

        if ($velocidad < 1 || $velocidad > 10) {
            $velocidad = 10;
        }
        if ($cantidad < 1) {
            $cantidad = 1;
        }
        if ($estacionar < 0) {
            $estacionar = 0;
        }

        $prefix = DB_PREFIX;
        $db = Database::get();

        // ==========================================
        // VERIFICAR VIP ACTIVO
        // ==========================================
        $vipActivo = false;
        try {
            $sqlVip = "SELECT `vip_active`, `vip_end` FROM `".$prefix."users_vip` WHERE `user_id` = :uid LIMIT 1";
            $vipData = $db->selectSingle($sqlVip, array(':uid' => $USER['id']));

            if (!empty($vipData) && (int)$vipData['vip_active'] === 1 && (int)$vipData['vip_end'] > TIMESTAMP) {
                $vipActivo = true;
            }
        } catch (Exception $e) {
            $vipActivo = false;
        }

        if (!$vipActivo) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=vip_required');
            return;
        }

        // Datos del planeta origen
        $sql = "SELECT * FROM `".$prefix."planets` WHERE `id` = :pid AND `id_owner` = :uid AND `planet_type` = 1";
        $origen = $db->selectSingle($sql, array(':pid' => $PLANET['id'], ':uid' => $USER['id']));
        if (empty($origen)) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=no_origen');
            return;
        }

        // ============================================
        // ASTROIO v2.7 - Slots de expedicion CON VIP incluido
        // getExpeditionLimit() ya suma el bonus VIP (+1 o +2)
        // ============================================
        $maxSlots = (int) FleetFunctions::getExpeditionLimit($USER);
        // ============================================
        // FIN ASTROIO v2.7
        // ============================================

        $sqlUsed = "SELECT COUNT(*) AS total FROM `".$prefix."fleets` WHERE `fleet_owner` = :uid AND `fleet_mission` = 15 AND `fleet_mess` = 0";
        $used = $db->selectSingle($sqlUsed, array(':uid' => $USER['id']));
        $usedSlots = !empty($used) ? (int)$used['total'] : 0;

        $slotsLibres = max(0, $maxSlots - $usedSlots);

        // Si no hay slots disponibles -> error
        if ($slotsLibres <= 0) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=no_slots');
            return;
        }

        // Si la cantidad excede los slots -> ajustar a slots
        if ($cantidad > $slotsLibres) {
            $cantidad = $slotsLibres;
        }

        // Naves voladoras
        $flyableShipIds = array(202, 203, 204, 205, 206, 207, 208, 209, 210, 211, 213, 214, 215, 219, 220);

        // Recoger naves seleccionadas
        $navesEnviar = array();
        $totalNaves = 0;

        foreach ($flyableShipIds as $shipId) {
            $field = 'ship' . $shipId;
            $qty = isset($_POST[$field]) ? (int)$_POST[$field] : 0;

            if ($qty <= 0) {
                continue;
            }

            // Buscar columna
            $col = '';
            foreach (FleetToolsHelper::getShipColumns() as $id => $c) {
                if ($id == $shipId) {
                    $col = $c;
                    break;
                }
            }

            if (empty($col)) {
                continue;
            }

            $disponible = isset($origen[$col]) ? (int)$origen[$col] : 0;
            if ($disponible <= 0) {
                continue;
            }

            // Limitar al disponible
            if ($qty > $disponible) {
                $qty = $disponible;
            }

            $navesEnviar[$shipId] = $qty;
            $totalNaves += $qty;
        }

        // Si no hay naves seleccionadas -> error
        if (empty($navesEnviar) || $totalNaves <= 0) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=no_ships');
            return;
        }

        // Calcular velocidad mas lenta
        $maxFleetSpeed = 0;
        foreach ($navesEnviar as $shipId => $qty) {
            $speed = FleetFunctions::GetFleetMaxSpeed($shipId, $USER);
            if ($speed > 0) {
                if ($maxFleetSpeed === 0 || $speed < $maxFleetSpeed) {
                    $maxFleetSpeed = $speed;
                }
            }
        }

        if ($maxFleetSpeed <= 0) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=no_speed');
            return;
        }

        // Distancia hasta slot 16 (mismo sistema)
        $start  = array($origen['galaxy'], $origen['system'], $origen['planet']);
        $target = array($origen['galaxy'], $origen['system'], 16);
        $distance = FleetFunctions::GetTargetDistance($start, $target);

        $gameSpeed = FleetFunctions::GetGameSpeedFactor();

        // Tiempo por expedicion
        $duration = FleetFunctions::GetMissionDuration($velocidad, $maxFleetSpeed, $distance, $gameSpeed, $USER);
        $duracion = (int)ceil($duration);
        if ($duracion < 1) {
            $duracion = 1;
        }

        // Consumo por expedicion
        $consumoPorExpedicion = 0;
        $checkDiv = ($duracion * $gameSpeed) - 10;
        if ($checkDiv > 0) {
            $consumoPorExpedicion = (int)FleetFunctions::GetFleetConsumption(
                $navesEnviar, $duracion, $distance, $USER, $gameSpeed
            );
        }

        // Consumo total = consumo x cantidad de expediciones
        $consumoTotal = $consumoPorExpedicion * $cantidad;

        // Verificar deuterio
        $deuterioPlaneta = (int)$origen['deuterium'];
        if ($deuterioPlaneta < $consumoTotal) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=not_enough_deut');
            return;
        }

        // Verificar naves x cantidad
        $navesTotalNecesarias = array();
        foreach ($navesEnviar as $shipId => $qty) {
            $navesTotalNecesarias[$shipId] = $qty * $cantidad;
        }

        foreach ($navesTotalNecesarias as $shipId => $qtyTotal) {
            $col = '';
            foreach (FleetToolsHelper::getShipColumns() as $id => $c) {
                if ($id == $shipId) {
                    $col = $c;
                    break;
                }
            }
            if (empty($col)) {
                continue;
            }
            $disponible = isset($origen[$col]) ? (int)$origen[$col] : 0;
            if ($disponible < $qtyTotal) {
                $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=not_enough_ships');
                return;
            }
        }

        // ==========================================
        // RESTAR SOLO EL DEUTERIO
        // Las naves las resta sendFleet() automaticamente
        // ==========================================
        $sql = "UPDATE `".$prefix."planets` SET `deuterium` = `deuterium` - :deut WHERE `id` = :pid";
        $db->update($sql, array(':deut' => $consumoTotal, ':pid' => $PLANET['id']));

        // Tiempos
        $now = TIMESTAMP;
        $fleetStart = $now + $duracion;
        $fleetStay  = $now + $duracion + ($estacionar * 3600);
        $fleetEnd   = $fleetStay + $duracion;

        // Enviar X flotas (sendFleet resta las naves del planeta automaticamente)
        $enviadas = 0;
        for ($i = 0; $i < $cantidad; $i++) {
            FleetFunctions::sendFleet(
                $navesEnviar,
                15,
                $USER['id'],
                $origen['id'], $origen['galaxy'], $origen['system'], $origen['planet'], 1,
                0,
                0,
                $origen['galaxy'],
                $origen['system'],
                16,
                1,
                array(901 => 0, 902 => 0, 903 => 0),
                $fleetStart, $fleetStay, $fleetEnd, 0, 0
            );
            $enviadas++;
        }

        FleetToolsHelper::log(
            $USER['id'],
            'multi_exped',
            'enviadas=' . $enviadas . ' | naves=' . $totalNaves . ' | consumo_total=' . $consumoTotal . ' | velocidad=' . $velocidad
        );

        if ($enviadas > 0) {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&success=ok&enviadas=' . $enviadas);
        } else {
            $this->redirectTo('game.php?page=fleettools&tab=multi-exped&error=no_enviadas');
        }
    }

    // =====================================================
    // FAVORITOS
    // =====================================================

    public function guardarFavorito()
    {
        global $USER;

        $name   = isset($_POST['name'])   ? trim($_POST['name']) : '';
        $galaxy = isset($_POST['galaxy']) ? (int)$_POST['galaxy'] : 0;
        $system = isset($_POST['system']) ? (int)$_POST['system'] : 0;
        $planet = isset($_POST['planet']) ? (int)$_POST['planet'] : 0;
        $type   = isset($_POST['type'])   ? (int)$_POST['type']   : 1;

        if ($name !== '' && $galaxy > 0 && $system > 0 && $planet > 0) {
            FleetToolsHelper::guardarFavorito($USER['id'], $name, $galaxy, $system, $planet, $type);
        }
        $this->redirectTo('game.php?page=fleettools&success=fav_saved');
    }

    public function eliminarFavorito()
    {
        global $USER;

        $id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
        if ($id > 0) {
            FleetToolsHelper::eliminarFavorito($USER['id'], $id);
        }
        $this->redirectTo('game.php?page=fleettools&success=fav_deleted');
    }
}