<?php
/**
 * AstroIO — AsteroidPveHelper
 * EVENTO 2: Sistema PVE — Asteroide con Flota NPC (v2.4.15)
 *
 * Mecánica:
 *  - Cada N días (3 por defecto) aparecen hasta M asteroides PVE
 *    simultáneos en las GALAXIAS PVE configuradas (pve_galaxies).
 *  - Cada asteroide PVE es un PLANETA FANTASMA real (PVEGhostHelper,
 *    event_type='asteroid', id ≥ 960000000) con una FLOTA NPC encima.
 *    Por eso se ataca con la MISIÓN NATIVA 1 (ataque) y el combate usa
 *    el motor real del juego (sin tocar nada del PvP).
 *  - Mientras la flota NPC vive  → icono ROJO  (hay que atacar primero).
 *  - Cuando un jugador la derrota → npc_defeated=1 → icono VERDE.
 *  - Si el atacante PIERDE        → npc_regen_at = ahora + Xh y el cron
 *    regenera el Y% de la flota original (icono AMARILLO mientras tanto).
 *  - Reciclaje: los escombros quedan en der_metal/der_crystal del planeta
 *    fantasma (nativo). Si el NPC sigue vivo, el reciclaje se BLOQUEA.
 *    Tras vencer, el PRIMER reciclador reclama el BONUS % extra +
 *    botín en Deuterio + contenedor garantizado (drop).
 *  - Al expirar (48h por defecto) el cron borra fantasma + fila.
 *
 * CRON: diferido desde AbstractGamePage (cada 5 min), igual que el resto.
 *
 * Tablas (migración 19):
 *  - uniN_asteroid_pve        → fila id=1 con la configuración
 *  - uniN_asteroid_pve_spawn  → los asteroides PVE activos
 *
 * INDEPENDIENTE del Evento 1 (AsteroidGiantHelper): otra tabla, otro cron,
 * otros flags. No se interfieren.
 */

if (!defined('INSIDE') && !defined('MODE')) {
    die('Hacking attempt');
}

class AsteroidPveHelper
{
    /* ============================================================
     *  UTILIDADES BASE
     * ============================================================ */

    private static function db()     { return Database::get(); }
    private static function prefix() { return defined('DB_PREFIX') ? DB_PREFIX : 'uni1_'; }
    private static function now()    { return defined('TIMESTAMP') ? TIMESTAMP : time(); }

    private static function log($msg)
    {
        try {
            $dir = defined('ROOT_PATH') ? ROOT_PATH.'cache/' : 'cache/';
            if (!is_dir($dir)) @mkdir($dir, 0755, true);
            @file_put_contents(
                $dir.'asteroid_pve.log',
                '['.date('Y-m-d H:i:s').'] '.$msg.PHP_EOL,
                FILE_APPEND
            );
        } catch (Throwable $e) {}
    }

    /** Nombres de naves/defensas para el informe (id => columna real) */
    public static $shipNames = array(
        202 => 'Carga pequeña',    203 => 'Carga grande',
        204 => 'Cazador ligero',   205 => 'Cazador pesado',
        206 => 'Crucero',          207 => 'Nave de batalla',
        211 => 'Bombardero',       213 => 'Destructor',
        214 => 'Estrella de la muerte', 215 => 'Acorazado',
        216 => 'Lune Noir',        218 => 'Star Crasher',
        222 => 'Titan Estelar',    223 => 'Coloso de Guerra',
        224 => 'Acorazado de Élite', 225 => 'Fragata Pesada',
        401 => 'Lanzamisiles',     402 => 'Láser pequeño',
        403 => 'Láser grande',     404 => 'Cañón Gauss',
        405 => 'Cañón iónico',     406 => 'Cañón de plasma',
        415 => 'Torreta de Riel',  416 => 'Cañón de Antimateria',
        417 => 'Bastión Estelar',  418 => 'Escudo Deflector',
    );

    /* ============================================================
     *  CONFIG (fila id=1 de uniN_asteroid_pve)
     * ============================================================ */

