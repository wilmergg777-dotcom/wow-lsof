<?php
/**
 * WarHelper - Sistema de Guerra WAR
 * AstroIO v1.0
 *
 * v6: anadido getPlayerPlanetsWithShips() y registerParticipant()
 *     para el tab "Enviar Flotas".
 *
 * Notas del fork:
 *  - query() no acepta :params -> inyeccion directa
 *  - escape() no existe -> addslashes() nativo
 *  - columna de alianza es 'ally_name' (no 'alliance_name')
 *  - campo de rango es 'ally_rank_id' en uni1_users
 */

if (!defined('MODE')) { die('Hacking attempt'); }

class WarHelper
{
    // ============ CONFIGURACION ============
    const MIN_MIEMBROS_ALIANZA = 3;
    const MAX_PUNTOS_GUERRA    = 20;
    const DURACION_DEFAULT     = 7;
    const MAX_RONDAS           = 10;
    const MAX_RIVALES_MOSTRAR  = 4;

    public static $PESOS_NAVES = array(
        'small_ship_cargo' => 18,
        'big_ship_cargo'   => 36,
        'light_hunter'     => 30,
        'heavy_hunter'     => 60,
        'crusher'          => 120,
        'battle_ship'      => 240,
        'bomber_ship'      => 360,
        'destructor'       => 480,
        'death_star'       => 12000,
        'recycler'         => 48,
        'spy_sonde'        => 6,
        'solar_satelit'    => 12,
    );

    public static $PESOS_DEFENSAS = array(
        'misil_launcher'          => 80,
        'small_laser'             => 100,
        'big_laser'               => 250,
        'ionic_canyon'            => 150,
        'gauss_canyon'            => 1100,
        'buster_canyon'           => 3000,
        'small_protection_shield' => 1,
        'big_protection_shield'   => 1,
    );

    // ============ PREFIJO / DB ============
    private static function prefix()
    {
        return defined('DB_PREFIX') ? DB_PREFIX : 'uni1_';
    }

    private static function db()
    {
        return Database::get();
    }

    // Escapa un string para uso directo en SQL (fallback nativo)
    private static function esc($s)
    {
        return addslashes((string)$s);
    }

    // ============================================================
    // TEMPORADA
    // ============================================================

    public static function getSeason()
    {
        $p = self::prefix();
        $row = self::db()->selectSingle(
            "SELECT * FROM `" . $p . "war_seasons` WHERE `id` = 1 LIMIT 1"
        );
        if (empty($row)) {
            $now = (int)TIMESTAMP;
            self::db()->query(
                "INSERT INTO `" . $p . "war_seasons` (`id`, `duracion_horas`, `duracion_batalla_horas`, `cooldown_horas`, `updated_at`) VALUES (1, 7, 7, 7, " . $now . ")"
            );
            $row = self::db()->selectSingle(
                "SELECT * FROM `" . $p . "war_seasons` WHERE `id` = 1 LIMIT 1"
            );
        }

        // Estado automatico: pausa vencida se reanuda sola y la temporada
        // vencida se cierra sola abriendo la ventana de canje (3 dias).
        if (!empty($row)) {
            $row = self::autoEstado($row);
        }
        return $row ? $row : array();
    }

    /**
     * Estado automatico de la temporada (idempotente y barato):
     *  - Pausa vencida -> reanuda sola y desplaza la fecha de fin para no
     *    perder tiempo de temporada.
     *  - Temporada vencida -> se cierra sola y abre la ventana de canje
     *    (canje_dias, default 3) para canjear los Puntos War por NTX-20.
     */
    private static function autoEstado($s)
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        // 1) Pausa con fecha de reanudacion vencida
        if (!empty($s['pausada']) && !empty($s['pausada_hasta']) && $now >= (int)$s['pausada_hasta']) {
            $extra = 0;
            if (!empty($s['pausa_inicio'])) {
                $extra = max(0, (int)$s['pausada_hasta'] - (int)$s['pausa_inicio']);
            }
            $sql = "UPDATE `" . $p . "war_seasons` SET `pausada` = 0, `pausa_inicio` = NULL, `pausada_hasta` = NULL, `updated_at` = " . $now;
            if ($extra > 0 && !empty($s['fecha_fin']) && isset($s['estado']) && $s['estado'] === 'activa') {
                $sql .= ", `fecha_fin` = `fecha_fin` + " . $extra;
                $s['fecha_fin'] = (int)$s['fecha_fin'] + $extra;
            }
            $sql .= " WHERE `id` = 1";
            self::db()->query($sql);
            $s['pausada'] = 0;
            $s['pausada_hasta'] = null;
            self::log(0, 'season_auto_resumed', 'Temporada reanudada automaticamente (pausa de ' . $extra . ' s)');
        }

