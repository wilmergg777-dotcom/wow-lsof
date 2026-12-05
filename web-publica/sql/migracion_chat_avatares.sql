-- ============================================================
-- MC4 · Migración de CHAT + AVATARES (para webs ya instaladas)
-- Importar desde phpMyAdmin → "Importar" → este archivo,
-- o ejecutar en SQL directo. Se ejecuta UNA sola vez.
--
-- Añade:
--   1. columna `avatar` a la tabla `cuentas` (a1…a8, por defecto a1)
--   2. tabla `chat` para el chat interno de la comunidad
--
-- Notas: si MySQL responde «Duplicate column name 'avatar'» o
-- «Table 'chat' already exists», ya estaba aplicada — ignóralo.
-- (unificar-web.sh la aplica solo si hace falta.)
-- ============================================================

USE `mc4_web`;

ALTER TABLE `cuentas`
  ADD COLUMN `avatar` VARCHAR(20) NOT NULL DEFAULT 'a1' AFTER `rol`;

CREATE TABLE IF NOT EXISTS `chat` (
  `id`        INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `cuenta_id` INT UNSIGNED NOT NULL,
  `mensaje`   VARCHAR(500) NOT NULL,
  `estado`    ENUM('visible','borrado') NOT NULL DEFAULT 'visible',
  `momento`   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `ix_chat_orden` (`id`),
  KEY `ix_chat_cuenta` (`cuenta_id`, `momento`),
  CONSTRAINT `fk_chat_cuenta`
    FOREIGN KEY (`cuenta_id`) REFERENCES `cuentas` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
