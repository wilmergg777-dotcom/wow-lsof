<?php
/**
 * AstroIO — AsteroidGiantHelper
 * EVENTO 1: Asteroide Gigante Automático (v2.4.18)
 *
 * Mecánica nueva sobre el sistema de asteroides existente:
 *  - Cada N días (16 por defecto) aparece UN asteroide gigante en una
 *    posición vacía del mapa (1 solo a la vez).
 *  - Se recicla con la misión nativa 32 (igual que los asteroides normales).
 *  - Da Metal + Cristal + Deuterio (+ BONUS % configurable) y puede llevar
 *    un DROP de Norium o Germanium para el PRIMER jugador que lo reclame.
 *  - Cuando se recolecta entero (o expira) NO puede aparecer otro hasta
 *    que pasen N días más (next_spawn_at).
 *  - Banner en la Vista Principal (igual que el Boost de Fin de Semana)
 *    indicando cuándo empieza y cuándo se acaba.
 *  - Configurable desde el Panel Admin (page=asteroideeventos).
 *
 * CRON: se ejecuta de forma diferida desde AbstractGamePage (cada 5 min),
 * igual que AsteroidHelper::processCron() y WeekendBoostHelper.
 * Bypass manual: ?force_ast_evt_cron=1
 *
 * Tablas (migración 19):
 *  - uniN_asteroid_giant        → fila id=1 con la configuración + agenda
 *  - uniN_asteroid_giant_spawn  → el asteroide gigante activo (1 a la vez)
 */

if (!defined('INSIDE') && !defined('MODE')) {
    die('Hacking attempt');
}

class AsteroidGiantHelper
{
    /* ============================================================
     *  UTILIDADES BASE
     * ============================================================ */

    private static function db()     { return Database::get(); }
    private static function now()    { return defined('TIMESTAMP') ? TIMESTAMP : time(); }

    private static function log($msg)
    {
        try {
            $dir = defined('ROOT_PATH') ? ROOT_PATH.'cache/' : 'cache/';
            if (!is_dir($dir)) @mkdir($dir, 0755, true);
            @file_put_contents(
                $dir.'asteroid_giant.log',
                '['.date('Y-m-d H:i:s').'] '.$msg.PHP_EOL,
                FILE_APPEND
            );
        } catch (Throwable $e) {}
    }

    /* ============================================================
     *  CONFIG (fila id=1 de uniN_asteroid_giant)
     * ============================================================ */

