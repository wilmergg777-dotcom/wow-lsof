<?php

/**
 * AstroIO - Minijuego Pachinko (Plinko) de la Cueva Pirata
 *
 * Apuestas de MATERIA OSCURA. El resultado se decide TODO en el
 * servidor en un unico request: se cobra la apuesta, se tira la bola
 * por las clavijas (camino L/R), se calcula el premio y se devuelve el
 * recorrido para que el navegador SOLO lo anime. Sin finish, sin doble
 * post y sin nada que falsificar en el cliente.
 *
 *   game.php?page=minijuegopachinko            -> vista
 *   game.php?page=minijuegopachinko&mode=play  -> AJAX: apuesta + bola
 *
 * @package AstroIO
 * @version 1.0 (v7.22)
 */

class MinijuegoPachinkoHelper
{
    /* Filas de clavijas POR DEFECTO: 9 rebotes -> 10 casillas (0..9)
       v7.28: el jugador puede elegir 8 a 12 filas (Pachinko Pirata) */
    const FILAS = 9;

    /* Filas y dificultades permitidas (v7.31: hasta 16 filas, como el
       Plinko grande de la foto) */
    public static $FILAS_PERMITIDAS = array(8, 9, 10, 11, 12, 13, 14, 15, 16);
    public static $DIFICULTADES     = array('bajo', 'medio', 'alto', 'experto');

    /* Evaporacion de la casa: el VALOR ESPERADO es 0.97 en TODAS las
       dificultades (cambia la volatilidad, no la rentabilidad):
       mult(casilla k) = A * r^|k - n/2| con A ajustado para EV = 0.97
       v7.31: ratios MAS separados — la dificultad se SIENTE al cambiarla */
    const EV = 0.97;
    private static $DIF_R = array(
        'bajo'    => 1.12,
        'medio'   => 1.5,
        'alto'    => 2.0,
        'experto' => 2.5,
    );

    /* Multiplicadores POR DEFECTO (9 filas, medio) — compatibilidad */
    const MULTIPLICADORES = array(
        8.9, 3.0, 1.4, 1.1, 0.5, 0.5, 1.1, 1.4, 3.0, 8.9,
    );

    /* Apuestas permitidas de materia oscura (MINIMO 100 DM) */
    public static $APUESTAS = array(100, 500, 1000, 5000, 10000);

    /* ============================================================
     * v7.28: MULTIPLICADORES POR FILAS + DIFICULTAD
     * fórmula simétrica con valor esperado fijo (EV 0.97):
     *   p(k) = C(n,k) / 2^n , d = |k - n/2|, mult(k) = A * r^d
     *   A = EV / sum(p(k) * r^d)
     * ============================================================ */
    public static function multsPara($filas, $dificultad)
    {
        $n = (int) $filas;
        if (!in_array($n, self::$FILAS_PERMITIDAS, true)) {
            $n = self::FILAS;
        }
        $dif = ($dificultad !== null && isset(self::$DIF_R[$dificultad])) ? $dificultad : 'medio';
        $r   = self::$DIF_R[$dif];

        $sum = 0.0;
        $pow = array();
        for ($k = 0; $k <= $n; $k++) {
            $d       = abs($k - $n / 2);
            $p       = self::binom($n, $k) / pow(2, $n);
            $pow[$k] = pow($r, $d);
            $sum    += $p * $pow[$k];
        }
        $A = self::EV / $sum;

        $out = array();
        for ($k = 0; $k <= $n; $k++) {
            $m = $A * $pow[$k];
            $out[$k] = ($m >= 10) ? round($m, 0) : (($m >= 1) ? round($m, 1) : round($m, 2));
        }
        /* simetria exacta */
        for ($k = 0; $k <= floor($n / 2); $k++) {
            $out[$n - $k] = $out[$k];
        }
        return $out;
    }

    private static function binom($n, $k)
    {
        if ($k > $n - $k) $k = $n - $k;
        $c = 1;
        for ($i = 0; $i < $k; $i++) {
            $c = $c * ($n - $i) / ($i + 1);
        }
        return $c;
    }

    /* ============================================================
     * CONFIGURACION (tabla uni1_gamedu_config, como el Topo)
     * ============================================================ */

