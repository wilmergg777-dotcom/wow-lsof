<?php
/**
 * ShowBugreportPage — Página del sistema de reportes (JUGADOR)
 * AstroIO v1.1 — Todos los jugadores ven TODOS los reportes
 *
 * URL: game.php?page=bugreport
 *
 * v2.4.30 — CENTRO DE SOPORTE UNIFICADO:
 *   Todas las vistas de esta página redirigen al hub game.php?page=soporte
 *   (pestaña 🐛 Bugs). Se mantiene SOLO ver() y cancelar() porque el hub
 *   enlaza el detalle completo ahí (game.php?page=bugreport&mode=ver&id=X).
 *   Los datos NO se duplican: usa la misma tabla uni1_bug_reports vía
 *   BugReportHelper.
 *
 * Modos:
 *   - show()             → REDIRIGE al hub (lista de bugs)
 *   - new()              → REDIRIGE al hub (formulario)
 *   - newForm()          → REDIRIGE al hub (formulario)
 *   - doNew()            → POST compatibilidad: crea vía helper y vuelve al hub
 *   - ver()              → Ver detalle de un reporte (público) — SIGUE VIVO
 *   - cancelar()         → POST: cancelar un reporte propio — SIGUE VIVO
 *
 * Cambios v1.1:
 *   - show() ahora muestra TODOS los reportes (aceptados + solucionados)
 *   - Cada reporte indica quién lo creó
 *   - ver() ahora permite ver cualquier reporte (no solo los propios)
 */

if (!defined('MODE')) die('Hacking attempt');

require_once ROOT_PATH . 'includes/classes/BugReportHelper.class.php';

class ShowBugreportPage extends AbstractGamePage
{
    public function __construct()
    {
        parent::__construct();
    }

    /* ============================================================
     * v2.4.30 — LISTA PÚBLICA: ahora vive en el Centro de Soporte
     * ============================================================ */
    public function show()
    {
        $this->bpRedirect('game.php?page=soporte&tab=bugs');
    }

    /* ---------- Métodos originales v1.1 (puente) ---------- */
    private function showOriginal()
    {
        global $USER;

        $userId = (int)$USER['id'];

        // ✅ CAMBIO: usar getReportesPublicos() en vez de getMisReportes()
        //    Esto trae TODOS los reportes de TODOS los jugadores
        $reportes = BugReportHelper::getReportesPublicos(100);

        // Añadir el nombre del jugador que reportó cada uno
        $db     = Database::get();
        $prefix = defined('DB_PREFIX') ? DB_PREFIX : (defined('PREFIX') ? PREFIX : 'uni1_');

        foreach ($reportes as &$rep) {
            $row = $db->selectSingle(
                "SELECT username FROM ".$prefix."users WHERE id = :uid LIMIT 1",
                [':uid' => (int)$rep['user_id']]
            );
            $rep['jugador']   = $row ? $row['username'] : 'Desconocido';
            $rep['es_mio']    = ((int)$rep['user_id'] === $userId) ? 1 : 0;
        }
        unset($rep);

        $this->assign([
            'reportes'      => $reportes,
            'msgSuccess'    => $this->getMsg('success'),
            'msgError'      => $this->getMsg('error'),
            'totalAbiertos' => count($reportes),
        ]);

        $this->display('page.bugreport.default.tpl');
    }

    /* ============================================================
     * v2.4.30 — PASO 1: ahora vive en el Centro de Soporte
     * ============================================================ */
    public function new()
    {
        $this->bpRedirect('game.php?page=soporte&mode=bugNuevo');
    }

    /* ---------- Método original v1.1 (puente) ---------- */
    private function newOriginal()
    {
        global $USER;

        $categorias = BugReportHelper::getCategorias();

        $this->assign([
            'categorias' => $categorias,
            'msgError'   => $this->getMsg('error'),
        ]);

        $this->display('page.bugreport.new.tpl');
    }

    /* ============================================================
     * v2.4.30 — PASO 2: ahora vive en el Centro de Soporte
     * ============================================================ */
    public function newForm()
    {
        $this->bpRedirect('game.php?page=soporte&mode=bugNuevo');
    }

    /* ---------- Método original v1.1 (puente) ---------- */
    private function newFormOriginal()
    {
        global $USER;

        $categoriaClave = isset($_GET['cat']) ? trim($_GET['cat']) : '';
        $categoria = BugReportHelper::getCategoria($categoriaClave);

        if (!$categoria) {
            $this->bpRedirect('game.php?page=bugreport&mode=new&msg=error_cat');
            return;
        }

        // Mostrar error real de sesión si existe
        $msgError = '';
        if (isset($_SESSION['bugreport_error'])) {
            $msgError = $_SESSION['bugreport_error'];
            unset($_SESSION['bugreport_error']);
        } else {
            $msgError = $this->getMsg('error');
        }

        $this->assign([
            'categoria' => $categoria,
            'msgError'  => $msgError,
        ]);

        $this->display('page.bugreport.newform.tpl');
    }

