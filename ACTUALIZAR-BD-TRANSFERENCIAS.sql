-- ==================================================================
--  ACTUALIZAR-BD-TRANSFERENCIAS.sql  ·  KlikCuba
--  Parche para el flujo NUEVO de ventas por transferencia
--  (tarjeta de crédito de 12 dígitos + aceptación del dueño de la tienda).
--
--  CÓMO USARLO: phpMyAdmin → entra a la base `tienda` → pestaña
--  «SQL» → pega TODO este archivo → «Continuar».
--  Es SEGURO ejecutarlo varias veces: no borra ni pisa datos reales.
--
--  ÚNICO CAMBIO EN LA BASE DE DATOS: una columna nueva en `orders`
--  (no se crea ninguna tabla nueva).
-- ==================================================================

-- Monto en CUP que declara el comprador cuando envía el ID de su
-- transferencia. El dueño de la tienda lo revisa junto al ID y, si
-- están bien, le da «Aceptar transferencia» y la venta queda confirmada.
ALTER TABLE `orders` ADD COLUMN IF NOT EXISTS `transfer_amount` INT NULL DEFAULT NULL;
