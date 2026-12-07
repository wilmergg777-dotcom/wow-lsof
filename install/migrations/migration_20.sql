-- ============================================================
-- AstroIO — migration_20.sql (v2.4.31 — MINIJUEGO + TALADRADOR +
--           CAÑÓN PLASMA PESADO + COMERCIANTE + MISIONES)
-- ============================================================
-- QUÉ HACE (solo esto, nada más):
--   1) MINIJUEGO MEMORIA NAVIDEÑA:
--      - gamedu_config.navidad_duration = '35' (antes 60 segundos).
--   2) TALADRADOR DE NORIO (nave 234) — misma mecánica que el
--      Satélite Solar (212):
--      - vars_rapidfire: TODAS las naves le hacen el mismo fuego
--        rápido que al 212 (x5 la flota normal, x6 223/224,
--        x1250 EDM/Luna Negra/Avatar/Titán x2500...). En combate
--        el Taladrador cae como caen los satélites: primero.
--      - El límite de 4 por planeta y el "no vuela" son en CÓDIGO
--        (no necesitan SQL).
--   3) CAÑÓN DE PLASMA PESADO (defensa 416) — desbloqueo por
--      EXPEDICIÓN + Tecnología de Plasma 12:
--      - users.heavy_plasma_unlocked (TINYINT 1, DEFAULT 0):
--        1 = planos recuperados en expedición (2% por expedición,
--        único por jugador; lo implementa MissionCaseExpedition).
--      - vars_requriements: (416, 122, 12) = Tecnología de Plasma
--        nivel 12 como requisito de construcción.
--   4) VERSION = '2.4.31' en uniN_config.
--
-- NO TOCA: misiones existentes, flotas, planetas, otros vars.
-- El comerciante y los contenedores son 100% código (sin SQL).
--
-- TODOS LOS UNIVERSOS: aplica a uni1..uni5 si existen. 100%
-- idempotente (puedes ejecutarlo dos veces sin error).
-- Sin procedures ni DELIMITER.
--
-- CÓMO EJECUTAR: phpMyAdmin -> base de datos del juego -> pestaña SQL
-- -> pega TODO este archivo -> Continuar.
-- ============================================================


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI1                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

-- 1) Minijuego Memoria Navideña: 60s -> 35s
SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_gamedu_config') > 0, 'UPDATE `uni1_gamedu_config` SET `config_value` = ''35'' WHERE `config_key` = ''navidad_duration'' AND `config_value` <> ''35''', 'SELECT "uni1: sin gamedu_config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- 2) Columna de desbloqueo del Cañón de Plasma Pesado (416)
SET @sql := IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_users' AND COLUMN_NAME='heavy_plasma_unlocked') = 0, 'ALTER TABLE `uni1_users` ADD COLUMN `heavy_plasma_unlocked` TINYINT(1) NOT NULL DEFAULT 0', 'SELECT "uni1: heavy_plasma_unlocked ya existe"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

-- 3) Requisito: Tecnología de Plasma (122) nivel 12 para el 416
INSERT INTO `uni1_vars_requriements` (`elementID`, `requireID`, `requireLevel`)
SELECT 416, 122, 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni1_vars_requriements` x WHERE x.elementID = 416 AND x.requireID = 122);

-- 4) Fuego rápido contra el Taladrador de Norio (234): MISMO set
--    que contra el Satélite Solar (212). En combate cae primero,
--    igual que caen los satélites.
INSERT INTO `uni1_vars_rapidfire` (`elementID`, `rapidfireID`, `shoots`)
SELECT t.a, t.b, t.c FROM (
  SELECT 202 a, 234 b, 5 c UNION ALL
  SELECT 203, 234, 5 UNION ALL
  SELECT 204, 234, 5 UNION ALL
  SELECT 205, 234, 5 UNION ALL
  SELECT 206, 234, 5 UNION ALL
  SELECT 207, 234, 5 UNION ALL
  SELECT 208, 234, 5 UNION ALL
  SELECT 209, 234, 5 UNION ALL
  SELECT 211, 234, 5 UNION ALL
  SELECT 213, 234, 5 UNION ALL
  SELECT 214, 234, 1250 UNION ALL
  SELECT 215, 234, 5 UNION ALL
  SELECT 216, 234, 1250 UNION ALL
  SELECT 217, 234, 5 UNION ALL
  SELECT 218, 234, 1250 UNION ALL
  SELECT 219, 234, 5 UNION ALL
  SELECT 220, 234, 5 UNION ALL
  SELECT 221, 234, 2500 UNION ALL
  SELECT 222, 234, 1250 UNION ALL
  SELECT 223, 234, 6 UNION ALL
  SELECT 224, 234, 6
) t
WHERE NOT EXISTS (SELECT 1 FROM `uni1_vars_rapidfire` x WHERE x.elementID = t.a AND x.rapidfireID = t.b);

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni1_config') > 0, 'UPDATE `uni1_config` SET `VERSION` = ''2.4.31''', 'SELECT "uni1: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI2                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_gamedu_config') > 0, 'UPDATE `uni2_gamedu_config` SET `config_value` = ''35'' WHERE `config_key` = ''navidad_duration'' AND `config_value` <> ''35''', 'SELECT "uni2: sin gamedu_config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

