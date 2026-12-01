<?php
/**
 * AstroIO - ImprovementHelper v1.8 (v2.4.26)
 * Sistema de Mejoras para Naves y Defensas - REDESIGN COMPLETO
 * Archivo: includes/classes/ImprovementHelper.class.php
 *
 * Cambios v2.4.26:
 *  - 10 ranuras de equipacion (antes 4).
 *  - Desequipar NO penaliza: la mejora vuelve al Stock conservando su
 *    durabilidad y se puede equipar de nuevo cuando se quiera.
 *  - Equipar una ranura ocupada ya NO destruye la mejora anterior:
 *    tambien vuelve al Stock completa.
 *  - Vender funciona aunque la mejora este equipada (se desequipa sola)
 *    y el precio de venta es el mismo equipada o desequipada (40%).
 *  - Boton DESINSTALAR TODO (vuelta de todas las ranuras al Stock).
 *  - getUnitInfo(): datos de la unidad para el panel estilo nuevo
 *    (fuego rapido, estructura, ataque, escudo, carga, velocidad, consumo).
 */

class ImprovementHelper
{
    /**
     * v2.4.26 - Numero de ranuras de equipacion por unidad.
     * Antes eran 4 (tabla users_improvements_eq, columna slot).
     */
    const MAX_SLOTS = 10;

    private static function prefix(): string
    {
        if (defined('DB_PREFIX')) return DB_PREFIX;
        if (defined('PREFIX'))    return PREFIX;
        return 'uni1_';
    }

    // ============================================
    // UTILIDADES DE ICONOS Y ESPECIFICACIONES
    // ============================================

    /**
     * v2.4.22 - Imagen de cada mejora (estilo del proyecto).
     * Cada cadena (chain_id) tiene su imagen SVG en
     * styles/images/improvements/chain_<id>.svg. Fallback: generic.svg.
     */
    public static function imgForChain($chainId): string
    {
        $cid = (int)$chainId;
        $file = 'styles/images/improvements/chain_' . $cid . '.svg';
        if ($cid > 0 && defined('ROOT_PATH') && is_file(ROOT_PATH . $file)) {
            return $file;
        }
        return 'styles/images/improvements/generic.svg';
    }

    /**
     * v2.4.22 - Nivel en numeros romanos (estilo del Stock de Mejoras).
     */
    public static function romanLevel($level): string
    {
        $map = [1 => 'I', 2 => 'II', 3 => 'III', 4 => 'IV', 5 => 'V',
                6 => 'VI', 7 => 'VII', 8 => 'VIII', 9 => 'IX', 10 => 'X',
                11 => 'XI', 12 => 'XII', 13 => 'XIII', 14 => 'XIV', 15 => 'XV'];
        $lv = (int)$level;
        return isset($map[$lv]) ? $map[$lv] : (string)$lv;
    }

    public static function getStatIcon($stat): string
    {
        $icons = [
            'ataque'    => '⚔️',
            'defensa'   => '🛡️',
            'escudo'    => '🔵',
            'motriz'    => '💨',
            'logistica' => '📦',
            'cadencia'  => '🔄',
            'precision' => '🎯'
        ];
        return isset($icons[$stat]) ? $icons[$stat] : '📦';
    }

    public static function getStatName($stat): string
    {
        $names = [
            'ataque'    => 'Ataque',
            'defensa'   => 'Defensa',
            'escudo'    => 'Escudo',
            'motriz'    => 'Motriz',
            'logistica' => 'Logistica',
            'cadencia'  => 'Cadencia',
            'precision' => 'Precision'
        ];
        return isset($names[$stat]) ? $names[$stat] : $stat;
    }

    private static function getBonusPercentage($level): int
    {
        $tiers = [
            1 => 3, 2 => 6, 3 => 10, 4 => 15, 5 => 20,
            6 => 25, 7 => 30, 8 => 35, 9 => 40, 10 => 45,
            11 => 50, 12 => 55, 13 => 60, 14 => 65, 15 => 70
        ];
        return $tiers[(int)$level] ?? 0;
    }

    /**
     * Calcula el precio dinámico según el nivel (1-15).
     * Máximo absoluto: 30,000 MO.
     */
    private static function getCalculatedPrice($level, $type = 'simple'): int
    {
        $prices = [
            1 => 1000,   2 => 1250,   3 => 1600,   4 => 2050,   5 => 2650,
            6 => 3350,   7 => 4300,   8 => 5450,   9 => 7000,   10 => 8900,
            11 => 11300, 12 => 14400, 13 => 18400, 14 => 23400, 15 => 30000
        ];
        return isset($prices[(int)$level]) ? $prices[(int)$level] : 0;
    }

