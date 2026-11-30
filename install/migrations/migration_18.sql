-- ============================================================
-- AstroIO — migration_18.sql (v2.4.14 — RECURSOS NUEVOS: CONTENEDORES + BANCO) — REVISIÓN 2
-- ============================================================
-- QUÉ HACE (solo esto, nada más):
--   1) BANCO DE ALIANZA (uniN_alliance_bank):
--      - Añade las columnas `norium` y `germanium` (BIGINT, DEFAULT 0)
--        para que los jugadores puedan guardar sus recursos nuevos
--        igual que metal/cristal/deuterio.
--      - Añade `untx20` SOLO si falta (por seguridad, el código v2.0
--        del banco la usa).
--      - Amplía el ENUM `recurso` de uniN_alliance_bank_log para que
--        el historial acepte norium/germanium/untx20.
--   2) CONTENEDORES (uniN_container_loot):
--      - Añade 8 premios nuevos: Norium y Germanio en común/raro/épico/mítico.
--      - El valor que cae se calcula con la producción/hora del planeta
--        (misma mecánica que metal/cristal/deuterio, ya programada en PHP).
--      - Restaura el total de probabilidades: rebaja un poco los premios
--        de metal/cristal/deuterio (solo la PRIMERA vez, para que el total
--        siga siendo ~99.8% y no se premie de más al repetir el script).
--   3) VERSION = '2.4.14' en uniN_config.
--
-- NO TOCA: pase de batalla (no necesita SQL), minas, flotas, planetas.
-- ============================================================
-- REVISIÓN 2 (corrige el error #1146 de phpMyAdmin):
--   1) La comprobación de premios Norio/Germanio usa ahora SQL dinámico
--      (PREPARE/EXECUTE). Antes se consultaba `uniN_container_loot`
--      directamente dentro de IF(): MySQL resuelve TODAS las tablas de la
--      sentencia aunque la condición no se cumpla, así que si un universo
--      no tenía la tabla abortaba con "#1146 La tabla ... no existe".
--   2) Si un universo NO tiene las tablas de contenedores, ahora se crean
--      con el esquema del instalador (v3.4) y se rellenan con los premios
--      estándar + Norio/Germanio: la página de contenedores queda operativa
--      también en esos universos.
--   3) NOTA phpMyAdmin: los avisos del "Análisis estático" (near "IF", near
--      "SELECT", etc.) son falsos positivos de su parser; salían igual con
--      los SQL anteriores y NO impiden ejecutar. Pulsa Continuar: solo
--      importa que MySQL no devuelva un error rojo (#1146, #1064...).
-- ============================================================
--
-- TODOS LOS UNIVERSOS: detecta uni1..uni5 con information_schema y salta
-- los que no existan. Idempotente: se puede ejecutar varias veces.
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
-- ║  UNI1
-- ╚════════════════════════════════════════════════════════════╝
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank' AND COLUMN_NAME='norium'), 'ALTER TABLE `uni1_alliance_bank` ADD COLUMN `norium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `darkmatter`', 'SELECT "uni1: norium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank' AND COLUMN_NAME='germanium'), 'ALTER TABLE `uni1_alliance_bank` ADD COLUMN `germanium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `norium`', 'SELECT "uni1: germanium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank' AND COLUMN_NAME='untx20'), 'ALTER TABLE `uni1_alliance_bank` ADD COLUMN `untx20` BIGINT(20) NOT NULL DEFAULT 0 AFTER `ntx20`', 'SELECT "uni1: untx20 ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank_log') > 0, 'ALTER TABLE `uni1_alliance_bank_log` MODIFY COLUMN `recurso` ENUM(''metal'',''crystal'',''deuterium'',''darkmatter'',''ntx20'',''untx20'',''norium'',''germanium'',''none'') NOT NULL DEFAULT ''none''', 'SELECT "uni1: log del banco sin tabla (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Existía la tabla de contenedores antes de este script?
SET @loot_pre_uni1 := (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_container_loot');
-- (REVISIÓN 2) Si faltaba, se crea con el mismo esquema del instalador (v3.4);
-- si ya existía, CREATE TABLE IF NOT EXISTS no hace nada.
CREATE TABLE IF NOT EXISTS `uni1_container_loot` (
  `loot_id` int(11) NOT NULL AUTO_INCREMENT,
  `loot_name` varchar(50) NOT NULL,
  `loot_icon` varchar(10) NOT NULL,
  `loot_rarity` varchar(20) NOT NULL,
  `loot_chance` decimal(5,2) NOT NULL,
  `loot_type` varchar(20) NOT NULL,
  `loot_value_min` int(11) NOT NULL DEFAULT 0,
  `loot_value_max` int(11) NOT NULL DEFAULT 0,
  `loot_extra_id` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`loot_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
CREATE TABLE IF NOT EXISTS `uni1_container_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `loot_id` int(11) NOT NULL,
  `loot_value` int(11) NOT NULL DEFAULT 0,
  `opened_at` int(11) NOT NULL,
  PRIMARY KEY (`history_id`),
  KEY `user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
-- (REVISIÓN 2) Semilla estándar: SOLO entra si la tabla es nueva o está vacía;
-- si ya tenía premios, no se toca nada (no duplica).
SET @loot_cuenta_uni1 := 0;
SET @sql := IF(@loot_pre_uni1 = 1, 'SET @loot_cuenta_uni1 := (SELECT COUNT(*) FROM `uni1_container_loot`)', 'SET @loot_cuenta_uni1 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_pre_uni1 = 0 OR @loot_cuenta_uni1 = 0, 'INSERT INTO `uni1_container_loot` (`loot_id`, `loot_name`, `loot_icon`, `loot_rarity`, `loot_chance`, `loot_type`, `loot_value_min`, `loot_value_max`, `loot_extra_id`) VALUES (1, ''Metal'', ''M'', ''common'', 23.30, ''metal'', 1000, 5000, 0), (2, ''Cristal'', ''C'', ''common'', 18.64, ''crystal'', 500, 2500, 0), (3, ''Deuterio'', ''D'', ''common'', 9.32, ''deuterium'', 200, 1000, 0), (4, ''Metal'', ''M'', ''rare'', 7.46, ''metal'', 5000, 20000, 0), (5, ''Cristal'', ''C'', ''rare'', 6.52, ''crystal'', 2500, 10000, 0), (6, ''Deuterio'', ''D'', ''rare'', 4.66, ''deuterium'', 1000, 4000, 0), (7, ''Cazador Ligero'', ''S'', ''rare'', 2.80, ''ship'', 1, 1, 204), (8, ''Lanzamisiles'', ''S'', ''rare'', 1.86, ''defense'', 1, 1, 401), (9, ''Materia Oscura'', ''DM'', ''epic'', 4.66, ''darkmatter'', 100, 500, 0), (10, ''Crucero'', ''S'', ''epic'', 2.80, ''ship'', 1, 1, 206), (11, ''Canon Gauss'', ''S'', ''epic'', 1.86, ''defense'', 1, 1, 404), (12, ''Metal'', ''M'', ''epic'', 2.80, ''metal'', 20000, 100000, 0), (13, ''Cristal'', ''C'', ''epic'', 1.86, ''crystal'', 10000, 50000, 0), (14, ''Nave de Batalla'', ''S'', ''mythic'', 1.40, ''ship'', 1, 1, 207), (15, ''Materia Oscura'', ''DM'', ''mythic'', 1.40, ''darkmatter'', 1000, 5000, 0), (16, ''Metal'', ''M'', ''mythic'', 0.93, ''metal'', 100000, 500000, 0), (17, ''Cristal'', ''C'', ''mythic'', 0.47, ''crystal'', 50000, 250000, 0), (18, ''Deuterio'', ''D'', ''mythic'', 0.28, ''deuterium'', 20000, 100000, 0), (40, ''Recursos de Expedición'', ''EXP'', ''common'', 0.11, ''booster'', 1, 1, 13), (41, ''Extracción de MO'', ''MO'', ''common'', 0.11, ''booster'', 1, 1, 9), (42, ''Producción de Recursos'', ''PRO'', ''common'', 0.11, ''booster'', 1, 1, 10), (43, ''Poder de Espionaje'', ''SPY'', ''common'', 0.11, ''booster'', 1, 1, 11), (44, ''Producción de Energía'', ''ENE'', ''common'', 0.11, ''booster'', 1, 1, 12), (45, ''Recursos de Expedición'', ''EXP'', ''rare'', 0.30, ''booster'', 1, 1, 13), (46, ''Extracción de MO'', ''MO'', ''rare'', 0.30, ''booster'', 1, 1, 9), (47, ''Producción de Recursos'', ''PRO'', ''rare'', 0.30, ''booster'', 1, 1, 10), (48, ''Poder de Espionaje'', ''SPY'', ''rare'', 0.30, ''booster'', 1, 1, 11), (49, ''Producción de Energía'', ''ENE'', ''rare'', 0.30, ''booster'', 1, 1, 12), (50, ''Recursos de Expedición'', ''EXP'', ''epic'', 0.45, ''booster'', 1, 1, 13), (51, ''Extracción de MO'', ''MO'', ''epic'', 0.45, ''booster'', 1, 1, 9), (52, ''Producción de Recursos'', ''PRO'', ''epic'', 0.45, ''booster'', 1, 1, 10), (53, ''Poder de Espionaje'', ''SPY'', ''epic'', 0.45, ''booster'', 1, 1, 11), (54, ''Producción de Energía'', ''ENE'', ''epic'', 0.45, ''booster'', 1, 1, 12), (55, ''Recursos de Expedición'', ''EXP'', ''mythic'', 0.50, ''booster'', 1, 1, 13), (56, ''Extracción de MO'', ''MO'', ''mythic'', 0.50, ''booster'', 1, 1, 9), (57, ''Producción de Recursos'', ''PRO'', ''mythic'', 0.50, ''booster'', 1, 1, 10), (58, ''Poder de Espionaje'', ''SPY'', ''mythic'', 0.50, ''booster'', 1, 1, 11), (59, ''Producción de Energía'', ''ENE'', ''mythic'', 0.50, ''booster'', 1, 1, 12)', 'SELECT "uni1: container_loot ya tenia premios (semilla omitida)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Ya tiene premios de Norio? Comprobado con SQL dinámico para NO
-- fallar (#1146) en universos sin tabla: MySQL resuelve TODAS las tablas de una
-- sentencia aunque el IF() no se cumpla, por eso la consulta directa rompía.
SET @norium_uni1 := 0;
SET @sql := IF(@loot_pre_uni1 = 1, 'SET @norium_uni1 := (SELECT COUNT(*) FROM `uni1_container_loot` WHERE loot_type = ''norium'')', 'SET @norium_uni1 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @loot_uni1 := IF(@norium_uni1 = 0, 1, 0); -- 1 = primera vez: aplicar rebalance+altas
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 1.00) WHERE loot_type = ''metal'' AND loot_rarity = ''common''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.50) WHERE loot_type = ''crystal'' AND loot_rarity = ''common''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''deuterium'' AND loot_rarity = ''common''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''metal'' AND loot_rarity = ''rare''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''crystal'' AND loot_rarity = ''rare''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''deuterium'' AND loot_rarity = ''rare''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''metal'' AND loot_rarity = ''epic''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''crystal'' AND loot_rarity = ''epic''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''metal'' AND loot_rarity = ''mythic''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'UPDATE `uni1_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''crystal'' AND loot_rarity = ''mythic''', 'SELECT "uni1: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni1 = 1, 'INSERT INTO `uni1_container_loot` (loot_name, loot_icon, loot_rarity, loot_chance, loot_type, loot_value_min, loot_value_max, loot_extra_id) VALUES (''Norium'', ''NOR'', ''common'', 0.8, ''norium'', 500, 2500, 0), (''Germanium'', ''GER'', ''common'', 0.8, ''germanium'', 300, 1500, 0), (''Norium'', ''NOR'', ''rare'', 0.5, ''norium'', 2500, 10000, 0), (''Germanium'', ''GER'', ''rare'', 0.5, ''germanium'', 1500, 6000, 0), (''Norium'', ''NOR'', ''epic'', 0.3, ''norium'', 10000, 50000, 0), (''Germanium'', ''GER'', ''epic'', 0.3, ''germanium'', 6000, 30000, 0), (''Norium'', ''NOR'', ''mythic'', 0.15, ''norium'', 50000, 250000, 0), (''Germanium'', ''GER'', ''mythic'', 0.15, ''germanium'', 30000, 150000, 0)', 'SELECT "uni1: premios norio/germanio ya insertados (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config') > 0, 'UPDATE `uni1_config` SET `VERSION` = ''2.4.14''', 'SELECT "uni1: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI2
-- ╚════════════════════════════════════════════════════════════╝
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank' AND COLUMN_NAME='norium'), 'ALTER TABLE `uni2_alliance_bank` ADD COLUMN `norium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `darkmatter`', 'SELECT "uni2: norium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank' AND COLUMN_NAME='germanium'), 'ALTER TABLE `uni2_alliance_bank` ADD COLUMN `germanium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `norium`', 'SELECT "uni2: germanium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank' AND COLUMN_NAME='untx20'), 'ALTER TABLE `uni2_alliance_bank` ADD COLUMN `untx20` BIGINT(20) NOT NULL DEFAULT 0 AFTER `ntx20`', 'SELECT "uni2: untx20 ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank_log') > 0, 'ALTER TABLE `uni2_alliance_bank_log` MODIFY COLUMN `recurso` ENUM(''metal'',''crystal'',''deuterium'',''darkmatter'',''ntx20'',''untx20'',''norium'',''germanium'',''none'') NOT NULL DEFAULT ''none''', 'SELECT "uni2: log del banco sin tabla (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Existía la tabla de contenedores antes de este script?
SET @loot_pre_uni2 := (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_container_loot');
-- (REVISIÓN 2) Si faltaba, se crea con el mismo esquema del instalador (v3.4);
-- si ya existía, CREATE TABLE IF NOT EXISTS no hace nada.
CREATE TABLE IF NOT EXISTS `uni2_container_loot` (
  `loot_id` int(11) NOT NULL AUTO_INCREMENT,
  `loot_name` varchar(50) NOT NULL,
  `loot_icon` varchar(10) NOT NULL,
  `loot_rarity` varchar(20) NOT NULL,
  `loot_chance` decimal(5,2) NOT NULL,
  `loot_type` varchar(20) NOT NULL,
  `loot_value_min` int(11) NOT NULL DEFAULT 0,
  `loot_value_max` int(11) NOT NULL DEFAULT 0,
  `loot_extra_id` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`loot_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
CREATE TABLE IF NOT EXISTS `uni2_container_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `loot_id` int(11) NOT NULL,
  `loot_value` int(11) NOT NULL DEFAULT 0,
  `opened_at` int(11) NOT NULL,
  PRIMARY KEY (`history_id`),
  KEY `user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
-- (REVISIÓN 2) Semilla estándar: SOLO entra si la tabla es nueva o está vacía;
-- si ya tenía premios, no se toca nada (no duplica).
SET @loot_cuenta_uni2 := 0;
SET @sql := IF(@loot_pre_uni2 = 1, 'SET @loot_cuenta_uni2 := (SELECT COUNT(*) FROM `uni2_container_loot`)', 'SET @loot_cuenta_uni2 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_pre_uni2 = 0 OR @loot_cuenta_uni2 = 0, 'INSERT INTO `uni2_container_loot` (`loot_id`, `loot_name`, `loot_icon`, `loot_rarity`, `loot_chance`, `loot_type`, `loot_value_min`, `loot_value_max`, `loot_extra_id`) VALUES (1, ''Metal'', ''M'', ''common'', 23.30, ''metal'', 1000, 5000, 0), (2, ''Cristal'', ''C'', ''common'', 18.64, ''crystal'', 500, 2500, 0), (3, ''Deuterio'', ''D'', ''common'', 9.32, ''deuterium'', 200, 1000, 0), (4, ''Metal'', ''M'', ''rare'', 7.46, ''metal'', 5000, 20000, 0), (5, ''Cristal'', ''C'', ''rare'', 6.52, ''crystal'', 2500, 10000, 0), (6, ''Deuterio'', ''D'', ''rare'', 4.66, ''deuterium'', 1000, 4000, 0), (7, ''Cazador Ligero'', ''S'', ''rare'', 2.80, ''ship'', 1, 1, 204), (8, ''Lanzamisiles'', ''S'', ''rare'', 1.86, ''defense'', 1, 1, 401), (9, ''Materia Oscura'', ''DM'', ''epic'', 4.66, ''darkmatter'', 100, 500, 0), (10, ''Crucero'', ''S'', ''epic'', 2.80, ''ship'', 1, 1, 206), (11, ''Canon Gauss'', ''S'', ''epic'', 1.86, ''defense'', 1, 1, 404), (12, ''Metal'', ''M'', ''epic'', 2.80, ''metal'', 20000, 100000, 0), (13, ''Cristal'', ''C'', ''epic'', 1.86, ''crystal'', 10000, 50000, 0), (14, ''Nave de Batalla'', ''S'', ''mythic'', 1.40, ''ship'', 1, 1, 207), (15, ''Materia Oscura'', ''DM'', ''mythic'', 1.40, ''darkmatter'', 1000, 5000, 0), (16, ''Metal'', ''M'', ''mythic'', 0.93, ''metal'', 100000, 500000, 0), (17, ''Cristal'', ''C'', ''mythic'', 0.47, ''crystal'', 50000, 250000, 0), (18, ''Deuterio'', ''D'', ''mythic'', 0.28, ''deuterium'', 20000, 100000, 0), (40, ''Recursos de Expedición'', ''EXP'', ''common'', 0.11, ''booster'', 1, 1, 13), (41, ''Extracción de MO'', ''MO'', ''common'', 0.11, ''booster'', 1, 1, 9), (42, ''Producción de Recursos'', ''PRO'', ''common'', 0.11, ''booster'', 1, 1, 10), (43, ''Poder de Espionaje'', ''SPY'', ''common'', 0.11, ''booster'', 1, 1, 11), (44, ''Producción de Energía'', ''ENE'', ''common'', 0.11, ''booster'', 1, 1, 12), (45, ''Recursos de Expedición'', ''EXP'', ''rare'', 0.30, ''booster'', 1, 1, 13), (46, ''Extracción de MO'', ''MO'', ''rare'', 0.30, ''booster'', 1, 1, 9), (47, ''Producción de Recursos'', ''PRO'', ''rare'', 0.30, ''booster'', 1, 1, 10), (48, ''Poder de Espionaje'', ''SPY'', ''rare'', 0.30, ''booster'', 1, 1, 11), (49, ''Producción de Energía'', ''ENE'', ''rare'', 0.30, ''booster'', 1, 1, 12), (50, ''Recursos de Expedición'', ''EXP'', ''epic'', 0.45, ''booster'', 1, 1, 13), (51, ''Extracción de MO'', ''MO'', ''epic'', 0.45, ''booster'', 1, 1, 9), (52, ''Producción de Recursos'', ''PRO'', ''epic'', 0.45, ''booster'', 1, 1, 10), (53, ''Poder de Espionaje'', ''SPY'', ''epic'', 0.45, ''booster'', 1, 1, 11), (54, ''Producción de Energía'', ''ENE'', ''epic'', 0.45, ''booster'', 1, 1, 12), (55, ''Recursos de Expedición'', ''EXP'', ''mythic'', 0.50, ''booster'', 1, 1, 13), (56, ''Extracción de MO'', ''MO'', ''mythic'', 0.50, ''booster'', 1, 1, 9), (57, ''Producción de Recursos'', ''PRO'', ''mythic'', 0.50, ''booster'', 1, 1, 10), (58, ''Poder de Espionaje'', ''SPY'', ''mythic'', 0.50, ''booster'', 1, 1, 11), (59, ''Producción de Energía'', ''ENE'', ''mythic'', 0.50, ''booster'', 1, 1, 12)', 'SELECT "uni2: container_loot ya tenia premios (semilla omitida)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Ya tiene premios de Norio? Comprobado con SQL dinámico para NO
-- fallar (#1146) en universos sin tabla: MySQL resuelve TODAS las tablas de una
-- sentencia aunque el IF() no se cumpla, por eso la consulta directa rompía.
SET @norium_uni2 := 0;
SET @sql := IF(@loot_pre_uni2 = 1, 'SET @norium_uni2 := (SELECT COUNT(*) FROM `uni2_container_loot` WHERE loot_type = ''norium'')', 'SET @norium_uni2 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @loot_uni2 := IF(@norium_uni2 = 0, 1, 0); -- 1 = primera vez: aplicar rebalance+altas
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 1.00) WHERE loot_type = ''metal'' AND loot_rarity = ''common''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.50) WHERE loot_type = ''crystal'' AND loot_rarity = ''common''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''deuterium'' AND loot_rarity = ''common''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''metal'' AND loot_rarity = ''rare''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''crystal'' AND loot_rarity = ''rare''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''deuterium'' AND loot_rarity = ''rare''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''metal'' AND loot_rarity = ''epic''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''crystal'' AND loot_rarity = ''epic''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''metal'' AND loot_rarity = ''mythic''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'UPDATE `uni2_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''crystal'' AND loot_rarity = ''mythic''', 'SELECT "uni2: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni2 = 1, 'INSERT INTO `uni2_container_loot` (loot_name, loot_icon, loot_rarity, loot_chance, loot_type, loot_value_min, loot_value_max, loot_extra_id) VALUES (''Norium'', ''NOR'', ''common'', 0.8, ''norium'', 500, 2500, 0), (''Germanium'', ''GER'', ''common'', 0.8, ''germanium'', 300, 1500, 0), (''Norium'', ''NOR'', ''rare'', 0.5, ''norium'', 2500, 10000, 0), (''Germanium'', ''GER'', ''rare'', 0.5, ''germanium'', 1500, 6000, 0), (''Norium'', ''NOR'', ''epic'', 0.3, ''norium'', 10000, 50000, 0), (''Germanium'', ''GER'', ''epic'', 0.3, ''germanium'', 6000, 30000, 0), (''Norium'', ''NOR'', ''mythic'', 0.15, ''norium'', 50000, 250000, 0), (''Germanium'', ''GER'', ''mythic'', 0.15, ''germanium'', 30000, 150000, 0)', 'SELECT "uni2: premios norio/germanio ya insertados (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config') > 0, 'UPDATE `uni2_config` SET `VERSION` = ''2.4.14''', 'SELECT "uni2: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI3
-- ╚════════════════════════════════════════════════════════════╝
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank' AND COLUMN_NAME='norium'), 'ALTER TABLE `uni3_alliance_bank` ADD COLUMN `norium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `darkmatter`', 'SELECT "uni3: norium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank' AND COLUMN_NAME='germanium'), 'ALTER TABLE `uni3_alliance_bank` ADD COLUMN `germanium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `norium`', 'SELECT "uni3: germanium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank' AND COLUMN_NAME='untx20'), 'ALTER TABLE `uni3_alliance_bank` ADD COLUMN `untx20` BIGINT(20) NOT NULL DEFAULT 0 AFTER `ntx20`', 'SELECT "uni3: untx20 ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank_log') > 0, 'ALTER TABLE `uni3_alliance_bank_log` MODIFY COLUMN `recurso` ENUM(''metal'',''crystal'',''deuterium'',''darkmatter'',''ntx20'',''untx20'',''norium'',''germanium'',''none'') NOT NULL DEFAULT ''none''', 'SELECT "uni3: log del banco sin tabla (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Existía la tabla de contenedores antes de este script?
SET @loot_pre_uni3 := (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_container_loot');
-- (REVISIÓN 2) Si faltaba, se crea con el mismo esquema del instalador (v3.4);
-- si ya existía, CREATE TABLE IF NOT EXISTS no hace nada.
CREATE TABLE IF NOT EXISTS `uni3_container_loot` (
  `loot_id` int(11) NOT NULL AUTO_INCREMENT,
  `loot_name` varchar(50) NOT NULL,
  `loot_icon` varchar(10) NOT NULL,
  `loot_rarity` varchar(20) NOT NULL,
  `loot_chance` decimal(5,2) NOT NULL,
  `loot_type` varchar(20) NOT NULL,
  `loot_value_min` int(11) NOT NULL DEFAULT 0,
  `loot_value_max` int(11) NOT NULL DEFAULT 0,
  `loot_extra_id` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`loot_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
CREATE TABLE IF NOT EXISTS `uni3_container_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `loot_id` int(11) NOT NULL,
  `loot_value` int(11) NOT NULL DEFAULT 0,
  `opened_at` int(11) NOT NULL,
  PRIMARY KEY (`history_id`),
  KEY `user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
-- (REVISIÓN 2) Semilla estándar: SOLO entra si la tabla es nueva o está vacía;
-- si ya tenía premios, no se toca nada (no duplica).
SET @loot_cuenta_uni3 := 0;
SET @sql := IF(@loot_pre_uni3 = 1, 'SET @loot_cuenta_uni3 := (SELECT COUNT(*) FROM `uni3_container_loot`)', 'SET @loot_cuenta_uni3 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_pre_uni3 = 0 OR @loot_cuenta_uni3 = 0, 'INSERT INTO `uni3_container_loot` (`loot_id`, `loot_name`, `loot_icon`, `loot_rarity`, `loot_chance`, `loot_type`, `loot_value_min`, `loot_value_max`, `loot_extra_id`) VALUES (1, ''Metal'', ''M'', ''common'', 23.30, ''metal'', 1000, 5000, 0), (2, ''Cristal'', ''C'', ''common'', 18.64, ''crystal'', 500, 2500, 0), (3, ''Deuterio'', ''D'', ''common'', 9.32, ''deuterium'', 200, 1000, 0), (4, ''Metal'', ''M'', ''rare'', 7.46, ''metal'', 5000, 20000, 0), (5, ''Cristal'', ''C'', ''rare'', 6.52, ''crystal'', 2500, 10000, 0), (6, ''Deuterio'', ''D'', ''rare'', 4.66, ''deuterium'', 1000, 4000, 0), (7, ''Cazador Ligero'', ''S'', ''rare'', 2.80, ''ship'', 1, 1, 204), (8, ''Lanzamisiles'', ''S'', ''rare'', 1.86, ''defense'', 1, 1, 401), (9, ''Materia Oscura'', ''DM'', ''epic'', 4.66, ''darkmatter'', 100, 500, 0), (10, ''Crucero'', ''S'', ''epic'', 2.80, ''ship'', 1, 1, 206), (11, ''Canon Gauss'', ''S'', ''epic'', 1.86, ''defense'', 1, 1, 404), (12, ''Metal'', ''M'', ''epic'', 2.80, ''metal'', 20000, 100000, 0), (13, ''Cristal'', ''C'', ''epic'', 1.86, ''crystal'', 10000, 50000, 0), (14, ''Nave de Batalla'', ''S'', ''mythic'', 1.40, ''ship'', 1, 1, 207), (15, ''Materia Oscura'', ''DM'', ''mythic'', 1.40, ''darkmatter'', 1000, 5000, 0), (16, ''Metal'', ''M'', ''mythic'', 0.93, ''metal'', 100000, 500000, 0), (17, ''Cristal'', ''C'', ''mythic'', 0.47, ''crystal'', 50000, 250000, 0), (18, ''Deuterio'', ''D'', ''mythic'', 0.28, ''deuterium'', 20000, 100000, 0), (40, ''Recursos de Expedición'', ''EXP'', ''common'', 0.11, ''booster'', 1, 1, 13), (41, ''Extracción de MO'', ''MO'', ''common'', 0.11, ''booster'', 1, 1, 9), (42, ''Producción de Recursos'', ''PRO'', ''common'', 0.11, ''booster'', 1, 1, 10), (43, ''Poder de Espionaje'', ''SPY'', ''common'', 0.11, ''booster'', 1, 1, 11), (44, ''Producción de Energía'', ''ENE'', ''common'', 0.11, ''booster'', 1, 1, 12), (45, ''Recursos de Expedición'', ''EXP'', ''rare'', 0.30, ''booster'', 1, 1, 13), (46, ''Extracción de MO'', ''MO'', ''rare'', 0.30, ''booster'', 1, 1, 9), (47, ''Producción de Recursos'', ''PRO'', ''rare'', 0.30, ''booster'', 1, 1, 10), (48, ''Poder de Espionaje'', ''SPY'', ''rare'', 0.30, ''booster'', 1, 1, 11), (49, ''Producción de Energía'', ''ENE'', ''rare'', 0.30, ''booster'', 1, 1, 12), (50, ''Recursos de Expedición'', ''EXP'', ''epic'', 0.45, ''booster'', 1, 1, 13), (51, ''Extracción de MO'', ''MO'', ''epic'', 0.45, ''booster'', 1, 1, 9), (52, ''Producción de Recursos'', ''PRO'', ''epic'', 0.45, ''booster'', 1, 1, 10), (53, ''Poder de Espionaje'', ''SPY'', ''epic'', 0.45, ''booster'', 1, 1, 11), (54, ''Producción de Energía'', ''ENE'', ''epic'', 0.45, ''booster'', 1, 1, 12), (55, ''Recursos de Expedición'', ''EXP'', ''mythic'', 0.50, ''booster'', 1, 1, 13), (56, ''Extracción de MO'', ''MO'', ''mythic'', 0.50, ''booster'', 1, 1, 9), (57, ''Producción de Recursos'', ''PRO'', ''mythic'', 0.50, ''booster'', 1, 1, 10), (58, ''Poder de Espionaje'', ''SPY'', ''mythic'', 0.50, ''booster'', 1, 1, 11), (59, ''Producción de Energía'', ''ENE'', ''mythic'', 0.50, ''booster'', 1, 1, 12)', 'SELECT "uni3: container_loot ya tenia premios (semilla omitida)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Ya tiene premios de Norio? Comprobado con SQL dinámico para NO
-- fallar (#1146) en universos sin tabla: MySQL resuelve TODAS las tablas de una
-- sentencia aunque el IF() no se cumpla, por eso la consulta directa rompía.
SET @norium_uni3 := 0;
SET @sql := IF(@loot_pre_uni3 = 1, 'SET @norium_uni3 := (SELECT COUNT(*) FROM `uni3_container_loot` WHERE loot_type = ''norium'')', 'SET @norium_uni3 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @loot_uni3 := IF(@norium_uni3 = 0, 1, 0); -- 1 = primera vez: aplicar rebalance+altas
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 1.00) WHERE loot_type = ''metal'' AND loot_rarity = ''common''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.50) WHERE loot_type = ''crystal'' AND loot_rarity = ''common''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''deuterium'' AND loot_rarity = ''common''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''metal'' AND loot_rarity = ''rare''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''crystal'' AND loot_rarity = ''rare''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''deuterium'' AND loot_rarity = ''rare''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''metal'' AND loot_rarity = ''epic''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''crystal'' AND loot_rarity = ''epic''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''metal'' AND loot_rarity = ''mythic''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'UPDATE `uni3_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''crystal'' AND loot_rarity = ''mythic''', 'SELECT "uni3: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni3 = 1, 'INSERT INTO `uni3_container_loot` (loot_name, loot_icon, loot_rarity, loot_chance, loot_type, loot_value_min, loot_value_max, loot_extra_id) VALUES (''Norium'', ''NOR'', ''common'', 0.8, ''norium'', 500, 2500, 0), (''Germanium'', ''GER'', ''common'', 0.8, ''germanium'', 300, 1500, 0), (''Norium'', ''NOR'', ''rare'', 0.5, ''norium'', 2500, 10000, 0), (''Germanium'', ''GER'', ''rare'', 0.5, ''germanium'', 1500, 6000, 0), (''Norium'', ''NOR'', ''epic'', 0.3, ''norium'', 10000, 50000, 0), (''Germanium'', ''GER'', ''epic'', 0.3, ''germanium'', 6000, 30000, 0), (''Norium'', ''NOR'', ''mythic'', 0.15, ''norium'', 50000, 250000, 0), (''Germanium'', ''GER'', ''mythic'', 0.15, ''germanium'', 30000, 150000, 0)', 'SELECT "uni3: premios norio/germanio ya insertados (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config') > 0, 'UPDATE `uni3_config` SET `VERSION` = ''2.4.14''', 'SELECT "uni3: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI4
-- ╚════════════════════════════════════════════════════════════╝
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank' AND COLUMN_NAME='norium'), 'ALTER TABLE `uni4_alliance_bank` ADD COLUMN `norium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `darkmatter`', 'SELECT "uni4: norium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank' AND COLUMN_NAME='germanium'), 'ALTER TABLE `uni4_alliance_bank` ADD COLUMN `germanium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `norium`', 'SELECT "uni4: germanium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank' AND COLUMN_NAME='untx20'), 'ALTER TABLE `uni4_alliance_bank` ADD COLUMN `untx20` BIGINT(20) NOT NULL DEFAULT 0 AFTER `ntx20`', 'SELECT "uni4: untx20 ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank_log') > 0, 'ALTER TABLE `uni4_alliance_bank_log` MODIFY COLUMN `recurso` ENUM(''metal'',''crystal'',''deuterium'',''darkmatter'',''ntx20'',''untx20'',''norium'',''germanium'',''none'') NOT NULL DEFAULT ''none''', 'SELECT "uni4: log del banco sin tabla (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Existía la tabla de contenedores antes de este script?
SET @loot_pre_uni4 := (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_container_loot');
-- (REVISIÓN 2) Si faltaba, se crea con el mismo esquema del instalador (v3.4);
-- si ya existía, CREATE TABLE IF NOT EXISTS no hace nada.
CREATE TABLE IF NOT EXISTS `uni4_container_loot` (
  `loot_id` int(11) NOT NULL AUTO_INCREMENT,
  `loot_name` varchar(50) NOT NULL,
  `loot_icon` varchar(10) NOT NULL,
  `loot_rarity` varchar(20) NOT NULL,
  `loot_chance` decimal(5,2) NOT NULL,
  `loot_type` varchar(20) NOT NULL,
  `loot_value_min` int(11) NOT NULL DEFAULT 0,
  `loot_value_max` int(11) NOT NULL DEFAULT 0,
  `loot_extra_id` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`loot_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
CREATE TABLE IF NOT EXISTS `uni4_container_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `loot_id` int(11) NOT NULL,
  `loot_value` int(11) NOT NULL DEFAULT 0,
  `opened_at` int(11) NOT NULL,
  PRIMARY KEY (`history_id`),
  KEY `user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
-- (REVISIÓN 2) Semilla estándar: SOLO entra si la tabla es nueva o está vacía;
-- si ya tenía premios, no se toca nada (no duplica).
SET @loot_cuenta_uni4 := 0;
SET @sql := IF(@loot_pre_uni4 = 1, 'SET @loot_cuenta_uni4 := (SELECT COUNT(*) FROM `uni4_container_loot`)', 'SET @loot_cuenta_uni4 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_pre_uni4 = 0 OR @loot_cuenta_uni4 = 0, 'INSERT INTO `uni4_container_loot` (`loot_id`, `loot_name`, `loot_icon`, `loot_rarity`, `loot_chance`, `loot_type`, `loot_value_min`, `loot_value_max`, `loot_extra_id`) VALUES (1, ''Metal'', ''M'', ''common'', 23.30, ''metal'', 1000, 5000, 0), (2, ''Cristal'', ''C'', ''common'', 18.64, ''crystal'', 500, 2500, 0), (3, ''Deuterio'', ''D'', ''common'', 9.32, ''deuterium'', 200, 1000, 0), (4, ''Metal'', ''M'', ''rare'', 7.46, ''metal'', 5000, 20000, 0), (5, ''Cristal'', ''C'', ''rare'', 6.52, ''crystal'', 2500, 10000, 0), (6, ''Deuterio'', ''D'', ''rare'', 4.66, ''deuterium'', 1000, 4000, 0), (7, ''Cazador Ligero'', ''S'', ''rare'', 2.80, ''ship'', 1, 1, 204), (8, ''Lanzamisiles'', ''S'', ''rare'', 1.86, ''defense'', 1, 1, 401), (9, ''Materia Oscura'', ''DM'', ''epic'', 4.66, ''darkmatter'', 100, 500, 0), (10, ''Crucero'', ''S'', ''epic'', 2.80, ''ship'', 1, 1, 206), (11, ''Canon Gauss'', ''S'', ''epic'', 1.86, ''defense'', 1, 1, 404), (12, ''Metal'', ''M'', ''epic'', 2.80, ''metal'', 20000, 100000, 0), (13, ''Cristal'', ''C'', ''epic'', 1.86, ''crystal'', 10000, 50000, 0), (14, ''Nave de Batalla'', ''S'', ''mythic'', 1.40, ''ship'', 1, 1, 207), (15, ''Materia Oscura'', ''DM'', ''mythic'', 1.40, ''darkmatter'', 1000, 5000, 0), (16, ''Metal'', ''M'', ''mythic'', 0.93, ''metal'', 100000, 500000, 0), (17, ''Cristal'', ''C'', ''mythic'', 0.47, ''crystal'', 50000, 250000, 0), (18, ''Deuterio'', ''D'', ''mythic'', 0.28, ''deuterium'', 20000, 100000, 0), (40, ''Recursos de Expedición'', ''EXP'', ''common'', 0.11, ''booster'', 1, 1, 13), (41, ''Extracción de MO'', ''MO'', ''common'', 0.11, ''booster'', 1, 1, 9), (42, ''Producción de Recursos'', ''PRO'', ''common'', 0.11, ''booster'', 1, 1, 10), (43, ''Poder de Espionaje'', ''SPY'', ''common'', 0.11, ''booster'', 1, 1, 11), (44, ''Producción de Energía'', ''ENE'', ''common'', 0.11, ''booster'', 1, 1, 12), (45, ''Recursos de Expedición'', ''EXP'', ''rare'', 0.30, ''booster'', 1, 1, 13), (46, ''Extracción de MO'', ''MO'', ''rare'', 0.30, ''booster'', 1, 1, 9), (47, ''Producción de Recursos'', ''PRO'', ''rare'', 0.30, ''booster'', 1, 1, 10), (48, ''Poder de Espionaje'', ''SPY'', ''rare'', 0.30, ''booster'', 1, 1, 11), (49, ''Producción de Energía'', ''ENE'', ''rare'', 0.30, ''booster'', 1, 1, 12), (50, ''Recursos de Expedición'', ''EXP'', ''epic'', 0.45, ''booster'', 1, 1, 13), (51, ''Extracción de MO'', ''MO'', ''epic'', 0.45, ''booster'', 1, 1, 9), (52, ''Producción de Recursos'', ''PRO'', ''epic'', 0.45, ''booster'', 1, 1, 10), (53, ''Poder de Espionaje'', ''SPY'', ''epic'', 0.45, ''booster'', 1, 1, 11), (54, ''Producción de Energía'', ''ENE'', ''epic'', 0.45, ''booster'', 1, 1, 12), (55, ''Recursos de Expedición'', ''EXP'', ''mythic'', 0.50, ''booster'', 1, 1, 13), (56, ''Extracción de MO'', ''MO'', ''mythic'', 0.50, ''booster'', 1, 1, 9), (57, ''Producción de Recursos'', ''PRO'', ''mythic'', 0.50, ''booster'', 1, 1, 10), (58, ''Poder de Espionaje'', ''SPY'', ''mythic'', 0.50, ''booster'', 1, 1, 11), (59, ''Producción de Energía'', ''ENE'', ''mythic'', 0.50, ''booster'', 1, 1, 12)', 'SELECT "uni4: container_loot ya tenia premios (semilla omitida)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Ya tiene premios de Norio? Comprobado con SQL dinámico para NO
-- fallar (#1146) en universos sin tabla: MySQL resuelve TODAS las tablas de una
-- sentencia aunque el IF() no se cumpla, por eso la consulta directa rompía.
SET @norium_uni4 := 0;
SET @sql := IF(@loot_pre_uni4 = 1, 'SET @norium_uni4 := (SELECT COUNT(*) FROM `uni4_container_loot` WHERE loot_type = ''norium'')', 'SET @norium_uni4 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @loot_uni4 := IF(@norium_uni4 = 0, 1, 0); -- 1 = primera vez: aplicar rebalance+altas
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 1.00) WHERE loot_type = ''metal'' AND loot_rarity = ''common''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.50) WHERE loot_type = ''crystal'' AND loot_rarity = ''common''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''deuterium'' AND loot_rarity = ''common''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''metal'' AND loot_rarity = ''rare''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''crystal'' AND loot_rarity = ''rare''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''deuterium'' AND loot_rarity = ''rare''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''metal'' AND loot_rarity = ''epic''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''crystal'' AND loot_rarity = ''epic''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''metal'' AND loot_rarity = ''mythic''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'UPDATE `uni4_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''crystal'' AND loot_rarity = ''mythic''', 'SELECT "uni4: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni4 = 1, 'INSERT INTO `uni4_container_loot` (loot_name, loot_icon, loot_rarity, loot_chance, loot_type, loot_value_min, loot_value_max, loot_extra_id) VALUES (''Norium'', ''NOR'', ''common'', 0.8, ''norium'', 500, 2500, 0), (''Germanium'', ''GER'', ''common'', 0.8, ''germanium'', 300, 1500, 0), (''Norium'', ''NOR'', ''rare'', 0.5, ''norium'', 2500, 10000, 0), (''Germanium'', ''GER'', ''rare'', 0.5, ''germanium'', 1500, 6000, 0), (''Norium'', ''NOR'', ''epic'', 0.3, ''norium'', 10000, 50000, 0), (''Germanium'', ''GER'', ''epic'', 0.3, ''germanium'', 6000, 30000, 0), (''Norium'', ''NOR'', ''mythic'', 0.15, ''norium'', 50000, 250000, 0), (''Germanium'', ''GER'', ''mythic'', 0.15, ''germanium'', 30000, 150000, 0)', 'SELECT "uni4: premios norio/germanio ya insertados (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config') > 0, 'UPDATE `uni4_config` SET `VERSION` = ''2.4.14''', 'SELECT "uni4: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI5
-- ╚════════════════════════════════════════════════════════════╝
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank' AND COLUMN_NAME='norium'), 'ALTER TABLE `uni5_alliance_bank` ADD COLUMN `norium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `darkmatter`', 'SELECT "uni5: norium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank' AND COLUMN_NAME='germanium'), 'ALTER TABLE `uni5_alliance_bank` ADD COLUMN `germanium` BIGINT(20) NOT NULL DEFAULT 0 AFTER `norium`', 'SELECT "uni5: germanium ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank') > 0 AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank' AND COLUMN_NAME='untx20'), 'ALTER TABLE `uni5_alliance_bank` ADD COLUMN `untx20` BIGINT(20) NOT NULL DEFAULT 0 AFTER `ntx20`', 'SELECT "uni5: untx20 ya existe (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank_log') > 0, 'ALTER TABLE `uni5_alliance_bank_log` MODIFY COLUMN `recurso` ENUM(''metal'',''crystal'',''deuterium'',''darkmatter'',''ntx20'',''untx20'',''norium'',''germanium'',''none'') NOT NULL DEFAULT ''none''', 'SELECT "uni5: log del banco sin tabla (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Existía la tabla de contenedores antes de este script?
SET @loot_pre_uni5 := (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_container_loot');
-- (REVISIÓN 2) Si faltaba, se crea con el mismo esquema del instalador (v3.4);
-- si ya existía, CREATE TABLE IF NOT EXISTS no hace nada.
CREATE TABLE IF NOT EXISTS `uni5_container_loot` (
  `loot_id` int(11) NOT NULL AUTO_INCREMENT,
  `loot_name` varchar(50) NOT NULL,
  `loot_icon` varchar(10) NOT NULL,
  `loot_rarity` varchar(20) NOT NULL,
  `loot_chance` decimal(5,2) NOT NULL,
  `loot_type` varchar(20) NOT NULL,
  `loot_value_min` int(11) NOT NULL DEFAULT 0,
  `loot_value_max` int(11) NOT NULL DEFAULT 0,
  `loot_extra_id` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`loot_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
CREATE TABLE IF NOT EXISTS `uni5_container_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `loot_id` int(11) NOT NULL,
  `loot_value` int(11) NOT NULL DEFAULT 0,
  `opened_at` int(11) NOT NULL,
  PRIMARY KEY (`history_id`),
  KEY `user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8;
-- (REVISIÓN 2) Semilla estándar: SOLO entra si la tabla es nueva o está vacía;
-- si ya tenía premios, no se toca nada (no duplica).
SET @loot_cuenta_uni5 := 0;
SET @sql := IF(@loot_pre_uni5 = 1, 'SET @loot_cuenta_uni5 := (SELECT COUNT(*) FROM `uni5_container_loot`)', 'SET @loot_cuenta_uni5 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_pre_uni5 = 0 OR @loot_cuenta_uni5 = 0, 'INSERT INTO `uni5_container_loot` (`loot_id`, `loot_name`, `loot_icon`, `loot_rarity`, `loot_chance`, `loot_type`, `loot_value_min`, `loot_value_max`, `loot_extra_id`) VALUES (1, ''Metal'', ''M'', ''common'', 23.30, ''metal'', 1000, 5000, 0), (2, ''Cristal'', ''C'', ''common'', 18.64, ''crystal'', 500, 2500, 0), (3, ''Deuterio'', ''D'', ''common'', 9.32, ''deuterium'', 200, 1000, 0), (4, ''Metal'', ''M'', ''rare'', 7.46, ''metal'', 5000, 20000, 0), (5, ''Cristal'', ''C'', ''rare'', 6.52, ''crystal'', 2500, 10000, 0), (6, ''Deuterio'', ''D'', ''rare'', 4.66, ''deuterium'', 1000, 4000, 0), (7, ''Cazador Ligero'', ''S'', ''rare'', 2.80, ''ship'', 1, 1, 204), (8, ''Lanzamisiles'', ''S'', ''rare'', 1.86, ''defense'', 1, 1, 401), (9, ''Materia Oscura'', ''DM'', ''epic'', 4.66, ''darkmatter'', 100, 500, 0), (10, ''Crucero'', ''S'', ''epic'', 2.80, ''ship'', 1, 1, 206), (11, ''Canon Gauss'', ''S'', ''epic'', 1.86, ''defense'', 1, 1, 404), (12, ''Metal'', ''M'', ''epic'', 2.80, ''metal'', 20000, 100000, 0), (13, ''Cristal'', ''C'', ''epic'', 1.86, ''crystal'', 10000, 50000, 0), (14, ''Nave de Batalla'', ''S'', ''mythic'', 1.40, ''ship'', 1, 1, 207), (15, ''Materia Oscura'', ''DM'', ''mythic'', 1.40, ''darkmatter'', 1000, 5000, 0), (16, ''Metal'', ''M'', ''mythic'', 0.93, ''metal'', 100000, 500000, 0), (17, ''Cristal'', ''C'', ''mythic'', 0.47, ''crystal'', 50000, 250000, 0), (18, ''Deuterio'', ''D'', ''mythic'', 0.28, ''deuterium'', 20000, 100000, 0), (40, ''Recursos de Expedición'', ''EXP'', ''common'', 0.11, ''booster'', 1, 1, 13), (41, ''Extracción de MO'', ''MO'', ''common'', 0.11, ''booster'', 1, 1, 9), (42, ''Producción de Recursos'', ''PRO'', ''common'', 0.11, ''booster'', 1, 1, 10), (43, ''Poder de Espionaje'', ''SPY'', ''common'', 0.11, ''booster'', 1, 1, 11), (44, ''Producción de Energía'', ''ENE'', ''common'', 0.11, ''booster'', 1, 1, 12), (45, ''Recursos de Expedición'', ''EXP'', ''rare'', 0.30, ''booster'', 1, 1, 13), (46, ''Extracción de MO'', ''MO'', ''rare'', 0.30, ''booster'', 1, 1, 9), (47, ''Producción de Recursos'', ''PRO'', ''rare'', 0.30, ''booster'', 1, 1, 10), (48, ''Poder de Espionaje'', ''SPY'', ''rare'', 0.30, ''booster'', 1, 1, 11), (49, ''Producción de Energía'', ''ENE'', ''rare'', 0.30, ''booster'', 1, 1, 12), (50, ''Recursos de Expedición'', ''EXP'', ''epic'', 0.45, ''booster'', 1, 1, 13), (51, ''Extracción de MO'', ''MO'', ''epic'', 0.45, ''booster'', 1, 1, 9), (52, ''Producción de Recursos'', ''PRO'', ''epic'', 0.45, ''booster'', 1, 1, 10), (53, ''Poder de Espionaje'', ''SPY'', ''epic'', 0.45, ''booster'', 1, 1, 11), (54, ''Producción de Energía'', ''ENE'', ''epic'', 0.45, ''booster'', 1, 1, 12), (55, ''Recursos de Expedición'', ''EXP'', ''mythic'', 0.50, ''booster'', 1, 1, 13), (56, ''Extracción de MO'', ''MO'', ''mythic'', 0.50, ''booster'', 1, 1, 9), (57, ''Producción de Recursos'', ''PRO'', ''mythic'', 0.50, ''booster'', 1, 1, 10), (58, ''Poder de Espionaje'', ''SPY'', ''mythic'', 0.50, ''booster'', 1, 1, 11), (59, ''Producción de Energía'', ''ENE'', ''mythic'', 0.50, ''booster'', 1, 1, 12)', 'SELECT "uni5: container_loot ya tenia premios (semilla omitida)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- (REVISIÓN 2) ¿Ya tiene premios de Norio? Comprobado con SQL dinámico para NO
-- fallar (#1146) en universos sin tabla: MySQL resuelve TODAS las tablas de una
-- sentencia aunque el IF() no se cumpla, por eso la consulta directa rompía.
SET @norium_uni5 := 0;
SET @sql := IF(@loot_pre_uni5 = 1, 'SET @norium_uni5 := (SELECT COUNT(*) FROM `uni5_container_loot` WHERE loot_type = ''norium'')', 'SET @norium_uni5 := 0');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @loot_uni5 := IF(@norium_uni5 = 0, 1, 0); -- 1 = primera vez: aplicar rebalance+altas
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 1.00) WHERE loot_type = ''metal'' AND loot_rarity = ''common''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.50) WHERE loot_type = ''crystal'' AND loot_rarity = ''common''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''deuterium'' AND loot_rarity = ''common''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.40) WHERE loot_type = ''metal'' AND loot_rarity = ''rare''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''crystal'' AND loot_rarity = ''rare''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.30) WHERE loot_type = ''deuterium'' AND loot_rarity = ''rare''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''metal'' AND loot_rarity = ''epic''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.20) WHERE loot_type = ''crystal'' AND loot_rarity = ''epic''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''metal'' AND loot_rarity = ''mythic''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'UPDATE `uni5_container_loot` SET loot_chance = GREATEST(0.05, loot_chance - 0.10) WHERE loot_type = ''crystal'' AND loot_rarity = ''mythic''', 'SELECT "uni5: rebalance omitido"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF(@loot_uni5 = 1, 'INSERT INTO `uni5_container_loot` (loot_name, loot_icon, loot_rarity, loot_chance, loot_type, loot_value_min, loot_value_max, loot_extra_id) VALUES (''Norium'', ''NOR'', ''common'', 0.8, ''norium'', 500, 2500, 0), (''Germanium'', ''GER'', ''common'', 0.8, ''germanium'', 300, 1500, 0), (''Norium'', ''NOR'', ''rare'', 0.5, ''norium'', 2500, 10000, 0), (''Germanium'', ''GER'', ''rare'', 0.5, ''germanium'', 1500, 6000, 0), (''Norium'', ''NOR'', ''epic'', 0.3, ''norium'', 10000, 50000, 0), (''Germanium'', ''GER'', ''epic'', 0.3, ''germanium'', 6000, 30000, 0), (''Norium'', ''NOR'', ''mythic'', 0.15, ''norium'', 50000, 250000, 0), (''Germanium'', ''GER'', ''mythic'', 0.15, ''germanium'', 30000, 150000, 0)', 'SELECT "uni5: premios norio/germanio ya insertados (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config') > 0, 'UPDATE `uni5_config` SET `VERSION` = ''2.4.14''', 'SELECT "uni5: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- VERIFICACIÓN FINAL (mira la salida de abajo)
-- ============================================================

