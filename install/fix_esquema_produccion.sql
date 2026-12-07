-- ═══════════════════════════════════════════════════════════════
-- ASTROIO — PARCHE DE ESQUEMA PARA INSTALADOR (v3.5)
-- Generado a partir del backup real de producción (backup_xnova.sql)
-- Idempotente: se puede ejecutar varias veces sin romper nada.
--   · Añade columnas que el código actual espera (fix admin/vars)
--   · Crea las tablas globales que faltaban (wallets, qvapay, cueva…)
--   · Instala el sistema WAR 3D completo — SOLO universo 1
--   · NO crea ningún uni2_* : la instalación desde 0 queda con 1 universo
-- ═══════════════════════════════════════════════════════════════

-- 1) FIX CRÍTICO: uni1_vars.sort_order (sin esto falla la creación del admin)
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `sort_order` int(11) NOT NULL DEFAULT 100000;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `cost931` bigint(20) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `cost932` bigint(20) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `cost933` bigint(20) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `production932` varchar(255) DEFAULT NULL;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `production933` varchar(255) DEFAULT NULL;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `storage932` varchar(255) DEFAULT NULL;
ALTER TABLE `uni1_vars` ADD COLUMN IF NOT EXISTS `storage933` varchar(255) DEFAULT NULL;

-- 2) Columnas que faltan en tablas del universo (producción → instalador)
-- uni1_bug_reports
ALTER TABLE `uni1_bug_reports` ADD COLUMN IF NOT EXISTS `bot_notified` tinyint(1) NOT NULL DEFAULT 0;

-- uni1_config
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `captipo` varchar(12) NOT NULL DEFAULT 'turnstile';
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `faction_global_base_divisor` int(11) NOT NULL DEFAULT 10;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `faction_global_bonus_days` int(11) NOT NULL DEFAULT 5;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `faction_missions_enabled` tinyint(1) NOT NULL DEFAULT 1;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `faction_personal_reset_hour` tinyint(2) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_app_id` varchar(255) DEFAULT NULL;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_app_secret` varchar(255) DEFAULT NULL;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_callback_url` varchar(255) DEFAULT NULL;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_enabled` tinyint(1) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_fee_retiro_pct` decimal(5,2) NOT NULL DEFAULT 2.00;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_habilitado_inversion` tinyint(1) NOT NULL DEFAULT 1;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_habilitado_retiro` tinyint(1) NOT NULL DEFAULT 1;
ALTER TABLE `uni1_config` ADD COLUMN IF NOT EXISTS `qvapay_tasa_cup_por_kyber` decimal(10,4) NOT NULL DEFAULT 1.0000;

-- uni1_events
ALTER TABLE `uni1_events` ADD COLUMN IF NOT EXISTS `event_target_ref` int(11) NOT NULL DEFAULT 0;

-- uni1_factions
ALTER TABLE `uni1_factions` ADD COLUMN IF NOT EXISTS `faction_img` varchar(120) NOT NULL DEFAULT '';

-- uni1_races
ALTER TABLE `uni1_races` ADD COLUMN IF NOT EXISTS `race_img` varchar(120) NOT NULL DEFAULT '';

-- uni1_fleets
ALTER TABLE `uni1_fleets` ADD COLUMN IF NOT EXISTS `buff_id` tinyint(3) unsigned DEFAULT NULL;
ALTER TABLE `uni1_fleets` ADD COLUMN IF NOT EXISTS `clima_id` tinyint(3) unsigned DEFAULT NULL;
ALTER TABLE `uni1_fleets` ADD COLUMN IF NOT EXISTS `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_fleets` ADD COLUMN IF NOT EXISTS `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT 0;

-- uni1_log_fleets
ALTER TABLE `uni1_log_fleets` ADD COLUMN IF NOT EXISTS `clima_id` tinyint(3) unsigned DEFAULT NULL;
ALTER TABLE `uni1_log_fleets` ADD COLUMN IF NOT EXISTS `fleet_resource_norium` double(255,0) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_log_fleets` ADD COLUMN IF NOT EXISTS `fleet_resource_germanium` double(255,0) unsigned NOT NULL DEFAULT 0;

-- uni1_market_offers
ALTER TABLE `uni1_market_offers` ADD COLUMN IF NOT EXISTS `bot_notified` tinyint(1) NOT NULL DEFAULT 0;

-- uni1_planets
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `assault_corvette` int(10) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `siege_battleship` int(10) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `super_cargo` int(10) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium` double NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `germanium` double unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_max` double NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `germanium_max` double unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_perhour` double NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `germanium_perhour` double NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_store` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `germanium_store` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_mine` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `germanium_mine` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_mine_porcent` enum('0','1','2','3','4','5','6','7','8','9','10') NOT NULL DEFAULT '10';
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `germanium_mine_porcent` enum('0','1','2','3','4','5','6','7','8','9','10') NOT NULL DEFAULT '10';
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `advanced_ion_tower` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `armored_cruiser` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `bunker_bastion` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `carrier_station` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `defender_tower` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `destroyer_corvette` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `emperor_dreadnought` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `general_frigate` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `heavy_plasma_cannon` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `improved_graviton_cannon` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `light_carrier` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_battleship` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `norium_driller` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `orbital_antimissile_net` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `planet_shield` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `plasma_frigate` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_planets` ADD COLUMN IF NOT EXISTS `stealth_hunter` bigint(20) NOT NULL DEFAULT 0;

-- uni1_pve_bastion_event
ALTER TABLE `uni1_pve_bastion_event` ADD COLUMN IF NOT EXISTS `pool_ntx20` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_pve_bastion_event` ADD COLUMN IF NOT EXISTS `pool_untx20` bigint(20) NOT NULL DEFAULT 0;

