<?php

/**
 * AstroIO - Minijuego Pachinko (Plinko) de la Cueva Pirata
 *
 *   game.php?page=minijuegopachinko            -> vista
 *   game.php?page=minijuegopachinko&mode=play  -> AJAX: apuesta + bola
 *
 * @package AstroIO
 * @version 1.0 (v7.22)
 */

require_once ROOT_PATH.'includes/classes/MinijuegoPachinkoHelper.class.php';

class ShowMinijuegopachinkoPage extends AbstractGamePage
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

        if (!MinijuegoPachinkoHelper::isEnabled()) {
            $this->printMessage(
                'El Pachinko está deshabilitado por el capitán de la Cueva.',
                array(array('label' => 'Volver', 'url' => 'game.php?page=cueva'))
            );
            return;
        }

        $this->assign(array(
            'saldo'            => MinijuegoPachinkoHelper::getSaldo($USER['id']),
            'apuestas'         => json_encode(MinijuegoPachinkoHelper::$APUESTAS),
            'multiplicadores'  => json_encode(MinijuegoPachinkoHelper::MULTIPLICADORES),
            'historial'        => MinijuegoPachinkoHelper::getHistorial(),
            'plinkoConfigJson' => json_encode(array(
                'filas'       => MinijuegoPachinkoHelper::FILAS,
                'apuestas'    => MinijuegoPachinkoHelper::$APUESTAS,
            )),
        ));
        $this->display('page.minijuegopachinko.default.tpl');
    }

    /* AJAX: apuesta + bola. Todo el resultado se decide aqui. */
    public function play()
    {
        global $USER;

        header('Content-Type: application/json; charset=UTF-8');

        if (!MinijuegoPachinkoHelper::isEnabled()) {
            echo json_encode(array('ok' => false, 'error' => 'disabled'));
            exit;
        }

        $apuesta = isset($_REQUEST['bet']) ? (int) $_REQUEST['bet'] : 0;
        $res = MinijuegoPachinkoHelper::jugar($USER['id'], $apuesta);

        if ($res['ok']) {
            MinijuegoPachinkoHelper::getHistorial(); // refresca sesion
        }

        echo json_encode($res);
        exit;
    }
}
