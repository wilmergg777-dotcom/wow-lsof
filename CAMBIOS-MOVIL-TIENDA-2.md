# Ronda 2 — Vista móvil de toda la tienda + eliminar mini tienda + fotos

Fecha: 2026-12-09 · Rama: `tienda`

## 0) NUEVO: la prueba gratis de 5 días SOLO se da una vez

**Regla nueva (pedida por el dueño):** si el dueño **elimina** su mini tienda y
luego crea otra, la nueva **ya NO recibe otros 5 días gratis** — abre
**suspendida** y hay que **pagar la suscripción desde el primer día** (350 CUP
al mes por defecto). Al borrar la tienda se pierden también la suscripción que
estuviera pagada.

Cómo funciona:
- Al **crear** la primera mini tienda se marca en la tabla `store_trials`
  (clave por usuario) que **la prueba ya se usó**.
- Al **eliminar** la tienda también se marca, para cubrir tiendas creadas
  antes de este cambio.
- Si el usuario ya tiene la marca y crea otra tienda:
  - la tienda se guarda con `trial_until = NULL` (sin días gratis),
  - le llega el aviso "Tu mini tienda está abierta, pero está suspendida",
  - el mensaje de la página le recuerda pagar desde **Suscripción**,
  - el aviso al administrador dice "(sin prueba gratis: ya la usó antes)".
- La página **Mi Mini Tienda** muestra el aviso ANTES de crear: si ya usó la
  prueba le dice claramente que la nueva abre suspendida; si aún no, le avisa
  que si elimina esta tienda y crea otra, la nueva ya no tendrá días gratis.
- **Suscripción**, **Cuenta** y **Panel del vendedor** muestran el motivo
  correcto de la suspensión (prueba terminada vs. prueba ya usada antes).
- La tabla `store_trials` **se crea sola** en el servidor la primera vez que
  se necesita (misma mecánica que la biblioteca de fotos): **no hay que
  tocar la base de datos a mano**.
- Los administradores siguen exentos (su tienda nunca se suspende).
- La confirmación de borrado ahora avisa: "Perderás también la prueba gratis
  para siempre…".

## 1) Por qué el menú admin "seguía igual" en tu móvil (LA CAUSA REAL)

El arreglo del menú admin SÍ estaba aplicado, pero tu teléfono seguía usando la
**hoja de estilos antigua guardada en la caché del navegador**: `style.css` y
`app.js` se enlazaban sin versión, y el móvil no los volvía a descargar aunque
el servidor ya tuviera los archivos nuevos. Por eso veías lo mismo.

**Arreglo definitivo (doble):**
- `includes/header.php` y `includes/footer.php` enlazan ahora
  `style.css?v=FECHA` y `app.js?v=FECHA` (fecha de modificación del archivo).
  Cada vez que se edita un CSS/JS, **todos los móviles descargan la versión
  nueva automáticamente**, sin borrar la caché a mano.
- `.htaccess`: caché de estáticos correcta (CSS/JS 7 días, imágenes 30 días;
  las páginas PHP nunca se cachean). Con el `?v=` automático es seguro y
  acelera la carga con poca red.

Además, el menú de chips del admin tenía un desborde de 24px en pantallas
estrechas (la fila de chips agrandaba la columna del grid). Corregido con
`min-width: 0` en `.admin-layout > *`.

## 2) Categorías y buscador en móvil (portada y todas las páginas)

- **Categorías**: ahora en móvil son **3 tarjetas por fila, más pequeñas**
  (antes salían 2 tarjetas grandes). En pantallas ≤360px se compactan aún más.
  En PC no cambia nada (7 columnas como antes).
- **Buscador**: se queda **en una sola fila** (caja + botón amarillo juntos,
  sin cortes). El texto pasa a 16px para que **iOS Safari no haga zoom** al
  tocarlo (esa era otra causa de la franja "cortada" en iPhone).
- En pantallas ≤480px el nombre del usuario se oculta del chip (queda el
  avatar) para que la barra superior no desborde en móviles de 360px.

## 3) Botón para ELIMINAR la mini tienda (con confirmación)

En **Panel del vendedor (vender.php)**, abajo, hay una "Zona de peligro" con el
botón **"Eliminar mi mini tienda…"**:
1. Al pulsarlo aparece la **confirmación**: "¿Seguro que deseas eliminar tu
   mini tienda «X»?" y avisa que se borrarán **todas las ofertas/productos**,
   **todas las fotos** y la tienda completa.
