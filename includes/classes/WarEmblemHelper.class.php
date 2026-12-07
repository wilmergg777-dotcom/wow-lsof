<?php
/**
 * WarEmblemHelper - Emblemas de alianza en 3D del sistema WAR
 * AstroIO v1.0 — WAR 3D
 *
 * Catalogo de 20 imagenes (styles/theme/gow/war/emblemas/eNN.svg).
 * El lider de la alianza elige el emblema al inicio de la temporada y
 * queda fijo hasta el cierre; se muestra en la arena, el ranking, el
 * historial y el reporte de batalla 3D.
 */

if (!defined('MODE')) { die('Hacking attempt'); }

class WarEmblemHelper
{
    private static function prefix() { return defined('DB_PREFIX') ? DB_PREFIX : 'uni1_'; }
    private static function db()     { return Database::get(); }
    private static function esc($s)  { return addslashes((string)$s); }

    /** Temporada actual (id de fila war_seasons = 1). */
    private static function temporadaId()
    {
        return 1;
    }

    // ============================================================
    // CATALOGO
    // ============================================================

    public static function getCatalog()
    {
        $p = self::prefix();
        $rows = self::db()->select(
            "SELECT * FROM `" . $p . "war_emblemas` WHERE `activo` = 1 ORDER BY `emblema_id` ASC"
        );
        if (!$rows) $rows = array();

        foreach ($rows as &$r) {
            $r['url'] = self::url((int)$r['emblema_id']);
        }
        unset($r);
        return $rows;
    }

    public static function url($emblemaId)
    {
        $emblemaId = max(1, min(20, (int)$emblemaId));
        return 'styles/theme/gow/war/emblemas/e' . sprintf('%02d', $emblemaId) . '.svg';
    }

    // ============================================================
    // ELECCION POR ALIANZA
    // ============================================================

    /** Fija el emblema de la alianza para la temporada (solo lider/admin). */
    public static function setForAlly($allyId, $emblemaId)
    {
        $allyId    = (int)$allyId;
        $emblemaId = max(1, min(20, (int)$emblemaId));
        if ($allyId <= 0) return array('ok' => false, 'msg' => 'Alianza invalida.');

        $p   = self::prefix();
        $now = (int)TIMESTAMP;
        $tmp = self::temporadaId();

        self::db()->query(
            "INSERT INTO `" . $p . "war_emblema_alianza` (`ally_id`, `temporada_id`, `emblema_id`, `fecha`)
             VALUES (" . $allyId . ", " . $tmp . ", " . $emblemaId . ", " . $now . ")
             ON DUPLICATE KEY UPDATE `emblema_id` = " . $emblemaId . ", `fecha` = " . $now
        );
        return array('ok' => true, 'msg' => 'Emblema de alianza actualizado.');
    }

    /** Emblema elegido por la alianza en la temporada (default 1). */
    public static function getForAlly($allyId)
    {
        $allyId = (int)$allyId;
        if ($allyId <= 0) return 1;
        $p   = self::prefix();
        $tmp = self::temporadaId();
        $row = self::db()->selectSingle(
            "SELECT `emblema_id` FROM `" . $p . "war_emblema_alianza`
             WHERE `ally_id` = " . $allyId . " AND `temporada_id` = " . $tmp . " LIMIT 1"
        );
        return !empty($row['emblema_id']) ? (int)$row['emblema_id'] : 1;
    }

    /** URL del emblema de una alianza (para <img>). */
    public static function urlForAlly($allyId)
    {
        return self::url(self::getForAlly($allyId));
    }
}
