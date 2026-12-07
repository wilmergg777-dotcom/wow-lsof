-- ============================================================
-- AstroIO — migration_war_3d.sql
-- Sistema de Guerras WAR completo en 3D:
--   · Config de temporada (nombre/duración ya existían) + multiplicadores
--     de resultado, ventana de canje (3 días default, ampliable por admin),
--     pausa con reanudación automática, pool NTX-20, inscripción
--     (gratis por defecto), tope de bonos y probabilidad de cartas.
--   · Monedas de Guerra (riel de gasto inmediato) en war_points.
--   · Tienda WAR (escudos de alianza, potenciadores, Cofre de Alianza,
--     lotes de naves y contenedores nuevos).
--   · Cartas de Héroe (4 tipos x 5 rangos) y Comerciante de Cartas.
--   · Emblemas de alianza en 3D (catálogo de 20).
--   · Riel WAR del pase de batalla (solo con temporada activa).
--   · Contenedores nuevos (estándar / reforzado / de temporada).
-- Nota: es idempotente en MariaDB (IF NOT EXISTS). Si se ejecuta dos veces,
-- las líneas repetidas fallan con "Duplicate column" y son inofensivas.
-- ============================================================

-- ------------------------------------------------------------
-- 1) war_seasons: configuración extendida de la temporada
-- ------------------------------------------------------------
ALTER TABLE `%PREFIX%war_seasons`
  ADD COLUMN IF NOT EXISTS `multiplicador_victoria` INT(3)  NOT NULL DEFAULT 100,
  ADD COLUMN IF NOT EXISTS `multiplicador_empate`   INT(3)  NOT NULL DEFAULT 50,
  ADD COLUMN IF NOT EXISTS `multiplicador_derrota`  INT(3)  NOT NULL DEFAULT 25,
  ADD COLUMN IF NOT EXISTS `factor_monedas`         INT(3)  NOT NULL DEFAULT 50,
  ADD COLUMN IF NOT EXISTS `base_participacion`     INT(3)  NOT NULL DEFAULT 2,
  ADD COLUMN IF NOT EXISTS `max_puntos_guerra`      INT(3)  NOT NULL DEFAULT 20,
  ADD COLUMN IF NOT EXISTS `prob_cartas`            INT(3)  NOT NULL DEFAULT 10,
  ADD COLUMN IF NOT EXISTS `canje_dias`             INT(5)  NOT NULL DEFAULT 3,
  ADD COLUMN IF NOT EXISTS `canje_fin`              INT(11) NULL DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `pausada_hasta`          INT(11) NULL DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `pausa_inicio`           INT(11) NULL DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS `pool_ntx20`             INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `inscripcion_modo`       ENUM('gratis','recursos','ntx20') NOT NULL DEFAULT 'gratis',
  ADD COLUMN IF NOT EXISTS `inscripcion_recurso`    VARCHAR(30) NOT NULL DEFAULT 'metal',
  ADD COLUMN IF NOT EXISTS `inscripcion_monto`      INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `declarantes_max`        INT(2)  NOT NULL DEFAULT 2,
  ADD COLUMN IF NOT EXISTS `tope_bonos`             INT(3)  NOT NULL DEFAULT 15;

-- ------------------------------------------------------------
-- 2) war_points: Monedas de Guerra y aporte ponderado (D1)
-- ------------------------------------------------------------
ALTER TABLE `%PREFIX%war_points`
  ADD COLUMN IF NOT EXISTS `monedas`      INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `peso_aporte`  INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `bajas_puntos` INT(11) NOT NULL DEFAULT 0;

