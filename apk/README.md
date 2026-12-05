# apk/ — APK de Modern Combat 4

Espacio de trabajo del APK de Modern Combat 4: Zero Hour y su versión
modificada del servidor privado.

## APK v0.3.1 — URL real corregida tras prueba contra el servidor (2026-12-05)

**Archivo:** `MC4-Servidor-v0.3.1.apk` (1 297 539 091 bytes, MD5
`2597cb7662d81668757f103ac25f30c3`) — sustituye a la v0.3.

La prueba real contra el servidor destapó dos problemas:

1. **La APK apuntaba al host equivocado.** `http://82.29.53.143` ya no sirve
   la web PHP (ahí responde una app Express vieja: «Cannot POST /api/login.php»).
   La web unificada vive en `https://astroio.duckdns.org/MC4/`. `LoginGate`
   ahora usa esa base (TLS válido, Android 10+ lo acepta nativo). Corregido
   recompilando LoginGate → `classes4.dex` e inyectándolo sobre la v0.3
   (`scripts/swap_classes4.py`) + zipalign + firma (misma clave). CRC de las
   242 entradas verificado tras la cirugía.
2. **`api/login.php` responde 500 con credenciales correctas.** Diagnóstico
   por diferencial: usuario/clave malos → 401 JSON limpio; sesión inventada
   → 401; credenciales correctas → 500 con cuerpo vacío. Es el INSERT en
   `sesiones_api`, tabla que falta en la base de datos del VPS (creada por el
   esquema completo `sql/mc4_web.sql`, no presente en la DB ya creada).
   Solución empaquetada: `web-publica/sql/migracion_sesiones_api.sql`
   (CREATE TABLE IF NOT EXISTS `sesiones_api` + `intentos_login`) para
   importar una vez en phpMyAdmin.

Además verificado en esta ronda: `apksigner` puede emitir firma v2 válida para
Android 8 (verificada con `--min-sdk-version 26`) — el bloqueo real del móvil
Android 8 es el `minSdk 29` del puerto de apkvision, no la firma. Librerías
ELF validadas (2× arm64-v8a + 1× arm32) y CRC completo de la APK final.

## APK v0.3 — sistema de versiones de datos (2026-12-05)

**Archivo:** `MC4-Servidor-v0.3.apk` (1 297 539 091 bytes, MD5
`13c5347470ee9c5c7a7f8d96b7731782`) — en `download/` del entorno, NO en el repo.

Qué lleva:

1. **Acceso obligatorio con la cuenta de la web** (igual que v0.2, hook
   reaplicado en `startGame()` y verificado dentro del dex reconstruido).
2. **SISTEMA DE VERSIONES (nuevo):** tras entrar, `LoginGate.comprobarActualizacion()`
   llama a `GET /api/version.php`; si el servidor anuncia una versión mayor que
   la instalada (1.2.3), descarga el paquete con porcentaje (GET con
   `User-Agent MC4-APK/0.3`), comprueba el MD5 si está publicado, cambia los
   archivos del juego en el sitio (escritura a `.mc4tmp` + rename, con control
   de espacio libre vía StatFs) y arranca. Sin servidor o sin actualización,
   arranca normal. El jugador NO reinstala la APK para recibir datos nuevos.
3. **Lado web (nuevo en `web-publica/`):** `api/version.php` (lee
   `public/datos/version.json`), `api/datos.php` (sirve el paquete con soporte
   de rangos para reanudar) y `base_url()` en `includes/funciones.php`.

**Diagnóstico del «no se pudo instalar» de la v0.2:** se verificó la firma de
la v0.3 y de la original de apkvision — **las dos son v3-only** (apksigner con
minSdk 29 firma con v3 solo; la original tiene el mismo perfil). La firma es
válida y no era el problema. Causa probable: instalar sobre la MC4 original
(mismo paquete, firma distinta → Android la rechaza). La guía para el jugador
(quitar la original antes) está en el LEEME-APK entregado.

**Cómo se construyó v0.3 (reproducible):**

