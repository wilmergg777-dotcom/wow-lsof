# apk/ — APK de Modern Combat 4 (rama desde cero)

## 2026-12-05 · NUEVA BASE: APK original de Gameloft con OBB separada

La base anterior (el port de 64 bits de la comunidad, 1,2 GB con
`gamedata.zip` dentro) **se descarta**: daba problemas y su decompilado
(`descompilado/`, `descomprimida/`) se ha borrado de la rama. Se empieza
desde cero con la APK que puso el dueño del proyecto en el servidor:

| Archivo | Tamaño | Qué es |
| --- | --- | --- |
| `https://astroio.duckdns.org/de/MC4.apk` | 27 515 886 B | **APK original de Gameloft** (código), versionCode 12329, versionName `1.2.3e`, minSdk 9, targetSdk 27 |
| `https://astroio.duckdns.org/de/main.1100.com.gameloft.android.ANMP.GloftM4HM.obb` | 2 052 015 324 B | Datos del juego v1100 |
| `https://astroio.duckdns.org/de/patch.12222.com.gameloft.android.ANMP.GloftM4HM.obb` | 15 093 838 B | Parche de datos v12222 (tapa a los archivos repetidos de la main) |

Esta base **instala bien en el teléfono del proyecto** (probada) y mantiene
el paquete original `com.gameloft.android.ANMP.GloftM4HM` con la actividad
lanzadora `.MC4`, `SplashScreenActivity`, `GameInstaller`, `GLiveHTML`,
`IGPFreemiumActivity`, Billing y Facebook — la estructura Java original de
Gameloft (no hay loader de terceros).

## APK v0.5 — CAMPAÑA BLOQUEADA + TODO EL TRÁFICO HACIA EL VPS (2026-12-05)

**Archivo:** `MC4-Servidor-v0.5.apk` (27 650 013 B, MD5
`3e94edc5ea4930a096e71274ac4e9d22`) — entrega:
**<https://gofile.io/d/jiE0pU2l>**. Misma firma del proyecto que v0.4: se
instala encima sin desinstalar. versionCode/Name intactos (12329 /
`1.2.3e`), así que los nombres de las OBB siguen válidos. La OBB NO cambia:
no hay que volver a bajar los 2 GB.

### 1) Campaña fuera, multijugador intacto (cirugía nativa)

Los menús de MC4 son movies gameswf dentro de los packs `.obfs` de la OBB
(inalcanzables sin descifrar), pero **la librería exporta los símbolos** de
los handlers de cada botón. Se neutralizó la ENTRADA de campaña con un
retorno inmediato en el prólogo de tres funciones de `libModernCombat4.so`
(ARM32: `bx lr` 4 B; x86: `ret` 1 B; se devuelve antes de tocar la pila):

| Handler | Vaddr ARM32 | Vaddr x86 | Qué era |
| --- | --- | --- | --- |
| `onEnteringCampaign` | `0x007589FC` | `0x00832140` | botón CAMPAÑA del menú principal (espejo de `onEnteringMultiplayer`) |
| `onStartNewCampaign` | `0x0075ECBC` | `0x0083C670` | «nueva partida» de campaña |
| `onContinueCampaign` | `0x0075EA58` | `0x0083C3B0` | «continuar» campaña |

NO se toca nada del multijugador (`onEnteringMultiplayer`,
`onStartMatchmaking`, `onJoinCustomGame`, `onAskForMPMaps`, `enterMPMode`,
`onStartGame`…) ni `onAskForCampaignMaps` (su pantalla queda inalcanzable).
El botón CAMPAÑA queda inerte: sin pantalla, sin avisos, sin misiones.
Mapas, armas, acciones y modos multijugador: intactos (no se tocó un byte
de lógica de MP ni de los packs de datos). Script:
[`patch_v05_nativo.py`](../../scripts) + inspección previa con capstone
(`inspeccion_prologos_v05.py`).

### 2) Todos los servicios de Gameloft → astroio.duckdns.org

Parcheo literal en sitio (el ELF no se desplaza ni un byte; relleno NUL
cuando el host nuevo es más corto):

- **Nativo**: `gllive.gameloft.com` (mismos 19 caracteres) →
  `astroio.duckdns.org` — `/ope/ServerConfig.php`,
  `/ope/GenericXPlayer_v1.php`; `mc4.eve.gameloft.com:20001` (host+puerto
  como un bloque) → `astroio.duckdns.org:20001`;
  `game-portal.gameloft.com/android/1597/public/scripts` →
  `astroio.duckdns.org/…`; todas las URL de `201205igp.gameloft.com`
  (avisos/ofertas → silencio). Excepciones: `gdid.gameloft.com` (no cabe:
  17→19; el juego usa ID local), `www.gameloft.com/privacy-notice` (legal).
