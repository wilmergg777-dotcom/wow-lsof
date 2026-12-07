<?php
/**
 * WarCardsHelper - Cartas de Heroe del sistema WAR (4 tipos x 5 rangos)
 * AstroIO v1.0 — WAR 3D
 *
 * - 20 cartas: ataque / defensa / blindaje / doble ataque, rangos 1..5.
 * - Desbloqueo por cantidad de copias (40/60/80/100/120 segun rango).
 * - Niveles subiendo entregando mas copias del mismo tipo (coste creciente).
 * - Equipado: maximo 1 carta por tipo (hasta 4 equipadas) — D7.
 * - Bono efectivo de una carta = bono base + 2% por nivel extra de nivel.
 * - Comerciante de Cartas: 5 copias del mismo rango + Monedas de Guerra
 *   -> 1 copia del rango superior (mismo tipo), con limite diario.
 * - Drop: probabilidad configurable (default 10%) al finalizar cada guerra,
 *   SOLO con temporada activa.
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';

class WarCardsHelper
{
    const MAX_EQUIPADAS      = 4;
    const MAX_NIVEL          = 5;
    const MERCHANT_COPIAS    = 5;    // copias del mismo rango
    const MERCHANT_FEE       = 100;  // Monedas de Guerra
    const MERCHANT_DAILY_MAX = 5;    // intercambios por dia

    private static function prefix() { return defined('DB_PREFIX') ? DB_PREFIX : 'uni1_'; }
    private static function db()     { return Database::get(); }
    private static function esc($s)  { return addslashes((string)$s); }

    // ============================================================
    // CATALOGO
    // ============================================================

    public static function getCatalog($activeOnly = true)
    {
        $p = self::prefix();
        $rows = self::db()->select(
            "SELECT * FROM `" . $p . "war_cartas` " . ($activeOnly ? "WHERE `activo` = 1" : "") . "
             ORDER BY `rango` ASC, `tipo` ASC, `id` ASC"
        );
        return $rows ? $rows : array();
    }

    public static function getCarta($cartaId)
    {
        $cartaId = (int)$cartaId;
        if ($cartaId <= 0) return null;
        return self::db()->selectSingle(
            "SELECT * FROM `" . self::prefix() . "war_cartas` WHERE `id` = " . $cartaId . " LIMIT 1"
        );
    }

    /** Ruta de la imagen (SVG) de una carta del catalogo. */
    public static function imagen($carta)
    {
        $img = !empty($carta['imagen']) ? $carta['imagen'] : 'FOM-A1.svg';
        return 'styles/theme/gow/war/cartas/' . $img;
    }

    // ============================================================
    // COLECCION DEL JUGADOR
    // ============================================================

    public static function getUserCards($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) return array();

        $p = self::prefix();
        $rows = self::db()->select(
            "SELECT uc.*, c.codigo, c.nombre, c.tipo, c.rango, c.bono, c.copias_desbloqueo, c.imagen
             FROM `" . $p . "war_user_cartas` uc
             INNER JOIN `" . $p . "war_cartas` c ON c.`id` = uc.`carta_id`
             WHERE uc.`user_id` = " . $userId . "
             ORDER BY c.`rango` ASC, c.`tipo` ASC"
        );
        if (!$rows) $rows = array();

        foreach ($rows as &$r) {
            $r['imagen_url']   = self::imagen($r);
            $r['bono_total']   = (int)$r['bono'] + 2 * max(0, (int)$r['nivel'] - 1);
            $r['falta']        = max(0, (int)$r['copias_desbloqueo'] - (int)$r['copias']);
            $r['puede_desbloquear'] = (empty($r['desbloqueada']) && (int)$r['copias'] >= (int)$r['copias_desbloqueo']);
            $r['puede_subir']  = (!empty($r['desbloqueada']) && (int)$r['nivel'] < self::MAX_NIVEL);
            $r['coste_subir']  = (int)$r['copias_desbloqueo'] * (int)$r['nivel'];
        }
        unset($r);
        return $rows;
    }

    public static function getUserCard($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        if ($userId <= 0 || $cartaId <= 0) return null;
        return self::db()->selectSingle(
            "SELECT uc.*, c.`tipo`, c.`rango`, c.`bono`, c.`copias_desbloqueo`
             FROM `" . self::prefix() . "war_user_cartas` uc
             INNER JOIN `" . self::prefix() . "war_cartas` c ON c.`id` = uc.`carta_id`
             WHERE uc.`user_id` = " . $userId . " AND uc.`carta_id` = " . $cartaId . " LIMIT 1"
        );
    }

    // ============================================================
    // ENTREGA DE COPIAS (guerras, contenedores, pase WAR, comerciante)
    // ============================================================

    /** Suma 1 copia de una carta concreta. Devuelve el estado nuevo. */
    public static function grantCopy($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        if ($userId <= 0 || $cartaId <= 0) return null;

        $carta = self::getCarta($cartaId);
        if (empty($carta)) return null;

        $p   = self::prefix();
        $now = (int)TIMESTAMP;

        $existe = self::getUserCard($userId, $cartaId);
        if (empty($existe)) {
            self::db()->query(
                "INSERT INTO `" . $p . "war_user_cartas` (`user_id`, `carta_id`, `copias`, `nivel`, `desbloqueada`, `equipada`, `updated_at`)
                 VALUES (" . $userId . ", " . $cartaId . ", 1, 1, 0, 0, " . $now . ")"
            );
        } else {
            self::db()->query(
                "UPDATE `" . $p . "war_user_cartas` SET `copias` = `copias` + 1, `updated_at` = " . $now . "
                 WHERE `user_id` = " . $userId . " AND `carta_id` = " . $cartaId
            );
        }
        self::checkUnlocks($userId);

        $out = $carta;
        $row = self::getUserCard($userId, $cartaId);
        $out['copias_ahora'] = !empty($row) ? (int)$row['copias'] : 1;
        return $out;
    }

    /** Suma 1 copia de una carta aleatoria (opcionalmente de un rango). */
    public static function grantRandom($userId, $rango = 0)
    {
        $userId = (int)$userId;
        $rango  = (int)$rango;
        if ($userId <= 0) return null;

        $p = self::prefix();
        $where = "WHERE `activo` = 1";
        if ($rango >= 1 && $rango <= 5) $where .= " AND `rango` = " . $rango;

        $rows = self::db()->select("SELECT * FROM `" . $p . "war_cartas` " . $where);
        if (!$rows) $rows = self::db()->select("SELECT * FROM `" . $p . "war_cartas` WHERE `activo` = 1");
        if (!$rows) return null;

        $carta = $rows[array_rand($rows)];
        return self::grantCopy($userId, (int)$carta['id']);
    }

    /**
     * Drop al finalizar una guerra: SOLO con temporada activa (prob %).
     * Devuelve la carta entregada o null.
     */
    public static function maybeGrantRandom($userId, $probPct)
    {
        $probPct = (int)$probPct;
        if ($probPct <= 0 || !WarHelper::seasonActive()) return null;
        if (rand(1, 100) > min(100, $probPct)) return null;
        return self::grantRandom($userId, 0);
    }

    // ============================================================
    // DESBLOQUEO Y NIVELES
    // ============================================================

    /** Marca como desbloqueadas las cartas con copias suficientes. */
    public static function checkUnlocks($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) return 0;
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        self::db()->query(
            "UPDATE `" . $p . "war_user_cartas` uc
             INNER JOIN `" . $p . "war_cartas` c ON c.`id` = uc.`carta_id`
             SET uc.`desbloqueada` = 1, uc.`updated_at` = " . $now . "
             WHERE uc.`user_id` = " . $userId . "
               AND uc.`desbloqueada` = 0
               AND uc.`copias` >= c.`copias_desbloqueo`"
        );
        return 1;
    }

    /** Desbloquea manualmente (boton de la coleccion). */
    public static function desbloquear($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        $row = self::getUserCard($userId, $cartaId);
        if (empty($row) || !empty($row['desbloqueada'])) {
            return array('ok' => false, 'msg' => 'Esa carta ya esta desbloqueada o no la tienes.');
        }
        $carta = self::getCarta($cartaId);
        if ((int)$row['copias'] < (int)$carta['copias_desbloqueo']) {
            return array('ok' => false, 'msg' => 'Te faltan copias para desbloquear ('
                . (int)$carta['copias_desbloqueo'] . ').');
        }
        self::checkUnlocks($userId);
        return array('ok' => true, 'msg' => 'Carta desbloqueada: ' . $carta['nombre'] . '.');
    }

    /** Sube de nivel una carta desbloqueada gastando copias (coste creciente). */
    public static function subirNivel($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        $row = self::getUserCard($userId, $cartaId);
        if (empty($row)) return array('ok' => false, 'msg' => 'No tienes esa carta.');
        if (empty($row['desbloqueada'])) return array('ok' => false, 'msg' => 'Primero desbloquea la carta.');
        if ((int)$row['nivel'] >= self::MAX_NIVEL) return array('ok' => false, 'msg' => 'Nivel maximo alcanzado.');

        $coste = (int)$row['copias_desbloqueo'] * (int)$row['nivel'];
        if ((int)$row['copias'] < $coste) {
            return array('ok' => false, 'msg' => 'Necesitas ' . $coste . ' copias para subir de nivel.');
        }

        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        self::db()->query(
            "UPDATE `" . $p . "war_user_cartas`
             SET `copias` = `copias` - " . $coste . ", `nivel` = `nivel` + 1, `updated_at` = " . $now . "
             WHERE `user_id` = " . $userId . " AND `carta_id` = " . $cartaId
        );
        return array('ok' => true, 'msg' => 'Carta subida a nivel ' . ((int)$row['nivel'] + 1) . '.');
    }

    // ============================================================
    // EQUIPADO (max 1 por tipo, max 4 — D7)
    // ============================================================

    public static function equipar($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        $row = self::getUserCard($userId, $cartaId);
        if (empty($row)) return array('ok' => false, 'msg' => 'No tienes esa carta.');
        if (empty($row['desbloqueada'])) return array('ok' => false, 'msg' => 'La carta no esta desbloqueada.');
        if (!empty($row['equipada']))    return array('ok' => false, 'msg' => 'La carta ya esta equipada.');

        $carta = self::getCarta($cartaId);
        if (empty($carta)) return array('ok' => false, 'msg' => 'Carta desconocida.');

        $p = self::prefix();
        $now = (int)TIMESTAMP;

        // Solo 1 por tipo: se quita la equipada del mismo tipo
        self::db()->query(
            "UPDATE `" . $p . "war_user_cartas` uc
             INNER JOIN `" . $p . "war_cartas` c ON c.`id` = uc.`carta_id`
             SET uc.`equipada` = 0, uc.`updated_at` = " . $now . "
             WHERE uc.`user_id` = " . $userId . " AND c.`tipo` = '" . self::esc($carta['tipo']) . "' AND uc.`equipada` = 1"
        );
        self::db()->query(
            "UPDATE `" . $p . "war_user_cartas` SET `equipada` = 1, `updated_at` = " . $now . "
             WHERE `user_id` = " . $userId . " AND `carta_id` = " . $cartaId
        );
        return array('ok' => true, 'msg' => 'Carta equipada: ' . $carta['nombre'] . '.');
    }

    public static function desequipar($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        self::db()->query(
            "UPDATE `" . $p . "war_user_cartas` SET `equipada` = 0, `updated_at` = " . $now . "
             WHERE `user_id` = " . $userId . " AND `carta_id` = " . $cartaId
        );
        return array('ok' => true, 'msg' => 'Carta desequipada.');
    }

    /**
     * Bonos de las cartas equipadas de un jugador.
     * Devuelve array('ataque', 'defensa', 'blindaje', 'doble_prob') en %.
     */
    public static function getBonosEquipados($userId)
    {
        $userId = (int)$userId;
        $out = array('ataque' => 0, 'defensa' => 0, 'blindaje' => 0, 'doble_prob' => 0);
        if ($userId <= 0) return $out;

        $p = self::prefix();
        $rows = self::db()->select(
            "SELECT c.`tipo`, c.`bono`, uc.`nivel`
             FROM `" . $p . "war_user_cartas` uc
             INNER JOIN `" . $p . "war_cartas` c ON c.`id` = uc.`carta_id`
             WHERE uc.`user_id` = " . $userId . " AND uc.`equipada` = 1"
        );
        if (!$rows) return $out;

        foreach ($rows as $r) {
            $bono = (int)$r['bono'] + 2 * max(0, (int)$r['nivel'] - 1);
            switch ($r['tipo']) {
                case 'ataque':   $out['ataque']   += $bono; break;
                case 'defensa':  $out['defensa']  += $bono; break;
                case 'blindaje': $out['blindaje'] += $bono; break;
                case 'doble':    $out['doble_prob'] = max($out['doble_prob'], $bono); break;
            }
        }
        return $out;
    }

    // ============================================================
    // COMERCIANTE DE CARTAS
    // ============================================================

    /**
     * Intercambio: MERCHANT_COPIAS copias del mismo rango + Monedas de Guerra
     * -> 1 copia del rango superior del mismo tipo.
     */
    public static function canjearMerchant($userId, $cartaId)
    {
        $userId  = (int)$userId;
        $cartaId = (int)$cartaId;
        $row = self::getUserCard($userId, $cartaId);
        if (empty($row)) return array('ok' => false, 'msg' => 'No tienes esa carta.');

        $carta = self::getCarta($cartaId);
        if ((int)$carta['rango'] >= 5) {
            return array('ok' => false, 'msg' => 'El rango 5 (Mitico) es el maximo: no se puede mejorar.');
        }

        // Limite diario
        $p     = self::prefix();
        $hoy0  = (int)TIMESTAMP - ((int)TIMESTAMP % 86400);
        $cnt   = self::db()->selectSingle(
            "SELECT COUNT(*) AS c FROM `" . $p . "war_log`
             WHERE `user_id` = " . $userId . " AND `accion` = 'card_merchant' AND `fecha` >= " . $hoy0
        );
        if (!empty($cnt) && (int)$cnt['c'] >= self::MERCHANT_DAILY_MAX) {
            return array('ok' => false, 'msg' => 'Limite diario del comerciante alcanzado (' . self::MERCHANT_DAILY_MAX . ').');
        }

        if ((int)$row['copias'] < self::MERCHANT_COPIAS) {
            return array('ok' => false, 'msg' => 'Necesitas ' . self::MERCHANT_COPIAS . ' copias de este rango.');
        }
        if (!class_exists('WarShopHelper') || !WarShopHelper::gastarMonedasPublic($userId, self::MERCHANT_FEE)) {
            return array('ok' => false, 'msg' => 'Necesitas ' . self::MERCHANT_FEE . ' Monedas de Guerra.');
        }

        // Buscar la carta superior del mismo tipo
        $sup = self::db()->selectSingle(
            "SELECT * FROM `" . $p . "war_cartas`
             WHERE `tipo` = '" . self::esc($carta['tipo']) . "' AND `rango` = " . ((int)$carta['rango'] + 1) . "
             LIMIT 1"
        );
        if (empty($sup)) {
            WarShopHelper::addMonedas($userId, self::MERCHANT_FEE);
            return array('ok' => false, 'msg' => 'No hay carta superior. Monedas devueltas.');
        }

        $now = (int)TIMESTAMP;
        self::db()->query(
            "UPDATE `" . $p . "war_user_cartas` SET `copias` = `copias` - " . self::MERCHANT_COPIAS . ", `updated_at` = " . $now . "
             WHERE `user_id` = " . $userId . " AND `carta_id` = " . $cartaId
        );
        self::grantCopy($userId, (int)$sup['id']);
        WarHelper::log($userId, 'card_merchant',
            'Canje ' . $carta['codigo'] . ' x' . self::MERCHANT_COPIAS . ' -> ' . $sup['codigo']);

        return array('ok' => true, 'msg' => 'Obtuviste 1 copia de ' . $sup['nombre'] . ' (' . $sup['codigo'] . ').');
    }
}
