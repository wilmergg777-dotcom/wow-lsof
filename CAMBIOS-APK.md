# Cambios: APK v1.2 — notificaciones en tiempo real, menú lateral y ahorro de datos

Fecha: 5 de diciembre de 2026 · Rama: `php` · APK: `klikcuba-tienda.apk` (versionCode 3)

## 1) Sistema de notificaciones en segundo plano (tiempo real)

La APK ahora trae un **servicio en primer plano** (`NotifService`) que mantiene
el teléfono siempre al día con la tienda:

1. La web tiene un endpoint nuevo mínimo: **`api-notificaciones.php`**. La APK
   lo consulta cada minuto con la **misma cookie de sesión** que usa el
   WebView, así que el servidor responde solo con los avisos que faltan (unas
   pocas decenas de bytes; el consumo de datos es mínimo).
2. Cuando llega un aviso nuevo (pedido, venta, inversión o **noticia**), la
   APK lo muestra **al momento** como notificación del sistema, con el título
   y el texto del aviso. Al tocarla, la app se abre directamente en la página
   **«Notificaciones»**.
3. **Si no hay internet** el servicio no gasta datos: apenas vuelve la
   conexión (aviso del sistema de red o el ciclo siguiente) entrega **todas
   las notificaciones que quedaron pendientes** — siempre al día con la tienda.
4. El servicio sobrevive al cierre de la app y **arranca solo al encender el
   teléfono** (`BootReceiver`). En Android 13+ la app pide el permiso de
   notificaciones la primera vez que se abre.
5. La primera vez que se instala, la APK apunta su puntero al último aviso
   existente **sin disparar** notificaciones viejas (no llega una lluvia de
   avisos antiguos); de ahí en adelante solo llegan los nuevos.

El aviso fijo del servicio es discreto («KlikCuba conectada — recibiendo los
avisos de la tienda en segundo plano») y se puede silenciar desde Ajustes de
Android sin perder los avisos.

## 2) Menú lateral deslizante (no son botones)

La app trae un **menú lateral que se abre deslizando el dedo desde el borde
izquierdo** o arrastrando la **pestaña violeta** del borde. Contiene todas las
opciones de la tienda:

Inicio · Mi mini tienda · Mis productos · Publicar oferta · Ventas recibidas ·
Mis pedidos · Inversiones y saldo · Notificaciones · Mis entregas · Soporte ·
Noticias de la tienda · App Android · Salir

El botón «atrás» cierra primero el menú; el fondo oscuro también lo cierra al
tocarlo.

## 3) Ahorro de datos (las fotos quedan en el teléfono)

- **Servidor**: `.htaccess` ahora manda las fotos (JPEG/PNG/GIF/WebP/SVG) con
  caché de **7 días** y los iconos/fuentes de 30 días. Como las fotos subidas
  no cambian de nombre, el teléfono no las vuelve a descargar.
- **App**: el WebView usa la caché HTTP estándar y, **sin internet**, cambia a
  `LOAD_CACHE_ELSE_NETWORK` para mostrar las fotos y páginas ya guardadas.

## 4) Instalación en el servidor

| Archivo | Qué es |
| --- | --- |
| `api-notificaciones.php` | **NUEVO** — endpoint JSON de avisos para la APK |
| `.htaccess` | Reglas de caché de fotos (7 días) |
| `apk/klikcuba-tienda.apk` | Subir aquí la APK nueva (Admin → App Android o FTP) |

**No hay que tocar la base de datos para nada** (la API usa la tabla
`notifications` que ya existe).

## 5) Notas de la compilación

- versionCode 3, versionName 1.2, minSdk 24, targetSdk 34 (sin Gradle:
  aapt2 → ecj → d8 → zipalign → apksigner, firma v1+v2+v3).
- Permisos nuevos: `POST_NOTIFICATIONS`, `FOREGROUND_SERVICE`,
  `FOREGROUND_SERVICE_DATA_SYNC`, `RECEIVE_BOOT_COMPLETED`.
- La APK se firma con `klikcuba.keystore` (nuevo, validez 100 años). Si en el
  teléfono ya estaba la APK vieja, hay que **desinstalarla antes** de
  instalar esta (la firma cambió); las instalaciones nuevas no tienen problema.
