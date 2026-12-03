<?php
/**
 * ShowSoportePage — CENTRO DE SOPORTE UNIFICADO (v2.5.2)
 * AstroIO
 *
 * URL: game.php?page=soporte
 *
 * Una sola pantalla con 3 pestañas (estilo hub, tipo panel de soporte):
 *   🛠️ Tickets      → sistema 2Moons (uni1_ticket / uni1_ticket_answer)
 *   🐛 Bugs         → BugReportHelper (uni1_bug_reports)
 *   💡 Sugerencias  → SugerenciasHelper (uni1_sugerencias + foro de comentarios)
 *
 * PRIVACIDAD (v2.5.1, sin cambios):
 *   Tickets     → SOLO el creador y el admin (1 a 1, nunca entre jugadores).
 *   Bugs        → públicos para TODOS solo cuando el admin los acepta
 *                 (estados aceptado / solucionado).
 *   Sugerencias → públicas para TODOS solo cuando el admin las aprueba
 *                 (aceptada / implementada) + foro de comentarios.
 *
 * LÍMITES por jugador (v2.5.2, pedidos por el usuario):
 *   Tickets abiertos a la vez: 5   (antes 3)
 *   Reportes de bug activos:  10   (sin cambio, ya era 10)
 *   Sugerencias activas:      10   (antes 5)
 *
 * 🆕 v2.5.2 — FIX "Undefined array key msgSuccess":
 *   Todos los modos (ticketCrear / ticketVer / bugNuevo / sugerNueva /
 *   sugerVer / hub) comparten baseAssign(): asigna msgSuccess, msgError,
   las 3 listas de las pestañas y todos los contadores en CADA modo.
 *   Así la plantilla nunca accede a una variable sin definir.
 *
 * Modos (GET mode):
 *   (vacío)      → hub con las listas de la pestaña activa ($tab)
 *   ticketCrear  → formulario de nuevo ticket
 *   ticketVer    → hilo de un ticket + responder
 *   ticketEnviar → POST: crea ticket + primer mensaje
 *   ticketResponder → POST: responde un ticket abierto
 *   bugNuevo     → formulario de reporte de bug
 *   bugEnviar    → POST: crea el reporte (anti-spam de BugReportHelper)
 *   sugerNueva   → formulario de sugerencia
 *   sugerEnviar  → POST: crea la sugerencia (anti-spam de SugerenciasHelper)
 *   sugerVotar   → GET id: vota/quita voto (toggle, solo aprobadas)
 *   sugerVer     → foro de una sugerencia (detalle + comentarios)
 *   sugerComentar → POST: comenta una sugerencia aprobada (foro)
 *
 * Las páginas antiguas (ticket, bugreport) siguen funcionando: este hub
 * reutiliza las mismas clases y tablas, no duplica datos.
 */

if (!defined('MODE')) die('Hacking attempt');

require_once ROOT_PATH . 'includes/classes/BugReportHelper.class.php';
require_once ROOT_PATH . 'includes/classes/SugerenciasHelper.class.php';

class ShowSoportePage extends AbstractGamePage
{
    public static $requireModule = MODULE_SUPPORT;

    /* v2.5.2: máximo de tickets abiertos a la vez por jugador (era 3) */
    const MAX_TICKETS_ABIERTOS = 5;

    private $ticketObj;

    function __construct()
    {
        parent::__construct();
        require('includes/classes/class.SupportTickets.php');
        $this->ticketObj = new SupportTickets;
    }

