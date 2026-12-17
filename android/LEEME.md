# Código fuente de la APK de KlikCuba

WebView de la tienda: https://astroio.duckdns.org/violetero/index.php
- versionCode 212, versionName 2.5 · minSdk 21 (Android 5.0+), targetSdk 34
- Firma v1+v2+v3 con `klikcuba.keystore` (validez 100 años)

## Novedades v2.5

- Menú lateral: nueva opción **Mis suscripciones** (las tiendas que sigues;
  solo esas te notifican sus ofertas, ver CAMBIOS-SUSCRIPCIONES.md).
- El servidor ya sirve `api-notificaciones.php` (antes no existía en el
  repositorio y los avisos push de la app no llegaban).

## Novedades v2.4 (ver CAMBIOS-APK-v2.4.md para el detalle)

- `KlikApp` (Application): capturador de errores desde ANTES de que la
  pantalla exista — cubre también fallos del propio arranque.
- `onRenderProcessGone`: si el motor del WebView muere (crash nativo de
  Chromium), la app se reconstruye y recarga en vez de "cerrarse sola".
- Modo seguro desde la pantalla de reporte (arranque mínimo de una sesión).
- Soporta Android 5.0 en adelante; todas las APIs 23+ con guarda.
- configChanges ampliado: girar/cambiar tema no recarga la actividad.

## Arquitectura v2.3 (una sola clase, sin servicios en segundo plano)

Todo vive en `src/cu/klikcuba/tienda/MainActivity.java` (como la v2.2 que se
distribuye, pero reconstruida y endurecida):

- **La app NUNCA se cierra sola**: cada módulo (menú lateral, avisos, red,
  permisos, diálogo de versión) corre en su propio try/catch. Si algo falla,
  la tienda se abre igual.
- **Capturador de crashes**: si de verdad algo se rompe, el detalle queda en
  `klikcuba_crash.txt` (memoria interna, siempre escribible) y la próxima vez
  se muestra una pantalla con el reporte y botones «Copiar» y «Borrar e
  iniciar». Los crashes guardados de OTRA versión de la app se borran solos.
- **Vista siempre al ancho del teléfono** (`setUseWideViewPort(false)`) para
  que las reglas móviles del CSS se apliquen dentro de la APK.
- **Barra de progreso horizontal** arriba mientras la página carga.
- **Aviso de nueva versión**: consulta `api-version.php` una vez por arranque;
  si el servidor publica un código MAYOR, ofrece «Actualizar ahora».
- **Ubicación**: `onGeolocationPermissionsShowPrompt` pide el permiso del
  sistema ANTES de concederla a la web (el bug de la v1.0 que cerraba la app).
- **Avisos en la app**: consulta `api-notificaciones.php` cada minuto con la
  cookie del WebView mientras la app está abierta; apenas vuelve el internet
  entrega las pendientes. Sin `NotifService` ni `BootReceiver` (más simple y
  a prueba de las restricciones de Android 14+).
- **Pantalla WebView roto**: si el WebView del teléfono está desactivado,
  muestra instrucciones claras en vez de cerrarse.

## Recompilar

1. Descargar build-tools 34 + plataforma 34 (URLs en `scripts/build-apk.sh`):
   - https://dl.google.com/android/repository/build-tools_r34-linux.zip (extrae a `android-14/`)
   - https://dl.google.com/android/repository/platform-34-ext7_r03.zip (extrae a `android-34/`)
   - ecj: https://repo1.maven.org/maven2/org/eclipse/jdt/ecj/3.33.0/ecj-3.33.0.jar
2. Colocar todo en `/home/z/my-project/tools/android-sdk/`, mantener las
   fuentes idénticas en `/home/z/my-project/scripts/apk-src/` (src, res,
   AndroidManifest) y ejecutar `bash build-apk.sh` (ahora falla si falta
   compilar `MainActivity.class`: antes una APK sin esa clase instalaba pero
   "se abría y se cerraba sola").
3. Subir la APK generada en Admin → App Android con **Versión 2.3 / Código de
   versión 210** (el teléfono avisa a los usuarios de actualizar).

Si la tienda cambia de carpeta (ej: /violetero/ → /klikcuba/), hay que
actualizar `BASE_URL` en `src/cu/klikcuba/tienda/MainActivity.java` y
recompilar.
