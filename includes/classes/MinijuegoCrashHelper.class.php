<?php

/**
 * AstroIO - Minijuego CRASH de la Cueva Pirata (v2 - v7.45)
 *
 * CICLO AUTOMATICO GLOBAL compartido por todos los jugadores conectados:
 *
 *   1) FASE APUESTAS (7s): cuenta atras visible. Cada jugador puede apostar
 *      VARIAS VECES (cada apuesta es INDEPENDIENTE, no se suman: cada una
 *      se cobra o pierde por separado).
 *   2) FASE VUELO: la nave sale sola (nadie la lanza) y el multiplicador
 *      sube m(t) = exp(0.045 t). Los jugadores saltan (ABORDAR) cuando
 *      quieren: el grafico NUNCA se para por un salto, sigue subiendo
 *      hasta la explosion.
 *   3) FASE EXPLOTADA (8s): se ve el punto de explosion y el REGISTRO
 *      COMPLETO de la ronda (quien salto en que multiplicador y cuanto
 *      gano o perdio). Lo ven TODOS los jugadores que estuvieron.
 *   4) Vuelve a 1) automaticamente, y asi sucesivamente.
 *
 * El punto de explosion se decide en el SERVIDOR al crear la ronda y NO se
 * revela hasta que explota. Los saltos se cobran contra el RELOJ del
 * servidor (el cliente no manda el multiplicador: nada que falsificar).
 *
 * Tablas nuevas (se crean solas la primera vez):
 *   {p}crash_rounds - una fila por ronda global
 *   {p}crash_bets   - una fila por apuesta individual
 *
 *   game.php?page=minijuegocrash              -> vista
 *   game.php?page=minijuegocrash&mode=estado  -> AJAX: estado del ciclo (poll)
 *   game.php?page=minijuegocrash&mode=apostar -> AJAX: apuesta en fase apuestas
 *   game.php?page=minijuegocrash&mode=abordar -> AJAX: saltar una apuesta activa
 *   game.php?page=minijuegocrash&mode=abordartodo -> AJAX: saltar TODAS las apuestas
 *
 * v7.46: DIFICULTAD BALANCEABLE — gamedu_config crash_dificultad (def 95,
 * rango 30..300): <100 mas dificil, >100 mas facil. El punto de explosion
 * sigue siendo azar puro en cada ronda.
 *
 * @package AstroIO
 * @version 2.1 (v7.46)
 */

class MinijuegoCrashHelper
{
    const CAP_X100 = 10000;              /* explosion maxima 100.00x */
    const TAPUESTAS_DEF = 7;             /* segundos de fase de apuestas */
    const TRESULTADOS_DEF = 8;           /* segundos mostrando resultados */
    const DIFICULTAD_DEF = 95;           /* v7.46: factor de dificultad (un poco mas duro que 100 neutral) */
    const MAX_POR_JUGADOR = 10;          /* apuestas por jugador y ronda */
    const BORRADO = 86400;               /* limpieza de rondas > 24h */

    public static $APUESTAS = array(100, 500, 1000, 5000, 10000);

    private static $tablasListas = false;

    /* ============================================================
     * CONFIG
     * ============================================================ */

    private static function cfgInt($key, $def)
    {
        $row = Database::get()->selectSingle(
            "SELECT config_value FROM `".DB_PREFIX."gamedu_config`
             WHERE config_key = '".str_replace("'", '', $key)."' LIMIT 1"
        );
        return ($row === false || $row === null) ? $def : max(3, (int) $row['config_value']);
    }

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
     * TABLAS (se crean solas)
     * ============================================================ */

