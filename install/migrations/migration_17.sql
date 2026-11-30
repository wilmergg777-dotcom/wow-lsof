-- ============================================================
-- AstroIO — migration_17.sql (v2.4.12 — RECURSOS NUEVOS EN FLOTAS)
-- ============================================================
-- QUE HACE:
--   Anade 2 columnas a las tablas de flotas de TODOS los universos
--   (uni1..uni5):
--     * fleets.fleet_resource_norium    (recursos nuevos que viajan
--                                        dentro de la flota)
--     * fleets.fleet_resource_germanium
--     * log_fleets.fleet_resource_norium
--     * log_fleets.fleet_resource_germanium
--
--   Con estas columnas ya funcionan:
--     * Transporte de norio/germanio en Herramientas de Flota
--       (reunir recursos y distribuir recursos).
--     * Saqueo de norio/germanio en los ataques (y su vuelta al
--       planeta origen con la flota).
--     * El informe de batalla y el simulador muestran el botin de
--       norio/germanio.
--
-- REQUISITO: la expansion Norium/Germanium (columnas norium/
-- germanium de la tabla planets) ya debe estar instalada. Si un
-- universo no tiene la expansion, las columnas de flota igual se
-- crean pero el codigo las deja a 0 (no rompe nada).
--
-- TODOS LOS UNIVERSOS: detecta uni1..uni5 (information_schema) y
-- salta los que no existan. IDEMPOTENTE: puedes ejecutarlo varias
-- veces sin dano.
--
-- COMO EJECUTAR: phpMyAdmin -> base de datos del juego -> pestana
-- SQL -> pegar este archivo COMPLETO -> Continuar.
-- DESPUES: vaciar la carpeta cache/ del juego y recargar.
-- ============================================================

-- -----------------------------------------------------------
-- 0) ¿Que universos tengo? (solo informativo)
-- -----------------------------------------------------------
SELECT DISTINCT REPLACE(TABLE_NAME, '_planets', '') AS universos_de_tu_bd
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME LIKE 'uni%\_planets'
ORDER BY universos_de_tu_bd;

-- ============================================================
-- UNI1
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni1_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni1.fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni1_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni1.fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_log_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni1_log_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni1.log_fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_log_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni1_log_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni1.log_fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni1_config` SET `VERSION` = ''2.4.12''', 'SELECT "uni1: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI2
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni2_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni2.fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni2_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni2.fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_log_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni2_log_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni2.log_fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_log_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni2_log_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni2.log_fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni2_config` SET `VERSION` = ''2.4.12''', 'SELECT "uni2: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI3
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni3_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni3.fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni3_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni3.fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_log_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni3_log_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni3.log_fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_log_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni3_log_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni3.log_fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni3_config` SET `VERSION` = ''2.4.12''', 'SELECT "uni3: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI4
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni4_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni4.fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni4_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni4.fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_log_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni4_log_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni4.log_fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_log_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni4_log_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni4.log_fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni4_config` SET `VERSION` = ''2.4.12''', 'SELECT "uni4: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI5
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni5_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni5.fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni5_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni5.fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_log_fleets' AND COLUMN_NAME='fleet_resource_norium') = 0, 'ALTER TABLE `uni5_log_fleets` ADD COLUMN `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_deuterium`', 'SELECT "uni5.log_fleets.fleet_resource_norium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_log_fleets') > 0 AND (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_log_fleets' AND COLUMN_NAME='fleet_resource_germanium') = 0, 'ALTER TABLE `uni5_log_fleets` ADD COLUMN `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT ''0'' AFTER `fleet_resource_norium`', 'SELECT "uni5.log_fleets.fleet_resource_germanium: ya existe o tabla no esta (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni5_config` SET `VERSION` = ''2.4.12''', 'SELECT "uni5: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- VERIFICACION FINAL (condicional: no explota si falta algo)
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_fleets' AND COLUMN_NAME='fleet_resource_norium') > 0,
  'SELECT "uni1.fleets: OK" AS resultado',
  'SELECT "uni1.fleets: columnas NO creadas (universo no existe o fallo previo)" AS resultado');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- FIN migration_17 (v2.4.12)
-- ============================================================
