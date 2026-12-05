# Firma de la APK del servidor

`mc4.keystore` firma todas las APK del servidor (v0.2, v0.3, …).
**La clave debe mantenerse entre versiones**: Android solo deja actualizar
una app instalada si la firma coincide.

- Alias: `mc4`
- Contraseña del almacén y de la clave: `mc4servidor2026`
- RSA 2048, validez hasta ~2057

Firmar una APK construida:

    tools/android-14/apksigner sign \
      --ks apk/firma/mc4.keystore --ks-key-alias mc4 \
      --ks-pass pass:mc4servidor2026 --key-pass pass:mc4servidor2026 \
      --out salida-firmada.apk salida-sin-firmar.apk
