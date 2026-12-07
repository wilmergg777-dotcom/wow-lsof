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
 */

class VarsBuildCache implements BuildCache
{
        function buildCache()
        {
                $resource               = array();
                $requeriments   = array();
                $pricelist              = array();
                $CombatCaps             = array();
                $reslist                = array();
                $ProdGrid               = array();

                $reslist['prod']                = array();
                $reslist['storage']             = array();
                $reslist['bonus']               = array();
                $reslist['one']                 = array();
                $reslist['build']               = array();
                $reslist['allow'][1]    = array();
                $reslist['allow'][3]    = array();
                $reslist['tech']                = array();
                $reslist['fleet']               = array();
                $reslist['defense']             = array();
                $reslist['missile']             = array();
                $reslist['officier']    = array();
                $reslist['dmfunc']              = array();
                
                $db     = Database::get();
                
                $reqResult              = $db->nativeQuery('SELECT * FROM %%VARS_REQUIRE%%;');
                foreach($reqResult as $reqRow)
                {
                        $requeriments[$reqRow['elementID']][$reqRow['requireID']]       = $reqRow['requireLevel'];
                }

                $varsResult             = $db->nativeQuery('SELECT * FROM %%VARS%% ORDER BY sort_order ASC, elementID ASC;');
                foreach($varsResult as $varsRow)
                {
                        $resource[$varsRow['elementID']]        = $varsRow['name'];
                        $CombatCaps[$varsRow['elementID']]      = array(
                                'attack'        => $varsRow['attack'],
                                'shield'        => $varsRow['defend'],
                        );
                        
                                $pricelist[$varsRow['elementID']]       = array(
                                                                        'cost'          => array(
                                        901     => $varsRow['cost901'] ?? 0,
                                        902     => $varsRow['cost902'] ?? 0,
                                        903     => $varsRow['cost903'] ?? 0,
                                        911     => $varsRow['cost911'] ?? 0,
                                        921     => $varsRow['cost921'] ?? 0,
                                        931     => $varsRow['cost931'] ?? 0,
                                        932     => $varsRow['cost932'] ?? 0,
                                        933     => $varsRow['cost933'] ?? 0,
                                ),
                                'factor'                => $varsRow['factor'],
                                'max'                   => $varsRow['maxLevel'],
                                'consumption'   => $varsRow['consumption1'],
                                'consumption2'  => $varsRow['consumption2'],
                                'speed'                 => $varsRow['speed1'],
                                'speed2'                => $varsRow['speed2'],
                                'capacity'              => $varsRow['capacity'],
                                'tech'                  => $varsRow['speedTech'],
                                'time'                  => $varsRow['timeBonus'],
                                'bonus'                 => array(
                                        'Attack'                        => array($varsRow['bonusAttack'], $varsRow['bonusAttackUnit']),
                                        'Defensive'                     => array($varsRow['bonusDefensive'], $varsRow['bonusDefensiveUnit']),
                                        'Shield'                        => array($varsRow['bonusShield'], $varsRow['bonusShieldUnit']),
                                        'BuildTime'                     => array($varsRow['bonusBuildTime'], $varsRow['bonusBuildTimeUnit']),
                                        'ResearchTime'          => array($varsRow['bonusResearchTime'], $varsRow['bonusResearchTimeUnit']),
                                        'ShipTime'                      => array($varsRow['bonusShipTime'], $varsRow['bonusShipTimeUnit']),
                                        'DefensiveTime'         => array($varsRow['bonusDefensiveTime'], $varsRow['bonusDefensiveTimeUnit']),
                                        'Resource'                      => array($varsRow['bonusResource'], $varsRow['bonusResourceUnit']),
                                        'Energy'                        => array($varsRow['bonusEnergy'], $varsRow['bonusEnergyUnit']),
                                        'ResourceStorage'       => array($varsRow['bonusResourceStorage'], $varsRow['bonusResourceStorageUnit']),
                                        'ShipStorage'           => array($varsRow['bonusShipStorage'], $varsRow['bonusShipStorageUnit']),
                                        'FlyTime'                       => array($varsRow['bonusFlyTime'], $varsRow['bonusFlyTimeUnit']),
                                        'FleetSlots'            => array($varsRow['bonusFleetSlots'], $varsRow['bonusFleetSlotsUnit']),
                                        'Planets'                       => array($varsRow['bonusPlanets'], $varsRow['bonusPlanetsUnit']),
                                        'SpyPower'                      => array($varsRow['bonusSpyPower'], $varsRow['bonusSpyPowerUnit']),
                                        'Expedition'            => array($varsRow['bonusExpedition'], $varsRow['bonusExpeditionUnit']),
                                        'GateCoolTime'          => array($varsRow['bonusGateCoolTime'], $varsRow['bonusGateCoolTimeUnit']),
                                        'MoreFound'                     => array($varsRow['bonusMoreFound'], $varsRow['bonusMoreFoundUnit']),
                                ),
                        );
                        
                        $ProdGrid[$varsRow['elementID']]['production']  = array(
                                901     => $varsRow['production901'],
                                902     => $varsRow['production902'],
                                903     => $varsRow['production903'],
                                911     => $varsRow['production911'],
                                // 🆕 v2.4.0 — Recursos nuevos (mina de Norio 7 / Mina de Germanio 17)
                                932     => $varsRow['production932'],
                                933     => $varsRow['production933'],
                        );

                        $ProdGrid[$varsRow['elementID']]['storage']     = array(
                                901     => $varsRow['storage901'],
                                902     => $varsRow['storage902'],
                                903     => $varsRow['storage903'],
                                // 🆕 v2.4.0 — Almacenes de Norio (25) / Germanio (26)
                                932     => $varsRow['storage932'],
                                933     => $varsRow['storage933'],
                        );
                        
                        // 🆕 FIX: Forzar que las minas 7 (Norio) y 17 (Germanio) se consideren productoras
                        // para que consuman energía y salgan en la lista de producción.
                        if(array_filter($ProdGrid[$varsRow['elementID']]['production']) || in_array($varsRow['elementID'], array(7, 17)))
                                $reslist['prod'][]              = $varsRow['elementID'];
                                
                        if(array_filter($ProdGrid[$varsRow['elementID']]['storage']))
                                $reslist['storage'][]   = $varsRow['elementID'];
                                
                        if(($varsRow['bonusAttack'] + $varsRow['bonusDefensive'] + $varsRow['bonusShield'] + $varsRow['bonusBuildTime'] + 
                                $varsRow['bonusResearchTime'] + $varsRow['bonusShipTime'] + $varsRow['bonusDefensiveTime'] + $varsRow['bonusResource'] + 
                                $varsRow['bonusEnergy'] + $varsRow['bonusResourceStorage'] + $varsRow['bonusShipStorage'] + $varsRow['bonusFlyTime'] + 
                                $varsRow['bonusFleetSlots'] + $varsRow['bonusPlanets'] + $varsRow['bonusSpyPower'] + $varsRow['bonusExpedition'] + 
                                $varsRow['bonusGateCoolTime'] + $varsRow['bonusMoreFound']) != 0)
                        {
                                $reslist['bonus'][]             = $varsRow['elementID'];
                        }
                        if($varsRow['onePerPlanet'] == 1)
                                $reslist['one'][]               = $varsRow['elementID'];
                        
                        switch($varsRow['class']) {
                                case 0: 
                                        $reslist['build'][]     = $varsRow['elementID'];
                                        $tmp    = explode(',', $varsRow['onPlanetType']);
                                        foreach($tmp as $type) 
                                                $reslist['allow'][$type][]      = $varsRow['elementID'];
                                break;
                                case 100: 
                                        $reslist['tech'][]      = $varsRow['elementID'];
                                break;
                                case 200: 
                                        $reslist['fleet'][]     = $varsRow['elementID'];
                                break;
                                case 400: 
                                        $reslist['defense'][]   = $varsRow['elementID'];
                                break;
                                case 500: 
                                        $reslist['missile'][]   = $varsRow['elementID'];
                                break;
                                case 600: 
                                        $reslist['officier'][]  = $varsRow['elementID'];
                                break;
                                case 700: 
                                        $reslist['dmfunc'][]    = $varsRow['elementID'];
                                break;
                        }
                }

                $rapidResult            = $db->nativeQuery('SELECT * FROM %%VARS_RAPIDFIRE%%;');
                foreach($rapidResult as $rapidRow)
                {
                        $CombatCaps[$rapidRow['elementID']]['sd'][$rapidRow['rapidfireID']]     = $rapidRow['shoots'];
                }
                
                return array(
                        'reslist'               => $reslist,
                        'ProdGrid'              => $ProdGrid,
                        'CombatCaps'    => $CombatCaps,
                        'resource'              => $resource,
                        'pricelist'             => $pricelist,
                        'requeriments'  => $requeriments,
                        // ✅ AstroIO v2.4.30 — firma de la BD guardada DENTRO de la caché
                        'astrosig'      => self::dbSignature(),
                );
        }
        