    public static function isEnabled()
    {
        $row = Database::get()->selectSingle(
            "SELECT config_value FROM `" . DB_PREFIX . "gamedu_config`
             WHERE config_key = 'pachinko_enabled' LIMIT 1"
        );
        // Sin clave en la tabla = activado por defecto (el propietario no
        // tiene que tocar SQL para probarlo)
        if ($row === false || $row === null) {
            return true;
        }
        return (int) $row['config_value'] === 1;
    }

    /* ============================================================
     * SALDO DE MATERIA OSCURA
     * ============================================================ */

    public static function getSaldo($userId)
    {
        $uid = (int) $userId;
        $row = Database::get()->selectSingle(
            "SELECT darkmatter FROM `" . DB_PREFIX . "users`
             WHERE id = " . $uid . " LIMIT 1"
        );
        return ($row === false || $row === null) ? 0 : (float) $row['darkmatter'];
    }

    /* ============================================================
     * JUGAR: cobra apuesta, tira la bola, paga y devuelve el recorrido
     *
     * @param int    $userId
     * @param int    $apuesta    DM que se apuesta (de $APUESTAS)
     * @return array  ok / error / (ok: path, casilla, multiplicador,
     *                        premio, saldo)
     * ============================================================ */

    public static function jugar($userId, $apuesta, $filas = null, $dificultad = null)
    {
        $uid     = (int) $userId;
        $apuesta = (int) $apuesta;
        $n       = ($filas !== null && in_array((int) $filas, self::$FILAS_PERMITIDAS, true))
                        ? (int) $filas : self::FILAS;
        $dif     = ($dificultad !== null && isset(self::$DIF_R[$dificultad])) ? $dificultad : 'medio';

        if (!in_array($apuesta, self::$APUESTAS, true)) {
            return array('ok' => false, 'error' => 'bad_bet');
        }

        $db = Database::get();
        $p  = DB_PREFIX;

        /* 1. Cobro ATOMICO: solo baja si hay saldo suficiente */
        $cobro = "UPDATE `".$p."users`
                  SET darkmatter = darkmatter - ".$apuesta."
                  WHERE id = ".$uid." AND darkmatter >= ".$apuesta." LIMIT 1";
        $db->query($cobro);
        if ($db->rowCount() <= 0) {
            return array('ok' => false, 'error' => 'sin_saldo');
        }

        /* 2. La bola cae: $n rebotes aleatorios (izquierda/derecha) */
        $path = '';
        $casilla = 0;
        for ($i = 0; $i < $n; $i++) {
            $der = mt_rand(0, 1);
            $path .= $der ? 'R' : 'L';
            $casilla += $der;
        }

        /* 3. Premio segun la casilla final (multiplicadores de la
              dificultad y las filas elegidas, EV 0.97 en todas) */
        $mults   = self::multsPara($n, $dif);
        $multip  = $mults[$casilla];
        $premio  = (int) floor($apuesta * $multip);

        /* 4. Se abona el premio (0 si cae en casilla perdida) */
        if ($premio > 0) {
            $db->query("UPDATE `".$p."users`
                        SET darkmatter = darkmatter + ".$premio."
                        WHERE id = ".$uid." LIMIT 1");
        }

        $saldo = self::getSaldo($uid);

        /* 5. Historial en sesion de servidor (para el panel de jugadas
              recientes de esta visita; sin SQL nuevo) */
        @session_start();
        $_SESSION['plinko_hist'] = array_slice(
            array_merge(array(array(
                'bet'    => $apuesta,
                'slot'   => $casilla,
                'mult'   => $multip,
                'premio' => $premio,
                't'      => time(),
            )), isset($_SESSION['plinko_hist']) && is_array($_SESSION['plinko_hist']) ? $_SESSION['plinko_hist'] : array()),
            0, 10
        );

        return array(
            'ok'            => true,
            'path'          => $path,
            'casilla'       => $casilla,
            'multiplicador' => $multip,
            'premio'        => $premio,
            'saldo'         => $saldo,
        );
    }

    /* Jugadas recientes de esta visita (panel lateral) */
    public static function getHistorial()
    {
        @session_start();
        return isset($_SESSION['plinko_hist']) && is_array($_SESSION['plinko_hist'])
                ? $_SESSION['plinko_hist'] : array();
    }

    /* Ultimas 5 casillas de esta visita para el mapa de calor superior */
    public static function getUltimasCasillas()
    {
        $hist = self::getHistorial();
        $out  = array();
        foreach ($hist as $h) {
            $out[] = (int) $h['slot'];
        }
        return array_slice($out, 0, 5);
    }
}
