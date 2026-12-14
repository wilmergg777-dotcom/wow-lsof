-- ================================================================
--  VERIFICACION DEL ESTADO DE LA BASE DE DATOS (solo lectura)
--  AstroIO v7.57 - no modifica nada. Pegalo en phpMyAdmin -> tu base de
--  datos -> pestana SQL y mira el resultado de cada bloque:
--    A) tablas basura %PREFIX% (deben ser 0 tras la limpieza)
--    B) las 9 unidades nuevas en uni1 (238 239 240 241 242 243 423 424 425)
--    C) las 9 unidades nuevas en uni2
--    D) version de la BD (dbVersion 21 tras migration_21)
--    E) numero de tablas reales uni1_ (instalacion completa: 217)
-- ================================================================

-- A) Tablas basura de la importacion fallida (deben ser 0)
SHOW TABLES LIKE '%PREFIX\_%';

-- B) Unidades nuevas en el universo 1
SELECT elementID, name, attack, defend, capacity
FROM `uni1_vars`
WHERE elementID IN (238, 239, 240, 241, 242, 243, 423, 424, 425)
ORDER BY elementID;

-- C) Unidades nuevas en el universo 2
SELECT elementID, name, attack, defend, capacity
FROM `uni2_vars`
WHERE elementID IN (238, 239, 240, 241, 242, 243, 423, 424, 425)
ORDER BY elementID;

-- D) Version de la base de datos
SELECT dbVersion FROM `uni1_system`;

-- E) Tablas reales del universo 1
SELECT COUNT(*) AS tablas_uni1
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME LIKE 'uni1\_%';
