-- ============================================================
-- AstroIO — migration_13.sql (v2.4.7 — FIX MINAS NORIUM/GERMANIUM)
-- ------------------------------------------------------------------
-- PROBLEMA QUE ARREGLA:
--   migration_10 creó norium_mine_porcent y germanium_mine_porcent
--   con DEFAULT '0'. Todos los planetas quedaron con porcentaje 0,
--   y como la producción y el consumo de energía de las minas van
--   multiplicados por (0.1 * porcentaje), la Mina de Norio y la
--   Mina de Germanio producían 0 SIEMPRE y tampoco consumían
--   energía (las minas clásicas tienen DEFAULT '10' = 100%).
--
-- QUÉ HACE:
--   1) Pone el DEFAULT de esos porcent a '10' (igual que las minas
--      clásicas) para los planetas NUEVOS.
--   2) Activa al 100% las minas YA construidas (porcent 0 → 10).
--   3) Asegura en uni1_vars las fórmulas canónicas de las minas 7
--      y 17 (producción de norium/germanium, consumo de energía y
--      de deuterio), tal como deben ser tras la v2.4.0.
--
-- CÓMO EJECUTARLO:
--   a) Con phpMyAdmin: importa este fichero en la base de datos del
--      juego ANTES de reemplazar el código, tras cambiar %PREFIX%
--      por tu prefijo real (normalmente uni1_).
--   b) Por consola:
--        sed 's/%PREFIX%/uni1_/g' migration_13.sql > migration_13_uni1.sql
--        mysql -u USUARIO -p xnova_db < migration_13_uni1.sql
--
-- TODAS las sentencias son idempotentes: se pueden repetir sin daño.
-- Tras aplicar: BORRA cache/cache.vars.php (o usa el panel de admin
-- para reconstruir la caché de variables) y recarga el juego.
-- ============================================================

-- ------------------------------------------------------------
-- 1) DEFAULT correcto (10 = 100%) para los planetas nuevos
-- ------------------------------------------------------------
ALTER TABLE `%PREFIX%planets`
  MODIFY COLUMN `norium_mine_porcent` enum('0','1','2','3','4','5','6','7','8','9','10') NOT NULL DEFAULT '10',
  MODIFY COLUMN `germanium_mine_porcent` enum('0','1','2','3','4','5','6','7','8','9','10') NOT NULL DEFAULT '10';

-- ------------------------------------------------------------
-- 2) Minas ya construidas: activar al 100%
-- ------------------------------------------------------------
UPDATE `%PREFIX%planets` SET `norium_mine_porcent`    = '10' WHERE `norium_mine_porcent`    = '0';
UPDATE `%PREFIX%planets` SET `germanium_mine_porcent` = '10' WHERE `germanium_mine_porcent` = '0';

-- ------------------------------------------------------------
-- 3) Fórmulas canónicas de las minas 7 (Norium) y 17 (Germanium)
--    - producción:  30/h norium y 20/h germanium (base nivel 1,
--      x1.1 por nivel, escalado por porcentaje y multiplicadores)
--    - consumo:     energía y deuterio (misma curva)
--    Idempotente: deja las minas exactamente iguales en todos los
--    universos, tengan o no el ajuste manual anterior.
-- ------------------------------------------------------------
UPDATE `%PREFIX%vars` SET
    `production932` = '(30 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)',
    `production911` = '-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)',
    `production903` = '-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)'
WHERE `elementID` = 7;

UPDATE `%PREFIX%vars` SET
    `production933` = '(20 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)',
    `production911` = '-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)',
    `production903` = '-(10 * $BuildLevel * pow((1.1), $BuildLevel)) * (0.1 * $BuildLevelFactor)'
WHERE `elementID` = 17;

-- ------------------------------------------------------------
-- 4) (Opcional, recomendado) Marcar la versión del juego
-- ------------------------------------------------------------
UPDATE `%PREFIX%config` SET `VERSION` = '2.4.7';

-- ============================================================
-- FIN migration_13.sql
-- ============================================================
