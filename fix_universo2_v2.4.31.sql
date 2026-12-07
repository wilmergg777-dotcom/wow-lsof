-- ═══════════════════════════════════════════════════════════════════════
-- AstroIO v2.4.31 — FIX BASE DE DATOS UNIVERSO 2 (uni2_)
-- Generado comparando uni1 (referencia, 100% OK) contra uni2.
-- NO contiene datos de usuario: solo estructura + configuracion del sistema.
-- Importar en la MISMA base de datos (xnova_db) con phpMyAdmin.
-- Es seguro re-ejecutarlo (usa IF NOT EXISTS / INSERT de ids especificos).
-- ═══════════════════════════════════════════════════════════════════════

-- ─── A) TABLAS QUE EXISTIAN EN UNI1 Y FALTABAN EN UNI2 (3) ───
CREATE TABLE IF NOT EXISTS `uni2_sugerencias_comentarios` (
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
CREATE TABLE IF NOT EXISTS `uni2_events_backup_v1` (
  `event_id` int(11) NOT NULL DEFAULT 0,
  `event_name` varchar(80) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_desc` text CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_icon` varchar(10) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_color` varchar(10) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL DEFAULT '#00ccff',
  `event_type` varchar(30) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_target_value` int(11) NOT NULL DEFAULT 0,
  `reward_type` varchar(20) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `reward_value` int(11) NOT NULL DEFAULT 0,
  `event_class` enum('daily','weekly','elite','admin') CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL DEFAULT 'admin',
  `start_date` int(11) NOT NULL DEFAULT 0,
  `end_date` int(11) NOT NULL DEFAULT 0,
  `active` tinyint(1) NOT NULL DEFAULT 1,
  `created_by` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
CREATE TABLE IF NOT EXISTS `uni2_events_backup_v12` (
  `event_id` int(11) NOT NULL DEFAULT 0,
  `event_name` varchar(80) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_desc` text CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_icon` varchar(10) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_color` varchar(10) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL DEFAULT '#00ccff',
  `event_type` varchar(30) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `event_target_value` int(11) NOT NULL DEFAULT 0,
  `reward_type` varchar(20) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `reward_value` int(11) NOT NULL DEFAULT 0,
  `event_class` enum('daily','weekly','elite','admin') CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL DEFAULT 'admin',
  `start_date` int(11) NOT NULL DEFAULT 0,
  `end_date` int(11) NOT NULL DEFAULT 0,
  `active` tinyint(1) NOT NULL DEFAULT 1,
  `created_by` int(11) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ─── B) COLUMNAS FALTANTES EN uni2_users (avatar, norio, germanio, talentos) ───
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `avatar` varchar(255) NOT NULL DEFAULT '';
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `norium` double NOT NULL DEFAULT 0;
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `norium_proc_tech` tinyint(3) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `germanium_proc_tech` tinyint(3) unsigned NOT NULL DEFAULT 0;
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `race_talent_points` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'Puntos de talento de raza GANADOS (0-11)';
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `race_talent_daily_points` tinyint(3) unsigned NOT NULL DEFAULT 0 COMMENT 'Puntos ganados hoy';
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `race_talent_daily_date` date DEFAULT NULL COMMENT 'Ultimo dia del reset diario';
ALTER TABLE `uni2_users` ADD COLUMN IF NOT EXISTS `heavy_plasma_unlocked` tinyint(1) NOT NULL DEFAULT 0;
ALTER TABLE `uni2_users` MODIFY `country` varchar(100) DEFAULT NULL;

-- ─── C) uni2_planets: norio/norio_max sin UNSIGNED (igual que uni1, admite negativos) ───
ALTER TABLE `uni2_planets` MODIFY `norium` double NOT NULL DEFAULT 0;
ALTER TABLE `uni2_planets` MODIFY `norium_max` double NOT NULL DEFAULT 0;

-- ─── D) RIFAS: enum con NORIUM y GERMANIUM (sistema de monedas nuevo) ───
ALTER TABLE `uni2_raffles` MODIFY `moneda` enum('metal','crystal','deuterium','darkmatter','ntx20','norium','germanium') NOT NULL DEFAULT 'ntx20';
ALTER TABLE `uni2_raffle_prizes` MODIFY `tipo` enum('metal','crystal','deuterium','darkmatter','ntx20','nave','defensa','vip','pase','norium','germanium') NOT NULL DEFAULT 'metal';
ALTER TABLE `uni2_raffle_tickets` MODIFY `moneda_pagada` enum('metal','crystal','deuterium','darkmatter','ntx20','untx20','norium','germanium') NOT NULL DEFAULT 'ntx20';

-- ─── E) CLAVES FORANEAS (tablas vacias en uni2 → sin riesgo). Nombres unicos fk_u2_ ───
ALTER TABLE `uni2_clima_planeta` ADD CONSTRAINT `fk_u2_clima_planeta_clima` FOREIGN KEY (`clima_id`) REFERENCES `uni2_climas` (`id`);
ALTER TABLE `uni2_clima_planeta` ADD CONSTRAINT `fk_u2_clima_planeta_previsto` FOREIGN KEY (`clima_previsto_id`) REFERENCES `uni2_climas` (`id`) ON DELETE SET NULL;
ALTER TABLE `uni2_ledger_entries` ADD CONSTRAINT `fk_u2_ledger_wallet` FOREIGN KEY (`wallet_id`) REFERENCES `uni2_wallets` (`id`);
ALTER TABLE `uni2_wallets` ADD CONSTRAINT `fk_u2_wallet_currency` FOREIGN KEY (`currency_code`) REFERENCES `uni2_currencies` (`code`);
ALTER TABLE `uni2_withdraw_requests` ADD CONSTRAINT `fk_u2_withdraw_currency` FOREIGN KEY (`currency_code`) REFERENCES `uni2_currencies` (`code`);

-- ─── F) NOTICIAS que faltaban en uni2 (7 publicaciones de uni1) ───
INSERT INTO `uni2_news` (`id`, `user`, `date`, `title`, `text`) VALUES
(19,'Angigg',1795441525,'🎄✨ ¡Querida comunidad de AstroIO! ✨🎄','Nos complace anunciar que a partir del 1 de diciembre dará inicio nuestro esperado Festival de Navidad, un evento especial en el que tendremos numerosas actividades, sorpresas y eventos planificados para toda la comunidad. \nDurante las próximas semanas iremos compartiendo más información sobre cada una de las actividades, recompensas y novedades que estamos preparando para ustedes. 🎉\nAdemás, queremos informarles que actualmente nos encontramos trabajando en una nueva versión de AstroIO, la cual representará una renovación completa del proyecto. Esta actualización incluirá:\n Un rediseño visual completo.\n Nuevas mecánicas de juego.\n Mejoras generales de rendimiento.\n Actualización de la APK.\n Nuevo Launcher mejorado.\n Múltiples sistemas y características renovadas.\nNuestro objetivo es ofrecer una experiencia mucho más moderna, estable y completa. Por esta razón, hemos decidido enfocar todos nuestros esfuerzos en el desarrollo de esta nueva versión hasta que se encuentre totalmente terminada y pulida.\nDebido a ello, durante este período reduciremos la aplicación de nuevas actualizaciones en el servidor actual, ya que todo nuestro equipo estará concentrado en finalizar esta gran renovación.\nNo se preocupen, el proyecto sigue avanzando y en ningún momento se detendrá. Mientras continuamos el desarrollo, seguiremos realizando eventos, promociones y actividades para mantener la diversión activa dentro de AstroIO. \nGracias por acompañarnos y seguir formando parte de esta aventura. ¡Lo mejor está por llegar!'),
(20,'Angigg',1795544398,'🚧 Andrómeda — FUERA DE LÍNEA 🚧','Comandantes:\nEl universo Andrómeda se encuentra temporalmente fuera de línea debido a que estamos realizando importantes trabajos de desarrollo, configuración y balance del servidor.\nActualmente nos encontramos aplicando ajustes y mejoras que requieren tener el universo desconectado para garantizar una implementación correcta y estable.\n⏳ Tiempo estimado de mantenimiento: 48 horas.\nDurante este período, Andrómeda no estará disponible para jugar.\n📢 Os recomendamos permanecer atentos a nuestros canales oficiales, donde iremos informando sobre el progreso de los trabajos y cualquier novedad relacionada con la reapertura del servidor.\nAndrómeda se está forjando.\n— Equipo de AstroIO'),
(21,'Angigg',1795895487,'🎄📢 ¡Atención, comunidad! 📢🎄','A partir del día 1 y hasta el día 30 comienza el Festival de Navidad. Nuestro proyecto no se quedará sin hacer nada en este evento especial: tendremos nuevos juegos disponibles y también estará disponible nuestro antiguo minijuego Topo con diseño navideño. Además de todos los cambios que hemos realizado, tenemos más sorpresas que en este momento se están programando para convertir nuestro universo Andrómeda en el mejor xnova OGame.'),
(22,'Angigg',1796066452,'🎄✨ ¡Atención, comunidad de AstroIO Universos Andromeda 🎄✨','Queremos anunciarles que a partir de mañana, 1 de diciembre, y hasta el 30 de diciembre, comienza nuestro Festival de Navidad. 🎄✨\n\nEsperamos que disfruten de todo lo que hemos planificado para esta gran primera temporada navideña en nuestro universo Andromeda.\n\n¡Gracias por ser parte de esta comunidad y que comience la magia navideña! 🌌🎁\n\n— AstroIO Universos Andromeda'),
(23,'Angigg',1796067525,'📣 Aviso navideño — Ya activo en el servidor 🎄','AstroIO Universos Andromeda informa que los cambios especiales de Navidad ya están activos durante el Festival de Navidad (1–30 de diciembre).\nMultiplicadores aplicados ahora:\nVelocidad general: 3\nVelocidad de flotas: 4\nVelocidad de producción: 3\nse_storage_producion_speed: 2\nFactor-Expedición: 3\nFactor-Energía: 3\n💡 Se aceptan decimales (ej.: 1.5 = +50%). El multiplicador debe ser &gt; 0.\n¡Disfruten esta primera temporada navideña en el universo Andromeda! 🌌🎁\n— Administración de AstroIO Universos Andromeda'),
(24,'Angigg',1796146765,'🎄 ¡AVISO NAVIDEÑO! 🎄','Gente, les dejamos el estado actual:\n🎟️ RIFAS\nHay 2 rifas activas en este momento. Todavía pueden comprar\nboleto (máximo 1 por jugador). Los ganadores se anuncian acá\ny los premios se acreditan automáticamente.\n🎮 MINI JUEGO DE NAVIDAD\n¡Ya activamos el PRIMER mini juego de Navidad! 🎅\nEstá disponible desde ahora y lo pueden jugar.\n⏰ PRÓXIMAMENTE\nEn el horario de la mañana vamos a activar el SEGUNDO\nmini juego de Navidad. Les avisamos acá cuando esté listo.\n¡Vayan entrando y mucha suerte! 🍀'),
(25,'Angigg',1796213993,'📢 ¡Atención, comunidad! 🎄✨','Ya está activo el nuevo mini juego de memorias navideñas por Nandai 🎅🧠🎁. ¡Anímense a participar y poner a prueba su memoria! 🎮❄️\nEsperamos que todos estos eventos sean de su agrado. ¡Gracias por ser parte! 💚❤️');

-- ─── G) RIFAS y PREMIOS creados en uni1 y faltantes en uni2 (sin ganadores: solo los que faltan) ───
INSERT INTO `uni2_raffles` (`id`, `titulo`, `descripcion`, `moneda`, `precio_boleto`, `max_boletos`, `boletos_vendidos`, `cantidad_lugares`, `duracion`, `estado`, `ganador_id`, `boleto_ganador`, `semilla`, `hash_verificacion`, `fecha_inicio`, `fecha_fin`, `fecha_sorteo`, `creado_por`) VALUES
(11,'Rifa Estelar','','metal',100,35,1,4,'7d','finalizado',NULL,NULL,NULL,NULL,1796057840,1796662640,1796144035,3),
(12,'Rifa Navideña AstroIO','','metal',500,35,0,1,'7d','finalizado',NULL,NULL,NULL,NULL,1796144172,1796748972,1796144872,3),
(13,'Rifa Navideña AstroIO','','metal',500,35,4,1,'7d','activo',NULL,NULL,NULL,NULL,1796144861,1796749661,NULL,3),
(14,'Rifa Navideña 2 AstroIO','','darkmatter',100,35,0,3,'15d','finalizado',NULL,NULL,NULL,NULL,1796145899,1797441899,1796146300,3),
(15,'Rifa Navideña 2 AstroIO','','darkmatter',100,35,3,2,'7d','activo',NULL,NULL,NULL,NULL,1796146353,1796751153,NULL,3);

INSERT INTO `uni2_raffle_prizes` (`id`, `raffle_id`, `orden`, `tipo`, `subtipo`, `cantidad`, `ganador_id`, `boleto_ganador`, `fecha_entrega`, `lugar`) VALUES
(29,13,1,'metal',0,60000,NULL,NULL,NULL,1),
(30,13,2,'metal',0,30000,NULL,NULL,NULL,1),
(31,13,3,'metal',0,20000,NULL,NULL,NULL,1),
(32,15,1,'norium',0,2000,NULL,NULL,NULL,1),
(33,15,2,'germanium',0,1000,NULL,NULL,NULL,2);

-- ─── H) ROTACION DIARIA DE FACciones: fechas 2026-11-24 a 2026-12-04 (30 filas) ───
INSERT INTO `uni2_faction_daily_rotation` (`id`, `faction_id`, `mission_id`, `rotation_date`) VALUES
(38,1,2,'2026-11-24'),
(39,2,40,'2026-11-24'),
(40,3,68,'2026-11-24'),
(41,4,133,'2026-11-24'),
(42,5,161,'2026-11-24'),
(43,6,190,'2026-11-24'),
(44,1,2,'2026-11-25'),
(45,2,42,'2026-11-25'),
(46,3,80,'2026-11-25'),
(47,4,132,'2026-11-25'),
(48,5,166,'2026-11-25'),
(49,6,197,'2026-11-25'),
(50,1,16,'2026-11-26'),
(51,2,49,'2026-11-26'),
(52,3,80,'2026-11-26'),
(53,4,129,'2026-11-26'),
(54,5,162,'2026-11-26'),
(55,6,190,'2026-11-26'),
(56,1,1,'2026-12-03'),
(57,2,40,'2026-12-03'),
(58,3,72,'2026-12-03'),
(59,4,132,'2026-12-03'),
(60,5,161,'2026-12-03'),
(61,6,200,'2026-12-03'),
(62,1,17,'2026-12-04'),
(63,2,40,'2026-12-04'),
(64,3,70,'2026-12-04'),
(65,4,124,'2026-12-04'),
(66,5,151,'2026-12-04'),
(67,6,200,'2026-12-04');

-- ─── I) VERSION DE BASE DE DATOS: uni2 debe quedar en 4 (si no, el juego redirige al instalador) ───
UPDATE `uni2_system` SET `dbVersion` = 4;

-- ─── J) LOTE ANTERIOR (migration_20) aplicado tambien a uni2 ───
-- minijuego memoria navideña a 35 segundos
UPDATE `uni2_gamedu_config` SET `config_value` = '35' WHERE `config_key` = 'navidad_duration' AND `config_value` <> '35';
-- requisito del Cañón de Plasma Pesado: Tecnología de Plasma nivel 12
INSERT INTO `uni2_vars_requriements` (`elementID`, `requireID`, `requireLevel`)
SELECT 416, 122, 12 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `uni2_vars_requriements` x WHERE x.elementID = 416 AND x.requireID = 122);
-- fuego rapido contra el Taladrador de Norio (234): mismo set que contra el Satélite Solar (212)
INSERT INTO `uni2_vars_rapidfire` (`elementID`, `rapidfireID`, `shoots`)
SELECT t.a, t.b, t.c FROM (
  SELECT 202, 234, 5,
  SELECT 203, 234, 5,
  SELECT 204, 234, 5,
  SELECT 205, 234, 5,
  SELECT 206, 234, 5,
  SELECT 207, 234, 5,
  SELECT 208, 234, 5,
  SELECT 209, 234, 5,
  SELECT 211, 234, 5,
  SELECT 213, 234, 5,
  SELECT 214, 234, 1250,
  SELECT 215, 234, 5,
  SELECT 216, 234, 1250,
  SELECT 217, 234, 5,
  SELECT 218, 234, 1250,
  SELECT 219, 234, 5,
  SELECT 220, 234, 5,
  SELECT 221, 234, 2500,
  SELECT 222, 234, 1250,
  SELECT 223, 234, 6,
  SELECT 224, 234, 6
) t
WHERE NOT EXISTS (SELECT 1 FROM `uni2_vars_rapidfire` x WHERE x.elementID = t.a AND x.rapidfireID = 234);
-- versión visible del juego en uni2
UPDATE `uni2_config` SET `VERSION` = '2.4.31';

-- FIN DEL FIX UNIVERSO 2