SET @sql := IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_users' AND COLUMN_NAME='heavy_plasma_unlocked') = 0, 'ALTER TABLE `uni2_users` ADD COLUMN `heavy_plasma_unlocked` TINYINT(1) NOT NULL DEFAULT 0', 'SELECT "uni2: heavy_plasma_unlocked ya existe"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

INSERT INTO `uni2_vars_requriements` (`elementID`, `requireID`, `requireLevel`)
SELECT 416, 122, 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni2_vars_requriements` x WHERE x.elementID = 416 AND x.requireID = 122);

INSERT INTO `uni2_vars_rapidfire` (`elementID`, `rapidfireID`, `shoots`)
SELECT t.a, t.b, t.c FROM (
  SELECT 202 a, 234 b, 5 c UNION ALL
  SELECT 203, 234, 5 UNION ALL
  SELECT 204, 234, 5 UNION ALL
  SELECT 205, 234, 5 UNION ALL
  SELECT 206, 234, 5 UNION ALL
  SELECT 207, 234, 5 UNION ALL
  SELECT 208, 234, 5 UNION ALL
  SELECT 209, 234, 5 UNION ALL
  SELECT 211, 234, 5 UNION ALL
  SELECT 213, 234, 5 UNION ALL
  SELECT 214, 234, 1250 UNION ALL
  SELECT 215, 234, 5 UNION ALL
  SELECT 216, 234, 1250 UNION ALL
  SELECT 217, 234, 5 UNION ALL
  SELECT 218, 234, 1250 UNION ALL
  SELECT 219, 234, 5 UNION ALL
  SELECT 220, 234, 5 UNION ALL
  SELECT 221, 234, 2500 UNION ALL
  SELECT 222, 234, 1250 UNION ALL
  SELECT 223, 234, 6 UNION ALL
  SELECT 224, 234, 6
) t
WHERE NOT EXISTS (SELECT 1 FROM `uni2_vars_rapidfire` x WHERE x.elementID = t.a AND x.rapidfireID = t.b);

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni2_config') > 0, 'UPDATE `uni2_config` SET `VERSION` = ''2.4.31''', 'SELECT "uni2: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI3                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_gamedu_config') > 0, 'UPDATE `uni3_gamedu_config` SET `config_value` = ''35'' WHERE `config_key` = ''navidad_duration'' AND `config_value` <> ''35''', 'SELECT "uni3: sin gamedu_config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

SET @sql := IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_users' AND COLUMN_NAME='heavy_plasma_unlocked') = 0, 'ALTER TABLE `uni3_users` ADD COLUMN `heavy_plasma_unlocked` TINYINT(1) NOT NULL DEFAULT 0', 'SELECT "uni3: heavy_plasma_unlocked ya existe"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

INSERT INTO `uni3_vars_requriements` (`elementID`, `requireID`, `requireLevel`)
SELECT 416, 122, 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni3_vars_requriements` x WHERE x.elementID = 416 AND x.requireID = 122);

INSERT INTO `uni3_vars_rapidfire` (`elementID`, `rapidfireID`, `shoots`)
SELECT t.a, t.b, t.c FROM (
  SELECT 202 a, 234 b, 5 c UNION ALL
  SELECT 203, 234, 5 UNION ALL
  SELECT 204, 234, 5 UNION ALL
  SELECT 205, 234, 5 UNION ALL
  SELECT 206, 234, 5 UNION ALL
  SELECT 207, 234, 5 UNION ALL
  SELECT 208, 234, 5 UNION ALL
  SELECT 209, 234, 5 UNION ALL
  SELECT 211, 234, 5 UNION ALL
  SELECT 213, 234, 5 UNION ALL
  SELECT 214, 234, 1250 UNION ALL
  SELECT 215, 234, 5 UNION ALL
  SELECT 216, 234, 1250 UNION ALL
  SELECT 217, 234, 5 UNION ALL
  SELECT 218, 234, 1250 UNION ALL
  SELECT 219, 234, 5 UNION ALL
  SELECT 220, 234, 5 UNION ALL
  SELECT 221, 234, 2500 UNION ALL
  SELECT 222, 234, 1250 UNION ALL
  SELECT 223, 234, 6 UNION ALL
  SELECT 224, 234, 6
) t
WHERE NOT EXISTS (SELECT 1 FROM `uni3_vars_rapidfire` x WHERE x.elementID = t.a AND x.rapidfireID = t.b);

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni3_config') > 0, 'UPDATE `uni3_config` SET `VERSION` = ''2.4.31''', 'SELECT "uni3: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI4                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_gamedu_config') > 0, 'UPDATE `uni4_gamedu_config` SET `config_value` = ''35'' WHERE `config_key` = ''navidad_duration'' AND `config_value` <> ''35''', 'SELECT "uni4: sin gamedu_config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

