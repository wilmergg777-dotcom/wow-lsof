-- ================================================================
--  ASTROIO v7.58 - VOLCADO DE ESTADISTICAS DE NAVES Y DEFENSAS
--  (para construir las unidades nuevas por SQL manual SOBRE LO QUE
--   YA EXISTE: nada se inventa y nada se sobreescribe)
--
--  COMO USAR: pestana SQL de phpMyAdmin -> pega TODO -> Continuar.
--  Es SOLO LECTURA: no modifica nada. Todo lleva xnova_db delante,
--  asi que da igual en que base estes parado.
--
--  MANDAR: el resultado de los 4 bloques. Si uno sale muy largo,
--  arriba del resultado usa el boton "Exportar" (CSV o SQL) y me
--  pasas el archivo.
-- ================================================================

-- 1) STATS COMPLETAS del universo 1: naves (202-299), defensas
--    (401-499) y misiles (501-503)
SELECT elementID, name, class,
       cost901 AS metal, cost902 AS cristal, cost903 AS deuterio,
       cost911 AS energia, cost921 AS materia_oscura,
       cost931, cost932, cost933,
       consumption1, speedTech, speed1, capacity, attack, defend, sort_order
FROM `xnova_db`.`uni1_vars`
WHERE elementID BETWEEN 202 AND 299
   OR elementID BETWEEN 401 AND 499
   OR elementID BETWEEN 501 AND 503
ORDER BY elementID;

-- 2) FUEGO RAPIDO completo del universo 1
--    (elementID dispara a rapidfireID 'shoots' veces por ronda)
SELECT elementID, rapidfireID, shoots
FROM `xnova_db`.`uni1_vars_rapidfire`
ORDER BY elementID, rapidfireID;

-- 3) REQUISITOS completos del universo 1
--    (para construir elementID hay que tener requireID nivel requireLevel)
SELECT elementID, requireID, requireLevel
FROM `xnova_db`.`uni1_vars_requriements`
ORDER BY elementID, requireID;

-- 4) COMPROBACION: las 9 unidades nuevas (deben salir si ya se aplico
--    la migration_21; si faltara alguna, avisame y la añado)
SELECT elementID, name, attack, defend, capacity, sort_order
FROM `xnova_db`.`uni1_vars`
WHERE elementID IN (238, 239, 240, 241, 242, 243, 423, 424, 425)
ORDER BY elementID;
