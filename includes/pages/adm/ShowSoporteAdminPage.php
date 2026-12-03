<?php
/**
 * ShowSoporteAdminPage — PANEL DE SOPORTE UNIFICADO (ADMIN)
 * AstroIO v2.4.30 — Centro de Soporte Unificado
 *
 * URL: admin.php?page=soporteadmin
 *
 * UN SOLO panel que gestiona JUNTOS los 3 sistemas de soporte:
 *   🛠️ Tickets     → gestión real: admin.php?page=support          (2Moons)
 *   🐛 Bugs        → gestión real: admin.php?page=bugreportadmin   (BugReportHelper)
 *   💡 Sugerencias → gestión real: admin.php?page=sugerenciaadmin  (SugerenciasHelper)
 *
 * Cada pestaña carga su gestión REAL dentro de un iframe (carga perezosa:
 * solo se abre la primera vez que se visita la pestaña). Así las acciones
 * probadas (responder/cerrar ticket, aceptar/solucionar bug, aceptar/
 * rechazar/implementar sugerencia, logs, notificaciones a jugadores)
 * quedan EXACTAMENTE iguales — cero riesgo de romper la lógica.
 *
 * Los 3 botones viejos del menú admin (support / bugreportadmin /
 * sugerenciaadmin) se ELIMINAN del menú y se reemplazan por este único
 * panel. Las URLs viejas siguen funcionando como alias (admin.php), para
 * no romper enlaces guardados.
 */

if (!defined('MODE')) die('Hacking attempt');

function ShowSoporteAdmin()
{
    global $USER, $LNG;

    $template = new Template();

    /* ---------- Pestaña activa ---------- */
    $tab = isset($_GET['tab']) ? $_GET['tab'] : 'tickets';
    if (!in_array($tab, array('tickets', 'bugs', 'sugerencias'))) {
        $tab = 'tickets';
    }

    $db = $GLOBALS['DATABASE'];

    /* ============================================================
     * CONTADORES GLOBALES (badges de las pestañas)
     * ============================================================ */

    /* 🛠️ Tickets (tablas stock 2Moons: siempre existen) */
    $ticketsNuevos  = (int)$db->getFirstCell(
        "SELECT COUNT(*) FROM " . TICKETS . " WHERE universe = " . Universe::getEmulated() . " AND status = 0;"
    );
    $ticketsActivos = (int)$db->getFirstCell(
        "SELECT COUNT(*) FROM " . TICKETS . " WHERE universe = " . Universe::getEmulated() . " AND status != 2;"
    );

    /* 🐛 Bugs y 💡 Sugerencias (tablas AstroIO):
     * con try/catch por si el SQL de instalación aún no se ejecutó —
     * el panel NUNCA debe romper el menú admin. */
    $prefix         = defined('DB_PREFIX') ? DB_PREFIX : (defined('PREFIX') ? PREFIX : 'uni1_');
    $bugsPendientes = 0;
    $bugsActivos    = 0;
    try {
        $bugsPendientes = (int)$db->getFirstCell(
            "SELECT COUNT(*) FROM " . $prefix . "bug_reports WHERE estado = 'pendiente' AND eliminada = 0;"
        );
        $bugsActivos    = (int)$db->getFirstCell(
            "SELECT COUNT(*) FROM " . $prefix . "bug_reports WHERE estado IN ('pendiente', 'aceptado') AND eliminada = 0;"
        );
    } catch (Throwable $e) {
        $bugsPendientes = 0;
        $bugsActivos    = 0;
    }

    $sugerPendientes = 0;
    $sugerActivas    = 0;
    try {
        $sugerPendientes = (int)$db->getFirstCell(
            "SELECT COUNT(*) FROM " . $prefix . "sugerencias WHERE estado = 'pendiente' AND eliminada = 0;"
        );
        $sugerActivas    = (int)$db->getFirstCell(
            "SELECT COUNT(*) FROM " . $prefix . "sugerencias WHERE estado IN ('pendiente', 'aceptada') AND eliminada = 0;"
        );
    } catch (Throwable $e) {
        $sugerPendientes = 0;
        $sugerActivas    = 0;
    }

    $soportetotal = $ticketsNuevos + $bugsPendientes + $sugerPendientes;

    /* ---------- URLs reales de gestión (iframes) ---------- */
    $tabUrls = array(
        'tickets'     => 'admin.php?page=support',
        'bugs'        => 'admin.php?page=bugreportadmin',
        'sugerencias' => 'admin.php?page=sugerenciaadmin',
    );

    $template->assign_vars(array(
        'astrosupa_tab'             => $tab,
        'astrosupa_tab_urls'        => $tabUrls,
        'astrosupa_tickets_nuevos'  => $ticketsNuevos,
        'astrosupa_tickets_activos' => $ticketsActivos,
        'astrosupa_bugs_pendientes' => $bugsPendientes,
        'astrosupa_bugs_activos'    => $bugsActivos,
        'astrosupa_suger_pendientes'=> $sugerPendientes,
        'astrosupa_suger_activas'   => $sugerActivas,
        'astrosupa_total'           => $soportetotal,
        'astrosupa_admin'           => $USER['username'],
    ));

    $template->show('soporteAdminPage.tpl');
}
