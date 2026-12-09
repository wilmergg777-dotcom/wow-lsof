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

class ShowResourcesPage extends AbstractGamePage
{
        public static $requireModule = MODULE_RESSOURCE_LIST;

        function __construct() 
        {
                parent::__construct();
        }
        
        function send()
        {
                global $resource, $USER, $PLANET;
                if ($USER['urlaubs_modus'] == 0)
                {
                        $updateSQL      = array();
                        if(!isset($_POST['prod']))
                                $_POST['prod'] = array();


                        $param  = array(':planetId' => $PLANET['id']);
                        
                        foreach($_POST['prod'] as $resourceId => $Value)
                        {
                                $FieldName = $resource[$resourceId].'_porcent';
                                if (!isset($PLANET[$FieldName]) || !in_array($Value, range(0, 10)))
                                        continue;
                                
                                $updateSQL[]    = $FieldName." = :".$FieldName;
                                $param[':'.$FieldName]          = (int) $Value;
                                $PLANET[$FieldName]                     = $Value;
                        }

                        if(!empty($updateSQL))
                        {
                                $sql    = 'UPDATE %%PLANETS%% SET '.implode(', ', $updateSQL).' WHERE id = :planetId;';

                                Database::get()->update($sql, $param);

                                $this->ecoObj->setData($USER, $PLANET);
                                $this->ecoObj->ReBuildCache();
                                list($USER, $PLANET)    = $this->ecoObj->getData();
                                $PLANET['eco_hash'] = $this->ecoObj->CreateHash();
                        }
                }

                $this->save();
                $this->redirectTo('game.php?page=resources');
        }
        function show()
        {
                global $LNG, $ProdGrid, $resource, $reslist, $USER, $PLANET;

                $config = Config::get();

                if($USER['urlaubs_modus'] == 1 || $PLANET['planet_type'] != 1)
                {
                        $basicIncome[901]       = 0;
                        $basicIncome[902]       = 0;
                        $basicIncome[903]       = 0;
                        $basicIncome[911]       = 0;
                }
                else
                {               
                        $basicIncome[901]       = isset($resource[901]) ? $config->{$resource[901].'_basic_income'} : 0;
                        $basicIncome[902]       = isset($resource[902]) ? $config->{$resource[902].'_basic_income'} : 0;
                        $basicIncome[903]       = isset($resource[903]) ? $config->{$resource[903].'_basic_income'} : 0;
                        $basicIncome[911]       = isset($resource[911]) ? $config->{$resource[911].'_basic_income'} : 0;
                }
                
                $temp   = array(
                        901     => array(
                                'plus'  => 0,
                                'minus' => 0,
                        ),
                        902     => array(
                                'plus'  => 0,
                                'minus' => 0,
                        ),
                        903     => array(
                                'plus'  => 0,
                                'minus' => 0,
                        ),
                        911     => array(
                                'plus'  => 0,
                                'minus' => 0,
                        ),
                        // v2.4.14 — Recursos nuevos en la tabla de producción
                        932     => array(
                                'plus'  => 0,
                                'minus' => 0,
                        ),
                        933     => array(
                                'plus'  => 0,
                                'minus' => 0,
                        )
                );
                
                $ressIDs                = array_merge(array(), $reslist['resstype'][1], $reslist['resstype'][2]);

                $productionList = array();

                if($PLANET['energy_used'] != 0) {
                        $prodLevel      = min(1, $PLANET['energy'] / abs($PLANET['energy_used']));
                } else {
                        $prodLevel      = 0;
                }

                /* Data for eval */
                $BuildEnergy            = isset($resource[113]) && isset($USER[$resource[113]]) ? $USER[$resource[113]] : 0;
                $BuildTemp          = isset($PLANET['temp_max']) ? $PLANET['temp_max'] : 0;

                foreach($reslist['prod'] as $ProdID)
                {
                        /* ═══════════════════════════════════════════════════════
                         * v7.12 — LA TABLA MUESTRA SIEMPRE TODAS LAS INSTALACIONES
                         * (peticion del propietario, foto del 9/12/2026): antes se
                         * saltaban los edificios de nivel 0 y por eso la tabla podia
                         * quedar con una sola fila (solo la Planta de fusion) y
                         * "faltaban" la Mina de Norio y la Mina de Germanio, igual
                         * que pasaba con las demas minas sin subir. Ahora TODAS las
                         * instalaciones de produccion (metal, cristal, deuterio,
                         * NORIO, GERMANIO, planta solar, fusion y satelites) salen
                         * SIEMPRE en la tabla, esten al nivel que esten, igual que
                         * en la vista de referencia del movil.
                         * ═══════════════════════════════════════════════════════ */

                        $elementLevel = isset($resource[$ProdID]) && isset($PLANET[$resource[$ProdID]]) ? $PLANET[$resource[$ProdID]] : 0;
                        $prodLevelPercent = isset($resource[$ProdID]) && isset($PLANET[$resource[$ProdID].'_porcent']) ? $PLANET[$resource[$ProdID].'_porcent'] : 0;

                        /* v7.12 — mismo fix del motor (v2.4.7): un porcentaje vacio o
                         * menor que 1 nunca es legitimo, se muestra 100% (10). Asi las
                         * filas nuevas (minas a nivel 0) salen con el selector en
                         * 100%, como en la vista de referencia. */
                        if (empty($prodLevelPercent) || (int)$prodLevelPercent < 1) {
                                $prodLevelPercent = 10;
                        }

                        $productionList[$ProdID]        = array(
                                'production'    => array(901 => 0, 902 => 0, 903 => 0, 911 => 0),
                                'elementLevel'  => $elementLevel,
                                'prodLevel'             => $prodLevelPercent,
                        );

                        /* Data for eval */
                        $BuildLevel                     = $elementLevel;
                        $BuildLevelFactor       = $prodLevelPercent;

                        foreach($ressIDs as $ID)
                        {
                                if(!isset($ProdGrid[$ProdID]['production'][$ID]))
                                        continue;

                                $Production     = eval(ResourceUpdate::getProd($ProdGrid[$ProdID]['production'][$ID]));

                                if(in_array($ID, $reslist['resstype'][2]))
                                {
                                        $Production     *= $config->energySpeed;
                                }
                                else
                                {
                                        $Production     *= $prodLevel * $config->resource_multiplier;
                                }
                                
                                $productionList[$ProdID]['production'][$ID]     = $Production;
                                
                                if(!isset($temp[$ID])) {
                                        $temp[$ID] = array('plus' => 0, 'minus' => 0);
                                }

                                if($Production > 0) {
                                        if(!isset($resource[$ID]) || !isset($PLANET[$resource[$ID]]) || $PLANET[$resource[$ID]] == 0) continue;
                                        
                                        $temp[$ID]['plus']      += $Production;
                                } else {
                                        $temp[$ID]['minus']     += $Production;
                                }
                        }
                }
                                
                $resource901 = isset($resource[901]) ? $resource[901] : '';
                $resource902 = isset($resource[902]) ? $resource[902] : '';
                $resource903 = isset($resource[903]) ? $resource[903] : '';
                $resource911 = isset($resource[911]) ? $resource[911] : '';
                // v2.4.14 — Recursos nuevos y sus procesados
                $resource932 = isset($resource[932]) ? $resource[932] : 'norium';
                $resource933 = isset($resource[933]) ? $resource[933] : 'germanium';
                $resource134 = isset($resource[134]) && isset($USER[$resource[134]]) ? $USER[$resource[134]] : 0;
                $resource135 = isset($resource[135]) && isset($USER[$resource[135]]) ? $USER[$resource[135]] : 0;

                $storage        = array(
                        901 => isset($PLANET[$resource901.'_max']) ? shortly_number($PLANET[$resource901.'_max']) : '0',
                        902 => isset($PLANET[$resource902.'_max']) ? shortly_number($PLANET[$resource902.'_max']) : '0',
                        903 => isset($PLANET[$resource903.'_max']) ? shortly_number($PLANET[$resource903.'_max']) : '0',
                        // v2.4.14 — Almacenes de Norio y Germanio
                        932 => isset($PLANET[$resource932.'_max']) ? shortly_number($PLANET[$resource932.'_max']) : '0',
                        933 => isset($PLANET[$resource933.'_max']) ? shortly_number($PLANET[$resource933.'_max']) : '0',
                );
                
                $basicProduction        = array(
                        901 => $basicIncome[901] * $config->resource_multiplier,
                        902 => $basicIncome[902] * $config->resource_multiplier,
                        903     => $basicIncome[903] * $config->resource_multiplier,
                        911     => $basicIncome[911] * $config->energySpeed,
                        // v2.4.14 — Norio y Germanio no tienen producción básica
                        932     => 0,
                        933     => 0,
                );
                
                $totalProduction        = array(
                        901 => (isset($PLANET[$resource901.'_perhour']) ? $PLANET[$resource901.'_perhour'] : 0) + $basicProduction[901],
                        902 => (isset($PLANET[$resource902.'_perhour']) ? $PLANET[$resource902.'_perhour'] : 0) + $basicProduction[902],
                        903     => (isset($PLANET[$resource903.'_perhour']) ? $PLANET[$resource903.'_perhour'] : 0) + $basicProduction[903],
                        911     => (isset($PLANET[$resource911]) ? $PLANET[$resource911] : 0) + $basicProduction[911] + (isset($PLANET[$resource911.'_used']) ? $PLANET[$resource911.'_used'] : 0),
                        // v2.4.14 — Totales de Norio y Germanio (producción/hora real del motor)
                        932     => (isset($PLANET[$resource932.'_perhour']) ? $PLANET[$resource932.'_perhour'] : 0) + $basicProduction[932],
                        933     => (isset($PLANET[$resource933.'_perhour']) ? $PLANET[$resource933.'_perhour'] : 0) + $basicProduction[933],
                );
                
                $factorResource = isset($USER['factor']['Resource']) ? $USER['factor']['Resource'] : 0;
                $factorEnergy = isset($USER['factor']['Energy']) ? $USER['factor']['Energy'] : 0;

                $resource131 = isset($resource[131]) && isset($USER[$resource[131]]) ? $USER[$resource[131]] : 0;
                $resource132 = isset($resource[132]) && isset($USER[$resource[132]]) ? $USER[$resource[132]] : 0;
                $resource133 = isset($resource[133]) && isset($USER[$resource[133]]) ? $USER[$resource[133]] : 0;

                $bonusProduction        = array(
                        901 => (isset($temp[901]['plus']) ? $temp[901]['plus'] : 0) * ($factorResource + 0.02 * $resource131),
                        902 => (isset($temp[902]['plus']) ? $temp[902]['plus'] : 0) * ($factorResource + 0.02 * $resource132),
                        903     => (isset($temp[903]['plus']) ? $temp[903]['plus'] : 0) * ($factorResource + 0.02 * $resource133),
                        911     => (isset($temp[911]['plus']) ? $temp[911]['plus'] : 0) * $factorEnergy,
                        // v2.4.14 — Bonus con las tecnologías de procesado 134/135
                        932     => (isset($temp[932]['plus']) ? $temp[932]['plus'] : 0) * ($factorResource + 0.02 * $resource134),
                        933     => (isset($temp[933]['plus']) ? $temp[933]['plus'] : 0) * ($factorResource + 0.02 * $resource135),
                );
                
                $dailyProduction        = array(
                        901 => $totalProduction[901] * 24,
                        902 => $totalProduction[902] * 24,
                        903     => $totalProduction[903] * 24,
                        911     => $totalProduction[911],
                        // v2.4.14
                        932     => $totalProduction[932] * 24,
                        933     => $totalProduction[933] * 24,
                );
                
                $weeklyProduction       = array(
                        901 => $totalProduction[901] * 168,
                        902 => $totalProduction[902] * 168,
                        903     => $totalProduction[903] * 168,
                        911     => $totalProduction[911],
                        // v2.4.14
                        932     => $totalProduction[932] * 168,
                        933     => $totalProduction[933] * 168,
                );
                        
                $prodSelector   = array();

                foreach(range(10, 0) as $percent) {
                        $prodSelector[$percent] = ($percent * 10).'%';
                }

                // ═══════════════════════════════════════════════════════════
                // v4.0 — Datos para la interfaz nueva "Mi planeta"
                //   (Balance Energético, Capacidad de Almacenes, recurso
                //    principal por instalación y Oficiales)
                // ═══════════════════════════════════════════════════════════

                // Almacenes: cantidad actual y % de llenado (Metal, Cristal, Deuterio, Norio, Germanio)
                $currentStorage = array(
                        901     => isset($PLANET[$resource901]) ? (float) $PLANET[$resource901] : 0,
                        902     => isset($PLANET[$resource902]) ? (float) $PLANET[$resource902] : 0,
                        903     => isset($PLANET[$resource903]) ? (float) $PLANET[$resource903] : 0,
                        // v2.7 — Norio y Germanio en la capacidad de almacenes
                        932     => ($resource932 !== '' && isset($PLANET[$resource932])) ? (float) $PLANET[$resource932] : 0,
                        933     => ($resource933 !== '' && isset($PLANET[$resource933])) ? (float) $PLANET[$resource933] : 0,
                );
                $storageMax     = array(
                        901     => isset($PLANET[$resource901.'_max']) ? (float) $PLANET[$resource901.'_max'] : 0,
                        902     => isset($PLANET[$resource902.'_max']) ? (float) $PLANET[$resource902.'_max'] : 0,
                        903     => isset($PLANET[$resource903.'_max']) ? (float) $PLANET[$resource903.'_max'] : 0,
                        932     => ($resource932 !== '' && isset($PLANET[$resource932.'_max'])) ? (float) $PLANET[$resource932.'_max'] : 0,
                        933     => ($resource933 !== '' && isset($PLANET[$resource933.'_max'])) ? (float) $PLANET[$resource933.'_max'] : 0,
                );
                $storagePercent = array();
                foreach(array(901, 902, 903, 932, 933) as $storageResID)
                {
                        $storagePercent[$storageResID]  = $storageMax[$storageResID] > 0
                                ? min(100, (int) round($currentStorage[$storageResID] / $storageMax[$storageResID] * 100))
                                : 0;
                }

                // Balance Energético: producción total, consumo y energía disponible
                $energyProduction       = (isset($PLANET[$resource911]) ? (float) $PLANET[$resource911] : 0) + $basicProduction[911];
                $energyConsumption      = abs(isset($PLANET[$resource911.'_used']) ? (float) $PLANET[$resource911.'_used'] : 0);
                $energyAvailable        = $energyProduction - $energyConsumption;

                // Recurso principal que produce cada instalación (columnas Hora/Día/Semana).
                // Los productores de energía pura (Planta Solar, Reactor, Satélite) no
                // acumulan recurso: en la tabla se muestran guiones, como en el diseño.
                $elementMainProduction  = array();
                foreach($productionList as $mainProdID => $mainProdRow)
                {
                        $mainResID              = 0;
                        $mainResValue   = 0;
                        foreach(array(901, 902, 903, 932, 933) as $possibleResID)
                        {
                                if(isset($mainProdRow['production'][$possibleResID]) && $mainProdRow['production'][$possibleResID] > $mainResValue)
                                {
                                        $mainResValue   = $mainProdRow['production'][$possibleResID];
                                        $mainResID              = $possibleResID;
                                }
                        }

                        if($mainResValue > 0)
                        {
                                $elementMainProduction[$mainProdID]     = array(
                                        'res'   => $mainResID,
                                        'hour'  => $mainResValue,
                                        'day'   => $mainResValue * 24,
                                        'week'  => $mainResValue * 168,
                                );
                        }
                        else
                        {
                                $elementMainProduction[$mainProdID]     = array(
                                        'res'   => 0,
                                        'hour'  => 0,
                                        'day'   => 0,
                                        'week'  => 0,
                                );
                        }
                }

                // Bonificaciones de Oficiales (nivel actual de cada oficial del jugador)
                $officerDescriptions    = array(
                        601     => 'Optimiza el uso y refinamiento de la materia prima de tu imperio',
                        602     => 'Veterano de guerra: apoya a tu flota con su estrategia en combate',
                        603     => 'Especialista en energía: aumenta la energía de todas tus colonias',
                        604     => 'Con su presencia inspira a los investigadores de tu imperio',
                );
                $officerList    = array();
                foreach($reslist['officier'] as $officerID)
                {
                        if(!isset($LNG['tech'][$officerID]))
                                continue;

                        $officerList[]  = array(
                                'id'    => $officerID,
                                'name'  => $LNG['tech'][$officerID],
                                'level' => isset($USER[$resource[$officerID]]) ? (int) $USER[$resource[$officerID]] : 0,
                                'desc'  => isset($officerDescriptions[$officerID]) ? $officerDescriptions[$officerID] : '',
                        );
                }

                $this->assign(array(
                        'header'                        => sprintf($LNG['rs_production_on_planet'], $PLANET['name']),
                        // v7.10 — nombre y coordenadas del planeta para el subtítulo de "Producción por Instalación"
                        'planetInfo'            => $PLANET['name'].' ('.$PLANET['galaxy'].':'.$PLANET['system'].':'.$PLANET['planet'].')',
                        'prodSelector'          => $prodSelector,
                        'productionList'        => $productionList,
                        'basicProduction'       => $basicProduction,
                        'totalProduction'       => $totalProduction,
                        'bonusProduction'       => $bonusProduction,
                        'dailyProduction'       => $dailyProduction,
                        'weeklyProduction'      => $weeklyProduction,
                        'storage'                       => $storage,
                        // v4.0 — Interfaz nueva
                        'currentStorage'                        => $currentStorage,
                        'storageMax'                            => $storageMax,
                        'storagePercent'                        => $storagePercent,
                        'energyProduction'                      => $energyProduction,
                        'energyConsumption'                     => $energyConsumption,
                        'energyAvailable'                       => $energyAvailable,
                        'elementMainProduction'         => $elementMainProduction,
                        'officerList'                           => $officerList,
                ));
                
                $this->display('page.resources.default.tpl');
        }
}