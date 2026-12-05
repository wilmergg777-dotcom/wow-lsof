# Cambios: tarjeta de 16 dígitos + APK v1.3 (versión, geo y avisos)

Fecha: 5 de diciembre de 2026 · Rama: `php` · APK: `klikcuba-tienda.apk` (versionCode 103)

## 1) Tarjeta de crédito: 16 dígitos (antes 12)

- `cuenta.php` — «Añadir tarjeta de cobro»: la validación PHP exige ahora
  EXACTAMENTE 16 dígitos (`^\d{16}$`); el formulario usa `pattern="[0-9 ]{16}"`
  y los textos/ejemplo dicen «16 dígitos» (ej: `9225 0698 1234 5678`).
- `mi-tienda.php` — creación/edición de la tienda: la tarjeta de cobro
  obligatoria también pasa a 16 dígitos (validación + textos + placeholder).
- Las tarjetas ya guardadas NO se tocan: la nueva regla aplica a tarjetas
  nuevas o editadas a partir de esta versión.

## 2) Sistema de versión para la APK (aviso de actualización)

- **`api-version.php` (NUEVO)** — endpoint público en JSON con la versión de
  la APK publicada: `{ok, version, code, url, descarga}`. El código entero se
  toma del ajuste `app_version_code` si existe; si no, se deriva de la
  versión (`1.3` → `103`, `1.10` → `110`, `2.0` → `200`).
- **`admin/app-apk.php`** — al subir una APK nueva (o cambiar la versión) se
  puede indicar el **Código de versión** (entero que crece: 102, 103, 104…).
  Si se deja vacío se calcula solo desde el número de versión. El estado
  actual muestra el código junto a la versión.
- **APK (MainActivity)** — al abrirse y con internet consulta
  `api-version.php`; si el código del servidor es MAYOR que el suyo, muestra
  un diálogo «Nueva versión disponible (x.y)» con el botón **Actualizar
  ahora** (abre la página «App Android» para descargar la APK) y «Ahora no».
  Si la consulta falla (sin internet, sin sesión) simplemente no molesta.

## 3) APK v1.3 (versionCode 103)

Sobre la v1.2 (notificaciones en tiempo real + menú lateral + caché de
fotos, ya en el repo) se corrigió el crash de los mapas y se añadió el
aviso de actualización:

- **Geolocalización arreglada (anti-crash)**: el manifest declara
  `ACCESS_FINE_LOCATION` y `ACCESS_COARSE_LOCATION`, y el WebView solo
  concede la ubicación a la página DESPUÉS de que el usuario acepta el
  permiso del sistema (diálogo de Android). En la v1.0 se concedía sin
  permiso y la app se cerraba sola al pedir el mapa la ubicación.
- **Chequeo de versión** (ver punto 2): diálogo de actualización al abrir.
- **Notificaciones en segundo plano** (de la v1.2, ahora sí dentro de la
  APK que se distribuye): `NotifService` en primer plano consulta
  `api-notificaciones.php` cada minuto con la cookie de sesión del WebView,
  muestra las notificaciones del sistema al momento, sobrevive al cierre de
  la app, arranca al encender el teléfono (`BootReceiver`) y entrega las
  pendientes cuando vuelve el internet.
- **Caché de fotos** (de la v1.2): `.htaccess` sirve las fotos con caché de
  7 días (fuentes/iconos 30 días) y el WebView usa caché HTTP; sin internet
  cambia a `LOAD_CACHE_ELSE_NETWORK` y muestra las fotos guardadas. Las
  fotos del chat/soporte y KYC (archivos estáticos de `uploads/`) no se
  vuelven a descargar.
- versionCode **103** / versionName **1.3** · misma firma de siempre, se
  instala encima de la anterior sin desinstalar.

## Archivos tocados

| Archivo | Cambio |
|---|---|
| `cuenta.php` | Tarjeta de cobro 16 dígitos |
| `mi-tienda.php` | Tarjeta de cobro obligatoria 16 dígitos |
| `api-version.php` | NUEVO: versión de la APK en JSON |
| `admin/app-apk.php` | Campo Código de versión + estado |
| `android/AndroidManifest.xml` | versionCode 103 + permisos de ubicación |
| `android/src/cu/klikcuba/tienda/MainActivity.java` | Geo en runtime + chequeo de versión |