| Paso | Herramienta |
| --- | --- |
| Patch smali (`startGame` → `LoginGate.bloquearInicio`) | edit sobre `descompilado/…/SetupActivity.smali` (ya en el repo) |
| `LoginGate.java` v0.3 → `.class` | ecj 3.33 (`java -jar ecj.jar -source 8 -target 8 -cp android.jar`) |
| `.class` → `classes4.dex` | d8 8.2.2 (`--min-api 29`) |
| smali → dexes + arsc | apktool 2.11.1 `b` sobre `descompilado/` → `base.apk` |
| base + original + classes4.dex | `scripts/cirugia_apk.py` (cirugía ZIP, gamedata STORED, 242 entradas) |
| alineado | `zipalign -f 4` |
| firma | `apksigner sign` con `firma/mc4.keystore` (v3) |
| verificación | `apksigner verify` (Verifies, mismo perfil que la original) + chequeo de estructura (4 dexes, 3 libs, arsc, manifest, gamedata) |

Herramientas usadas (autónomas, sin root): apktool_2.11.1.jar, ecj-3.33.0.jar,
build-tools r34 (d8/zipalign/apksigner/aapt) y `platform-34-ext7_r03.zip`
(android.jar) de dl.google.com, uber-apk-signer 1.3.0 (falló con excepción en
la ruta v1; se descartó — apksigner de Google firma bien y con el mismo
perfil que la original).

## APK v0.2 — primera prueba (2026-12-04)

**Archivo:** `MC4-Servidor-v0.2.apk` (entregado en `download/`; NO está en el
repo por tamaño).

Qué lleva esta versión:

1. **Pantalla de acceso obligatoria** — al abrir el juego aparece el acceso
   con *Usuario* y *Contraseña*. Las cuentas son las de la web pública
   (`http://82.29.53.143/`), es decir la base de datos MySQL `mc4_web`
   gestionada por phpMyAdmin. Sin entrar, el juego no arranca.
   - Valida contra `POST /api/login.php` y guarda un token de sesión.
   - En los arranques siguientes revalida con `POST /api/token.php`
     (auto-entrada; la sesión se amplía 7 días con cada uso).
   - Botón **CREAR CUENTA (WEB)** que abre `http://82.29.53.143/registro.php`.
2. **Datos del juego intactos** — `assets/gamedata.zip` va copiado byte a
   byte de la APK original (CRC comprobado: `7e2d1fc3`, idéntico). El juego
   funciona exactamente igual que el original; lo único nuevo es el acceso.
3. **Mismo motor y multijugador** — la APK se conecta al servidor por la red
   virtual n2n (`82.29.53.143:7654`) usando el modo multijugador Wi-Fi local
   del juego.

**Sobre quitar la campaña (fase 3):** los mapas de campaña NO van en archivos
apartes, sino DENTRO de los contenedores propios de Gameloft (`data_1…data_6`
del OBB, índice final con firma `ZET_` y paquetes `.sobfs` con nombre hash)
mezclados con el contenido multijugador. Quitarlos sin romper el juego exige
descifrar ese formato (análisis ya avanzado con `scripts/analizar_obb*.py`).
Solo los vídeos de briefing (`briefing1-5.mp4` + subtítulos, ~55 MB) están
sueltos en el OBB; quitarlos obliga a reconstruir y recomprimir los 2 GB del
paquete, lo que en el entorno de trabajo no era viable en una sola pasada.
Queda como fase 3 junto con el recorte de los paquetes empaquetados.

Cómo se construyó (cirugía a nivel ZIP, sin apktool build):

| Paso | Detalle |
| --- | --- |
| Enganche del login | `SetupActivity.startGame()` ahora llama primero a `LoginGate.bloquearInicio()` (smali parcheado, ver `login-src/`) |
| Nuevo código | `LoginGate` (pantalla + HTTP + token) compilado a `classes4.dex` |
| Datos del juego | `assets/gamedata.zip` copiado bit a bit del original (verificación por CRC) |
| Firma | keystore nueva del proyecto (`firma/mc4.keystore`) + `apksigner` (v3) |

Scripts usados (en `/scripts` del entorno de trabajo, no en el repo):
`patchear_smali.py`, `construir_apk2.py`; código fuente en [`login-src/`](login-src/).

