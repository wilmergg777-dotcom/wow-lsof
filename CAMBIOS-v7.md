# CAMBIOS v7 — Tienda (rama `tienda`)

Fecha: 2026-12-05

## Resumen

Esta versión arregla el sistema de login/registro, completa el carrito con
reserva de stock y expiración de 24 horas, añade la moneda ZEL, el sistema de
anuncios sin límite de caracteres, la tarjeta de 16 dígitos en toda la tienda,
la confirmación de transferencias por el dueño de cada mini tienda y deja el
saldo/inversiones solo para los dueños de mini tiendas (alquiler).

## 1. Login / registro / recuperación (ARREGLADO + captcha de letras y números)

- **Causa del fallo**: el archivo `includes/captcha.php` llegó vacío en una
  actualización anterior. El registro y la "olvidé mi contraseña" llaman a
  `captcha_field()`, `captcha_check_post()`, `captcha_scripts()` y la imagen
  `captcha.php` llama a `captcha_render_image()`: todas daban
  *Call to undefined function* (fatal error). El registro estaba roto.
- **Arreglo**: se reconstruyó `includes/captcha.php` completo, ahora en su
  versión 2 con **letras y números**, portando el diseño propio de AstroIO
  (rama testeo, `CaptchaImageHelper` v2.4.28):
  - Código de **5 caracteres alfanuméricos** (letras mayúsculas y números),
    con charset **sin ambigüedades**: sin 0/O, sin 1/I/L, sin S/5.
  - Comparación **sin distinguir mayúsculas/minúsculas** (escribe como sea).
  - **Caduca a los 10 minutos** de generarse.
  - **Un solo uso**: se consume al validar, acierte o no.
  - Imagen oscura 180×60 con caracteres rotados y de colores (cyan, blanco,
    naranja, verde, violeta), ruido de puntos, líneas cruzadas y ondas.
  - Anti-caché agresivo en la imagen y el código **nunca va en el HTML**.
  - Compatible con PHP 8 (el 4.º argumento de `imagerotate()` ya no existe).
- **El LOGIN ahora también pide el captcha de imagen** (antes solo tenía
  Cloudflare Turnstile, que no se ve si no hay claves configuradas): el
  captcha de letras y números aparece siempre, y Turnstile queda como
  comprobación extra si está configurado. Lo mismo en registro y en
  recuperación de contraseña. El admin puede apagar el captcha de imagen
  desde Administración → Anti-bot.
- **Turnstile ya no bloquea a nadie (arreglado)**: si después de escribir
  bien el captcha de letras salía "No pudimos verificar que eres humano",
  era Cloudflare Turnstile, que tenía dos fallos en su integración:
  1. El widget pedía un callback (`onTurnstileSuccess_<id>`) que nunca se
     había definido, y un campo oculto manual vacío pisaba al que inyecta
     Cloudflare: el POST llegaba SIEMPRE sin token, aunque el usuario lo
     resolviera bien.
  2. Si el servidor o la red del usuario no alcanza
     challenges.cloudflare.com, el widget ni carga.
  Ahora el widget usa la integración estándar de Cloudflare y, si el POST
  llega sin token, **se deja pasar** (solo se anota en el log de seguridad):
  el muro anti-bot es el captcha de letras y números. Si el POST trae un
  token, ese sí se valida de verdad (un token falso rechaza el envío).
  Turnstile queda como comprobación opcional para quien lo quiera activar.
