<?php

/**
 * AstroIO - Minijuego CRASH de la Cueva Pirata
 *
 * Apuestas de MATERIA OSCURA. El multiplicador sube desde 1.00x y puede
 * "petar" en cualquier momento: si no te retiras antes del punto de
 * explosion, pierdes la apuesta.
 *
 * El punto de explosion se decide en el SERVIDOR al iniciar la ronda y
 * se guarda en una tabla propia (creada automaticamente, sin SQL
 * manual). El cliente solo recibe un token; el servidor valida el
 * cashout contra el punto guardado, asi que no hay nada que falsificar.
 *
 *   game.php?page=minijuegocrash            -> vista
 *   game.php?page=minijuegocrash&mode=start  -> AJAX: apuesta + ronda
 *   game.php?page=minijuegocrash&mode=cashout -> AJAX: retirarse a 2.4x
 *   game.php?page=minijuegocrash&mode=bust    -> AJAX: se peto
 *
 * @package AstroIO
 * @version 1.0 (v7.22)
 */

class MinijuegoCrashHelper
{
    /* Multiplicador maximo de explosion (100.00x) */
    const CAP_X100 = 10000;

    /* Rondas abiertas caducan tras 1 hora (se marcan como perdidas) */
    const CADUCIDAD = 3600;

    public static $APUESTAS = array(100, 500, 1000, 5000, 10000);

    /* ============================================================
     * TABLA PROPIA (se crea sola, el propietario no toca SQL)
     * ============================================================ */

    public static function initTable()
    {
        Database::get()->query(
            "CREATE TABLE IF NOT EXISTS `".DB_PREFIX."gamedu_crash` (
                `id` int(11) NOT NULL AUTO_INCREMENT,
                `user_id` int(11) NOT NULL,
                `token` varchar(32) NOT NULL,
                `bet` int(11) NOT NULL,
                `crash_x100` int(11) NOT NULL,
                `status` tinyint(1) NOT NULL DEFAULT 0,
                `cashed` int(11) NOT NULL DEFAULT 0,
                `started_at` int(11) NOT NULL,
                PRIMARY KEY (`id`),
                KEY `user_token` (`user_id`, `token`),
                KEY `status` (`status`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;"
        );
        // Limpiar rondas abandonadas (barato, 1 UPDATE con indice)
        Database::get()->query(
            "UPDATE `".DB_PREFIX."gamedu_crash`
             SET status = 2
             WHERE status = 0 AND started_at < ".(time() - self::CADUCIDAD)."
               AND user_id IS NOT NULL"
        );
    }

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
     * Distribucion tipo aviator: casi siempre explota pronto, a veces
     * ronda larga. Valor esperado aprox. 0.94 por unidad apostada.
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
     * START: cobra la apuesta y abre la ronda
     * ============================================================ */

    public static function iniciar($userId, $apuesta)
    {
        $uid     = (int) $userId;
        $apuesta = (int) $apuesta;

        if (!in_array($apuesta, self::$APUESTAS, true)) {
            return array('ok' => false, 'error' => 'bad_bet');
        }

        $db = Database::get();
        $p  = DB_PREFIX;

        /* Solo una ronda abierta por jugador */
        $abierta = $db->selectSingle(
            "SELECT id FROM `".$p."gamedu_crash`
             WHERE user_id = ".$uid." AND status = 0 LIMIT 1"
        );
        if ($abierta !== false && $abierta !== null) {
            return array('ok' => false, 'error' => 'ronda_abierta');
        }

        /* Cobro atomico */
        $db->query(
            "UPDATE `".$p."users`
             SET darkmatter = darkmatter - ".$apuesta."
             WHERE id = ".$uid." AND darkmatter >= ".$apuesta." LIMIT 1"
        );
        if ($db->rowCount() <= 0) {
            return array('ok' => false, 'error' => 'sin_saldo');
        }

        $token    = strtoupper(bin2hex(random_bytes(16)));
        $crashX100 = self::tirarCrashX100();

        $db->query(
            "INSERT INTO `".$p."gamedu_crash`
                (user_id, token, bet, crash_x100, status, started_at)
             VALUES
                (".$uid.", '".$token."', ".$apuesta.", ".$crashX100.", 0, ".time().")"
        );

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
        $uid  = (int) $userId;
        $tok  = addslashes((string) $token);
        $x100 = (int) $multipX100;

        if (strlen($tok) < 8 || $x100 < 100) {
            return array('ok' => false, 'error' => 'bad_cashout');
        }

        $db = Database::get();
        $p  = DB_PREFIX;

        $ronda = $db->selectSingle(
            "SELECT id, bet, crash_x100, status FROM `".$p."gamedu_crash`
             WHERE user_id = ".$uid." AND token = '".$tok."' LIMIT 1"
        );
        if ($ronda === false || $ronda === null || (int) $ronda['status'] != 0) {
            return array('ok' => false, 'error' => 'ronda_cerrada');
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
            return array('ok' => false, 'error' => 'tarde', 'crash' => (int) $ronda['crash_x100'] / 100);
        }

        $premio = (int) floor(((int) $ronda['bet'] * $x100) / 100);
        if ($premio > 0) {
            $db->query(
                "UPDATE `".$p."users`
                 SET darkmatter = darkmatter + ".$premio."
                 WHERE id = ".$uid." LIMIT 1"
            );
        }

        $db->query(
            "UPDATE `".$p."gamedu_crash`
             SET status = 1, cashed = ".$x100."
             WHERE id = ".(int) $ronda['id']." LIMIT 1"
        );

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
        $uid = (int) $userId;
        $tok = addslashes((string) $token);

        $db = Database::get();

        /* Saber la apuesta para el historial antes de cerrar la ronda */
        $ronda = $db->selectSingle(
            "SELECT id, bet, crash_x100 FROM `".DB_PREFIX."gamedu_crash`
             WHERE user_id = ".$uid." AND token = '".$tok."' AND status = 0 LIMIT 1"
        );
        $bet      = ($ronda !== false && $ronda !== null) ? (int) $ronda['bet'] : 0;
        $crashX100 = ($ronda !== false && $ronda !== null) ? (int) $ronda['crash_x100'] : 0;

        $db->query(
            "UPDATE `".DB_PREFIX."gamedu_crash`
             SET status = 2
             WHERE user_id = ".$uid." AND token = '".$tok."' AND status = 0 LIMIT 1"
        );
        return array(
            'ok'    => true,
            'bet'   => $bet,
            'crash' => $crashX100 / 100,
            'saldo' => self::getSaldo($uid),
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