    /* ============================================================
     * v2.4.30 — POST CREAR REPORTE (compatibilidad):
     * procesa igual que siempre vía BugReportHelper (mismos límites
     * anti-spam) pero devuelve al jugador al Centro de Soporte.
     * ============================================================ */
    public function doNew()
    {
        global $USER;

        $userId = (int)$USER['id'];
        $categoria  = isset($_POST['categoria']) ? trim($_POST['categoria']) : '';
        $titulo     = isset($_POST['titulo']) ? trim($_POST['titulo']) : '';
        $descripcion= isset($_POST['descripcion']) ? trim($_POST['descripcion']) : '';

        if ($categoria === '' || $titulo === '' || $descripcion === '') {
            $_SESSION['soporte_error'] = '❌ Completá todos los campos obligatorios.';
            $this->bpRedirect('game.php?page=soporte&mode=bugNuevo');
            return;
        }

        $result = BugReportHelper::crearReporte($userId, $categoria, $titulo, $descripcion);

        if ($result['success']) {
            $_SESSION['soporte_success'] = '✅ Reporte enviado. Será revisado por un admin.';
            $this->bpRedirect('game.php?page=soporte&tab=bugs');
        } else {
            $_SESSION['soporte_error'] = $result['message'];
            $this->bpRedirect('game.php?page=soporte&mode=bugNuevo');
        }
    }

    /* ============================================================
     * VER DETALLE DE UN REPORTE
     * v1.1 — Ahora CUALQUIERA puede ver cualquier reporte
     *        (mientras no esté pendiente, cancelado o borrado)
     * ============================================================ */
    public function ver()
    {
        global $USER;

        $userId   = (int)$USER['id'];
        $reportId = isset($_GET['id']) ? (int)$_GET['id'] : 0;

        if ($reportId <= 0) {
            /* v2.4.30 — Unificación */
            $this->bpRedirect('game.php?page=soporte&tab=bugs');
            return;
        }

        $reporte = BugReportHelper::getReporteById($reportId);

        if (!$reporte) {
            $this->bpRedirect('game.php?page=soporte&tab=bugs&msg=error_permiso');
            return;
        }

        // Si está pendiente, nadie lo puede ver (excepto el admin en su panel)
        if ($reporte['estado'] === 'pendiente') {
            $this->bpRedirect('game.php?page=soporte&tab=bugs&msg=error_pendiente');
            return;
        }

        // Si está cancelado o borrado, nadie lo puede ver
        if (in_array($reporte['estado'], ['cancelado', 'borrado'])) {
            $this->bpRedirect('game.php?page=soporte&tab=bugs&msg=error_cancelado');
            return;
        }

        // ✅ CAMBIO: ya no verificamos que sea del usuario actual
        //    Todos pueden ver los reportes en estado aceptado/solucionado

        // Log del historial
        $log = BugReportHelper::getLogByReport($reportId);

        // Saber si es mío (para mostrar el botón de cancelar solo si es mío)
        $esMio = ((int)$reporte['user_id'] === $userId) ? 1 : 0;

        $this->assign([
            'reporte' => $reporte,
            'log'     => $log,
            'esMio'   => $esMio,
        ]);

        $this->display('page.bugreport.ver.tpl');
    }

    /* ============================================================
     * MENSAJES
     * ============================================================ */
    private function getMsg($type)
    {
        if (!isset($_GET['msg'])) return '';

        $msg = $_GET['msg'];

        $success = [
            'enviado' => '✅ Reporte enviado. Será revisado por un admin.'
        ];

        $error = [
            'error_vacio'      => '❌ Completá todos los campos obligatorios.',
            'error_crear'      => '❌ No se pudo crear el reporte. Revisá los datos.',
            'error_cat'        => '❌ Categoría no válida.',
            'error_permiso'    => '❌ No tenés permiso para ver este reporte.',
            'error_pendiente'  => '❌ Este reporte aún está siendo revisado.',
            'error_cancelado'  => '❌ Este reporte fue cancelado.',
            'error_limite'     => '❌ Alcanzaste el límite de reportes activos.',
        ];

        if ($type === 'success' && isset($success[$msg])) return $success[$msg];
        if ($type === 'error'   && isset($error[$msg]))   return $error[$msg];

        return '';
    }

    /* ============================================================
     * REDIRECCIÓN (renombrado para no chocar con AbstractGamePage)
     * ============================================================ */
    private function bpRedirect($url)
    {
        header('Location: ' . $url);
        exit;
    }
}