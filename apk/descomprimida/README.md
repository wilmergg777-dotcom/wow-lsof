# apk/descomprimida/ — contenido de la rama `apk`

Esto es **la APK descomprimida tal cual** que estaba guardada en la rama
[`apk`](https://github.com/wilmergg777-dotcom/wow-lsof/tree/apk) del repositorio
(commit «Inicial apk 3.14»), copiada aquí a la rama `mc4` para tener todo el
trabajo del APK organizado en un solo sitio.

## Qué contiene

- `AndroidManifest.xml` y `resources.arsc` — binarios compilados (sin decodificar).
- `classes.dex`, `classes2.dex` — código Dalvik.
- `classes_smali.zip`, `classes2_smali.zip` — smali asociado a cada dex.
- `res/`, `assets/`, `META-INF/` — recursos, datos y firma.
- `kotlin/`, `io/`, `*.properties` — metadatos de las librerías (app moderna en
  Kotlin, Gradle 8.11.1 / Kotlin 2.2.20).

## Diferencia con `descompilado/`

| Carpeta | Qué es |
| --- | --- |
| `apk/descomprimida/` | La APK **abierta como ZIP**, archivos en su formato original (manifest binario). Es la base para reempaquetar. |
| `apk/descompilado/` | Salida de **apktool** del MC4: manifest legible, `res/` decodificado y `smali/` editable. Es la base para editar código. |

## Notas

- App identificada como Kotlin moderna (no es el MC4 original de 2012; el MC4
  port está en `descompilado/`).
- No se ha alterado ningún archivo respecto a la rama `apk`.
