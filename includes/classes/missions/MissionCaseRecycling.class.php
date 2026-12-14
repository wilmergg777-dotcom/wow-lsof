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
 * ASTROIO v1.4 - Asteroides (TIEMPO DE VUELTA CORREGIDO)
 */

// ============================================
// ASTROIO - Cargar EventHelper explícitamente
// ============================================
if (!class_exists('EventHelper')) {
    require_once ROOT_PATH.'includes/classes/EventHelper.class.php';
}
// ============================================
// ASTROIO - Cargar AsteroidHelper (asteroides)
// ============================================
if (!class_exists('AsteroidHelper')) {
    require_once ROOT_PATH.'includes/classes/AsteroidHelper.class.php';
}
// ============================================
// ASTROIO v2.4.15 - Cargar helpers de los Eventos de Asteroide
// (Evento 1: Gigante / Evento 2: PVE)
// ============================================
if (!class_exists('AsteroidGiantHelper')) {
    require_once ROOT_PATH.'includes/classes/AsteroidGiantHelper.class.php';
}
if (!class_exists('AsteroidPveHelper')) {
    require_once ROOT_PATH.'includes/classes/AsteroidPveHelper.class.php';
}
// ============================================

class MissionCaseRecycling extends MissionFunctions implements Mission
{
        function __construct($Fleet)
        {
                $this->_fleet   = $Fleet;
        }
        
