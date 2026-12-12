# Fotos al vuelo al publicar + vista móvil garantizada (ronda 4)

Fecha: 2026-12-12 · Rama: `tienda`

## Los dos problemas que reportó el cliente

1. **"Sigo viendo la vista móvil igual"** (admin y tienda entera).
2. **La foto al crear una oferta nunca se sube**: al crear la mini tienda el
   logo sube y funciona 100%, pero al publicar un producto se elige la foto y
   de ahí no pasa.

## Causas encontradas (con la referencia que dio el cliente)

### 1) La vista móvil "igual": la app abría la web como escritorio encogido

La APK configuraba el WebView con `setUseWideViewPort(true)` +
`setLoadWithOverviewMode(true)`. En algunos teléfonos el WebView ignora el
`<meta viewport>` de la web y dibuja la página a 980px encogida: ninguna regla
móvil del CSS se aplica (menú admin gigante, categorías grandes, buscador
apretado) aunque el servidor tenga todo bien. **Solución doble:**

- **APK v1.3** (versionCode 4): `setUseWideViewPort(false)` +
  `setLoadWithOverviewMode(false)` → el WebView dibuja SIEMPRE al ancho del
  teléfono y todas las reglas móviles funcionan. APK reconstruida y firmada.
- **CSS reforzado**: el corte de las reglas móviles de categorías, buscador y
  rejillas pasa de 640px a **860px** (igual que el panel admin) → también las
  tablets verticales y cualquier pantalla rara reciben el layout de móvil.

### 2) La foto de la oferta nunca se subía

El selector de producto usaba un input **múltiple** (`multiple` + hasta 6
archivos juntos) y reasignaba los archivos comprimidos al input con
`DataTransfer` antes de enviar todo junto con el formulario. Esa cadena (elección
múltiple en el WebView → reasignación → POST gigante) era la que fallaba en el
teléfono. El logo de la mini tienda, en cambio, sube UNA foto en su propia
petición y funciona siempre. **Solución:** publicar.php ahora usa el patrón del
logo:

- Botón **"Elegir una foto"** (se toca las veces que haga falta, hasta 6).
- Cada foto se comprime en el navegador (3,5 MB → ~800 KB) y **se sube al
  momento en su propia petición** al nuevo `subir-foto.php`, que responde con
  la ruta en JSON.
- La miniatura aparece enseguida con **"812 KB ✓"** y una ✕ para quitarla;
  la ruta se guarda en el JSON `photos` del formulario.
- Al publicar el producto **ya no viajan archivos pesados**, solo el JSON de
  rutas → no hay POST gigante, no hay `DataTransfer`, no hay selector múltiple.
- Mensajes claros si algo falla (sesión caducada, límite del servidor, cuota de
  la biblioteca, formato no admitido).
- Sin JavaScript sigue habiendo un selector múltiple clásico (`<noscript>`) y
  el PHP conserva el procesamiento de `photo_files[]` como respaldo.

## Otros cambios

- **Categorías aún más chiquitas** en móvil: 3 por fila con tarjetas de
  ~105-114px (icono 30px, letra 11.5px).
- **Buscador en fila separada** garantizado hasta 860px.
- Rejillas móviles (ofertas 2 por fila, catálogo 3 por fila, mini tiendas 3 por
  fila) ahora activas hasta 860px; en PC nada cambia.

## Verificación (3 rondas completas, aprobadas)

- Ronda 1: rejillas y buscador a 360/390/800/1280 (16 chequeos, 0 desbordes);
  subida E2E en navegador: foto de 3,5 MB → miniatura "812 KB ✓", ✕, ruta en
  JSON; segunda foto se agrega a la cola (2 rutas).
- Ronda 2: pruebas funcionales (compresor del logo, confirmación de borrado de
  la mini tienda, chip del admin centrado) + barrido de desbordes de 7 páginas
  × 4 anchos (28/28 limpios) + revisión visual.
- Ronda 3: repaso final 16/16 con 0 desbordes y subida al vuelo funcionando.
- APK: reconstruida, firmada (v1+v2+v3) y verificada con aapt2
  (versionCode 4 / versionName 1.3).

## Archivos

- `subir-foto.php` (NUEVO): sube una foto por petición con JSON de respuesta.
- `publicar.php`: selector único "Elegir una foto" + respaldo noscript.
- `assets/app.js`: módulo de subida al vuelo (compresión reutilizada).
- `assets/style.css`: cortes móviles a 860px, categorías más chiquitas,
  estados de subida (amarillo pulsante = subiendo, verde = lista, rojo = fallo).
- `android/src/cu/klikcuba/tienda/MainActivity.java` + `apk/klikcuba-tienda.apk`:
  WebView al ancho del teléfono y APK v1.3 firmada.
