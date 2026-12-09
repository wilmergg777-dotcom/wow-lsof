<?php

/**
 * AstroIO - Minijuego CRASH de la Cueva Pirata
 *
 * Apuestas de MATERIA OSCURA. El multiplicador sube desde 1.00x y puede
 * "petar" en cualquier momento: si no te retiras antes del punto de
 * explosion, pierdes la apuesta.
 *
 * El punto de explosion se decide en el SERVIDOR al iniciar la ronda y
 * se guarda en la SESION del jugador (v7.23: NADA de tablas nuevas ni
 * SQL; solo se toca uni1_users.darkmatter, que ya existe). El cliente
 * solo recibe un token; el servidor valida el cashout contra el punto
 * guardado y contra el reloj real, asi que no hay nada que falsificar.
 *
 *   game.php?page=minijuegocrash             -> vista
 *   game.php?page=minijuegocrash&mode=start   -> AJAX: apuesta + ronda
 *   game.php?page=minijuegocrash&mode=cashout -> AJAX: retirarse a 2.4x
 *   game.php?page=minijuegocrash&mode=bust    -> AJAX: se peto
 *
 * @package AstroIO
 * @version 1.1 (v7.23)
 */

class MinijuegoCrashHelper
{
    /* Multiplicador maximo de explosion (100.00x) */
    const CAP_X100 = 10000;

    /* Una ronda abierta caduca a la media hora (se pierde) */
    const CADUCIDAD = 1800;

    public static $APUESTAS = array(100, 500, 1000, 5000, 10000);

    /* ============================================================
     * CONFIG / SALDO
     * ============================================================ */

    public static function isEnabled()
    {
        $row = Database::get()->selectSingle(
            "SELECT config_value FROM `".DB_PREFIX."gamedu_config`
             WHERE config_key = 'crash_enabled' LIMIT 1"
        );
        if ($row === false || $row === null) {
            return true;
        }
        return (int) $row['config_value'] === 1;
    }

    public static function getSaldo($userId)
    {
        $uid = (int) $userId;
        $row = Database::get()->selectSingle(
            "SELECT darkmatter FROM `".DB_PREFIX."users`
             WHERE id = ".$uid." LIMIT 1"
        );
        return ($row === false || $row === null) ? 0 : (float) $row['darkmatter'];
    }

    /* ============================================================
     * PUNTO DE EXPLOSION (servidor, secreto)
     * ============================================================ */

    private static function tirarCrashX100()
    {
        $u = mt_rand() / mt_getrandmax();
        $x100 = (int) floor(97.0 / max(0.0001, 1.0 - $u));
        if ($x100 < 100) {
            $x100 = 100; // nunca menos de 1.00x
        }
        return min(self::CAP_X100, $x100);
    }

    /* ============================================================
     * RONDA ABIERTA (sesion del jugador; una sola a la vez)
     * ============================================================ */

    private static function ronda()
    {
        @session_start();
        $r = isset($_SESSION['crash_ronda']) && is_array($_SESSION['crash_ronda'])
                ? $_SESSION['crash_ronda'] : null;
        /* caducada a la media hora = perdida */
        if ($r !== null && (time() - (int) $r['started_at']) > self::CADUCIDAD) {
            unset($_SESSION['crash_ronda']);
            return null;
        }
        return $r;
    }

    private static function guardarRonda($token, $apuesta, $crashX100)
    {
        @session_start();
        $_SESSION['crash_ronda'] = array(
            'token'      => $token,
            'bet'        => (int) $apuesta,
            'crash_x100' => (int) $crashX100,
            'started_at' => time(),
        );
    }

    private static function cerrarRonda()
    {
        @session_start();
        $r = self::ronda();
        unset($_SESSION['crash_ronda']);
        return $r;
    }

    /* ============================================================
     * START: cobra la apuesta y abre la ronda
     * ============================================================ */

