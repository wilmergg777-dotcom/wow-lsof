# Novedades APK v2.4 (versionCode 211) — a prueba de "se cierra sola"

Fecha: 2026-12-16

## Problema que ataca

Varios usuarios reportan que la app "se cierra sola" al abrirla, mientras a
otros les funciona normal. La v2.3 ya blindaba todo el código Java (try/catch
en cada módulo + capturador de crashes), pero quedaba UN tipo de cierre que
ningún try/catch de Java puede detener: **el crash nativo del motor del
WebView (Chromium)**. Cuando Chromium muere (memoria, versión vieja del
visor, bug del fabricante), Android mata la app entera. Eso explica el
comportamiento errático: depende del teléfono y de su WebView, no del
usuario.

## Qué cambia en v2.4

1. **Rescate del motor del WebView (`onRenderProcessGone`, API 26+)**: si
   Chromium muere, la app SOBREVIVE — destruye el visor roto, crea uno
   nuevo y recarga la última página automáticamente. Devolver `true` le
   dice a Android "yo me encargo" y el proceso de la app no se mata. En
   Android 5/6/7 el sistema no emite este aviso (no se llama) y no cambia
   nada: ahí el fix es el capturador + modo seguro.
2. **Capturador de crashes desde el arranque de la aplicación**: nuevo
   `KlikApp` (Application) instala el capturador en `attachBaseContext`,
   ANTES de que exista cualquier pantalla. Antes se instalaba dentro de
   MainActivity, así que un fallo durante el propio `super.onCreate()` se
   perdía. Ahora todo error de Java queda guardado y se muestra con
   «Copiar», «Borrar e iniciar» y el nuevo «Iniciar en modo seguro».
3. **Modo seguro**: botón nuevo en la pantalla de reporte. Arranca la sesión
   con lo mínimo (sin avisos, sin comprobación de versión, sin callbacks de
   red) para diagnosticar si el problema venía de un módulo; solo dura esa
   sesión, el próximo arranque es normal.
4. **Android 5.0 en adelante (minSdk 21, antes 24)**: ahora también instala
   en Android 5.x y 6.x. Todas las llamadas de API 23+ están protegidas
   (try/catch de Throwable —incluye NoSuchMethodError— o guardas
   SDK_INT); la auditoría estática cubre las 60+ APIs usadas.
5. **`configChanges` ampliado** (screenLayout, smallestScreenSize, density,
   uiMode): girar el teléfono, cambiar densidad o activar el modo oscuro ya
   no recrea la actividad (menos recargas, menos superficie de fallo).
6. Seguimiento de la última página visitada para reconstruir el WebView
   justo donde el usuario estaba. User-Agent de avisos actualizado a
   KlikCubaApp/2.4.

## Verificación realizada

- Compilación limpia (aapt2 → ecj → d8 → zipalign → apksigner).
- Firma v1+v2+v3 verificada por `apksigner verify`: instala en Android 5–6
  (solo v1), 7–10 (v1/v2) y 11+ (exige v2).
- `aapt2 dump badging`: versionCode 211, versionName 2.4, sdkVersion 21,
  targetSdkVersion 34, permisos correctos.
- `aapt2 dump xmltree`: `.KlikApp` registrada como Application, activity
  exported, configChanges ampliado presentes en el manifest compilado.
- classes.dex contiene MainActivity + KlikApp (el build FALLA si falta
  alguna — protección añadida tras el incidente de la v2.2).
- Auditoría estática de compatibilidad (scripts/auditar_compat_apk.py):
  60+ APIs del framework contra el rango API 21–34, con sus guardas;
  resultado: COMPATIBLE Y BLINDADA.