    public static function getConfig($forceReload = false)
    {
        static $cache = null;
        if ($cache !== null && !$forceReload) {
            return $cache;
        }
        $row = self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_GIANT%% WHERE id = 1"
        );
        $cache = is_array($row) ? $row : array();
        return $cache;
    }

    public static function saveConfig(array $d)
    {
        self::db()->update(
            "UPDATE %%ASTEROID_GIANT%% SET
                enabled        = :enabled,
                interval_days  = :intervalDays,
                duration_days  = :durationDays,
                min_metal      = :minMetal,
                max_metal      = :maxMetal,
                crystal_pct_min= :cryMin,
                crystal_pct_max= :cryMax,
                deut_pct_min   = :deutMin,
                deut_pct_max   = :deutMax,
                bonus_percent  = :bonus,
                drop_chance    = :dropChance,
                drop_min       = :dropMin,
                drop_max       = :dropMax
             WHERE id = 1",
            array(
                ':enabled'     => !empty($d['enabled']) ? 1 : 0,
                ':intervalDays'=> max(1, (int) $d['interval_days']),
                ':durationDays'=> max(1, (int) $d['duration_days']),
                ':minMetal'    => max(0, (int) $d['min_metal']),
                ':maxMetal'    => max(0, (int) $d['max_metal']),
                ':cryMin'      => max(0, min(100, (int) $d['crystal_pct_min'])),
                ':cryMax'      => max(0, min(100, (int) $d['crystal_pct_max'])),
                ':deutMin'     => max(0, min(100, (int) $d['deut_pct_min'])),
                ':deutMax'     => max(0, min(100, (int) $d['deut_pct_max'])),
                ':bonus'       => max(0, min(500, (int) $d['bonus_percent'])),
                ':dropChance'  => max(0, min(100, (int) $d['drop_chance'])),
                ':dropMin'     => max(0, (int) $d['drop_min']),
                ':dropMax'     => max(0, (int) $d['drop_max']),
            )
        );
    }

    /* ============================================================
     *  CONSULTAS DEL ASTEROIDE ACTIVO
     * ============================================================ */

    /** Devuelve el asteroide gigante activo (sin recoger del todo) o null */
    public static function getActiveGiant()
    {
        return self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_GIANT_SPAWN%% LIMIT 1"
        );
    }

    /** Asteroide gigante en una coordenada concreta (para misión 32) */
    public static function getGiantAt($galaxy, $system, $planet)
    {
        return self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_GIANT_SPAWN%%
             WHERE galaxy = :g AND system = :s AND planet = :p
             LIMIT 1",
            array(':g' => (int) $galaxy, ':s' => (int) $system, ':p' => (int) $planet)
        );
    }

    /** Mapa [planeta => fila] del asteroide gigante de un sistema (para la galaxia) */
    public static function getGiantInSystem($galaxy, $system)
    {
        $rows = self::db()->select(
            "SELECT * FROM %%ASTEROID_GIANT_SPAWN%%
             WHERE galaxy = :g AND system = :s",
            array(':g' => (int) $galaxy, ':s' => (int) $system)
        );

        $result = array();
        if (is_array($rows)) {
            foreach ($rows as $row) {
                $result[(int) $row['planet']] = $row;
            }
        }
        return $result;
    }

    /* ============================================================
     *  SPAWN — Crea el asteroide gigante
     * ============================================================ */

    public static function spawnGiant()
    {
        $db     = self::db();
        $config = Config::get();
        $cfg    = self::getConfig(true);

        if (empty($cfg) || empty($cfg['enabled'])) {
            return false;
        }

        // Solo 1 a la vez
        if (!empty(self::getActiveGiant())) {
            return false;
        }

        $maxG = max(1, (int) $config->max_galaxy);
        $maxS = max(1, (int) $config->max_system);
        $maxP = max(4, (int) $config->max_planets - 3);

        $galaxy = $system = $planet = 0;
        $found  = false;

        for ($i = 0; $i < 40; $i++) {
            $g = mt_rand(1, $maxG);
            $s = mt_rand(1, $maxS);
            $p = mt_rand(4, $maxP);

            // Libre de planetas reales?
            $planetExists = $db->selectSingle(
                "SELECT id FROM %%PLANETS%%
                 WHERE galaxy = :g AND system = :s AND planet = :p
                   AND planet_type = 1 AND destruyed = 0 LIMIT 1",
                array(':g' => $g, ':s' => $s, ':p' => $p)
            );
            if (!empty($planetExists)) continue;

            // Libre de asteroides normales? (Usando el marcador nativo %%ASTEROIDS%%)
            $astExists = $db->selectSingle(
                "SELECT id FROM %%ASTEROIDS%% WHERE galaxy = :g AND system = :s AND planet = :p AND recycled = 0 LIMIT 1",
                array(':g' => $g, ':s' => $s, ':p' => $p)
            );
            if (!empty($astExists)) continue;

            $galaxy = $g; $system = $s; $planet = $p;
            $found  = true;
            break;
        }

        if (!$found) {
            self::log('spawnGiant: no se encontró posición libre');
            return false;
        }

        // Recompensas (según configuración)
        $minMetal = max(1, (int) $cfg['min_metal']);
        $maxMetal = max($minMetal, (int) $cfg['max_metal']);
        $metal    = mt_rand($minMetal, $maxMetal);

        $cryMin = (int) $cfg['crystal_pct_min'];
        $cryMax = max($cryMin, (int) $cfg['crystal_pct_max']);
        $crystal = (int) floor($metal * mt_rand($cryMin, $cryMax) / 100);

        $dMin = (int) $cfg['deut_pct_min'];
        $dMax = max($dMin, (int) $cfg['deut_pct_max']);
        $deut = (int) floor($metal * mt_rand($dMin, $dMax) / 100);

        // Drop raro (Norium o Germanium) para el PRIMER reclamador
        $dropType   = '';
        $dropAmount = 0;
        if (mt_rand(1, 100) <= (int) $cfg['drop_chance']) {
            $dropType   = (mt_rand(0, 1) === 0) ? 'norium' : 'germanium';
            $dropMin    = max(1, (int) $cfg['drop_min']);
            $dropMax    = max($dropMin, (int) $cfg['drop_max']);
            $dropAmount = mt_rand($dropMin, $dropMax);
        }

        $now       = self::now();
        $durationS = max(1, (int) $cfg['duration_days']) * 86400;

        // Borrar restos previos y crear el nuevo
        $db->delete("DELETE FROM %%ASTEROID_GIANT_SPAWN%%");

        $db->insert(
            "INSERT INTO %%ASTEROID_GIANT_SPAWN%%
             (galaxy, system, planet, metal, crystal, deuterium,
              drop_type, drop_amount, spawn_time, expires_at, claimed_by, claimed_at)
             VALUES (:g, :s, :p, :m, :c, :d, :dt, :da, :st, :ex, 0, 0)",
            array(
                ':g'  => $galaxy,   ':s'  => $system,  ':p' => $planet,
                ':m'  => $metal,    ':c'  => $crystal, ':d' => $deut,
                ':dt' => $dropType, ':da' => $dropAmount,
                ':st' => $now,      ':ex' => $now + $durationS,
            )
        );

        self::log('spawnGiant: creado en ['.$galaxy.':'.$system.':'.$planet.'] metal='.$metal.' drop='.$dropType.'x'.$dropAmount);
        return true;
    }

    /* ============================================================
     *  CRON — Expira / programa / genera (cada 5 min via sesion)
     * ============================================================ */

    public static function processCron()
    {
        $cfg = self::getConfig(true);
        if (empty($cfg)) {
            return false;
        }

        $db   = self::db();
        $now  = self::now();
        $intS = max(1, (int) $cfg['interval_days']) * 86400;

        $active = self::getActiveGiant();

        // 1) Expiró sin recogerse del todo → se va y se agenda el siguiente
        if (!empty($active) && (int) $active['expires_at'] <= $now) {
            $db->delete("DELETE FROM %%ASTEROID_GIANT_SPAWN%% WHERE id = :id",
                array(':id' => (int) $active['id']));
            // ASTROIO v2.4.18: si el admin fijó una FECHA manual futura se respeta;
            // si no, se agenda el ciclo normal (ahora + N días).
            $nextManual = (int) $cfg['next_spawn_at'];
            $nextTs     = ($nextManual > $now) ? $nextManual : ($now + $intS);
            $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = :ns, last_spawn_at = :ls WHERE id = 1",
                array(':ns' => $nextTs, ':ls' => (int) $active['spawn_time']));
            self::log('cron: asteroide gigante expirado en ['.$active['galaxy'].':'.$active['system'].':'.$active['planet'].']');
            $active = null;
        }

        // 2) Primera vez (agenda vacía) → programar el primer ciclo
        $row = self::getConfig(true);
        if ((int) $row['next_spawn_at'] <= 0 && empty($active)) {
            $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = :ns WHERE id = 1",
                array(':ns' => $now + $intS));
            return true;
        }

        // 3) Toca generar?
        if (empty($active) && !empty($row['enabled'])
            && (int) $row['next_spawn_at'] > 0 && $now >= (int) $row['next_spawn_at']) {
            if (self::spawnGiant()) {
                $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = 0, last_spawn_at = :ls WHERE id = 1",
                    array(':ls' => $now));
            }
        }

        return true;
    }

    /* ============================================================
     *  RECICLAJE (llamado desde MissionCaseRecycling)
     * ============================================================ */

    /**
     * Recoge recursos del asteroide gigante según la bodega de la flota,
     * aplica el BONUS % y entrega el DROP al primer reclamador.
     *
     * @return array [
     *   'collected' => [901=>x, 902=>y, 903=>z],   lo sacado del asteroide
     *   'bonus'     => [901=>x, 902=>y, 903=>z],   extra por el bonus %
     *   'drop'      => ['type'=>'norium|germanium', 'amount'=>N] o null
     *   'emptied'   => bool  (el asteroide quedó vacío y desaparece)
     * ]
     */
    public static function recycleGiant($fleet, $giant, $fleetData, $shipStorageFactor)
    {
        global $pricelist;

        $db  = self::db();
        $cfg = self::getConfig(true);

        // Bodega disponible (misma lógica que el reciclaje nativo)
        $recyclerStorage   = 0;
        $otherFleetStorage = 0;

        foreach ($fleetData as $shipId => $shipAmount) {
            if ($shipId == 209 || $shipId == 219 || $shipId == 248) {
                $recyclerStorage += $pricelist[$shipId]['capacity'] * $shipAmount;
            } else {
                $otherFleetStorage += $pricelist[$shipId]['capacity'] * $shipAmount;
            }
        }

        $recyclerStorage   *= $shipStorageFactor;
        $otherFleetStorage *= $shipStorageFactor;

        $incomingGoods = (int) $fleet['fleet_resource_metal']
                       + (int) $fleet['fleet_resource_crystal']
                       + (int) $fleet['fleet_resource_deuterium'];

        $totalStorage = $recyclerStorage + min(0, $otherFleetStorage - $incomingGoods);
        if ($totalStorage < 0) $totalStorage = 0;

        $amounts = array(
            901 => (int) $giant['metal'],
            902 => (int) $giant['crystal'],
            903 => (int) $giant['deuterium'],
        );
        $totalAvailable = array_sum($amounts);

        // Recolecta proporcional según la bodega
        $collectFactor = ($totalAvailable > 0) ? min(1, $totalStorage / $totalAvailable) : 0;

        $collected = array(901 => 0, 902 => 0, 903 => 0);
        foreach ($amounts as $resId => $amount) {
            $collected[$resId] = (int) floor($amount * $collectFactor);
        }

        // BONUS % sobre lo recolectado (gratis, no baja del asteroide)
        $bonusPct = max(0, (int) $cfg['bonus_percent']);
        $bonus    = array(901 => 0, 902 => 0, 903 => 0);
        if ($bonusPct > 0) {
            foreach ($collected as $resId => $amount) {
                $bonus[$resId] = (int) floor($amount * $bonusPct / 100);
            }
        }

        // DROP para el primer reclamador
        $drop  = null;
        $first = ((int) $giant['claimed_by'] === 0);

        // Quitar del asteroide lo recolectado
        $remaining = array(
            901 => max(0, (int) $giant['metal']     - $collected[901]),
            902 => max(0, (int) $giant['crystal']   - $collected[902]),
            903 => max(0, (int) $giant['deuterium'] - $collected[903]),
        );

        $emptied = (array_sum($remaining) <= 0);
        $now     = self::now();

        if ($emptied) {
            $db->delete("DELETE FROM %%ASTEROID_GIANT_SPAWN%% WHERE id = :id",
                array(':id' => (int) $giant['id']));

            // Asteroide desaparece → nadie puede recolectar otro hasta N días más
            $intS = max(1, (int) $cfg['interval_days']) * 86400;
            $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = :ns WHERE id = 1",
                array(':ns' => $now + $intS));
        } else {
            $db->update(
                "UPDATE %%ASTEROID_GIANT_SPAWN%% SET
                    metal = :m, crystal = :c, deuterium = :d,
                    claimed_by = CASE WHEN claimed_by = 0 THEN :uid ELSE claimed_by END,
                    claimed_at = CASE WHEN claimed_by = 0 THEN :now ELSE claimed_at END
                 WHERE id = :id",
                array(
                    ':m' => $remaining[901], ':c' => $remaining[902], ':d' => $remaining[903],
                    ':uid' => (int) $fleet['fleet_owner'], ':now' => $now, ':id' => (int) $giant['id'],
                )
            );
        }

        if ($first && !empty($giant['drop_type']) && (int) $giant['drop_amount'] > 0) {
            $drop = array(
                'type'   => (string) $giant['drop_type'],
                'amount' => (int) $giant['drop_amount'],
            );
        }

        self::log('recycleGiant: uid='.(int) $fleet['fleet_owner'].' collected='.array_sum($collected).' bonusPct='.$bonusPct.' emptied='.($emptied?'SI':'NO'));

        return array(
            'collected' => $collected,
            'bonus'     => $bonus,
            'drop'      => $drop,
            'emptied'   => $emptied,
        );
    }

    /* ============================================================
     *  BANNER VISTA PRINCIPAL
     * ============================================================ */

    /**
     * Datos para el banner del overview (estilo WeekendBoost).
     *   phase 'active'   → hay asteroide → "disponible hasta X"
     *   phase 'countdown'→ falta ≤48h para el próximo → "aparece en X"
     */
    public static function getBannerInfo()
    {
        $cfg = self::getConfig(true);
        if (empty($cfg) || empty($cfg['enabled'])) {
            return array('show' => 0, 'phase' => '', 'seconds_left' => 0, 'coords' => '', 'galaxy' => 0, 'system' => 0);
        }

        $active = self::getActiveGiant();
        $now    = self::now();

        if (!empty($active)) {
            $left = max(0, (int) $active['expires_at'] - $now);
            return array(
                'show'         => 1,
                'phase'        => 'active',
                'seconds_left' => $left,
                'coords'       => $active['galaxy'].':'.$active['system'].':'.$active['planet'],
                'galaxy'       => (int) $active['galaxy'],
                'system'       => (int) $active['system'],
            );
        }

        $next = (int) $cfg['next_spawn_at'];
        if ($next > 0 && $next - $now <= 172800 && $next > $now) {
            return array(
                'show'         => 1,
                'phase'        => 'countdown',
                'seconds_left' => $next - $now,
                'coords'       => '',
                'galaxy'       => 0,
                'system'       => 0,
            );
        }

        return array('show' => 0, 'phase' => '', 'seconds_left' => 0, 'coords' => '', 'galaxy' => 0, 'system' => 0);
    }

    /* ============================================================
     *  ADMIN
     * ============================================================ */

    /** Genera el asteroide AHORA (panel admin) */
    public static function adminSpawnNow()
    {
        $db  = self::db();
        $cfg = self::getConfig(true);
        if (empty($cfg)) return 'No existe la configuración (aplica la migración 19).';

        if (!empty($cfg['enabled'])) {
            if (!empty(self::getActiveGiant())) {
                return 'Ya hay un asteroide gigante activo en el mapa.';
            }
            if (self::spawnGiant()) {
                $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = 0, last_spawn_at = :ls WHERE id = 1",
                    array(':ls' => self::now()));
                return 'Asteroide gigante generado en el mapa.';
            }
            return 'No se encontró posición libre; reintenta.';
        }

        // Sistema desactivado → genera igualmente pero avisa
        if (self::spawnGiant()) {
            return 'Generado (aviso: el evento está DESACTIVADO, actívalo para el ciclo automático).';
        }
        return 'No se encontró posición libre; reintenta.';
    }

    /** Elimina el asteroide activo y agenda el próximo ciclo */
    public static function adminClearActive()
    {
        $db = self::db();
        $db->delete("DELETE FROM %%ASTEROID_GIANT_SPAWN%%");
        $cfg = self::getConfig(true);
        $intS = max(1, (int) $cfg['interval_days']) * 86400;
        // ASTROIO v2.4.18: se respeta la fecha manual futura si el admin la fijó
        $nextManual = (int) $cfg['next_spawn_at'];
        $nextTs     = ($nextManual > self::now()) ? $nextManual : (self::now() + $intS);
        $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = :ns WHERE id = 1",
            array(':ns' => $nextTs));
        return 'Asteroide eliminado; próximo en '.(int) $cfg['interval_days'].' días.';
    }

    /** Reinicia la agenda para que el próximo ciclo empiece AHORA */
    public static function adminResetSchedule()
    {
        self::db()->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = :ns WHERE id = 1",
            array(':ns' => self::now()));
        return 'Agenda reiniciada: el asteroide saldrá en el próximo ciclo del cron (≤5 min).';
    }

    /**
     * ASTROIO v2.4.18 — FIJAR LA FECHA/HORA EXACTA DE ACTIVACIÓN del Evento 1
     * (panel admin → " Activar el día"). Acepta el formato del input
     * datetime-local ("YYYY-MM-DDTHH:MM") y también "YYYY-MM-DD HH:MM".
     * Si la fecha ya pasó, se activa en el próximo ciclo del cron (≤5 min).
     */
    public static function adminSetNextSpawn($datetime)
    {
        $db       = self::db();
        $datetime = trim((string) $datetime);
        if ($datetime === '') {
            return 'No se recibió ninguna fecha; no se cambió la agenda.';
        }
        $ts = strtotime(str_replace('T', ' ', $datetime));
        if ($ts === false || $ts <= 0) {
            return 'Fecha no válida; no se cambió la agenda.';
        }
        $now = self::now();
        if ($ts < $now) {
            $ts = $now;
        }
        $db->update("UPDATE %%ASTEROID_GIANT%% SET next_spawn_at = :ns WHERE id = 1",
            array(':ns' => $ts));
        self::log('adminSetNextSpawn: Evento 1 programado para '.date('Y-m-d H:i', $ts));
        if ($ts <= $now + 300) {
            return 'Fecha guardada: el asteroide gigante se activará en el próximo ciclo del cron (≤5 min).';
        }
        return 'Fecha de activación guardada: '.date('d/m/Y H:i', $ts).'. El cron lo generará automáticamente cuando llegue el momento (sin asteroide activo delante).';
    }
}