<?php
/**
 * ShowSupportPage — CENTRO DE SOPORTE UNIFICADO (ADMIN) — v2.5.1
 * AstroIO
 *
 * URL: admin.php?page=support&tab=tickets|bugs|sugerencias
 *      (admin.php?page=support abre la pestaña Tickets como siempre)
 *
 * UN SOLO panel para gestionar los 3 sistemas juntos:
 *   🛠️ Tickets     → 2Moons (uni1_ticket / uni1_ticket_answer)
 *   🐛 Bugs        → BugReportHelper (uni1_bug_reports)
 *   💡 Sugerencias → SugerenciasHelper (uni1_sugerencias + comentarios)
 *
 * Enlaces antiguos que siguen vivos (admin.php):
 *   ?page=bugreportadmin  → redirige a ?page=support&tab=bugs
 *   ?page=sugerenciaadmin → redirige a ?page=support&tab=sugerencias
 * (los redirige el case de admin.php, aquí no llegan)
 *
 * Pestaña TICKETS (privados: solo creador + admin):
 *   mode=show (lista) | mode=view (hilo) | mode=send (POST responder/cerrar)
 *
 * Pestaña BUGS:
 *   mode=pendientes|aceptados|solucionados|historial (listas)
 *   mode=ver (detalle) | POST action=aceptar|cancelar|solucionar|borrar
 *
 * Pestaña SUGERENCIAS:
 *   mode=pendientes|aceptadas|implementadas|rechazadas (listas)
 *   mode=ver (detalle + comentarios) | POST aceptar|rechazar|implementar
 *   POST borrarComentario (moderación del foro)
 *
 * El botón del menú admin es UNO SOLO con el icono antiguo de soporte:
 *   🛠️ Centro de Soporte
 */

if (!allowedTo(str_replace(array(dirname(__FILE__), '\\', '/', '.php'), '', __FILE__))) throw new Exception("Permission error!");

require_once ROOT_PATH . 'includes/classes/BugReportHelper.class.php';
require_once ROOT_PATH . 'includes/classes/SugerenciasHelper.class.php';

class ShowSupportPage
{
    public $tplObj;

    function __construct()
    {
        $this->tplObj = new template();

        $tab = HTTP::_GP('tab', 'tickets');
        if (!in_array($tab, array('tickets', 'bugs', 'sugerencias'))) {
            $tab = 'tickets';
        }

        if ($tab === 'bugs') {
            $this->tabBugs();
        } elseif ($tab === 'sugerencias') {
            $this->tabSugerencias();
        } else {
            $this->tabTickets();
        }
    }

    /* Variables comunes de la plantilla (contador por pestaña, mensajes) */
    private function baseVars($tab, $mode, $msgSuccess = '', $msgError = '')
    {
        global $LNG;

        $db = Database::get();

        /* Contadores de la barra de pestañas */
        $ticketsAbiertos = (int)$db->selectSingle(
            "SELECT COUNT(*) AS c FROM %%TICKETS%% WHERE universe = :uni AND status = 0;",
            array(':uni' => Universe::getEmulated()), 'c'
        );
        $bugStats       = BugReportHelper::getStats();
        $sugerStats     = SugerenciasHelper::getStats();

        $this->tplObj->assign_vars(array(
            'tab'             => $tab,
            'mode'            => $mode,
            'msgSuccess'      => $msgSuccess,
            'msgError'        => $msgError,
            'countTickets'    => $ticketsAbiertos,
            'bugStats'        => $bugStats,
            'sugerStats'      => $sugerStats,
            'soporteURL'      => 'admin.php?page=support&tab='.$tab,
        ));
    }

    /* Mensajes por URL (tras los redirect de las acciones) */
    private function msgFromURL(&$msgSuccess, &$msgError)
    {
        if (!isset($_GET['msg'])) return;

        switch ($_GET['msg']) {
            /* Tickets */
            case 'ticketEnviado':      $msgSuccess = '✅ Respuesta enviada al jugador.'; break;
            case 'ticketEstado':       $msgSuccess = '✅ Estado del ticket actualizado.'; break;
            /* Bugs */
            case 'aceptado':           $msgSuccess = '✅ Reporte aceptado correctamente (ahora es público).'; break;
            case 'cancelado':          $msgSuccess = '✅ Reporte cancelado y eliminado.'; break;
            case 'solucionado':        $msgSuccess = '✅ Reporte marcado como solucionado.'; break;
            case 'borrado':            $msgSuccess = '✅ Reporte borrado del sistema.'; break;
            /* Sugerencias */
            case 'aceptada':           $msgSuccess = '✅ Sugerencia APROBADA: ya es pública y la comunidad puede comentarla.'; break;
            case 'rechazada':          $msgSuccess = '✅ Sugerencia rechazada.'; break;
            case 'implementada':       $msgSuccess = '✅ Sugerencia marcada como implementada.'; break;
            case 'comentarioBorrado':  $msgSuccess = '🗑 Comentario eliminado del foro.'; break;
            /* Errores genéricos */
            case 'error_estado':       $msgError = '❌ El elemento no está en el estado correcto.'; break;
            case 'error_motivo':       $msgError = '❌ El motivo es obligatorio (mínimo 5 caracteres).'; break;
            case 'error_no_encontrado':$msgError = '❌ No encontrado.'; break;
            case 'error_general':      $msgError = '❌ No se pudo completar la acción.'; break;
        }

        /* Errores de validación con texto real (flash de sesión) */
        if (isset($_SESSION['soporteadmin_error'])) {
            $msgError = $_SESSION['soporteadmin_error'];
            unset($_SESSION['soporteadmin_error']);
        }
    }