        // 2) Temporada vencida -> cierre automatico + ventana de canje
        if (isset($s['estado']) && $s['estado'] === 'activa'
            && empty($s['pausada'])
            && !empty($s['fecha_fin']) && $now >= (int)$s['fecha_fin']) {

            $canjeDias = isset($s['canje_dias']) ? max(1, (int)$s['canje_dias']) : 3;
            $canjeFin  = (int)$s['fecha_fin'] + ($canjeDias * 86400);
            $nombre    = self::esc(isset($s['nombre_temporada']) ? $s['nombre_temporada'] : '');
            $inicio    = (int)(isset($s['fecha_inicio']) ? $s['fecha_inicio'] : $now);

            self::db()->query(
                "INSERT INTO `" . $p . "war_history` (`nombre`, `inicio`, `fin`, `estado_final`, `created_at`)
                 VALUES ('" . $nombre . "', " . $inicio . ", " . (int)$s['fecha_fin'] . ", 'cerrada_automatica', " . $now . ")"
            );
            self::db()->query(
                "UPDATE `" . $p . "war_seasons`
                 SET `estado` = 'sin_temporada', `retiros_habilitados` = 1, `canje_fin` = " . $canjeFin . ", `updated_at` = " . $now . "
                 WHERE `id` = 1"
            );
            $s['estado'] = 'sin_temporada';
            $s['retiros_habilitados'] = 1;
            $s['canje_fin'] = $canjeFin;
            self::log(0, 'season_auto_closed', 'Temporada cerrada automaticamente; canje abierto hasta ' . $canjeFin);
        }

