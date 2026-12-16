-- ═══════════════════════════════════════════════════════════════════════
-- SQL-MANUAL-fix-columnas-faltantes.sql (v7.62)
-- Arregla el error de la pagina IMPERIUM:
--   Undefined array key "heavy_gauss" en ShowImperiumPage.class.php:99
--
-- CAUSA RAIZ: las unidades nuevas (v7.56/v7.59: 238-249, 423-428...) se
-- registraron en la tabla `vars` pero el SQL nunca creo su COLUMNA fisica
-- en uni1_users / uni1_planets. El Imperium lee esas columnas y PHP 8.2
-- aborta la pagina con "Undefined array key".
--
-- QUE HACE ESTE ARCHIVO (idempotente, se puede ejecutar varias veces):
--   1. Recorre TODAS las unidades de clase 0/100/200/400/500 de uni1_vars
--      y uni2_vars.
--   2. Clase 100 (investigacion) -> si falta, crea la columna en `users`.
--      Resto (edificios/naves/defensas/misiles) -> si falta, la crea en
--      `planets` con el mismo tipo double que usan las defensas existentes.
--   3. Al final imprime un CONTROL: debe salir SIN filas. Si sale alguna,
--      algo raro paso con esa unidad y hay que revisarla a mano.
--
-- COMO EJECUTARLO: phpMyAdmin -> seleccionar la base `xnova_db` en el
-- panel izquierdo -> pestana SQL -> pegar TODO este archivo y Continuar.
--
-- NOTA: si al ejecutar saliera el error #1109 "... doesn't exist", es que
-- en el panel izquierdo estaba seleccionada otra base (information_schema,
-- por ejemplo): seleccionar xnova_db y volver a ejecutar.
-- ═══════════════════════════════════════════════════════════════════════

DROP PROCEDURE IF EXISTS `xnova_db`.`xnova_add_missing_columns`;

DELIMITER $$

CREATE PROCEDURE `xnova_db`.`xnova_add_missing_columns`(IN p_prefix VARCHAR(16))
BEGIN
    DECLARE v_name  VARCHAR(64);
    DECLARE v_class INT;
    DECLARE v_done  INT DEFAULT 0;
    DECLARE v_table VARCHAR(64);
    DECLARE v_type  VARCHAR(64);
    DECLARE cur CURSOR FOR SELECT name, class FROM tmp_vars_fix;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = 1;

    -- copia de trabajo: solo clases con columna fisica (edificio/investigacion/
    -- nave/defensa/misil). Se ignoran oficier(600)/dmfunc(700): sus columnas
    -- ya existen de fabrica. El filtro RLIKE impide nombres raros o vacios.
    DROP TEMPORARY TABLE IF EXISTS tmp_vars_fix;
    SET @q = CONCAT('CREATE TEMPORARY TABLE tmp_vars_fix AS ',
                    'SELECT name, class FROM `xnova_db`.`', p_prefix, 'vars` ',
                    'WHERE class IN (0,100,200,400,500) ',
                    'AND name RLIKE ''^[a-zA-Z_][a-zA-Z0-9_]{2,60}$''');
    PREPARE st FROM @q; EXECUTE st; DEALLOCATE PREPARE st;

    OPEN cur;
    ciclo: LOOP
        FETCH cur INTO v_name, v_class;
        IF v_done = 1 THEN LEAVE ciclo; END IF;

        IF v_class = 100 THEN
            SET v_table = CONCAT(p_prefix, 'users');
            SET v_type  = 'int(11) NOT NULL DEFAULT ''0''';
        ELSE
            SET v_table = CONCAT(p_prefix, 'planets');
            SET v_type  = 'double(255,0) NOT NULL DEFAULT ''0''';
        END IF;

        SET @existe = (SELECT COUNT(*) FROM information_schema.COLUMNS
                       WHERE TABLE_SCHEMA = 'xnova_db'
                         AND TABLE_NAME   = v_table
                         AND COLUMN_NAME  = v_name);

        IF @existe = 0 THEN
            SET @ddl = CONCAT('ALTER TABLE `xnova_db`.`', v_table,
                              '` ADD COLUMN `', v_name, '` ', v_type);
            PREPARE st FROM @ddl; EXECUTE st; DEALLOCATE PREPARE st;
        END IF;
    END LOOP;
    CLOSE cur;
    DROP TEMPORARY TABLE IF EXISTS tmp_vars_fix;
END$$

DELIMITER ;

CALL `xnova_db`.`xnova_add_missing_columns`('uni1_');
CALL `xnova_db`.`xnova_add_missing_columns`('uni2_');

DROP PROCEDURE IF EXISTS `xnova_db`.`xnova_add_missing_columns`;

-- ═══════════════════════════════════════════════════════════════════════
-- CONTROL FINAL: no debe salir NINGUNA fila.
-- (si sale alguna, esa unidad quedo sin columna: avisar y revisar a mano)
-- ═══════════════════════════════════════════════════════════════════════
SELECT v.elementID, v.name, v.class, 'uni1' AS universo, 'COLUMNA QUE FALTA' AS aviso
FROM `xnova_db`.`uni1_vars` v
WHERE v.class IN (0,100,200,400,500)
  AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS c
                  WHERE c.TABLE_SCHEMA = 'xnova_db'
                    AND c.TABLE_NAME   = CONCAT('uni1_', IF(v.class = 100, 'users', 'planets'))
                    AND c.COLUMN_NAME  = v.name);

SELECT v.elementID, v.name, v.class, 'uni2' AS universo, 'COLUMNA QUE FALTA' AS aviso
FROM `xnova_db`.`uni2_vars` v
WHERE v.class IN (0,100,200,400,500)
  AND NOT EXISTS (SELECT 1 FROM information_schema.COLUMNS c
                  WHERE c.TABLE_SCHEMA = 'xnova_db'
                    AND c.TABLE_NAME   = CONCAT('uni2_', IF(v.class = 100, 'users', 'planets'))
                    AND c.COLUMN_NAME  = v.name);

-- ═══════════════════════════════════════════════════════════════════════
-- OPCIONAL (solo si el dueno decide que la 426 heavy_gauss debe ser
-- DEFENSA, como la clasifica el SQL-MANUAL-unidades-v759.sql con class=400):
--   1) DESCOMENTAR la linea de abajo y ejecutar todo el archivo una vez mas
--   2) la sincronizacion creara entonces su columna en `planets`
--
-- UPDATE `xnova_db`.`uni1_vars` SET class = 400 WHERE elementID = 426 AND class = 100;
-- UPDATE `xnova_db`.`uni2_vars` SET class = 400 WHERE elementID = 426 AND class = 100;
-- ═══════════════════════════════════════════════════════════════════════
