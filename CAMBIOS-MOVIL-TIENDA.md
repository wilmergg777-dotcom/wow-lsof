# CAMBIOS — Vista móvil de toda la tienda + error al crear mini tienda + ubicación completa

Fecha: 9 de diciembre de 2026 · Rama: `tienda`

## Resumen

Tres arreglos pedidos: (1) revisar TODO el sitio para problemas de vista móvil
como el que tenía el menú del panel de administración, (2) el error al crear
una mini tienda (daba error, pero al refrescar la tienda estaba creada),
(3) mostrar la información completa de la tienda al crearla: ubicación,
provincia y municipio. Todo probado con el sitio real corriendo (PHP 8.3 +
SQLite en pruebas locales) y en navegador con vista móvil.

---

## 1) Error al crear una mini tienda (ARREGLADO — causa raíz)

**Síntoma**: al darle al botón «Abrir mi mini tienda gratis», aparecía un
error en pantalla, pero al refrescar la tienda sí estaba creada.

**Causa exacta** (`mi-tienda.php`, línea de los avisos al administrador):

```php
foreach (db()->query("SELECT id FROM users WHERE role = 'admin' AND id != ?")->fetchAll() as $adm) {
```

`PDO::query()` NO puede ejecutar un placeholder `?` sin bindear: prepara la
consulta en el servidor MySQL y la ejecuta al instante **sin ningún
parámetro**, y MySQL/MariaDB responde el error 2031 *«No data supplied for
parameters in prepared statement»* → PDOException sin capturar → **pantalla
de error**. La fila del INSERT de la tienda ya estaba guardada (autocommit),
por eso al refrescar la tienda aparecía «Ya tienes tu mini tienda». Ocurría
SIEMPRE al crear tienda, fueras admin o no, porque la consulta tiene un `?`
en todos los casos.

En `db.php` la conexión usa `PDO::ATTR_EMULATE_PREPARES => false`
(prepares nativos), que es justamente el modo en que MySQL lanza ese error.

**Arreglo**:
- La consulta ahora es un `prepare()` + `execute()` con su parámetro
  bindeado (correcto en todos los motores).
- **Todo el bloque de avisos** (notificación de apertura + avisos a los
  administradores) quedó dentro de un `try/catch`: la tienda YA está creada
  en la base de datos, así que un fallo de correo, de notificación o de la
  tabla de avisos **nunca más puede dar pantalla de error al crear la
  tienda**. Si algo falla, se registra en el log de seguridad
  (`aviso_tienda_fallo`) y la creación termina bien.
- Búsqueda en todo el sitio: ese patrón (`query()` con `?` sin bind) era el
  único en todo el código — ningún otro lugar lo tiene.

**Probado end-to-end** (sitio real): registro/login → crear tienda desde el
formulario con mapa, banco y fotos → aterriza en el Panel del Vendedor con
el aviso verde «¡Tu mini tienda está abierta!» y **cero errores** en el log
de PHP. Se creó una segunda tienda como admin y también sin errores.

---

## 2) Información completa de la tienda (ubicación, provincia, municipio)

**Antes**: la página pública de la tienda (`tienda.php`) solo mostraba
nombre, descripción, vendedor y estrellas. La ubicación guardada al crear la
tienda no se veía por ningún lado.

**Ahora** el encabezado violeta de la tienda muestra una fila nueva de
insignias con:

- **Provincia · Municipio** (ej.: «La Habana · Plaza de la Revolución»),
- **Dirección exacta** si la tiene (ej.: «Calle Martí, No 12, entre Central y Maceo»),
- **Ver en Google Maps** — enlace directo a las coordenadas exactas que el
  vendedor marcó en el mapa al crear/editar la tienda.

Se muestra solo lo que exista (si un vendedor no puso municipio, se ve solo
la provincia; si no marcó el mapa, no sale el enlace). Añadida la clase CSS
`.badge-loc` (insignia blanca translúcida para el fondo violeta) y en móvil
el encabezado de la tienda es más compacto (foto y título más pequeños,
menos padding). Probado con dos tiendas reales creadas en las pruebas:
La Habana/Plaza de la Revolución y Matanzas/Cárdenas — ambas muestran su
ubicación completa en móvil y PC.

---

## 3) Auditoría de vista móvil de TODA la tienda

Se revisaron 12 páginas clave (inicio, producto, carrito/checkout, pedidos,
cuenta, mi tienda, tienda, panel del vendedor, ventas, notificaciones,
soporte y login) con un detector automático de desbordamiento horizontal a
390px de ancho, más revisión visual con capturas a 360, 390, 800 y 1280px.

**Problema encontrado y corregido (afectaba a TODAS las páginas)**:

- **El buscador no bajaba a su propia fila en móvil.** El CSS le da
  `flex: 1` (base flexible 0%), así que para el cálculo del salto de línea
  del encabezado el buscador «medía 0px»: no saltaba de fila y quedaba
  apretado en la primera fila junto a los iconos, viéndose como una franja
  blanca cortada en el borde derecho de la pantalla con el botón amarillo
  medio fuera (el campo de búsqueda quedaba inutilizable). El CSS de móvil
  ya pedía `width: 100%`, pero la base flexible 0% lo anulaba. **Arreglo**:
  `flex-basis: 100%` en la regla de móvil, con lo que el buscador ocupa su
  propia fila completa, como se ve en la captura del inicio.

**Lo que ya estaba bien (no se tocó)**: todas las tablas del sitio (19
archivos) ya van dentro de `.table-wrap` con scroll horizontal táctil; las
cuadrículas de productos/tiendas/categorías ya se adaptan; el detalle de
producto ya pasa a una columna; los métodos de pago ya apilan; el menú del
panel admin quedó corregido en el commit anterior; el encabezado ya
compactaba sus iconos en pantallas estrechas.

**Resultado final**: cero desbordes horizontales en las 12 páginas a 390px;
verificación visual correcta también a 360px (móvil pequeño), 800px (tablet)
y 1280px (PC, sin cambios).

---

## Archivos tocados

| Archivo | Cambio |
|---|---|
| `mi-tienda.php` | Arreglo del error al crear tienda: consulta con placeholder bindeado + bloque de avisos blindado con try/catch |
| `tienda.php` | Fila de ubicación completa (provincia · municipio, dirección, Google Maps) en el encabezado de la tienda |
| `assets/style.css` | `flex-basis: 100%` al buscador en móvil (bug de todas las páginas) + clase `.badge-loc` + encabezado de tienda compacto en móvil |