    /* ============================================================
     * 🛠️ PESTAÑA TICKETS — privados: creador + admin
     * ============================================================ */
    private function tabTickets()
    {
        global $USER, $LNG;

        $db  = Database::get();
        require('includes/classes/class.SupportTickets.php');
        $ticketObj = new SupportTickets;

        $mode       = HTTP::_GP('mode', 'show');
        $msgSuccess = '';
        $msgError   = '';
        $this->msgFromURL($msgSuccess, $msgError);

        /* ---------- POST: responder y/o cerrar-reabrir ---------- */
        if ($_SERVER['REQUEST_METHOD'] === 'POST' && $mode === 'send') {
            $ticketID = (int)HTTP::_GP('id', 0);
            $message  = HTTP::_GP('message', '', true);
            $change   = HTTP::_GP('change_status', 0);

            $ticketDetail = $db->selectSingle(
                "SELECT ownerID, subject, status FROM %%TICKETS%% WHERE ticketID = :id;",
                array(':id' => $ticketID)
            );

            if (!$ticketDetail) {
                HTTP::redirectTo('admin.php?page=support&tab=tickets&msg=error_no_encontrado');
            }

            $status = ($change ? ($ticketDetail['status'] <= 1 ? 2 : 1) : 1);

            if (!$change && empty($message)) {
                HTTP::redirectTo('admin.php?page=support&tab=tickets&mode=view&id='.$ticketID);
            }

            $subject = "RE: ".$ticketDetail['subject'];

            if ($change && $status == 1) {
                $ticketObj->createAnswer($ticketID, $USER['id'], $USER['username'], $subject, $LNG['ti_admin_open'], $status);
            }

            if (!empty($message)) {
                $ticketObj->createAnswer($ticketID, $USER['id'], $USER['username'], $subject, $message, $status);
            }

            if ($change && $status == 2) {
                $ticketObj->createAnswer($ticketID, $USER['id'], $USER['username'], $subject, $LNG['ti_admin_close'], $status);
            }

            $text = sprintf($LNG['sp_answer_message'], $ticketID);
            PlayerUtil::sendMessage($ticketDetail['ownerID'], $USER['id'], $USER['username'], 4,
                sprintf($LNG['sp_answer_message_title'], $ticketID), $text, TIMESTAMP, NULL, 1, Universe::getEmulated());

            HTTP::redirectTo('admin.php?page=support&tab=tickets&mode=view&id='.$ticketID.'&msg=ticketEnviado');
        }

        /* ---------- GET: ver hilo ---------- */
        if ($mode === 'view') {
            $ticketID = (int)HTTP::_GP('id', 0);

            require 'includes/classes/BBCode.class.php';

            $answerResult = $db->select(
                "SELECT a.*, t.categoryID, t.status FROM %%TICKETS_ANSWER%% a INNER JOIN %%TICKETS%% t USING(ticketID) WHERE a.ticketID = :id ORDER BY a.answerID;",
                array(':id' => $ticketID)
            );

            $answerList    = array();
            $ticket_status = 0;

            foreach ($answerResult as $answerRow) {
                if (empty($ticket_status)) {
                    $ticket_status = $answerRow['status'];
                }
                $answerRow['time']    = _date($LNG['php_tdformat'], $answerRow['time'], $USER['timezone']);
                $answerRow['message'] = BBCode::parse($answerRow['message']);
                $answerList[$answerRow['answerID']] = $answerRow;
            }

            $ticketHead = $db->selectSingle(
                "SELECT t.*, u.username FROM %%TICKETS%% t INNER JOIN %%USERS%% u ON u.id = t.ownerID WHERE t.ticketID = :id;",
                array(':id' => $ticketID)
            );

            $this->baseVars('tickets', 'view', $msgSuccess, $msgError);
            $this->tplObj->assign_vars(array(
                'ticketID'      => $ticketID,
                'ticketHead'    => $ticketHead,
                'ticket_status' => $ticket_status,
                'answerList'    => $answerList,
            ));

            $this->tplObj->show('supportAdminPage.tpl');
            return;
        }

        /* ---------- GET: lista de tickets ---------- */
        $ticketResult = $db->select(
            "SELECT t.*, u.username, COUNT(a.ticketID) as answer
             FROM %%TICKETS%% t
             INNER JOIN %%TICKETS_ANSWER%% a USING (ticketID)
             INNER JOIN %%USERS%% u ON u.id = t.ownerID
             WHERE t.universe = :uni
             GROUP BY a.ticketID
             ORDER BY t.ticketID DESC;",
            array(':uni' => Universe::getEmulated())
        );

        $ticketList = array();
        $estadoTicket = array(
            0 => array('texto' => 'Abierto',    'color' => '#ffdd88', 'icono' => '🟡'),
            1 => array('texto' => 'Respondido', 'color' => '#00ccff', 'icono' => '🔵'),
            2 => array('texto' => 'Cerrado',    'color' => '#ff4488', 'icono' => '🔴'),
        );

        foreach ($ticketResult as $ticketRow) {
            $ticketRow['time'] = _date($LNG['php_tdformat'], $ticketRow['time'], $USER['timezone']);
            $estado = (int)$ticketRow['status'];
            $ticketRow['estado_info'] = isset($estadoTicket[$estado]) ? $estadoTicket[$estado] : $estadoTicket[0];
            $ticketList[$ticketRow['ticketID']] = $ticketRow;
        }

        $this->baseVars('tickets', 'show', $msgSuccess, $msgError);
        $this->tplObj->assign_vars(array(
            'ticketList' => $ticketList,
        ));

        $this->tplObj->show('supportAdminPage.tpl');
    }