    /**
     * Genera el texto de especificaciones de un item
     */
    public static function getSpec($item): string
    {
        if (!$item) return '';
        $pct = self::getBonusPercentage((int)$item['level']);
        $stat1 = isset($item['stat1']) ? $item['stat1'] : '';
        $stat2 = isset($item['stat2']) ? $item['stat2'] : '';

        $out = '';
        if (!empty($stat1)) {
            $out .= self::getStatIcon($stat1) . ' +' . $pct . '% ' . self::getStatName($stat1);
        }
        if (!empty($stat2)) {
            if (!empty($out)) $out .= ' / ';
            $out .= self::getStatIcon($stat2) . ' +' . $pct . '% ' . self::getStatName($stat2);
        }
        return $out;
    }

    /**
     * Añade icon y spec a cada fila del resultado
     */
    private static function enrich(array $rows): array
    {
        foreach ($rows as &$row) {
            if (isset($row['stat1']) && !empty($row['stat1'])) {
                $row['icon_display'] = self::getStatIcon($row['stat1']);
            } else {
                $row['icon_display'] = '📦';
            }
            $row['img'] = self::imgForChain(isset($row['chain_id']) ? $row['chain_id'] : 0);
            $row['roman'] = self::romanLevel(isset($row['level']) ? $row['level'] : 1);
            $row['spec'] = self::getSpec($row);

            // Sobrescribimos el precio con el valor calculado
            if (isset($row['level'])) {
                $type = isset($row['type']) ? $row['type'] : 'simple';
                $row['price'] = self::getCalculatedPrice((int)$row['level'], $type);
                // v2.4.26: precio de venta (40%, igual equipada o desequipada)
                $row['sell_price'] = floor(((int)$row['price']) * 0.40);
            }
        }
        return $rows;
    }

    // ============================================
    // TEMPORADAS
    // ============================================

    public static function getActiveSeasons(): array
    {
        global $db;
        $prefix = self::prefix();
        $rows = $db->select(
            "SELECT `season_number` FROM `".$prefix."improvements_seasons`
             WHERE `active` = 1 ORDER BY `season_number` ASC"
        );
        $seasons = [];
        foreach ($rows as $row) {
            $seasons[] = (int)$row['season_number'];
        }
        return $seasons;
    }

    public static function isSeasonActive($season): bool
    {
        $active = self::getActiveSeasons();
        return in_array((int)$season, $active);
    }

    public static function getAllSeasons(): array
    {
        global $db;
        $prefix = self::prefix();
        return $db->select(
            "SELECT * FROM `".$prefix."improvements_seasons`
             ORDER BY `season_number` ASC"
        );
    }

    public static function getSeasonInfo($season): ?array
    {
        global $db;
        $prefix = self::prefix();
        return $db->selectSingle(
            "SELECT * FROM `".$prefix."improvements_seasons`
             WHERE `season_number` = :num",
            [':num' => (int)$season]
        );
    }

    public static function setSeasonActive($season, $active, $mode = 'manual', $dateStart = 0, $dateEnd = 0): bool
    {
        global $db;
        $prefix = self::prefix();

        $exists = self::getSeasonInfo($season);
        if (!$exists) return false;

        $db->update(
            "UPDATE `".$prefix."improvements_seasons`
             SET `active` = :act, `mode` = :mode,
                 `date_start` = :ds, `date_end` = :de,
                 `updated_at` = :now
             WHERE `season_number` = :num",
            [
                ':act'  => (int)$active ? 1 : 0,
                ':mode' => $mode,
                ':ds'   => (int)$dateStart,
                ':de'   => (int)$dateEnd,
                ':now'  => time(),
                ':num'  => (int)$season
            ]
        );
        return true;
    }

