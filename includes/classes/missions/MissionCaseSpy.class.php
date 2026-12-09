<?php

/**
 *  2Moons 
 *   by Jan-Otto Kröpke 2009-2016
 *
 * For the full copyright and license information, please view the LICENSE
 *
 * @package 2Moons
 * @author Jan-Otto Kröpke <slaver7@gmail.com>
 * @copyright 2009 Lucky
 * @copyright 2016 Jan-Otto Kröpke <slaver7@gmail.com>
 * @licence MIT
 * @version 1.8.0
 * @link https://github.com/jkroepke/2Moons
 *
 * AstroIO v1.0 (Bonos de Espionaje)
 * AstroIO v1.1 (FALLBACK DIRECTO Pot. Espía)
 * AstroIO v1.2 (MISTICOS)
 * AstroIO v1.3 (SISTEMA DE CLIMA):
 *   - Se integra ClimaEngine para mostrar el clima actual y la predicción en el reporte.
 */

// ============================================
// ASTROIO - Cargar MisticHelper explicitamente
// ============================================
if (!class_exists('MisticHelper')) {
    $__misticFile = ROOT_PATH . 'includes/classes/MisticHelper.class.php';
    if (file_exists($__misticFile)) {
        require_once $__misticFile;
    }
}
// ============================================

// ============================================
// ASTROIO - Cargar ClimaEngine explicitamente
// ============================================
if (!class_exists('ClimaEngine')) {
    $__climaFile = ROOT_PATH . 'includes/classes/ClimaEngine.class.php';
    if (file_exists($__climaFile)) {
        require_once $__climaFile;
    }
}
// ============================================

class MissionCaseSpy extends MissionFunctions implements Mission
{
                
        function __construct($Fleet)
        {
                $this->_fleet   = $Fleet;
        }

        /**
         * AstroIO v1.1 - Fallback directo si BoosterHelper no existe
         * ------------------------------------------------------------
         * Lee el valor total de un potenciador activo del jugador,
         * filtrando por su `booster_type`, DIRECTAMENTE de la BD.
         *
         * @param int    $userId  ID del jugador
         * @param string $type    Tipo de booster ('spy_power')
         * @return int            Valor total del bonus (sin dividir por 100)
         */
        private function getDirectBoosterBonus($userId, $type)
        {
                try {
                        $db = Database::get();
                        $prefix = 'uni1_';
                        if (defined('DB_PREFIX')) $prefix = DB_PREFIX;
                        elseif (defined('PREFIX')) $prefix = PREFIX;

                        $row = $db->selectSingle(
                                "SELECT SUM(b.booster_value) AS total_bonus
                                 FROM `".$prefix."users_boosters` ub
                                 INNER JOIN `".$prefix."boosters` b ON b.booster_id = ub.booster_id
                                 WHERE ub.user_id = :uid 
                                   AND ub.expires_at > :now
                                   AND b.booster_type = :type;",
                                array(
                                        ':uid'  => (int) $userId,
                                        ':now'  => TIMESTAMP,
                                        ':type' => $type,
                                )
                        );
                        return !empty($row['total_bonus']) ? (int) $row['total_bonus'] : 0;
                } catch (Exception $e) {
                        return 0;
                }
        }
        
