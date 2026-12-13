-- ============================================================
-- RoyalBet — Esquema COMPLETO de base de datos (MySQL)
-- Moneda del sistema: NTX-20 (balance_ntx)
-- Ejecutar: mysql -u root -p < init_db.sql
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(30) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    unique_id VARCHAR(10) UNIQUE,
    referred_by INT,
    avatar_url VARCHAR(255) DEFAULT NULL,
    discord_id VARCHAR(50) DEFAULT NULL,
    is_blocked TINYINT(1) DEFAULT 0,
    pay_pin VARCHAR(255) DEFAULT NULL,
    pay_pin_enabled TINYINT(1) DEFAULT 0,
    pin_changed_at TIMESTAMP NULL,
    email_changed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_referred (referred_by),
    INDEX idx_users_discord (discord_id)
);

CREATE TABLE IF NOT EXISTS wallets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    balance_ntx DECIMAL(18,2) DEFAULT 0,
    balance_locked DECIMAL(18,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Reserva bancaria central del proyecto
CREATE TABLE IF NOT EXISTS bank_reserves (
    id INT AUTO_INCREMENT PRIMARY KEY,
    balance_ntx DECIMAL(18,2) DEFAULT 0
);
INSERT IGNORE INTO bank_reserves (id, balance_ntx) VALUES (1, 0);

-- Reservas por moneda (esquema original, se mantiene por compatibilidad)
CREATE TABLE IF NOT EXISTS reserves (
    id INT AUTO_INCREMENT PRIMARY KEY,
    currency VARCHAR(20) DEFAULT 'NTX20',
    balance_jugadores BIGINT DEFAULT 0,
    balance_proyecto BIGINT DEFAULT 0,
    balance_clubes BIGINT DEFAULT 0
);
INSERT IGNORE INTO reserves (id, currency) VALUES (1, 'NTX20');

-- Sesiones activas (cerrar sesion desde otro dispositivo / limpieza horaria)
CREATE TABLE IF NOT EXISTS active_sessions (
    user_id INT NOT NULL PRIMARY KEY,
    token_hash CHAR(64) NOT NULL,
    expires_at DATETIME NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_sessions_expires (expires_at)
);

-- Mesas activas por jugador (regla: max 2 mesas simultaneas)
CREATE TABLE IF NOT EXISTS active_player_tables (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    table_id VARCHAR(80) NOT NULL,
    socket_id VARCHAR(80) NOT NULL,
    server_type VARCHAR(20) DEFAULT 'real',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_table (user_id, table_id),
    INDEX idx_apt_user (user_id)
);

-- IPs de confianza por usuario (verificacion por codigo al cambiar de IP)
CREATE TABLE IF NOT EXISTS user_trusted_ips (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    ip_address VARCHAR(64) NOT NULL,
    last_used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_ip (user_id, ip_address)
);

-- Codigos de verificacion de login por IP nueva
CREATE TABLE IF NOT EXISTS user_verification_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    code VARCHAR(10) NOT NULL,
    ip_address VARCHAR(64),
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_uvc_user (user_id)
);

-- Codigos de recuperacion de contrasena
CREATE TABLE IF NOT EXISTS password_reset_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    code VARCHAR(10) NOT NULL,
    used TINYINT(1) DEFAULT 0,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_prc_user (user_id)
);

-- Codigos de verificacion para retiros (con PIN/2FA de retiro)
CREATE TABLE IF NOT EXISTS withdraw_verification_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    code VARCHAR(10) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_wvc_user (user_id)
);

-- Codigos de verificacion para transferencias
CREATE TABLE IF NOT EXISTS transfer_verification_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    code VARCHAR(10) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tvc_user (user_id)
);

-- Historial de manos jugadas (centro de actividades)
CREATE TABLE IF NOT EXISTS game_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    table_id VARCHAR(80),
    amount_won DECIMAL(18,2) DEFAULT 0,
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_gh_user (user_id, played_at)
);

-- Referidos: ganancias por rake 25/75 (porcentaje configurable en wallet_settings)
CREATE TABLE IF NOT EXISTS referral_earnings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    referrer_id INT NOT NULL,
    referred_id INT NOT NULL,
    amount DECIMAL(18,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_re_referrer (referrer_id, status)
);