- **Java (smali)**: `livewebapp.gameloft.com` (XPlayer/GLiveHTML:
  `ckecklogin.php`, `settings.php`, `unlock.php`, `glive3d/`),
  `201205igp.gameloft.com`, `secure.gameloft.com/tryandbuy/notifications/`
  y `/android/3g_carrier.php` → `astroio.duckdns.org`. Los enlaces legales
  y Google Play no se tocan. Script: [`patch_v05_smali.py`](../../scripts).
- **`res/raw/data.txt`**: `DYNAMIC:http://dl.gameloft.com/…` →
  `https://astroio.duckdns.org/partners/androidmarket/d.cdn.php`.

### 3) Login (sin cambios respecto a v0.4) y verificación

LoginGate v0.5 (UA `MC4-APK/0.5`) contra `POST /MC4/api/login.php` +
`/api/token.php` + aviso de `/api/version.php`. Comprobaciones en vivo del
VPS al construir: `version.php` → `{"ok":true,"version":"1.2.3"}`;
`login.php` con credenciales falsas → rechazo correcto (MySQL `mc4_web`);
`registro.php` → HTTP 200. **Pendiente en el VPS**: `/ope/*`, `/scripts/*`
y `game-portal` responden 404 y el puerto **20001 está cerrado** — se
entrega `mc4-emulador-fase1-stub.zip` (28 stubs PHP capturadores + LEEME de
despliegue): responde 200 vacío (avisos en silencio) y registra cada
petición real del juego en `mc4-peticiones.log` para construir el emulador
real (fase 2). El puerto 20001 (servidor de partida EVE) es fase 2.

### 4) Técnica de construcción (misma cirugía que v0.4, extendida)

Las 215 entradas de la APK original se conservan byte a byte salvo 4:
`classes.dex` (apktool: enganche LoginGate + URLs v0.5), `data.txt` y las
DOS `libModernCombat4.so` (campaña + endpoints); se añade `classes2.dex`
(STORED). `zipalign -f 4` + `apksigner` con `firma/mc4.keystore`. Scripts:
[`construir_mc4_v05.sh`](../../scripts) +
[`cirugia_mc4_v05.py`](../../scripts). Verificación final sobre el archivo
entregado: 12/12 comprobaciones OK (6 offsets de campaña, GLive/EVE→VPS,
cero residuos gameloft, LoginGate presente, integridad ZIP, firma).

## APK v0.4 — primera entrega sobre la base nueva

**Archivo:** `MC4-Servidor-v0.4.apk` (27 650 013 B) — construida el
2026-12-05 con [`construir_mc4_v04.sh`](../../scripts) + cirugía ZIP. NO
está en el repo por tamaño; se entrega en `download/` del entorno.

1. **Login obligatorio con la cuenta de la web** (mismo sistema que
   v0.2/v0.3, adaptado a esta base):
   - Enganche en `MC4.startWelcomeScreen(I)`: el motor nativo llama a ese
     método para mostrar la pantalla de bienvenida; el smali parcheado
     consulta primero a `LoginGate.bloquearInicio()` y, si devuelve true,
     **no arranca el juego** y enseña el acceso.
   - `LoginGate` obtiene la Activity por reflexión
     (`MC4.getActivityContext()`) y reanuda el flujo con
     `SplashScreenActivity.startCached()` cuando la cuenta se valida.
   - Valida contra `POST https://astroio.duckdns.org/MC4/api/login.php`
     (MySQL `mc4_web`, la base que se gestiona con phpMyAdmin) y revalida
     sesiones con `POST /api/token.php` (7 días por uso). Sin credenciales
     que coincidan NO se entra; no hay modo sin conexión.
   - Botón **CREAR CUENTA (WEB)** abre `registro.php` en el navegador.
2. **Aviso de versión de datos**: tras entrar consulta
   `GET /api/version.php`; si el servidor anuncia datos más nuevos que
   `1.2.3`, lo muestra. En esta base el contenido vive en la OBB (no se
   cambia en caliente como el gamedata del port), así que la entrega de
   contenido será OBB patch / APK nueva.
3. **Técnica de construcción (sin tocar los recursos):**
   - `LoginGate.java` → ecj 3.33 (Java 8) → d8 8.2.2 (`--min-api 9`) →
     `classes2.dex` (17 288 B).
   - Parche smali mínimo en `MC4.smali` (reemplazo exacto del cuerpo de
     `startWelcomeScreen`) → `classes.dex` reconstruido con apktool 2.11.1.
   - **Cirugía ZIP**: se conservan las 215 entradas originales byte a byte
     (`resources.arsc` y librerías idénticas, CRC verificado), se sustituye
     solo `classes.dex` y se añade `classes2.dex` (STORED).
   - `zipalign -f 4` + `apksigner sign` con [`firma/mc4.keystore`](firma/README.md)
     (misma clave del proyecto: si instaló una v0.2/v0.3, actualiza sin
     desinstalar; si instaló la APK ORIGINAL de Gameloft, hay que
     desinstalarla antes — firma distinta).

## Conexión de esta base: endpoints hallados (fase 2b)