        function TargetEvent()
        {       
                global $pricelist, $resource;

                try {
                        // ============================================
                        // ASTROIO v2.4.15 - EVENTO 2: Asteroide PVE
                        // Si el destino es un asteroide PVE: bloquear si el NPC
                        // sigue vivo; dar BONUS + contenedor si ya esta derrotado.
                        // ============================================
                        if (class_exists('AsteroidPveHelper')) {
                                $pveSpawn = AsteroidPveHelper::getSpawnByPlanetId((int) $this->_fleet['fleet_end_id']);
                                if (!empty($pveSpawn)) {
                                        if (empty($pveSpawn['npc_defeated'])) {
                                                $this->blockRecyclePveAsteroid($pveSpawn);
                                                return;
                                        }
                                        $this->recyclePveAsteroid($pveSpawn);
                                        return;
                                }
                        }

                        // ============================================
                        // ASTROIO v2.4.15 - EVENTO 1: Asteroide Gigante
                        // Tiene prioridad sobre los asteroides normales.
                        // ============================================
                        if (class_exists('AsteroidGiantHelper')) {
                                $giant = AsteroidGiantHelper::getGiantAt(
                                        $this->_fleet['fleet_end_galaxy'],
                                        $this->_fleet['fleet_end_system'],
                                        $this->_fleet['fleet_end_planet']
                                );
                                if (!empty($giant)) {
                                        $this->recycleGiantAsteroid($giant);
                                        return;
                                }
                        }

                        // ============================================
                        // ASTROIO - Deteccion de asteroide
                        // ============================================
                        if (class_exists('AsteroidHelper')) {
                                $asteroid = AsteroidHelper::getAsteroidAt(
                                        $this->_fleet['fleet_end_galaxy'],
                                        $this->_fleet['fleet_end_system'],
                                        $this->_fleet['fleet_end_planet']
                                );

                                if (!empty($asteroid)) {
                                        $this->recycleAsteroid($asteroid);
                                        return; // Salimos, la flota ya está configurada para volver
                                }
                        }
                        
                        // ============================================
                        // RECICLAJE DE ESCOMBROS NORMAL
                        // ============================================
                        $resourceIDs    = array(901, 902, 903, 921);
                        $debrisIDs              = array(901, 902);
                        $resQuery               = array();
                        $collectQuery   = array();
                        
                        $collectedGoods = array();
                        foreach($debrisIDs as $debrisID)
                        {
                                $collectedGoods[$debrisID] = 0;
                                $resQuery[]     = 'der_'.$resource[$debrisID];
                        }

                        $sql    = 'SELECT '.implode(',', $resQuery).', ('.implode(' + ', $resQuery).') as total
                        FROM %%PLANETS%% WHERE id = :planetId';

                        $targetData     = Database::get()->selectSingle($sql, array(
                                ':planetId'     => $this->_fleet['fleet_end_id']
                        ));

                        if(!empty($targetData['total']))
                        {
                                $sql                            = 'SELECT * FROM %%USERS%% WHERE id = :userId;';
                                $targetUser                     = Database::get()->selectSingle($sql, array(
                                        ':userId'       => $this->_fleet['fleet_owner']
                                ));

                                $targetUserFactors      = getFactors($targetUser);
                                $shipStorageFactor      = 1 + $targetUserFactors['ShipStorage'];
                        
                                $fleetData                      = FleetFunctions::unserialize($this->_fleet['fleet_array']);

                                $recyclerStorage        = 0;
                                $otherFleetStorage      = 0;

                                foreach ($fleetData as $shipId => $shipAmount)
                                {
                                        if ($shipId == 209 ||  $shipId == 219 || $shipId == 248)
                                        {
                                                $recyclerStorage   += $pricelist[$shipId]['capacity'] * $shipAmount;
                                        }
                                        else
                                        {
                                                $otherFleetStorage += $pricelist[$shipId]['capacity'] * $shipAmount;
                                        }
                                }
                                
                                $recyclerStorage        *= $shipStorageFactor;
                                $otherFleetStorage      *= $shipStorageFactor;

                                $incomingGoods          = 0;
                                foreach($resourceIDs as $resourceID)
                                {
                                        $incomingGoods  += $this->_fleet['fleet_resource_'.$resource[$resourceID]];
                                }

                                $totalStorage = $recyclerStorage + min(0, $otherFleetStorage - $incomingGoods);

                                $param  = array(
                                        ':planetId'     => $this->_fleet['fleet_end_id']
                                );

                                $collectFactor  = min(1, $totalStorage / $targetData['total']);
                                foreach($debrisIDs as $debrisID)
                                {
                                        $fleetColName   = 'fleet_resource_'.$resource[$debrisID];
                                        $debrisColName  = 'der_'.$resource[$debrisID];

                                        $collectedGoods[$debrisID]                      = ceil($targetData[$debrisColName] * $collectFactor);
                                        $collectQuery[]                                         = $debrisColName.' = GREATEST(0, '.$debrisColName.' - :'.$resource[$debrisID].')';
                                        $param[':'.$resource[$debrisID]]        = $collectedGoods[$debrisID];

                                        $this->UpdateFleet($fleetColName, $this->_fleet[$fleetColName] + $collectedGoods[$debrisID]);
                                }

                                $sql    = 'UPDATE %%PLANETS%% SET '.implode(',', $collectQuery).' WHERE id = :planetId;';

                                Database::get()->update($sql, $param);
                        }
                        
                        $totalRecycled  = (int)$collectedGoods[901] + (int)$collectedGoods[902];

                        if ($totalRecycled > 0 && class_exists('EventHelper')) {
                                EventHelper::updateProgress($this->_fleet['fleet_owner'], 'recycle_debris', $totalRecycled);
                        }
                        
                        $LNG            = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);
                        
                        $Message        = sprintf($LNG['sys_recy_gotten'], 
                                pretty_number($collectedGoods[901]), $LNG['tech'][901],
                                pretty_number($collectedGoods[902]), $LNG['tech'][902]
                        );

                        PlayerUtil::sendMessage($this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                                $LNG['sys_recy_report'], $Message, $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']);

                        // ============================================
                        // ASTROIO - CALCULAR TIEMPO DE VUELTA (ESCOMBROS)
                        // ============================================
                        $Duration = max(1, $this->_fleet['fleet_end_time'] - $this->_fleet['fleet_start_time']);
                        $this->UpdateFleet('fleet_start_time', TIMESTAMP);
                        $this->UpdateFleet('fleet_end_time', TIMESTAMP + $Duration);
                        // ============================================

                        $this->setState(FLEET_RETURN);
                        $this->SaveFleet();

                } catch (Throwable $e) {
                        // Si algo falla en la llegada (escombros), devolvemos la flota a casa a la fuerza
                        $logDir = defined('ROOT_PATH') ? ROOT_PATH : dirname(__FILE__) . '/../../../';
                        @file_put_contents(
                                $logDir . 'cache/asteroid_error.log',
                                '[' . date('Y-m-d H:i:s') . '] ERROR EN LLEGADA: ' . $e->getMessage() . ' en ' . $e->getFile() . ':' . $e->getLine() . PHP_EOL,
                                FILE_APPEND
                        );
                        
                        // ============================================
                        // ASTROIO - CALCULAR TIEMPO DE VUELTA (ERROR)
                        // ============================================
                        $Duration = max(1, $this->_fleet['fleet_end_time'] - $this->_fleet['fleet_start_time']);
                        $this->UpdateFleet('fleet_start_time', TIMESTAMP);
                        $this->UpdateFleet('fleet_end_time', TIMESTAMP + $Duration);
                        // ============================================

                        $this->setState(FLEET_RETURN);
                        $this->SaveFleet();
                }
        }
        