    public static function processAutoSeasons(): void
    {
        global $db;
        $prefix = self::prefix();
        $now = time();

        $rows = $db->select(
            "SELECT * FROM `".$prefix."improvements_seasons`
             WHERE `mode` = 'auto'"
        );

        foreach ($rows as $row) {
            $season = (int)$row['season_number'];
            $start  = (int)$row['date_start'];
            $end    = (int)$row['date_end'];

            $shouldBeActive = 0;
            if ($start > 0 && $end > 0 && $now >= $start && $now <= $end) {
                $shouldBeActive = 1;
            }

            if ((int)$row['active'] !== $shouldBeActive) {
                $db->update(
                    "UPDATE `".$prefix."improvements_seasons`
                     SET `active` = :act, `updated_at` = :now
                     WHERE `season_number` = :num",
                    [
                        ':act' => $shouldBeActive,
                        ':now' => $now,
                        ':num' => $season
                    ]
                );
            }
        }
    }

    // ============================================
    // CATALOGO
    // ============================================

    public static function getCatalog($category = 'todas', $type = 'todas'): array
    {
        global $db;
        $prefix = self::prefix();

        $activeSeasons = self::getActiveSeasons();
        if (empty($activeSeasons)) {
            return [];
        }

        $placeholders = [];
        $params = [];
        foreach ($activeSeasons as $i => $s) {
            $key = ':s' . $i;
            $placeholders[] = $key;
            $params[$key] = $s;
        }

        $extra = '';
        if ($type !== 'todas') {
            $extra .= " AND `type` = :type";
            $params[':type'] = $type;
        }

        $catQuery = "";
        if ($category !== 'todas') {
            $catQuery = " AND `category` = :cat";
            $params[':cat'] = $category;
        }

        $rows = $db->select(
            "SELECT * FROM `".$prefix."improvements_catalog`
             WHERE `season` IN (".implode(',', $placeholders).")".$catQuery.$extra."
             ORDER BY `season`, `category`, `chain_id`, `level`",
            $params
        );

        $rows = self::enrich($rows);

        $catalog = [];
        foreach ($rows as $row) {
            $catalog[$row['id']] = $row;
        }
        return $catalog;
    }

    public static function getItem($itemId): ?array
    {
        global $db;
        $prefix = self::prefix();
        $item = $db->selectSingle(
            "SELECT * FROM `".$prefix."improvements_catalog` WHERE `id` = :id",
            [':id' => (int)$itemId]
        );

        // Sobrescribimos el precio con el valor calculado
        if ($item) {
            $item['price'] = self::getCalculatedPrice((int)$item['level'], $item['type']);
            // v2.4.26: precio de venta (40%, igual equipada o desequipada)
            $item['sell_price'] = floor(((int)$item['price']) * 0.40);
        }

        return $item;
    }

    // ============================================
    // INVENTARIO
    // ============================================

    public static function getInventory($userId): array
    {
        global $db;
        $prefix = self::prefix();
        $rows = $db->select(
            "SELECT i.*, c.chain_id, c.chain_name, c.icon, c.level, c.category, c.type, c.price, c.stat1, c.stat2
             FROM `".$prefix."users_improvements_inv` i
             JOIN `".$prefix."improvements_catalog` c ON i.item_id = c.id
             WHERE i.user_id = :uid
             ORDER BY c.chain_id, c.level",
            [':uid' => (int)$userId]
        );
        return self::enrich($rows);
    }

    public static function countInventorySlots($userId): int
    {
        global $db;
        $prefix = self::prefix();
        $row = $db->selectSingle(
            "SELECT COUNT(*) as total FROM `".$prefix."users_improvements_inv` WHERE `user_id` = :uid",
            [':uid' => (int)$userId]
        );
        return $row ? (int)$row['total'] : 0;
    }

    // ============================================
    // EQUIPADAS
    // ============================================

    public static function getEquipped($userId, $unitId): array
    {
        global $db;
        $prefix = self::prefix();
        $rows = $db->select(
            "SELECT e.*, c.chain_id, c.chain_name, c.icon, c.stat1, c.stat2, c.type
             FROM `".$prefix."users_improvements_eq` e
             JOIN `".$prefix."improvements_catalog` c ON e.item_id = c.id
             WHERE e.user_id = :uid AND e.unit_id = :unit
             ORDER BY e.slot ASC",
            [':uid' => (int)$userId, ':unit' => (int)$unitId]
        );
        $rows = self::enrich($rows);

        // v2.4.26: 10 ranuras (antes 4)
        $eq = [];
        for ($s = 1; $s <= self::MAX_SLOTS; $s++) {
            $eq[$s] = null;
        }
        foreach ($rows as $row) {
            $eq[(int)$row['slot']] = $row;
        }
        return $eq;
    }

