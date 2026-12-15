-- ================================================================
--  VERIFICACION DEL ESTADO DE LA BASE DE DATOS (solo lectura)
--  AstroIO v7.60 - no modifica nada.
--
--  COMO USAR: pestana SQL de phpMyAdmin -> pega TODO -> Continuar.
--  Funciona aunque el panel izquierdo tenga otra base seleccionada:
--  TODAS las consultas llevan xnova_db delante. Si tu base de datos
--  se llama distinto, cambia xnova_db por el nombre real.
--
--  NOTA SOBRE EL ERROR #1109 "... en information_schema": sale cuando
--  en el panel izquierdo estaba seleccionada information_schema (la
--  base interna de MariaDB: solo tiene vistas del sistema, ninguna
--  tabla del juego). No rompio nada, es solo lectura. Con este archivo
--  ya no importa donde estes parado.
--
--  RESULTADO ESPERADO:
--    A) tablas_basura = 0 tras la limpieza
--    B) 9 filas (unidades nuevas en uni1: 238 239 240 241 242 243 423 424 425)
--    C) 9 filas (unidades nuevas en uni2)
--    D) dbVersion = 21
--    E) tablas uni1_ = 217 o mas (respaldo: 217; tu servidor actual: 230)
--    F) (solo si A no es 0) nombres de las basuras que quedan
--    G) fila 249 Satelite Fotonico en uni1 y uni2 + 30 barridos entrantes
--       y 2 requisitos por universo (v7.60)
-- ================================================================

-- A) Tablas basura de la importacion fallida (deben ser 0)
SELECT COUNT(*) AS tablas_basura
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'xnova_db' AND TABLE_NAME LIKE '\%PREFIX\%%';

-- B) Unidades nuevas en el universo 1 (deben salir las 9)
SELECT elementID, name, attack, defend, capacity
FROM `xnova_db`.`uni1_vars`
WHERE elementID IN (238, 239, 240, 241, 242, 243, 423, 424, 425)
ORDER BY elementID;

-- C) Unidades nuevas en el universo 2 (deben salir las 9)
SELECT elementID, name, attack, defend, capacity
FROM `xnova_db`.`uni2_vars`
WHERE elementID IN (238, 239, 240, 241, 242, 243, 423, 424, 425)
ORDER BY elementID;

-- D) Version de la base de datos (debe ser 21)
SELECT dbVersion FROM `xnova_db`.`uni1_system`;

-- E) Tablas reales del universo 1 (instalacion completa: 217 o mas;
--    el respaldo tenia 217 y tu servidor actual tiene 230: crecio con
--    tablas nuevas. Mientras A sea 0 y B/C devuelvan las 9, todo bien)
SELECT COUNT(*) AS tablas_uni1
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'xnova_db' AND TABLE_NAME LIKE 'uni1\_%';

-- F) Si A) no dio 0, estas son las basuras que quedan (nombres)
SELECT TABLE_NAME
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'xnova_db' AND TABLE_NAME LIKE '\%PREFIX\%%'
ORDER BY TABLE_NAME;

-- G) v7.60: Satelite Fotonico (249) en ambos universos.
--    G1: debe salir 1 fila con photonic_satellite
--    G2/G3: barridos_entrantes = 30 y requisitos = 2 (si sale 0, el SQL
--    de la v7.60 todavia no se importo en ese universo)
SELECT elementID, name, cost901, cost902, cost903, production911
FROM `xnova_db`.`uni1_vars` WHERE elementID = 249;
SELECT elementID, name, cost901, cost902, cost903, production911
FROM `xnova_db`.`uni2_vars` WHERE elementID = 249;
SELECT (SELECT COUNT(*) FROM `xnova_db`.`uni1_vars_rapidfire` WHERE elementID = 249) AS barridos_propios_uni1,
       (SELECT COUNT(*) FROM `xnova_db`.`uni1_vars_rapidfire` WHERE rapidfireID = 249) AS barridos_entrantes_uni1,
       (SELECT COUNT(*) FROM `xnova_db`.`uni1_vars_requriements` WHERE elementID = 249) AS requisitos_uni1;
SELECT (SELECT COUNT(*) FROM `xnova_db`.`uni2_vars_rapidfire` WHERE elementID = 249) AS barridos_propios_uni2,
       (SELECT COUNT(*) FROM `xnova_db`.`uni2_vars_rapidfire` WHERE rapidfireID = 249) AS barridos_entrantes_uni2,
       (SELECT COUNT(*) FROM `xnova_db`.`uni2_vars_requriements` WHERE elementID = 249) AS requisitos_uni2;