SET @sql := IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_users' AND COLUMN_NAME='heavy_plasma_unlocked') = 0, 'ALTER TABLE `uni4_users` ADD COLUMN `heavy_plasma_unlocked` TINYINT(1) NOT NULL DEFAULT 0', 'SELECT "uni4: heavy_plasma_unlocked ya existe"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

INSERT INTO `uni4_vars_requriements` (`elementID`, `requireID`, `requireLevel`)
SELECT 416, 122, 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni4_vars_requriements` x WHERE x.elementID = 416 AND x.requireID = 122);

INSERT INTO `uni4_vars_rapidfire` (`elementID`, `rapidfireID`, `shoots`)
SELECT t.a, t.b, t.c FROM (
  SELECT 202 a, 234 b, 5 c UNION ALL
  SELECT 203, 234, 5 UNION ALL
  SELECT 204, 234, 5 UNION ALL
  SELECT 205, 234, 5 UNION ALL
  SELECT 206, 234, 5 UNION ALL
  SELECT 207, 234, 5 UNION ALL
  SELECT 208, 234, 5 UNION ALL
  SELECT 209, 234, 5 UNION ALL
  SELECT 211, 234, 5 UNION ALL
  SELECT 213, 234, 5 UNION ALL
  SELECT 214, 234, 1250 UNION ALL
  SELECT 215, 234, 5 UNION ALL
  SELECT 216, 234, 1250 UNION ALL
  SELECT 217, 234, 5 UNION ALL
  SELECT 218, 234, 1250 UNION ALL
  SELECT 219, 234, 5 UNION ALL
  SELECT 220, 234, 5 UNION ALL
  SELECT 221, 234, 2500 UNION ALL
  SELECT 222, 234, 1250 UNION ALL
  SELECT 223, 234, 6 UNION ALL
  SELECT 224, 234, 6
) t
WHERE NOT EXISTS (SELECT 1 FROM `uni4_vars_rapidfire` x WHERE x.elementID = t.a AND x.rapidfireID = t.b);

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni4_config') > 0, 'UPDATE `uni4_config` SET `VERSION` = ''2.4.31''', 'SELECT "uni4: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI5                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_gamedu_config') > 0, 'UPDATE `uni5_gamedu_config` SET `config_value` = ''35'' WHERE `config_key` = ''navidad_duration'' AND `config_value` <> ''35''', 'SELECT "uni5: sin gamedu_config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

SET @sql := IF((SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_users' AND COLUMN_NAME='heavy_plasma_unlocked') = 0, 'ALTER TABLE `uni5_users` ADD COLUMN `heavy_plasma_unlocked` TINYINT(1) NOT NULL DEFAULT 0', 'SELECT "uni5: heavy_plasma_unlocked ya existe"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;

INSERT INTO `uni5_vars_requriements` (`elementID`, `requireID`, `requireLevel`)
SELECT 416, 122, 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni5_vars_requriements` x WHERE x.elementID = 416 AND x.requireID = 122);

INSERT INTO `uni5_vars_rapidfire` (`elementID`, `rapidfireID`, `shoots`)
SELECT t.a, t.b, t.c FROM (
  SELECT 202 a, 234 b, 5 c UNION ALL
  SELECT 203, 234, 5 UNION ALL
  SELECT 204, 234, 5 UNION ALL
  SELECT 205, 234, 5 UNION ALL
  SELECT 206, 234, 5 UNION ALL
  SELECT 207, 234, 5 UNION ALL
  SELECT 208, 234, 5 UNION ALL
  SELECT 209, 234, 5 UNION ALL
  SELECT 211, 234, 5 UNION ALL
  SELECT 213, 234, 5 UNION ALL
  SELECT 214, 234, 1250 UNION ALL
  SELECT 215, 234, 5 UNION ALL
  SELECT 216, 234, 1250 UNION ALL
  SELECT 217, 234, 5 UNION ALL
  SELECT 218, 234, 1250 UNION ALL
  SELECT 219, 234, 5 UNION ALL
  SELECT 220, 234, 5 UNION ALL
  SELECT 221, 234, 2500 UNION ALL
  SELECT 222, 234, 1250 UNION ALL
  SELECT 223, 234, 6 UNION ALL
  SELECT 224, 234, 6
) t
WHERE NOT EXISTS (SELECT 1 FROM `uni5_vars_rapidfire` x WHERE x.elementID = t.a AND x.rapidfireID = t.b);

SET @sql := IF((SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='uni5_config') > 0, 'UPDATE `uni5_config` SET `VERSION` = ''2.4.31''', 'SELECT "uni5: sin config (omitido)"');
PREPARE st FROM @sql; EXECUTE st; DEALLOCATE PREPARE st;


-- -----------------------------------------------------------
-- RESUMEN FINAL (informativo)
-- -----------------------------------------------------------
SELECT 'v2.4.31 aplicada: minijuego 35s + Taladrador como satélite + planos 416 por expedición + Plasma 12' AS resultado;
