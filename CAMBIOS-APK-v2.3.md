# Cambios: APK v2.3 (la app ya no se cierra sola) + retoque de «Publicar oferta»

Fecha: 12 de diciembre de 2026 · Rama: `tienda` · APK: `klikcuba-tienda.apk` (versionCode 210)

## 1) APK v2.3 — reconstruida y a prueba de cierres

La v2.2 que se distribuía se cerraba sola al abrirla y su código fuente no
estaba en el repositorio (se perdió con la build). Se reconstruyó COMPLETA
sobre la base v1.2 (menú lateral, avisos, caché de fotos) y se endureció todo:

- **Todo el arranque protegido**: cada módulo corre en su propio try/catch.
  Si el menú, los avisos, la red o el diálogo de versión fallan, la tienda
  se abre igual — un fallo interno ya no puede tumbar la app.
- **Capturador de crashes con pantalla de reporte** (la v2.2 lo tenía, pero
  si el crash ocurría antes o dentro del capturador, la app se cerraba sin
  explicación): el detalle se guarda en memoria interna (`klikcuba_crash.txt`)
  y la próxima vez se ve una pantalla con «Copiar» y «Borrar e iniciar».
  Los crashes guardados de otra versión de la app se descartan solos.
- **WebView roto = pantalla clara**: si el visor web del teléfono está
  desactivado, la app explica cómo activarlo en vez de cerrarse.
- **Restaurados los arreglos de la v1.3 que la v2.2 sí traía y el repo había
  perdido**: vista siempre al ancho del teléfono (wide viewport apagado) y
  ubicación solo con permiso del usuario (diálogo del sistema).
- **Aviso de nueva versión**: consulta `api-version.php`; si el servidor
  publica un código mayor, ofrece «Actualizar ahora» (abre «App Android»).
- **Barra de progreso real** arriba mientras carga la página.
- **Sin servicio en segundo plano** (igual que la v2.2): los avisos se
  consultan cada minuto mientras la app está abierta y apenas vuelve el
  internet se entregan las pendientes. Evita todas las restricciones de
  servicios en primer plano de Android 14+.
- **Manifest** versionCode **210** (instala por encima de cualquier versión
  anterior: 2, 3, 4 o 103/202) y permisos mínimos. Sin `NotifService` ni
  `BootReceiver`.
- **build-apk.sh reforzado**: ahora FALLA si no se compiló `MainActivity.class`
  (antes una APK sin esa clase instalaba bien pero «se abría y se cerraba
  sola» por ClassNotFoundException).

**Importante (firma):** la v2.2 que circula fue firmada con otro keystore que
se perdió. Si al instalar encima el teléfono dice «App no instalada», hay que
DESINSTALAR la app vieja yendo al icono → mantener pulsado → Desinstalar, y
después instalar la v2.3 (se vuelve a iniciar sesión). En los teléfonos con
versiones v1.x firmadas con el keystore actual, la v2.3 instala directamente
encima.

## 2) Publicar oferta: botón limpio

- El selector de archivo real (`#foto_una`) queda oculto a la vista con
  `.input-foto-oculto` (opacity 0, sin display:none para que el botón siga
  abriendo el selector en todos los WebViews). Ya no se ve el «Choose File»
  en inglés al lado de «Elegir una foto»; queda solo el botón violeta y, al
  elegir, la miniatura con «812 KB ✓» y su ✕.

## 3) Verificación (3 rondas completas, todas en verde)

- PUBLICAR a 360/390px: «Elegir una foto» y «Publicar producto» visibles y
  pulsables; subida de foto real de 3,5 MB → miniatura 812 KB ✓, ruta en el
  JSON, ✕ para quitar, segunda foto acumula, input se limpia.
- ADMIN a 360/390px: barra de chips horizontal con el chip activo siempre
  visible, sin desbordes.
- Regresión a 360/390/800/1280px: portada (ofertas 2×6 / 3 en PC, mini
  tiendas 3 por fila, categorías 3 por fila ~105px, buscador en fila
  propia), catálogo/ofertas/tienda 3 por fila compacto, cero desbordes.

## Archivos tocados

| Archivo | Cambio |
|---|---|
| `android/src/cu/klikcuba/tienda/MainActivity.java` | Reescrita (v2.3, a prueba de cierres) |
| `android/AndroidManifest.xml` | versionCode 210 / 2.3, permisos mínimos, sin service |
| `android/res/values/strings.xml` | Textos del reporte de crash y del aviso de versión |
| `android/src/cu/klikcuba/tienda/NotifService.java` | ELIMINADO (avisos ahora dentro de la app) |
| `android/src/cu/klikcuba/tienda/BootReceiver.java` | ELIMINADO (ya no hay servicio que re-arrancar) |
| `android/LEEME.md` | Documentación de la v2.3 y de la recompilación |
| `publicar.php` | Selector de foto oculto (solo el botón «Elegir una foto») |
| `assets/style.css` | Regla `.input-foto-oculto` |