    /* ============================================================
     * v2.5.2 — MENSAJES FLASH (sesión + ?msg=)
     * Se consume UNA sola vez por render, en baseAssign().
     * ============================================================ */
    private function getFlash()
    {
        $msgSuccess = '';
        $msgError   = '';

        if (isset($_SESSION['soporte_success'])) {
            $msgSuccess = $_SESSION['soporte_success'];
            unset($_SESSION['soporte_success']);
        }
        if (isset($_SESSION['soporte_error'])) {
            $msgError = $_SESSION['soporte_error'];
            unset($_SESSION['soporte_error']);
        }
        if (isset($_GET['msg'])) {
            $msg = $_GET['msg'];
            $ok = array(
                'ticketAbierto' => '✅ Ticket creado. El equipo te responderá aquí mismo.',
                'ticketRespondido' => '✅ Tu respuesta fue enviada.',
                'bugEnviado' => '✅ Reporte enviado. Será revisado por un admin.',
                'sugerEnviada' => '✅ Sugerencia enviada. Cuando el equipo la apruebe será visible para todos.',
                'votoOk' => '✅ ¡Voto sumado! Gracias por participar.',
                'votoQuitado' => '👍 Voto retirado.',
                'comentarioOk' => '💬 Comentario publicado.',
            );
            $err = array(
                'error_datos' => '❌ Completá todos los campos obligatorios.',
                'error_ticket_lleno' => '❌ Alcanzaste el límite de '.self::MAX_TICKETS_ABIERTOS.' tickets abiertos. Esperá a que se cierren alguno.',
                'error_ticket_cerrado' => '❌ Ese ticket está cerrado, no admite más respuestas.',
                'error_voto' => '❌ No se pudo registrar el voto.',
                'error_comentario' => '❌ No se pudo publicar el comentario.',
                'error_sugerencia' => '❌ Esa sugerencia no existe o no es pública.',
            );
            if (isset($ok[$msg]))  $msgSuccess = $ok[$msg];
            if (isset($err[$msg])) $msgError = $err[$msg];
        }

        return array($msgSuccess, $msgError);
    }

    /* ============================================================
     * v2.5.2 — BASE COMÚN DE TODOS LOS MODOS
     *
     * La plantilla page.soporte.default.tpl usa estas variables en su
     * "caparazón" (mensajes flash + pestañas con contadores), así que
     * DEBEN estar definidas en TODOS los modos, no solo en el hub.
     * Este método centraliza la asignación y evita el error
     * "Undefined array key msgSuccess" de la v2.5.1.
     * ============================================================ */
    private function baseAssign($modo, $tab)
    {
        global $USER, $LNG;

        $db     = Database::get();
        $userId = (int)$USER['id'];

        /* ---------- TAB TICKETS (SOLO los propios: privacidad) ---------- */
        $sql = "SELECT t.*, COUNT(a.ticketID) as answer
        FROM %%TICKETS%% t
        INNER JOIN %%TICKETS_ANSWER%% a USING (ticketID)
        WHERE t.ownerID = :userID GROUP BY a.ticketID ORDER BY t.ticketID DESC;";

        $ticketResult = $db->select($sql, array(':userID' => $USER['id']));

        $ticketList = array();
        $ticketsAbiertos = 0;

        $estadoTicket = array(
            0 => array('texto' => 'Abierto',   'color' => '#ffdd88', 'icono' => '🟡'),
            1 => array('texto' => 'Respondido', 'color' => '#00ccff', 'icono' => '🔵'),
            2 => array('texto' => 'Cerrado',   'color' => '#ff4488', 'icono' => '🔴'),
        );

        foreach ($ticketResult as $ticketRow) {
            $ticketRow['time'] = _date($LNG['php_tdformat'], $ticketRow['time'], $USER['timezone']);
            $estado = (int)$ticketRow['status'];
            $ticketRow['estado_info'] = isset($estadoTicket[$estado]) ? $estadoTicket[$estado] : $estadoTicket[0];
            if ($estado != 2) {
                $ticketsAbiertos++;
            }
            $ticketList[$ticketRow['ticketID']] = $ticketRow;
        }

        /* ---------- TAB BUGS (públicos: aceptado / solucionado) ---------- */
        $bugList = BugReportHelper::getReportesPublicos(100);

        /* Mapa de usernames en UNA sola consulta (v2.5.2, antes N+1) */
        $bugUsernames = array();
        if (!empty($bugList)) {
            $bugUserIds = array();
            foreach ($bugList as $rep) {
                $bugUserIds[(int)$rep['user_id']] = true;
            }
            $bugUserIds = array_keys($bugUserIds);
            $prefix = defined('DB_PREFIX') ? DB_PREFIX : (defined('PREFIX') ? PREFIX : 'uni1_');
            $in = implode(',', array_map('intval', $bugUserIds));
            $nameRows = $db->select(
                "SELECT id, username FROM ".$prefix."users WHERE id IN (".$in.")"
            );
            if ($nameRows && is_array($nameRows)) {
                foreach ($nameRows as $nr) {
                    $bugUsernames[(int)$nr['id']] = $nr['username'];
                }
            }
        }

        foreach ($bugList as &$rep) {
            $uid = (int)$rep['user_id'];
            $rep['jugador'] = isset($bugUsernames[$uid]) ? $bugUsernames[$uid] : 'Desconocido';
            $rep['es_mio']  = ($uid === $userId) ? 1 : 0;
        }
        unset($rep);

        $bugStats = BugReportHelper::getStats(); // pendientes/aceptados/solucionados/total

        /* ---------- TAB SUGERENCIAS ----------
         * La lista pública SOLO trae las aprobadas por el admin
         * (aceptada/implementada). El autor además ve "Mis sugerencias"
         * con sus pendientes (En Revisión) y rechazadas (con motivo). */
        $sugerList  = SugerenciasHelper::getSugerenciasPublicas(100);
        $misSuger   = SugerenciasHelper::getMisSugerencias($userId, 100);
        $misVotos   = SugerenciasHelper::getVotosDeUsuario($userId);
        $sugerStats = SugerenciasHelper::getStats();

        /* ---------- FLASH ---------- */
        list($msgSuccess, $msgError) = $this->getFlash();

        $this->assign(array(
            'modo'            => $modo,
            'tab'             => $tab,
            'ticketsAbiertos' => $ticketsAbiertos,
            'maxTickets'      => self::MAX_TICKETS_ABIERTOS,
            'ticketList'      => $ticketList,
            'bugList'         => $bugList,
            'bugStats'        => $bugStats,
            'sugerList'       => $sugerList,
            'misSugerencias'  => $misSuger,
            'misVotos'        => $misVotos,
            'sugerStats'      => $sugerStats,
            'userId'          => $userId,
            'msgSuccess'      => $msgSuccess,
            'msgError'        => $msgError,
            /* Límites para los hints de los formularios (v2.5.2) */
            'maxSugerActivas' => SugerenciasHelper::MAX_SUGERENCIAS_ACTIVAS,
            'maxSugerDia'     => SugerenciasHelper::MAX_SUGERENCIAS_POR_DIA,
            'maxBugActivos'   => BugReportHelper::MAX_REPORTES_ACTIVOS,
            'maxBugDia'       => BugReportHelper::MAX_REPORTES_POR_DIA,
        ));
    }