        // ============================================
        // ASTROIO - Reciclaje de un asteroide
        // ============================================
        private function recycleAsteroid($asteroid)
        {
                try {
                        $db = Database::get();
                        $prefix = defined('DB_PREFIX') ? DB_PREFIX : 'uni1_';

                        $sql = 'SELECT * FROM %%USERS%% WHERE id = :userId;';
                        $targetUser = $db->selectSingle($sql, array(
                                ':userId' => $this->_fleet['fleet_owner']
                        ));

                        $targetUserFactors  = getFactors($targetUser);
                        $shipStorageFactor  = 1 + $targetUserFactors['ShipStorage'];
                        $fleetData = FleetFunctions::unserialize($this->_fleet['fleet_array']);

                        // Procesar reciclaje
                        $result = AsteroidHelper::recycleAsteroid(
                                $this->_fleet,
                                $asteroid,
                                $fleetData,
                                $shipStorageFactor
                        );

                        $collected = $result['collected'];

                        // Actualizar flota
                        $this->UpdateFleet('fleet_resource_metal',     $this->_fleet['fleet_resource_metal']     + $collected[901]);
                        $this->UpdateFleet('fleet_resource_crystal',   $this->_fleet['fleet_resource_crystal']   + $collected[902]);
                        $this->UpdateFleet('fleet_resource_deuterium', $this->_fleet['fleet_resource_deuterium'] + $collected[903]);

                        if ($result['chest']) {
                                $this->UpdateFleet('fleet_asteroid_chest', 1);
                        }

                        // Eventos
                        $totalRecycled = $collected[901] + $collected[902] + $collected[903];
                        if ($totalRecycled > 0 && class_exists('EventHelper')) {
                                EventHelper::updateProgress($this->_fleet['fleet_owner'], 'recycle_debris', $totalRecycled);
                        }

                        if (class_exists('EventHelper')) {
                                $ownerId = (int)$this->_fleet['fleet_owner'];
                                EventHelper::updateProgress($ownerId, 'recycle_asteroid', 1, 0);
                                $typeMap = array('metal' => 1, 'crystal' => 2, 'deuterium' => 3, 'container' => 4);
                                if (isset($typeMap[$asteroid['type']])) {
                                        EventHelper::updateProgress($ownerId, 'recycle_asteroid', 1, $typeMap[$asteroid['type']]);
                                }
                        }

                        // Mensaje
                        $LNG = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);
                        $message  = "Has reciclado un asteroide:<br><br>";
                        if ($collected[901] > 0) $message .= "- Metal: " . pretty_number($collected[901]) . "<br>";
                        if ($collected[902] > 0) $message .= "- Cristal: " . pretty_number($collected[902]) . "<br>";
                        if ($collected[903] > 0) $message .= "- Deuterio: " . pretty_number($collected[903]) . "<br>";
                        
                        if ($result['chest']) {
                                $rarityTxt = array('common'=>'Comun','rare'=>'Raro','epic'=>'Epico','mythic'=>'Mitico');
                                $r = isset($rarityTxt[$result['chest_rarity']]) ? $rarityTxt[$result['chest_rarity']] : 'Comun';
                                $message .= "<br>Has encontrado un CONTENEDOR " . $r . ".<br>Llegara a tu planeta cuando la flota regrese.";
                        }

                        PlayerUtil::sendMessage(
                                $this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                                'Reciclaje de asteroide', $message,
                                $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']
                        );

                } catch (Throwable $e) {
                        // Si algo falla, guardar log
                        $logDir = defined('ROOT_PATH') ? ROOT_PATH : dirname(__FILE__) . '/../../../';
                        @file_put_contents(
                                $logDir . 'cache/asteroid_error.log',
                                '[' . date('Y-m-d H:i:s') . '] ERROR EN ASTEROIDE: ' . $e->getMessage() . ' en ' . $e->getFile() . ':' . $e->getLine() . PHP_EOL,
                                FILE_APPEND
                        );
                }

