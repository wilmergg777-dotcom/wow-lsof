-- ============================================================
-- AstroIO — migration_19.sql (v2.4.15 — EVENTOS DE ASTEROIDE)
-- ============================================================
-- QUÉ HACE (solo esto, nada más):
--   1) EVENTO 1 — ASTEROIDE GIGANTE (cada 16 días):
--      - uniN_asteroid_giant: configuración del evento (fila id=1)
--        · interval_days = 16 (cada cuántos días sale uno)
--        · duration_days = 7  (cuánto dura en el mapa)
--        · bonus_percent = 50 (bonus extra al reciclar)
--        · drop_chance   = 25 (probabilidad del drop único de Norio/Germanio)
--        · next_spawn_at = 0  (el cron programa el primer ciclo al activar)
--      - uniN_asteroid_giant_spawn: el asteroide gigante activo (1 a la vez)
--   2) EVENTO 2 — PVE: ASTEROIDE CON FLOTA NPC:
--      - uniN_asteroid_pve: configuración (fila id=1)
--        · interval_days = 3 · duration_hours = 48 · max_simultaneous = 3
--        · pve_galaxies  = '5,6' (zona PVE)
--        · bonus_percent = 100 · contenedor garantizado
--        · flota NPC por niveles (easy/medium/hard) editable en el panel
--      - uniN_asteroid_pve_spawn: los asteroides PVE activos (con fantasma)
--   3) VERSION = '2.4.15' en uniN_config.
--
-- NO TOCA: asteroides normales (uniN_asteroids), pve_ghosts, flotas,
-- planetas, misiones existentes. Los 2 eventos son independientes.
--
-- TODOS LOS UNIVERSOS: crea las tablas en uni1..uni5 si existen los
-- universos (las tablas nuevas se crean con CREATE TABLE IF NOT EXISTS,
-- así que es 100% idempotente y no da error si ya existen).
-- Sin procedures ni DELIMITER.
--
-- CÓMO EJECUTAR: phpMyAdmin -> base de datos del juego -> pestaña SQL
-- -> pegar este archivo COMPLETO -> Continuar.
-- DESPUÉS: vaciar la carpeta cache/ del VPS (cache.vars.php) y recargar.
-- ============================================================

-- -----------------------------------------------------------
-- 0) ¿Qué universos tengo? (solo informativo)
-- -----------------------------------------------------------
SELECT DISTINCT REPLACE(TABLE_NAME, '_planets', '') AS universos_de_tu_bd
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME LIKE 'uni%\_planets'
ORDER BY universos_de_tu_bd;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI1                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