        function TargetEvent()
        {
                global $pricelist, $reslist, $resource;

                $db                             = Database::get();

                // ============================================
                // ASTROIO v2.4.15 - ESPIONAJE DE POSICIONES VACÍAS
                // Un planeta sin colonizar (fleet_end_id = 0) no tiene registros
                // en %%PLANETS%% ni %%USERS%%: generamos un informe de exploración
                // con CAMPOS, DIÁMETRO y TEMPERATURA del planeta potencial de esa
                // posición. Sin riesgo de detección (no hay nadie que detecte) y
                // la sonda vuelve a casa.
                // ============================================
                if (empty($this->_fleet['fleet_end_id'])) {
                        // v7.33 — La flota se guardó con fleet_end_id = 0 (posición
                        // "vacía"), pero puede EXISTIR un planeta real en esas
                        // coordenadas ahora (p. ej. un FANTASMA PVE creado después
                        // de salir la sonda). Se resuelve por coordenadas y se espía
                        // con el flujo NORMAL: el reporte muestra campos + flota real.
                        $planetaReal = $db->selectSingle(
                                'SELECT id, id_owner FROM %%PLANETS%% WHERE universe = :uni AND galaxy = :g AND system = :s AND planet = :p AND planet_type = :t AND destruyed = 0 LIMIT 1;',
                                array(
                                        ':uni'  => $this->_fleet['fleet_universe'],
                                        ':g'    => $this->_fleet['fleet_end_galaxy'],
                                        ':s'    => $this->_fleet['fleet_end_system'],
                                        ':p'    => $this->_fleet['fleet_end_planet'],
                                        ':t'    => $this->_fleet['fleet_end_type'],
                                )
                        );
                        if (!empty($planetaReal)) {
                                $this->_fleet['fleet_end_id']        = (int)$planetaReal['id'];
                                $this->_fleet['fleet_target_owner']  = (int)$planetaReal['id_owner'];
                        } else {
                                $this->emptyPositionReport();
                                return;
                        }
                }
                // ============================================

                $sql                    = 'SELECT * FROM %%USERS%% WHERE id = :userId;';
                $senderUser             = $db->selectSingle($sql, array(
                        ':userId'       => $this->_fleet['fleet_owner']
                ));

                $targetUser             = $db->selectSingle($sql, array(
                        ':userId'       => $this->_fleet['fleet_target_owner']
                ));

                $sql                    = 'SELECT * FROM %%PLANETS%% WHERE id = :planetId;';
                $targetPlanet   = $db->selectSingle($sql, array(
                        ':planetId'     => $this->_fleet['fleet_end_id']
                ));

                $sql                            = 'SELECT name FROM %%PLANETS%% WHERE id = :planetId;';
                $senderPlanetName       = $db->selectSingle($sql, array(
                        ':planetId'     => $this->_fleet['fleet_start_id']
                ), 'name');

                $LNG                    = $this->getLanguage($senderUser['lang']);

                $senderUser['factor']   = getFactors($senderUser, 'basic', $this->_fleet['fleet_start_time']);
                $targetUser['factor']   = getFactors($targetUser, 'basic', $this->_fleet['fleet_start_time']);

                $planetUpdater                                          = new ResourceUpdate();
                list($targetUser, $targetPlanet)        = $planetUpdater->CalcResource($targetUser, $targetPlanet, true, $this->_fleet['fleet_start_time']);

                $sql    = 'SELECT * FROM %%FLEETS%% WHERE fleet_end_id = :planetId AND fleet_mission = 5 AND fleet_end_stay > :time;';

                $targetStayFleets       = $db->select($sql, array(
                        ':planetId'     => $this->_fleet['fleet_end_id'],
                        ':time'         => $this->_fleet['fleet_start_time'],
                ));

                foreach($targetStayFleets as $fleetRow)
                {
                        $fleetData      = FleetFunctions::unserialize($fleetRow['fleet_array']);
                        foreach($fleetData as $shipId => $shipAmount)
                        {
                                $targetPlanet[$resource[$shipId]]       += $shipAmount;
                        }
                }
                
                // ============================================
                // ASTROIO v1.1 - Cargar bonos de Poder de Espionaje
                // (Potenciadores + Razas/Facciones) con FALLBACK DIRECTO
                // ============================================
                $boosterSpyPower        = 0;
                $raceSpyPower           = 0;
                
                // Pot. Espía
                if (class_exists('BoosterHelper')) {
                        $boosterSpyPower        = BoosterHelper::getBonus($this->_fleet['fleet_owner'], 'spy_power') / 100;
                } else {
                        // Fallback directo si BoosterHelper no existe
                        $boosterSpyPower        = $this->getDirectBoosterBonus($this->_fleet['fleet_owner'], 'spy_power') / 100;
                }
                
                // Razas y Facciones
                if (class_exists('RaceFactionHelper')) {
                        $raceSpyPower           = RaceFactionHelper::getBonus($this->_fleet['fleet_owner'], 'bonus_spy') / 100;
                }

                // ============================================
                // ASTROIO v1.2 - Bonos Místicos de Espionaje (WATER)
                // ============================================
                $misticSpyPower         = 0;
                
                if (class_exists('MisticHelper')) {
                        $misticBonuses  = MisticHelper::getBonuses($this->_fleet['fleet_owner']);
                        $misticSpyPower = isset($misticBonuses['espionaje']) ? ($misticBonuses['espionaje'] / 100) : 0;
                }
                // ============================================
                
                // Suma total
                $totalSpyPower          = $boosterSpyPower + $raceSpyPower + $misticSpyPower;
                // ============================================
                
                // ============================================
                // ASTROIO v1.1 - Aplicar bono de Poder de Espionaje
                // (Pot. Espía + Razas/Facciones + Místicos) con fallback
                // ============================================
                $fleetAmount    = $this->_fleet['fleet_amount'] * (1 + $senderUser['factor']['SpyPower'] + $totalSpyPower);
                // ============================================

                $senderSpyTech  = max($senderUser['spy_tech'], 1);
                $targetSpyTech  = max($targetUser['spy_tech'], 1);

                $techDifference = abs($senderSpyTech - $targetSpyTech);
                $MinAmount              = ($senderSpyTech > $targetSpyTech ? -1 : 1) * pow($techDifference * SPY_DIFFENCE_FACTOR, 2);
                $SpyFleet               = $fleetAmount >= $MinAmount;
                $SpyDef                 = $fleetAmount >= $MinAmount + 1 * SPY_VIEW_FACTOR;
                $SpyBuild               = $fleetAmount >= $MinAmount + 3 * SPY_VIEW_FACTOR;
                $SpyTechno              = $fleetAmount >= $MinAmount + 5 * SPY_VIEW_FACTOR;
                        

                $classIDs[900]  = array_merge($reslist['resstype'][1], $reslist['resstype'][2]);
                                
                if($SpyFleet) 
                {
                        $classIDs[200]  = $reslist['fleet'];
                }
                
                if($SpyDef) 
                {
                        $classIDs[400]  = array_merge($reslist['defense'], $reslist['missile']);
                }
                
                if($SpyBuild) 
                {
                        $classIDs[0]    = $reslist['build'];
                }
                
                if($SpyTechno) 
                {
                        $classIDs[100]  = $reslist['tech'];
                }
                
                $targetChance   = mt_rand(0, min(($fleetAmount/4) * floor($targetSpyTech / $senderSpyTech), 100));
                $spyChance      = mt_rand(0, 100);
                $spyData                = array();

                foreach($classIDs as $classID => $elementIDs)
                {
                        foreach($elementIDs as $elementID)
                        {
                                if(isset($targetUser[$resource[$elementID]]))
                                {
                                        $spyData[$classID][$elementID]  = $targetUser[$resource[$elementID]];
                                }
                                else 
                                {
                                        $spyData[$classID][$elementID]  = $targetPlanet[$resource[$elementID]];
                                }
                        }
                
                        if($senderUser['spyMessagesMode'] == 1)
                        {
                                $spyData[$classID]      = array_filter($spyData[$classID]);
                        }
                }
                
                // I'm use template class here, because, i want to exclude HTML in PHP.
                
                require_once 'includes/classes/class.template.php';
                
                $template       = new template;
                
                $template->caching              = true;
                $template->compile_id   = $senderUser['lang'];
                $template->loadFilter('output', 'trimwhitespace');
                list($tplDir)   = $template->getTemplateDir();
                $template->setTemplateDir($tplDir.'game/');

                // ============================================
                // ASTROIO v1.3 (SISTEMA DE CLIMA) — Obtener clima actual y predicción
                // ============================================
                $climaActual = null;
                $climaPrevisto = null;

                if (class_exists('ClimaEngine')) {
                        try {
                                $climaActual = ClimaEngine::getClimaPlaneta($this->_fleet['fleet_end_id']);
                                $climaPrevisto = ClimaEngine::getPrediccionPlaneta($this->_fleet['fleet_end_id']);
                        } catch (Exception $e) {
                                // Silencioso: el reporte de espionaje sigue sin bloque de clima
                        }
                }
                // ============================================

                $template->assign_vars(array(
                        'spyData'               => $spyData,
                        'targetPlanet'  => $targetPlanet,
                        'targetChance'  => $targetChance,
                        'spyChance'             => $spyChance,
                        'isBattleSim'   => ENABLE_SIMULATOR_LINK == true && isModuleAvailable(MODULE_SIMULATOR),
                        'title'                 => sprintf($LNG['sys_mess_head'], $targetPlanet['name'], $targetPlanet['galaxy'], $targetPlanet['system'], $targetPlanet['planet'], _date($LNG['php_tdformat'], $this->_fleet['fleet_end_time'], $targetUser['timezone'], $LNG)),
                        
                        // ASTROIO v1.3 — Variables de Clima para el template
                        'climaActual'   => $climaActual,
                        'climaPrevisto' => $climaPrevisto,
                ));
                
                $template->assign_vars(array(
                        'LNG'                   => $LNG
                ), false);
                                
                $spyReport      = $template->fetch('shared.mission.spyReport.tpl');

                PlayerUtil::sendMessage($this->_fleet['fleet_owner'], 0, $LNG['sys_mess_qg'], 0, $LNG['sys_mess_spy_report'],
                        $spyReport, $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']);

                // ============================================
                // v2.4.31 — Misiones de facción: espionage
                // ("Ojo de Halcón: Espía 3 planetas", "Sabueso: Espía 10 planetas").
                // Antes el espionaje nunca recibía progreso. Cada informe de
                // espionaje generado cuenta como 1 espionaje del propietario.
                // ============================================
                try {
                        if (!class_exists('FactionMissionHelper') && defined('ROOT_PATH')) {
                                @require_once ROOT_PATH.'includes/classes/FactionMissionHelper.class.php';
                        }
                        if (class_exists('FactionMissionHelper')) {
                                FactionMissionHelper::addProgress($this->_fleet['fleet_owner'], 'espionage', 'any', 0, 1);
                        }
                } catch (Throwable $e) { /* silencioso */ }
                
                $LNG                    = $this->getLanguage($targetUser['lang']);
                $targetMessage  = $LNG['sys_mess_spy_ennemyfleet'] ." ". $senderPlanetName;

                if($this->_fleet['fleet_start_type'] == 3)
                {
                        $targetMessage .= $LNG['sys_mess_spy_report_moon'].' ';
                }

                $text   = '<a href="game.php?page=galaxy&amp;galaxy=%1$s&amp;system=%2$s">[%1$s:%2$s:%3$s]</a> %7$s
                %8$s <a href="game.php?page=galaxy&amp;galaxy=%4$s&amp;system=%5$s">[%4$s:%5$s:%6$s]</a> %9$s';

                $targetMessage .= sprintf($text,
                        $this->_fleet['fleet_start_galaxy'],
                        $this->_fleet['fleet_start_system'],
                        $this->_fleet['fleet_start_planet'],
                        $this->_fleet['fleet_end_galaxy'],
                        $this->_fleet['fleet_end_system'],
                        $this->_fleet['fleet_end_planet'],
                        $LNG['sys_mess_spy_seen_at'],
                        $targetPlanet['name'],
                        $LNG['sys_mess_spy_seen_at2']
                );


                PlayerUtil::sendMessage($this->_fleet['fleet_target_owner'], 0, $LNG['sys_mess_spy_control'], 0,
                        $LNG['sys_mess_spy_activity'], $targetMessage, $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']);

                if ($targetChance >= $spyChance)
                {
                        $config         = Config::get($this->_fleet['fleet_universe']);
                        $whereCol       = $this->_fleet['fleet_end_type'] == 3 ? "id_luna" : "id";

                        $sql            = 'UPDATE %%PLANETS%% SET
                        der_metal       = der_metal + :metal,
                        der_crystal = der_crystal + :metal
                        WHERE '.$whereCol.' = :planetId;';

                        $db->update($sql, array(
                                ':metal'        => $fleetAmount * $pricelist[210]['cost'][901] * $config->Fleet_Cdr / 100,
                                ':crystal'      => $fleetAmount * $pricelist[210]['cost'][902] * $config->Fleet_Cdr / 100,
                                ':planetId'     => $this->_fleet['fleet_end_id']
                        ));

                        $this->KillFleet();
                }
                else
                {
                        $this->setState(FLEET_RETURN);
                        $this->SaveFleet();
                }
        }
        
        function EndStayEvent()
        {
                return;
        }
        
        function ReturnEvent()
        {       
                $this->RestoreFleet();
        }

        // ============================================
        // ASTROIO v2.4.15 - Informe de exploración de una
        // posición SIN COLONIZAR (campos / diámetro / temperatura)
        // ============================================
        private function emptyPositionReport()
        {
                $db                             = Database::get();

                $sql                    = 'SELECT * FROM %%USERS%% WHERE id = :userId;';
                $senderUser             = $db->selectSingle($sql, array(
                        ':userId'       => $this->_fleet['fleet_owner']
                ));

                $LNG                    = $this->getLanguage($senderUser['lang']);

                // Datos de la posición potencial (determinísticos por coordenada)
                $probe                  = $this->probeEmptyPosition(
                        $this->_fleet['fleet_universe'],
                        $this->_fleet['fleet_end_galaxy'],
                        $this->_fleet['fleet_end_system'],
                        $this->_fleet['fleet_end_planet']
                );

                require_once 'includes/classes/class.template.php';

                $template               = new template;

                $template->caching              = true;
                $template->compile_id   = $senderUser['lang'];
                $template->loadFilter('output', 'trimwhitespace');
                list($tplDir)                   = $template->getTemplateDir();
                $template->setTemplateDir($tplDir.'game/');

                $template->assign_vars(array(
                        'probe'                 => $probe,
                        'targetPlanet'  => array(
                                'galaxy'        => $this->_fleet['fleet_end_galaxy'],
                                'system'        => $this->_fleet['fleet_end_system'],
                                'planet'        => $this->_fleet['fleet_end_planet'],
                        ),
                        'title'                 => sprintf($LNG['sys_mess_head'], 'Posición libre', $this->_fleet['fleet_end_galaxy'], $this->_fleet['fleet_end_system'], $this->_fleet['fleet_end_planet'], _date($LNG['php_tdformat'], $this->_fleet['fleet_end_time'], $senderUser['timezone'], $LNG)),
                ));

                $template->assign_vars(array(
                        'LNG'                   => $LNG
                ), false);

                $spyReport              = $template->fetch('shared.mission.spyReportEmpty.tpl');

                PlayerUtil::sendMessage($this->_fleet['fleet_owner'], 0, $LNG['sys_mess_qg'], 0, $LNG['sys_mess_spy_report'],
                        $spyReport, $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']);

                // v2.4.31 — Sondear posiciones libres TAMBIÉN cuenta como
                // espionaje para las misiones de facción (misma mecánica que
                // el informe normal). Blindado: nunca rompe el informe.
                try {
                        if (!class_exists('FactionMissionHelper') && defined('ROOT_PATH')) {
                                @require_once ROOT_PATH.'includes/classes/FactionMissionHelper.class.php';
                        }
                        if (class_exists('FactionMissionHelper')) {
                                FactionMissionHelper::addProgress($this->_fleet['fleet_owner'], 'espionage', 'any', 0, 1);
                        }
                } catch (Throwable $e) { /* silencioso */ }

                // Sin nadie que detecte: la sonda SIEMPRE vuelve a casa
                $this->setState(FLEET_RETURN);
                $this->SaveFleet();
        }

        /**
         * ASTROIO v2.4.15 — Calcula el planeta potencial de una posición vacía
         * con las MISMAS fórmulas que PlayerUtil::createPlanet():
         *   dataIndex   = ceil(pos / (max_planets / 15))
         *   temp_max    = banda de la posición (estabilizada por hash)
         *   temp_min    = temp_max - 40
         *   field_max   = floor(fields * planet_factor)
         *   diameter    = floor(1000 * sqrt(field_max))
         * El hash hace que la misma posición SIEMPRE muestre los mismos datos
         * (como si el planeta ya estuviera escaneado).
         */
        private function probeEmptyPosition($universe, $galaxy, $system, $position)
        {
                $config                 = Config::get($universe);
                $maxPlanets             = max(1, (int) $config->max_planets);
                $planetFactor   = max(1, (float) $config->planet_factor);

                // Bandas por posición (idénticas a includes/PlanetData.php)
                $bands                  = array(
                        1  => array('temp' => array(220, 260),  'fields' => array(95, 108),     'name' => 'Árido / Desierto'),
                        2  => array('temp' => array(170, 210),  'fields' => array(97, 110),     'name' => 'Árido / Desierto'),
                        3  => array('temp' => array(120, 160),  'fields' => array(98, 137),     'name' => 'Árido / Desierto'),
                        4  => array('temp' => array(70, 110),   'fields' => array(123, 203), 'name' => 'Selva / Jungla'),
                        5  => array('temp' => array(60, 100),   'fields' => array(148, 210), 'name' => 'Selva / Jungla'),
                        6  => array('temp' => array(50, 90),    'fields' => array(148, 226), 'name' => 'Selva / Jungla'),
                        7  => array('temp' => array(40, 80),    'fields' => array(141, 273), 'name' => 'Templado'),
                        8  => array('temp' => array(30, 70),    'fields' => array(169, 246), 'name' => 'Templado'),
                        9  => array('temp' => array(20, 60),    'fields' => array(161, 238), 'name' => 'Templado / Oceánico'),
                        10 => array('temp' => array(10, 50),    'fields' => array(154, 224), 'name' => 'Templado / Oceánico'),
                        11 => array('temp' => array(0, 40),             'fields' => array(148, 204), 'name' => 'Templado / Oceánico'),
                        12 => array('temp' => array(-10, 30),   'fields' => array(136, 171), 'name' => 'Frío / Oceánico'),
                        13 => array('temp' => array(-50, -10),  'fields' => array(109, 121), 'name' => 'Glacial'),
                        14 => array('temp' => array(-90, -50),  'fields' => array(81, 93),      'name' => 'Glacial'),
                        15 => array('temp' => array(-130, -90), 'fields' => array(65, 74),      'name' => 'Glacial'),
                );

                $dataIndex              = min(15, max(1, (int) ceil($position / ($maxPlanets / 15))));
                $band                   = $bands[$dataIndex];

                // Hash estable por universo+coordenada → valores fijos por posición
                $hashA                  = crc32('astroio-probe-a:'.$universe.':'.$galaxy.':'.$system.':'.$position);
                $hashB                  = crc32('astroio-probe-b:'.$universe.':'.$galaxy.':'.$system.':'.$position);

                $tempRange              = $band['temp'];
                $tempMax                = $tempRange[0] + ($hashA % max(1, $tempRange[1] - $tempRange[0] + 1));
                $tempMin                = $tempMax - 40;

                $fieldRange             = $band['fields'];
                $baseFields             = $fieldRange[0] + ($hashB % max(1, $fieldRange[1] - $fieldRange[0] + 1));
                $maxFields              = (int) floor($baseFields * $planetFactor);
                $diameter               = (int) floor(1000 * sqrt($maxFields));

                return array(
                        'galaxy'                => $galaxy,
                        'system'                => $system,
                        'planet'                => $position,
                        'typeName'              => $band['name'],
                        'temp_min'              => $tempMin,
                        'temp_max'              => $tempMax,
                        'fields'                => $maxFields,
                        'diameter'              => $diameter,
                );
        }
        // ============================================
}
?>