URLs extraídas del smali — lista completa en
[`analisis/nueva-base-urls.txt`](analisis/nueva-base-urls.txt):

| Endpoint | Papel | Estado |
| --- | --- | --- |
| `http://dl.gameloft.com/partners/androidmarket/d.cdn.php` | Config de descarga dinámica (`res/raw/data.txt`, texto plano `DYNAMIC:…`) | Vivo; primer punto a redirigir |
| `https://201205igp.gameloft.com/redir/?from=`, `hdloading.php`, `ads/…`, `freemium/hdfreemium.php`, `rewards.php` | IGP: splash, carga, ofertas, recompensas | Vivo (responde 200) |
| `https://livewebapp.gameloft.com/scripts/ckecklogin.php` | **Login Gameloft Live (usuario+contraseña)** | Gancho natural del login de juego |
| `https://livewebapp.gameloft.com/scripts/settings.php`, `unlock.php` | Perfil y trofeos GLive | Igual |
| `https://secure.gameloft.com/tryandbuy/notifications/`, `3g_carrier.php` | Licencias/operadora | Menor |
| `http://127.0.0.1:9/offline` | Fallback sin conexión | Referencia |

Plan (acordado: **la APK conecta DIRECTAMENTE a nuestro servidor, sin VPN ni
red local**): parchear las cadenas de estos endpoints hacia
`astroio.duckdns.org` y levantar los PHP equivalentes en la web pública
(emulador de Gameloft) para que el modo online del juego trabaje contra el
VPS. El multijugador de fondo corre en las librerías nativas ofuscadas
(`libModernCombat4.so`, 24,8 MB arm32 / 31,7 MB x86, libcurl embebido); su
tráfico se dirigirá por el mismo redireccionamiento y el emulador.

## Formato de la OBB (main.1100 + patch.12222)

La OBB es un ZIP con entradas **almacenadas sin comprimir**. Estructura en
3 capas (listado completo en [`analisis/nueva-base-obb-main.tsv`](analisis/nueva-base-obb-main.tsv)):

```
main.1100…obb (ZIP)
├── data_1 … data_6        ← 1,99 GB: CADA data_N es OTRO ZIP (STORED)
│     └── *.obfs / *.sobfs ← paquetes de recursos de Gameloft con nombre hash
├── briefing1-5.mp4 + 55 subtítulos .srt (11 idiomas)  ← campañas, 55 MB sueltos
├── LOGO_Gameloft_640x960.mp4, TP_Transitions.trans, oconf.bar
```

- `patch.12222.obb` repite `data_2/4/5/6` con contenido **más nuevo** y el
  juego los prefiere sobre los de la main (mecanismo clásico Gameloft).
  Contiene `.obfs` (config/scripts) y `.sobfs` (recursos) con nombre hash.
- `data_1` 517 MB, `data_2` 503 MB, `data_3` 781 MB, `data_4` 61 MB,
  `data_5` 2,3 MB, `data_6` 129 MB.
- El índice real de recursos vive dentro de los contenedores (firma `ZET_`
  al final, según el análisis del ciclo anterior con la base vieja, mismo
  formato `.sobfs`). Añadir armas/mapas (fase 3) pasa por ese índice.

## Qué contiene esta carpeta

- `login-src/LoginGate.java` — código fuente del acceso (v0.4, base nueva;
  sin stub: usa reflexión contra `MC4` y `SplashScreenActivity`).
- `firma/mc4.keystore` + `firma/README.md` — clave del proyecto (NO perder).
- `analisis/nueva-base-obb-main.tsv` — listado completo de la OBB main
  (69 entradas, offsets incluidos).
- `analisis/nueva-base-apk-listado.txt` — listado completo de la APK.
- `analisis/nueva-base-urls.txt` — todas las URLs del smali + data.txt.
- El decompilado de esta base NO se sube al repo (peso); se regenera con
  `apktool d -f MC4.apk -o mc4-nueva-out` y está en el entorno de trabajo.

## Historia preservada (base antigua — port comunitario, descartada)

- **v0.2 (2026-12-04):** primera APK con login obligatorio contra la web
  (enganche en `SetupActivity.startGame()` del port, `classes4.dex`,
  cirugía ZIP con gamedata intacta, firma nueva del proyecto).
- **v0.3 / v0.3.1 (2026-12-05):** sistema de versiones de datos (descarga
  sin reinstalar sobre el gamedata del port) + corrección de la URL real de
  la web (`https://astroio.duckdns.org/MC4/`) tras prueba contra el VPS y
  migración `sesiones_api` para phpMyAdmin.
- **Por qué se descarta:** la base del port daba problemas (minSdk 29 que
  excluía Android 8, gamedata dentro de la APK, loader de terceros
  `apkvision`). La base nueva es la APK original de Gameloft: minSdk 9,
  OBB separada y estructura Java auténtica — y el dueño del proyecto la
  probó e instaló bien en su teléfono.
