-- ============================================================
-- KLIK CUBA — Esquema de base de datos MySQL
-- ============================================================
-- Normalmente NO necesitas importar este archivo: al abrir la web
-- por primera vez, install.php crea todas las tablas automáticamente.
-- Este archivo es por si prefieres crear la base de datos a mano
-- (phpMyAdmin, Adminer o consola MySQL).
--
-- Pasos:
--   1) Crea la base de datos:  CREATE DATABASE klikcuba CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
--   2) Selecciona:             USE klikcuba;
--   3) Importa este archivo.
--   4) Abre la web: install.php pondrá los datos de ejemplo.
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(160) NULL UNIQUE,
    phone VARCHAR(40) NULL,
    avatar VARCHAR(300) NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'customer',
    balance_cup INT NOT NULL DEFAULT 0,
    default_province VARCHAR(60) NULL,
    default_municipality VARCHAR(80) NULL,
    failed_attempts INT NOT NULL DEFAULT 0,
    locked_until DATETIME NULL,
    last_login DATETIME NULL,
    created_at DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS user_sessions (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    token VARCHAR(128) NOT NULL,
    ip VARCHAR(45) NULL,
    user_agent VARCHAR(250) NULL,
    created_at DATETIME NOT NULL,
    last_seen DATETIME NULL,
    INDEX (user_id), INDEX (token)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS password_resets (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    code VARCHAR(10) NOT NULL,
    expires_at DATETIME NOT NULL,
    used TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    INDEX (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS stores (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    owner_id INT UNSIGNED NOT NULL,
    name VARCHAR(120) NOT NULL,
    slug VARCHAR(140) NOT NULL,
    description TEXT NULL,
    photo VARCHAR(300) NULL,
    province VARCHAR(60) NULL,
    municipality VARCHAR(80) NULL,
    address VARCHAR(240) NULL,
    lat DECIMAL(10,7) NULL,
    lng DECIMAL(10,7) NULL,
    contact_phone VARCHAR(40) NULL,
    trial_until DATE NULL,
    subscription_until DATE NULL,
    admin_exempt TINYINT NOT NULL DEFAULT 0,
    rating_sum INT NOT NULL DEFAULT 0,
    rating_count INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    UNIQUE KEY uq_owner (owner_id),
    INDEX (slug), INDEX (province), INDEX (municipality)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS categories (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    slug VARCHAR(90) NOT NULL,
    emoji VARCHAR(10) NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS products (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    store_id INT UNSIGNED NULL,
    category_id INT UNSIGNED NULL,
    title VARCHAR(160) NOT NULL,
    description TEXT NULL,
    price_cup INT NOT NULL,
    old_price_cup INT NULL,
    currency VARCHAR(8) NOT NULL DEFAULT 'CUP',
    payment_method VARCHAR(20) NOT NULL DEFAULT 'efectivo',
    stock INT NOT NULL DEFAULT 0,
    photos TEXT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    views INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    INDEX (store_id), INDEX (category_id), INDEX (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS cart_items (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NOT NULL,
    qty INT NOT NULL DEFAULT 1,
    created_at DATETIME NULL,
    UNIQUE KEY uq_cart (user_id, product_id),
    INDEX (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS orders (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(20) NOT NULL,
    buyer_id INT UNSIGNED NOT NULL,
    total_cup INT NOT NULL,
    currency VARCHAR(8) NOT NULL DEFAULT 'CUP',
    payment_method VARCHAR(20) NOT NULL DEFAULT 'efectivo',
    transfer_id VARCHAR(80) NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pendiente',
    address VARCHAR(240) NULL,
    province VARCHAR(60) NULL,
    municipality VARCHAR(80) NULL,
    delivery_lat DECIMAL(10,7) NULL,
    delivery_lng DECIMAL(10,7) NULL,
    phone VARCHAR(40) NULL,
    note VARCHAR(300) NULL,
    messenger_id INT UNSIGNED NULL,
    delivery_state VARCHAR(20) NOT NULL DEFAULT 'pendiente',
    buyer_confirmed TINYINT NOT NULL DEFAULT 0,
    confirmed_at DATETIME NULL,
    created_at DATETIME NOT NULL,
    INDEX (buyer_id), INDEX (status), INDEX (code), INDEX (province), INDEX (municipality)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Valoraciones de las mini tiendas: 1-5 estrellas + comentario, una por tienda y pedido
CREATE TABLE IF NOT EXISTS store_reviews (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    store_id INT UNSIGNED NOT NULL,
    order_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED NOT NULL,
    rating TINYINT NOT NULL DEFAULT 5,
    comment VARCHAR(600) NULL,
    created_at DATETIME NOT NULL,
    UNIQUE KEY uq_review (store_id, order_id),
    INDEX (store_id), INDEX (order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS order_items (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id INT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NULL,
    store_id INT UNSIGNED NULL,
    title VARCHAR(160) NOT NULL,
    price_cup INT NOT NULL,
    currency VARCHAR(8) NOT NULL DEFAULT 'CUP',
    qty INT NOT NULL DEFAULT 1,
    photo VARCHAR(300) NULL,
    INDEX (order_id), INDEX (store_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS payment_settings (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    bank_name VARCHAR(120) NULL,
    card_number VARCHAR(60) NULL,
    holder VARCHAR(120) NULL,
    phone VARCHAR(40) NULL,
    updated_by INT UNSIGNED NULL,
    updated_at DATETIME NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Datos bancarios personales de cualquier usuario (para cobrar sus ventas)
CREATE TABLE IF NOT EXISTS user_bank_accounts (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    label VARCHAR(80) NOT NULL,
    bank_name VARCHAR(120) NOT NULL,
    account_number VARCHAR(60) NOT NULL,
    holder VARCHAR(120) NOT NULL,
    phone VARCHAR(40) NULL,
    is_active TINYINT NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL,
    INDEX (user_id), INDEX (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS notifications (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    title VARCHAR(160) NOT NULL,
    body TEXT NULL,
    link VARCHAR(240) NULL,
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    INDEX (user_id, is_read)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Anuncios del administrador (panel admin → Noticias): le llegan como
-- notificación a TODOS los usuarios. Sin límite de caracteres (body TEXT).
CREATE TABLE IF NOT EXISTS news (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    admin_id INT UNSIGNED NOT NULL,
    title VARCHAR(200) NOT NULL,
    body TEXT NULL,
    recipients INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    INDEX (admin_id), INDEX (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Suscripciones a mini tiendas (estilo canal de YouTube): el usuario elige a
-- qué tiendas seguir y SOLO esas le notifican cuando publican una oferta.
-- Quien no está suscrito no recibe los avisos de esa tienda. Una fila única
-- por (tienda, usuario); el dueño no puede suscribirse a su propia tienda.
CREATE TABLE IF NOT EXISTS store_subscriptions (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    store_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED NOT NULL,
    created_at DATETIME NOT NULL,
    UNIQUE KEY uq_sub (store_id, user_id),
    INDEX (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS security_log (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NULL,
    ip VARCHAR(45) NULL,
    event VARCHAR(60) NOT NULL,
    detail VARCHAR(500) NULL,
    created_at DATETIME NOT NULL,
    INDEX (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS rate_limits (
    ip_action VARCHAR(100) PRIMARY KEY,
    count INT NOT NULL DEFAULT 0,
    window_start DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS settings (
    k VARCHAR(80) PRIMARY KEY,
    value VARCHAR(400) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- Sistema de soporte: tickets, reportes de bug y sugerencias.
-- Máximo de tickets ABIERTOS por usuario y tipo (lo aplica la
-- web en includes/support.php): soporte 5 · bugs 10 · sugerencias 5.
-- ============================================================
CREATE TABLE IF NOT EXISTS support_tickets (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    type VARCHAR(20) NOT NULL DEFAULT 'soporte',
    subject VARCHAR(120) NOT NULL,
    body VARCHAR(1500) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'abierto',
    priority VARCHAR(10) NOT NULL DEFAULT 'normal',
    created_at DATETIME NOT NULL,
    updated_at DATETIME NULL,
    INDEX (user_id), INDEX (type), INDEX (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS support_replies (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ticket_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED NOT NULL,
    author_name VARCHAR(100) NOT NULL,
    is_admin TINYINT(1) NOT NULL DEFAULT 0,
    body VARCHAR(1000) NOT NULL,
    created_at DATETIME NOT NULL,
    INDEX (ticket_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS media (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    seller_id INT UNSIGNED NOT NULL,
    path VARCHAR(255) NOT NULL,
    bytes BIGINT UNSIGNED NOT NULL DEFAULT 0,
    mime VARCHAR(60) NOT NULL DEFAULT '',
    sha1 CHAR(40) NULL,
    created_at VARCHAR(20) NOT NULL DEFAULT '',
    UNIQUE KEY uq_media (seller_id, path(191)),
    KEY idx_media_seller (seller_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

/* Marca de "prueba gratis ya usada" por usuario (se crea sola en el servidor
 * la primera vez que se necesita; aquí queda documentada). Cuando el dueño
 * elimina su mini tienda y crea otra, ya no recibe otros días de prueba. */
CREATE TABLE IF NOT EXISTS store_trials (
    user_id INT UNSIGNED PRIMARY KEY,
    used_at DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
