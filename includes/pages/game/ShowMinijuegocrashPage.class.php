<?php

/**
 * AstroIO - Minijuego CRASH de la Cueva Pirata (ciclo automatico global)
 *
 *   game.php?page=minijuegocrash              -> vista
 *   game.php?page=minijuegocrash&mode=estado  -> AJAX: estado del ciclo (poll ~700ms)
 *   game.php?page=minijuegocrash&mode=apostar -> AJAX: apuesta (fase apuestas)
 *   game.php?page=minijuegocrash&mode=abordar -> AJAX: saltar una apuesta (fase vuelo)
 *
 * @package AstroIO
 * @version 2.0 (v7.45)
 */

require_once ROOT_PATH.'includes/classes/MinijuegoCrashHelper.class.php';

class ShowMinijuegocrashPage extends AbstractGamePage
{
    /* SIN modulo asociado: la palanca de apagado es gamedu_config (crash_enabled) */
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

        MinijuegoCrashHelper::ensureTablas();

        $this->assign(array(
            'saldo'            => MinijuegoCrashHelper::getSaldo($USER['id']),
            'crashConfigJson'  => json_encode(array(
                'apuestas'    => MinijuegoCrashHelper::$APUESTAS,
                'tapuestas'   => MinijuegoCrashHelper::tapuestas(),
                'tresultados' => MinijuegoCrashHelper::tresultados(),
                'max_bets'    => MinijuegoCrashHelper::MAX_POR_JUGADOR,
                'uid'         => (int) $USER['id'],
            )),
        ));
        $this->display('page.minijuegocrash.default.tpl');
    }

    /* AJAX: estado completo del ciclo global (poll) */
    public function estado()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        if (!MinijuegoCrashHelper::isEnabled()) {
            echo json_encode(array('ok' => false, 'error' => 'disabled'));
            exit;
        }

        echo json_encode(MinijuegoCrashHelper::estado($USER['id']));
        exit;
    }

    /* AJAX: apuesta individual (solo fase apuestas; varias por jugador) */
    public function apostar()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        if (!MinijuegoCrashHelper::isEnabled()) {
            echo json_encode(array('ok' => false, 'error' => 'disabled'));
            exit;
        }

        $imp = isset($_REQUEST['bet']) ? (int) $_REQUEST['bet'] : 0;
        echo json_encode(MinijuegoCrashHelper::apostar($USER['id'], $USER['username'], $imp));
        exit;
    }

    /* AJAX: saltar (cobrar) una apuesta concreta durante el vuelo */
    public function abordar()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        if (!MinijuegoCrashHelper::isEnabled()) {
            echo json_encode(array('ok' => false, 'error' => 'disabled'));
            exit;
        }

        $betId = isset($_REQUEST['bet_id']) ? (int) $_REQUEST['bet_id'] : 0;
        echo json_encode(MinijuegoCrashHelper::abordar($USER['id'], $betId));
        exit;
    }

    /* AJAX v7.46: saltar TODAS las apuestas activas a la vez (un solo
       multiplicador: el instante exacto en que llega la peticion) */
    public function abordartodo()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        if (!MinijuegoCrashHelper::isEnabled()) {
            echo json_encode(array('ok' => false, 'error' => 'disabled'));
            exit;
        }

        echo json_encode(MinijuegoCrashHelper::abordarTodo($USER['id']));
        exit;
    }
}
