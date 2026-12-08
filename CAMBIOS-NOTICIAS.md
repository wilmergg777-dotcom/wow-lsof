# Cambios: función «Noticias» en el panel de administración

Fecha: 5 de diciembre de 2026 · Rama: `php`

## 1) Qué hace

En **Administración → Noticias** (menú nuevo con el icono de megáfono, debajo
de «Usuarios») el administrador puede publicar una noticia:

1. Escribe el **nombre de la noticia** (hasta 160 caracteres) y la
   **descripción** (hasta 500 caracteres) y le da «Publicar noticia».
2. La noticia llega **a TODOS los usuarios registrados** de la tienda: a cada
   uno le sube el contador de la campanita del menú y le aparece en la página
   **«Notificaciones»** (notificaciones.php), la misma donde llegan los avisos
   de pedidos, ventas e inversiones — justo la parte que se pidió en la foto.
3. Debajo queda el **historial de noticias publicadas**: título, descripción,
   fecha, cuántos usuarios la recibieron, quién la publicó y un botón para
   eliminar el registro del historial (las notificaciones ya entregadas no se
   retiran).

## 2) Detalles técnicos

- **Sin correos masivos**: la noticia se entrega solo como notificación
  interna, con UNA sola consulta SQL (`INSERT … SELECT id FROM users`), así la
  web no se cuelga ni el SMTP se satura aunque haya cientos de usuarios. El
  aviso es inmediato en la campanita y en Notificaciones.
- El título de la notificación llega con el prefijo **📢** para que el usuario
  la distinga de un aviso normal de pedido/venta.
- Cada publicación queda anotada en el registro de seguridad
  (`noticia_publicada` / `noticia_eliminada`).
- El formulario valida longitud y campos obligatorios en el navegador y en
  PHP; todo el panel está protegido con CSRF como el resto.

## 3) Base de datos (tabla NUEVA: `news`)

```sql
CREATE TABLE IF NOT EXISTS `news` (
    `id` INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    `admin_id` INT UNSIGNED NULL,        -- qué admin la publicó
    `title` VARCHAR(160) NOT NULL,        -- nombre de la noticia
    `body` VARCHAR(500) NOT NULL,         -- descripción
    `recipients` INT UNSIGNED NOT NULL DEFAULT 0,  -- a cuántos usuarios llegó
    `created_at` DATETIME NOT NULL,
    INDEX (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

La tabla `notifications` (donde cae el aviso de cada usuario) **ya existe y no
se toca**.

### Cómo activarla en tu base de datos real

- **Opción automática (recomendada):** no hagas nada. Sube los archivos nuevos
  y la web crea la tabla sola la primera vez que se abre (migración v8).
- **Opción manual:** importa en phpMyAdmin el archivo
  **ACTUALIZAR-BD-NOTICIAS.sql** (base `tienda` → pestaña SQL). Es seguro
  ejecutarlo varias veces.

Las instalaciones nuevas ya la crean `install.php` y `schema.sql`.

## 4) Archivos tocados

| Archivo | Cambio |
| --- | --- |
| `admin/noticias.php` | **NUEVO** — panel de noticias: formulario + historial |
| `admin/admin-header.php` | Menú nuevo «Noticias» (icono megáfono) |
| `includes/functions.php` | Migración v8 (tabla `news`, MySQL y SQLite) + la tabla en `ensure_core_tables` |
| `includes/auth.php` | Enganche de la migración v8 |
| `install.php` | Crea `news` en instalaciones nuevas (MySQL y SQLite) |
| `schema.sql` | Crea `news` en instalaciones manuales |
| `ACTUALIZAR-BD-NOTICIAS.sql` | **NUEVO** — parche para la base de datos real |