    /* ============================================================
     * HUB — LISTAS DE LAS 3 PESTAÑAS
     * ============================================================ */
    public function show()
    {
        $tab = HTTP::_GP('tab', 'tickets');
        if (!in_array($tab, array('tickets', 'bugs', 'sugerencias'))) {
            $tab = 'tickets';
        }

        $this->baseAssign('hub', $tab);
        $this->display('page.soporte.default.tpl');
    }

    /* ============================================================
     * TAB TICKETS — FORMULARIO NUEVO
     * ============================================================ */
    function ticketCrear()
    {
        $categoryList = $this->ticketObj->getCategoryList();

        $this->baseAssign('ticketCrear', 'tickets');
        $this->assign(array(
            'categoryList' => $categoryList,
        ));

        $this->display('page.soporte.default.tpl');
    }

    /* ============================================================
     * TAB TICKETS — CREAR (POST)
     * ============================================================ */
    function ticketEnviar()
    {
        global $USER;

        $categoryID = HTTP::_GP('category', 0);
        $message    = HTTP::_GP('message', '', true);
        $subject    = HTTP::_GP('subject', '', true);

        if (empty($message) || empty($subject)) {
            $_SESSION['soporte_error'] = '❌ Completá el asunto y el mensaje.';
            $this->redirectTo('game.php?page=soporte&mode=ticketCrear');
        }

        // Límite anti-spam: máx 5 tickets abiertos (v2.5.2)
        $db = Database::get();
        $sql = "SELECT COUNT(*) as c FROM %%TICKETS%% WHERE ownerID = :userID AND status != 2;";
        $row = $db->selectSingle($sql, array(':userID' => $USER['id']), 'c');
        if ((int)$row >= self::MAX_TICKETS_ABIERTOS) {
            $this->redirectTo('game.php?page=soporte&tab=tickets&msg=error_ticket_lleno');
        }

        $ticketID = $this->ticketObj->createTicket($USER['id'], $categoryID, $subject);
        $this->ticketObj->createAnswer($ticketID, $USER['id'], $USER['username'], $subject, $message, 0);

        $_SESSION['soporte_success'] = '✅ Ticket creado. El equipo te responderá aquí mismo.';
        $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID);
    }

    /* ============================================================
     * TAB TICKETS — VER HILO (privado: solo el creador entra)
     * ============================================================ */
    function ticketVer()
    {
        global $USER, $LNG;

        require 'includes/classes/BBCode.class.php';

        $db = Database::get();

        $ticketID = HTTP::_GP('id', 0);

        $sql = "SELECT a.*, t.categoryID, t.status FROM %%TICKETS_ANSWER%% a INNER JOIN %%TICKETS%% t USING(ticketID) WHERE a.ticketID = :ticketID AND t.ownerID = :userID ORDER BY a.answerID;";
        $answerResult = $db->select($sql, array(
            ':ticketID' => $ticketID,
            ':userID'   => $USER['id']
        ));

        if (empty($answerResult)) {
            $_SESSION['soporte_error'] = '❌ Ese ticket no existe o no es tuyo.';
            $this->redirectTo('game.php?page=soporte&tab=tickets');
        }

        $answerList  = array();
        $ticket_status = 0;

        foreach ($answerResult as $answerRow) {
            $answerRow['time']    = _date($LNG['php_tdformat'], $answerRow['time'], $USER['timezone']);
            $answerRow['message'] = BBCode::parse($answerRow['message']);
            $answerList[$answerRow['answerID']] = $answerRow;
            if (empty($ticket_status)) {
                $ticket_status = $answerRow['status'];
            }
        }

        $this->baseAssign('ticketVer', 'tickets');
        $this->assign(array(
            'ticketID'      => $ticketID,
            'answerList'    => $answerList,
            'status'        => $ticket_status,
        ));

        $this->display('page.soporte.default.tpl');
    }

    /* ============================================================
     * TAB TICKETS — RESPONDER (POST)
     * ============================================================ */
    function ticketResponder()
    {
        global $USER;

        $ticketID = HTTP::_GP('id', 0);
        $message  = HTTP::_GP('message', '', true);

        if (empty($message)) {
            $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID);
        }

        $db = Database::get();

        $sql = "SELECT status FROM %%TICKETS%% WHERE ticketID = :ticketID AND ownerID = :userID;";
        $ticketStatus = $db->selectSingle($sql, array(
            ':ticketID' => $ticketID,
            ':userID'   => $USER['id']
        ), 'status');

        /* v2.5.2 FIX: selectSingle devuelve false (no null) si el ticket
         * no existe o no es del jugador. Antes el check === null no
         * saltaba y se podía responder a un ticket ajeno. */
        if ($ticketStatus === null || $ticketStatus === false) {
            $_SESSION['soporte_error'] = '❌ Ese ticket no existe o no es tuyo.';
            $this->redirectTo('game.php?page=soporte&tab=tickets');
        }

        if ($ticketStatus == 2) {
            $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID.'&msg=error_ticket_cerrado');
        }

        $this->ticketObj->createAnswer($ticketID, $USER['id'], $USER['username'], '', $message, 0);

        $_SESSION['soporte_success'] = '✅ Tu respuesta fue enviada.';
        $this->redirectTo('game.php?page=soporte&tab=tickets&mode=ticketVer&id='.$ticketID);
    }

    /* ============================================================
     * TAB BUGS — FORMULARIO
     * ============================================================ */
    function bugNuevo()
    {
        $categorias = BugReportHelper::getCategorias();

        $this->baseAssign('bugNuevo', 'bugs');
        $this->assign(array(
            'categorias' => $categorias,
        ));

        $this->display('page.soporte.default.tpl');
    }

    /* ============================================================
     * TAB BUGS — CREAR (POST) — misma validación anti-spam de siempre
     * ============================================================ */
    function bugEnviar()
    {
        global $USER;

        $categoria   = HTTP::_GP('categoria', '', true);
        $titulo      = HTTP::_GP('titulo', '', true);
        $descripcion = HTTP::_GP('descripcion', '', true);

        if ($categoria === '' || $titulo === '' || $descripcion === '') {
            $_SESSION['soporte_error'] = '❌ Completá todos los campos obligatorios.';
            $this->redirectTo('game.php?page=soporte&mode=bugNuevo');
        }

        $result = BugReportHelper::crearReporte((int)$USER['id'], $categoria, $titulo, $descripcion);

        if ($result['success']) {
            $_SESSION['soporte_success'] = '✅ Reporte enviado. Será revisado por un admin.';
            $this->redirectTo('game.php?page=soporte&tab=bugs');
        } else {
            $_SESSION['soporte_error'] = $result['message'];
            $this->redirectTo('game.php?page=soporte&mode=bugNuevo');
        }
    }

    /* ============================================================
     * TAB SUGERENCIAS — FORMULARIO
     * ============================================================ */
    function sugerNueva()
    {
        $this->baseAssign('sugerNueva', 'sugerencias');
        $this->display('page.soporte.default.tpl');
    }

    /* ============================================================
     * TAB SUGERENCIAS — CREAR (POST)
     * ============================================================ */
    function sugerEnviar()
    {
        global $USER;

        $titulo      = HTTP::_GP('titulo', '', true);
        $descripcion = HTTP::_GP('descripcion', '', true);

        if ($titulo === '' || $descripcion === '') {
            $_SESSION['soporte_error'] = '❌ Completá todos los campos obligatorios.';
            $this->redirectTo('game.php?page=soporte&mode=sugerNueva');
        }

        $result = SugerenciasHelper::crearSugerencia((int)$USER['id'], $titulo, $descripcion);

        if ($result['success']) {
            /* v2.5.2: mensaje coherente con el flujo de aprobación */
            $_SESSION['soporte_success'] = '✅ Sugerencia enviada. Cuando el equipo la apruebe será visible para todos.';
            $this->redirectTo('game.php?page=soporte&tab=sugerencias');
        } else {
            $_SESSION['soporte_error'] = $result['message'];
            $this->redirectTo('game.php?page=soporte&mode=sugerNueva');
        }
    }

    /* ============================================================
     * TAB SUGERENCIAS — VOTAR (GET id, toggle, solo aprobadas)
     * ============================================================ */
    function sugerVotar()
    {
        global $USER;

        $id = HTTP::_GP('id', 0);

        $result = SugerenciasHelper::votar($id, (int)$USER['id']);

        if ($result['success']) {
            $_SESSION['soporte_success'] = $result['message'];
        } else {
            $_SESSION['soporte_error'] = $result['message'];
        }

        $this->redirectTo('game.php?page=soporte&tab=sugerencias');
    }

    /* ============================================================
     * TAB SUGERENCIAS — FORO DE UNA SUGERENCIA
     * Detalle + comentarios de la comunidad (solo sugerencias
     * aprobadas/implementadas: las públicas).
     * ============================================================ */
    function sugerVer()
    {
        global $USER, $LNG;

        $id = HTTP::_GP('id', 0);

        $sugerencia = SugerenciasHelper::getSugerenciaById($id);

        /* Solo se abre el foro de sugerencias PÚBLICAS */
        if (!$sugerencia || !in_array($sugerencia['estado'], array('aceptada', 'implementada'))) {
            $_SESSION['soporte_error'] = '❌ Esa sugerencia no existe o aún no fue aprobada.';
            $this->redirectTo('game.php?page=soporte&tab=sugerencias');
        }

        $comentarios = SugerenciasHelper::getComentarios($id);

        foreach ($comentarios as &$c) {
            $c['fecha_fmt'] = _date($LNG['php_tdformat'], $c['fecha'], $USER['timezone']);
        }
        unset($c);

        /* v2.5.2: baseAssign consume el flash y llena el caparazón */
        $this->baseAssign('sugerVer', 'sugerencias');
        $this->assign(array(
            'sugerencia'   => $sugerencia,
            'comentarios'  => $comentarios,
        ));

        $this->display('page.soporte.default.tpl');
    }

    /* ============================================================
     * TAB SUGERENCIAS — COMENTAR (POST)
     * Foro de la comunidad: todos pueden comentar las sugerencias
     * aprobadas. Anti-spam propio de SugerenciasHelper::comentar.
     * ============================================================ */
    function sugerComentar()
    {
        global $USER;

        $id   = HTTP::_GP('id', 0);
        $texto = HTTP::_GP('comentario', '', true);

        if ($id <= 0 || trim($texto) === '') {
            $_SESSION['soporte_error'] = '❌ Escribí tu comentario antes de enviar.';
            $this->redirectTo('game.php?page=soporte&tab=sugerencias');
        }

        $result = SugerenciasHelper::comentar($id, (int)$USER['id'], $texto);

        if ($result['success']) {
            $_SESSION['soporte_success'] = $result['message'];
        } else {
            $_SESSION['soporte_error'] = $result['message'];
        }

        $this->redirectTo('game.php?page=soporte&tab=sugerencias&mode=sugerVer&id='.$id);
    }
}
