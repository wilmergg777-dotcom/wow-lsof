# CAMBIOS — Menú de administración en vista móvil

Fecha: 9 de diciembre de 2026 · Rama: `tienda`

## Problema

En el panel de administración, al entrar en cualquier opción **en el móvil**
no se veía bien: el menú lateral (Resumen, Pedidos, Productos… los 14
enlaces) se apilaba en vertical **encima** del contenido y además era
`position: sticky`, o sea que se quedaba fijo siguiendo el scroll. Resultado:
la pantalla del teléfono quedaba llena por completo de menú violeta y el
contenido de la opción elegida quedaba abajo del todo, tapado. En la vista
de PC se veía bien porque ahí el menú es la columna fija de 215px.

## Causa (en `assets/style.css`)

```css
.admin-layout { grid-template-columns: 215px 1fr; }
@media (max-width: 860px) { .admin-layout { grid-template-columns: 1fr; } }
.admin-nav { position: sticky; top: 74px; }
```

Con menos de 861px la rejilla pasa a una sola columna: el menú (14 enlaces,
unos 600px de alto) se apila arriba del contenido y, al ser sticky como la
barra superior, cubre el viewport entero al hacer scroll.

## Arreglo

1. **`assets/style.css`** — en móvil (≤ 860px) el menú de administración pasa
   de columna gigante a una **barra de chips horizontal desplazable**:
   - `.admin-nav`: `position: static`, en fila, sin salto de línea, con
     scroll horizontal táctil y sin barra de scroll visible.
   - Cada enlace es una píldora (chip) compacta de una línea; la opción
     activa mantiene su fondo violeta y gana un aro blanco fino.
   - El separador `<hr class="sep">` se oculta y el enlace
     «← Volver a la tienda» se muestra como chip con borde.
   - La vista PC (columna fija + sticky) **no cambia nada**: todo el arreglo
     vive dentro del `@media (max-width: 860px)`.
2. **`admin/admin-header.php`** — el enlace «← Volver a la tienda» lleva la
   clase `admin-volver` (solo para darle su estilo de chip con borde en móvil).
3. **`assets/app.js`** — bloque nuevo al final: al cargar (y al girar o
   cambiar el tamaño de la pantalla) centra en la barra el chip de la opción
   activa, para que siempre se vea dónde estás. En PC no hace nada (ahí el
   menú es la columna fija).

## Verificación (réplica exacta del HTML real + el CSS del sitio)

| Vista | Antes | Después |
|---|---|---|
| Móvil 390×844 | Menú gigante ocupa toda la pantalla, contenido invisible | Barra de chips compacta + contenido visible de inmediato |
| Móvil 360×740 | Igual de tapado | Correcto |
| Tablet 800×900 | Igual de tapado | Correcto; al girar, el chip activo se recentra solo |
| PC 1280×800 | Bien | Igual que antes, sin cambios |

Probado también el desplazamiento de la barra (los 14 chips + Volver caben
desplazando: 1927px de ancho de contenido en 358px de pantalla) y el
centrado del chip activo al entrar en una opción lejana (p. ej. Correo SMTP).

## Archivos tocados

| Archivo | Cambio |
|---|---|
| `assets/style.css` | Bloque nuevo `@media (max-width: 860px)` para `.admin-nav` + gap en `.admin-layout` móvil |
| `admin/admin-header.php` | Clase `admin-volver` en el enlace «← Volver a la tienda» |
| `assets/app.js` | Centrado del chip activo (solo móvil) |