-- uni1_pve_boss_event
ALTER TABLE `uni1_pve_boss_event` ADD COLUMN IF NOT EXISTS `pool_ntx20` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_pve_boss_event` ADD COLUMN IF NOT EXISTS `pool_untx20` bigint(20) NOT NULL DEFAULT 0;

-- uni1_pvp_arenas
ALTER TABLE `uni1_pvp_arenas` ADD COLUMN IF NOT EXISTS `pool_ntx20` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_pvp_arenas` ADD COLUMN IF NOT EXISTS `pool_untx20` bigint(20) NOT NULL DEFAULT 0;

-- uni1_pvp_tournaments
ALTER TABLE `uni1_pvp_tournaments` ADD COLUMN IF NOT EXISTS `pool_ntx20` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_pvp_tournaments` ADD COLUMN IF NOT EXISTS `pool_untx20` bigint(20) NOT NULL DEFAULT 0;

-- uni1_raports
ALTER TABLE `uni1_raports` ADD COLUMN IF NOT EXISTS `buff_id` tinyint(3) unsigned DEFAULT NULL;
ALTER TABLE `uni1_raports` ADD COLUMN IF NOT EXISTS `clima_id` tinyint(3) unsigned DEFAULT NULL;

-- uni1_users
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `avatar` varchar(255) NOT NULL DEFAULT '';
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `metodo_retiro` enum('CUP','QVAPAY') DEFAULT NULL;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `norium` double NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `germanium` double(255,6) unsigned NOT NULL DEFAULT '0.000000';
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `norium_proc_tech` tinyint(3) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `germanium_proc_tech` tinyint(3) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `ntx20_bloqueado` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `ntx20_retirable` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `retaliation_target` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `retaliation_time` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `race_talent_daily_date` date DEFAULT NULL COMMENT 'Ultimo dia del reset diario';
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `race_talent_daily_points` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'Puntos ganados hoy';
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `race_talent_points` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'Puntos de talento de raza GANADOS (0-11)';
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `rpg_astronomo` tinyint(2) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `rpg_cartografo` tinyint(2) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `rpg_comerciante` tinyint(2) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `rpg_navegante` tinyint(2) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `rpg_supervisor` tinyint(2) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `total_points` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `untx20` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `untx20_bloqueado` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `untx20_inversion` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users` ADD COLUMN IF NOT EXISTS `untx20_retirable` int(11) NOT NULL DEFAULT 0;

-- uni1_users_market
ALTER TABLE `uni1_users_market` ADD COLUMN IF NOT EXISTS `box_climate_dominion` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users_market` ADD COLUMN IF NOT EXISTS `box_climate_major` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_users_market` ADD COLUMN IF NOT EXISTS `box_climate_minor` int(11) NOT NULL DEFAULT 0;

-- uni1_wallet_fund
ALTER TABLE `uni1_wallet_fund` ADD COLUMN IF NOT EXISTS `kyber_banco` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_fund` ADD COLUMN IF NOT EXISTS `kyber_banco_cup` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_fund` ADD COLUMN IF NOT EXISTS `kyber_banco_qvapay` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_fund` ADD COLUMN IF NOT EXISTS `total_invertido_historico` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_fund` ADD COLUMN IF NOT EXISTS `total_retirado_historico` bigint(20) NOT NULL DEFAULT 0;

-- uni1_wallet_withdrawals
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `bruto` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `comision_proyecto` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `comision_referidor` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `cup` decimal(15,2) NOT NULL DEFAULT 0.00;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `cup_enviado` tinyint(1) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `fecha_aceptacion` int(11) DEFAULT NULL;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `fecha_confirmacion` int(11) DEFAULT NULL;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `fecha_expiracion` int(11) DEFAULT NULL;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `metodo_pago` varchar(20) NOT NULL DEFAULT 'CUP';
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `neto` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `ntx20` int(11) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `nxt20_retirados` bigint(20) NOT NULL DEFAULT 0;
ALTER TABLE `uni1_wallet_withdrawals` ADD COLUMN IF NOT EXISTS `tipo_cambio` decimal(10,4) NOT NULL DEFAULT 1.0000;