-- Reclamos de ganancias de referidos
CREATE TABLE IF NOT EXISTS referral_claims (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount DECIMAL(18,2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_rc_user (user_id)
);

-- 🔥 LEDGER AUDITABLE DEL RAKE: cada reparto de porcentajes queda registrado.
-- source: 'cash' (rake de mesas) | 'tournament' (comisión de inscripción)
CREATE TABLE IF NOT EXISTS rake_ledger (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source VARCHAR(20) NOT NULL DEFAULT 'cash',
    table_id VARCHAR(80),
    hand_number INT NULL,
    winner_user_id INT NULL,
    rake_amount DECIMAL(18,2) NOT NULL DEFAULT 0,
    referral_share DECIMAL(18,2) NOT NULL DEFAULT 0,
    project_share DECIMAL(18,2) NOT NULL DEFAULT 0,
    referrer_id INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_rl_source (source, created_at),
    INDEX idx_rl_winner (winner_user_id),
    INDEX idx_rl_referrer (referrer_id)
);

-- 🔥 MOVIMIENTOS DE FONDOS (recogidas del fondo del proyecto, etc.)
CREATE TABLE IF NOT EXISTS fund_movements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fund VARCHAR(20) NOT NULL DEFAULT 'project',   -- project | referrals
    type VARCHAR(10) NOT NULL DEFAULT 'in',        -- in | out
    amount DECIMAL(18,2) NOT NULL DEFAULT 0,
    description VARCHAR(255),
    admin_id INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_fm_fund (fund, created_at)
);

-- 🔥 COMPRAS DE FICHAS (buy-ins): permiten reembolsar SOLO buy-ins reales
-- y evitan que /poker/cash-out pueda acreditar dinero arbitrario.
CREATE TABLE IF NOT EXISTS poker_buys (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    table_id VARCHAR(80) NOT NULL,
    amount DECIMAL(18,2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'paid',    -- paid | refunded
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_pb_user (user_id, status, created_at)
);

-- 🔥 INSCRIPCIONES DE TORNEOS (auditoría/persistencia de entradas pagadas)
CREATE TABLE IF NOT EXISTS tournament_registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    game_id VARCHAR(80) NOT NULL,
    user_id INT NOT NULL,
    entry_amount DECIMAL(18,2) NOT NULL DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'paid',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_tr_game_user (game_id, user_id),
    INDEX idx_tr_user (user_id)
);

-- Transferencias entre usuarios
CREATE TABLE IF NOT EXISTS transfers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    amount_ntx DECIMAL(18,2) NOT NULL,
    status VARCHAR(20) DEFAULT 'approved',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tr_sender (sender_id),
    INDEX idx_tr_receiver (receiver_id)
);

-- Solicitudes de deposito (CUP)
CREATE TABLE IF NOT EXISTS deposit_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount_cup DECIMAL(18,2) NOT NULL,
    transaction_id VARCHAR(120),
    status VARCHAR(20) DEFAULT 'pending',
    admin_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP NULL,
    INDEX idx_dr_user (user_id, status)
);

-- Solicitudes de retiro (NTX-20)
CREATE TABLE IF NOT EXISTS withdraw_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    amount_ntx DECIMAL(18,2) NOT NULL,
    card_number VARCHAR(40),
    holder_name VARCHAR(100),
    bank_name VARCHAR(100),
    phone VARCHAR(30),
    status VARCHAR(20) DEFAULT 'pending',
    admin_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP NULL,
    INDEX idx_wr_user (user_id, status)
);

-- Cuentas bancarias guardadas del usuario
CREATE TABLE IF NOT EXISTS bank_accounts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    card_number VARCHAR(40) NOT NULL,
    phone VARCHAR(30),
    holder_name VARCHAR(100),
    bank_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ba_user (user_id)
);

-- Balances de administradores (billetera admin)
CREATE TABLE IF NOT EXISTS admin_balances (
    id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NOT NULL UNIQUE,
    total_recibido DECIMAL(18,2) DEFAULT 0,
    total_retirado DECIMAL(18,2) DEFAULT 0,
    fondo DECIMAL(18,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Notificaciones in-app (buzon)
CREATE TABLE IF NOT EXISTS user_notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(150),
    message TEXT,
    type VARCHAR(30) DEFAULT 'info',
    metadata JSON,
    is_read TINYINT(1) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_un_user (user_id, is_read)
);

-- Configuracion SMTP (panel admin)
CREATE TABLE IF NOT EXISTS smtp_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    smtp_host VARCHAR(150),
    smtp_port INT DEFAULT 587,
    smtp_user VARCHAR(150),
    smtp_pass VARCHAR(150),
    smtp_from_email VARCHAR(150),
    smtp_from_name VARCHAR(100) DEFAULT 'RoyalBet',
    smtp_secure TINYINT(1) DEFAULT 0
);
INSERT IGNORE INTO smtp_config (id) VALUES (1);