**Prueba recomendada antes de jugar:**
1. Instalar la web en el VPS (`sudo bash instalar-web-publica.sh`) y crear una cuenta.
2. Instalar la APK en un Android 10+ (arm64). Al abrirla debe pedir la cuenta.
3. Conectarse a la VPN n2n y crear/entrar en una partida LAN; comprobar que
   la partida aparece en `partidas.php`.
4. La campaña sigue dentro (datos intactos en v0.2): si se juega, funciona
   como en el original. El recorte llega con la fase 3.

## Identificación del APK original (2026-11-30)

- **Origen:** https://astroio.duckdns.org/de/MC4.apk — 1,2 GB, **de nuevo disponible
  (recomprobado el 2026-12-04: HTTP 200, 1 296 856 042 bytes)**.
- **Paquete:** `com.gameloft.android.ANMP.GloftM4HM` (paquete original de Gameloft para MC4).
- **Tipo:** port de 64 bits de la comunidad, NO es el APK original de 2012. Lo delata el loader
  (`org.apkvision.mc4.Entry` y `com.apkvision.mc4av.SetupActivity`) y las librerías recompiladas.
- **Arquitectura:** solo `arm64-v8a` — `libModernCombat4.so` (4,9 MB), `libModernCombat4arm32.so` (23,7 MB) y `libModernCombat4aot.so` (100 MB).
- **Capa Java mínima:** 3 dex con ~1 MB en total; la lógica del juego vive en las librerías nativas.

## Hallazgos de conexión (primer análisis)

- Descarga de datos del loader: `http://dl.gameloft.com/partners/androidmarket/d.cdn.php`
  (`res/raw/data.txt`, sin tocar: el loader cae a los datos locales si no responde).
- Servicios Gameloft del juego: `http://201205igp.gameloft.com` y
  `https://201205igp.gameloft.com/redir/?from=` — **siguen vivos** (comprobado
  2026-12-04: gllive responde 200), por eso la v0.2 NO los redirige; se
  redirigirán cuando haya endpoints PHP propios que contestar (fase 2b).
- Fallback sin conexión: `http://127.0.0.1:9/offline`
- `eventParameters.json`: telemetría de Gameloft (eventos de campaña, armas usadas, etc.).
- El port juega online mediante el **modo multijugador Wi-Fi local** del juego; la red virtual
  del VPS (carpeta `server/`) hará de "red local" para los jugadores. La ruta de emulador
  (Ruta B) partiría de sustituir las llamadas a `201205igp.gameloft.com`.

## Qué contiene esta carpeta

- `descompilado/` — salida de apktool 2.11.1: `AndroidManifest.xml`, `apktool.yml`,
  `res/` (recursos decodificados), `smali/`, `smali_classes2/`, `smali_classes3/` y `original/`.
- `login-src/` — **código fuente del acceso** (`LoginGate.java` + stub de
  `SetupActivity` para compilar; el stub no entra en la APK).
- `descompilado/gamedata-listado.txt` — índice completo de `assets/gamedata.zip`.
- `descompilado/urls-encontradas.txt` — URLs localizadas en smali, recursos y librerías nativas.

## Sobre la campaña (fase 3 — pendiente)

Los datos del juego viven en `main.1100…obb`, que contiene `data_1…data_6`:
contenedores propios de Gameloft (tabla índice final con firma `ZET_`) con
archivos `.sobfs` de nombre numérico (paquetes de recursos con texturas,
audio, shaders y mapas mezclados). Para poder quitar los mapas de campaña hay
que 1) descifrar el índice `ZET` (nombre → recurso), 2) mapear los nombres
hash con las rutas de campaña y 3) reconstruir el paquete. Se documentó en
`scripts/analizar_obb*.py` del entorno de trabajo.

## No subido a GitHub (por tamaño; se conserva en local)

- `mc4.apk` (1,2 GB) y `MC4-Servidor-v0.2.apk` — APKs, quedan en `download/` del entorno.
- `descompilado/assets/gamedata.zip` (1,17 GB) — los dos `.obb` del juego.
- `descompilado/lib/` (130 MB) — binarios nativos arm64.
