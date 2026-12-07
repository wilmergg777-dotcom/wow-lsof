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
class MissionCaseTransport extends MissionFunctions implements Mission
{               
        function __construct($Fleet)
        {
                $this->_fleet   = $Fleet;
        }
        
        function TargetEvent()
        {
                // ═══════════════════════════════════════════════════════════════
                // ASTROIO v2.4.14 — FIX NAVES HUÉRFANAS EN TRANSPORTES
                //
                // El bug: los mensajes de "tu flota ha llegado" se enviaban
                // ANTES de descargar la carga. Si la descarga fallaba, el
                // jugador recibía el mensaje de llegada (una y otra vez),
                // los recursos seguían en la flota y las naves nunca
                // regresaban (naves huérfanas).
                //
                // La solución (3 pasos):
                //   1. Reclamar la entrega de forma EXCLUSIVA: solo el primer
                //      proceso que pasa fleet_mess de 0 a 1 descarga la carga.
                //      Si otro proceso (web/cron) ya la entregó, se sale.
                //      Esto elimina las dobles entregas y los mensajes repetidos.
                //   2. DESCARGAR la carga en el planeta de destino.
                //   3. Marcar el regreso y solo AL FINAL enviar los mensajes,
                //      con las cantidades reales. Si algo falla antes, no hay
                //      mensaje falso y el auto-rescate devuelve las naves a
                //      casa con la carga a bordo.
                // ═══════════════════════════════════════════════════════════════
                $sql = 'SELECT name FROM %%PLANETS%% WHERE `id` = :planetId;';

                $startPlanetName        = Database::get()->selectSingle($sql, array(
                        ':planetId'     => $this->_fleet['fleet_start_id']
                ), 'name');

                $targetPlanetName       = Database::get()->selectSingle($sql, array(
                        ':planetId'     => $this->_fleet['fleet_end_id']
                ), 'name');

                $LNG                    = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);

                // Cantidades REALES que lleva la flota (capturadas antes de descargar)
                $amountMetal            = $this->_fleet['fleet_resource_metal'];
                $amountCrystal          = $this->_fleet['fleet_resource_crystal'];
                $amountDeuterium        = $this->_fleet['fleet_resource_deuterium'];

                // ═══════════════════════════════════════════════════════════════
                // AstroIO v2.4.31 — FIX: informar también germanio/norio entregados.
                // (la descarga ya los guardaba desde v2.4.12; solo faltaba en el mensaje)
                // ═══════════════════════════════════════════════════════════════
                $amountNorium           = isset($this->_fleet['fleet_resource_norium']) ? (float)$this->_fleet['fleet_resource_norium'] : 0;
                $amountGermanium        = isset($this->_fleet['fleet_resource_germanium']) ? (float)$this->_fleet['fleet_resource_germanium'] : 0;

                // ── PASO 1: reclamo exclusivo (evita dobles entregas) ──
                $claimed        = Database::get()->update(
                        'UPDATE %%FLEETS%% SET `fleet_mess` = '.FLEET_RETURN.' WHERE `fleet_id` = :fleetId AND `fleet_mess` = '.FLEET_OUTWARD.';',
                        array(':fleetId' => $this->_fleet['fleet_id'])
                );

                if ($claimed == 0) {
                        // Otro proceso ya entregó esta flota: no descargar dos veces
                        // ni repetir los mensajes de llegada.
                        return;
                }

                // ── PASO 2: descargar la carga en el planeta de destino ──
                $this->StoreGoodsToPlanet();

                // ── PASO 3: marcar el regreso a casa y guardar ──
                $this->setState(FLEET_RETURN);
                $this->SaveFleet();

                // ── Mensajes de llegada, ahora SÍ con la carga entregada ──
                $Message                = sprintf($LNG['sys_tran_mess_owner'],
                        $targetPlanetName, GetTargetAddressLink($this->_fleet, ''),
                        pretty_number($amountMetal), $LNG['tech'][901],
                        pretty_number($amountCrystal), $LNG['tech'][902],
                        pretty_number($amountDeuterium), $LNG['tech'][903]
                );

                // AstroIO v2.4.31 — línea extra con germanio/norio si la flota lleva
                if ($amountNorium > 0 || $amountGermanium > 0) {
                        $Message        .= '<br>' . sprintf('%s: %s &middot; %s: %s',
                                $LNG['tech'][932], pretty_number($amountNorium),
                                $LNG['tech'][933], pretty_number($amountGermanium));
                }

                PlayerUtil::sendMessage($this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 5,
                        $LNG['sys_mess_transport'], $Message, $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']);

                if ($this->_fleet['fleet_target_owner'] != $this->_fleet['fleet_owner'])
                {
                        $LNG                    = $this->getLanguage(NULL, $this->_fleet['fleet_target_owner']);
                        $Message        = sprintf($LNG['sys_tran_mess_user'],
                                $startPlanetName, GetStartAddressLink($this->_fleet, ''),
                                $targetPlanetName, GetTargetAddressLink($this->_fleet, ''),
                                pretty_number($amountMetal), $LNG['tech'][901],
                                pretty_number($amountCrystal), $LNG['tech'][902],
                                pretty_number($amountDeuterium), $LNG['tech'][903]
                        );

                        // AstroIO v2.4.31 — línea extra con germanio/norio para el destinatario
                        if ($amountNorium > 0 || $amountGermanium > 0) {
                                $Message        .= '<br>' . sprintf('%s: %s &middot; %s: %s',
                                        $LNG['tech'][932], pretty_number($amountNorium),
                                        $LNG['tech'][933], pretty_number($amountGermanium));
                        }

                        PlayerUtil::sendMessage($this->_fleet['fleet_target_owner'], 0, $LNG['sys_mess_tower'], 5,
                                $LNG['sys_mess_transport'], $Message, $this->_fleet['fleet_start_time'], NULL, 1, $this->_fleet['fleet_universe']);
                }
        }
        
        function EndStayEvent()
        {
                return;
        }
        
        function ReturnEvent()
        {
                $LNG            = $this->getLanguage(NULL, $this->_fleet['fleet_owner']);
                $sql            = 'SELECT name FROM %%PLANETS%% WHERE id = :planetId;';
                $planetName     = Database::get()->selectSingle($sql, array(
                        ':planetId'     => $this->_fleet['fleet_start_id'],
                ), 'name');

                $Message        = sprintf($LNG['sys_tran_mess_back'], $planetName, GetStartAddressLink($this->_fleet, ''));

                PlayerUtil::sendMessage($this->_fleet['fleet_owner'], 0, $LNG['sys_mess_tower'], 4, $LNG['sys_mess_fleetback'],
                        $Message, $this->_fleet['fleet_end_time'], NULL, 1, $this->_fleet['fleet_universe']);

                $this->RestoreFleet();
        }
}