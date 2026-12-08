-- ==================================================================
--  ACTUALIZAR-BD.sql  ·  KlikCuba
--  Pone tu base de datos (MariaDB) al 100 % con el código actual.
--
--  CÓMO USARLO: phpMyAdmin → entra a la base `tienda` → pestaña
--  «SQL» → pega TODO este archivo → «Continuar».
--  Es SEGURO ejecutarlo varias veces: no borra ni pisa datos reales.
-- ==================================================================

-- 1) Tabla `media`: la biblioteca de fotos de cada mini tienda.
--    Era lo ÚNICO que le faltaba a tu base de datos. Sin ella, la
--    reutilización de fotos y la cuota de espacio no funcionan.
CREATE TABLE IF NOT EXISTS `media` (
    `id` INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `seller_id` INT UNSIGNED NOT NULL,
    `path` VARCHAR(255) NOT NULL,
    `bytes` BIGINT UNSIGNED NOT NULL DEFAULT 0,
    `mime` VARCHAR(60) NOT NULL DEFAULT '',
    `sha1` CHAR(40) NULL,
    `created_at` VARCHAR(20) NOT NULL DEFAULT '',
    UNIQUE KEY `uq_media` (`seller_id`, `path`(191)),
    KEY `idx_media_seller` (`seller_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2) Columnas de funciones recientes. Solo se crean SI FALTAN; en tu
--    volcado casi todas ya están, así que aquí dirá «0 filas» y no
--    pasa nada: es el seguro para que quede completo pase lo que pase.
ALTER TABLE `users`      ADD COLUMN IF NOT EXISTS `avatar` VARCHAR(300) NULL;
ALTER TABLE `users`      ADD COLUMN IF NOT EXISTS `email_verified` TINYINT NOT NULL DEFAULT 1;
ALTER TABLE `stores`     ADD COLUMN IF NOT EXISTS `address` VARCHAR(240) NULL;
ALTER TABLE `stores`     ADD COLUMN IF NOT EXISTS `lat` DECIMAL(10,7) NULL;
ALTER TABLE `stores`     ADD COLUMN IF NOT EXISTS `lng` DECIMAL(10,7) NULL;
ALTER TABLE `stores`     ADD COLUMN IF NOT EXISTS `admin_exempt` TINYINT NOT NULL DEFAULT 0;
ALTER TABLE `stores`     ADD COLUMN IF NOT EXISTS `rating_sum` INT NOT NULL DEFAULT 0;
ALTER TABLE `stores`     ADD COLUMN IF NOT EXISTS `rating_count` INT NOT NULL DEFAULT 0;
ALTER TABLE `products`   ADD COLUMN IF NOT EXISTS `currency` VARCHAR(8) NOT NULL DEFAULT 'CUP';
ALTER TABLE `products`   ADD COLUMN IF NOT EXISTS `payment_method` VARCHAR(20) NOT NULL DEFAULT 'efectivo';
ALTER TABLE `orders`     ADD COLUMN IF NOT EXISTS `messenger_id` INT UNSIGNED NULL;
ALTER TABLE `orders`     ADD COLUMN IF NOT EXISTS `delivery_state` VARCHAR(20) NOT NULL DEFAULT 'pendiente';
ALTER TABLE `orders`     ADD COLUMN IF NOT EXISTS `buyer_confirmed` TINYINT NOT NULL DEFAULT 0;
ALTER TABLE `orders`     ADD COLUMN IF NOT EXISTS `confirmed_at` DATETIME NULL;
ALTER TABLE `messengers` ADD COLUMN IF NOT EXISTS `review_note` VARCHAR(300) NULL;

-- 3) Reglas que el código da por hechas (una reseña por pedido y
--    una sola mini tienda por usuario). Si ya existen, se omiten.
CREATE UNIQUE INDEX IF NOT EXISTS `uq_review` ON `store_reviews` (`store_id`, `order_id`);
CREATE UNIQUE INDEX IF NOT EXISTS `uq_owner`  ON `stores` (`owner_id`);

-- 4) `topups` era la billetera/recargas del sistema VIEJO; el código
--    nuevo la sustituyó por `investments` y el propio programa la
--    borra. En tu volcado está vacía, así que se elimina sin perder
--    nada.
DROP TABLE IF EXISTS `topups`;

-- 5) Dos ajustes nuevos con su valor por defecto (solo si no existen;
--    si los cambiaste en Administración, no se tocan).
INSERT IGNORE INTO `settings` (`k`, `value`) VALUES
    ('photo_quota_mb', '500'),
    ('email_verify_on_register', '1');