    /* ============================================================
     * 🐛 PESTAÑA BUGS
     * ============================================================ */
    private function tabBugs()
    {
        global $USER, $LNG;

        $template   = $this->tplObj;
        $mode       = HTTP::_GP('mode', 'pendientes');
        $adminId    = (int)$USER['id'];
        $msgSuccess = '';
        $msgError   = '';
        $this->msgFromURL($msgSuccess, $msgError);

        /* ---------- POST: acciones ---------- */
        if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action'])) {
            $reportId = isset($_POST['report_id']) ? (int)$_POST['report_id'] : 0;

            switch ($_POST['action']) {
                case 'aceptar':
                    $result = BugReportHelper::aceptar($reportId, $adminId);
                    HTTP::redirectTo('admin.php?page=support&tab=bugs&mode=pendientes&msg='.($result['success'] ? 'aceptado' : 'error_general'));
                    break;

                case 'cancelar':
                    $motivo = isset($_POST['motivo']) ? trim($_POST['motivo']) : '';
                    $result = BugReportHelper::cancelar($reportId, $adminId, $motivo);
                    HTTP::redirectTo('admin.php?page=support&tab=bugs&mode=pendientes&msg='.($result['success'] ? 'cancelado' : 'error_motivo'));
                    break;

                case 'solucionar':
                    $result = BugReportHelper::marcarSolucionado($reportId, $adminId);
                    HTTP::redirectTo('admin.php?page=support&tab=bugs&mode=aceptados&msg='.($result['success'] ? 'solucionado' : 'error_general'));
                    break;

                case 'borrar':
                    $result = BugReportHelper::borrar($reportId, $adminId);
                    HTTP::redirectTo('admin.php?page=support&tab=bugs&mode=solucionados&msg='.($result['success'] ? 'borrado' : 'error_general'));
                    break;
            }
            exit;
        }

        /* ---------- GET: listas y detalle ---------- */
        $reportes = array();
        $reporte  = null;
        $log      = array();

        switch ($mode) {
            case 'aceptados':
                $reportes = BugReportHelper::getAceptados();
                break;
            case 'solucionados':
                $reportes = BugReportHelper::getSolucionados();
                break;
            case 'historial':
                $reportes = BugReportHelper::getHistorial();
                break;
            case 'ver':
                $reportId = (int)HTTP::_GP('id', 0);
                $reporte  = BugReportHelper::getReporteById($reportId);
                $log      = BugReportHelper::getLogByReport($reportId);
                if (!$reporte) {
                    HTTP::redirectTo('admin.php?page=support&tab=bugs&msg=error_no_encontrado');
                }
                break;
            case 'pendientes':
            default:
                $mode     = 'pendientes';
                $reportes = BugReportHelper::getPendientes();
                break;
        }

