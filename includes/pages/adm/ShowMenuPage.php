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

function ShowMenuPage()
{
        global $USER, $LNG;
        $template       = new template();

        /* v2.5.1 — Contador del botón único "🛠️ Centro de Soporte":
           tickets abiertos + bugs pendientes + sugerencias en revisión.
           Si las tablas de bugs/sugerencias aún no existen (SQL sin ejecutar),
           no rompe el menú: cuenta solo los tickets. */
        $soportePendientes = (int)$GLOBALS['DATABASE']->getFirstCell("SELECT COUNT(*) FROM ".TICKETS." WHERE universe = ".Universe::getEmulated()." AND status = 0;");

        try {
                $prefix         = defined('DB_PREFIX') ? DB_PREFIX : 'uni1_';
                $bugsPend       = (int)$GLOBALS['DATABASE']->getFirstCell("SELECT COUNT(*) FROM ".$prefix."bug_reports WHERE estado = 'pendiente' AND eliminada = 0;");
                $sugerPend      = (int)$GLOBALS['DATABASE']->getFirstCell("SELECT COUNT(*) FROM ".$prefix."sugerencias WHERE estado = 'pendiente' AND eliminada = 0;");
                $soportePendientes += $bugsPend + $sugerPend;
        } catch (Exception $e) {
                /* Tablas de bugs/sugerencias aún no creadas: se ignora */
        }

        $template->assign_vars(array(
                'supportticks'          => $GLOBALS['DATABASE']->getFirstCell("SELECT COUNT(*) FROM ".TICKETS." WHERE universe = ".Universe::getEmulated()." AND status = 0;"),
                'soportePendientes'     => $soportePendientes,
        ));

        $template->show('ShowMenuPage.tpl');
}