-- Configuracion del servidor (Discord OAuth, etc.)
CREATE TABLE IF NOT EXISTS server_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    discord_client_id VARCHAR(80),
    discord_client_secret VARCHAR(120),
    discord_redirect_uri VARCHAR(255)
);
INSERT IGNORE INTO server_config (id) VALUES (1);

-- Ajustes de billetera (min deposito, min retiro, etc.)
CREATE TABLE IF NOT EXISTS wallet_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(60) NOT NULL UNIQUE,
    setting_value VARCHAR(255)
);

-- Clubes (🔥 7-dic: tier/chip_balance/discord del club ahora también en
-- instalaciones nuevas — antes solo llegaban por ALTER y el c.tier fallaba)
CREATE TABLE IF NOT EXISTS clubs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20) UNIQUE,
    description TEXT,
    avatar_url VARCHAR(255),
    owner_id INT NOT NULL,
    max_players INT DEFAULT 50,
    tier TINYINT UNSIGNED NOT NULL DEFAULT 0,
    chip_balance BIGINT UNSIGNED NOT NULL DEFAULT 0,
    discord_client_id VARCHAR(80),
    discord_client_secret VARCHAR(120),
    discord_redirect_uri VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_clubs_owner (owner_id)
);

CREATE TABLE IF NOT EXISTS club_members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT NOT NULL,
    user_id INT NOT NULL,
    role VARCHAR(20) DEFAULT 'member',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_club_user (club_id, user_id)
);

-- Plantillas de mesas por club
CREATE TABLE IF NOT EXISTS table_templates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT NOT NULL,
    title VARCHAR(100),
    type VARCHAR(40) DEFAULT 'NLHE',
    mode VARCHAR(40) DEFAULT 'cash',
    settings JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tt_club (club_id)
);

-- Mesas activas de club
CREATE TABLE IF NOT EXISTS active_tables (
    id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT NOT NULL,
    title VARCHAR(100),
    type VARCHAR(40) DEFAULT 'NLHE',
    mode VARCHAR(40) DEFAULT 'cash',
    settings JSON,
    status VARCHAR(20) DEFAULT 'OPEN',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_at_club (club_id, status)
);

-- ============================================================
-- Datos iniciales
-- ============================================================
INSERT IGNORE INTO wallet_settings (setting_key, setting_value) VALUES
    ('min_deposit_cup', '200'),
    ('min_withdraw_ntx', '100'),
    ('rake_percent', '5'),
    ('referral_rake_share', '25'),
    ('tournament_commission', '10');

-- ============================================================
-- 🔥 NUEVO (fix de esquema): tablas que usaba el código pero que
-- NO existían en este init_db.sql (tienda y fichas de club).
-- En una instalación fresca fallaban shop.js y clubs.js.
-- ============================================================
-- Sesión activa por usuario (login único por dispositivo): la usa
-- middlewares/auth.js — la definición principal vive al inicio del archivo.

CREATE TABLE IF NOT EXISTS shop_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_type VARCHAR(20) NOT NULL,          -- 'emote' | 'card_style' | 'gift'
    name VARCHAR(60) NOT NULL,
    value VARCHAR(60) NOT NULL,
    icon VARCHAR(32) NULL,                   -- emoji/ícono mostrado en Tienda y mesa
    description VARCHAR(160) NULL,           -- descripción estilo Mall (MTT)
    consumable TINYINT(1) NOT NULL DEFAULT 0,-- 1 = regalos (se consumen al usar)
    price_ntx DECIMAL(18,2) NOT NULL DEFAULT 0,
    sort_order INT NOT NULL DEFAULT 0,
    active TINYINT(1) NOT NULL DEFAULT 1,
    INDEX idx_shop_type (item_type, sort_order)
);

CREATE TABLE IF NOT EXISTS user_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    item_id INT NOT NULL,
    qty INT NOT NULL DEFAULT 1,              -- cantidad (regalos consumibles)
    acquired_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_item (user_id, item_id),
    INDEX idx_ui_user (user_id)
);