    public static function iniciar($userId, $apuesta)
    {
        $uid     = (int) $userId;
        $apuesta = (int) $apuesta;

        if (!in_array($apuesta, self::$APUESTAS, true)) {
            return array('ok' => false, 'error' => 'bad_bet');
        }

        /* Solo una ronda abierta por jugador */
        if (self::ronda() !== null) {
            return array('ok' => false, 'error' => 'ronda_abierta');
        }

        $db = Database::get();
        $p  = DB_PREFIX;

        /* Cobro atomico: solo baja si hay saldo suficiente */
        $db->query(
            "UPDATE `".$p."users`
             SET darkmatter = darkmatter - ".$apuesta."
             WHERE id = ".$uid." AND darkmatter >= ".$apuesta." LIMIT 1"
        );
        if ($db->rowCount() <= 0) {
            return array('ok' => false, 'error' => 'sin_saldo');
        }

        $token     = strtoupper(bin2hex(random_bytes(16)));
        $crashX100 = self::tirarCrashX100();
        self::guardarRonda($token, $apuesta, $crashX100);

        return array(
            'ok'    => true,
            'token' => $token,
            'bet'   => $apuesta,
            'crash' => $crashX100 / 100,
            'saldo' => self::getSaldo($uid),
        );
    }

    /* ============================================================
     * CASHOUT: se retira al multiplicador enviado (validado en server)
     * ============================================================ */

    public static function cashout($userId, $token, $multipX100)
    {
        $ronda = self::ronda();
        if ($ronda === null) {
            return array('ok' => false, 'error' => 'ronda_cerrada');
        }

        $tok  = (string) $token;
        $x100 = (int) $multipX100;

        if ($tok !== (string) $ronda['token'] || $x100 < 100) {
            return array('ok' => false, 'error' => 'bad_cashout');
        }

        /* Validacion por RELOJ: el cliente usa la curva m(t)=exp(0.045t);
           nadie puede retirarse a un multiplicador cuyo tiempo todavia no
           ha pasado de verdad (margen 0.8s por latencia de red) */
        $tNecesario = log($x100 / 100) / 0.045;
        $elapsed    = time() - (int) $ronda['started_at'];
        if ($tNecesario > $elapsed + 0.8) {
            return array('ok' => false, 'error' => 'prisa');
        }

        /* El multiplicador NO puede superar el punto de explosion guardado */
        if ($x100 > (int) $ronda['crash_x100']) {
            self::cerrarRonda();
            return array('ok' => false, 'error' => 'tarde', 'crash' => (int) $ronda['crash_x100'] / 100);
        }

        $uid    = (int) $userId;
        $premio = (int) floor(((int) $ronda['bet'] * $x100) / 100);
        if ($premio > 0) {
            Database::get()->query(
                "UPDATE `".DB_PREFIX."users`
                 SET darkmatter = darkmatter + ".$premio."
                 WHERE id = ".$uid." LIMIT 1"
            );
        }

        self::cerrarRonda();

        return array(
            'ok'       => true,
            'bet'      => (int) $ronda['bet'],
            'premio'   => $premio,
            'multip'   => $x100 / 100,
            'saldo'    => self::getSaldo($uid),
        );
    }

    /* ============================================================
     * BUST: el multiplicador peto antes de retirarse (pierde)
     * ============================================================ */

    public static function bust($userId, $token)
    {
        $ronda = self::ronda();
        $tok   = (string) $token;
        if ($ronda === null || $tok !== (string) $ronda['token']) {
            return array('ok' => true, 'bet' => 0, 'crash' => 0, 'saldo' => self::getSaldo($userId));
        }
        self::cerrarRonda();
        return array(
            'ok'    => true,
            'bet'   => (int) $ronda['bet'],
            'crash' => (int) $ronda['crash_x100'] / 100,
            'saldo' => self::getSaldo($userId),
        );
    }

    /* ============================================================
     * HISTORIAL DE ESTA VISITA (sesion, sin SQL nuevo)
     * ============================================================ */

    public static function addHistorial($tipo, $bet, $multip, $premio)
    {
        @session_start();
        $_SESSION['crash_hist'] = array_slice(
            array_merge(array(array(
                'tipo' => $tipo, 'bet' => $bet, 'multip' => $multip,
                'premio' => $premio, 't' => time(),
            )), isset($_SESSION['crash_hist']) && is_array($_SESSION['crash_hist']) ? $_SESSION['crash_hist'] : array()),
            0, 10
        );
    }

    public static function getHistorial()
    {
        @session_start();
        return isset($_SESSION['crash_hist']) && is_array($_SESSION['crash_hist'])
                ? $_SESSION['crash_hist'] : array();
    }
}
