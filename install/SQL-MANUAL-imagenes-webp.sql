-- ================================================================
--  ASTROIO v7.61 - IMAGENES WEBP: NORMALIZACION DE RUTAS EN BD
--
--  Todas las imagenes del tema (styles/theme/gow) ahora viven en
--  formato WebP con las MISMAS dimensiones y los MISMOS nombres,
--  solo cambia la extension (.gif/.jpg/.png -> .webp).
--
--  Las columnas race_img (uni1_races) y faction_img (uni1_factions)
--  guardan rutas como 'razas/raza_predators.jpg'. El codigo ya las
--  normaliza a .webp automaticamente (class.RaceFactionHelper v7.61),
--  asi que ESTE SQL es opcional de limpieza: deja la BD coherente
--  con los archivos nuevos.
--
--  COMO USAR: pestana SQL de phpMyAdmin -> pega TODO -> Continuar.
--  Es IDEMPOTENTE: se puede ejecutar DOS VECES sin romper nada
--  (las rutas ya en .webp no cumplen el WHERE y no se tocan).
--  NO toca usuarios, planetas, flotas ni ningun otro dato.
-- ================================================================

-- ---- uni1: razas ----
UPDATE `xnova_db`.`uni1_races`
   SET `race_img` = REPLACE(REPLACE(REPLACE(REPLACE(`race_img`, '.jpg', '.webp'), '.jpeg', '.webp'), '.png', '.webp'), '.gif', '.webp')
 WHERE `race_img` LIKE '%.jpg' OR `race_img` LIKE '%.jpeg' OR `race_img` LIKE '%.png' OR `race_img` LIKE '%.gif';

-- ---- uni1: facciones ----
UPDATE `xnova_db`.`uni1_factions`
   SET `faction_img` = REPLACE(REPLACE(REPLACE(REPLACE(`faction_img`, '.jpg', '.webp'), '.jpeg', '.webp'), '.png', '.webp'), '.gif', '.webp')
 WHERE `faction_img` LIKE '%.jpg' OR `faction_img` LIKE '%.jpeg' OR `faction_img` LIKE '%.png' OR `faction_img` LIKE '%.gif';

-- ---- uni2: razas (solo si existe el universo 2) ----
UPDATE `xnova_db`.`uni2_races`
   SET `race_img` = REPLACE(REPLACE(REPLACE(REPLACE(`race_img`, '.jpg', '.webp'), '.jpeg', '.webp'), '.png', '.webp'), '.gif', '.webp')
 WHERE `race_img` LIKE '%.jpg' OR `race_img` LIKE '%.jpeg' OR `race_img` LIKE '%.png' OR `race_img` LIKE '%.gif';

-- ---- uni2: facciones (solo si existe el universo 2) ----
UPDATE `xnova_db`.`uni2_factions`
   SET `faction_img` = REPLACE(REPLACE(REPLACE(REPLACE(`faction_img`, '.jpg', '.webp'), '.jpeg', '.webp'), '.png', '.webp'), '.gif', '.webp')
 WHERE `faction_img` LIKE '%.jpg' OR `faction_img` LIKE '%.jpeg' OR `faction_img` LIKE '%.png' OR `faction_img` LIKE '%.gif';

-- ---- Comprobacion (debe devolver solo rutas .webp o vacias) ----
SELECT `race_id`, `race_img`    FROM `xnova_db`.`uni1_races`    WHERE `race_img`    <> '';
SELECT `faction_id`, `faction_img` FROM `xnova_db`.`uni1_factions` WHERE `faction_img` <> '';