CREATE TABLE IF NOT EXISTS user_preferences (
    user_id INT NOT NULL PRIMARY KEY,
    equipped_card_style INT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS club_chip_tx (
    id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT NOT NULL,
    actor_id INT NOT NULL,
    target_user_id INT NOT NULL,
    type VARCHAR(20) NOT NULL,               -- 'grant' | 'deposit' | 'withdraw' | 'purchase'
    amount DECIMAL(18,2) NOT NULL DEFAULT 0,
    club_balance_after DECIMAL(18,2) NOT NULL DEFAULT 0,
    member_balance_after DECIMAL(18,2) NOT NULL DEFAULT 0,
    note VARCHAR(160) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_cct_club (club_id, created_at)
);

-- Catálogo completo (estilo Mall de MTT Sports):
--   Emojis con efecto para la mesa (se usan todas las veces que quieras)
--   Regalos interactivos (se CONSUMEN al enviarlos, como los props de MTT)
--   Estilos de cartas (Clásico gratis y obligatorio)
INSERT IGNORE INTO shop_items (id, item_type, name, value, icon, description, consumable, price_ntx, sort_order, active) VALUES
    (1, 'card_style', 'Clásico', 'clasico', '🃏', 'El estilo original, gratis para todos.', 0, 0, 0, 1),
    -- 🔥 13-dic: estilos de cartas comprables (value = clave de CARD_STYLES en PokerTable.jsx)
    (2, 'card_style', 'Neón', 'neon', '💠', 'Cartas oscuras con borde cian brillante.', 0, 5, 1, 1),
    (3, 'card_style', 'Vintage', 'vintage', '🎩', 'Papel antiguo estilo salón del oeste.', 0, 8, 2, 1),
    (4, 'card_style', 'Esmeralda', 'esmeralda', '🍀', 'Verde casino con brillo esmeralda.', 0, 12, 3, 1),
    (5, 'card_style', 'Real Púrpura', 'royal', '👑', 'Estilo de la realeza, púrpura brillante.', 0, 20, 4, 1),
    (6, 'card_style', 'Dorado', 'dorado', '🏆', 'Oro puro en cada mano que ganes.', 0, 30, 5, 1),
    -- 🎭 Emojis con efecto (reacción en la mesa, animación al enviar)
    (10, 'emote', 'Palmadita', '🤣', '🤣', 'Risas a carcajadas', 0, 1, 1, 1),
    (11, 'emote', 'Vergüenza', '😅', '😅', 'Uy... qué momento', 0, 1, 2, 1),
    (12, 'emote', 'Pensando', '🤔', '🤔', 'Estoy calculando tu bluff', 0, 1, 3, 1),
    (13, 'emote', 'Fiesta', '🎉', '🎉', '¡Celebra la mano ganada!', 0, 2, 4, 1),
    (14, 'emote', 'Corazón', '😍', '😍', 'Qué jugada tan hermosa', 0, 2, 5, 1),
    (15, 'emote', 'Llorando', '😭', '😭', 'Bad beat... otra vez', 0, 1, 6, 1),
    (16, 'emote', 'Cool', '😎', '😎', 'Todo bajo control', 0, 2, 7, 1),
    (17, 'emote', 'Cara de póker', '😐', '😐', 'Sin expresión. Nada que ver.', 0, 3, 8, 1),
    (18, 'emote', 'Sorpresa', '😲', '😲', '¡No lo puedo creer!', 0, 1, 9, 1),
    (19, 'emote', 'Pulgares', '👍', '👍', 'Bien jugado', 0, 1, 10, 1),
    (20, 'emote', 'Saludo', '👋', '👋', 'Hola a todos en la mesa', 0, 1, 11, 1),
    (21, 'emote', 'Furia', '😡', '😡', '¡Ese river fue injusto!', 0, 2, 12, 1),
    (22, 'emote', 'Bostezo', '🥱', '🥱', 'Rápido con la acción...', 0, 1, 13, 1),
    (23, 'emote', 'Dinero', '🤑', '🤑', 'Ese pot es mío', 0, 2, 14, 1),
    (24, 'emote', 'Espíritu', '👻', '👻', 'Soy invisible, no me veis', 0, 2, 15, 1),
    (25, 'emote', 'Truco', '🃏', '🃏', 'Carta comodín en la manga', 0, 3, 16, 1),
    (26, 'emote', 'Fuego', '🔥', '🔥', '¡Estoy en racha!', 0, 3, 17, 1),
    (27, 'emote', 'Cien', '💯', '💯', 'Perfecto, ni un error', 0, 2, 18, 1),
    (28, 'emote', 'Vomitooo', '🤮', '🤮', 'Qué mano tan fea', 0, 2, 19, 1),
    (29, 'emote', 'Risa', '😂', '😂', 'Me muero de risa', 0, 1, 20, 1),
    (30, 'emote', 'Cohete', '🚀', '🚀', '¡Subiendo como un cohete!', 0, 3, 21, 1),
    (31, 'emote', 'Medita', '🧘', '🧘', 'Paciencia, ya llegará la mano', 0, 2, 22, 1),
    (32, 'emote', 'Popcorn', '🍿', '🍿', 'Viendo el espectáculo', 0, 2, 23, 1),
    -- 🎁 Regalos interactivos (consumibles: se envían a toda la mesa)
    (50, 'gift', 'Cerveza', 'beer', '🍺', '¡Brindemos por la victoria!', 1, 8, 1, 1),
    (51, 'gift', 'Balón', 'football', '⚽', 'Un clásico porró de fútbol', 1, 8, 2, 1),
    (52, 'gift', 'Apretón', 'handshake', '🤝', 'Saludo deportivo entre rivales', 1, 6, 3, 1),
    (53, 'gift', 'Rosas', 'roses', '🌹', 'Transmite amor sin fin', 1, 10, 4, 1),
    (54, 'gift', 'Navidad', 'christmas', '🎄', '¡Feliz navidad en la mesa!', 1, 12, 5, 1),
    (55, 'gift', 'Cohete auto', 'racecar', '🏎️', '¡Velocidad y adrenalina!', 1, 25, 6, 1),
    (56, 'gift', 'Ramo', 'bouquet', '💐', 'Un ramo espectacular', 1, 20, 7, 1),
    (57, 'gift', 'Torta', 'cake', '🎂', '¡Felicidades en tu día!', 1, 12, 8, 1),
    (58, 'gift', 'Suerte', 'clover', '🍀', 'Que la suerte te acompañe', 1, 6, 9, 1),
    (59, 'gift', 'Diamante', 'diamond', '💎', 'El regalo más lujoso', 1, 60, 10, 1),
    (60, 'gift', 'Cohete', 'rocket', '🚀', '¡Despega con estilo!', 1, 18, 11, 1),
    (61, 'gift', 'Corona', 'crown', '👑', 'Para el rey de la mesa', 1, 30, 12, 1),
    -- 🎴 Estilos de cartas (los que previsualiza la Tienda)
    (70, 'card_style', 'Neón', 'neon', '🃏', 'Cartas con brillo cian', 0, 2, 1, 1),
    (71, 'card_style', 'Vintage', 'vintage', '🃏', 'Papel antiguo clásico', 0, 2, 2, 1),
    (72, 'card_style', 'Esmeralda', 'esmeralda', '🃏', 'Verde casino elegante', 0, 2, 3, 1),
    (73, 'card_style', 'Dorado', 'dorado', '🃏', 'Oro puro para campeones', 0, 3, 4, 1),
    (74, 'card_style', 'Royal', 'royal', '🃏', 'Morado de la realeza', 0, 3, 5, 1);
-- ============================================================
-- RONDA 3 — Pachinko, Crash del Corsario, avatar y bonos de referido
-- Ejecutar contra la base de datos del casino (MySQL).
-- Nota: users.referred_by y users.avatar_url YA existen en init_db.sql,
--       por eso esta migración solo crea las 2 tablas nuevas.
-- ============================================================

-- Bonos de bienvenida por referido (invitador +500 / invitado +200 NTX)
CREATE TABLE IF NOT EXISTS referral_bonuses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    referrer_id INT NOT NULL,
    referred_id INT NOT NULL,
    referrer_bonus DECIMAL(18,2) NOT NULL,
    referred_bonus DECIMAL(18,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_ref_pair (referrer_id, referred_id)
);

-- Historial de los minijuegos (pachinko / crash)
CREATE TABLE IF NOT EXISTS minigames_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    game VARCHAR(20) NOT NULL,
    bet DECIMAL(18,2) NOT NULL,
    payout DECIMAL(18,2) NOT NULL DEFAULT 0,
    multiplier DECIMAL(10,2) DEFAULT NULL,
    meta JSON NULL,
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_mg_user (user_id, played_at)
);

-- 🔥 RONDA 16 (13-dic): TORNEOS CLASIFICATORIOS (estilo ClubGG)
-- Nota: el backend las crea solo al arrancar (CREATE TABLE IF NOT EXISTS).
CREATE TABLE IF NOT EXISTS leaderboard_tournaments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    prize_ntx DECIMAL(18,2) NOT NULL DEFAULT 0,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    status ENUM('active','finished','cancelled') DEFAULT 'active',
    awarded_user_id INT NULL,
    awarded_username VARCHAR(60) NULL,
    awarded_points DECIMAL(18,2) NULL,
    created_by INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS leaderboard_scores (
    tournament_id INT NOT NULL,
    user_id INT NOT NULL,
    username VARCHAR(60) NOT NULL,
    points DECIMAL(18,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (tournament_id, user_id)
);
