<?php

/**
 * AstroIO - Minijuego CRASH de la Cueva Pirata
 *
 *   game.php?page=minijuegocrash             -> vista
 *   game.php?page=minijuegocrash&mode=start   -> AJAX: apuesta + ronda
 *   game.php?page=minijuegocrash&mode=cashout -> AJAX: retirarse
 *   game.php?page=minijuegocrash&mode=bust    -> AJAX: se peto
 *
 * @package AstroIO
 * @version 1.0 (v7.22)
 */

require_once ROOT_PATH.'includes/classes/MinijuegoCrashHelper.class.php';

class ShowMinijuegocrashPage extends AbstractGamePage
{
    /* v7.23: SIN modulo asociado (como las descargas): el propietario no
         tiene que activar nada en el admin para que el juego funcione.
         La palanca de apagado es gamedu_config (pachinko/crash_enabled). */
    public static $requireModule = 0;

    public function __construct()
    {
        parent::__construct();
    }

    public function show()
    {
        global $USER;

        if (!MinijuegoCrashHelper::isEnabled()) {
            $this->printMessage(
                'El Crash está deshabilitado por el capitán de la Cueva.',
                array(array('label' => 'Volver', 'url' => 'game.php?page=cueva'))
            );
            return;
        }

        // v7.23: SIN tablas — la ronda abierta vive en la sesion del jugador

        $this->assign(array(
            'saldo'          => MinijuegoCrashHelper::getSaldo($USER['id']),
            'apuestas'       => json_encode(MinijuegoCrashHelper::$APUESTAS),
            'historial'      => MinijuegoCrashHelper::getHistorial(),
            'crashConfigJson' => json_encode(array(
                'apuestas' => MinijuegoCrashHelper::$APUESTAS,
            )),
        ));
        $this->display('page.minijuegocrash.default.tpl');
    }

    /* AJAX: apuesta y abre ronda (el punto de explosion queda en el server) */
    public function start()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        if (!MinijuegoCrashHelper::isEnabled()) {
            echo json_encode(array('ok' => false, 'error' => 'disabled'));
            exit;
        }

        $apuesta = isset($_REQUEST['bet']) ? (int) $_REQUEST['bet'] : 0;
        $res = MinijuegoCrashHelper::iniciar($USER['id'], $apuesta);

        echo json_encode($res);
        exit;
    }

    /* AJAX: retirarse al multiplicador indicado (validado contra el server) */
    public function cashout()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        $token = isset($_REQUEST['token']) ? (string) $_REQUEST['token'] : '';
        $x100  = isset($_REQUEST['x100'])  ? (int) $_REQUEST['x100']   : 0;

        $res = MinijuegoCrashHelper::cashout($USER['id'], $token, $x100);
        if ($res['ok']) {
            MinijuegoCrashHelper::addHistorial('win', isset($res['bet']) ? (int) $res['bet'] : 0, $res['multip'], $res['premio']);
        }

        echo json_encode($res);
        exit;
    }

    /* AJAX: el multiplicador peto antes de retirarse */
    public function bust()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        $token = isset($_REQUEST['token']) ? (string) $_REQUEST['token'] : '';
        $res = MinijuegoCrashHelper::bust($USER['id'], $token);
        /* v7.42 — solo registrar en el historial si la ronda existia: sin esto,
           un doble pete (token ya cerrado) metia filas "Pete -0" */
        if (isset($res['bet']) && (int) $res['bet'] > 0) {
            MinijuegoCrashHelper::addHistorial('bust', (int) $res['bet'], 0, 0);
        }

        echo json_encode($res);
        exit;
    }
}