-- uni1: columnas del banco
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_alliance_bank') > 0, 'SELECT ''uni1'' AS uni, `norium`, `germanium`, `untx20` FROM `uni1_alliance_bank` LIMIT 1', 'SELECT ''uni1: sin tabla alliance_bank'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni1: premios nuevos de contenedores
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_container_loot') > 0, 'SELECT ''uni1'' AS uni, loot_name, loot_rarity, loot_chance, loot_type FROM `uni1_container_loot` WHERE loot_type IN (''norium'',''germanium'') ORDER BY loot_chance DESC', 'SELECT ''uni1: sin tabla container_loot'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni1: VERSION
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config') > 0, 'SELECT ''uni1'' AS uni, VERSION FROM `uni1_config`', 'SELECT ''uni1: sin tabla config'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- uni2: columnas del banco
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_alliance_bank') > 0, 'SELECT ''uni2'' AS uni, `norium`, `germanium`, `untx20` FROM `uni2_alliance_bank` LIMIT 1', 'SELECT ''uni2: sin tabla alliance_bank'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni2: premios nuevos de contenedores
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_container_loot') > 0, 'SELECT ''uni2'' AS uni, loot_name, loot_rarity, loot_chance, loot_type FROM `uni2_container_loot` WHERE loot_type IN (''norium'',''germanium'') ORDER BY loot_chance DESC', 'SELECT ''uni2: sin tabla container_loot'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni2: VERSION
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config') > 0, 'SELECT ''uni2'' AS uni, VERSION FROM `uni2_config`', 'SELECT ''uni2: sin tabla config'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- uni3: columnas del banco
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_alliance_bank') > 0, 'SELECT ''uni3'' AS uni, `norium`, `germanium`, `untx20` FROM `uni3_alliance_bank` LIMIT 1', 'SELECT ''uni3: sin tabla alliance_bank'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni3: premios nuevos de contenedores
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_container_loot') > 0, 'SELECT ''uni3'' AS uni, loot_name, loot_rarity, loot_chance, loot_type FROM `uni3_container_loot` WHERE loot_type IN (''norium'',''germanium'') ORDER BY loot_chance DESC', 'SELECT ''uni3: sin tabla container_loot'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni3: VERSION
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config') > 0, 'SELECT ''uni3'' AS uni, VERSION FROM `uni3_config`', 'SELECT ''uni3: sin tabla config'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- uni4: columnas del banco
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_alliance_bank') > 0, 'SELECT ''uni4'' AS uni, `norium`, `germanium`, `untx20` FROM `uni4_alliance_bank` LIMIT 1', 'SELECT ''uni4: sin tabla alliance_bank'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni4: premios nuevos de contenedores
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_container_loot') > 0, 'SELECT ''uni4'' AS uni, loot_name, loot_rarity, loot_chance, loot_type FROM `uni4_container_loot` WHERE loot_type IN (''norium'',''germanium'') ORDER BY loot_chance DESC', 'SELECT ''uni4: sin tabla container_loot'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni4: VERSION
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config') > 0, 'SELECT ''uni4'' AS uni, VERSION FROM `uni4_config`', 'SELECT ''uni4: sin tabla config'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- uni5: columnas del banco
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_alliance_bank') > 0, 'SELECT ''uni5'' AS uni, `norium`, `germanium`, `untx20` FROM `uni5_alliance_bank` LIMIT 1', 'SELECT ''uni5: sin tabla alliance_bank'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni5: premios nuevos de contenedores
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_container_loot') > 0, 'SELECT ''uni5'' AS uni, loot_name, loot_rarity, loot_chance, loot_type FROM `uni5_container_loot` WHERE loot_type IN (''norium'',''germanium'') ORDER BY loot_chance DESC', 'SELECT ''uni5: sin tabla container_loot'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
-- uni5: VERSION
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config') > 0, 'SELECT ''uni5'' AS uni, VERSION FROM `uni5_config`', 'SELECT ''uni5: sin tabla config'' AS aviso');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
