<?php
/**
 * ShowSugerenciaAdminPage — Panel de gestión de sugerencias (ADMIN)
 * AstroIO v2.4.30 — Centro de Soporte Unificado
 *
 * URL: admin.php?page=sugerenciaadmin
 *
 * Modos:
 *   - show()          → Dashboard con stats (por defecto)
 *   - pendientes()    → En votación, esperando decisión
 *   - aceptadas()     → Aceptadas, sigue la votación
 *   - implementadas() → Ya en el juego
 *   - rechazadas()    → Rechazadas
 *   - ver()           → Detalle de una sugerencia (+ log)
 *   - aceptar()       → POST: aceptar
 *   - rechazar()      → POST: rechazar (motivo obligatorio)
 *   - implementar()   → POST: marcar implementada (nota opcional)
 *
 * Mismo patrón que ShowBugReportAdminPage.php (función + Template).
 * Los tickets se gestionan en ticketadmin y los bugs en bugreportadmin:
 * este panel solo maneja las sugerencias nuevas.
 */

if (!defined('MODE')) die('Hacking attempt');

require_once ROOT_PATH . 'includes/classes/SugerenciasHelper.class.php';

function ShowSugerenciaAdmin()
{
    global $USER, $LNG;

    $template = new Template();

    $action  = isset($_GET['mode']) ? $_GET['mode'] : 'show';
    $adminId = (int)$USER['id'];

    $msgSuccess = '';
    $msgError   = '';
    $stats      = SugerenciasHelper::getStats();
    $sugerencias = [];
    $sugerencia = null;
    $log        = [];
    $vista      = 'dashboard'; // dashboard | lista | detalle

    // Mensajes por URL (tras los redirect de las acciones)
    if (isset($_GET['msg'])) {
        switch ($_GET['msg']) {
            case 'aceptada':
                $msgSuccess = '✅ Sugerencia aceptada.';
                break;
            case 'rechazada':
                $msgSuccess = '✅ Sugerencia rechazada.';
                break;
            case 'implementada':
                $msgSuccess = '✅ Sugerencia marcada como implementada.';
                break;
            case 'error':
                $msgError = '❌ No se pudo completar la acción.';
                break;
        }
    }

    // Mensajes flash en sesión (errores de validación con texto real)
    if (isset($_SESSION['sugerenciaadmin_error'])) {
        $msgError = $_SESSION['sugerenciaadmin_error'];
        unset($_SESSION['sugerenciaadmin_error']);
    }

    // POST — acciones del admin
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $id   = isset($_POST['id']) ? (int)$_POST['id'] : 0;
        $nota = isset($_POST['nota']) ? trim($_POST['nota']) : '';

        if ($id > 0 && $action === 'aceptar') {
            $result = SugerenciasHelper::aceptar($id, $adminId, $nota);
            header('Location: admin.php?page=sugerenciaadmin&mode=pendientes&msg=' . ($result['success'] ? 'aceptada' : 'error'));
            exit;
        }
        if ($id > 0 && $action === 'rechazar') {
            $result = SugerenciasHelper::rechazar($id, $adminId, $nota);
            if (!$result['success']) {
                $_SESSION['sugerenciaadmin_error'] = $result['message'];
                header('Location: admin.php?page=sugerenciaadmin&mode=pendientes');
            } else {
                header('Location: admin.php?page=sugerenciaadmin&mode=pendientes&msg=rechazada');
            }
            exit;
        }
        if ($id > 0 && $action === 'implementar') {
            $result = SugerenciasHelper::implementar($id, $adminId, $nota);
            header('Location: admin.php?page=sugerenciaadmin&mode=' . ($result['success'] ? 'aceptadas&msg=implementada' : 'pendientes&msg=error'));
            exit;
        }
    }

    // GET — listados y detalle
    switch ($action) {
        case 'pendientes':
            $sugerencias = SugerenciasHelper::getPendientes();
            $vista = 'lista';
            break;
        case 'aceptadas':
            $sugerencias = SugerenciasHelper::getAceptadas();
            $vista = 'lista';
            break;
        case 'implementadas':
            $sugerencias = SugerenciasHelper::getImplementadas();
            $vista = 'lista';
            break;
        case 'rechazadas':
            $sugerencias = SugerenciasHelper::getRechazadas();
            $vista = 'lista';
            break;
        case 'ver':
            $id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
            $sugerencia = SugerenciasHelper::getSugerenciaById($id);
            if ($sugerencia) {
                $log = SugerenciasHelper::getLogBySugerencia($id);
                $vista = 'detalle';
            } else {
                $msgError = '❌ Sugerencia no encontrada.';
            }
            break;
        default:
            // Dashboard: pendientes como lista principal
            $sugerencias = SugerenciasHelper::getPendientes();
            $vista = 'dashboard';
            break;
    }

    $template->assign_vars([
        'vista'      => $vista,
        'action'     => $action,
        'stats'      => $stats,
        'sugerencias' => $sugerencias,
        'sugerencia' => $sugerencia,
        'log'        => $log,
        'msgSuccess' => $msgSuccess,
        'msgError'   => $msgError,
    ]);

    $template->show('sugerenciaAdminPage.tpl');
}
