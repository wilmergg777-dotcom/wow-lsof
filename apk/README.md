# apk/ — APK de Modern Combat 4

Espacio de trabajo del APK de Modern Combat 4: Zero Hour y su versión descompilada.

## Identificación del APK (2026-11-30)

- **Origen:** https://astroio.duckdns.org/de/MC4.apk — 1,2 GB, **de nuevo disponible
  (recomprobado el 2026-12-04: HTTP 200, 1 296 856 042 bytes)**.
- **Paquete:** `com.gameloft.android.ANMP.GloftM4HM` (paquete original de Gameloft para MC4).
- **Tipo:** port de 64 bits de la comunidad, NO es el APK original de 2012. Lo delata el loader
  (`org.apkvision.mc4.Entry` y `com.apkvision.mc4av.SetupActivity`) y las librerías recompiladas.
- **Arquitectura:** solo `arm64-v8a` — `libModernCombat4.so` (4,9 MB), `libModernCombat4arm32.so` (23,7 MB) y `libModernCombat4aot.so` (100 MB).
- **Capa Java mínima:** 3 dex con ~1 MB en total; la lógica del juego vive en las librerías nativas.

## Hallazgos de conexión (primer análisis)

- Descarga de datos del loader: `http://dl.gameloft.com/partners/androidmarket/d.cdn.php`
- Servicios Gameloft del juego: `http://201205igp.gameloft.com` y `https://201205igp.gameloft.com/redir/?from=`
- Fallback sin conexión: `http://127.0.0.1:9/offline`
- `eventParameters.json`: telemetría de Gameloft (eventos de campaña, armas usadas, etc.).
- El port juega online mediante el **modo multijugador Wi-Fi local** del juego; la red virtual
  del VPS (carpeta `server/`) hará de "red local" para los jugadores. La ruta de emulador
  (Ruta B) partiría de sustituir las llamadas a `201205igp.gameloft.com`.

## Qué contiene esta carpeta

- `descompilado/` — salida de apktool 2.11.1: `AndroidManifest.xml`, `apktool.yml`,
  `res/` (recursos decodificados), `smali/`, `smali_classes2/`, `smali_classes3/` y `original/`.
- `descompilado/gamedata-listado.txt` — índice completo de `assets/gamedata.zip`
  (contiene 2 archivos `.obb` de Gameloft: datos principales y parche, ~1,93 GB descomprimidos).
- `descompilado/eventParameters.json` — configuración de telemetría.
- `descompilado/urls-encontradas.txt` — URLs localizadas en smali, recursos y librerías nativas.

## No subido a GitHub (por tamaño; se conserva en local)

- `mc4.apk` (1,2 GB) — APK original de trabajo, queda en el servidor de origen.
- `descompilado/assets/gamedata.zip` (1,17 GB) — los dos `.obb` del juego
  (mapas, armas, texturas); se extraerán en la fase de contenido nuevo.
- `descompilado/lib/` (130 MB) — binarios nativos arm64.

## Estado

Descompilado y analizado. Además, en `descomprimida/` está la APK de la rama
`apk` (Kotlin, «Inicial apk 3.14») copiada aquí para tener todo organizado.

Pendientes:
1. **Login en la APK**: pedir usuario y contraseña al abrir el juego y
   validarlos contra la web pública (`POST http://82.29.53.143/api/login.php`).
2. Extraer los `.obb` para localizar las configuraciones de armas y mapas,
   y trazar cómo el port gestiona el modo online.
3. **Quitar la campaña** del juego para reducir el tamaño de la APK.

