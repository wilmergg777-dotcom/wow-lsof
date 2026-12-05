-- MC4 · migración: PANEL ADMIN · SERVIDOR y ELIMINAR CUENTA
--
-- Añade las DOS tablas nuevas de la web unificada:
--   · comandos          → cola de órdenes del panel (reiniciar/parar/
--                         arrancar servidor de juego, logs) que ejecuta
--                         el agente del VPS.
--   · cuentas_borradas  → nombres de cuentas eliminadas (7 días) para que
--                         la sincronización las quite del servidor de juego.
--
-- Importa este archivo UNA VEZ en phpMyAdmin (base de datos mc4_web):
--   1. phpMyAdmin → base de datos mc4_web → pestaña Importar.
--   2. Sube este archivo y pulsa Continuar.
--
-- Seguro de ejecutar: CREATE TABLE IF NOT EXISTS, no toca datos.
-- (Las instalaciones NUEVAS ya lo traen dentro de sql/mc4_web.sql.)

CREATE TABLE IF NOT EXISTS `comandos` (
  `id`        INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `comando`   VARCHAR(40) NOT NULL,
  `autor`     VARCHAR(24) NOT NULL DEFAULT '',
  `estado`    ENUM('pendiente','enviado','ejecutado','error') NOT NULL DEFAULT 'pendiente',
  `resultado` TEXT DEFAULT NULL,
  `creada`    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `ejecutada` TIMESTAMP NULL DEFAULT NULL,
  KEY `ix_comandos_estado` (`estado`, `id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `cuentas_borradas` (
  `id`      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `usuario` VARCHAR(24) NOT NULL,
  `momento` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `ix_borradas_momento` (`momento`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
