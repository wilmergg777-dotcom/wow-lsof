-- ============================================================
-- AstroIO — migration_18.sql (v2.4.13 — NAVIDAD + TRANSPORTE RECURSOS NUEVOS)
-- ============================================================
-- QUE HACE:
--   * Solo actualiza la VERSION de cada universo a 2.4.13.
--
--   Esta version NO necesita columnas nuevas:
--     * El transporte de norio/germanio usa las columnas
--       fleet_resource_norium / fleet_resource_germanium que ya
--       creo migration_17.sql (v2.4.12). Si todavia no la ejecutaste,
--       ejecuta TAMBIEN la migration_17.sql.
--     * El minijuego de Navidad usa las tablas gamedu/gamedu_tokens
--       y las columnas norium/germanium de planets que ya existian.
--
-- TODOS LOS UNIVERSOS: detecta uni1..uni5 (information_schema) y
-- salta los que no existan. IDEMPOTENTE: puedes ejecutarlo varias
-- veces sin dano.
--
-- COMO EJECUTAR: phpMyAdmin -> base de datos del juego -> pestana
-- SQL -> pegar este archivo COMPLETO -> Continuar.
-- ============================================================

-- ============================================================
-- UNI1
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni1_config` SET `VERSION` = ''2.4.13''', 'SELECT "uni1: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI2
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni2_config` SET `VERSION` = ''2.4.13''', 'SELECT "uni2: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI3
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni3_config` SET `VERSION` = ''2.4.13''', 'SELECT "uni3: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI4
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni4_config` SET `VERSION` = ''2.4.13''', 'SELECT "uni4: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- UNI5
-- ============================================================
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config') > 0 AND EXISTS (SELECT 1 FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config' AND COLUMN_NAME='VERSION'), 'UPDATE `uni5_config` SET `VERSION` = ''2.4.13''', 'SELECT "uni5: sin tabla config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- ============================================================
-- FIN migration_18 (v2.4.13)
-- ============================================================