        $this->baseVars('bugs', $mode, $msgSuccess, $msgError);
        $template->assign_vars(array(
            'bugMode'    => $mode,
            'bugReportes'=> $reportes,
            'bugReporte' => $reporte,
            'bugLog'     => $log,
        ));

        $template->show('supportAdminPage.tpl');
    }

    /* ============================================================
     * 💡 PESTAÑA SUGERENCIAS (+ moderación de comentarios)
     * ============================================================ */
    private function tabSugerencias()
    {
        global $USER, $LNG;

        $template   = $this->tplObj;
        $mode       = HTTP::_GP('mode', 'pendientes');
        $adminId    = (int)$USER['id'];
        $msgSuccess = '';
        $msgError   = '';
        $this->msgFromURL($msgSuccess, $msgError);

        /* ---------- POST: acciones ---------- */
        if ($_SERVER['REQUEST_METHOD'] === 'POST') {
            $id   = isset($_POST['id']) ? (int)$_POST['id'] : 0;
            $nota = isset($_POST['nota']) ? trim($_POST['nota']) : '';

            if ($id > 0 && $mode === 'aceptar') {
                $result = SugerenciasHelper::aceptar($id, $adminId, $nota);
                if (!$result['success']) $_SESSION['soporteadmin_error'] = $result['message'];
                HTTP::redirectTo('admin.php?page=support&tab=sugerencias&mode=pendientes&msg='.($result['success'] ? 'aceptada' : 'error_general'));
            }
            if ($id > 0 && $mode === 'rechazar') {
                $result = SugerenciasHelper::rechazar($id, $adminId, $nota);
                if (!$result['success']) {
                    $_SESSION['soporteadmin_error'] = $result['message'];
                    HTTP::redirectTo('admin.php?page=support&tab=sugerencias&mode=pendientes');
                }
                HTTP::redirectTo('admin.php?page=support&tab=sugerencias&mode=pendientes&msg=rechazada');
            }
            if ($id > 0 && $mode === 'implementar') {
                $result = SugerenciasHelper::implementar($id, $adminId, $nota);
                if (!$result['success']) $_SESSION['soporteadmin_error'] = $result['message'];
                HTTP::redirectTo('admin.php?page=support&tab=sugerencias&mode=aceptadas&msg='.($result['success'] ? 'implementada' : 'error_general'));
            }
            if ($id > 0 && $mode === 'borrarComentario') {
                $comentarioId = isset($_POST['comentario_id']) ? (int)$_POST['comentario_id'] : 0;
                $result = SugerenciasHelper::eliminarComentario($comentarioId, $adminId);
                if (!$result['success']) $_SESSION['soporteadmin_error'] = $result['message'];
                HTTP::redirectTo('admin.php?page=support&tab=sugerencias&mode=ver&id='.$id.'&msg='.($result['success'] ? 'comentarioBorrado' : 'error_general'));
            }
            exit;
        }

        /* ---------- GET: listas y detalle ---------- */
        $sugerencias = array();
        $sugerencia  = null;
        $log         = array();
        $comentarios = array();

        switch ($mode) {
            case 'aceptadas':
                $sugerencias = SugerenciasHelper::getAceptadas();
                break;
            case 'implementadas':
                $sugerencias = SugerenciasHelper::getImplementadas();
                break;
            case 'rechazadas':
                $sugerencias = SugerenciasHelper::getRechazadas();
                break;
            case 'ver':
                $id = (int)HTTP::_GP('id', 0);
                $sugerencia = SugerenciasHelper::getSugerenciaById($id);
                if ($sugerencia) {
                    $log         = SugerenciasHelper::getLogBySugerencia($id);
                    $comentarios = SugerenciasHelper::getComentarios($id);
                    foreach ($comentarios as &$c) {
                        $c['fecha_fmt'] = _date($LNG['php_tdformat'], $c['fecha'], $USER['timezone']);
                    }
                    unset($c);
                } else {
                    HTTP::redirectTo('admin.php?page=support&tab=sugerencias&msg=error_no_encontrado');
                }
                break;
            case 'pendientes':
            default:
                $mode        = 'pendientes';
                $sugerencias = SugerenciasHelper::getPendientes();
                break;
        }

        $this->baseVars('sugerencias', $mode, $msgSuccess, $msgError);
        $template->assign_vars(array(
            'sugerMode'       => $mode,
            'sugerenciasList' => $sugerencias,
            'sugerencia'      => $sugerencia,
            'sugerLog'        => $log,
            'sugerComentarios'=> $comentarios,
        ));

        $template->show('supportAdminPage.tpl');
    }
}