- **PUEDES ELEGIR EL SISTEMA** (nuevo en el panel): Administración →
  Seguridad anti-bot ahora muestra una elección clara con 4 opciones:
  1. **Solo captcha de imagen** (letras y números) — recomendado,
     funciona sin Internet y sin servicios externos.
  2. **Los dos** (captcha de imagen + Turnstile) — doble capa.
  3. **Solo Cloudflare Turnstile** — necesita tus claves; si el POST llega
     sin token y el captcha de imagen está apagado, el envío se rechaza
     (Turnstile pasa a ser el único muro).
  4. **Ninguno** — sin protección (no recomendado, solo para pruebas).
  El interruptor de Turnstile ya no depende de tener claves pegadas: si
  está activado sin claves, el panel lo avisa ("FALTAN CLAVES") y el widget
  simplemente no se muestra. Cada elección queda anotada en el log de
  seguridad con fecha y el admin que la hizo. También se puede cambiar sin
  entrar al panel con SQL directo: archivo `ACTIVAR-ANTIBOT.sql` (opciones
  A ambos · B solo imagen · C solo Turnstile · D ninguno).
- El resto del login se mantiene: bloqueo tras 5 intentos, sesión única por
  dispositivo, respuestas anti-enumeración.

## 2. Carrito con RESERVA DE STOCK y caducidad a las 24 horas

- Al **agregar al carrito** las unidades se **descuentan del stock en el
  acto** (quedan reservadas para ti). Si no hay stock suficiente, avisa.
- Al **subir cantidad** descuenta la diferencia; al **bajar o quitar**,
  devuelve la diferencia al stock.
- A las **24 horas** sin completar la compra, la reserva caduca sola: el
  stock vuelve a la tienda y el producto sale del carrito **sin dejar
  rastro** (como una compra cancelada). Se revisa al cargar cualquier página
  (`cart_expire_old()` en `includes/auth.php`).
- Al crear el pedido **ya no se vuelve a descontar** el stock (estaba
  reservado). Al cancelar un pedido sí se devuelve completo (igual que antes).
- `carrito.php` muestra el aviso de las 24 h y la disponibilidad restante.
- Migración: `cart_items.created_at` nuevo. Los carritos guardados de la
  versión anterior se vacían una sola vez (descontaban al comprar, no al
  agregar; mantenerlos rompería el inventario).

## 3. Moneda de cada venta: CUP, USD o ZEL

- Al publicar un producto el vendedor elige la moneda: **CUP, USD o ZEL**.
- El producto, el carrito, el checkout y el pedido muestran los totales por
  moneda (si el carrito mezcla monedas, se ve cada grupo por separado).
- Nuevas columnas `orders.currency` y `order_items.currency` (CUP, USD, ZEL
  o MIX en el pedido).

## 4. Método de pago de la venta: efectivo o transferencia

- El vendedor define al publicar si cobra en **efectivo, transferencia o
  ambos** (ya existía; ahora el checkout lo respeta de verdad):
  - Si algún producto es **solo transferencia**, el checkout solo deja
    elegir transferencia (y al revés con efectivo).
  - Si el carrito mezcla "solo efectivo" con "solo transferencia", avisa.
- Con transferencia, el checkout muestra los **datos bancarios de cada mini
  tienda** (banco, tarjeta, titular, teléfono) y el campo del **ID de la
  transferencia** (se puede enviar después desde el pedido).

## 5. Confirmación de la transferencia por el DUEÑO de la tienda

- Cuando el comprador envía el ID, la notificación llega ahora al **dueño de
  la mini tienda** (y también a los admins, como antes).
- En **Ventas recibidas** y en el detalle del pedido, el dueño ve el ID y dos
  botones: **Confirmar transferencia** (el pedido pasa a «confirmado» y el
  comprador recibe el aviso) o **No coincide / rechazar** (se borra el ID, el
  comprador recibe un aviso para enviar el bueno).
- El dinero sigue yendo **directo del comprador al vendedor**: no hay
  intermediario; la plataforma solo cobra la suscripción mensual.

## 6. Tarjeta bancaria de 16 dígitos en TODA la tienda

- Todos los formularios bancarios validan **exactamente 16 dígitos** (con o
  sin espacios): Mi Cuenta → Mis datos bancarios, datos al crear la mini
  tienda, y panel del admin (Mis bancos).
