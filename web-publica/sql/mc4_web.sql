-- ============================================================
-- MC4 · Web pública — Esquema de base de datos
-- Importar desde phpMyAdmin → pestaña "Importar" → este archivo
-- (o ejecutar en SQL directo). Crea la base mc4_web y sus tablas.
-- ============================================================

CREATE DATABASE IF NOT EXISTS `mc4_web`
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE `mc4_web`;

-- ── Cuentas de jugadores ─────────────────────────────────────
-- Se crean desde la web pública (registro.php). La APK entra con
-- estas mismas credenciales vía /api/login.php.
CREATE TABLE IF NOT EXISTS `cuentas` (
  `id`               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `usuario`          VARCHAR(24) NOT NULL,
  `correo`           VARCHAR(120) DEFAULT NULL,
  `contrasena`       VARCHAR(255) NOT NULL,          -- hash bcrypt (password_hash)
  `estado`           ENUM('activo','baneado') NOT NULL DEFAULT 'activo',
  `rol`              ENUM('jugador','admin') NOT NULL DEFAULT 'jugador',  -- admin = ve el PANEL ADMIN en la web
  `avatar`           VARCHAR(20) NOT NULL DEFAULT 'a1',   -- a1…a8 (img/avatares/)
  `bajas`            INT UNSIGNED NOT NULL DEFAULT 0,
  `muertes`          INT UNSIGNED NOT NULL DEFAULT 0,
  `partidas_jugadas` INT UNSIGNED NOT NULL DEFAULT 0,
  `creado`           TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `ultimo_acceso`    TIMESTAMP NULL DEFAULT NULL,
  UNIQUE KEY `uq_cuentas_usuario` (`usuario`),
  UNIQUE KEY `uq_cuentas_correo` (`correo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Sesiones de juego (tokens que devuelve /api/login.php) ───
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

-- ── Partidas en curso (estilo Battlelog) ─────────────────────
-- El servidor/agente las reporta vía /api/reportar.php con la
-- clave de servidor. Sin actividad 10 minutos → 'finalizada'.
CREATE TABLE IF NOT EXISTS `partidas` (
  `id`              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `clave`           VARCHAR(64) NOT NULL,            -- id único que envía el servidor
  `nombre`          VARCHAR(80) DEFAULT '',
  `mapa`            VARCHAR(60) DEFAULT '',
  `modo`            VARCHAR(40) DEFAULT '',
  `jugadores`       INT UNSIGNED NOT NULL DEFAULT 0,
  `max_jugadores`   INT UNSIGNED NOT NULL DEFAULT 12,
  `ip_red`          VARCHAR(64) DEFAULT NULL,        -- IP dentro de la red virtual (n2n)
  `jugadores_lista` TEXT DEFAULT NULL,               -- JSON con los nombres dentro
  `estado`          ENUM('en_curso','finalizada') NOT NULL DEFAULT 'en_curso',
  `iniciada`        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizada`     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                    ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY `uq_partidas_clave` (`clave`),
  KEY `ix_partidas_estado` (`estado`, `actualizada`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Estado del servidor (agente → web) ───────────────────────
CREATE TABLE IF NOT EXISTS `estado_servidor` (
  `clave`       VARCHAR(40) PRIMARY KEY,
  `valor`       TEXT NOT NULL,
  `actualizada` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Intentos de login (anti fuerza bruta) ────────────────────
CREATE TABLE IF NOT EXISTS `intentos_login` (
  `id`      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `usuario` VARCHAR(24) DEFAULT '',
  `ip`      VARCHAR(45) DEFAULT '',
  `ok`      TINYINT(1) NOT NULL DEFAULT 0,
  `momento` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `ix_intentos` (`usuario`, `ip`, `ok`, `momento`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Chat interno de la comunidad (solo usuarios con cuenta) ──
-- La página chat.php lo lee y api/chat.php lo escribe. Un admin puede
-- ocultar mensajes: estado pasa de 'visible' a 'borrado' (no se borra).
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

-- ── Comandos del PANEL ADMIN · SERVIDOR (web → agente del VPS) ──
-- El admin pulsa REINICIAR/PARAR/ARRANCAR/LOGS en la web; la orden queda
-- en cola y el agente del VPS (agente_mc4.py) la recoge con su clave de
-- servidor, la ejecuta SOLO si está en su lista blanca y devuelve el texto
-- de salida, que se guarda aquí para mostrarlo en el panel.
CREATE TABLE IF NOT EXISTS `comandos` (
  `id`        INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `comando`   VARCHAR(40) NOT NULL,               -- nombre de la orden (lista blanca, nunca texto libre)
  `autor`     VARCHAR(24) NOT NULL DEFAULT '',    -- admin que la pidió
  `estado`    ENUM('pendiente','enviado','ejecutado','error') NOT NULL DEFAULT 'pendiente',
  `resultado` TEXT DEFAULT NULL,                   -- salida del agente (recortada)
  `creada`    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `ejecutada` TIMESTAMP NULL DEFAULT NULL,
  KEY `ix_comandos_estado` (`estado`, `id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── Registro de cuentas ELIMINADAS (para quitarlas también del juego) ──
-- Al eliminar una cuenta se borra TODO en la web (cuenta, estadísticas,
-- sesiones y mensajes en cascada) y aquí queda el nombre 7 días para que
-- sincronizar_cuentas.py borre también su archivo del servidor de juego.
CREATE TABLE IF NOT EXISTS `cuentas_borradas` (
  `id`      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `usuario` VARCHAR(24) NOT NULL,
  `momento` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `ix_borradas_momento` (`momento`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ── (Opcional) Una partida de prueba para ver la web funcionando.
--     Bórrala con: DELETE FROM partidas WHERE clave='demo';
-- INSERT INTO partidas (clave, nombre, mapa, modo, jugadores, max_jugadores)
-- VALUES ('demo', 'Partida de prueba (borrar)', 'La Havana', 'Combate en equipo', 4, 12);
