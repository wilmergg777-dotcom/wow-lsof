<?php
/**
 * WarShopHelper - Tienda de Guerra WAR (paga con Monedas de Guerra)
 * AstroIO v1.0 — WAR 3D
 *
 * La Tienda de Guerra vive DENTRO del sistema de guerras WAR y en su propia
 * pagina (ShowWarShopPage). Los premios que reparte son:
 *  - escudo        -> proteccion de alianza contra declaraciones (war_escudos)
 *  - potenciador   -> +ataque para el jugador en su proxima batalla (war_bonos)
 *  - cofre_alianza -> +ataque para TODA la alianza en la proxima batalla
 *  - lote_naves    -> naves directo al planeta principal
 *  - contenedor    -> contenedores nuevos (box_estandar/reforzado/temporada)
 *  - cofre         -> cofre de guerra genérico (war_chests, tipo I a V)
 *
 * Monedas de Guerra = columna `monedas` de war_points (mismo reparto que
 * los Puntos War, D1). El saldo nunca baja de cero (UPDATE atomico).
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';

class WarShopHelper
{
    // Multiplicadores de los contenedores nuevos (monedas/cofres/cartas)
    public static $CONTENEDORES = array(
        'estandar'   => array('col' => 'box_estandar',  'monedas' => array(30, 80),   'p_carta' => 25, 'peso_cofre' => 30),
        'reforzado'  => array('col' => 'box_reforzado', 'monedas' => array(70, 160),  'p_carta' => 35, 'peso_cofre' => 35),
        'temporada'  => array('col' => 'box_temporada', 'monedas' => array(120, 260), 'p_carta' => 45, 'peso_cofre' => 40),
    );

    private static function prefix() { return defined('DB_PREFIX') ? DB_PREFIX : 'uni1_'; }
    private static function db()     { return Database::get(); }
    private static function esc($s)  { return addslashes((string)$s); }

    // ============================================================
    // CATALOGO Y SALDO
    // ============================================================

    public static function getItems($onlyActive = true)
    {
        $p = self::prefix();
        $where = $onlyActive ? "WHERE `activo` = 1" : "";
        $rows = self::db()->select(
            "SELECT * FROM `" . $p . "war_shop_items` " . $where . " ORDER BY `orden` ASC, `id` ASC"
        );
        return $rows ? $rows : array();
    }

    public static function getItem($itemId)
    {
        $itemId = (int)$itemId;
        if ($itemId <= 0) return null;
        $p = self::prefix();
        return self::db()->selectSingle(
            "SELECT * FROM `" . $p . "war_shop_items` WHERE `id` = " . $itemId . " LIMIT 1"
        );
    }

    /** Saldo de Monedas de Guerra del jugador (war_points.monedas). */
    public static function getSaldo($userId)
    {
        $pts = WarHelper::getUserPoints((int)$userId);
        return isset($pts['monedas']) ? (int)$pts['monedas'] : 0;
    }

    /** Suma Monedas de Guerra (recompensas: reparto D1, contenedores, pase WAR). */
    public static function addMonedas($userId, $cantidad)
    {
        $userId   = (int)$userId;
        $cantidad = (int)$cantidad;
        if ($userId <= 0 || $cantidad <= 0) return false;

        WarHelper::getUserPoints($userId);
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_points` SET `monedas` = `monedas` + " . $cantidad . ", `updated_at` = " . $now . " WHERE `user_id` = " . $userId
        );
    }

    /** Envoltorio publico para otros sistemas (comerciante de cartas). */
    public static function gastarMonedasPublic($userId, $precio)
    {
        return self::gastarMonedas($userId, $precio);
    }

    /**
     * Gasto atomico de Monedas de Guerra.
     * Devuelve true si se pudo pagar (el UPDATE exige saldo suficiente).
     */
    private static function gastarMonedas($userId, $precio)
    {
        $userId = (int)$userId;
        $precio = (int)$precio;
        if ($userId <= 0 || $precio < 0) return false;
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        return (bool)self::db()->query(
            "UPDATE `" . $p . "war_points`
             SET `monedas` = `monedas` - " . $precio . ", `updated_at` = " . $now . "
             WHERE `user_id` = " . $userId . " AND `monedas` >= " . $precio
        );
    }

    // ============================================================
    // COMPRA
    // ============================================================

    /**
     * Compra un item de la Tienda de Guerra.
     * Devuelve array('ok' => bool, 'msg' => string).
     */
    public static function buy($userId, $itemId)
    {
        $userId = (int)$userId;
        $item   = self::getItem($itemId);
        if (empty($item) || empty($item['activo'])) {
            return array('ok' => false, 'msg' => 'El articulo no existe o no esta disponible.');
        }

        $allyId = 0;
        $row = self::db()->selectSingle(
            "SELECT `ally_id` FROM `" . self::prefix() . "users` WHERE `id` = " . $userId . " LIMIT 1"
        );
        if (!empty($row['ally_id'])) $allyId = (int)$row['ally_id'];

        // Los escudos y el Cofre de Alianza exigen alianza
        if (in_array($item['tipo'], array('escudo', 'cofre_alianza')) && $allyId <= 0) {
            return array('ok' => false, 'msg' => 'Necesitas una alianza para comprar esto.');
        }

        // Pagar (atomico)
        if (!self::gastarMonedas($userId, (int)$item['precio'])) {
            return array('ok' => false, 'msg' => 'No tienes suficientes Monedas de Guerra.');
        }

        $resultado = array('ok' => true, 'msg' => 'Compra realizada.');

        switch ($item['tipo']) {
            case 'escudo':
                // Las horas del escudo vienen en item_id (1, 3, 5 o 7)
                $horas = max(1, min(24, (int)$item['item_id']));
                self::activarEscudo($allyId, $horas, $userId);
                $resultado['msg'] = 'Escudo de alianza activado por ' . $horas . ' h.';
                break;

            case 'potenciador':
                self::addBono('user', $userId, 'ataque', max(1, min(50, (int)$item['valor'])));
                $resultado['msg'] = 'Potenciador listo: se activara en tu proxima batalla de guerra.';
                break;

            case 'cofre_alianza':
                self::addBono('ally', $allyId, 'ally_ataque', max(1, min(50, (int)$item['valor'])));
                $resultado['msg'] = 'Cofre de Alianza abierto: +ataque para toda la alianza en la proxima batalla.';
                WarHelper::notifyAlly($allyId, 'COFRE DE ALIANZA', 'Un cofre de alianza fue abierto: toda la alianza tendra un bono de ataque en la proxima batalla de guerra.');
                break;

            case 'lote_naves':
                $ok = self::entregarNaves($userId, $item['item_id'], (int)$item['cantidad']);
                if (!$ok) {
                    // Devolver las monedas si fallo la entrega
                    self::addMonedas($userId, (int)$item['precio']);
                    return array('ok' => false, 'msg' => 'No se pudo entregar el lote. Monedas devueltas.');
                }
                $resultado['msg'] = 'Lote entregado: ' . (int)$item['cantidad'] . 'x ' . $item['item_id'] . '.';
                break;

            case 'contenedor':
                $kind = (string)$item['item_id'];
                if (!isset(self::$CONTENEDORES[$kind])) {
                    self::addMonedas($userId, (int)$item['precio']);
                    return array('ok' => false, 'msg' => 'Contenedor desconocido. Monedas devueltas.');
                }
                self::addContenedor($userId, $kind, 1);
                $resultado['msg'] = 'Contenedor agregado a tu inventario (pestana CONTENEDORES del juego).';
                break;

            case 'cofre':
                $tipos = array('I', 'II', 'III', 'IV', 'V');
                $tipo  = $tipos[array_rand($tipos)];
                self::addCofre($userId, $tipo);
                $resultado['msg'] = 'Cofre de guerra tipo ' . $tipo . ' agregado (pestana COFRES).';
                break;
        }

        // Registrar compra + log
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        self::db()->query(
            "INSERT INTO `" . $p . "war_shop_compras` (`user_id`, `item_id`, `item_nombre`, `precio`, `fecha`)
             VALUES (" . $userId . ", " . (int)$item['id'] . ", '" . self::esc($item['nombre']) . "', " . (int)$item['precio'] . ", " . $now . ")"
        );
        WarHelper::log($userId, 'warshop_buy', $item['nombre'] . ' (' . $item['precio'] . ' monedas)');

        return $resultado;
    }

    // ============================================================
    // ESCUDOS DE ALIANZA (proteccion contra declaraciones)
    // ============================================================

    public static function activarEscudo($allyId, $horas, $userId = 0)
    {
        $allyId = (int)$allyId;
        $horas  = max(1, min(24, (int)$horas));
        if ($allyId <= 0) return false;

        $p    = self::prefix();
        $now  = (int)TIMESTAMP;
        $hasta = $now + ($horas * 3600);

        // Si ya tiene escudo activo, se extiende desde el actual
        $actual = self::getEscudoLeft($allyId);
        if ($actual > 0) $hasta = (int)$actual + ($horas * 3600);

        return (bool)self::db()->query(
            "INSERT INTO `" . $p . "war_escudos` (`ally_id`, `hasta`, `user_id`, `fecha`)
             VALUES (" . $allyId . ", " . $hasta . ", " . (int)$userId . ", " . $now . ")"
        );
    }

    /** Segundos de escudo que le quedan a la alianza (0 = sin escudo). */
    public static function getEscudoLeft($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return 0;
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        $row = self::db()->selectSingle(
            "SELECT MAX(`hasta`) AS hasta FROM `" . $p . "war_escudos` WHERE `ally_id` = " . $allyId
        );
        if (empty($row['hasta'])) return 0;
        return max(0, (int)$row['hasta'] - $now);
    }

    /** La alianza protegida declara primero -> su escudo se rompe. */
    public static function romperEscudo($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return;
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        self::db()->query(
            "UPDATE `" . $p . "war_escudos` SET `hasta` = " . $now . " WHERE `ally_id` = " . $allyId . " AND `hasta` > " . $now
        );
    }

    /** La alianza objetivo esta protegida por un escudo de tienda. */
    public static function isEscudado($allyId)
    {
        return self::getEscudoLeft($allyId) > 0;
    }

    // ============================================================
    // BONOS (potenciadores de ataque y Cofre de Alianza)
    // ============================================================

    public static function addBono($scope, $targetId, $tipo, $bonusPct)
    {
        $scope   = ($scope === 'ally') ? 'ally' : 'user';
        $targetId = (int)$targetId;
        $tipo    = ($tipo === 'ally_ataque') ? 'ally_ataque' : 'ataque';
        $bonusPct = max(1, min(50, (int)$bonusPct));
        if ($targetId <= 0) return false;

        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        return (bool)self::db()->query(
            "INSERT INTO `" . $p . "war_bonos` (`scope`, `target_id`, `tipo`, `bonus_pct`, `usado`, `battle_id`, `fecha`)
             VALUES ('" . $scope . "', " . $targetId . ", '" . $tipo . "', " . $bonusPct . ", 0, 0, " . $now . ")"
        );
    }

    /**
     * Bono de ataque pendiente de un jugador (potenciador comprado).
     * El % devuelto ya esta limitado por el tope del llamador.
     */
    public static function getBonoUser($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) return 0;
        $p   = self::prefix();
        $row = self::db()->selectSingle(
            "SELECT COALESCE(SUM(`bonus_pct`), 0) AS total FROM `" . $p . "war_bonos`
             WHERE `scope` = 'user' AND `target_id` = " . $userId . " AND `usado` = 0 AND `tipo` = 'ataque'"
        );
        return (int)(isset($row['total']) ? $row['total'] : 0);
    }

    /** Bono de ataque pendiente de una alianza (Cofre de Alianza). */
    public static function getBonoAlly($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return 0;
        $p   = self::prefix();
        $row = self::db()->selectSingle(
            "SELECT COALESCE(SUM(`bonus_pct`), 0) AS total FROM `" . $p . "war_bonos`
             WHERE `scope` = 'ally' AND `target_id` = " . $allyId . " AND `usado` = 0 AND `tipo` = 'ally_ataque'"
        );
        return (int)(isset($row['total']) ? $row['total'] : 0);
    }

    /** Marca como usados los bonos de los participantes de una batalla. */
    public static function marcarBonosUsados($battleId, $userIds, $allyIds)
    {
        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        $userIds = array_map('intval', (array)$userIds);
        $allyIds = array_map('intval', (array)$allyIds);
        if (empty($userIds) && empty($allyIds)) return;

        $inUser = !empty($userIds) ? implode(',', $userIds) : '0';
        $inAlly = !empty($allyIds) ? implode(',', $allyIds) : '0';
        $battleId = (int)$battleId;

        self::db()->query(
            "UPDATE `" . $p . "war_bonos`
             SET `usado` = 1, `battle_id` = " . $battleId . "
             WHERE (`scope` = 'user' AND `target_id` IN (" . $inUser . "))
                OR (`scope` = 'ally' AND `target_id` IN (" . $inAlly . "))"
        );
        unset($now);
    }

    // ============================================================
    // LOTES DE NAVES (al planeta principal)
    // ============================================================

    private static function entregarNaves($userId, $col, $cantidad)
    {
        $userId   = (int)$userId;
        $cantidad = (int)$cantidad;
        $col      = (string)$col;
        if ($userId <= 0 || $cantidad <= 0) return false;
        if (!isset(WarHelper::$PESOS_NAVES[$col]) && !isset(WarHelper::$PESOS_DEFENSAS[$col])) return false;

        $p = self::prefix();
        $row = self::db()->selectSingle(
            "SELECT `id_planet` FROM `" . $p . "users` WHERE `id` = " . $userId . " LIMIT 1"
        );
        if (empty($row['id_planet'])) return false;
        $planetId = (int)$row['id_planet'];

        return (bool)self::db()->query(
            "UPDATE `" . $p . "planets` SET `" . $col . "` = `" . $col . "` + " . $cantidad . " WHERE `id` = " . $planetId
        );
    }

    // ============================================================
    // CONTENEDORES NUEVOS (estandar / reforzado / temporada)
    // ============================================================

    private static function ensureMarketRow($userId)
    {
        $userId = (int)$userId;
        $p  = self::prefix();
        $row = self::db()->selectSingle(
            "SELECT `user_id` FROM `" . $p . "users_market` WHERE `user_id` = " . $userId . " LIMIT 1"
        );
        if (empty($row)) {
            self::db()->query(
                "INSERT IGNORE INTO `" . $p . "users_market` (`user_id`) VALUES (" . $userId . ")"
            );
        }
    }

    public static function addContenedor($userId, $kind, $cantidad = 1)
    {
        $userId = (int)$userId;
        $cantidad = max(1, (int)$cantidad);
        if (!isset(self::$CONTENEDORES[$kind])) return false;

        $col = self::$CONTENEDORES[$kind]['col'];
        self::ensureMarketRow($userId);
        $p = self::prefix();
        return (bool)self::db()->query(
            "UPDATE `" . $p . "users_market` SET `" . $col . "` = `" . $col . "` + " . $cantidad . " WHERE `user_id` = " . $userId
        );
    }

    public static function getUserBoxes($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) return array();
        $p = self::prefix();
        $row = self::db()->selectSingle(
            "SELECT `box_estandar`, `box_reforzado`, `box_temporada` FROM `" . $p . "users_market` WHERE `user_id` = " . $userId . " LIMIT 1"
        );
        if (empty($row)) $row = array('box_estandar' => 0, 'box_reforzado' => 0, 'box_temporada' => 0);
        return array(
            'estandar'  => (int)$row['box_estandar'],
            'reforzado' => (int)$row['box_reforzado'],
            'temporada' => (int)$row['box_temporada'],
        );
    }

    /**
     * Abre un contenedor nuevo y entrega el premio de guerra.
     * Devuelve array('ok', 'msg') — el mensaje describe el premio.
     */
    public static function openContenedor($userId, $kind)
    {
        $userId = (int)$userId;
        if (!isset(self::$CONTENEDORES[$kind])) {
            return array('ok' => false, 'msg' => 'Contenedor desconocido.');
        }

        // El contenedor de temporada exige temporada WAR activa
        if ($kind === 'temporada' && !WarHelper::seasonActive()) {
            return array('ok' => false, 'msg' => 'El contenedor de temporada solo se abre con una temporada WAR activa.');
        }

        $col = self::$CONTENEDORES[$kind]['col'];
        $p   = self::prefix();
        self::ensureMarketRow($userId);
        $ok = self::db()->query(
            "UPDATE `" . $p . "users_market` SET `" . $col . "` = `" . $col . "` - 1
             WHERE `user_id` = " . $userId . " AND `" . $col . "` >= 1"
        );
        if (!$ok) {
            return array('ok' => false, 'msg' => 'No tienes ese contenedor.');
        }

        $cfg     = self::$CONTENEDORES[$kind];
        $premios = array();

        // 1) Monedas de Guerra (siempre una cantidad en el rango del contenedor)
        $monedas = rand($cfg['monedas'][0], $cfg['monedas'][1]);
        self::addMonedas($userId, $monedas);
        $premios[] = $monedas . ' Monedas de Guerra';

        // 2) Cofre de guerra (probabilidad por contenedor)
        if (rand(1, 100) <= (int)$cfg['peso_cofre']) {
            $tipos = array('I', 'II', 'III', 'IV', 'V');
            $tipo  = $tipos[array_rand($tipos)];
            self::addCofre($userId, $tipo);
            $premios[] = 'Cofre de guerra tipo ' . $tipo;
        }

        // 3) Copia de Carta de Heroe
        $cartaMsg = '';
        if (class_exists('WarCardsHelper') && rand(1, 100) <= (int)$cfg['p_carta']) {
            $carta = WarCardsHelper::grantRandom($userId, 0);
            if (!empty($carta)) {
                $cartaMsg = 'Copia de ' . $carta['nombre'] . ' (' . $carta['codigo'] . ')';
                $premios[] = $cartaMsg;
            }
        }

        WarHelper::log($userId, 'contenedor_war_open',
            'Contenedor ' . $kind . ': ' . implode(' + ', $premios));

        return array('ok' => true, 'msg' => 'Premios: ' . implode(' + ', $premios));
    }

    // ============================================================
    // COFRES DE GUERRA (war_chests, tipos I-VII)
    // ============================================================

    public static function addCofre($userId, $tipo, $battleId = 0)
    {
        $userId = (int)$userId;
        $tipo   = (string)$tipo;
        if ($userId <= 0 || $tipo === '') return false;

        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        $rarro = in_array($tipo, array('VI', 'VII')) ? 1 : 0;
        return (bool)self::db()->query(
            "INSERT INTO `" . $p . "war_chests` (`user_id`, `tipo`, `cantidad`, `rarro`, `battle_id`, `fecha`)
             VALUES (" . $userId . ", '" . self::esc($tipo) . "', 1, " . $rarro . ", " . (int)$battleId . ", " . $now . ")"
        );
    }

    // ============================================================
    // INSCRIPCION DE TEMPORADA (gratis por defecto, D6)
    // ============================================================

    /**
     * Cobra la inscripcion de temporada si el admin la configuro.
     * Recursos -> planeta principal del declarante; NTX-20 -> saldo del jugador.
     * Devuelve array('ok' => bool, 'msg' => string).
     */
    public static function cobrarInscripcion($userId)
    {
        $userId = (int)$userId;
        $s      = WarHelper::getSeason();
        $modo   = isset($s['inscripcion_modo']) ? $s['inscripcion_modo'] : 'gratis';
        $monto  = (int)(isset($s['inscripcion_monto']) ? $s['inscripcion_monto'] : 0);

        if ($modo === 'gratis' || $monto <= 0) {
            return array('ok' => true, 'msg' => '');
        }

        $p = self::prefix();

        if ($modo === 'ntx20') {
            $row = self::db()->selectSingle(
                "SELECT `ntx20` FROM `" . $p . "users` WHERE `id` = " . $userId . " LIMIT 1"
            );
            if (empty($row) || (int)$row['ntx20'] < $monto) {
                return array('ok' => false, 'msg' => 'Inscripcion: necesitas ' . $monto . ' NTX-20.');
            }
            self::db()->query(
                "UPDATE `" . $p . "users` SET `ntx20` = `ntx20` - " . $monto . " WHERE `id` = " . $userId . " AND `ntx20` >= " . $monto
            );
            return array('ok' => true, 'msg' => 'Inscripcion pagada: ' . $monto . ' NTX-20.');
        }

        // Recursos (desde el planeta principal del declarante)
        $recurso = (string)(isset($s['inscripcion_recurso']) ? $s['inscripcion_recurso'] : 'metal');
        $permitidos = array('metal', 'crystal', 'deuterium');
        if (!in_array($recurso, $permitidos)) $recurso = 'metal';

        $row = self::db()->selectSingle(
            "SELECT `id_planet` FROM `" . $p . "users` WHERE `id` = " . $userId . " LIMIT 1"
        );
        $planetId = !empty($row['id_planet']) ? (int)$row['id_planet'] : 0;
        if ($planetId <= 0) return array('ok' => false, 'msg' => 'No se encontro tu planeta principal.');

        $ok = self::db()->query(
            "UPDATE `" . $p . "planets` SET `" . $recurso . "` = `" . $recurso . "` - " . $monto . "
             WHERE `id` = " . $planetId . " AND `" . $recurso . "` >= " . $monto
        );
        if (!$ok) {
            return array('ok' => false, 'msg' => 'Inscripcion: necesitas ' . $monto . ' de ' . $recurso . ' en tu planeta principal.');
        }
        return array('ok' => true, 'msg' => 'Inscripcion pagada: ' . $monto . ' de ' . $recurso . '.');
    }
}