    public static function canEquip($userId, $unitId, $newItemId, $slot): bool
    {
        $newItem = self::getItem($newItemId);
        if (!$newItem) return false;

        $slot = (int)$slot;
        // v2.4.26: ranuras 1 a 10
        if ($slot < 1 || $slot > self::MAX_SLOTS) return false;

        $newLevel = (int)$newItem['level'];
        $equipped = self::getEquipped($userId, $unitId);
        $currentInSlot = $equipped[$slot];

        if ($currentInSlot) {
            // v2.4.26: en una ranura ocupada solo se permite SUBIR de nivel
            // (la mejora anterior vuelve al Stock completa, no se destruye)
            if ((int)$currentInSlot['level'] !== $newLevel - 1) {
                return false;
            }
        }
        // v2.4.26: en una ranura VACIA se puede equipar cualquier nivel.
        // Asi una mejora desequipada se puede equipar de nuevo sin perder
        // su nivel ni su durabilidad.

        // Regla de progresion escalonada (max 1 nivel de diferencia entre ranuras)
        $levels = [];
        foreach ($equipped as $s => $item) {
            if ($item && $s != $slot) { // Excluir el item de esta ranura porque lo vamos a reemplazar
                $levels[] = (int)$item['level'];
            }
        }
        $levels[] = $newLevel;

        if (!empty($levels)) {
            $min = min($levels);
            $max = max($levels);
            if (($max - $min) > 1) return false;
        }

        return true;
    }