- Las tarjetas se muestran formateadas `XXXX XXXX XXXX XXXX` en checkout y
  pedidos (`card_format()`).
- Los datos bancarios del dueño se piden al crear la mini tienda (ya estaba)
  y siguen siendo obligatorios; ahora con tarjeta de 16 dígitos.

## 7. Saldo e inversiones SOLO para dueños de mini tiendas

- `invertir.php` ahora exige mini tienda (`require_seller`): es para acreditar
  saldo y **pagar el alquiler (suscripción) de la mini tienda**, nada más.
- El chip de **Saldo** de la barra superior y la entrada del menú solo se
  ven para vendedores/admins.
- **Arreglado**: `wallet.php` y `admin/recargas.php` daban *no such table:
  topups* (la migración antigua borró esa tabla). Ahora redirigen limpio a
  `invertir.php` / `admin/inversiones.php`.

## 8. Anuncios del administrador SIN límite de caracteres

- La página del panel (ahora **Anuncios**, y por primera vez **visible en el
  menú del admin**) creaba la tabla `news` que no existía: daba error al
  publicar. Arreglado: se crea la tabla y se añadió al menú.
- **Sin límite de caracteres** en el texto del anuncio (columna `body` TEXT,
  también en las notificaciones). El título admite 200 caracteres.
- El anuncio llega como notificación a **todos los usuarios registrados** con
  una sola consulta (rápida, sin correos masivos).

## Archivos modificados

- `includes/functions.php` — migración v7, reserva de stock, card16, ZEL
- `includes/auth.php` — migración v7 + caducidad del carrito al cargar
- `includes/captcha.php` — RECONSTRUIDO (estaba vacío) y ahora con LETRAS Y NÚMEROS, diseño de AstroIO (testeo)
- `includes/header.php` — saldo solo vendedores
- `login.php` — captcha de imagen (letras y números) obligatorio para entrar
- `includes/turnstile.php` — arreglado: integración estándar de Cloudflare y
  nunca bloquea si el token no llega (manda el captcha de imagen)
- `install.php`, `schema.sql` — tablas nuevas para instalaciones limpias
- `producto.php` — descuenta stock al agregar, badge ZEL
- `carrito.php` — matemática de reservas, totales por moneda, aviso 24 h
- `checkout.php` — sin doble descuento, métodos según productos, totales por
  moneda, tarjeta formateada, moneda del pedido
- `pedido.php` — revisión de transferencia por el dueño (confirmar/rechazar),
  totales por moneda, tarjeta formateada
- `ventas.php` — confirmar/rechazar transferencia, totales por moneda
- `publicar.php` — moneda ZEL
- `mi-tienda.php` — tarjeta de 16 dígitos obligatoria
- `cuenta.php` — tarjeta de 16 dígitos + saldo solo vendedores
- `invertir.php` — solo dueños de mini tienda
- `wallet.php`, `admin/recargas.php` — redirigen al sistema nuevo
- `admin/noticias.php` — anuncios sin límite + tabla news
- `admin/admin-header.php` — menú "Anuncios"
- `admin/mis-bancos.php` — tarjeta de 16 dígitos
- `ACTUALIZAR-BD-v7.sql` — SQL manual (opcional; la web se auto-migra)
- `ACTIVAR-ANTIBOT.sql` — SQL para elegir el sistema anti-bot a mano
  (ambos / solo imagen / solo Turnstile / ninguno)

## Notas para el servidor

- La base de datos se **auto-migra** al abrir cualquier página (no hay que
  importar nada). Si prefieres hacerlo a mano, usa `ACTUALIZAR-BD-v7.sql`.
- La migración **vacia el carrito una sola vez** (razón en el punto 2).
- Recomendación de seguridad aparte: `includes/config.php` está en el
  repositorio con el usuario y la contraseña reales de MySQL. Lo ideal es
  quitarlo del repositorio (`.gitignore`) y mantenerlo solo en el servidor.
