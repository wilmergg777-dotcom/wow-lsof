# Suscripciones a mini tiendas + notificaciones limpias + teléfono de contacto

Fecha: 2026-12-18 · Rama: `tienda` · APK: source bumped a v2.5 (versionCode 212)

## El problema (lo que pedía el dueño)

1. Cuando cualquier tienda publicaba una oferta, **se notificaba a gente que
   no tiene nada que ver con esa tienda** (todos los administradores, y cada
   aviso además salía como correo). Con muchas tiendas publicando, la
   bandeja se convierte en una odisea de mensajes.
2. Cuando un usuario compraba, **todos los administradores recibían también
   el aviso del pedido**. El único que necesita saber que le compraron es el
   dueño de la tienda.
3. La tienda **no tenía teléfono de contacto**: el comprador no podía llamar
   directo al dueño aunque quisiera.

## La solución

### 1) Suscripciones estilo canal de YouTube

- Tabla nueva `store_subscriptions` (tienda + usuario, única por pareja).
  **Se crea sola en el servidor** al abrir cualquier página: NO hay que tocar
  phpMyAdmin (la crea `ensure_core_tables()` en `includes/functions.php`,
  igual que las demás migraciones automáticas).
- El usuario se suscribe donde quiera:
  - **Ficha de la tienda** (`tienda.php`): botón «Suscribirse a sus ofertas» /
    «Suscrito — dejar de seguir», con contador de suscriptores.
  - **Ficha de cada producto** (`producto.php`): botón en la caja del vendedor.
  - **Listado de tiendas** (`tiendas.php`): botón rápido en cada tarjeta
    (una sola consulta para saber todo lo que sigue el usuario).
  - **Página nueva `suscripciones.php`** «Mis suscripciones»: todas las
    tiendas que sigues con botón «Dejar de seguir». Enlace en el menú de
    usuario, en la bandeja de notificaciones y en el menú lateral de la APK.
- Reglas: hay que tener sesión (al botón sin sesión le manda a login), el
  dueño no puede suscribirse a su propia tienda, todo con CSRF y rate limit.
- Al eliminar una tienda (dueño o admin) se borran sus suscripciones
  (`vender.php`, `admin/usuarios.php`).

### 2) Notificaciones que ya no molestan

- **Publicar producto** (`publicar.php`): el aviso «Nueva oferta en
  “Tienda”» va SOLO a los suscriptores de ESA tienda. Ya nadie más lo
  recibe. Blindado con try/catch: si el aviso falla, la publicación no se
  rompe. El vendedor ve cuántos suscriptores fueron avisados.
- **Compra** (`checkout.php`): el aviso «¡Nueva venta en tu mini tienda!»
  llega SOLO al dueño de la tienda que le compraron (más el aviso del propio
  pedido al comprador, que es de él). Se eliminó el broadcast «Nuevo pedido»
  a todos los administradores.

### 3) Teléfono de contacto de la tienda

- Columna nueva `stores.contact_phone` (se añade sola, idempotente).
- El dueño la define en **Mi Tienda** (`mi-tienda.php`), al crear o editar:
  campo opcional, se limpia a dígitos/espacios/+()- y exige 8+ números.
- Se muestra en público con enlace para llamar (`tel:`):
  - Ficha de la tienda (`tienda.php`): «Llamar: +53 …».
  - Caja del vendedor en cada producto (`producto.php`).
- Si se deja vacío, no se muestra nada (privacidad intacta).

### 4) Arreglo extra descubierto: `api-notificaciones.php`

La APK consulta cada minuto `api-notificaciones.php` para mostrar los avisos
del sistema, pero **ese archivo no existía en el repositorio** (404): los
avisos push de la app nunca podían llegar. Se creó con el JSON exacto que
espera `MainActivity.java` (`{ok, mayor, items:[{id,titulo,cuerpo}]}`) y
devolviendo SOLO las notificaciones del usuario de la sesión (401 sin sesión).

## Archivos tocados

| Archivo | Cambio |
| --- | --- |
| `includes/functions.php` | Tabla `store_subscriptions` (MySQL+SQLite), columna `stores.contact_phone`, helpers `store_subscribed/store_subscribers_count/store_subscribe/store_unsubscribe` |
| `schema.sql` | Documentación de la tabla y la columna |
| `publicar.php` | Aviso solo a suscriptores (blindado) |
| `checkout.php` | Fuera el aviso de pedido a todos los admins |
| `tienda.php` | Botón suscribir/suscrito + contador + teléfono con «Llamar» |
| `producto.php` | Botón de suscripción + teléfono en la caja del vendedor |
| `tiendas.php` | Botón rápido por tarjeta |
| `suscripciones.php` | Página nueva «Mis suscripciones» |
| `notificaciones.php` | Acceso rápido a «Mis suscripciones» |
| `includes/header.php` | Enlace «Mis suscripciones» en el menú de usuario |
| `mi-tienda.php` | Campo teléfono de contacto (crear/editar, validado) |
| `vender.php`, `admin/usuarios.php` | Al borrar tienda se borran sus suscriptores |
| `api-notificaciones.php` | NUEVO: API de avisos para la APK |
| `android/AndroidManifest.xml`, `android/LEEME.md` | v2.5 (212) |
| `android/.../MainActivity.java` | Menú lateral: «Mis suscripciones» |

## Cómo probar

1. Entrar con un usuario normal → Mini Tiendas → «Suscribirse» en una tienda
   ajena (o desde un producto). El botón pasa a «Suscrito».
2. Con el DUEÑO de esa tienda: publicar un producto → el suscriptor recibe
   «Nueva oferta en …» en su campanita y como aviso push en la APK. Un
   usuario NO suscrito no recibe nada.
3. Comprar un producto → el dueño recibe «¡Nueva venta!» y nadie más.
4. Mi Tienda → poner teléfono → guardar → en la ficha de la tienda y en los
   productos aparece «Llamar: …» (en el móvil abre el marcador).
5. Menú de usuario → Mis suscripciones → «Dejar de seguir» funciona.

## Recompilar la APK (opcional pero recomendado)

La web funciona sin tocar la APK, pero para ver «Mis suscripciones» en el
menú lateral y recibir los avisos push hace falta la v2.5 (versionCode 212):
recompilar con `android/build-apk.sh` y subir en Admin → App Android con
**Versión 2.5 / Código 212**.