    public static function ensureTablas()
    {
        if (self::$tablasListas) {
            return;
        }
        $p = DB_PREFIX;
        Database::get()->nativeQuery(
            "CREATE TABLE IF NOT EXISTS `".$p."crash_rounds` (
              `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
              `bet_end` INT UNSIGNED NOT NULL,
              `launch_at` INT UNSIGNED NOT NULL DEFAULT 0,
              `crash_x100` INT UNSIGNED NOT NULL,
              `status` ENUM('apuestas','vuelo','explotada') NOT NULL DEFAULT 'apuestas',
              `created_at` INT UNSIGNED NOT NULL,
              PRIMARY KEY (`id`),
              KEY `st` (`status`, `created_at`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8;"
        );
        Database::get()->nativeQuery(
            "CREATE TABLE IF NOT EXISTS `".$p."crash_bets` (
              `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
              `round_id` INT UNSIGNED NOT NULL,
              `user_id` INT UNSIGNED NOT NULL,
              `username` VARCHAR(64) NOT NULL DEFAULT '',
              `amount` INT UNSIGNED NOT NULL,
              `cash_x100` INT UNSIGNED NOT NULL DEFAULT 0,
              `premio` INT NOT NULL DEFAULT 0,
              `status` ENUM('activa','cobrada','perdida') NOT NULL DEFAULT 'activa',
              `ts` INT UNSIGNED NOT NULL,
              PRIMARY KEY (`id`),
              KEY `ridx` (`round_id`, `status`),
              KEY `uidx` (`user_id`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8;"
        );
        self::$tablasListas = true;
    }

    /* ============================================================
     * CURVA Y PUNTO DE EXPLOSION (servidor, secreto)
     * ============================================================ */

    /* El cliente usa la misma curva; el server nunca la recibe del cliente */
    public static function tCrashSeg($x100)
    {
        return log(max(100, (int) $x100) / 100) / 0.045;
    }

    public static function multX100Ahora($round)
    {
        $t = max(0, time() - (int) $round['launch_at']);
        return (int) floor(100 * exp(0.045 * $t));
    }

    private static function tirarCrashX100()
    {
        $u = mt_rand() / mt_getrandmax();
        /* v7.46: el punto de explosion sigue siendo AZAR puro en cada ronda,
           pero escalado por la dificultad balanceable (crash_dificultad,
           def 95 = un poco mas duro que el 100 neutral; ver dificultad()) */
        $x100 = (int) floor((97.0 / max(0.0001, 1.0 - $u)) * (self::dificultad() / 100.0));
        if ($x100 < 100) {
            $x100 = 100; /* nunca menos de 1.00x */
        }
        return min(self::CAP_X100, $x100);
    }

    /* ============================================================
     * MAQUINA DE ESTADOS GLOBAL (lazy, con claim atomico por UPDATE)
     *   apuestas --(now>=bet_end)--> vuelo --(now>=tCrash)--> explotada
     *   explotada --(now>=tCrash+TRESULTADOS)--> nueva ronda apuestas
     * ============================================================ */

    private static function ultimaRonda()
    {
        return Database::get()->selectSingle(
            "SELECT * FROM `".DB_PREFIX."crash_rounds` ORDER BY id DESC LIMIT 1"
        );
    }

    private static function rondaPorId($id)
    {
        return Database::get()->selectSingle(
            "SELECT * FROM `".DB_PREFIX."crash_rounds` WHERE id = ".((int) $id)." LIMIT 1"
        );
    }

    /* creacion atomica: solo entra si NO hay ya una ronda de apuestas abierta
       (dos polls simultaneos en el momento del relevo no crean dos rondas) */
    private static function crearRonda()
    {
        $db = Database::get();
        $p  = DB_PREFIX;
        $now = time();
        $db->insert(
            "INSERT INTO `".$p."crash_rounds` (bet_end, launch_at, crash_x100, status, created_at)
             SELECT ".($now + self::tapuestas()).", 0, ".self::tirarCrashX100().", 'apuestas', ".$now."
             FROM DUAL
             WHERE NOT EXISTS (SELECT 1 FROM `".$p."crash_rounds` WHERE status = 'apuestas');"
        );
        return self::ultimaRonda();
    }

    public static function tapuestas()
    {
        return self::cfgInt('crash_apuestas_segs', self::TAPUESTAS_DEF);
    }

    public static function tresultados()
    {
        return self::cfgInt('crash_resultados_segs', self::TRESULTADOS_DEF);
    }

    /* v7.46 — DIFICULTAD BALANCEABLE (gamedu_config crash_dificultad).
       Porcentaje que escala el punto de explosion sorteado en cada ronda:
         - < 100 = MAS dificil (la nave peta antes, se pierde mas)
         - 100   = neutral (mismo reparto que antes)
         - > 100 = mas facil (rondas mas largas, se gana mas)
       El punto sigue siendo aleatorio: solo cambia la dificultad media,
       asi que el capitán puede ajustar el balance cuando quiera. */
    public static function dificultad()
    {
        return min(300, max(30, self::cfgInt('crash_dificultad', self::DIFICULTAD_DEF)));
    }

    private static function explotar($ronda)
    {
        $p = DB_PREFIX;
        /* saldar: las apuestas que no saltaron se pierden */
        Database::get()->query(
            "UPDATE `".$p."crash_bets` SET status = 'perdida', premio = 0
             WHERE round_id = ".((int) $ronda['id'])." AND status = 'activa';"
        );
    }

    /* avanza el ciclo hasta una fase coherente con el reloj del servidor */
    public static function procesar()
    {
        self::ensureTablas();
        $db  = Database::get();
        $p   = DB_PREFIX;
        $now = time();

        $r = self::ultimaRonda();
        if ($r === false || $r === null) {
            $r = self::crearRonda();
        }

        /* explotada -> nueva ronda cuando pasan los segundos de resultados */
        if ($r['status'] === 'explotada') {
            $finResult = (int) $r['launch_at'] + self::tCrashSeg($r['crash_x100']) + self::tresultados();
            if ($now >= $finResult) {
                $r = self::crearRonda();
            }
        }

        /* apuestas -> vuelo (la nave sale sola al agotarse el contador) */
        if ($r['status'] === 'apuestas' && $now >= (int) $r['bet_end']) {
            $db->query(
                "UPDATE `".$p."crash_rounds` SET status = 'vuelo', launch_at = ".((int) $r['bet_end'])."
                 WHERE id = ".((int) $r['id'])." AND status = 'apuestas';"
            );
            if ($db->rowCount() > 0) {
                $r = self::rondaPorId($r['id']);
            }
        }

        /* vuelo -> explotada (claim atomico: dos polls no explotan dos veces) */
        if ($r['status'] === 'vuelo') {
            $tCrash = (int) $r['launch_at'] + self::tCrashSeg($r['crash_x100']);
            if ($now >= $tCrash) {
                $db->query(
                    "UPDATE `".$p."crash_rounds` SET status = 'explotada'
                     WHERE id = ".((int) $r['id'])." AND status = 'vuelo';"
                );
                if ($db->rowCount() > 0) {
                    self::explotar($r);
                }
                $r = self::rondaPorId($r['id']);
            }
        }

        /* limpieza ligera (1% de las llamadas) */
        if (mt_rand(0, 99) === 0) {
            $db->query("DELETE FROM `".$p."crash_bets` WHERE ts < ".($now - self::BORRADO).";");
            $db->query("DELETE FROM `".$p."crash_rounds` WHERE created_at < ".($now - self::BORRADO).";");
        }

        return $r;
    }

    /* ============================================================
     * APOSTAR (solo en fase apuestas; varias por jugador, cada una suya)
     * ============================================================ */

    public static function apostar($userId, $username, $apuesta)
    {
        $ronda = self::procesar();
        $uid   = (int) $userId;
        $imp   = (int) $apuesta;

        if ($ronda === false || $ronda === null) {
            return array('ok' => false, 'error' => 'sin_ronda');
        }
        if ($ronda['status'] !== 'apuestas') {
            return array('ok' => false, 'error' => 'vuelo_iniciado');
        }
        if (time() >= (int) $ronda['bet_end']) {
            return array('ok' => false, 'error' => 'vuelo_iniciado');
        }
        if (!in_array($imp, self::$APUESTAS, true)) {
            return array('ok' => false, 'error' => 'bad_bet');
        }

        $db = Database::get();
        $p  = DB_PREFIX;

        $cnt = $db->selectSingle(
            "SELECT COUNT(*) AS c FROM `".$p."crash_bets`
             WHERE round_id = ".((int) $ronda['id'])." AND user_id = ".$uid." AND status = 'activa';",
            array(), 'c'
        );
        if ((int) $cnt >= self::MAX_POR_JUGADOR) {
            return array('ok' => false, 'error' => 'muchas_apuestas');
        }

        /* cobro atomico: solo baja si hay saldo suficiente */
        $db->query(
            "UPDATE `".$p."users`
             SET darkmatter = darkmatter - ".$imp."
             WHERE id = ".$uid." AND darkmatter >= ".$imp." LIMIT 1"
        );
        if ($db->rowCount() <= 0) {
            return array('ok' => false, 'error' => 'sin_saldo');
        }

        $db->insert(
            "INSERT INTO `".$p."crash_bets` (round_id, user_id, username, amount, status, ts)
             VALUES (".((int) $ronda['id']).", ".$uid.", '".addslashes((string) $username)."', ".$imp.", 'activa', ".time().");"
        );

        return array(
            'ok'     => true,
            'bet_id' => (int) $db->lastInsertId(),
            'amount' => $imp,
            'saldo'  => self::getSaldo($uid),
        );
    }

    /* ============================================================
     * ABORDAR (saltar una apuesta concreta durante el vuelo)
     * El multiplicador lo calcula el SERVIDOR con su reloj.
     * ============================================================ */

    public static function abordar($userId, $betId)
    {
        $ronda = self::procesar();
        $uid   = (int) $userId;
        $bid   = (int) $betId;
        $db    = Database::get();
        $p     = DB_PREFIX;

        if ($ronda === false || $ronda === null) {
            return array('ok' => false, 'error' => 'sin_ronda');
        }

        $bet = $db->selectSingle(
            "SELECT * FROM `".$p."crash_bets`
             WHERE id = ".$bid." AND user_id = ".$uid." LIMIT 1"
        );
        if ($bet === false || $bet === null || (int) $bet['round_id'] !== (int) $ronda['id']) {
            return array('ok' => false, 'error' => 'bet_extra');
        }
        if ($bet['status'] !== 'activa') {
            return array('ok' => false, 'error' => 'ya_cobrada');
        }
        if ($ronda['status'] !== 'vuelo') {
            /* la ronda ya exploto: esta apuesta ya quedo saldada como perdida */
            return array('ok' => false, 'error' => 'tarde', 'crash' => (int) $ronda['crash_x100'] / 100);
        }

        $x100 = self::multX100Ahora($ronda);
        if ($x100 >= (int) $ronda['crash_x100']) {
            return array('ok' => false, 'error' => 'tarde', 'crash' => (int) $ronda['crash_x100'] / 100);
        }

        $premio = (int) floor(((int) $bet['amount'] * $x100) / 100);

        /* claim atomico de la apuesta: un doble click solo cobra una vez */
        $db->query(
            "UPDATE `".$p."crash_bets`
             SET status = 'cobrada', cash_x100 = ".$x100.", premio = ".$premio."
             WHERE id = ".$bid." AND status = 'activa' LIMIT 1"
        );
        if ($db->rowCount() <= 0) {
            return array('ok' => false, 'error' => 'ya_cobrada');
        }

        if ($premio > 0) {
            $db->query(
                "UPDATE `".$p."users` SET darkmatter = darkmatter + ".$premio."
                 WHERE id = ".$uid." LIMIT 1"
            );
        }

        return array(
            'ok'     => true,
            'bet_id' => $bid,
            'amount' => (int) $bet['amount'],
            'multip' => $x100 / 100,
            'premio' => $premio,
            'saldo'  => self::getSaldo($uid),
        );
    }

    /* ============================================================
     * v7.46 — ABORDAR TODO: salta TODAS las apuestas activas del jugador
     * en esta ronda, al MISMO multiplicador (un solo instante del reloj
     * del servidor). Un solo claim atomico por lote.
     * ============================================================ */

    public static function abordarTodo($userId)
    {
        $ronda = self::procesar();
        $uid   = (int) $userId;
        $db    = Database::get();
        $p     = DB_PREFIX;

        if ($ronda === false || $ronda === null) {
            return array('ok' => false, 'error' => 'sin_ronda');
        }
        if ($ronda['status'] !== 'vuelo') {
            return array('ok' => false, 'error' => 'tarde', 'crash' => (int) $ronda['crash_x100'] / 100);
        }

        $x100 = self::multX100Ahora($ronda);
        if ($x100 >= (int) $ronda['crash_x100']) {
            return array('ok' => false, 'error' => 'tarde', 'crash' => (int) $ronda['crash_x100'] / 100);
        }

        $activas = $db->select(
            "SELECT id, amount FROM `".$p."crash_bets`
             WHERE round_id = ".((int) $ronda['id'])." AND user_id = ".$uid." AND status = 'activa';"
        );
        if (!is_array($activas) || count($activas) === 0) {
            return array('ok' => false, 'error' => 'sin_apuestas_activas');
        }

        $ids = array();
        foreach ($activas as $b) {
            $ids[] = (int) $b['id'];
        }
        $listaIds = implode(',', $ids);

        /* claim atomico del lote: el premio por fila es floor(amount * x100/100) */
        $db->query(
            "UPDATE `".$p."crash_bets`
             SET status = 'cobrada', cash_x100 = ".$x100.", premio = FLOOR(amount * ".$x100." / 100)
             WHERE id IN (".$listaIds.") AND status = 'activa';"
        );
        $cobradas = (int) $db->rowCount();

        $fila = $db->selectSingle(
            "SELECT COALESCE(SUM(premio), 0) AS t FROM `".$p."crash_bets`
             WHERE id IN (".$listaIds.") AND status = 'cobrada' AND cash_x100 = ".$x100.";",
            array(), 't'
        );
        $total = (int) $fila;

        if ($total > 0) {
            $db->query(
                "UPDATE `".$p."users` SET darkmatter = darkmatter + ".$total."
                 WHERE id = ".$uid." LIMIT 1"
            );
        }

        return array(
            'ok'           => true,
            'cobradas'     => $cobradas,
            'multip'       => $x100 / 100,
            'total_premio' => $total,
            'saldo'        => self::getSaldo($uid),
        );
    }

    /* ============================================================
     * ESTADO COMPLETO DEL CICLO (para el poll del cliente)
     * ============================================================ */

    public static function estado($userId)
    {
        $ronda = self::procesar();
        $uid   = (int) $userId;
        $db    = Database::get();
        $p     = DB_PREFIX;

        if ($ronda === false || $ronda === null) {
            return array('ok' => false, 'error' => 'sin_ronda');
        }

        $rid    = (int) $ronda['id'];
        $tCrash = (int) $ronda['launch_at'] + self::tCrashSeg($ronda['crash_x100']);

        $apuestas = $db->select(
            "SELECT id, user_id, username, amount, status, cash_x100, premio, ts
             FROM `".$p."crash_bets`
             WHERE round_id = ".$rid."
             ORDER BY ts ASC, id ASC LIMIT 200;"
        );

        $misJugadas = $db->select(
            "SELECT b.amount, b.status, b.cash_x100, b.premio, r.crash_x100
             FROM `".$p."crash_bets` b
             INNER JOIN `".$p."crash_rounds` r ON r.id = b.round_id
             WHERE b.user_id = ".$uid." AND b.status <> 'activa'
             ORDER BY b.id DESC LIMIT 8;"
        );

        $rondas = $db->select(
            "SELECT id, crash_x100, created_at
             FROM `".$p."crash_rounds`
             WHERE status = 'explotada'
             ORDER BY id DESC LIMIT 12;"
        );

        return array(
            'ok'          => true,
            'fase'        => $ronda['status'],
            'now'         => time(),
            'round_id'    => $rid,
            'bet_end'     => (int) $ronda['bet_end'],
            'launch_at'   => (int) $ronda['launch_at'],
            'tapuestas'   => self::tapuestas(),
            'tresultados' => self::tresultados(),
            /* el punto de explosion SOLO se revela cuando ya exploto */
            'crash'       => $ronda['status'] === 'explotada' ? (int) $ronda['crash_x100'] / 100 : 0,
            'mult_x100'   => $ronda['status'] === 'vuelo' ? min(self::multX100Ahora($ronda), (int) $ronda['crash_x100'] - 1) : 0,
            'fin_result'  => $ronda['status'] === 'explotada' ? $tCrash + self::tresultados() : 0,
            'apuestas'    => is_array($apuestas) ? $apuestas : array(),
            'mis_jugadas' => is_array($misJugadas) ? $misJugadas : array(),
            'rondas'      => is_array($rondas) ? $rondas : array(),
            'max_bets'    => self::MAX_POR_JUGADOR,
            'saldo'       => self::getSaldo($uid),
        );
    }
}
