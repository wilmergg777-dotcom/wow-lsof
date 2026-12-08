# Portada reorganizada y rejillas móviles (ronda 3)

Fecha: 2026-12-09 · Rama: `tienda`

## Qué pidió el cliente

1. En la vista principal las ofertas deben salir **de dos en dos** (2 por fila),
   con tarjetas un poco más grandes para que quede bien.
2. En la portada **máximo 6 ofertas**; para ver las demás hay que apretar el
   botón **"Ver todas las ofertas"**.
3. La página de todas las ofertas debe mostrar los productos **3 por fila**.
4. Abajo, **"Mini tiendas de la comunidad"** también **3 por fila**.

## Qué se cambió

### 1) Portada — ofertas de dos en dos, máximo 6 (`index.php`, `assets/style.css`)

- La consulta de "Ofertas de la semana" ahora trae **solo productos con
  descuento** y como máximo **6** (`LIMIT 6`). Antes traía 8 y mezclaba
  productos sin descuento. Así la portada concuerda con la página de ofertas.
- "Publicado hace poco" también quedó limitado a 6 para que la portada no se
  haga eterna.
- En el móvil (≤ 640px) las dos secciones de productos de la portada salen en
  **2 columnas** con tarjetas más cómodas (título 12.5px, precio 15.5px).
- En PC las dos secciones quedan a **3 columnas** (6 ofertas = 2 filas limpias,
  sin quedarse una tarjeta sola).

### 2) Botón "Ver todas las ofertas"

- Ya existía como enlace en el título de la sección; ahora, en el móvil, los
  enlaces de los títulos de sección se ven como un **botón pequeño redondo**
  (fondo violeta claro, borde, 999px de radio) y bajan a su propia fila si el
  título no cabe. Apunta a `productos.php?ofertas=1`.

### 3) Página de ofertas / catálogo / tienda — 3 por fila (`productos.php`, `tienda.php`, CSS)

- Nueva clase `grid-listado` en el catálogo (`productos.php`, también con el
  filtro de ofertas) y en la página de cada tienda (`tienda.php`).
- En el móvil: **3 tarjetas por fila compactas** (título 11.5px a 2 líneas,
  precio 13.5px, textos del vendedor con puntos suspensivos si no caben).
- En PC no cambia nada (auto-relleno igual que antes).
- Las páginas de ofertas de mensajeros y búsqueda de mensajeros siguen con su
  rejilla de siempre (usan `grid-products` pero con tarjetas de texto, no se
  tocó para no aplastarlas).

### 4) Mini tiendas de la comunidad — 3 por fila (`assets/style.css`)

- En el móvil las tarjetas de tienda (portada y `tiendas.php`) pasan a
  **3 por fila**: logo de 46px, nombre a 2 líneas, descripción a 2 líneas,
  insignias más pequeñas con ajuste de línea, botón "Visitar la tienda"
  ocupando el ancho de la tarjeta. Nada se sale de la tarjeta ni de la pantalla.

## Verificación (3 rondas completas, todas aprobadas)

Réplicas HTML fieles al marcado PHP con el CSS real, probadas en navegador con
agent-browser a **360 / 390 / 800 / 1280 px**:

- Ronda 1: rejillas correctas (ofertas 2×6, novedades 2×6, tiendas 3×6 en
  móvil; 3 columnas en PC), 0 desbordes, insignias y tarjetas dentro de los
  límites, botón "Ver todas las ofertas" visible como botón.
- Ronda 2: barrido completo repetido — portada, ofertas, tienda, tiendas,
  panel del vendedor, publicar, mi-tienda y admin en 4 anchos: **0
  desbordes horizontales** (28/28 combinaciones). Revisión visual de montajes.
- Ronda 3: pruebas funcionales — compresor de fotos (3.5 MB → 838 KB con
  miniatura), logo de tienda (→ 180 KB), confirmación de eliminar mini tienda
  abre/cierra bien, chip activo del admin centrado. Rejillas otra vez 13/13.

## Notas

- Este ZIP incluye además los dos commits anteriores que estaban solo en
  local: la ronda 2 móvil completa (caché resuelta con `style.css?v=fecha`,
  categorías 3 por fila, buscador de una fila, eliminar mini tienda con
  borrado total, información completa de la tienda, subida de fotos) y la
  regla de la prueba gratis (borrar la tienda la consume; recrear no da otros
  5 días).
- No hace falta tocar la base de datos: `store_trials` se crea sola.