        return $s;
    }

    public static function seasonActive()
    {
        $s = self::getSeason();
        if (empty($s))                         return false;
        if (($s['estado'] !== 'activa'))       return false;
        if (!empty($s['pausada']))             return false;
        if (empty($s['fecha_fin']))            return false;
        return TIMESTAMP < (int)$s['fecha_fin'];
    }

    public static function seasonTimeLeft()
    {
        $s = self::getSeason();
        if (empty($s['fecha_fin'])) return 0;
        return max(0, (int)$s['fecha_fin'] - (int)TIMESTAMP);
    }

    /**
     * Activa la temporada con las 3 duraciones configurables.
     *
     * @param string $nombre       Nombre de la temporada
     * @param int    $horas        Duracion de la temporada en horas (1 a 840 = 35 dias)
     * @param int    $durBatalla   Duracion de cada batalla en horas (default 7)
     * @param int    $cooldown     Cooldown entre guerras por alianza (default 7)
     */
    public static function activateSeason($nombre, $horas, $durBatalla = 7, $cooldown = 7)
    {
        $p          = self::prefix();
        $now        = (int)TIMESTAMP;
        $h          = max(1, min(840, (int)$horas));           // max 35 dias = 840h
        $durBatalla = max(1, min(168, (int)$durBatalla));      // max 7 dias
        $cooldown   = max(0, min(168, (int)$cooldown));        // max 7 dias
        $fin        = $now + ($h * 3600);
        $nombre     = self::esc($nombre);

        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_seasons` SET `estado` = 'activa', `pausada` = 0, `nombre_temporada` = '" . $nombre . "', `duracion_horas` = " . $h . ", `duracion_batalla_horas` = " . $durBatalla . ", `cooldown_horas` = " . $cooldown . ", `fecha_inicio` = " . $now . ", `fecha_fin` = " . $fin . ", `retiros_habilitados` = 0, `updated_at` = " . $now . " WHERE `id` = 1"
        );
    }

    public static function closeSeason()
    {
        $p   = self::prefix();
        $s   = self::getSeason();
        $now = (int)TIMESTAMP;

        $nombre = self::esc(isset($s['nombre_temporada']) ? $s['nombre_temporada'] : '');
        $inicio = (int)(isset($s['fecha_inicio']) ? $s['fecha_inicio'] : $now);

        self::db()->query(
            "INSERT INTO `" . $p . "war_history` (`nombre`, `inicio`, `fin`, `estado_final`, `created_at`) VALUES ('" . $nombre . "', " . $inicio . ", " . $now . ", 'cerrada_por_admin', " . $now . ")"
        );

        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_seasons` SET `estado` = 'sin_temporada', `pausada` = 0, `retiros_habilitados` = 1, `fecha_fin` = NULL, `updated_at` = " . $now . " WHERE `id` = 1"
        );
    }

    /**
     * Pausa la temporada. Con $hasta (> ahora) se reanuda sola en ese
     * momento; al reanudarse la fecha de fin se desplaza para no perder
     * tiempo de temporada.
     *
     * @param int $hasta Timestamp de reanudacion automatica (0 = indefinida)
     */
    public static function pauseSeason($hasta = 0)
    {
        $p     = self::prefix();
        $now   = (int)TIMESTAMP;
        $hasta = (int)$hasta;

        if ($hasta > $now) {
            return (bool)self::db()->query(
                "UPDATE `" . $p . "war_seasons` SET `pausada` = 1, `pausa_inicio` = " . $now . ", `pausada_hasta` = " . $hasta . ", `updated_at` = " . $now . " WHERE `id` = 1"
            );
        }
        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_seasons` SET `pausada` = 1, `pausa_inicio` = " . $now . ", `pausada_hasta` = NULL, `updated_at` = " . $now . " WHERE `id` = 1"
        );
    }

    public static function resumeSeason()
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        // El tiempo pausado se compensa desplazando la fecha de fin
        $s = self::db()->selectSingle(
            "SELECT `estado`, `fecha_fin`, `pausa_inicio` FROM `" . $p . "war_seasons` WHERE `id` = 1 LIMIT 1"
        );
        $extra = 0;
        if (!empty($s) && !empty($s['pausa_inicio'])) {
            $extra = max(0, $now - (int)$s['pausa_inicio']);
        }

        $sql = "UPDATE `" . $p . "war_seasons` SET `pausada` = 0, `pausa_inicio` = NULL, `pausada_hasta` = NULL";
        if ($extra > 0 && !empty($s['fecha_fin']) && isset($s['estado']) && $s['estado'] === 'activa') {
            $sql .= ", `fecha_fin` = `fecha_fin` + " . $extra;
        }
        $sql .= ", `updated_at` = " . $now . " WHERE `id` = 1";

        return (bool)self::db()->query($sql);
    }

    // ============================================================
    // VENTANA DE CANJE (Puntos War -> NTX-20)
    // ============================================================

    /**
     * La ventana de canje esta abierta: temporada terminada (o cerrada por
     * el admin) y aun dentro de los canje_dias (default 3, ampliables por
     * el admin). Al empezar una temporada nueva el boton desaparece solo.
     */
    public static function canjeDisponible()
    {
        $s = self::getSeason();
        if (empty($s))                              return false;
        if (self::seasonActive())                   return false;
        if (empty($s['retiros_habilitados']))       return false;
        if (empty($s['canje_fin']))                 return false;
        return TIMESTAMP <= (int)$s['canje_fin'];
    }

    /** Segundos que le quedan a la ventana de canje (0 = cerrada). */
    public static function canjeTimeLeft()
    {
        $s = self::getSeason();
        if (empty($s['canje_fin'])) return 0;
        return max(0, (int)$s['canje_fin'] - (int)TIMESTAMP);
    }

    /** El admin amplia (o reabre) la ventana de canje N dias mas. */
    public static function extendCanje($dias)
    {
        $dias = (int)$dias;
        if ($dias <= 0)  $dias = 1;
        if ($dias > 30)  $dias = 30;

        $s    = self::getSeason();
        $base = !empty($s['canje_fin']) ? (int)$s['canje_fin'] : (int)TIMESTAMP;
        if ($base < (int)TIMESTAMP) $base = (int)TIMESTAMP; // si ya vencio, reabre desde ahora

        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        $nuevo = $base + ($dias * 86400);

        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_seasons` SET `retiros_habilitados` = 1, `canje_fin` = " . $nuevo . ", `updated_at` = " . $now . " WHERE `id` = 1"
        );
    }

    /** Cierra la ventana de canje de inmediato (boton del admin). */
    public static function cerrarCanje()
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_seasons` SET `retiros_habilitados` = 0, `canje_fin` = " . $now . ", `updated_at` = " . $now . " WHERE `id` = 1"
        );
    }

    public static function resetAll()
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        self::db()->query("DELETE FROM `" . $p . "war_points`");
        self::db()->query("DELETE FROM `" . $p . "war_chests`");
        self::db()->query("DELETE FROM `" . $p . "war_participants`");
        self::db()->query("DELETE FROM `" . $p . "war_battles`");
        self::db()->query("DELETE FROM `" . $p . "war_history`");

        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_seasons` SET `estado` = 'sin_temporada', `pausada` = 0, `retiros_habilitados` = 0, `fecha_inicio` = NULL, `fecha_fin` = NULL, `nombre_temporada` = '', `updated_at` = " . $now . " WHERE `id` = 1"
        );
    }

    // ============================================================
    // PUNTOS WAR
    // ============================================================

    public static function getUserPoints($userId)
    {
        $p      = self::prefix();
        $userId = (int)$userId;

        $row = self::db()->selectSingle(
            "SELECT * FROM `" . $p . "war_points` WHERE `user_id` = " . $userId . " LIMIT 1"
        );
        if (empty($row)) {
            $now = (int)TIMESTAMP;
            self::db()->query(
                "INSERT INTO `" . $p . "war_points` (`user_id`, `puntos`, `naves_enviadas`, `defensas_enviadas`, `updated_at`) VALUES (" . $userId . ", 0, '{}', '{}', " . $now . ")"
            );
            return array(
                'user_id'           => $userId,
                'puntos'            => 0,
                'naves_enviadas'    => '{}',
                'defensas_enviadas' => '{}',
            );
        }
        return $row;
    }

    public static function addPoints($userId, $puntos)
    {
        $puntos = (int)$puntos;
        if ($puntos <= 0) return false;
        $p      = self::prefix();
        $userId = (int)$userId;
        $now    = (int)TIMESTAMP;

        self::getUserPoints($userId);

        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_points` SET `puntos` = `puntos` + " . $puntos . ", `updated_at` = " . $now . " WHERE `user_id` = " . $userId
        );
    }

    public static function getRanking($limit = 50)
    {
        $p     = self::prefix();
        $limit = (int)$limit;

        $rows = self::db()->select(
            "SELECT wp.`user_id`, wp.`puntos`, u.`username`, u.`ally_id`, a.`ally_name`
             FROM `" . $p . "war_points` wp
             LEFT JOIN `" . $p . "users`    u ON u.`id` = wp.`user_id`
             LEFT JOIN `" . $p . "alliance` a ON a.`id` = u.`ally_id`
             WHERE wp.`puntos` > 0
             ORDER BY wp.`puntos` DESC
             LIMIT " . $limit
        );
        if (!$rows) return array();

        foreach ($rows as &$r) {
            $r['alliance_name'] = !empty($r['ally_name']) ? $r['ally_name'] : '';
        }
        return $rows;
    }

    public static function getRankingByAlly($allyId, $limit = 50)
    {
        $p      = self::prefix();
        $allyId = (int)$allyId;
        $limit  = (int)$limit;

        return self::db()->select(
            "SELECT wp.`user_id`, wp.`puntos`, u.`username`
             FROM `" . $p . "war_points` wp
             INNER JOIN `" . $p . "users` u ON u.`id` = wp.`user_id`
             WHERE wp.`puntos` > 0 AND u.`ally_id` = " . $allyId . "
             ORDER BY wp.`puntos` DESC
             LIMIT " . $limit
        );
    }

    // ============================================================
    // BATALLAS Y COOLDOWN
    // ============================================================

    /**
     * Devuelve la batalla activa de una alianza (o null).
     */
    public static function getActiveBattleForAlly($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return null;
        $p = self::prefix();

        $row = self::db()->selectSingle(
            "SELECT * FROM `" . $p . "war_battles`
             WHERE `estado` = 'en_curso'
               AND (`atacante_id` = " . $allyId . " OR `defensor_id` = " . $allyId . ")
             ORDER BY `id` DESC LIMIT 1"
        );
        return $row ? $row : null;
    }

    /**
     * Devuelve los segundos que le quedan de cooldown a una alianza.
     * El cooldown empieza cuando DECLARA (inicio de la batalla).
     */
    public static function getAllyCooldownLeft($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return 0;
        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        // Buscar la ultima batalla (en curso o finalizada) donde participo
        $row = self::db()->selectSingle(
            "SELECT `inicio`, `fin` FROM `" . $p . "war_battles`
             WHERE `atacante_id` = " . $allyId . " OR `defensor_id` = " . $allyId . "
             ORDER BY `id` DESC LIMIT 1"
        );
        if (empty($row)) return 0;

        // El cooldown empieza cuando declara (inicio de la batalla)
        $season      = self::getSeason();
        $cooldownH   = isset($season['cooldown_horas']) ? (int)$season['cooldown_horas'] : 7;
        $finCooldown = (int)$row['inicio'] + ($cooldownH * 3600);

        return max(0, $finCooldown - $now);
    }

    /**
     * Verifica si una alianza puede declarar guerra.
     * Devuelve array('ok' => true) o array('ok' => false, 'motivo' => '...').
     */
    public static function canAllyDeclare($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) {
            return array('ok' => false, 'motivo' => 'Alianza invalida.');
        }

        // 1. Temporada activa?
        if (!self::seasonActive()) {
            return array('ok' => false, 'motivo' => 'No hay temporada activa.');
        }

        // 2. Ya tiene una batalla activa?
        $battle = self::getActiveBattleForAlly($allyId);
        if (!empty($battle)) {
            return array('ok' => false, 'motivo' => 'Tu alianza ya tiene una guerra activa.');
        }

        // 3. Esta en cooldown?
        $cooldownLeft = self::getAllyCooldownLeft($allyId);
        if ($cooldownLeft > 0) {
            return array('ok' => false, 'motivo' => 'Tu alianza esta en cooldown.', 'restante' => $cooldownLeft);
        }

        return array('ok' => true);
    }

    // ============================================================
    // EMPAREJAMIENTO ADAPTATIVO (getRivals)
    // ============================================================

    /**
     * Devuelve hasta MAX_RIVALES_MOSTRAR alianzas rivales sugeridas.
     * Emparejamiento adaptativo: empieza en +-5% y sube hasta +-100%.
     */
    public static function getRivals($myAllyId)
    {
        $myAllyId = (int)$myAllyId;
        if ($myAllyId <= 0) return array();

        $p  = self::prefix();
        $db = self::db();

        $myDamage = self::getAllyDamage($myAllyId);

        // v7.42 — ANTES: 20 factores x N alianzas con getAllyDamage() por rival
        // y por factor = cientos de consultas con varias alianzas. AHORA: dos
        // consultas (alianzas validas + danos agrupados) y el bucle de factores
        // en PHP. Mismo resultado: cercania de dano, escudos, MAX_RIVALES,
        // fallback y orden por diff.
        $rows = $db->select(
            "SELECT a.`id`, a.`ally_name`, a.`ally_tag`, a.`ally_members`, a.`ally_owner`
             FROM `" . $p . "alliance` a
             WHERE a.`id` != " . $myAllyId . "
               AND a.`ally_members` >= " . self::MIN_MIEMBROS_ALIANZA . "
             LIMIT 30"
        );
        if (!$rows) $rows = array();

        $danos = array();
        $rowsD = $db->select(
            "SELECT u.`ally_id`, COALESCE(SUM(wp.`puntos`), 0) AS total
             FROM `" . $p . "war_points` wp
             INNER JOIN `" . $p . "users` u ON u.`id` = wp.`user_id`
             WHERE u.`ally_id` > 0
             GROUP BY u.`ally_id`"
        );
        if (!$rowsD) $rowsD = array();
        foreach ($rowsD as $d) {
            $danos[(int)$d['ally_id']] = (int)$d['total'];
        }

        // Descartar de entrada los que no pueden ser atacados
        $candidatos = array();
        foreach ($rows as $r) {
            $rid = (int)$r['id'];
            if (isset($candidatos[$rid])) continue;

            // El rival tambien debe poder ser atacado
            $canDecl = self::canAllyDeclare($rid);
            if (empty($canDecl['ok'])) continue;

            // Los escudos de la Tienda de Guerra protegen al objetivo
            if (class_exists('WarShopHelper') && WarShopHelper::isEscudado($rid)) continue;

            $dmg = isset($danos[$rid]) ? $danos[$rid] : 0;
            $r['damage']   = $dmg;
            $r['diff']     = abs($dmg - $myDamage);
            $r['diff_pct'] = ($myDamage > 0)
                ? (int)round((abs($dmg - $myDamage) / $myDamage) * 100)
                : 0;
            $candidatos[$rid] = $r;
        }

        // Emparejamiento adaptativo por rango de dano: +-5% y sube hasta +-100%
        $rivals = array();
        for ($factor = 0.05; $factor <= 1.00; $factor += 0.05) {
            $min = (int)floor($myDamage * (1 - $factor));
            $max = (int)ceil($myDamage * (1 + $factor));
            if ($min < 0) $min = 0;

            foreach ($candidatos as $rid => $r) {
                if (isset($rivals[$rid])) continue;
                if ($r['damage'] < $min || $r['damage'] > $max) continue;
                $rivals[$rid] = $r;
            }

            if (count($rivals) >= self::MAX_RIVALES_MOSTRAR) break;
        }

        // Fallback: si no encontro nada, ampliar a cualquier alianza valida
        if (empty($rivals)) {
            $rivals = $candidatos;
        }

        // Ordenar por cercania de dano y cortar a MAX
        if (!empty($rivals)) {
            uasort($rivals, function($a, $b) {
                if ($a['diff'] == $b['diff']) return 0;
                return ($a['diff'] < $b['diff']) ? -1 : 1;
            });
            $rivals = array_slice($rivals, 0, self::MAX_RIVALES_MOSTRAR, true);
        }

        return $rivals;
    }

    // ============================================================
    // CREAR BATALLA
    // ============================================================

    /**
     * Crea una batalla entre dos alianzas.
     * Devuelve el ID de la batalla (o false si falla).
     */
    public static function createBattle($atkId, $defId)
    {
        $atkId = (int)$atkId;
        $defId = (int)$defId;
        if ($atkId <= 0 || $defId <= 0 || $atkId === $defId) return false;

        $p = self::prefix();

        // Validar atacante
        $atk = self::canAllyDeclare($atkId);
        if (empty($atk['ok'])) return false;

        // Validar defensor
        $def = self::canAllyDeclare($defId);
        if (empty($def['ok'])) return false;

        // Duracion de batalla (config temporada)
        $season      = self::getSeason();
        $durBatallaH = isset($season['duracion_batalla_horas']) ? (int)$season['duracion_batalla_horas'] : 7;
        if ($durBatallaH < 1)   $durBatallaH = 7;
        if ($durBatallaH > 168) $durBatallaH = 168;

        // No puede durar mas que la temporada restante
        $tiempoTemporada = self::seasonTimeLeft();
        $maxBatalla      = $durBatallaH * 3600;
        if ($tiempoTemporada > 0 && $tiempoTemporada < $maxBatalla) {
            $duracionSeg = $tiempoTemporada;
        } else {
            $duracionSeg = $maxBatalla;
        }

        $now = (int)TIMESTAMP;
        $fin = $now + $duracionSeg;

        // v7.42 — re-chequeo justo antes del INSERT: dos lideres declarando a
        // la vez podian crear DOS batallas activas para la misma alianza
        // (TOCTOU entre canAllyDeclare y el INSERT).
        if (!empty(self::getActiveBattleForAlly($atkId))) return false;
        if (!empty(self::getActiveBattleForAlly($defId))) return false;

        // Nombres
        $atkName = self::esc(self::getAllyName($atkId));
        $defName = self::esc(self::getAllyName($defId));

        // Clima aleatorio
        $climaKey    = '';
        $climaNombre = '';
        if (class_exists('WarClimatesHelper')) {
            $climaKey    = WarClimatesHelper::random();
            $climaNombre = WarClimatesHelper::getName($climaKey);
        }
        $climaKey    = self::esc($climaKey);
        $climaNombre = self::esc($climaNombre);

        // Insertar batalla
        $ok = self::db()->query(
            "INSERT INTO `" . $p . "war_battles`
                (`atacante_id`, `atacante_nombre`, `defensor_id`, `defensor_nombre`,
                 `inicio`, `fin`, `estado`, `clima_key`, `clima_nombre`, `created_at`)
             VALUES
                (" . $atkId . ", '" . $atkName . "', " . $defId . ", '" . $defName . "',
                 " . $now . ", " . $fin . ", 'en_curso', '" . $climaKey . "', '" . $climaNombre . "', " . $now . ")"
        );

        if (!$ok) return false;

        $battleId = (int)self::db()->lastInsertId();
        if ($battleId <= 0) return false;

        self::log(0, 'battle_created',
            "Batalla #{$battleId}: {$atkName} (ID {$atkId}) vs {$defName} (ID {$defId}) | clima: {$climaKey}",
            $battleId);

        return $battleId;
    }

    // ============================================================
    // NOTIFICAR ALIANZA
    // ============================================================

    /**
     * Envia mensaje interno a todos los miembros de una alianza.
     * Usa PlayerUtil::sendMessage si esta disponible.
     */
    public static function notifyAlly($allyId, $asunto, $mensaje)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return;
        if (!class_exists('PlayerUtil')) return;

        $p = self::prefix();
        $rows = self::db()->select(
            "SELECT `id` FROM `" . $p . "users` WHERE `ally_id` = " . $allyId
        );
        if (!$rows) return;

        foreach ($rows as $r) {
            $uid = (int)$r['id'];
            if ($uid <= 0) continue;
            try {
                PlayerUtil::sendMessage(
                    $uid,
                    0,              // sender = sistema
                    'Sistema WAR',  // sender_name
                    4,              // message_type (4 = sistema)
                    $asunto,
                    $mensaje,
                    TIMESTAMP
                );
            } catch (Exception $e) {
                // Silencioso — no romper el flujo
            }
        }
    }

    // ============================================================
    // ENVIO DE FLOTAS (para el tab "Enviar")
    // ============================================================

    /**
     * Devuelve los planetas del jugador con TODAS sus naves y defensas.
     * Solo planetas tipo 1 (planetas, no lunas).
     */
    public static function getPlayerPlanetsWithShips($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) return array();

        $p = self::prefix();

        $shipCols = array_keys(self::$PESOS_NAVES);
        $defCols  = array_keys(self::$PESOS_DEFENSAS);
        $allCols  = array_merge($shipCols, $defCols);

        $colsList = array();
        foreach ($allCols as $c) {
            $colsList[] = "`" . $c . "`";
        }
        $colsStr = "`id`, `name`, `galaxy`, `system`, `planet`, `planet_type`, " . implode(', ', $colsList);

        $rows = self::db()->select(
            "SELECT " . $colsStr . " FROM `" . $p . "planets`
             WHERE `id_owner` = " . $userId . " AND `planet_type` = 1
             ORDER BY `id` ASC"
        );

        return $rows ? $rows : array();
    }

    /**
     * Registra un participante en la batalla (guarda naves/defensas).
     */
    public static function registerParticipant($battleId, $userId, $allyId, $naves, $defensas, $planetas)
    {
        $battleId = (int)$battleId;
        $userId   = (int)$userId;
        $allyId   = (int)$allyId;
        if ($battleId <= 0 || $userId <= 0) return false;

        $p = self::prefix();

        $navesJson    = self::esc(json_encode($naves));
        $defensasJson = self::esc(json_encode($defensas));
        $planetasJson = self::esc(json_encode($planetas));
        $now          = (int)TIMESTAMP;

        return (bool)self::db()->query(
            "INSERT INTO `" . $p . "war_participants`
                (`battle_id`, `user_id`, `alliance_id`, `naves_json`, `defensas_json`, `planetas_json`, `fecha_envio`)
             VALUES
                (" . $battleId . ", " . $userId . ", " . $allyId . ", '" . $navesJson . "', '" . $defensasJson . "', '" . $planetasJson . "', " . $now . ")"
        );
    }

    // ============================================================
    // UTILIDADES
    // ============================================================

    public static function log($userId, $accion, $detalle, $battleId = 0)
    {
        $p   = self::prefix();
        $ip  = isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '';
        $now = (int)TIMESTAMP;

        self::db()->query(
            "INSERT INTO `" . $p . "war_log` (`user_id`, `battle_id`, `accion`, `detalle`, `ip`, `fecha`) VALUES (" . (int)$userId . ", " . (int)$battleId . ", '" . self::esc($accion) . "', '" . self::esc($detalle) . "', '" . self::esc($ip) . "', " . $now . ")"
        );
    }

    public static function getAllyName($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return 'Sin alianza';
        $p = self::prefix();

        $row = self::db()->selectSingle(
            "SELECT `ally_name` FROM `" . $p . "alliance` WHERE `id` = " . $allyId . " LIMIT 1"
        );
        if (!empty($row['ally_name'])) {
            return $row['ally_name'];
        }
        return 'Alianza #' . $allyId;
    }

    public static function getAllyDamage($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return 0;
        $p = self::prefix();

        $row = self::db()->selectSingle(
            "SELECT COALESCE(SUM(wp.`puntos`), 0) AS total
             FROM `" . $p . "war_points` wp
             INNER JOIN `" . $p . "users` u ON u.`id` = wp.`user_id`
             WHERE u.`ally_id` = " . $allyId
        );
        return (int)(isset($row['total']) ? $row['total'] : 0);
    }

    public static function isAllyAdmin($userId, $allyId)
    {
        $userId = (int)$userId;
        $allyId = (int)$allyId;
        if ($userId <= 0 || $allyId <= 0) return false;
        $p = self::prefix();

        // Fundador
        $ally = self::db()->selectSingle(
            "SELECT `ally_owner` FROM `" . $p . "alliance` WHERE `id` = " . $allyId . " LIMIT 1"
        );
        if (!empty($ally['ally_owner']) && (int)$ally['ally_owner'] === $userId) {
            return true;
        }

        // Rango admin en la alianza
        $row = self::db()->selectSingle(
            "SELECT `ally_rank_id` FROM `" . $p . "users` WHERE `id` = " . $userId . " AND `ally_id` = " . $allyId . " LIMIT 1"
        );
        if (!empty($row['ally_rank_id']) && (int)$row['ally_rank_id'] >= 2) {
            return true;
        }

        return false;
    }
}