-- 3) Tablas uni1 de producción que faltaban
CREATE TABLE IF NOT EXISTS `uni1_blackmarket_listings` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `seller_id` int(10) unsigned NOT NULL,
  `planet_id` int(10) unsigned NOT NULL,
  `planet_name` varchar(255) NOT NULL,
  `galaxy` smallint(5) unsigned NOT NULL,
  `system` smallint(5) unsigned NOT NULL,
  `planet` smallint(5) unsigned NOT NULL,
  `price_ntx` int(10) unsigned NOT NULL,
  `fee_pct` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `seller_vip` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `status` enum('active','sold','cancelled') NOT NULL DEFAULT 'active',
  `created` int(10) unsigned NOT NULL,
  `sold_at` int(10) unsigned DEFAULT NULL,
  `buyer_id` int(10) unsigned DEFAULT NULL,
  `fee_paid` int(10) unsigned NOT NULL DEFAULT 0,
  `cancel_reason` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_active` (`status`,`created`),
  KEY `idx_seller` (`seller_id`,`status`),
  KEY `idx_planet` (`planet_id`,`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_broadcast_queue` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `subject` varchar(255) NOT NULL,
  `message` text NOT NULL,
  `from_username` varchar(64) NOT NULL,
  `from_authlevel` tinyint(3) unsigned NOT NULL DEFAULT 0,
  `created_at` int(10) unsigned NOT NULL,
  `processed` tinyint(1) NOT NULL DEFAULT 0,
  `processed_at` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_processed` (`processed`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_cross_orders` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `planet_id` int(11) NOT NULL DEFAULT 0,
  `side` enum('buy','sell') NOT NULL,
  `item_type` varchar(30) NOT NULL,
  `item_id` int(11) NOT NULL DEFAULT 0,
  `item_name` varchar(150) NOT NULL DEFAULT '',
  `amount` bigint(20) NOT NULL DEFAULT 0,
  `price_amount` bigint(20) NOT NULL DEFAULT 0,
  `untx_amount` bigint(20) NOT NULL DEFAULT 0,
  `currency_code` varchar(20) NOT NULL,
  `status` enum('open','locked','filled','cancelled','expired') NOT NULL DEFAULT 'open',
  `idempotency_key` varchar(64) DEFAULT NULL,
  `created_at` int(11) NOT NULL DEFAULT 0,
  `expires_at` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_idempotency` (`idempotency_key`),
  KEY `idx_user` (`user_id`),
  KEY `idx_status` (`status`),
  KEY `idx_side` (`side`),
  KEY `idx_currency` (`currency_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_cross_trades` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `buy_order_id` bigint(20) unsigned NOT NULL,
  `sell_order_id` bigint(20) unsigned NOT NULL,
  `buyer_id` int(11) NOT NULL,
  `seller_id` int(11) NOT NULL,
  `item_type` varchar(30) NOT NULL,
  `item_id` int(11) NOT NULL DEFAULT 0,
  `item_name` varchar(150) NOT NULL DEFAULT '',
  `amount` bigint(20) NOT NULL DEFAULT 0,
  `currency_buyer` varchar(20) NOT NULL,
  `currency_seller` varchar(20) NOT NULL,
  `amount_buyer` bigint(20) NOT NULL DEFAULT 0,
  `amount_seller` bigint(20) NOT NULL DEFAULT 0,
  `tasa_qvapay` decimal(12,4) NOT NULL DEFAULT 0.0000,
  `spread_pct` decimal(5,2) NOT NULL DEFAULT 0.00,
  `spread_amount` bigint(20) NOT NULL DEFAULT 0,
  `spread_currency` varchar(20) NOT NULL DEFAULT '',
  `status` enum('pending','completed','failed','reversed') NOT NULL DEFAULT 'pending',
  `idempotency_key` varchar(64) DEFAULT NULL,
  `created_at` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_idempotency` (`idempotency_key`),
  KEY `idx_buyer` (`buyer_id`),
  KEY `idx_seller` (`seller_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_cueva_ajedrez` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `id_sala` int(11) unsigned NOT NULL COMMENT 'FK a uni1_cueva_salas',
  `jugador_blancas` int(11) unsigned NOT NULL COMMENT 'Quien juega blancas (mueve primero)',
  `jugador_negras` int(11) unsigned NOT NULL COMMENT 'Quien juega negras',
  `fen` varchar(100) NOT NULL DEFAULT 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1' COMMENT 'Posicion actual en FEN',
  `historial` text DEFAULT NULL COMMENT 'PGN / SAN de los movimientos',
  `turno` enum('w','b') NOT NULL DEFAULT 'w' COMMENT 'Turno actual: w=blancas, b=negras',
  `estado` enum('jugando','jaque_mate','tablas','ahogado','rendicion','timeout','cancelada') NOT NULL DEFAULT 'jugando',
  `ganador` int(11) unsigned DEFAULT NULL COMMENT 'ID del ganador; NULL si tablas o en curso',
  `motivo_fin` varchar(50) DEFAULT NULL COMMENT 'Texto del final: Jaque mate, Timeout, etc.',
  `fecha_actualizacion` datetime NOT NULL COMMENT 'Insertado desde PHP con date()',
  `fecha_inicio` datetime NOT NULL COMMENT 'Insertado desde PHP con date()',
  `fecha_fin` datetime DEFAULT NULL COMMENT 'Insertado desde PHP al finalizar',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_sala` (`id_sala`),
  KEY `idx_estado` (`estado`),
  KEY `idx_turno` (`turno`),
  KEY `idx_actualizacion` (`fecha_actualizacion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_cueva_disparos` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `id_partida` int(11) unsigned NOT NULL,
  `id_jugador` int(11) unsigned NOT NULL,
  `coordenada` varchar(3) NOT NULL,
  `resultado` enum('agua','tocado','hundido') NOT NULL,
  `fecha` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_disparo` (`id_partida`,`id_jugador`,`coordenada`),
  KEY `idx_partida` (`id_partida`)
) ENGINE=InnoDB AUTO_INCREMENT=89 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_cueva_flota` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `id_partida` int(11) unsigned NOT NULL,
  `id_jugador` int(11) unsigned NOT NULL,
  `tipo_nave` enum('grande','mediana','pequena') NOT NULL,
  `coordenada` varchar(3) NOT NULL,
  `impactada` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_flota` (`id_partida`,`id_jugador`,`coordenada`),
  KEY `idx_partida` (`id_partida`)
) ENGINE=InnoDB AUTO_INCREMENT=101 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_cueva_movimientos` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `id_jugador` int(11) unsigned NOT NULL,
  `id_sala` int(11) unsigned DEFAULT NULL,
  `tipo` enum('apuesta','pozo_ganado','devolucion','cancelacion') NOT NULL,
  `moneda` enum('NTX','UNTX','DEUT','DUST') NOT NULL,
  `cantidad` bigint(20) NOT NULL,
  `id_planeta` int(11) unsigned DEFAULT NULL,
  `motivo` varchar(255) DEFAULT NULL,
  `fecha` datetime NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_jugador` (`id_jugador`,`fecha`),
  KEY `idx_sala` (`id_sala`)
) ENGINE=InnoDB AUTO_INCREMENT=40 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_cueva_partidas` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `id_sala` int(11) unsigned NOT NULL,
  `turno` tinyint(1) NOT NULL DEFAULT 1,
  `fase` enum('colocacion','disparos','fin') NOT NULL DEFAULT 'colocacion',
  `colocacion_j1_ok` tinyint(1) NOT NULL DEFAULT 0,
  `colocacion_j2_ok` tinyint(1) NOT NULL DEFAULT 0,
  `impactos_j1` tinyint(2) unsigned NOT NULL DEFAULT 0,
  `impactos_j2` tinyint(2) unsigned NOT NULL DEFAULT 0,
  `turnos_perdidos_j1` tinyint(1) unsigned NOT NULL DEFAULT 0,
  `turnos_perdidos_j2` tinyint(1) unsigned NOT NULL DEFAULT 0,
  `fecha_turno_inicio` datetime NOT NULL,
  `ultima_accion` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_sala` (`id_sala`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_cueva_salas` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `id_jugador1` int(11) unsigned NOT NULL,
  `id_jugador2` int(11) unsigned DEFAULT NULL,
  `id_planeta_j1` int(11) unsigned DEFAULT NULL,
  `id_planeta_j2` int(11) unsigned DEFAULT NULL,
  `modo` enum('lobby','busqueda_rapida') NOT NULL DEFAULT 'lobby',
  `juego` enum('flota','ajedrez') NOT NULL DEFAULT 'flota',
  `tipo_apuesta` enum('NTX','UNTX','DEUT','DUST') NOT NULL,
  `apuesta_base` bigint(20) unsigned NOT NULL,
  `apuesta_final` bigint(20) unsigned NOT NULL,
  `pozo` bigint(20) unsigned NOT NULL,
  `estado` enum('esperando','jugando','finalizada','cancelada','expirada') NOT NULL DEFAULT 'esperando',
  `id_ganador` int(11) unsigned DEFAULT NULL,
  `fecha_creacion` datetime NOT NULL,
  `fecha_expiracion` datetime NOT NULL,
  `fecha_inicio` datetime DEFAULT NULL,
  `fecha_fin` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_lobby` (`estado`,`tipo_apuesta`,`fecha_creacion`),
  KEY `idx_jugador1` (`id_jugador1`),
  KEY `idx_jugador2` (`id_jugador2`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_currencies` (
  `code` varchar(20) NOT NULL,
  `name` varchar(50) NOT NULL,
  `decimals` tinyint(4) NOT NULL DEFAULT 0,
  `tipo` enum('nacional','internacional') NOT NULL,
  `retirable_en` varchar(20) NOT NULL,
  `active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_ledger_entries` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `wallet_id` bigint(20) unsigned NOT NULL,
  `user_id` int(11) NOT NULL,
  `currency_code` varchar(20) NOT NULL,
  `amount` bigint(20) NOT NULL,
  `tipo` enum('deposit','withdraw','market_buy','market_sell','migration','fee','adjustment','spread','rebalance') NOT NULL,
  `reference_id` varchar(100) DEFAULT NULL,
  `metadata` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`metadata`)),
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_wallet` (`wallet_id`),
  KEY `idx_user_currency` (`user_id`,`currency_code`),
  KEY `idx_tipo` (`tipo`),
  KEY `idx_reference` (`reference_id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_qvapay_accounts` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `qvapay_username` varchar(100) DEFAULT NULL,
  `card_number` varchar(20) DEFAULT NULL,
  `card_holder` varchar(100) DEFAULT NULL,
  `verified` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_qvapay_deposits` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `admin_id` int(11) NOT NULL DEFAULT 1,
  `user_id` int(11) NOT NULL,
  `qvapay_uuid` varchar(36) NOT NULL,
  `amount_cup` decimal(12,2) NOT NULL,
  `amount_kyber` decimal(12,2) NOT NULL,
  `status` enum('pending','paid','expired','failed') NOT NULL DEFAULT 'pending',
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `paid_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_qvapay_uuid` (`qvapay_uuid`),
  KEY `idx_user_status` (`user_id`,`status`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_qvapay_webhook_log` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `event_type` varchar(64) NOT NULL,
  `qvapay_uuid` varchar(36) NOT NULL,
  `signature` varchar(255) DEFAULT NULL,
  `valid` tinyint(1) NOT NULL DEFAULT 0,
  `payload` longtext DEFAULT NULL,
  `received_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_uuid_event` (`qvapay_uuid`,`event_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_qvapay_withdrawals` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `withdraw_id` bigint(20) NOT NULL,
  `qvapay_transaction_id` varchar(36) DEFAULT NULL,
  `method` enum('transfer','card','unknown') NOT NULL DEFAULT 'unknown',
  `amount_cup` decimal(12,2) NOT NULL,
  `status` enum('pending','sent','completed','failed') NOT NULL DEFAULT 'pending',
  `error_message` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_withdraw` (`withdraw_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_rebalance_events` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `admin_id` int(11) NOT NULL,
  `from_currency` varchar(20) NOT NULL,
  `to_currency` varchar(20) NOT NULL,
  `amount_from` bigint(20) NOT NULL,
  `amount_to` bigint(20) NOT NULL,
  `note` text DEFAULT NULL,
  `created_at` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_referral_rewards` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `points_required` bigint(20) NOT NULL DEFAULT 0,
  `reward_metal` bigint(20) NOT NULL DEFAULT 0,
  `reward_crystal` bigint(20) NOT NULL DEFAULT 0,
  `reward_deuterium` bigint(20) NOT NULL DEFAULT 0,
  `reward_ntx20` bigint(20) NOT NULL DEFAULT 0,
  `reward_darkmatter` bigint(20) NOT NULL DEFAULT 0,
  `reward_cont_generic` int(11) NOT NULL DEFAULT 0,
  `reward_box_common` int(11) NOT NULL DEFAULT 0,
  `reward_box_rare` int(11) NOT NULL DEFAULT 0,
  `reward_box_legendary` int(11) NOT NULL DEFAULT 0,
  `is_permanent` tinyint(1) NOT NULL DEFAULT 1,
  `start_time` int(11) NOT NULL DEFAULT 0,
  `end_time` int(11) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_referral_rewards_history` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `reward_id` int(11) NOT NULL,
  `inviter_id` int(11) NOT NULL,
  `invited_id` int(11) NOT NULL,
  `claim_date` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_telegram_links` (
  `telegram_id` bigint(20) NOT NULL,
  `game_id` int(11) NOT NULL,
  PRIMARY KEY (`telegram_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_wallets` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `currency_code` varchar(20) NOT NULL,
  `balance_juego` bigint(20) NOT NULL DEFAULT 0,
  `balance_retirable` bigint(20) NOT NULL DEFAULT 0,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_user_currency` (`user_id`,`currency_code`),
  KEY `idx_currency` (`currency_code`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_withdraw_requests` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `currency_code` varchar(20) NOT NULL,
  `amount` bigint(20) NOT NULL,
  `method` enum('CUP_BANK','QUSD_QVAPAY') NOT NULL,
  `status` enum('pending','accepted','processing','completed','rejected','cancelled','expired') NOT NULL DEFAULT 'pending',
  `admin_id` int(11) DEFAULT NULL,
  `external_uuid` varchar(100) DEFAULT NULL,
  `external_status` varchar(50) DEFAULT NULL,
  `error_message` text DEFAULT NULL,
  `metadata` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`metadata`)),
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `accepted_at` datetime DEFAULT NULL,
  `completed_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user` (`user_id`),
  KEY `idx_status` (`status`),
  KEY `idx_currency` (`currency_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_sugerencias` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `descripcion` text NOT NULL,
  `estado` enum('pendiente','aceptada','rechazada','implementada') NOT NULL DEFAULT 'pendiente',
  `admin_id` int(10) unsigned DEFAULT NULL,
  `nota_admin` text DEFAULT NULL,
  `votos` int(10) unsigned NOT NULL DEFAULT 0,
  `fecha_creacion` int(10) unsigned NOT NULL,
  `fecha_cambio` int(10) unsigned DEFAULT NULL,
  `eliminada` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_user` (`user_id`),
  KEY `idx_estado` (`estado`),
  KEY `idx_votos` (`votos`),
  KEY `idx_fecha` (`fecha_creacion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_sugerencias_comentarios` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `sugerencia_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `comentario` text NOT NULL,
  `fecha` int(10) unsigned NOT NULL,
  `eliminado` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_sugerencia` (`sugerencia_id`),
  KEY `idx_user` (`user_id`),
  KEY `idx_fecha` (`fecha`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_sugerencias_log` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `sugerencia_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `admin_id` int(10) unsigned DEFAULT NULL,
  `accion` varchar(30) NOT NULL,
  `detalle` text DEFAULT NULL,
  `ip` varchar(45) DEFAULT NULL,
  `fecha` int(10) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_sugerencia` (`sugerencia_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_sugerencias_votos` (
  `sugerencia_id` int(10) unsigned NOT NULL,
  `user_id` int(10) unsigned NOT NULL,
  `fecha` int(10) unsigned NOT NULL,
  PRIMARY KEY (`sugerencia_id`,`user_id`),
  KEY `idx_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_unicode_ci;

CREATE TABLE IF NOT EXISTS `uni1_trader_daily` (
  `user_id` int(11) unsigned NOT NULL,
  `fecha` date NOT NULL,
  `recurso` varchar(20) NOT NULL,
  `cantidad` bigint(20) NOT NULL DEFAULT 0,
  PRIMARY KEY (`user_id`,`fecha`,`recurso`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `uni1_user_race_talent_points` (
  `user_id` int(11) NOT NULL,
  `available_points` int(11) NOT NULL DEFAULT 0,
  `progress` int(11) NOT NULL DEFAULT 0,
  `total_earned` int(11) NOT NULL DEFAULT 0,
  `updated_at` int(11) NOT NULL,
  PRIMARY KEY (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


-- ═══════════════════════════════════════════════════════════════
-- 4) SISTEMA WAR 3D COMPLETO (tienda, cartas, emblemas, canjes,
--    bonos, escudos, reporte 3D) — SOLO UNIVERSO 1
-- ═══════════════════════════════════════════════════════════════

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
ALTER TABLE `uni1_war_seasons`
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
ALTER TABLE `uni1_war_points`
  ADD COLUMN IF NOT EXISTS `monedas`      INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `peso_aporte`  INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `bajas_puntos` INT(11) NOT NULL DEFAULT 0;

-- ------------------------------------------------------------
-- 3) war_canjes: registro del canje de Puntos War por NTX-20
--    (una sola reclamación por jugador y temporada)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `uni1_war_canjes` (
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
CREATE TABLE IF NOT EXISTS `uni1_war_battle_results` (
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
CREATE TABLE IF NOT EXISTS `uni1_war_shop_items` (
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

CREATE TABLE IF NOT EXISTS `uni1_war_shop_compras` (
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
CREATE TABLE IF NOT EXISTS `uni1_war_escudos` (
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
CREATE TABLE IF NOT EXISTS `uni1_war_bonos` (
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
CREATE TABLE IF NOT EXISTS `uni1_war_cartas` (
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

CREATE TABLE IF NOT EXISTS `uni1_war_user_cartas` (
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
CREATE TABLE IF NOT EXISTS `uni1_war_emblemas` (
  `emblema_id` TINYINT(3) UNSIGNED NOT NULL,
  `imagen`     VARCHAR(80) NOT NULL,
  `activo`     TINYINT(1)  NOT NULL DEFAULT 1,
  PRIMARY KEY (`emblema_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `uni1_war_emblema_alianza` (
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
ALTER TABLE `uni1_bp_users`
  ADD COLUMN IF NOT EXISTS `claimed_war` TEXT NULL;
ALTER TABLE `uni1_bp_config`
  ADD COLUMN IF NOT EXISTS `war_season_id` INT(11) NOT NULL DEFAULT 0;

-- ------------------------------------------------------------
-- 8) Contenedores nuevos (cofres que también salen en el pase WAR)
-- ------------------------------------------------------------
ALTER TABLE `uni1_users_market`
  ADD COLUMN IF NOT EXISTS `box_estandar`   INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `box_reforzado`  INT(11) NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS `box_temporada`  INT(11) NOT NULL DEFAULT 0;

-- ------------------------------------------------------------
-- 9) SEEDS
-- ------------------------------------------------------------

-- 9a) Catálogo de la Tienda WAR (precios en Monedas de Guerra)
INSERT IGNORE INTO `uni1_war_shop_items`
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
INSERT IGNORE INTO `uni1_war_cartas`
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
INSERT IGNORE INTO `uni1_war_emblemas` (`emblema_id`, `imagen`, `activo`) VALUES
  (1,'emblemas/e01.svg',1),(2,'emblemas/e02.svg',1),(3,'emblemas/e03.svg',1),(4,'emblemas/e04.svg',1),
  (5,'emblemas/e05.svg',1),(6,'emblemas/e06.svg',1),(7,'emblemas/e07.svg',1),(8,'emblemas/e08.svg',1),
  (9,'emblemas/e09.svg',1),(10,'emblemas/e10.svg',1),(11,'emblemas/e11.svg',1),(12,'emblemas/e12.svg',1),
  (13,'emblemas/e13.svg',1),(14,'emblemas/e14.svg',1),(15,'emblemas/e15.svg',1),(16,'emblemas/e16.svg',1),
  (17,'emblemas/e17.svg',1),(18,'emblemas/e18.svg',1),(19,'emblemas/e19.svg',1),(20,'emblemas/e20.svg',1);

-- Fin de la migración WAR 3D.


-- ═══════════════════════════════════════════════════════════════
-- 5) EVENTOS DE ASTEROIDE (Asteroide Gigante + PVE, migration_19)
--    Solo la sección uni1: instalación desde 0 = 1 universo
-- ═══════════════════════════════════════════════════════════════

-- ╔════════════════════════════════════════════════════════════╗
-- ║  UNI1                                                      ║
-- ╚════════════════════════════════════════════════════════════╝

-- EVENTO 1: configuración del Asteroide Gigante
CREATE TABLE IF NOT EXISTS `uni1_asteroid_giant` (
  `id`              INT(11) NOT NULL DEFAULT 1,
  `enabled`         TINYINT(1) NOT NULL DEFAULT 1,
  `interval_days`   INT(11) NOT NULL DEFAULT 16,
  `duration_days`   INT(11) NOT NULL DEFAULT 7,
  `min_metal`       BIGINT(20) NOT NULL DEFAULT 5000000,
  `max_metal`       BIGINT(20) NOT NULL DEFAULT 50000000,
  `crystal_pct_min` INT(11) NOT NULL DEFAULT 60,
  `crystal_pct_max` INT(11) NOT NULL DEFAULT 90,
  `deut_pct_min`    INT(11) NOT NULL DEFAULT 20,
  `deut_pct_max`    INT(11) NOT NULL DEFAULT 40,
  `bonus_percent`   INT(11) NOT NULL DEFAULT 50,
  `drop_chance`     INT(11) NOT NULL DEFAULT 25,
  `drop_min`        INT(11) NOT NULL DEFAULT 100,
  `drop_max`        INT(11) NOT NULL DEFAULT 1000,
  `next_spawn_at`   INT(11) NOT NULL DEFAULT 0,
  `last_spawn_at`   INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- EVENTO 1: el asteroide gigante activo
CREATE TABLE IF NOT EXISTS `uni1_asteroid_giant_spawn` (
  `id`          INT(11) NOT NULL AUTO_INCREMENT,
  `galaxy`      INT(11) NOT NULL DEFAULT 0,
  `system`      INT(11) NOT NULL DEFAULT 0,
  `planet`      INT(11) NOT NULL DEFAULT 0,
  `metal`       BIGINT(20) NOT NULL DEFAULT 0,
  `crystal`     BIGINT(20) NOT NULL DEFAULT 0,
  `deuterium`   BIGINT(20) NOT NULL DEFAULT 0,
  `drop_type`   VARCHAR(12) NOT NULL DEFAULT '',
  `drop_amount` INT(11) NOT NULL DEFAULT 0,
  `spawn_time`  INT(11) NOT NULL DEFAULT 0,
  `expires_at`  INT(11) NOT NULL DEFAULT 0,
  `claimed_by`  INT(11) NOT NULL DEFAULT 0,
  `claimed_at`  INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `coords` (`galaxy`, `system`, `planet`),
  KEY `expires_at` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

INSERT INTO `uni1_asteroid_giant` (`id`, `enabled`, `interval_days`, `duration_days`, `min_metal`, `max_metal`, `crystal_pct_min`, `crystal_pct_max`, `deut_pct_min`, `deut_pct_max`, `bonus_percent`, `drop_chance`, `drop_min`, `drop_max`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 16, 7, 5000000, 50000000, 60, 90, 20, 40, 50, 25, 100, 1000, 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni1_asteroid_giant` WHERE `id` = 1);

-- EVENTO 2: configuración del Asteroide PVE
CREATE TABLE IF NOT EXISTS `uni1_asteroid_pve` (
  `id`               INT(11) NOT NULL DEFAULT 1,
  `enabled`          TINYINT(1) NOT NULL DEFAULT 1,
  `interval_days`    INT(11) NOT NULL DEFAULT 3,
  `duration_hours`   INT(11) NOT NULL DEFAULT 48,
  `max_simultaneous` INT(11) NOT NULL DEFAULT 3,
  `pve_galaxies`     VARCHAR(100) NOT NULL DEFAULT '5,6',
  `min_metal`        BIGINT(20) NOT NULL DEFAULT 10000000,
  `max_metal`        BIGINT(20) NOT NULL DEFAULT 80000000,
  `bonus_percent`    INT(11) NOT NULL DEFAULT 100,
  `guaranteed_drop`  TINYINT(1) NOT NULL DEFAULT 1,
  `npc_regen_hours`  INT(11) NOT NULL DEFAULT 2,
  `npc_regen_percent` INT(11) NOT NULL DEFAULT 50,
  `npc_tech_attack`  INT(11) NOT NULL DEFAULT 8,
  `npc_tech_shield`  INT(11) NOT NULL DEFAULT 8,
  `npc_tech_armor`   INT(11) NOT NULL DEFAULT 8,
  `fleet_easy`       TEXT NULL,
  `fleet_medium`     TEXT NULL,
  `fleet_hard`       TEXT NULL,
  `next_spawn_at`    INT(11) NOT NULL DEFAULT 0,
  `last_spawn_at`    INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- EVENTO 2: los asteroides PVE activos
CREATE TABLE IF NOT EXISTS `uni1_asteroid_pve_spawn` (
  `id`              INT(11) NOT NULL AUTO_INCREMENT,
  `galaxy`          INT(11) NOT NULL DEFAULT 0,
  `system`          INT(11) NOT NULL DEFAULT 0,
  `planet`          INT(11) NOT NULL DEFAULT 0,
  `ghost_user_id`   INT(11) NOT NULL DEFAULT 0,
  `ghost_planet_id` INT(11) NOT NULL DEFAULT 0,
  `fleet_level`     VARCHAR(10) NOT NULL DEFAULT 'easy',
  `npc_fleet_orig`  TEXT NULL,
  `npc_defeated`    TINYINT(1) NOT NULL DEFAULT 0,
  `npc_regen_at`    INT(11) NOT NULL DEFAULT 0,
  `metal`           BIGINT(20) NOT NULL DEFAULT 0,
  `crystal`         BIGINT(20) NOT NULL DEFAULT 0,
  `deuterium`       BIGINT(20) NOT NULL DEFAULT 0,
  `spawn_time`      INT(11) NOT NULL DEFAULT 0,
  `expires_at`      INT(11) NOT NULL DEFAULT 0,
  `claimed_by`      INT(11) NOT NULL DEFAULT 0,
  `claimed_at`      INT(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `coords` (`galaxy`, `system`, `planet`),
  KEY `ghost_planet_id` (`ghost_planet_id`),
  KEY `expires_at` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

INSERT INTO `uni1_asteroid_pve` (`id`, `enabled`, `interval_days`, `duration_hours`, `max_simultaneous`, `pve_galaxies`, `min_metal`, `max_metal`, `bonus_percent`, `guaranteed_drop`, `npc_regen_hours`, `npc_regen_percent`, `npc_tech_attack`, `npc_tech_shield`, `npc_tech_armor`, `fleet_easy`, `fleet_medium`, `fleet_hard`, `next_spawn_at`, `last_spawn_at`)
SELECT 1, 1, 3, 48, 3, '5,6', 10000000, 80000000, 100, 1, 2, 50, 8, 8, 8,
       '204:500;205:200;206:100',
       '204:1500;205:800;206:400;207:100',
       '204:5000;205:2500;206:1500;207:500;215:200;213:100', 0, 0 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni1_asteroid_pve` WHERE `id` = 1);
