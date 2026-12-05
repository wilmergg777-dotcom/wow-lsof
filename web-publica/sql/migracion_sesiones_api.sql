-- MC4 · migración: tablas de sesión de la APK (login/token) y bloqueo de fuerza bruta.
--
-- La web unificada necesita estas DOS tablas para que la APK pueda entrar
-- (api/login.php y api/token.php) y para el bloqueo de intentos fallidos.
-- Si tu base de datos `mc4_web` se creó con una versión anterior del
-- esquema, estas tablas no existen y api/login.php responde 500.
--
-- Importa este archivo UNA VEZ en phpMyAdmin (base de datos mc4_web):
--   1. Entra en phpMyAdmin → base de datos mc4_web → pestaña Importar.
--   2. Sube este archivo y pulsa Continuar.
--   3. Comprueba: http://tu-servidor/MC4/api/health.php → "db":"conectada"
--      y un login real desde la APK (ya no debe dar 500).
--
-- Seguro de ejecutar: CREATE TABLE IF NOT EXISTS, no toca datos.

CREATE TABLE IF NOT EXISTS `sesiones_api` (
  `token`     CHAR(64) PRIMARY KEY,
  `cuenta_id` INT UNSIGNED NOT NULL,
  `ip`        VARCHAR(45) DEFAULT NULL,
  `creado`    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `expira`    DATETIME NOT NULL,
  CONSTRAINT `fk_sesiones_cuenta`
    FOREIGN KEY (`cuenta_id`) REFERENCES `cuentas` (`id`) ON DELETE CASCADE,
  KEY `ix_sesiones_expira` (`expira`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `intentos_login` (
  `id`      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `usuario` VARCHAR(24) DEFAULT '',
  `ip`      VARCHAR(45) DEFAULT '',
  `ok`      TINYINT(1) NOT NULL DEFAULT 0,
  `momento` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `ix_intentos` (`usuario`, `ip`, `ok`, `momento`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
