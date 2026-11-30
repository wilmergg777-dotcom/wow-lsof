-- ============================================================
-- AstroIO — migration_14.sql (v2.6) — SISTEMA DE TALENTOS DE RAZA
-- ============================================================
-- Nuevo: arbol de talentos por RAZA (estilo WoW).
--   - 6 talentos por raza en 3 filas (3 / 2 / 1)
--   - 11 puntos por jugador, maximo 3 por talento
--   - Fila 2 necesita 2 puntos en Fila 1; Fila 3, 2 puntos en Fila 2
--   - Cambiar de raza BORRA todos los puntos (lo hace el juego)
--
-- IDEMPOTENTE: puedes ejecutarlo varias veces sin romper nada.
-- Despues de ejecutarlo: vacia la carpeta cache/ del juego.
-- ============================================================

CREATE TABLE IF NOT EXISTS `%PREFIX%user_race_talents` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `race_id` int(11) NOT NULL DEFAULT 0,
  `talent_key` varchar(40) NOT NULL,
  `points` tinyint(3) NOT NULL DEFAULT 0,
  `updated_at` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_talent` (`user_id`, `talent_key`),
  KEY `idx_user` (`user_id`),
  KEY `idx_race` (`race_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- ============================================================
-- FIN migration_14
-- ============================================================