        /* ═════════════════════════════════════════════════════════════
           ✅ AstroIO v2.4.30 — FIRMA ligera de las tablas de VARS
           2 consultas minúsculas (tabla vars ~100 filas): si cambia
           cualquier elemento, nivel o requisito, la firma cambia y el
           juego regenera la caché automáticamente (includes/vars.php).
           ═════════════════════════════════════════════════════════════ */
        static public function dbSignature()
        {
                $db     = Database::get();
                
                $row    = $db->nativeQuery('SELECT COUNT(*) AS cnt, COALESCE(MAX(elementID),0) AS mx, COALESCE(SUM(maxLevel),0) AS ml, COALESCE(SUM(cost921),0) AS mo FROM %%VARS%%;');
                $row    = $row[0];
                
                $req    = $db->nativeQuery('SELECT COUNT(*) AS rc, COALESCE(SUM(requireLevel),0) AS rl FROM %%VARS_REQUIRE%%;');
                $req    = $req[0];

                // 🆕 v2.4.31 — incluir vars_rapidfire en la firma: si se añaden
                // filas de fuego rápido (ej. Taladrador de Norio 234 con las
                // mismas entradas que el Satélite Solar 212), la caché debe
                // regenerarse sola o el combate seguiría usando los 'sd' viejos.
                $rf     = $db->nativeQuery('SELECT COUNT(*) AS fc, COALESCE(SUM(shoots),0) AS fs FROM %%VARS_RAPIDFIRE%%;');
                $rf     = $rf[0];
                
                return $row['cnt'].':'.$row['mx'].':'.$row['ml'].':'.$row['mo'].':'.$req['rc'].':'.$req['rl'].':'.$rf['fc'].':'.$rf['fs'];
        }
}