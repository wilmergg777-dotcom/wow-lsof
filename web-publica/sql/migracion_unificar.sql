-- ============================================================
-- MC4 · Migración de UNIFICACIÓN (una sola web con rol admin)
-- Importar desde phpMyAdmin → "Importar" → este archivo,
-- o ejecutar en SQL directo. Se ejecuta UNA sola vez.
--
-- Añade a la tabla `cuentas`:
--   rol ENUM('jugador','admin') DEFAULT 'jugador'
--
-- Nota: si MySQL responde «Duplicate column name 'rol'»,
-- la migración ya está aplicada — no pasa nada, ignóralo.
-- ============================================================

USE `mc4_web`;

ALTER TABLE `cuentas`
  ADD COLUMN `rol` ENUM('jugador','admin') NOT NULL DEFAULT 'jugador'
    AFTER `estado`;

-- Poner a alguien de ADMIN (también se puede con phpMyAdmin):
--   UPDATE cuentas SET rol = 'admin' WHERE usuario = 'TUUSUARIO';