                // ============================================
                // ASTROIO - CALCULAR TIEMPO DE VUELTA (ASTEROIDE)
                // ============================================
                $Duration = max(1, $this->_fleet['fleet_end_time'] - $this->_fleet['fleet_start_time']);
                $this->UpdateFleet('fleet_start_time', TIMESTAMP);
                $this->UpdateFleet('fleet_end_time', TIMESTAMP + $Duration);
                // ============================================

                // PASE LO QUE PASE, LA FLOTA VUELVE A CASA
                $this->setState(FLEET_RETURN);
                $this->SaveFleet();
        }
        // ============================================
        
        // ============================================
        // ASTROIO v2.4.15 - EVENTO 1: Reciclaje del Asteroide Gigante
        // ============================================
        private function recycleGiantAsteroid($giant)
        {
                try {
                        $db = Database::get();

                        $sql = 'SELECT * FROM %%USERS%% WHERE id = :userId;';
                        $targetUser = $db->selectSingle($sql, array(
                                ':userId' => $this->_fleet['fleet_owner']
                        ));

                        $targetUserFactors  = getFactors($targetUser);
                        $shipStorageFactor  = 1 + $targetUserFactors['ShipStorage'];
                        $fleetData = FleetFunctions::unserialize($this->_fleet['fleet_array']);

                        $result = AsteroidGiantHelper::recycleGiant(
                                $this->_fleet,
                                $giant,
                                $fleetData,
                                $shipStorageFactor
                        );

                        $collected = $result['collected'];
                        $bonus     = $result['bonus'];

                        // Lo recolectado + el bonus se cargan en la flota
                        $this->UpdateFleet('fleet_resource_metal',     $this->_fleet['fleet_resource_metal']     + $collected[901] + $bonus[901]);
                        $this->UpdateFleet('fleet_resource_crystal',   $this->_fleet['fleet_resource_crystal']   + $collected[902] + $bonus[902]);
                        $this->UpdateFleet('fleet_resource_deuterium', $this->_fleet['fleet_resource_deuterium'] + $collected[903] + $bonus[903]);

                        // Drop raro (Norium/Germanium) para el primer reclamador
                        $dropGranted = null;
                        if (!empty($result['drop']) && class_exists('FleetFunctions') && FleetFunctions::hasNewResCols()) {
                                $dropGranted = $result['drop'];
                                if ($dropGranted['type'] === 'norium') {
                                        $this->UpdateFleet('fleet_resource_norium', (isset($this->_fleet['fleet_resource_norium']) ? $this->_fleet['fleet_resource_norium'] : 0) + $dropGranted['amount']);
                                } else {
                                        $this->UpdateFleet('fleet_resource_germanium', (isset($this->_fleet['fleet_resource_germanium']) ? $this->_fleet['fleet_resource_germanium'] : 0) + $dropGranted['amount']);
                                }
                        }

                        // Eventos (progreso)
                        $totalRecycled = $collected[901] + $collected[902] + $collected[903];
                        if ($totalRecycled > 0 && class_exists('EventHelper')) {
                                EventHelper::updateProgress($this->_fleet['fleet_owner'], 'recycle_debris', $totalRecycled);
                                EventHelper::updateProgress($this->_fleet['fleet_owner'], 'recycle_asteroid', 1, 0);
                        }

                        // Mensaje con el resumen
                        $LNG = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);
                        $message  = "Asteroide GIGANTE [".$giant['galaxy'].":".$giant['system'].":".$giant['planet']."]:<br><br>";
                        if ($collected[901] > 0) $message .= "- Metal: <span class='element901'>".pretty_number($collected[901])."</span>".($bonus[901] > 0 ? " <small>(+".pretty_number($bonus[901])." bonus)</small>" : "")."<br>";
                        if ($collected[902] > 0) $message .= "- Cristal: <span class='element902'>".pretty_number($collected[902])."</span>".($bonus[902] > 0 ? " <small>(+".pretty_number($bonus[902])." bonus)</small>" : "")."<br>";
                        if ($collected[903] > 0) $message .= "- Deuterio: <span class='element903'>".pretty_number($collected[903])."</span>".($bonus[903] > 0 ? " <small>(+".pretty_number($bonus[903])." bonus)</small>" : "")."<br>";

                        if ($dropGranted !== null) {
                                $dropName  = ($dropGranted['type'] === 'norium') ? 'Norio' : 'Germanio';
                                $dropClass = ($dropGranted['type'] === 'norium') ? 'element932' : 'element933';
                                $message .= "<br> ¡DROP ÚNICO! Primer reclamador: <span class='".$dropClass."'>".pretty_number($dropGranted['amount'])." ".$dropName."</span><br>";
                        }

                        if ($result['emptied']) {
                                $message .= "<br>El asteroide gigante quedó vacío y desaparece del mapa.<br>El próximo aparecerá en ".(int) AsteroidGiantHelper::getConfig()['interval_days']." días.";
                        } else {
                                $message .= "<br>Quedan más recursos en el asteroide: envía más recicladores antes de que expire.";
                        }

                        PlayerUtil::sendMessage(
                                $this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                                'Asteroide Gigante', $message,
                                $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']
                        );

                } catch (Throwable $e) {
                        $logDir = defined('ROOT_PATH') ? ROOT_PATH : dirname(__FILE__) . '/../../../';
                        @file_put_contents(
                                $logDir . 'cache/asteroid_error.log',
                                '[' . date('Y-m-d H:i:s') . '] ERROR EN ASTEROIDE GIGANTE: ' . $e->getMessage() . ' en ' . $e->getFile() . ':' . $e->getLine() . PHP_EOL,
                                FILE_APPEND
                        );
                }

                // TIEMPO DE VUELTA Y REGRESO (mismo patrón que el asteroide normal)
                $Duration = max(1, $this->_fleet['fleet_end_time'] - $this->_fleet['fleet_start_time']);
                $this->UpdateFleet('fleet_start_time', TIMESTAMP);
                $this->UpdateFleet('fleet_end_time', TIMESTAMP + $Duration);

                $this->setState(FLEET_RETURN);
                $this->SaveFleet();
        }
        // ============================================

        // ============================================
        // ASTROIO v2.4.15 - EVENTO 2: Reciclaje del Asteroide PVE
        // (solo llega aquí si el NPC está derrotado)
        // ============================================
        private function recyclePveAsteroid($pveSpawn)
        {
                global $pricelist;

                try {
                        $db = Database::get();

                        $sql = 'SELECT * FROM %%USERS%% WHERE id = :userId;';
                        $targetUser = $db->selectSingle($sql, array(
                                ':userId' => $this->_fleet['fleet_owner']
                        ));

                        $targetUserFactors  = getFactors($targetUser);
                        $shipStorageFactor  = 1 + $targetUserFactors['ShipStorage'];
                        $fleetData = FleetFunctions::unserialize($this->_fleet['fleet_array']);

                        // Bodega disponible (misma lógica nativa)
                        $recyclerStorage   = 0;
                        $otherFleetStorage = 0;
                        foreach ($fleetData as $shipId => $shipAmount) {
                                if ($shipId == 209 || $shipId == 219 || $shipId == 248) {
                                        $recyclerStorage += $pricelist[$shipId]['capacity'] * $shipAmount;
                                } else {
                                        $otherFleetStorage += $pricelist[$shipId]['capacity'] * $shipAmount;
                                }
                        }
                        $recyclerStorage   *= $shipStorageFactor;
                        $otherFleetStorage *= $shipStorageFactor;

                        $incomingGoods = (int) $this->_fleet['fleet_resource_metal']
                                       + (int) $this->_fleet['fleet_resource_crystal']
                                       + (int) $this->_fleet['fleet_resource_deuterium'];
                        $totalStorage = $recyclerStorage + min(0, $otherFleetStorage - $incomingGoods);
                        if ($totalStorage < 0) $totalStorage = 0;

                        // Núcleo del asteroide (der_metal / der_crystal del planeta fantasma)
                        $derData = $db->selectSingle(
                                'SELECT der_metal, der_crystal FROM %%PLANETS%% WHERE id = :pid',
                                array(':pid' => (int) $pveSpawn['ghost_planet_id'])
                        );
                        if (empty($derData)) $derData = array('der_metal' => 0, 'der_crystal' => 0);

                        $totalDebris = (int) $derData['der_metal'] + (int) $derData['der_crystal'];
                        $collected   = array(901 => 0, 902 => 0, 903 => 0);
                        $collectFactor = ($totalDebris > 0) ? min(1, $totalStorage / $totalDebris) : 0;

                        if ($totalDebris > 0 && $collectFactor > 0) {
                                $collected[901] = (int) ceil($derData['der_metal']   * $collectFactor);
                                $collected[902] = (int) ceil($derData['der_crystal'] * $collectFactor);

                                $db->update(
                                        'UPDATE %%PLANETS%% SET
                                        der_metal   = GREATEST(0, der_metal   - :m),
                                        der_crystal = GREATEST(0, der_crystal - :c)
                                        WHERE id = :pid',
                                        array(':m' => $collected[901], ':c' => $collected[902], ':pid' => (int) $pveSpawn['ghost_planet_id'])
                                );
                        }

                        $cfg = AsteroidPveHelper::getConfig(true);
                        $bonusPct = is_array($cfg) && isset($cfg['bonus_percent']) ? (int) $cfg['bonus_percent'] : 100;

                        $bonusMetal   = (int) floor($collected[901] * $bonusPct / 100);
                        $bonusCrystal = (int) floor($collected[902] * $bonusPct / 100);
                        $bonusDeut    = 0;
                        $chestGiven   = false;
                        $claimed      = AsteroidPveHelper::claimForRecycle($pveSpawn, $this->_fleet['fleet_owner']);

                        if ($claimed) {
                                // Primer reclamador: BONUS + Deuterio + contenedor garantizado
                                $bonusDeut  = (int) floor(($collected[901] + $collected[902]) * mt_rand(20, 40) / 100);
                                $chestGiven = is_array($cfg) && !empty($cfg['guaranteed_drop']);
                        }

                        $this->UpdateFleet('fleet_resource_metal',     $this->_fleet['fleet_resource_metal']     + $collected[901] + $bonusMetal);
                        $this->UpdateFleet('fleet_resource_crystal',   $this->_fleet['fleet_resource_crystal']   + $collected[902] + $bonusCrystal);
                        $this->UpdateFleet('fleet_resource_deuterium', $this->_fleet['fleet_resource_deuterium'] + $collected[903] + $bonusDeut);

                        if ($chestGiven) {
                                $this->UpdateFleet('fleet_asteroid_chest', 1);
                        }

                        // Eventos
                        $totalRecycled = $collected[901] + $collected[902] + $collected[903];
                        if ($totalRecycled > 0 && class_exists('EventHelper')) {
                                EventHelper::updateProgress($this->_fleet['fleet_owner'], 'recycle_debris', $totalRecycled);
                        }

                        // Mensaje
                        $LNG = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);
                        $message  = "Asteroide PVE [".$pveSpawn['galaxy'].":".$pveSpawn['system'].":".$pveSpawn['planet']."]:<br><br>";
                        if ($collected[901] > 0) $message .= "- Metal: <span class='element901'>".pretty_number($collected[901])."</span>".($bonusMetal > 0 ? " <small>(+".pretty_number($bonusMetal)." bonus)</small>" : "")."<br>";
                        if ($collected[902] > 0) $message .= "- Cristal: <span class='element902'>".pretty_number($collected[902])."</span>".($bonusCrystal > 0 ? " <small>(+".pretty_number($bonusCrystal)." bonus)</small>" : "")."<br>";
                        if ($bonusDeut > 0)      $message .= "- Deuterio (botín PVE): <span class='element903'>".pretty_number($bonusDeut)."</span><br>";

                        if ($claimed && $chestGiven) {
                                $message .= "<br> ¡RECOMPENSA DEL PRIMER RECLAMADOR!<br>Has encontrado un CONTENEDOR.<br>Llegará a tu planeta cuando la flota regrese.";
                        }

                        if ($totalDebris - $collected[901] - $collected[902] > 0) {
                                $message .= "<br>Quedan más escombros: envía más recicladores antes de que expire.";
                        }

                        PlayerUtil::sendMessage(
                                $this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                                'Asteroide PVE', $message,
                                $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']
                        );

                } catch (Throwable $e) {
                        $logDir = defined('ROOT_PATH') ? ROOT_PATH : dirname(__FILE__) . '/../../../';
                        @file_put_contents(
                                $logDir . 'cache/asteroid_error.log',
                                '[' . date('Y-m-d H:i:s') . '] ERROR EN ASTEROIDE PVE: ' . $e->getMessage() . ' en ' . $e->getFile() . ':' . $e->getLine() . PHP_EOL,
                                FILE_APPEND
                        );
                }

                // TIEMPO DE VUELTA Y REGRESO
                $Duration = max(1, $this->_fleet['fleet_end_time'] - $this->_fleet['fleet_start_time']);
                $this->UpdateFleet('fleet_start_time', TIMESTAMP);
                $this->UpdateFleet('fleet_end_time', TIMESTAMP + $Duration);

                $this->setState(FLEET_RETURN);
                $this->SaveFleet();
        }

        // ============================================
        // ASTROIO v2.4.15 - EVENTO 2: Reciclaje BLOQUEADO (NPC vivo)
        // La flota vuelve a casa sin recoger nada.
        // ============================================
        private function blockRecyclePveAsteroid($pveSpawn)
        {
                $LNG = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);

                $message = " <b>Reciclaje bloqueado</b><br><br>";
                $message .= "El asteroide PVE [".$pveSpawn['galaxy'].":".$pveSpawn['system'].":".$pveSpawn['planet']."] está protegido por una <b>flota NPC activa</b>.<br>";
                $message .= "Envía una flota de ataque y derrota la flota NPC antes de poder reciclar.<br><br>";
                $message .= "La flota de recicladores vuelve a casa sin cargar nada.";

                PlayerUtil::sendMessage(
                        $this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                        'Reciclaje bloqueado', $message,
                        $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']
                );

                // TIEMPO DE VUELTA Y REGRESO
                $Duration = max(1, $this->_fleet['fleet_end_time'] - $this->_fleet['fleet_start_time']);
                $this->UpdateFleet('fleet_start_time', TIMESTAMP);
                $this->UpdateFleet('fleet_end_time', TIMESTAMP + $Duration);

                $this->setState(FLEET_RETURN);
                $this->SaveFleet();
        }
        // ============================================

        function EndStayEvent()
        {
                return;
        }
        
        function ReturnEvent()
        {
                try {
                        $LNG            = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);

                        // ============================================
                        // ASTROIO - Entrega del contenedor
                        // ============================================
                        if (!empty($this->_fleet['fleet_asteroid_chest'])) {
                                if (class_exists('AsteroidHelper')) {
                                        AsteroidHelper::deliverChest($this->_fleet['fleet_owner']);
                                }

                                PlayerUtil::sendMessage(
                                        $this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                                        'Contenedor recibido',
                                        'Tu flota ha regresado con un contenedor.<br>Abrelo en:<br><a href="game.php?page=containers">Contenedores</a>',
                                        $this->_fleet['fleet_end_time'], NULL, 1, $this->_fleet['fleet_universe']
                                );
                        }
                        // ============================================

                        $sql            = 'SELECT name FROM %%PLANETS%% WHERE id = :planetId;';
                        $planetName     = Database::get()->selectSingle($sql, array(
                                ':planetId'     => $this->_fleet['fleet_start_id'],
                        ), 'name');
                
                        $Message        = sprintf($LNG['sys_tran_mess_owner'],
                                $planetName, GetStartAddressLink($this->_fleet, ''),
                                pretty_number($this->_fleet['fleet_resource_metal']), $LNG['tech'][901],
                                pretty_number($this->_fleet['fleet_resource_crystal']), $LNG['tech'][902],
                                pretty_number($this->_fleet['fleet_resource_deuterium']), $LNG['tech'][903]
                        );

                        PlayerUtil::sendMessage($this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 4, $LNG['sys_mess_fleetback'],
                                $Message, $this->_fleet['fleet_end_time'], NULL, 1, $this->_fleet['fleet_universe']);

                } catch (Throwable $e) {
                        // Si falla la entrega del mensaje, guardar log
                        $logDir = defined('ROOT_PATH') ? ROOT_PATH : dirname(__FILE__) . '/../../../';
                        @file_put_contents(
                                $logDir . 'cache/asteroid_error.log',
                                '[' . date('Y-m-d H:i:s') . '] ERROR EN RETORNO: ' . $e->getMessage() . ' en ' . $e->getFile() . ':' . $e->getLine() . PHP_EOL,
                                FILE_APPEND
                        );
                }

                // PASE LO QUE PASE, LOS RECURSOS SE ACREDITAN AL PLANETA
                $this->RestoreFleet();
        }
}