2. Al pulsar **"Sí, eliminar mi mini tienda y todas sus ofertas"** se borra:
   - Todos los productos de la tienda (sus filas y sus fotos del disco).
   - Los carritos de otros compradores con esos productos.
   - El logo/foto de la tienda.
   - La biblioteca de fotos del vendedor (archivos + registros).
   - Las valoraciones de la tienda y sus ofertas de mensajería ligadas.
   - La tienda, por completo, de la base de datos.
   - El dueño vuelve a ser cliente (un admin sigue siendo admin).
   - Las fotos que muestra algún pedido ya entregado se conservan para no
     romper el historial del comprador; los pedidos quedan como historial
     (los datos del artículo están copiados en order_items).
3. Protegido con CSRF, límite de intentos y solo para el dueño.
   El admin recibe un aviso de que la tienda fue eliminada.

## 4) Información completa de la mini tienda

- **Panel del vendedor** (vender.php): muestra siempre una fila con
  **provincia · municipio, dirección, Ver en Google Maps y "Editar estos
  datos"** — también justo después de crear la tienda.
- **Tarjetas de tiendas** en la portada y en "Mini Tiendas": añaden la insignia
  **📍 Provincia · Municipio**.
- **Página de producto** (producto.php): la caja "Vendido por…" ahora muestra
  también la provincia · municipio de la tienda.
- La página pública de la tienda (tienda.php) ya lo mostraba desde la ronda
  anterior; se revisó y sigue correcto.

## 5) Subida de fotos al publicar (el fallo real)

**El problema:** las fotos de la galería del teléfono pesan 3-8 MB y el
servidor las rechaza por el límite de subida de PHP sin avisar; además el
código antiguo las saltaba en silencio. Resultado: "seleccionas la foto pero
no se sube nada".

**Arreglo (doble):**
- **El navegador reduce la foto sola antes de enviarla** (app.js): máximo
  1600px de lado (900px para logo y avatar), calidad 0.85, solo si pesa más de
  350 KB. Una foto de 3,5 MB pasa a ~180-840 KB y sube completa. Si el
  navegador no soporta la compresión, se envía la original como antes.
- **Vista previa inmediata**: al elegir la foto aparece la miniatura con su
  tamaño (se VE que quedó elegida) en publicar.php, mi-tienda.php, cuenta.php
  y mensajero-kyc.php (mismo motor para todas).
- **Mensajes claros en el servidor** (publicar.php): si aun así una foto no
  cupo, ahora dice "No se pudo subir la foto: supera el límite de 5 MB" o
  "archivo dañado o formato no admitido" en vez del genérico; y si unas
  entraron y otras no, publica el producto igual y avisa de las que faltaron.
- El botón **"Subir una foto"** de mi-tienda.php ahora sí abre la galería
  (el `<label>` no tenía `for`, y en el móvil no hacía nada).

## 6) Error falso al crear la mini tienda (confirmación de la ronda anterior)

El arreglo del commit anterior (avisos en try/catch tras el INSERT) está en su
sitio y se blindó también el cambio de rol: si falla cualquier aviso después
de crear la tienda, **ya no puede aparecer ningún error** porque la tienda ya
está en la base de datos. También se quitó el "modo diagnóstico"
(display_errors) que quedaba activado al inicio de index.php.

## Archivos cambiados

| Archivo | Cambio |
| --- | --- |
| includes/functions.php | funciones de la marca de prueba usada (`store_trials`) |
| mi-tienda.php | prueba solo una vez al crear + avisos nuevos |
| vender.php | marca al eliminar + motivo correcto de suspensión + aviso en la confirmación |
| suscripcion.php | motivo correcto de suspensión (prueba ya usada) |
| cuenta.php | motivo correcto de suspensión (prueba ya usada) |
| schema.sql | tabla `store_trials` documentada |
| includes/header.php | versión automática del CSS |
| includes/footer.php | versión automática del JS |
| .htaccess | caché de estáticos (con ?v= es seguro) |
| assets/style.css | categorías 3×fila móvil, buscador 1 fila, chip de usuario compacto, desborde del admin corregido, zona de peligro |
| assets/app.js | compresor de fotos + vista previa |
| vender.php | botón eliminar mini tienda + confirmación + borrado completo + fila de ubicación |
| publicar.php | contenedor de vista previa + errores claros por foto |
| mi-tienda.php | label con `for` + cambio de rol blindado |
| tiendas.php | insignia de ubicación en las tarjetas |
| index.php | insignia de ubicación + quitado el modo diagnóstico |
| producto.php | provincia/municipio del vendedor en el detalle |

## Verificación realizada

- Desbordes: 0px en las 6 páginas clave a **360px, 390px y 800px** (detector
  automático + capturas). PC (1280px) sin cambios: admin en columnas 215px+1fr,
  buscador en la fila superior, 7 columnas de categorías.
- Compresor de fotos probado en navegador real: foto de 3,5 MB → 838 KB
  (publicar, multi-foto) y → 180 KB (logo de tienda), con miniatura visible.
- Confirmación de borrado probada: botón → panel de confirmación → Sí/No.
- Lint sintáctico de los 8 PHP editados y de app.js.