-- EVENTO 1: configuración del Asteroide Gigante
CREATE TABLE IF NOT EXISTS `uni1_asteroid_giant` (
  `id`              INT(11) NOT NULL DEFAULT 1,
  `enabled`         TINYINT(1) NOT NULL DEFAULT 1,
  `interval_days`   INT(11) NOT NULL DEFAULT 16,
  `duration_days`   INT(11) NOT NULL DEFAULT 7,
  `min_metal`       BIGINT(20) NOT NULL DEFAULT 5000000,
  `max_metal`       BIGINT(20) NOT NULL DEFAULT 50000000,
  `crystal_pct_min` INT(11) NOT NULL DEFAULT 60,
  `crystal_pct_max` INT(11) NOT NULL DEFAULT 90,
  `deut_pct_min`    INT(11) NOT NULL DEFAULT 20,
  `deut_pct_max`    INT(11) NOT NULL DEFAULT 40,
  `bonus_percent`   INT(11) NOT NULL DEFAULT 50,
  `drop_chance`     INT(11) NOT NULL DEFAULT 25,
  `drop_min`        INT(11) NOT NULL DEFAULT 100,
  `drop_max`        INT(11) NOT NULL DEFAULT 1000,
  `next_spawn_at`   INT(11) NOT NULL DEFAULT 0,
  `last_spawn_at`   INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- EVENTO 1: el asteroide gigante activo
CREATE TABLE IF NOT EXISTS `uni1_asteroid_giant_spawn` (
  `id`          INT(11) NOT NULL AUTO_INCREMENT,
  `galaxy`      INT(11) NOT NULL DEFAULT 0,
  `system`      INT(11) NOT NULL DEFAULT 0,
  `planet`      INT(11) NOT NULL DEFAULT 0,
  `metal`       BIGINT(20) NOT NULL DEFAULT 0,
  `crystal`     BIGINT(20) NOT NULL DEFAULT 0,
  `deuterium`   BIGINT(20) NOT NULL DEFAULT 0,
  `drop_type`   VARCHAR(12) NOT NULL DEFAULT '',
  `drop_amount` INT(11) NOT NULL DEFAULT 0,
  `spawn_time`  INT(11) NOT NULL DEFAULT 0,
  `expires_at`  INT(11) NOT NULL DEFAULT 0,
  `claimed_by`  INT(11) NOT NULL DEFAULT 0,
  `claimed_at`  INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `coords` (`galaxy`, `system`, `planet`),
  KEY `expires_at` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

INSERT INTO `uni1_asteroid_giant` (`id`, `enabled`, `interval_days`, `duration_days`, `min_metal`, `max_metal`, `crystal_pct_min`, `crystal_pct_max`, `deut_pct_min`, `deut_pct_max`, `bonus_percent`, `drop_chance`, `drop_min`, `drop_max`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 16, 7, 5000000, 50000000, 60, 90, 20, 40, 50, 25, 100, 1000, 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni1_asteroid_giant` WHERE `id` = 1);

-- EVENTO 2: configuración del Asteroide PVE
CREATE TABLE IF NOT EXISTS `uni1_asteroid_pve` (
  `id`               INT(11) NOT NULL DEFAULT 1,
  `enabled`          TINYINT(1) NOT NULL DEFAULT 1,
  `interval_days`    INT(11) NOT NULL DEFAULT 3,
  `duration_hours`   INT(11) NOT NULL DEFAULT 48,
  `max_simultaneous` INT(11) NOT NULL DEFAULT 3,
  `pve_galaxies`     VARCHAR(100) NOT NULL DEFAULT '5,6',
  `min_metal`        BIGINT(20) NOT NULL DEFAULT 10000000,
  `max_metal`        BIGINT(20) NOT NULL DEFAULT 80000000,
  `bonus_percent`    INT(11) NOT NULL DEFAULT 100,
  `guaranteed_drop`  TINYINT(1) NOT NULL DEFAULT 1,
  `npc_regen_hours`  INT(11) NOT NULL DEFAULT 2,
  `npc_regen_percent` INT(11) NOT NULL DEFAULT 50,
  `npc_tech_attack`  INT(11) NOT NULL DEFAULT 8,
  `npc_tech_shield`  INT(11) NOT NULL DEFAULT 8,
  `npc_tech_armor`   INT(11) NOT NULL DEFAULT 8,
  `fleet_easy`       TEXT NULL,
  `fleet_medium`     TEXT NULL,
  `fleet_hard`       TEXT NULL,
  `next_spawn_at`    INT(11) NOT NULL DEFAULT 0,
  `last_spawn_at`    INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- EVENTO 2: los asteroides PVE activos
CREATE TABLE IF NOT EXISTS `uni1_asteroid_pve_spawn` (
  `id`              INT(11) NOT NULL AUTO_INCREMENT,
  `galaxy`          INT(11) NOT NULL DEFAULT 0,
  `system`          INT(11) NOT NULL DEFAULT 0,
  `planet`          INT(11) NOT NULL DEFAULT 0,
  `ghost_user_id`   INT(11) NOT NULL DEFAULT 0,
  `ghost_planet_id` INT(11) NOT NULL DEFAULT 0,
  `fleet_level`     VARCHAR(10) NOT NULL DEFAULT 'easy',
  `npc_fleet_orig`  TEXT NULL,
  `npc_defeated`    TINYINT(1) NOT NULL DEFAULT 0,
  `npc_regen_at`    INT(11) NOT NULL DEFAULT 0,
  `metal`           BIGINT(20) NOT NULL DEFAULT 0,
  `crystal`         BIGINT(20) NOT NULL DEFAULT 0,
  `deuterium`       BIGINT(20) NOT NULL DEFAULT 0,
  `spawn_time`      INT(11) NOT NULL DEFAULT 0,
  `expires_at`      INT(11) NOT NULL DEFAULT 0,
  `claimed_by`      INT(11) NOT NULL DEFAULT 0,
  `claimed_at`      INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `coords` (`galaxy`, `system`, `planet`),
  KEY `ghost_planet_id` (`ghost_planet_id`),
  KEY `expires_at` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

INSERT INTO `uni1_asteroid_pve` (`id`, `enabled`, `interval_days`, `duration_hours`, `max_simultaneous`, `pve_galaxies`, `min_metal`, `max_metal`, `bonus_percent`, `guaranteed_drop`, `npc_regen_hours`, `npc_regen_percent`, `npc_tech_attack`, `npc_tech_shield`, `npc_tech_armor`, `fleet_easy`, `fleet_medium`, `fleet_hard`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 3, 48, 3, '5,6', 10000000, 80000000, 100, 1, 2, 50, 8, 8, 8,
       '204:500;205:200;206:100',
       '204:1500;205:800;206:400;207:100',
       '204:5000;205:2500;206:1500;207:500;215:200;213:100', 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni1_asteroid_pve` WHERE `id` = 1);

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config') > 0, 'UPDATE `uni1_config` SET `VERSION` = ''2.4.15''', 'SELECT "uni1: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI2                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

CREATE TABLE IF NOT EXISTS `uni2_asteroid_giant` LIKE `uni1_asteroid_giant`;
CREATE TABLE IF NOT EXISTS `uni2_asteroid_giant_spawn` LIKE `uni1_asteroid_giant_spawn`;
INSERT INTO `uni2_asteroid_giant` (`id`, `enabled`, `interval_days`, `duration_days`, `min_metal`, `max_metal`, `crystal_pct_min`, `crystal_pct_max`, `deut_pct_min`, `deut_pct_max`, `bonus_percent`, `drop_chance`, `drop_min`, `drop_max`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 16, 7, 5000000, 50000000, 60, 90, 20, 40, 50, 25, 100, 1000, 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni2_asteroid_giant` WHERE `id` = 1);
CREATE TABLE IF NOT EXISTS `uni2_asteroid_pve` LIKE `uni1_asteroid_pve`;
CREATE TABLE IF NOT EXISTS `uni2_asteroid_pve_spawn` LIKE `uni1_asteroid_pve_spawn`;
INSERT INTO `uni2_asteroid_pve` (`id`, `enabled`, `interval_days`, `duration_hours`, `max_simultaneous`, `pve_galaxies`, `min_metal`, `max_metal`, `bonus_percent`, `guaranteed_drop`, `npc_regen_hours`, `npc_regen_percent`, `npc_tech_attack`, `npc_tech_shield`, `npc_tech_armor`, `fleet_easy`, `fleet_medium`, `fleet_hard`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 3, 48, 3, '5,6', 10000000, 80000000, 100, 1, 2, 50, 8, 8, 8,
       '204:500;205:200;206:100',
       '204:1500;205:800;206:400;207:100',
       '204:5000;205:2500;206:1500;207:500;215:200;213:100', 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni2_asteroid_pve` WHERE `id` = 1);
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config') > 0, 'UPDATE `uni2_config` SET `VERSION` = ''2.4.15''', 'SELECT "uni2: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI3                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

CREATE TABLE IF NOT EXISTS `uni3_asteroid_giant` LIKE `uni1_asteroid_giant`;
CREATE TABLE IF NOT EXISTS `uni3_asteroid_giant_spawn` LIKE `uni1_asteroid_giant_spawn`;
INSERT INTO `uni3_asteroid_giant` (`id`, `enabled`, `interval_days`, `duration_days`, `min_metal`, `max_metal`, `crystal_pct_min`, `crystal_pct_max`, `deut_pct_min`, `deut_pct_max`, `bonus_percent`, `drop_chance`, `drop_min`, `drop_max`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 16, 7, 5000000, 50000000, 60, 90, 20, 40, 50, 25, 100, 1000, 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni3_asteroid_giant` WHERE `id` = 1);
CREATE TABLE IF NOT EXISTS `uni3_asteroid_pve` LIKE `uni1_asteroid_pve`;
CREATE TABLE IF NOT EXISTS `uni3_asteroid_pve_spawn` LIKE `uni1_asteroid_pve_spawn`;
INSERT INTO `uni3_asteroid_pve` (`id`, `enabled`, `interval_days`, `duration_hours`, `max_simultaneous`, `pve_galaxies`, `min_metal`, `max_metal`, `bonus_percent`, `guaranteed_drop`, `npc_regen_hours`, `npc_regen_percent`, `npc_tech_attack`, `npc_tech_shield`, `npc_tech_armor`, `fleet_easy`, `fleet_medium`, `fleet_hard`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 3, 48, 3, '5,6', 10000000, 80000000, 100, 1, 2, 50, 8, 8, 8,
       '204:500;205:200;206:100',
       '204:1500;205:800;206:400;207:100',
       '204:5000;205:2500;206:1500;207:500;215:200;213:100', 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni3_asteroid_pve` WHERE `id` = 1);
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config') > 0, 'UPDATE `uni3_config` SET `VERSION` = ''2.4.15''', 'SELECT "uni3: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI4                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

CREATE TABLE IF NOT EXISTS `uni4_asteroid_giant` LIKE `uni1_asteroid_giant`;
CREATE TABLE IF NOT EXISTS `uni4_asteroid_giant_spawn` LIKE `uni1_asteroid_giant_spawn`;
INSERT INTO `uni4_asteroid_giant` (`id`, `enabled`, `interval_days`, `duration_days`, `min_metal`, `max_metal`, `crystal_pct_min`, `crystal_pct_max`, `deut_pct_min`, `deut_pct_max`, `bonus_percent`, `drop_chance`, `drop_min`, `drop_max`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 16, 7, 5000000, 50000000, 60, 90, 20, 40, 50, 25, 100, 1000, 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni4_asteroid_giant` WHERE `id` = 1);
CREATE TABLE IF NOT EXISTS `uni4_asteroid_pve` LIKE `uni1_asteroid_pve`;
CREATE TABLE IF NOT EXISTS `uni4_asteroid_pve_spawn` LIKE `uni1_asteroid_pve_spawn`;
INSERT INTO `uni4_asteroid_pve` (`id`, `enabled`, `interval_days`, `duration_hours`, `max_simultaneous`, `pve_galaxies`, `min_metal`, `max_metal`, `bonus_percent`, `guaranteed_drop`, `npc_regen_hours`, `npc_regen_percent`, `npc_tech_attack`, `npc_tech_shield`, `npc_tech_armor`, `fleet_easy`, `fleet_medium`, `fleet_hard`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 3, 48, 3, '5,6', 10000000, 80000000, 100, 1, 2, 50, 8, 8, 8,
       '204:500;205:200;206:100',
       '204:1500;205:800;206:400;207:100',
       '204:5000;205:2500;206:1500;207:500;215:200;213:100', 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni4_asteroid_pve` WHERE `id` = 1);
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config') > 0, 'UPDATE `uni4_config` SET `VERSION` = ''2.4.15''', 'SELECT "uni4: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI5                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

CREATE TABLE IF NOT EXISTS `uni5_asteroid_giant` LIKE `uni1_asteroid_giant`;
CREATE TABLE IF NOT EXISTS `uni5_asteroid_giant_spawn` LIKE `uni1_asteroid_giant_spawn`;
INSERT INTO `uni5_asteroid_giant` (`id`, `enabled`, `interval_days`, `duration_days`, `min_metal`, `max_metal`, `crystal_pct_min`, `crystal_pct_max`, `deut_pct_min`, `deut_pct_max`, `bonus_percent`, `drop_chance`, `drop_min`, `drop_max`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 16, 7, 5000000, 50000000, 60, 90, 20, 40, 50, 25, 100, 1000, 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni5_asteroid_giant` WHERE `id` = 1);
CREATE TABLE IF NOT EXISTS `uni5_asteroid_pve` LIKE `uni1_asteroid_pve`;
CREATE TABLE IF NOT EXISTS `uni5_asteroid_pve_spawn` LIKE `uni1_asteroid_pve_spawn`;
INSERT INTO `uni5_asteroid_pve` (`id`, `enabled`, `interval_days`, `duration_hours`, `max_simultaneous`, `pve_galaxies`, `min_metal`, `max_metal`, `bonus_percent`, `guaranteed_drop`, `npc_regen_hours`, `npc_regen_percent`, `npc_tech_attack`, `npc_tech_shield`, `npc_tech_armor`, `fleet_easy`, `fleet_medium`, `fleet_hard`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 3, 48, 3, '5,6', 10000000, 80000000, 100, 1, 2, 50, 8, 8, 8,
       '204:500;205:200;206:100',
       '204:1500;205:800;206:400;207:100',
       '204:5000;205:2500;206:1500;207:500;215:200;213:100', 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni5_asteroid_pve` WHERE `id` = 1);
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config') > 0, 'UPDATE `uni5_config` SET `VERSION` = ''2.4.15''', 'SELECT "uni5: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- -----------------------------------------------------------
-- RESUMEN FINAL (informativo)
-- -----------------------------------------------------------
SELECT 'EVENTOS DE ASTEROIDE v2.4.15 aplicados' AS resultado;
