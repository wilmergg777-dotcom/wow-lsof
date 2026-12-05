# Código fuente de la APK de KlikCuba

WebView de la tienda: https://astroio.duckdns.org/violetero/index.php
- versionCode 2, versionName 1.1 · minSdk 24 (Android 7.0+), targetSdk 34
- Firma v1+v2+v3 con `klikcuba.keystore` (validez 100 años)

## Recompilar
1. Descargar build-tools 34 + plataforma 34 (URLs en `scripts/build-apk.sh`):
   - https://dl.google.com/android/repository/build-tools_r34-linux.zip (extrae a `android-14/`)
   - https://dl.google.com/android/repository/platform-34-ext7_r03.zip (extrae a `android-34/`)
   - ecj: https://repo1.maven.org/maven2/org/eclipse/jdt/ecj/3.33.0/ecj-3.33.0.jar
2. Colocar todo en `/home/z/my-project/tools/android-sdk/` y ejecutar `bash build-apk.sh`.
3. Subir la APK generada en Admin → App Android (o copiarla a `apk/klikcuba-tienda.apk`).

Si la tienda cambia de carpeta (ej: /violetero/ → /klikcuba/), hay que actualizar
`START_URL` en `src/cu/klikcuba/tienda/MainActivity.java` y recompilar.