    public static function equip($userId, $unitId, $slot, $itemId): bool
    {
        global $db;
        $prefix = self::prefix();

        if (!self::canEquip($userId, $unitId, $itemId, $slot)) return false;

        $item = self::getItem($itemId);
        if (!$item) return false;
        $level = (int)$item['level'];
        $slot  = (int)$slot;

        // v2.4.26: la mejora tiene que estar en el Stock para poder equiparla
        $have = $db->selectSingle(
            "SELECT `quantity` FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );
        if (!$have || (int)$have['quantity'] < 1) return false;

        $equipped = self::getEquipped($userId, $unitId);
        $currentInSlot = $equipped[$slot];

        // 1. v2.4.26: si habia una mejora en la ranura vuelve al Stock
        //    completa (antes se destruia). Sin penalizacion y conservando
        //    su nivel y su durabilidad.
        if ($currentInSlot) {
            self::returnItemToInventory($userId, (int)$currentInSlot['item_id']);
        }

        // 2. Descontar el nuevo item del inventario
        $db->update(
            "UPDATE `".$prefix."users_improvements_inv` SET `quantity` = `quantity` - 1
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );

        $db->delete(
            "DELETE FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item AND `quantity` <= 0",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );

        // 3. Guardar la mejora en la ranura
        if ($currentInSlot) {
            $db->update(
                "UPDATE `".$prefix."users_improvements_eq`
                 SET `item_id` = :item, `level` = :lvl
                 WHERE `user_id` = :uid AND `unit_id` = :unit AND `slot` = :slot",
                [
                    ':uid'  => (int)$userId,
                    ':unit' => (int)$unitId,
                    ':slot' => $slot,
                    ':item' => (int)$itemId,
                    ':lvl'  => $level
                ]
            );
        } else {
            $db->insert(
                "INSERT INTO `".$prefix."users_improvements_eq`
                 (`user_id`, `unit_id`, `slot`, `item_id`, `level`)
                 VALUES (:uid, :unit, :slot, :item, :lvl)",
                [
                    ':uid'   => (int)$userId,
                    ':unit'  => (int)$unitId,
                    ':slot'  => $slot,
                    ':item'  => (int)$itemId,
                    ':lvl'   => $level
                ]
            );
        }

        self::log($userId, 'equipar', "Equipo item $itemId en unidad $unitId slot $slot (10 ranuras)");
        return true;
    }

    public static function unequip($userId, $unitId, $slot): bool
    {
        global $db;
        $prefix = self::prefix();

        $slot = (int)$slot;
        $equipped = self::getEquipped($userId, $unitId);
        if (!$equipped[$slot]) return false;

        $itemId = (int)$equipped[$slot]['item_id'];

        // Eliminar de equipadas
        $db->delete(
            "DELETE FROM `".$prefix."users_improvements_eq`
             WHERE `user_id` = :uid AND `unit_id` = :unit AND `slot` = :slot",
            [':uid' => (int)$userId, ':unit' => (int)$unitId, ':slot' => $slot]
        );

        // v2.4.26: la mejora vuelve al Stock SIN penalizacion y conservando
        // su durabilidad (antes se marcaba como penalizada y vendia al 20%).
        // Sin limite de unidades: una mejora desequipada nunca se pierde y
        // el jugador la puede equipar de nuevo cuando quiera.
        self::returnItemToInventory($userId, $itemId);

        self::log($userId, 'desequipar', "Desequipo item $itemId de unidad $unitId slot $slot (durabilidad conservada)");
        return true;
    }

    // ============================================
    // BONOS
    // ============================================

    public static function getBonuses($userId, $unitId): array
    {
        $equipped = self::getEquipped($userId, $unitId);
        $bonuses = [
            'ataque'    => 1.0,
            'defensa'   => 1.0,
            'escudo'    => 1.0,
            'motriz'    => 1.0,
            'logistica' => 1.0,
            'cadencia'  => 1.0,
            'precision' => 1.0
        ];

        foreach ($equipped as $item) {
            if (!$item) continue;
            $mult = 1 + (self::getBonusPercentage((int)$item['level']) / 100);

            if (!empty($item['stat1']) && isset($bonuses[$item['stat1']])) {
                $bonuses[$item['stat1']] *= $mult;
            }
            if (!empty($item['stat2']) && isset($bonuses[$item['stat2']])) {
                $bonuses[$item['stat2']] *= $mult;
            }
        }
        return $bonuses;
    }

    // ============================================
    // COMPRAR
    // ============================================

    public static function buy($userId, $itemId): array
    {
        global $db;
        $prefix = self::prefix();

        $user = $db->selectSingle(
            "SELECT `improvements_compras_hoy`, `improvements_ultima_compra`, `darkmatter`
             FROM `".$prefix."users` WHERE `id` = :uid",
            [':uid' => (int)$userId]
        );

        if (!$user) return ['error' => 'Usuario no encontrado'];

        $hoy = date('Y-m-d');
        $ultima = ($user['improvements_ultima_compra'] > 0) ? date('Y-m-d', $user['improvements_ultima_compra']) : '';

        if ($hoy != $ultima) {
            $db->update(
                "UPDATE `".$prefix."users` SET `improvements_compras_hoy` = 0, `improvements_ultima_compra` = :time
                 WHERE `id` = :uid",
                [':time' => time(), ':uid' => (int)$userId]
            );
            $user['improvements_compras_hoy'] = 0;
        }

        if ((int)$user['improvements_compras_hoy'] >= 7) {
            return ['error' => 'Limite diario alcanzado (7 compras)'];
        }

        $item = self::getItem($itemId);
        if (!$item) return ['error' => 'Item no existe'];

        // VALIDAR TEMPORADA ACTIVA
        if (!self::isSeasonActive($item['season'])) {
            return ['error' => 'Esta mejora no esta disponible en este momento (temporada inactiva)'];
        }

        if ((int)$user['darkmatter'] < (int)$item['price']) {
            return ['error' => 'Materia Oscura insuficiente'];
        }

        $slots = self::countInventorySlots($userId);
        $yaTiene = $db->selectSingle(
            "SELECT * FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );

        if (!$yaTiene && $slots >= 30) {
            return ['error' => 'Inventario lleno (30 espacios)'];
        }

        // VALIDACION: Verificar maximo 5 unidades ANTES de descontar MO
        if ($yaTiene && (int)$yaTiene['quantity'] >= 5) {
            return ['error' => 'Ya tienes 5 unidades de este item'];
        }

        // 🆕 Descontar MO en base de datos con verificación estricta
        $afectadas = $db->update(
            "UPDATE `".$prefix."users` SET `darkmatter` = `darkmatter` - :price WHERE `id` = :uid AND `darkmatter` >= :price",
            [':price' => (int)$item['price'], ':uid' => (int)$userId]
        );

        if ($afectadas === 0) {
            return ['error' => 'Error crítico: No se pudo descontar la Materia Oscura (posible saldo insuficiente o error de base de datos).'];
        }

        if (isset($GLOBALS['USER']['darkmatter'])) {
            $GLOBALS['USER']['darkmatter'] -= (int)$item['price'];
            if ($GLOBALS['USER']['darkmatter'] < 0) $GLOBALS['USER']['darkmatter'] = 0;
        }

        if ($yaTiene) {
            $db->update(
                "UPDATE `".$prefix."users_improvements_inv` SET `quantity` = `quantity` + 1
                 WHERE `id` = :id",
                [':id' => (int)$yaTiene['id']]
            );
        } else {
            $db->insert(
                "INSERT INTO `".$prefix."users_improvements_inv`
                 (`user_id`, `item_id`, `quantity`, `is_penalized`, `fecha_obtencion`)
                 VALUES (:uid, :item, 1, 0, :time)",
                [
                    ':uid'  => (int)$userId,
                    ':item' => (int)$itemId,
                    ':time' => time()
                ]
            );
        }

        $db->update(
            "UPDATE `".$prefix."users` SET `improvements_compras_hoy` = `improvements_compras_hoy` + 1
             WHERE `id` = :uid",
            [':uid' => (int)$userId]
        );

        self::log($userId, 'comprar', "Compro item $itemId por ".$item['price']." MO");
        return ['success' => true];
    }

    // ============================================
    // VENDER
    // ============================================

    public static function sell($userId, $itemId, $quantity = 1, $preferEquipped = false): array
    {
        global $db;
        $prefix = self::prefix();
        $quantity = max(1, (int)$quantity);

        $item = self::getItem($itemId);
        if (!$item) return ['error' => 'Item no existe'];

        $inv = $db->selectSingle(
            "SELECT * FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );
        $invQty = ($inv && (int)$inv['quantity'] > 0) ? (int)$inv['quantity'] : 0;

        // v2.4.26: para la venta NO importa si la mejora esta desequipada o no:
        // las unidades equipadas en las ranuras tambien se pueden vender
        // (se desequipan solas al venderlas).
        $eqRows = $db->select(
            "SELECT * FROM `".$prefix."users_improvements_eq`
             WHERE `user_id` = :uid AND `item_id` = :item ORDER BY `slot` ASC",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );
        $eqCount = $eqRows ? count($eqRows) : 0;

        $total = $invQty + $eqCount;
        if ($total < $quantity) {
            return ['error' => 'No tienes suficientes unidades'];
        }

        // v2.4.26: precio de venta 40% SIEMPRE. Ya no existe la penalizacion
        // del 20%: da igual si la mejora estuvo equipada o desequipada.
        $precioVenta = floor($item['price'] * 0.40) * $quantity;

        // Decidir de donde salen las unidades vendidas
        if ($preferEquipped) {
            $fromEq  = min($quantity, $eqCount);
            $fromInv = $quantity - $fromEq;
        } else {
            $fromInv = min($quantity, $invQty);
            $fromEq  = $quantity - $fromInv;
        }

        // 1) Consumir del Stock
        if ($fromInv > 0 && $inv) {
            $db->update(
                "UPDATE `".$prefix."users_improvements_inv` SET `quantity` = `quantity` - :qty
                 WHERE `id` = :id",
                [':qty' => $fromInv, ':id' => (int)$inv['id']]
            );

            $db->delete(
                "DELETE FROM `".$prefix."users_improvements_inv`
                 WHERE `id` = :id AND `quantity` <= 0",
                [':id' => (int)$inv['id']]
            );
        }

        // 2) Consumir de las ranuras equipadas (se desequipan al vender)
        if ($fromEq > 0 && $eqRows) {
            $borradas = 0;
            foreach ($eqRows as $row) {
                if ($borradas >= $fromEq) break;
                $db->delete(
                    "DELETE FROM `".$prefix."users_improvements_eq` WHERE `id` = :id",
                    [':id' => (int)$row['id']]
                );
                $borradas++;
            }
            self::log($userId, 'vender', "Vendio $borradas x item $itemId directamente desde las ranuras");
        }

        // Sumar MO en base de datos y actualizar variable global
        $db->update(
            "UPDATE `".$prefix."users` SET `darkmatter` = `darkmatter` + :gan WHERE `id` = :uid",
            [':gan' => $precioVenta, ':uid' => (int)$userId]
        );

        if (isset($GLOBALS['USER']['darkmatter'])) {
            $GLOBALS['USER']['darkmatter'] += $precioVenta;
        }

        self::log($userId, 'vender', "Vendio $quantity x item $itemId por $precioVenta MO");
        return ['success' => true, 'ganancia' => $precioVenta];
    }

    // ============================================
    // FUSIONAR
    // ============================================

    public static function fuse($userId, $itemId): array
    {
        global $db;
        $prefix = self::prefix();

        $item = self::getItem($itemId);
        if (!$item) return ['error' => 'Item no existe'];
        if ((int)$item['level'] >= 7) return ['error' => 'Nivel maximo de fusion alcanzado (7)'];

        $inv = $db->selectSingle(
            "SELECT * FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );

        if (!$inv || (int)$inv['quantity'] < 3) {
            return ['error' => 'Necesitas 3 unidades para fusionar'];
        }

        $nextItem = $db->selectSingle(
            "SELECT * FROM `".$prefix."improvements_catalog`
             WHERE `chain_id` = :chain AND `level` = :lvl",
            [':chain' => (int)$item['chain_id'], ':lvl' => (int)$item['level'] + 1]
        );

        if (!$nextItem) return ['error' => 'No existe item superior'];

        $nextInv = $db->selectSingle(
            "SELECT * FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$nextItem['id']]
        );

        // Validar limite antes de tocar el inventario
        if ($nextInv && (int)$nextInv['quantity'] >= 5) {
            return ['error' => 'Ya tienes 5 unidades del item superior'];
        }

        $db->update(
            "UPDATE `".$prefix."users_improvements_inv` SET `quantity` = `quantity` - 3
             WHERE `id` = :id",
            [':id' => (int)$inv['id']]
        );

        $db->delete(
            "DELETE FROM `".$prefix."users_improvements_inv`
             WHERE `id` = :id AND `quantity` <= 0",
            [':id' => (int)$inv['id']]
        );

        if ($nextInv) {
            $db->update(
                "UPDATE `".$prefix."users_improvements_inv` SET `quantity` = `quantity` + 1
                 WHERE `id` = :id",
                [':id' => (int)$nextInv['id']]
            );
        } else {
            $db->insert(
                "INSERT INTO `".$prefix."users_improvements_inv`
                 (`user_id`, `item_id`, `quantity`, `is_penalized`, `fecha_obtencion`)
                 VALUES (:uid, :item, 1, 0, :time)",
                [
                    ':uid'  => (int)$userId,
                    ':item' => (int)$nextItem['id'],
                    ':time' => time()
                ]
            );
        }

        self::log($userId, 'fusionar', "Fusiono 3 x item $itemId en item ".$nextItem['id']);
        return ['success' => true];
    }

    // ============================================
    // v2.4.26 - DEVOLVER AL STOCK (sin penalizacion)
    // ============================================

    /**
     * Devuelve una mejora al inventario del jugador conservando todo:
     * sin marcarla como penalizada (is_penalized = 0) y sin limites.
     * Se usa al desequipar y al reemplazar una mejora por otra mejor.
     */
    private static function returnItemToInventory($userId, $itemId): void
    {
        global $db;
        $prefix = self::prefix();

        $check = $db->selectSingle(
            "SELECT * FROM `".$prefix."users_improvements_inv`
             WHERE `user_id` = :uid AND `item_id` = :item",
            [':uid' => (int)$userId, ':item' => (int)$itemId]
        );

        if ($check) {
            $db->update(
                "UPDATE `".$prefix."users_improvements_inv`
                 SET `quantity` = `quantity` + 1, `is_penalized` = 0
                 WHERE `id` = :id",
                [':id' => (int)$check['id']]
            );
        } else {
            $db->insert(
                "INSERT INTO `".$prefix."users_improvements_inv`
                 (`user_id`, `item_id`, `quantity`, `is_penalized`, `fecha_obtencion`)
                 VALUES (:uid, :item, 1, 0, :time)",
                [
                    ':uid'  => (int)$userId,
                    ':item' => (int)$itemId,
                    ':time' => time()
                ]
            );
        }
    }

    // ============================================
    // v2.4.26 - DESINSTALAR TODO
    // ============================================

    /**
     * Quita TODAS las mejoras equipadas de la unidad y las devuelve al
     * Stock conservando su durabilidad. Devuelve cuantas se quitaron.
     */
    public static function uninstallAll($userId, $unitId): int
    {
        $equipped = self::getEquipped($userId, $unitId);
        $quitadas = 0;

        for ($s = 1; $s <= self::MAX_SLOTS; $s++) {
            if (!empty($equipped[$s]) && self::unequip($userId, $unitId, $s)) {
                $quitadas++;
            }
        }

        if ($quitadas > 0) {
            self::log($userId, 'desinstalar_todo', "Desinstalo $quitadas mejoras de unidad $unitId");
        }

        return $quitadas;
    }

    // ============================================
    // v2.4.26 - DATOS DE LA UNIDAD (panel estilo nuevo)
    // ============================================

    /**
     * Datos de la nave/defensa para el panel superior de la pagina de
     * mejoras: fuego rapido, estructura, ataque, escudo, capacidad,
     * velocidad y consumo. Usa las variables globales del juego.
     */
    public static function getUnitInfo($unitId): array
    {
        global $pricelist, $CombatCaps, $reslist;

        $unitId = (int)$unitId;

        $info = [
            'is_fleet'    => false,
            'is_defense'  => false,
            'engine_tech' => 0,
            'structure'   => 0,
            'attack'      => 0,
            'shield'      => 0,
            'capacity'    => 0,
            'speed'       => 0,
            'consumption' => 0,
            'rf_to'       => [],
            'rf_from'     => [],
        ];

        $isFleet   = isset($reslist['fleet']) && in_array($unitId, $reslist['fleet']);
        $isDefense = isset($reslist['defense']) && in_array($unitId, $reslist['defense']);

        $info['is_fleet']   = $isFleet;
        $info['is_defense'] = $isDefense;

        if ($isFleet && isset($pricelist[$unitId])) {
            $info['structure']   = (int)($pricelist[$unitId]['cost'][901] + $pricelist[$unitId]['cost'][902]);
            $info['attack']      = isset($CombatCaps[$unitId]['attack']) ? (int)$CombatCaps[$unitId]['attack'] : 0;
            $info['shield']      = isset($CombatCaps[$unitId]['shield']) ? (int)$CombatCaps[$unitId]['shield'] : 0;
            $info['capacity']    = isset($pricelist[$unitId]['capacity']) ? (int)$pricelist[$unitId]['capacity'] : 0;
            $info['speed']       = isset($pricelist[$unitId]['speed']) ? (int)$pricelist[$unitId]['speed'] : 0;
            $info['consumption'] = isset($pricelist[$unitId]['consumption']) ? (int)$pricelist[$unitId]['consumption'] : 0;
            $info['engine_tech'] = isset($pricelist[$unitId]['tech']) ? (int)$pricelist[$unitId]['tech'] : 0;
        } elseif ($isDefense && isset($pricelist[$unitId])) {
            $info['structure']   = (int)($pricelist[$unitId]['cost'][901] + $pricelist[$unitId]['cost'][902]);
            $info['attack']      = isset($CombatCaps[$unitId]['attack']) ? (int)$CombatCaps[$unitId]['attack'] : 0;
            $info['shield']      = isset($CombatCaps[$unitId]['shield']) ? (int)$CombatCaps[$unitId]['shield'] : 0;
        } else {
            return $info;
        }

        // Fuego rapido que esta unidad hace contra otras
        if (isset($CombatCaps[$unitId]['sd']) && is_array($CombatCaps[$unitId]['sd'])) {
            foreach ($CombatCaps[$unitId]['sd'] as $targetId => $shots) {
                if ($shots > 0) {
                    $info['rf_to'][(int)$targetId] = (int)$shots;
                }
            }
        }

        // Fuego rapido que otras unidades hacen contra esta
        $allUnits = array_merge(
            isset($reslist['fleet']) ? $reslist['fleet'] : [],
            isset($reslist['defense']) ? $reslist['defense'] : []
        );
        foreach ($allUnits as $other) {
            if (isset($CombatCaps[$other]['sd'][$unitId]) && $CombatCaps[$other]['sd'][$unitId] > 0) {
                $info['rf_from'][(int)$other] = (int)$CombatCaps[$other]['sd'][$unitId];
            }
        }

        return $info;
    }

    // ============================================
    // LOG
    // ============================================

    private static function log($userId, $accion, $detalle): void
    {
        global $db;
        $prefix = self::prefix();
        $ip = $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0';
        $db->insert(
            "INSERT INTO `".$prefix."improvements_log`
             (`user_id`, `accion`, `detalle`, `ip`, `fecha`)
             VALUES (:uid, :acc, :det, :ip, :time)",
            [
                ':uid'  => (int)$userId,
                ':acc'  => $accion,
                ':det'  => $detalle,
                ':ip'   => $ip,
                ':time' => time()
            ]
        );
    }
}
?>