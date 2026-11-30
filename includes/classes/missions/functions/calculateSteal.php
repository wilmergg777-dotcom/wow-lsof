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

function calculateSteal($attackFleets, $defenderPlanet, $simulate = false)
{       
        // See: http://www.owiki.de/Beute
        global $pricelist, $resource;
        
        $firstResource  = 901;
        $secondResource = 902;
        $thirdResource  = 903;
        
        $SortFleets     = array();
        $capacity       = 0;
        
        $stealResource  = array(
                $firstResource => 0,
                $secondResource => 0,
                $thirdResource => 0
        );
        
        // ============================================
        // ASTROIO v2.4.12 — Saqueo de los recursos nuevos:
        // norium (932) y germanium (933). Siempre devolvemos las claves
        // 932/933 (a 0 si el planeta no tiene) para que el informe de
        // batalla y el simulador muestren el botin completo.
        // La capacidad restante se reparte primero en metal/cristal/deuterio
        // (pasos 1-5 originales) y el resto va a norio y germanio.
        // ============================================
        $fourthResource = 932;  // Norium
        $fifthResource  = 933;  // Germanium
        
        $stealResource[$fourthResource] = 0;
        $stealResource[$fifthResource]  = 0;
        
        foreach($attackFleets as $FleetID => $Attacker)
        {
                $SortFleets[$FleetID]           = 0;
                
                foreach($Attacker['unit'] as $Element => $amount)       
                {
                        $SortFleets[$FleetID]           += $pricelist[$Element]['capacity'] * $amount;
                }
                
                $SortFleets[$FleetID]   *= (1 + $Attacker['player']['factor']['ShipStorage']);
                
                $SortFleets[$FleetID]   -= $Attacker['fleetDetail']['fleet_resource_metal'];
                $SortFleets[$FleetID]   -= $Attacker['fleetDetail']['fleet_resource_crystal'];
                $SortFleets[$FleetID]   -= $Attacker['fleetDetail']['fleet_resource_deuterium'];
                
                // ASTROIO v2.4.12 — La carga que la flota ya lleva de norio/germanio
                // tambien ocupa espacio (si la migracion 17 esta aplicada)
                if (isset($Attacker['fleetDetail']['fleet_resource_norium'])) {
                        $SortFleets[$FleetID]   -= $Attacker['fleetDetail']['fleet_resource_norium'];
                }
                if (isset($Attacker['fleetDetail']['fleet_resource_germanium'])) {
                        $SortFleets[$FleetID]   -= $Attacker['fleetDetail']['fleet_resource_germanium'];
                }
                
                $capacity                               += $SortFleets[$FleetID];
        }
        
        $AllCapacity            = $capacity;
        if($AllCapacity <= 0)
        {
                return $stealResource;
        }
        
        // Step 1
        $stealResource[$firstResource]          = min($capacity / 3, $defenderPlanet[$resource[$firstResource]] / 2);
        $capacity       -= $stealResource[$firstResource];
         
        // Step 2
        $stealResource[$secondResource]         = min($capacity / 2, $defenderPlanet[$resource[$secondResource]] / 2);
        $capacity       -= $stealResource[$secondResource];
         
        // ============================================
        // Step 3 (ASTROIO v2.4.12) — Deuterio + recursos nuevos reparten
        // la capacidad restante en partes IGUALES. Si el planeta no tiene
        // norio/germanio, este paso es IDENTICO al original (el deuterio
        // se queda toda la capacidad restante).
        // ============================================
        $pendientes     = array();
        if ($defenderPlanet[$resource[$thirdResource]] > 0) {
                $pendientes[]   = $thirdResource;
        }
        if (isset($defenderPlanet['norium']) && $defenderPlanet['norium'] > 0) {
                $pendientes[]   = $fourthResource;
        }
        if (isset($defenderPlanet['germanium']) && $defenderPlanet['germanium'] > 0) {
                $pendientes[]   = $fifthResource;
        }
        
        if (!empty($pendientes)) {
                $cada   = $capacity / count($pendientes);
                foreach ($pendientes as $resId) {
                        if ($resId == $fourthResource) {
                                $stock  = $defenderPlanet['norium'];
                        } elseif ($resId == $fifthResource) {
                                $stock  = $defenderPlanet['germanium'];
                        } else {
                                $stock  = $defenderPlanet[$resource[$thirdResource]];
                        }
                        
                        $stealResource[$resId]  = min($cada, $stock / 2);
                        $capacity       -= $stealResource[$resId];
                }
        }
                 
        // Step 4
        $oldMetalBooty                                          = $stealResource[$firstResource];
        $stealResource[$firstResource]          += min($capacity / 2, $defenderPlanet[$resource[$firstResource]] / 2 - $stealResource[$firstResource]);
        $capacity       -= $stealResource[$firstResource] - $oldMetalBooty;
                 
        // Step 5
        $stealResource[$secondResource]         += min($capacity, $defenderPlanet[$resource[$secondResource]] / 2 - $stealResource[$secondResource]);
        $capacity       -= min($capacity, $defenderPlanet[$resource[$secondResource]] / 2 - $stealResource[$secondResource]);
                 
        // ============================================
        // ASTROIO v2.4.12 — Steps 6 y 7: el botin que sobra (porque el
        // metal/cristal del defensor se acabaron) tambien va a norio y
        // germanio. Se roba como maximo la mitad de lo que hay.
        // ============================================
        if (isset($defenderPlanet['norium']) && $defenderPlanet['norium'] > 0 && $capacity > 0) {
                $oldNorium      = $stealResource[$fourthResource];
                $stealResource[$fourthResource]         += min($capacity, $defenderPlanet['norium'] / 2 - $oldNorium);
                $capacity       -= $stealResource[$fourthResource] - $oldNorium;
        }
        
        if (isset($defenderPlanet['germanium']) && $defenderPlanet['germanium'] > 0 && $capacity > 0) {
                $oldGermanium   = $stealResource[$fifthResource];
                $stealResource[$fifthResource]          += min($capacity, $defenderPlanet['germanium'] / 2 - $oldGermanium);
                $capacity       -= $stealResource[$fifthResource] - $oldGermanium;
        }
                        
        if($simulate)
        {
                return $stealResource;
        }
        
        $db     = Database::get();
        
        // ASTROIO v2.4.12 — Guardar el botin de norio/germanio en cada flota
        // solo si las columnas de la migracion 17 existen
        $newResCols     = class_exists('FleetFunctions') && FleetFunctions::hasNewResCols();

        foreach($SortFleets as $FleetID => $Capacity)
        {
                $slotFactor     = $Capacity / $AllCapacity;
                
                if ($newResCols) {
                        $sql    = "UPDATE %%FLEETS%% SET
                `fleet_resource_metal` = `fleet_resource_metal` + '".($stealResource[$firstResource] * $slotFactor)."',
                `fleet_resource_crystal` = `fleet_resource_crystal` + '".($stealResource[$secondResource] * $slotFactor)."',
                `fleet_resource_deuterium` = `fleet_resource_deuterium` + '".($stealResource[$thirdResource] * $slotFactor)."',
                `fleet_resource_norium` = `fleet_resource_norium` + '".(float)($stealResource[$fourthResource] * $slotFactor)."',
                `fleet_resource_germanium` = `fleet_resource_germanium` + '".(float)($stealResource[$fifthResource] * $slotFactor)."'
                WHERE fleet_id = :fleetId;";
                } else {
                        $sql    = "UPDATE %%FLEETS%% SET
                `fleet_resource_metal` = `fleet_resource_metal` + '".($stealResource[$firstResource] * $slotFactor)."',
                `fleet_resource_crystal` = `fleet_resource_crystal` + '".($stealResource[$secondResource] * $slotFactor)."',
                `fleet_resource_deuterium` = `fleet_resource_deuterium` + '".($stealResource[$thirdResource] * $slotFactor)."'
                WHERE fleet_id = :fleetId;";
                }

                $db->update($sql, array(
                        ':fleetId'      => $FleetID,
                ));
        }
        
        return $stealResource;
}
        