-- ------------------------------------------------------------
-- 3) war_canjes: registro del canje de Puntos War por NTX-20
--    (una sola reclamación por jugador y temporada)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `%PREFIX%war_canjes` (
  `id`              INT(11)      NOT NULL AUTO_INCREMENT,
  `user_id`         INT(11)      NOT NULL,
  `temporada_id`    INT(11)      NOT NULL DEFAULT 1,
  `puntos_canjeados` INT(11)     NOT NULL DEFAULT 0,
  `ntx_entregado`   INT(11)      NOT NULL DEFAULT 0,
  `fecha`           INT(11)      NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_temporada` (`user_id`, `temporada_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- ------------------------------------------------------------
-- 3b) war_battle_results: resultado individual de cada batalla
--     (alimenta la tabla general del Reporte de Batalla 3D)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `%PREFIX%war_battle_results` (
  `id`          INT(11)  NOT NULL AUTO_INCREMENT,
  `battle_id`   INT(11)  NOT NULL,
  `user_id`     INT(11)  NOT NULL,
  `alliance_id` INT(11)  NOT NULL DEFAULT 0,
  `peso`        INT(11)  NOT NULL DEFAULT 0,
  `puntos`      INT(11)  NOT NULL DEFAULT 0,
  `monedas`     INT(11)  NOT NULL DEFAULT 0,
  `cofres`      INT(11)  NOT NULL DEFAULT 0,
  `carta`       VARCHAR(12) NOT NULL DEFAULT '',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_battle_user` (`battle_id`, `user_id`),
  KEY `idx_battle` (`battle_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- ------------------------------------------------------------
-- 4) Tienda WAR: catálogo, compras, escudos de alianza y bonos
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `%PREFIX%war_shop_items` (
  `id`         INT(11)      NOT NULL AUTO_INCREMENT,
  `codigo`     VARCHAR(40)  NOT NULL,
  `nombre`     VARCHAR(80)  NOT NULL,
  `descripcion` VARCHAR(255) NOT NULL DEFAULT '',
  `tipo`       ENUM('escudo','potenciador','cofre_alianza','lote_naves','contenedor','cofre') NOT NULL DEFAULT 'escudo',
  `item_id`    VARCHAR(40)  NOT NULL DEFAULT '',
  `cantidad`   INT(11)      NOT NULL DEFAULT 1,
  `valor`      INT(11)      NOT NULL DEFAULT 0,
  `precio`     INT(11)      NOT NULL DEFAULT 100,
  `icono`      VARCHAR(60)  NOT NULL DEFAULT '',
  `activo`     TINYINT(1)   NOT NULL DEFAULT 1,
  `orden`      INT(11)      NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_codigo` (`codigo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `%PREFIX%war_shop_compras` (
  `id`         INT(11)     NOT NULL AUTO_INCREMENT,
  `user_id`    INT(11)     NOT NULL,
  `item_id`    INT(11)     NOT NULL,
  `item_nombre` VARCHAR(80) NOT NULL DEFAULT '',
  `precio`     INT(11)     NOT NULL DEFAULT 0,
  `fecha`      INT(11)     NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Escudos de protección de alianza (1/3/5/7 h): la alianza protegida
-- no puede recibir declaraciones de guerra mientras dure el escudo.
CREATE TABLE IF NOT EXISTS `%PREFIX%war_escudos` (
  `id`        INT(11) NOT NULL AUTO_INCREMENT,
  `ally_id`   INT(11) NOT NULL,
  `hasta`     INT(11) NOT NULL,
  `user_id`   INT(11) NOT NULL DEFAULT 0,
  `fecha`     INT(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_ally` (`ally_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Potenciadores de ataque (jugador) y Cofre de Alianza (toda la alianza):
-- bono de una sola batalla, se marca como usado al finalizar la guerra.
CREATE TABLE IF NOT EXISTS `%PREFIX%war_bonos` (
  `id`        INT(11) NOT NULL AUTO_INCREMENT,
  `scope`     ENUM('user','ally') NOT NULL DEFAULT 'user',
  `target_id` INT(11) NOT NULL,
  `tipo`      ENUM('ataque','ally_ataque') NOT NULL DEFAULT 'ataque',
  `bonus_pct` INT(3)  NOT NULL DEFAULT 10,
  `usado`     TINYINT(1) NOT NULL DEFAULT 0,
  `battle_id` INT(11) NOT NULL DEFAULT 0,
  `fecha`     INT(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_target` (`scope`, `target_id`, `usado`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- ------------------------------------------------------------
-- 5) Cartas de Héroe: catálogo (4 tipos x 5 rangos = 20) y colección
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `%PREFIX%war_cartas` (
  `id`                 INT(11)     NOT NULL AUTO_INCREMENT,
  `codigo`             VARCHAR(12) NOT NULL,
  `nombre`             VARCHAR(60) NOT NULL,
  `tipo`               ENUM('ataque','defensa','blindaje','doble') NOT NULL,
  `rango`              TINYINT(2)  NOT NULL DEFAULT 1,
  `bono`               INT(3)      NOT NULL DEFAULT 0,
  `copias_desbloqueo`  INT(11)     NOT NULL DEFAULT 40,
  `imagen`             VARCHAR(120) NOT NULL DEFAULT '',
  `activo`             TINYINT(1)  NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_codigo` (`codigo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `%PREFIX%war_user_cartas` (
  `id`           INT(11) NOT NULL AUTO_INCREMENT,
  `user_id`      INT(11) NOT NULL,
  `carta_id`     INT(11) NOT NULL,
  `copias`       INT(11) NOT NULL DEFAULT 1,
  `nivel`        INT(11) NOT NULL DEFAULT 1,
  `desbloqueada` TINYINT(1) NOT NULL DEFAULT 0,
  `equipada`     TINYINT(1) NOT NULL DEFAULT 0,
  `updated_at`   INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_carta` (`user_id`, `carta_id`),
  KEY `idx_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- ------------------------------------------------------------
-- 6) Emblemas de alianza (catálogo de 20 y elección por temporada)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `%PREFIX%war_emblemas` (
  `emblema_id` TINYINT(3) UNSIGNED NOT NULL,
  `imagen`     VARCHAR(80) NOT NULL,
  `activo`     TINYINT(1)  NOT NULL DEFAULT 1,
  PRIMARY KEY (`emblema_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `%PREFIX%war_emblema_alianza` (
  `ally_id`      INT(11) NOT NULL,
  `temporada_id` INT(11) NOT NULL DEFAULT 1,
  `emblema_id`   TINYINT(3) UNSIGNED NOT NULL DEFAULT 1,
  `fecha`        INT(11) NOT NULL,
  PRIMARY KEY (`ally_id`, `temporada_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- ------------------------------------------------------------
-- 7) Pase de batalla: riel WAR (solo con temporada activa)
--    claimed_war guarda los niveles WAR ya reclamados por jugador.
-- ------------------------------------------------------------
ALTER TABLE `%PREFIX%bp_users`
  ADD COLUMN IF NOT EXISTS `claimed_war` TEXT NULL;
ALTER TABLE `%PREFIX%bp_config`
  ADD COLUMN IF NOT EXISTS `war_season_id` INT(11) NOT NULL DEFAULT 0;

-- ------------------------------------------------------------
-- 8) Contenedores nuevos (cofres que también salen en el pase WAR)
-- ------------------------------------------------------------
ALTER TABLE `%PREFIX%users_market`
  ADD COLUMN IF NOT EXISTS `box_estandar`   INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `box_reforzado`  INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `box_temporada`  INT(11) NOT NULL DEFAULT 0;

-- ------------------------------------------------------------
-- 9) SEEDS
-- ------------------------------------------------------------

-- 9a) Catálogo de la Tienda WAR (precios en Monedas de Guerra)
INSERT IGNORE INTO `%PREFIX%war_shop_items`
  (`codigo`, `nombre`, `descripcion`, `tipo`, `item_id`, `cantidad`, `valor`, `precio`, `icono`, `activo`, `orden`) VALUES
  ('escudo_1h',  'Escudo de alianza 1 h',  'Protege a tu alianza de declaraciones de guerra durante 1 hora.',  'escudo',        '1',  1, 3600,  120, 'shield',  1, 10),
  ('escudo_3h',  'Escudo de alianza 3 h',  'Protege a tu alianza de declaraciones de guerra durante 3 horas.', 'escudo',        '3',  1, 10800, 300, 'shield',  1, 11),
  ('escudo_5h',  'Escudo de alianza 5 h',  'Protege a tu alianza de declaraciones de guerra durante 5 horas.', 'escudo',        '5',  1, 18000, 450, 'shield',  1, 12),
  ('escudo_7h',  'Escudo de alianza 7 h',  'Protege a tu alianza de declaraciones de guerra durante 7 horas.', 'escudo',        '7',  1, 25200, 600, 'shield',  1, 13),
  ('pot_atk',    'Potenciador de ataque',  '+10% de ataque para tus flotas en la próxima batalla de guerra.',  'potenciador',   'atk', 1, 10,   200, 'sword',   1, 20),
  ('cofre_ally', 'Cofre de Alianza',       '+10% de ataque para TODOS los miembros de tu alianza en la próxima batalla.', 'cofre_alianza', 'atk', 1, 10, 800, 'castle',  1, 21),
  ('lote_cazas', 'Lote de 100 cazadores',  '100 cazadores ligeros directo al planeta principal.',              'lote_naves',    'light_hunter', 100, 3000, 400, 'ship',  1, 30),
  ('lote_crush', 'Lote de 50 cruceros',    '50 cruceros directo al planeta principal.',                        'lote_naves',    'crusher', 50, 6000, 800, 'ship',    1, 31),
  ('lote_battle','Lote de 20 naves de batalla', '20 naves de batalla directo al planeta principal.',           'lote_naves',    'battle_ship', 20, 4800, 1200, 'ship',  1, 32),
  ('cont_est',   'Contenedor estándar',    'Contenedor nuevo con Monedas de Guerra, cofres WAR y copias de cartas.', 'contenedor', 'estandar', 1, 0, 150, 'box', 1, 40),
  ('cont_ref',   'Contenedor reforzado',   'Contenedor nuevo con mejores premios de guerra.',                  'contenedor',    'reforzado', 1, 0, 350, 'box',  1, 41),
  ('cont_temp',  'Contenedor de temporada','Solo se abre con temporada WAR activa: premios de guerra mejorados.', 'contenedor', 'temporada', 1, 0, 500, 'box', 1, 42),
  ('cofre_gen',  'Cofre de guerra genérico','Un cofre de guerra aleatorio (tipo I a V).',                       'cofre',         'random', 1, 0, 250, 'chest', 1, 50);

-- 9b) Catálogo de Cartas de Héroe: 4 tipos x 5 rangos
INSERT IGNORE INTO `%PREFIX%war_cartas`
  (`codigo`, `nombre`, `tipo`, `rango`, `bono`, `copias_desbloqueo`, `imagen`, `activo`) VALUES
  ('FOM-A1', 'Carta de Ataque I',       'ataque',   1, 3,  40,  'FOM-A1.svg', 1),
  ('FOM-A2', 'Carta de Ataque II',      'ataque',   2, 5,  60,  'FOM-A2.svg', 1),
  ('FOM-A3', 'Carta de Ataque III',     'ataque',   3, 8,  80,  'FOM-A3.svg', 1),
  ('FOM-A4', 'Carta de Ataque IV',      'ataque',   4, 12, 100, 'FOM-A4.svg', 1),
  ('FOM-A5', 'Carta de Ataque V',       'ataque',   5, 15, 120, 'FOM-A5.svg', 1),
  ('FOM-D1', 'Carta de Defensa I',      'defensa',  1, 3,  40,  'FOM-D1.svg', 1),
  ('FOM-D2', 'Carta de Defensa II',     'defensa',  2, 5,  60,  'FOM-D2.svg', 1),
  ('FOM-D3', 'Carta de Defensa III',    'defensa',  3, 8,  80,  'FOM-D3.svg', 1),
  ('FOM-D4', 'Carta de Defensa IV',     'defensa',  4, 12, 100, 'FOM-D4.svg', 1),
  ('FOM-D5', 'Carta de Defensa V',      'defensa',  5, 15, 120, 'FOM-D5.svg', 1),
  ('FOM-B1', 'Carta de Blindaje I',     'blindaje', 1, 3,  40,  'FOM-B1.svg', 1),
  ('FOM-B2', 'Carta de Blindaje II',    'blindaje', 2, 5,  60,  'FOM-B2.svg', 1),
  ('FOM-B3', 'Carta de Blindaje III',   'blindaje', 3, 8,  80,  'FOM-B3.svg', 1),
  ('FOM-B4', 'Carta de Blindaje IV',    'blindaje', 4, 12, 100, 'FOM-B4.svg', 1),
  ('FOM-B5', 'Carta de Blindaje V',     'blindaje', 5, 15, 120, 'FOM-B5.svg', 1),
  ('FOM-X1', 'Carta de Doble Ataque I', 'doble',    1, 2,  40,  'FOM-X1.svg', 1),
  ('FOM-X2', 'Carta de Doble Ataque II','doble',    2, 4,  60,  'FOM-X2.svg', 1),
  ('FOM-X3', 'Carta de Doble Ataque III','doble',   3, 6,  80,  'FOM-X3.svg', 1),
  ('FOM-X4', 'Carta de Doble Ataque IV','doble',    4, 8,  100, 'FOM-X4.svg', 1),
  ('FOM-X5', 'Carta de Doble Ataque V', 'doble',    5, 10, 120, 'FOM-X5.svg', 1);

-- 9c) Catálogo de emblemas (20) — los SVG se suben a styles/theme/gow/war/emblemas/
INSERT IGNORE INTO `%PREFIX%war_emblemas` (`emblema_id`, `imagen`, `activo`) VALUES
  (1,'emblemas/e01.svg',1),(2,'emblemas/e02.svg',1),(3,'emblemas/e03.svg',1),(4,'emblemas/e04.svg',1),
  (5,'emblemas/e05.svg',1),(6,'emblemas/e06.svg',1),(7,'emblemas/e07.svg',1),(8,'emblemas/e08.svg',1),
  (9,'emblemas/e09.svg',1),(10,'emblemas/e10.svg',1),(11,'emblemas/e11.svg',1),(12,'emblemas/e12.svg',1),
  (13,'emblemas/e13.svg',1),(14,'emblemas/e14.svg',1),(15,'emblemas/e15.svg',1),(16,'emblemas/e16.svg',1),
  (17,'emblemas/e17.svg',1),(18,'emblemas/e18.svg',1),(19,'emblemas/e19.svg',1),(20,'emblemas/e20.svg',1);

-- Fin de la migración WAR 3D.
