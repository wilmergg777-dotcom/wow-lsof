# Cambios: tarjeta de 12 dígitos + flujo nuevo de ventas por transferencia

Fecha: 5 de diciembre de 2026 · Rama: `php`

## 1) Al crear la tienda pide la TARJETA DE CRÉDITO (12 dígitos)

Antes pedía «número de cuenta (mínimo 8 dígitos)». Ahora pide el número de la
**tarjeta de crédito de 12 dígitos**, que es donde el comprador hace la
transferencia para pagarle al dueño de la tienda.

- **mi-tienda.php**: al abrir la mini tienda, si el vendedor no tiene tarjeta
  guardada, el campo es «Número de tarjeta de crédito (12 dígitos)». El
  navegador valida el patrón y PHP exige exactamente 12 dígitos (se permiten
  espacios al escribir; se guardan solo los dígitos).
- **cuenta.php** (Mi Cuenta → Mis datos bancarios): mismo cambio para añadir o
  revisar la tarjeta de cobro en cualquier momento. Textos de «cuenta» cambiados
  a «tarjeta de cobro / tarjeta de crédito».

## 2) Flujo NUEVO de la venta por transferencia (todo pasa por el dueño de la tienda)

La administración **no intermedia** el pago de las ventas: su único dinero
sigue siendo el **saldo que recargan los usuarios (inversiones) para pagar la
suscripción/alquiler de la tienda**. Ese flujo (invertir.php, suscripcion.php,
admin/inversiones.php, admin/mis-bancos.php) no se tocó.

El flujo queda así:

1. El vendedor publica su oferta (efectivo o transferencia) y su tarjeta queda
   configurada antes de crear la tienda.
2. El comprador acepta la oferta (carrito → checkout): al elegir
   «Transferencia bancaria» ve **los datos bancarios del dueño de la tienda**
   (banco, tarjeta, titular, teléfono) — nunca los del administrador.
3. Debajo, en el **detalle del pedido**, el comprador pone el **MONTO** que
   transfirió y el **ID DE LA TRANSFERENCIA** y le da Enviar.
4. El **dueño de la tienda** recibe el aviso con el monto y el ID. En
   **Ventas recibidas** aparece el panel «Pago por transferencia del
   comprador» con los datos y el botón **«Aceptar transferencia y confirmar la
   venta»**.
5. Al aceptar, el pedido pasa a **confirmado** (la venta está hecha) y el
   comprador recibe el aviso. Después el vendedor marca ENTREGADO como siempre.

Antes: el ID de la transferencia le llegaba al **administrador** y este lo
verificaba. Ahora el aviso y la aceptación son del **dueño de la tienda**.

## 3) Base de datos

**No se creó ninguna tabla nueva.** El único cambio es una columna nueva:

```sql
ALTER TABLE `orders` ADD COLUMN IF NOT EXISTS `transfer_amount` INT NULL DEFAULT NULL;
```

- Parche listo para phpMyAdmin: **ACTUALIZAR-BD-TRANSFERENCIAS.sql** (pegarlo
  en la base `tienda`).
- También se añadió la misma línea a **ACTUALIZAR-BD.sql** y a **schema.sql**.
- Si no ejecutas el SQL, no pasa nada: la web crea la columna sola al abrir
  (migración automática v7).

## 4) Archivos tocados

| Archivo | Cambio |
| --- | --- |
| `mi-tienda.php` | Tarjeta de crédito 12 dígitos al crear la tienda |
| `cuenta.php` | Tarjeta de cobro 12 dígitos + textos |
| `pedido.php` | Comprador envía monto + ID; aviso al dueño de la tienda |
| `ventas.php` | Panel de revisión + «Aceptar transferencia y confirmar la venta» |
| `checkout.php` | Avisos y textos del flujo nuevo |
| `admin/pedidos.php` | Columna «Monto decl.» (solo información) |
| `includes/functions.php` | Migración v7 (`orders.transfer_amount`) |
| `includes/auth.php` | Hook de la migración v7 |
| `schema.sql` · `ACTUALIZAR-BD.sql` | Columna nueva en el esquema |
| `ACTUALIZAR-BD-TRANSFERENCIAS.sql` | Parche SQL nuevo para la BD real |
