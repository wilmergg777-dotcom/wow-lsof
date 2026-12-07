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


class ShowTechtreePage extends AbstractGamePage
{
    public static $requireModule = MODULE_TECHTREE;

    function __construct()
    {
        parent::__construct();
    }

    function show()
    {
        global $resource, $requeriments, $reslist, $LNG, $USER, $PLANET;

        // ═══════════════════════════════════════════════════════════════
        // ASTROIO v6.2 — Árbol tecnológico agrupado por categorías
        // (idéntico a la foto de /game/requirements):
        //   Edificios     → Recursos / Almacenamiento / Instalaciones /
        //                   Construcciones Lunares
        //   Investigación → Básico / Propulsión / Combate / Avanzada
        //   Flota         → Flota Civil / Flota de Combate
        //   Defensa       → Sistemas de defensa / Misiles
        // Recursos incluye la Mina de Norio (7) y la Mina de Germanio (17);
        // Almacenamiento incluye el Almacén de Norio (25) y el de
        // Germanio (26). Cualquier ID que no esté en los mapas cae en la
        // sección de reserva de su pestaña (no se pierde nada nuevo).
        // ═══════════════════════════════════════════════════════════════
        $tabSections = array(
            'build' => array(
                'Recursos'               => array(1, 2, 3, 4, 7, 12, 17),
                'Almacenamiento'         => array(22, 23, 24, 25, 26),
                'Instalaciones'          => array(),
                'Construcciones Lunares' => array(41, 42, 43),
            ),
            'tech' => array(
                'Básico'     => array(113, 120, 121, 114, 122, 131, 132, 133),
                'Propulsión' => array(115, 117, 118),
                'Combate'    => array(109, 110, 111),
                'Avanzada'   => array(),
            ),
            'fleet' => array(
                'Flota Civil'      => array(202, 203, 208, 209, 212, 217, 219, 220, 227),
                'Flota de Combate' => array(),
            ),
            'defense' => array(
                'Sistemas de defensa' => array(),
                'Misiles'             => array(),
            ),
        );

        $tabFallbacks = array(
            'build'   => 'Instalaciones',
            'tech'    => 'Avanzada',
            'fleet'   => 'Flota de Combate',
            'defense' => 'Sistemas de defensa',
        );

        $tabNames = array(
            'build'   => 'Edificios',
            'tech'    => 'Investigación',
            'fleet'   => 'Flota',
            'defense' => 'Defensa',
        );

        $reslists = array(
            'build'   => isset($reslist['build']) ? $reslist['build'] : array(),
            'tech'    => isset($reslist['tech']) ? $reslist['tech'] : array(),
            'fleet'   => isset($reslist['fleet']) ? $reslist['fleet'] : array(),
            'defense' => array_merge(
                isset($reslist['defense']) ? $reslist['defense'] : array(),
                isset($reslist['missile']) ? $reslist['missile'] : array()
            ),
        );

        // Preparar los cubos por pestaña/sección (conservando el orden definido)
        $buckets = array();
        foreach ($tabSections as $tabKey => $sections) {
            $buckets[$tabKey] = array();
            foreach ($sections as $name => $ids) {
                $buckets[$tabKey][$name] = array();
            }
        }

        foreach ($reslists as $tabKey => $ids) {
            foreach ($ids as $elementId) {
                // Saltar pseudo-categorías (0, 40, 100, 200, 400, 500, 600...)
                if (!isset($resource[$elementId])) {
                    continue;
                }
                if ($tabKey == 'defense' && $elementId >= 500) {
                    $sectionName = 'Misiles';
                } else {
                    $sectionName = $tabFallbacks[$tabKey];
                    foreach ($tabSections[$tabKey] as $name => $memberIds) {
                        if (in_array($elementId, $memberIds)) {
                            $sectionName = $name;
                            break;
                        }
                    }
                }
                $buckets[$tabKey][$sectionName][] = $elementId;
            }
        }

        // Ficha por elemento: nombre + requisitos con su estado (✗/✓)
        $buildItem = function ($elementId) use ($resource, $requeriments, $LNG, $USER, $PLANET) {
            $reqs  = array();
            $any   = false;
            $locked = false;
            if (isset($requeriments[$elementId])) {
                foreach ($requeriments[$elementId] as $requireID => $redCount) {
                    if (isset($PLANET[$resource[$requireID]])) {
                        $own = (int) $PLANET[$resource[$requireID]];
                    } elseif (isset($USER[$resource[$requireID]])) {
                        $own = (int) $USER[$resource[$requireID]];
                    } else {
                        $own = 0;
                    }
                    $met = ($own >= $redCount);
                    $any  = true;
                    if (!$met) {
                        $locked = true;
                    }
                    $reqs[] = array(
                        'name'  => isset($LNG['tech'][$requireID]) ? $LNG['tech'][$requireID] : $requireID,
                        'own'   => min($redCount, $own),
                        'count' => $redCount,
                        'met'   => $met,
                    );
                }
            }
            $status = $any ? ($locked ? 'locked' : 'ok') : 'free';
            return array(
                'id'     => $elementId,
                'name'   => isset($LNG['tech'][$elementId]) ? $LNG['tech'][$elementId] : $elementId,
                'reqs'   => $reqs,
                'status' => $status,
            );
        };

        $techGroups = array();
        foreach ($buckets as $tabKey => $sections) {
            $secOut = array();
            foreach ($sections as $name => $ids) {
                if (empty($ids)) {
                    continue;
                }
                $items = array();
                foreach ($ids as $id) {
                    $items[] = $buildItem($id);
                }
                $secOut[] = array('name' => $name, 'items' => $items);
            }
            if (empty($secOut)) {
                continue;
            }
            $techGroups[$tabKey] = array(
                'name'     => $tabNames[$tabKey],
                'sections' => $secOut,
            );
        }

        $this->assign(array(
            'TechGroups' => $techGroups,
        ));

        $this->display('page.techTree.default.tpl');
    }
}
