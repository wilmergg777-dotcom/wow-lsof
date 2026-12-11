<?php
/**
 * WarProcessor - Cron del sistema de Guerra WAR
 * AstroIO v1.0
 *
 * Procesa batallas terminadas y expiradas.
 * Llamado desde ShowOverviewPage cada 5 minutos.
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';
require_once 'includes/classes/WarCombatHelper.class.php';
require_once 'includes/classes/WarClimatesHelper.class.php';
require_once 'includes/classes/WarShopHelper.class.php';
require_once 'includes/classes/WarCardsHelper.class.php';

class WarProcessor
{
    private static function prefix() { return DB_PREFIX; }
    private static function db()     { return Database::get(); }

    /**
     * Punto de entrada — se llama desde ShowOverviewPage.
     */
    public static function process()
    {
        self::processFinished();
        self::processExpired();
    }

    // ============================================================
    // FINALIZAR BATALLAS QUE YA CUMPLIERON SU TIEMPO
    // ============================================================

    public static function processFinished()
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        $rows = self::db()->select(
            "SELECT * FROM `{$p}war_battles`
             WHERE `estado` = 'en_curso' AND `fin` <= {$now}"
        );
        if (!$rows) return 0;

        $total = 0;
        foreach ($rows as $battle) {
            if (self::finalizeBattle($battle)) $total++;
        }
        return $total;
    }

    // ============================================================
    // FINALIZAR UNA BATALLA
    // ============================================================

    private static function finalizeBattle($battle)
    {
        $p      = self::prefix();
        $db     = self::db();
        $warId  = (int)$battle['id'];

        // v7.42 — RECLAMO ATOMICO (transaccion + FOR UPDATE, sin cambiar el
        // ENUM de estado): dos requests simultaneos (dos overviews disparan
        // process()) finalizaron la MISMA batalla dos veces -> dobles
        // puntos/cofres/cartas y dobles devoluciones. El primero toma el LOCK
        // de la fila y ve 'en_curso'; el segundo ve otro estado y sale limpio.
        $pdo = $db->getHandle();
        try {
            $pdo->beginTransaction();
            $row = $db->nativeQuery(
                "SELECT estado FROM `{$p}war_battles` WHERE `id` = {$warId} FOR UPDATE"
            );
            if (empty($row) || !isset($row[0]['estado']) || $row[0]['estado'] !== 'en_curso') {
                $pdo->rollBack();
                return false;
            }
            self::_finalizeBattleLocked($battle);
            $pdo->commit();
        } catch (Exception $e) {
            try { $pdo->rollBack(); } catch (Exception $e2) { }
            return false;
        }
        return true;
    }

    /** Cuerpo de la finalizacion, llamado CON el lock de la batalla tomado. */
    private static function _finalizeBattleLocked($battle)
    {
        $p      = self::prefix();
        $db     = self::db();
        $warId  = (int)$battle['id'];

        // 1) Cargar participantes
        $parts = $db->select(
            "SELECT * FROM `{$p}war_participants` WHERE `battle_id` = {$warId}"
        );
        if (!$parts) $parts = array();

        $atkId = (int)$battle['atacante_id'];
        $defId = (int)$battle['defensor_id'];

        $navesA = array(); $defA = array();
        $navesD = array(); $defD = array();

        $participantes = array();

        foreach ($parts as $p) {
            $uid      = (int)$p['user_id'];
            $pAlly    = (int)$p['alliance_id'];
            $naves    = json_decode($p['naves_json'],    true);
            $defs     = json_decode($p['defensas_json'], true);
            if (!is_array($naves)) $naves = array();
            if (!is_array($defs))  $defs  = array();

            // v7.42 — MERGE por usuario: un jugador puede enviar flota VARIAS
            // veces a la misma guerra (cada envio es una fila). Antes este
            // array SOBREESCRIBIA el envio anterior: el peso, los puntos y la
            // DEVOLUCION de supervivientes contaban SOLO el ultimo envio y las
            // naves de los envios anteriores se PERDIAN.
            if (isset($participantes[$uid])) {
                foreach ($naves as $k => $c) {
                    $participantes[$uid]['naves'][$k] = (isset($participantes[$uid]['naves'][$k]) ? $participantes[$uid]['naves'][$k] : 0) + (int)$c;
                }
                foreach ($defs as $k => $c) {
                    $participantes[$uid]['defensas'][$k] = (isset($participantes[$uid]['defensas'][$k]) ? $participantes[$uid]['defensas'][$k] : 0) + (int)$c;
                }
            } else {
                $participantes[$uid] = array(
                    'user_id'   => $uid,
                    'alliance'  => $pAlly,
                    'naves'     => $naves,
                    'defensas'  => $defs,
                );
            }

            if ($pAlly === $atkId) {
                foreach ($naves as $k => $c) $navesA[$k] = (isset($navesA[$k]) ? $navesA[$k] : 0) + (int)$c;
                foreach ($defs  as $k => $c) $defA[$k]   = (isset($defA[$k])   ? $defA[$k]   : 0) + (int)$c;
            } elseif ($pAlly === $defId) {
                foreach ($naves as $k => $c) $navesD[$k] = (isset($navesD[$k]) ? $navesD[$k] : 0) + (int)$c;
                foreach ($defs  as $k => $c) $defD[$k]   = (isset($defD[$k])   ? $defD[$k]   : 0) + (int)$c;
            }
        }

        // 2) Simular (con el ID de batalla para aplicar los bonos WAR:
        //    cartas equipadas, potenciadores y Cofre de Alianza)
        $result = WarCombatHelper::simulate(
            $navesA, $defA,
            $navesD, $defD,
            $battle['clima_key'],
            $atkId, $defId,
            $warId
        );

        // 3) Guardar resultado
        $rondasJson  = json_encode($result['rondas']);
        $bajasAJson  = json_encode($result['bajas_totales_atacante']);
        $bajasDJson  = json_encode($result['bajas_totales_defensor']);
        $resFinal    = $result['resultado'];

        $db->query(
            "UPDATE `{$p}war_battles`
             SET `estado` = 'finalizada',
                 `resultado_final` = '".addslashes($resFinal)."',
                 `rondas_json` = '".addslashes($rondasJson)."',
                 `bajas_atacante_json` = '".addslashes($bajasAJson)."',
                 `bajas_defensor_json` = '".addslashes($bajasDJson)."'
             WHERE `id` = {$warId}"
        );

        // 4) Repartir puntos a los participantes
        self::repartirPuntos($result, $participantes, $atkId, $defId, $warId);

        // 4b) Cofres de guerra: la alianza vencedora para todos y la
        //     perdedora solo a los 2 mayores aportes (war_chests)
        self::repartirCofres($result, $participantes, $atkId, $defId, $warId);

        // 4c) Cartas de Heroe: probabilidad configurable de la temporada
        //     (solo con temporada activa, lo valida WarCardsHelper)
        self::repartirCartas($participantes, $warId);

        // 4d) Potenciadores y Cofre de Alianza: se consumen en esta guerra
        WarShopHelper::marcarBonosUsados(
            $warId,
            array_keys($participantes),
            array($atkId, $defId)
        );

        // 5) Devolver supervivientes a cada jugador
        self::devolverSupervivientes($result, $participantes, $atkId, $defId);

        // 6) Log
        WarHelper::log(0, 'battle_finished',
            "Batalla #{$warId} finalizada: {$resFinal}", $warId);

        return true;
    }

    // ============================================================
    // REPARTIR PUNTOS (D1: un mismo reparto alimenta las dos monedas)
    // ============================================================

    private static function repartirPuntos($result, $participantes, $atkId, $defId, $warId)
    {
        $res = $result['resultado'];

        // Config de la temporada (editables en el panel admin WAR)
        $s = WarHelper::getSeason();
        $multVictoria  = isset($s['multiplicador_victoria']) ? (int)$s['multiplicador_victoria'] : 100;
        $multEmpate    = isset($s['multiplicador_empate'])   ? (int)$s['multiplicador_empate']   : 50;
        $multDerrota   = isset($s['multiplicador_derrota'])  ? (int)$s['multiplicador_derrota']  : 25;
        $factorMonedas = isset($s['factor_monedas'])        ? (int)$s['factor_monedas']         : 50;
        $basePart      = isset($s['base_participacion'])    ? (int)$s['base_participacion']     : 2;
        $maxPts        = isset($s['max_puntos_guerra'])     ? (int)$s['max_puntos_guerra']      : 20;

        // Puntos de cada bando por bajas infligidas al enemigo
        $bajasA = $result['bajas_totales_atacante']; // bajas QUE SUFRIO el atacante
        $bajasD = $result['bajas_totales_defensor'];
        $ptsAtacante = self::calcularPuntosBajas($bajasD);
        $ptsDefensor = self::calcularPuntosBajas($bajasA);

        // Bonificacion por victoria (+5 al bando ganador)
        if ($res === 'victoria_atacante') {
            $ptsAtacante += 5;
        } elseif ($res === 'victoria_defensor') {
            $ptsDefensor += 5;
        }

        // Resultado escalonado: victoria 100%, empate 50%, derrota 25%
        if ($res === 'victoria_atacante') {
            $ptsAtacante = (int)floor($ptsAtacante * $multVictoria / 100);
            $ptsDefensor = (int)floor($ptsDefensor * $multDerrota / 100);
        } elseif ($res === 'victoria_defensor') {
            $ptsDefensor = (int)floor($ptsDefensor * $multVictoria / 100);
            $ptsAtacante = (int)floor($ptsAtacante * $multDerrota / 100);
        } else {
            $ptsAtacante = (int)floor($ptsAtacante * $multEmpate / 100);
            $ptsDefensor = (int)floor($ptsDefensor * $multEmpate / 100);
        }

        // Peso de aporte de cada participante (naves + defensas segun pesos WAR)
        $bandA = array();
        $bandD = array();
        foreach ($participantes as $uid => $data) {
            $peso = 0;
            foreach ($data['naves'] as $col => $c) {
                if (isset(WarHelper::$PESOS_NAVES[$col])) {
                    $peso += WarHelper::$PESOS_NAVES[$col] * (int)$c;
                } elseif (isset(WarHelper::$PESOS_DEFENSAS[$col])) {
                    $peso += WarHelper::$PESOS_DEFENSAS[$col] * (int)$c;
                }
            }
            foreach ($data['defensas'] as $col => $c) {
                if (isset(WarHelper::$PESOS_DEFENSAS[$col])) {
                    $peso += WarHelper::$PESOS_DEFENSAS[$col] * (int)$c;
                } elseif (isset(WarHelper::$PESOS_NAVES[$col])) {
                    $peso += WarHelper::$PESOS_NAVES[$col] * (int)$c;
                }
            }
            $fila = array('uid' => (int)$uid, 'peso' => $peso);
            if ($data['alliance'] === $atkId) {
                $bandA[] = $fila;
            } elseif ($data['alliance'] === $defId) {
                $bandD[] = $fila;
            }
        }

        self::asignarReparto($bandA, $ptsAtacante, $warId, $basePart, $maxPts, $factorMonedas, $atkId);
        self::asignarReparto($bandD, $ptsDefensor, $warId, $basePart, $maxPts, $factorMonedas, $defId);
    }

    /**
     * D1: reparto ponderado por el aporte real de cada jugador.
     * - Todo participante que envio algo cobra la base (base_participacion).
     * - El resto del premio del bando se reparte proporcional al peso
     *   enviado: quien mas naves envia y mas destruye (via pesos) gana mas.
     * - Un mismo reparto alimenta las dos monedas: por cada Punto War se
     *   generan factor_monedas% en Monedas de Guerra (default 50%).
     */
    private static function asignarReparto($band, $ptsEquipo, $warId, $basePart, $maxPts, $factorMonedas, $allianceId = 0)
    {
        if (empty($band)) return;

        $sumaPesos = 0;
        foreach ($band as $b) $sumaPesos += (int)$b['peso'];

        foreach ($band as $b) {
            $uid  = (int)$b['uid'];
            $peso = (int)$b['peso'];

            if ($sumaPesos > 0 && $ptsEquipo > $basePart) {
                $extra = (int)floor((($ptsEquipo - $basePart) * $peso) / $sumaPesos);
            } else {
                $extra = 0;
            }

            $puntos = $basePart + $extra;
            if ($puntos > $maxPts) $puntos = $maxPts;
            $monedas = (int)floor($puntos * $factorMonedas / 100);

            if ($puntos > 0)  WarHelper::addPoints($uid, $puntos);
            if ($monedas > 0) WarShopHelper::addMonedas($uid, $monedas);
            if ($peso > 0)    self::setPesoAporte($uid, $peso);

            // Resultado individual de la batalla (Reporte 3D, tabla general)
            self::registrarResultado($warId, $uid, $allianceId, $peso, $puntos, $monedas);

            WarHelper::log($uid, 'war_points_earned',
                "Gano {$puntos} pts y {$monedas} monedas en batalla #{$warId} (peso {$peso})", $warId);
        }
    }

    /** Guarda el resultado individual de la batalla (idempotente). */
    private static function registrarResultado($battleId, $userId, $allianceId, $peso, $puntos, $monedas)
    {
        $p = self::prefix();
        $allianceId = (int)$allianceId;
        self::db()->query(
            "INSERT INTO `{$p}war_battle_results`
                (`battle_id`, `user_id`, `alliance_id`, `peso`, `puntos`, `monedas`, `cofres`, `carta`)
             VALUES
                ({$battleId}, {$userId}, {$allianceId}, {$peso}, {$puntos}, {$monedas}, 0, '')
             ON DUPLICATE KEY UPDATE
                `peso` = VALUES(`peso`), `puntos` = VALUES(`puntos`), `monedas` = VALUES(`monedas`)"
        );
    }

    /** Acumula el peso de aporte del jugador en war_points (para el ranking). */
    private static function setPesoAporte($userId, $peso)
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        WarHelper::getUserPoints($userId);
        self::db()->query(
            "UPDATE `{$p}war_points`
             SET `peso_aporte` = `peso_aporte` + {$peso}, `updated_at` = {$now}
             WHERE `user_id` = {$userId}"
        );
    }

    // ============================================================
    // COFRES DE GUERRA AL FINALIZAR (war_chests tipos I-VII)
    // ============================================================

    private static function repartirCofres($result, $participantes, $atkId, $defId, $warId)
    {
        if (!class_exists('WarShopHelper')) return;
        $res = $result['resultado'];

        $ganador  = 0;
        $perdedor = 0;
        if ($res === 'victoria_atacante') {
            $ganador  = $atkId;
            $perdedor = $defId;
        } elseif ($res === 'victoria_defensor') {
            $ganador  = $defId;
            $perdedor = $atkId;
        }

        // La alianza vencedora: cofre (tipo II-IV) para todos sus participantes
        $tiposGanador = array('II', 'III', 'IV');
        foreach ($participantes as $uid => $data) {
            if ($ganador > 0 && (int)$data['alliance'] === $ganador) {
                $tipo = $tiposGanador[array_rand($tiposGanador)];
                WarShopHelper::addCofre((int)$uid, $tipo, $warId);
                self::sumarResultado($warId, (int)$uid, 1);
            }
        }

        // El bando perdedor: cofre tipo I a los 2 mayores aportes
        if ($perdedor > 0) {
            $band = array();
            foreach ($participantes as $uid => $data) {
                if ((int)$data['alliance'] !== $perdedor) continue;
                $total = array_sum($data['naves']) + array_sum($data['defensas']);
                $band[] = array('uid' => (int)$uid, 'naves' => $total);
            }
            usort($band, function($a, $b) { return $b['naves'] - $a['naves']; });
            $cuenta = 0;
            foreach ($band as $b) {
                if ($cuenta >= 2 || $b['naves'] <= 0) break;
                WarShopHelper::addCofre($b['uid'], 'I', $warId);
                self::sumarResultado($warId, $b['uid'], 1);
                $cuenta++;
            }
        }
    }

    /** Suma una cantidad (cofres) en el resultado individual de la batalla. */
    private static function sumarResultado($battleId, $userId, $cantidad)
    {
        $p = self::prefix();
        self::db()->query(
            "UPDATE `{$p}war_battle_results` SET `cofres` = `cofres` + " . (int)$cantidad . "
             WHERE `battle_id` = " . (int)$battleId . " AND `user_id` = " . (int)$userId
        );
    }

    // ============================================================
    // CARTAS DE HEROE AL FINALIZAR (probabilidad de la temporada)
    // ============================================================

    private static function repartirCartas($participantes, $warId)
    {
        if (!class_exists('WarCardsHelper')) return;
        if (!WarHelper::seasonActive()) return;

        $s = WarHelper::getSeason();
        $prob = isset($s['prob_cartas']) ? max(0, min(100, (int)$s['prob_cartas'])) : 10;
        if ($prob <= 0) return;

        foreach ($participantes as $uid => $data) {
            $carta = WarCardsHelper::maybeGrantRandom((int)$uid, $prob);
            if (!empty($carta)) {
                // Registrar la carta en el resultado individual (Reporte 3D)
                $p      = self::prefix();
                $codigo = addslashes((string)$carta['codigo']);
                self::db()->query(
                    "UPDATE `{$p}war_battle_results` SET `carta` = '{$codigo}'
                     WHERE `battle_id` = " . (int)$warId . " AND `user_id` = " . (int)$uid
                );
            }
        }
    }

    private static function calcularPuntosBajas($bajas)
    {
        $pts = 0;
        if (!is_array($bajas)) return 0;
        foreach ($bajas as $unidad => $cantidad) {
            $cantidad = (int)$cantidad;
            if ($cantidad <= 0) continue;
            if (isset(WarHelper::$PESOS_NAVES[$unidad])) {
                $pts += WarHelper::$PESOS_NAVES[$unidad] * $cantidad;
            } elseif (isset(WarHelper::$PESOS_DEFENSAS[$unidad])) {
                $pts += WarHelper::$PESOS_DEFENSAS[$unidad] * $cantidad;
            }
        }
        // Reducir escala (1000 -> 1 punto)
        return (int)floor($pts / 1000);
    }

    // ============================================================
    // DEVOLVER SUPERVIVIENTES A LOS JUGADORES
    // ============================================================

    private static function devolverSupervivientes($result, $participantes, $atkId, $defId)
    {
        $p  = self::prefix();
        $db = self::db();

        $supA = $result['supervivientesA'];
        $supD = $result['supervivientesD'];

        // v7.42 — ratio de supervivencia POR BANDO: supervivientes del bando /
        // unidades enviadas por el bando. El calculo viejo (supBando /
        // supTOTALES de los DOS bandos) devolvia naves de la nada cuando el
        // enemigo perdio mucho, y se comia supervivientes legitimos al reves.
        $enviadosBanda = array('A' => 0, 'D' => 0);
        foreach ($participantes as $uid => $data) {
            $suma = 0;
            foreach ($data['naves'] as $k => $c)    $suma += (int)$c;
            foreach ($data['defensas'] as $k => $c) $suma += (int)$c;
            if ((int)$data['alliance'] === $atkId) $enviadosBanda['A'] += $suma;
            else                                   $enviadosBanda['D'] += $suma;
        }

        foreach ($participantes as $uid => $data) {
            $uid   = (int)$uid;
            $pAlly = (int)$data['alliance'];

            $navesEnviadas    = $data['naves'];
            $defensasEnviadas = $data['defensas'];

            // Factor de supervivencia por bando
            $totalEnviado = array_sum($navesEnviadas) + array_sum($defensasEnviadas);
            if ($totalEnviado <= 0) continue;

            if ($pAlly === $atkId) {
                $supBanda      = array_sum($supA);
                $enviadosBando = $enviadosBanda['A'];
            } else {
                $supBanda      = array_sum($supD);
                $enviadosBando = $enviadosBanda['D'];
            }
            $ratio = ($enviadosBando > 0) ? ($supBanda / $enviadosBando) : 0;
            if ($ratio < 0) $ratio = 0;
            if ($ratio > 1) $ratio = 1;

            // Devolver proporcionalmente segun lo enviado
            $row = $db->selectSingle(
                "SELECT `id_planet` FROM `{$p}users` WHERE `id` = {$uid} LIMIT 1"
            );
            $planetId = !empty($row['id_planet']) ? (int)$row['id_planet'] : 0;
            if ($planetId <= 0) continue;

            $planet = $db->selectSingle(
                "SELECT * FROM `{$p}planets` WHERE `id` = {$planetId} LIMIT 1"
            );
            if (!$planet) continue;

            $updates = array();
            foreach ($navesEnviadas as $col => $cant) {
                $dev = (int)floor((int)$cant * $ratio);
                if ($dev > 0) {
                    $updates[] = "`{$col}` = `{$col}` + {$dev}";
                }
            }
            foreach ($defensasEnviadas as $col => $cant) {
                $dev = (int)floor((int)$cant * $ratio);
                if ($dev > 0) {
                    $updates[] = "`{$col}` = `{$col}` + {$dev}";
                }
            }

            if (!empty($updates)) {
                $sql = "UPDATE `{$p}planets` SET " . implode(', ', $updates) . " WHERE `id` = {$planetId}";
                $db->query($sql);
            }
        }
    }

    // ============================================================
    // EXPIRAR BATALLAS PENDIENTES (>48h sin empezar)
    // ============================================================

    public static function processExpired()
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        // Batallas en_curso viejas sin participantes durante 48h -> cancelar
        $rows = self::db()->select(
            "SELECT * FROM `{$p}war_battles`
             WHERE `estado` = 'en_curso'
               AND `created_at` > 0
               AND `created_at` < " . ($now - 172800)
        );
        if (!$rows) return 0;

        $total = 0;
        foreach ($rows as $b) {
            $battleId = (int)$b['id'];
            // Si tiene participantes, ya no es "abandonada"
            $cnt = self::db()->selectSingle(
                "SELECT COUNT(*) AS c FROM `{$p}war_participants`
                 WHERE `battle_id` = {$battleId}"
            );
            if (!empty($cnt) && (int)$cnt['c'] > 0) continue;

            // v7.42 — guard de estado: sin el AND estado='en_curso' esta
            // cancelacion podia PISAR una batalla ya finalizada (carrera con
            // processFinished) y sus participantes perdian lo enviado.
            self::db()->query(
                "UPDATE `{$p}war_battles`
                 SET `estado` = 'cancelada',
                     `resultado_final` = 'cancelada'
                 WHERE `id` = {$battleId} AND `estado` = 'en_curso'"
            );
            WarHelper::log(0, 'battle_cancelled',
                "Batalla #{$battleId} cancelada por inactividad", $battleId);
            $total++;
        }
        return $total;
    }
}