    public static function getConfig($forceReload = false)
    {
        static $cache = null;
        if ($cache !== null && !$forceReload) {
            return $cache;
        }
        $row = self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_PVE%% WHERE id = 1"
        );
        $cache = is_array($row) ? $row : array();
        return $cache;
    }

    public static function saveConfig(array $d)
    {
        self::db()->update(
            "UPDATE %%ASTEROID_PVE%% SET
                enabled          = :enabled,
                interval_days    = :intervalDays,
                duration_hours   = :durationHours,
                max_simultaneous = :maxSim,
                pve_galaxies     = :galaxies,
                min_metal        = :minMetal,
                max_metal        = :maxMetal,
                bonus_percent    = :bonus,
                guaranteed_drop  = :gDrop,
                npc_regen_hours  = :regenH,
                npc_regen_percent= :regenP,
                npc_tech_attack  = :tAtk,
                npc_tech_shield  = :tShi,
                npc_tech_armor   = :tArm,
                fleet_easy       = :fEasy,
                fleet_medium     = :fMed,
                fleet_hard       = :fHard
             WHERE id = 1",
            array(
                ':enabled'      => !empty($d['enabled']) ? 1 : 0,
                ':intervalDays' => max(1, (int) $d['interval_days']),
                ':durationHours'=> max(1, (int) $d['duration_hours']),
                ':maxSim'       => max(1, min(10, (int) $d['max_simultaneous'])),
                ':galaxies'     => self::sanitizeGalaxies((string) $d['pve_galaxies']),
                ':minMetal'     => max(0, (int) $d['min_metal']),
                ':maxMetal'     => max(0, (int) $d['max_metal']),
                ':bonus'        => max(0, min(500, (int) $d['bonus_percent'])),
                ':gDrop'        => !empty($d['guaranteed_drop']) ? 1 : 0,
                ':regenH'       => max(0, (int) $d['npc_regen_hours']),
                ':regenP'       => max(0, min(100, (int) $d['npc_regen_percent'])),
                ':tAtk'         => max(0, min(50, (int) $d['npc_tech_attack'])),
                ':tShi'         => max(0, min(50, (int) $d['npc_tech_shield'])),
                ':tArm'         => max(0, min(50, (int) $d['npc_tech_armor'])),
                ':fEasy'        => self::sanitizeFleet((string) $d['fleet_easy']),
                ':fMed'         => self::sanitizeFleet((string) $d['fleet_medium']),
                ':fHard'        => self::sanitizeFleet((string) $d['fleet_hard']),
            )
        );
    }

    /** Normaliza "5,6" / "5; 6" → "5,6" */
    public static function sanitizeGalaxies($csv)
    {
        $parts = preg_split('/[,\s;]+/', trim($csv), -1, PREG_SPLIT_NO_EMPTY);
        $clean = array();
        foreach ($parts as $p) {
            $v = (int) $p;
            if ($v > 0 && !in_array($v, $clean)) $clean[] = $v;
        }
        return implode(',', $clean);
    }

    /**
     * Normaliza la composición de una flota NPC.
     * Formato: "204:500;206:100" (idUnidad:cantidad; ...)
     * Solo acepta ids del mapa de naves/defensas (202-225, 401-418).
     */
    public static function sanitizeFleet($str)
    {
        $parts = preg_split('/[;\s]+/', trim($str), -1, PREG_SPLIT_NO_EMPTY);
        $out   = array();
        foreach ($parts as $part) {
            $kv = explode(':', $part);
            if (count($kv) !== 2) continue;
            $id  = (int) trim($kv[0]);
            $qty = (int) trim($kv[1]);
            if ($id < 202 || $id > 225) {
                if ($id < 401 || $id > 418) continue;
            }
            if ($qty <= 0) continue;
            $out[] = $id.':'.$qty;
        }
        return implode(';', $out);
    }

    /** "204:500;206:100" → array(204=>500, 206=>100) */
    public static function parseFleet($str)
    {
        $out = array();
        $parts = preg_split('/[;\s]+/', trim((string) $str), -1, PREG_SPLIT_NO_EMPTY);
        foreach ($parts as $part) {
            $kv = explode(':', $part);
            if (count($kv) !== 2) continue;
            $id  = (int) $kv[0];
            $qty = (int) $kv[1];
            if ($id > 0 && $qty > 0) $out[$id] = $qty;
        }
        return $out;
    }

    /* ============================================================
     *  CONSULTAS DE SPAWNS
     * ============================================================ */

    public static function getAllActive()
    {
        return self::db()->select(
            "SELECT * FROM %%ASTEROID_PVE_SPAWN%% ORDER BY id ASC"
        );
    }

    /** Mapa [posición planeta => fila] de un sistema (para la galaxia) */
    public static function getSpawnsInSystem($galaxy, $system)
    {
        $rows = self::db()->select(
            "SELECT * FROM %%ASTEROID_PVE_SPAWN%%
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

    /** Spawn activo por id del planeta fantasma (hook de ataque/reciclaje) */
    public static function getSpawnByPlanetId($planetId)
    {
        return self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_PVE_SPAWN%% WHERE ghost_planet_id = :pid LIMIT 1",
            array(':pid' => (int) $planetId)
        );
    }

    /** Spawn activo por coordenadas */
    public static function getSpawnAtCoords($galaxy, $system, $planet)
    {
        return self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_PVE_SPAWN%%
             WHERE galaxy = :g AND system = :s AND planet = :p LIMIT 1",
            array(':g' => (int) $galaxy, ':s' => (int) $system, ':p' => (int) $planet)
        );
    }

    /** Estado visible del NPC (para el icono de galaxia): alive|defeated|regen */
    public static function npcStatus($spawnRow, $now = null)
    {
        $now = ($now === null) ? self::now() : $now;
        if (!empty($spawnRow['npc_defeated'])) {
            return 'defeated';
        }
        if ((int) $spawnRow['npc_regen_at'] > 0 && (int) $spawnRow['npc_regen_at'] > $now) {
            return 'regen';
        }
        return 'alive';
    }

    /* ============================================================
     *  SPAWN
     * ============================================================ */

    public static function spawnOne()
    {
        $db  = self::db();
        $cfg = self::getConfig(true);
        if (empty($cfg)) return false;

        $galaxies = array_filter(array_map('intval', explode(',', (string) $cfg['pve_galaxies'])));
        if (empty($galaxies)) {
            // Sin zonas PVE configuradas → usa cualquier galaxia del universo
            $maxG = (int) Config::get()->max_galaxy;
            for ($g = 1; $g <= $maxG; $g++) $galaxies[] = $g;
        }

        $maxS = max(1, (int) Config::get()->max_system);
        $maxP = max(4, (int) Config::get()->max_planets - 3);

        $galaxy = $system = $planet = 0;
        $found  = false;

        for ($i = 0; $i < 40; $i++) {
            $g = (int) $galaxies[array_rand($galaxies)];
            $s = mt_rand(1, $maxS);
            $p = mt_rand(4, $maxP);

            // Posición totalmente libre
            $planetExists = $db->selectSingle(
                "SELECT id FROM %%PLANETS%%
                 WHERE galaxy = :g AND system = :s AND planet = :p
                   AND planet_type = 1 AND destruyed = 0 LIMIT 1",
                array(':g' => $g, ':s' => $s, ':p' => $p)
            );
            if (!empty($planetExists)) continue;

            $astExists = $db->selectSingle(
                "SELECT id FROM `".self::prefix()."asteroids`"
                ." WHERE galaxy = :g AND system = :s AND planet = :p AND recycled = 0 LIMIT 1",
                array(':g' => $g, ':s' => $s, ':p' => $p)
            );
            if (!empty($astExists)) continue;

            $giantExists = self::getGiantAt($g, $s, $p);
            if (!empty($giantExists)) continue;

            $galaxy = $g; $system = $s; $planet = $p;
            $found  = true;
            break;
        }

        if (!$found) {
            self::log('spawnOne: sin posición libre en galaxias PVE ['.$cfg['pve_galaxies'].']');
            return false;
        }

        // Nivel de flota al azar
        $levels = array('easy', 'medium', 'hard');
        $level  = $levels[array_rand($levels)];
        $ships  = self::parseFleet($cfg['fleet_'.$level]);

        // Filtrar unidades con columna conocida en el planeta fantasma
        $validShips = array();
        if (class_exists('PVEGhostHelper')) {
            foreach ($ships as $unitId => $qty) {
                if (isset(PVEGhostHelper::$columnMap[$unitId])) {
                    $validShips[$unitId] = $qty;
                }
            }
        }
        if (empty($validShips)) {
            self::log('spawnOne: composición "'.$level.'" vacía o inválida');
            return false;
        }

        // Botín base del asteroide (crystal 60-90%, deuterio 20-40% del metal)
        $minMetal = max(1, (int) $cfg['min_metal']);
        $maxMetal = max($minMetal, (int) $cfg['max_metal']);
        $metal    = mt_rand($minMetal, $maxMetal);
        $crystal  = (int) floor($metal * mt_rand(60, 90) / 100);
        $deut     = (int) floor($metal * mt_rand(20, 40) / 100);

        $now       = self::now();
        $durationS = max(1, (int) $cfg['duration_hours']) * 3600;

        // 1) Fila del spawn (para tener id antes de crear el fantasma)
        $db->insert(
            "INSERT INTO %%ASTEROID_PVE_SPAWN%%
             (galaxy, system, planet, ghost_user_id, ghost_planet_id,
              fleet_level, npc_fleet_orig, npc_defeated, npc_regen_at,
              metal, crystal, deuterium, spawn_time, expires_at, claimed_by, claimed_at)
             VALUES (:g, :s, :p, 0, 0, :lv, :fl, 0, 0, :m, :c, :d, :st, :ex, 0, 0)",
            array(
                ':g' => $galaxy, ':s' => $system, ':p' => $planet,
                ':lv' => $level,
                ':fl' => self::sanitizeFleet(self::buildFleetString($validShips)),
                ':m' => $metal, ':c' => $crystal, ':d' => $deut,
                ':st' => $now,  ':ex' => $now + $durationS,
            )
        );
        $spawnId = (int) $db->lastInsertId();

        // 2) Fantasma (usuario + planeta real con naves/defensas encima)
        if (!class_exists('PVEGhostHelper')) {
            require_once ROOT_PATH.'includes/classes/PVEGhostHelper.class.php';
        }

        $ghostData = array(
            'name'      => 'Asteroide PVE',
            'galaxy'    => $galaxy,
            'system'    => $system,
            'planet'    => $planet,
            'hp'        => 500000,
            'metal'     => 0,
            'crystal'   => 0,
            'deuterium' => 0,
            'ships'     => $validShips,
            'defenses'  => array(),
            'buildings' => array(),
        );

        // v7.33 — Atomicidad del spawn: si el fantasma no se crea (duplicado,
        // excepción), se elimina la fila de spawn AHORA. Sin esto, la fila
        // quedaba con ghost_planet_id = 0 mostrando "Flota NPC activa" sobre
        // una posición sin planeta hasta que la expiraba el cron (48 h).
        try {
            $ghost = PVEGhostHelper::createGhostForAsteroid($spawnId, $ghostData);
        } catch (Throwable $e) {
            $ghost = null;
            self::log('spawnOne: excepción creando fantasma spawn #'.$spawnId.': '.$e->getMessage());
        }
        if (empty($ghost) || empty($ghost['planet_id'])) {
            $db->delete("DELETE FROM %%ASTEROID_PVE_SPAWN%% WHERE id = :id", array(':id' => (int) $spawnId));
            self::log('spawnOne: fantasma no creado — fila de spawn #'.$spawnId.' eliminada (atómico)');
            return false;
        }

        // 3) Núcleo de escombros del asteroide (se recoge con misión 8)
        $db->update(
            "UPDATE %%PLANETS%% SET der_metal = :m, der_crystal = :c WHERE id = :pid",
            array(':m' => $metal, ':c' => $crystal, ':pid' => (int) $ghost['planet_id'])
        );

        // 4) Vincular fantasma a la fila
        $db->update(
            "UPDATE %%ASTEROID_PVE_SPAWN%%
             SET ghost_user_id = :uid, ghost_planet_id = :pid WHERE id = :sid",
            array(':uid' => (int) $ghost['user_id'], ':pid' => (int) $ghost['planet_id'], ':sid' => $spawnId)
        );

        self::log('spawnOne: asteroide PVE #'.$spawnId.' ['.$galaxy.':'.$system.':'.$planet.'] nivel='.$level.' ghost='.$ghost['user_id']);
        return true;
    }

    private static function getGiantAt($g, $s, $p)
    {
        return self::db()->selectSingle(
            "SELECT id FROM `".self::prefix()."asteroid_giant_spawn`"
            ." WHERE galaxy = :g AND system = :s AND planet = :p LIMIT 1",
            array(':g' => $g, ':s' => $s, ':p' => $p)
        );
    }

    private static function buildFleetString($ships)
    {
        $parts = array();
        foreach ($ships as $id => $qty) {
            $parts[] = $id.':'.(int) $qty;
        }
        return implode(';', $parts);
    }

    /* ============================================================
     *  CRON — Expira / regenera NPC / genera (cada 5 min via sesion)
     * ============================================================ */

    public static function processCron()
    {
        $cfg = self::getConfig(true);
        if (empty($cfg)) {
            return false;
        }

        $db  = self::db();
        $now = self::now();

        $spawns = self::getAllActive();
        if (!is_array($spawns)) $spawns = array();

        // 1) Expiración (48h) y limpieza de huérfanos
        foreach ($spawns as $spawn) {
            $expired  = ((int) $spawn['expires_at'] <= $now);
            // v7.33 — huérfano REAL = sin fantasma: o la fila nunca llegó a
            // crearlo (ghost_planet_id = 0 porque falló createGhostForAsteroid)
            // o el fantasma fue destruido. Antes solo se limpiaba el 2º caso y
            // las filas con ghost_planet_id = 0 mostraban "Flota NPC activa"
            // sobre una posición sin planeta durante 48h (espionaje = informe
            // de campos, ataque = sin objetivo).
            $orphan   = ((int) $spawn['ghost_planet_id'] === 0
                        || ((int) $spawn['ghost_planet_id'] > 0
                            && empty(self::planetExists((int) $spawn['ghost_planet_id']))));

            if ($expired || $orphan) {
                // Si aún hay flotas volando hacia el asteroide, se espera al
                // siguiente ciclo del cron para no romperlas (solo si el
                // planeta fantasma todavía existe).
                if (!$orphan && self::positionHasIncomingFleets($spawn)) {
                    continue;
                }
                if ((int) $spawn['ghost_user_id'] > 0) {
                    PVEGhostHelperLoad();
                    if (class_exists('PVEGhostHelper')) {
                        PVEGhostHelper::destroyGhostByUserId((int) $spawn['ghost_user_id']);
                    }
                }
                $db->delete("DELETE FROM %%ASTEROID_PVE_SPAWN%% WHERE id = :id",
                    array(':id' => (int) $spawn['id']));
                self::log('cron: expirado/orfano spawn #'.$spawn['id'].' ['.$spawn['galaxy'].':'.$spawn['system'].':'.$spawn['planet'].']');
            }
        }

        // 2) Regeneración del NPC (tras derrota del atacante)
        $spawns = self::getAllActive();
        foreach ($spawns as $spawn) {
            if (empty($spawn['npc_defeated']) && (int) $spawn['npc_regen_at'] > 0
                && $now >= (int) $spawn['npc_regen_at']) {
                $regenerated = self::regenNpcFleet($spawn, $cfg);
                if ($regenerated) {
                    $db->update("UPDATE %%ASTEROID_PVE_SPAWN%% SET npc_regen_at = 0 WHERE id = :id",
                        array(':id' => (int) $spawn['id']));
                    self::log('cron: NPC regenerado al '.$cfg['npc_regen_percent'].'% en spawn #'.$spawn['id']);
                } else {
                    // Fantasma ya no existe → limpiar fila
                    $db->delete("DELETE FROM %%ASTEROID_PVE_SPAWN%% WHERE id = :id",
                        array(':id' => (int) $spawn['id']));
                }
            }
        }

        // 3) Generación según agenda
        $row = self::getConfig(true);
        if ((int) $row['next_spawn_at'] <= 0 && (int) $row['last_spawn_at'] <= 0) {
            // Primera vez → programar el primer ciclo
            $intS = max(1, (int) $row['interval_days']) * 86400;
            $db->update("UPDATE %%ASTEROID_PVE%% SET next_spawn_at = :ns WHERE id = 1",
                array(':ns' => $now + $intS));
            return true;
        }

        if (!empty($row['enabled']) && (int) $row['next_spawn_at'] > 0 && $now >= (int) $row['next_spawn_at']) {
            $spawns  = self::getAllActive();
            $missing = max(0, (int) $row['max_simultaneous'] - count($spawns));
            $spawned = 0;
            for ($i = 0; $i < $missing; $i++) {
                if (self::spawnOne()) $spawned++;
            }
            $intS = max(1, (int) $row['interval_days']) * 86400;
            $db->update("UPDATE %%ASTEROID_PVE%% SET next_spawn_at = :ns, last_spawn_at = :ls WHERE id = 1",
                array(':ns' => $now + $intS, ':ls' => $now));
            self::log('cron: ciclo de generación → '.$spawned.'/'.$missing.' asteroides PVE creados');
        }

        return true;
    }

    private static function planetExists($planetId)
    {
        $row = self::db()->selectSingle(
            "SELECT id FROM %%PLANETS%% WHERE id = :pid AND destruyed = 0 LIMIT 1",
            array(':pid' => (int) $planetId)
        );
        return !empty($row);
    }

    /** ¿Hay flotas de jugadores volando hacia esa posición? */
    private static function positionHasIncomingFleets($spawn)
    {
        $row = self::db()->selectSingle(
            "SELECT COUNT(*) AS c FROM %%FLEETS%%
             WHERE fleet_end_galaxy = :g AND fleet_end_system = :s AND fleet_end_planet = :p
               AND fleet_end_time > :now
               AND fleet_owner != 0",
            array(
                ':g' => (int) $spawn['galaxy'],
                ':s' => (int) $spawn['system'],
                ':p' => (int) $spawn['planet'],
                ':now' => self::now(),
            ),
            'c'
        );
        return ((int) $row > 0);
    }

    /** Restaura el % configurado de la flota original en el planeta fantasma */
    private static function regenNpcFleet($spawn, $cfg)
    {
        $planetId = (int) $spawn['ghost_planet_id'];
        if ($planetId <= 0 || !self::planetExists($planetId)) {
            return false;
        }

        if (!class_exists('PVEGhostHelper')) {
            require_once ROOT_PATH.'includes/classes/PVEGhostHelper.class.php';
        }

        $ships   = self::parseFleet($spawn['npc_fleet_orig']);
        $percent = max(0, min(100, (int) $cfg['npc_regen_percent']));
        if ($percent <= 0 || empty($ships)) {
            return true;
        }

        foreach ($ships as $unitId => $qty) {
            $col = isset(PVEGhostHelper::$columnMap[$unitId]) ? PVEGhostHelper::$columnMap[$unitId] : null;
            if ($col === null) continue;
            if (!preg_match('/^[a-z_][a-z0-9_]*$/i', $col)) continue;

            $restored = (int) ceil($qty * $percent / 100);
            try {
                self::db()->update(
                    "UPDATE %%PLANETS%% SET `".$col."` = `".$col."` + :qty WHERE id = :pid",
                    array(':qty' => $restored, ':pid' => $planetId)
                );
            } catch (Throwable $e) {}
        }

        return true;
    }

    /* ============================================================
     *  HOOKS DE COMBATE Y RECICLAJE
     * ============================================================ */

    /**
     * Hook llamado desde MissionCaseAttack tras resolver el combate.
     *  - Gana el atacante  → npc_defeated = 1 (reciclable, icono verde)
     *  - Gana el NPC       → npc_regen_at = ahora + X horas
     * Todo blindado: si algo falla, el ataque normal sigue su curso.
     */
    public static function onAttackResolved($fleetEndPlanetId, $combatWon)
    {
        try {
            $spawn = self::getSpawnByPlanetId($fleetEndPlanetId);
            if (empty($spawn) || !empty($spawn['npc_defeated'])) {
                return false;
            }

            $cfg = self::getConfig(true);
            $db  = self::db();

            if ($combatWon === 'a') {
                $db->update(
                    "UPDATE %%ASTEROID_PVE_SPAWN%%
                     SET npc_defeated = 1, npc_regen_at = 0 WHERE id = :id",
                    array(':id' => (int) $spawn['id'])
                );
                self::log('ataque: NPC DERROTADO en spawn #'.$spawn['id'].' → reciclable');
            } elseif ($combatWon === 'r') {
                $regenH  = max(0, (int) $cfg['npc_regen_hours']);
                $regenAt = self::now() + $regenH * 3600;
                $db->update(
                    "UPDATE %%ASTEROID_PVE_SPAWN%% SET npc_regen_at = :ra WHERE id = :id",
                    array(':ra' => $regenAt, ':id' => (int) $spawn['id'])
                );
                self::log('ataque: NPC resistió en spawn #'.$spawn['id'].' → regeneración en '.$regenH.'h');
            }
            return true;
        } catch (Throwable $e) {
            self::log('ERROR onAttackResolved: '.$e->getMessage());
            return false;
        }
    }

    /**
     * Marca el spawn como reclamado por el primer reciclador.
     * Devuelve true si ESTE jugador es quien reclama el bonus.
     */
    public static function claimForRecycle($spawn, $userId)
    {
        try {
            if ((int) $spawn['claimed_by'] !== 0) {
                return false;
            }
            self::db()->update(
                "UPDATE %%ASTEROID_PVE_SPAWN%% SET claimed_by = :uid, claimed_at = :now WHERE id = :id",
                array(':uid' => (int) $userId, ':now' => self::now(), ':id' => (int) $spawn['id'])
            );
            return true;
        } catch (Throwable $e) {
            return false;
        }
    }

    /* ============================================================
     *  ADMIN
     * ============================================================ */

    public static function adminSpawnNow()
    {
        $cfg = self::getConfig(true);
        if (empty($cfg)) return 'No existe la configuración (aplica la migración 19).';

        $spawns  = self::getAllActive();
        $missing = max(0, (int) $cfg['max_simultaneous'] - count($spawns));
        if ($missing <= 0) {
            return 'Ya hay '.count($spawns).' asteroides PVE activos (máximo configurado).';
        }
        $spawned = 0;
        for ($i = 0; $i < $missing; $i++) {
            if (self::spawnOne()) $spawned++;
        }
        return 'Generados '.$spawned.' asteroide(s) PVE.';
    }

    /** Borra un spawn concreto (con su fantasma) */
    public static function adminDeleteSpawn($spawnId)
    {
        $spawn = self::db()->selectSingle(
            "SELECT * FROM %%ASTEROID_PVE_SPAWN%% WHERE id = :id",
            array(':id' => (int) $spawnId)
        );
        if (empty($spawn)) return 'Ese asteroide ya no existe.';

        if ((int) $spawn['ghost_user_id'] > 0) {
            if (!class_exists('PVEGhostHelper')) {
                require_once ROOT_PATH.'includes/classes/PVEGhostHelper.class.php';
            }
            if (class_exists('PVEGhostHelper')) {
                PVEGhostHelper::destroyGhostByUserId((int) $spawn['ghost_user_id']);
            }
        }
        self::db()->delete("DELETE FROM %%ASTEROID_PVE_SPAWN%% WHERE id = :id",
            array(':id' => (int) $spawnId));
        return 'Asteroide PVE #'.$spawnId.' eliminado (fantasma incluido).';
    }

    public static function adminResetSchedule()
    {
        self::db()->update("UPDATE %%ASTEROID_PVE%% SET next_spawn_at = :ns WHERE id = 1",
            array(':ns' => self::now()));
        return 'Agenda reiniciada: el próximo ciclo rellenará hasta el máximo en ≤5 min.';
    }

    /**
     * ASTROIO v2.4.18 — FIJAR LA FECHA/HORA EXACTA DE ACTIVACIÓN del Evento 2
     * (panel admin → " Rellenar el día"). Acepta el formato del input
     * datetime-local ("YYYY-MM-DDTHH:MM") y también "YYYY-MM-DD HH:MM".
     * Si la fecha ya pasó, rellena en el próximo ciclo del cron (≤5 min).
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
        $db->update("UPDATE %%ASTEROID_PVE%% SET next_spawn_at = :ns WHERE id = 1",
            array(':ns' => $ts));
        self::log('adminSetNextSpawn: Evento 2 programado para '.date('Y-m-d H:i', $ts));
        if ($ts <= $now + 300) {
            return 'Fecha guardada: los asteroides PVE se rellenarán en el próximo ciclo del cron (≤5 min).';
        }
        return 'Fecha de activación guardada: '.date('d/m/Y H:i', $ts).'. El cron rellenará la zona PVE automáticamente cuando llegue el momento.';
    }
}

/**
 * Carga segura del PVEGhostHelper (evita require duplicado).
 */
function PVEGhostHelperLoad()
{
    if (!class_exists('PVEGhostHelper')) {
        $file = (defined('ROOT_PATH') ? ROOT_PATH : '').'includes/classes/PVEGhostHelper.class.php';
        if (file_exists($file)) {
            require_once $file;
        }
    }
}
