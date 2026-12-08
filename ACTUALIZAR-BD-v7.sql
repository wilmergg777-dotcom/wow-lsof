-- ============================================================
-- KLIK CUBA — ACTUALIZACIÓN v7 (tienda)
-- ============================================================
-- Cambios de esta versión:
--   1. Anuncios del admin SIN límite de caracteres (tabla news +
--      notifications.body pasa a TEXT) y entrada "Anuncios" en el menú.
--   2. Carrito con RESERVA DE STOCK: al agregar al carrito se descuenta
--      el stock en el acto; a las 24 horas sin comprar, el stock vuelve
--      a la tienda y el producto sale del carrito (cart_items.created_at).
--   3. Moneda por producto: CUP, USD o ZEL (orders.currency y
--      order_items.currency).
--   4. Tarjeta bancaria de 16 dígitos (validación en todos los formularios).
--   5. Confirmación de transferencias por el dueño de la mini tienda.
--   6. Saldo e inversiones solo para dueños de mini tiendas (alquiler).
--
-- IMPORTANTE: con esta versión NO hace falta ejecutar este SQL a mano:
-- la web se auto-migra sola (flag v7_migrated en la tabla settings) al
-- abrir cualquier página. Este archivo es por si prefieres aplicarlo
-- manualmente con phpMyAdmin/Adminer.
-- ============================================================
USE tienda;

-- 1) Anuncios: tabla news + cuerpo de notificaciones sin límite
CREATE TABLE IF NOT EXISTS news (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    admin_id INT UNSIGNED NOT NULL,
    title VARCHAR(200) NOT NULL,
    body TEXT NULL,
    recipients INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    INDEX (admin_id), INDEX (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE notifications MODIFY body TEXT NULL;

-- 2) Carrito con reserva de stock (24 h)
--    La columna created_at marca la hora de la reserva.
--    OJO: esta actualización VACÍA el carrito actual de todos los usuarios
--    una sola vez (los carritos antiguos descontaban el stock al comprar,
--    no al agregar; mantenerlos rompería el inventario). No se borra nada más.
ALTER TABLE cart_items ADD COLUMN created_at DATETIME NULL;
CREATE INDEX idx_cart_created ON cart_items (created_at);
DELETE FROM cart_items;

-- 3) Moneda de los pedidos (CUP, USD, ZEL, MIX en el pedido)
ALTER TABLE orders ADD COLUMN currency VARCHAR(8) NOT NULL DEFAULT 'CUP';
ALTER TABLE order_items ADD COLUMN currency VARCHAR(8) NOT NULL DEFAULT 'CUP';

-- Marca la migración como hecha (para que la web no la repita)
INSERT INTO settings (k, value) VALUES ('v7_migrated', '1')
ON DUPLICATE KEY UPDATE value = '1';
