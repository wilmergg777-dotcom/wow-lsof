# Cambio: Correo real por SMTP + limpieza final del nombre KlikCuba — versión PHP

Rama: `php` · Fecha: 2 de diciembre de 2026

## 1. Correo (SMTP) configurable desde el panel del administrador

### Qué se agregó

**Menú nuevo "Correo (SMTP)" en Administración** (`admin/correo.php`). Ahí se conecta la
tienda con cualquier servidor de correo (Gmail, Yahoo, el del hosting) y ya no depende de
la función `mail()` del servidor, que casi nunca está configurada:

- **Servidor, puerto y seguridad**: STARTTLS (587, recomendado), SSL directo (465) o
  ninguno (solo pruebas locales).
- **Usuario y clave**: la clave se guarda en la base de datos y en pantalla se muestra
  oculta (`••••o123`); si dejas el campo vacío se conserva la actual.
- **Remitente**: correo y nombre que verán los destinatarios ("De:").
- **Casilla "Enviar también las notificaciones al correo"**: cada notificación interna
  (campanita) llega además al buzón del usuario —respuestas del soporte, avisos de
  pedidos, tickets nuevos que avisan a los administradores—. Se puede apagar sin tocar
  el resto.
- **Casilla "No verificar el certificado TLS"**: solo para servidores de correo propios
  con certificado autofirmado.
- **Botón "Enviar correo de prueba"**: envía un correo al buzón que pongas y te dice si
  salió bien (y por dónde: SMTP) o el motivo exacto del fallo.
- Cada guardado y cada prueba queda en el **registro de seguridad** (`smtp_guardado`,
  `correo_prueba`, `correo_error`).

### Motor nuevo: `includes/mailer.php`

Cliente **SMTP escrito en PHP puro** (sockets, sin PHPMailer ni Composer): EHLO,
STARTTLS, SSL directo, AUTH LOGIN, mensaje MIME `multipart/alternative` (texto plano +
HTML simple), asuntos con acentos codificados (RFC 2047), base64 en los cuerpos y
`Message-ID`. Un solo lugar para todo el correo de la web:

| Correo | Página |
| --- | --- |
| Código de verificación al crear cuenta | `registro.php`, `verificar-correo.php` |
| Código para recuperar contraseña | `recuperar.php` |
| Contraseña temporal que manda el admin | `admin/usuarios.php` |
| Notificaciones internas → copia al buzón | `notify()` en `includes/functions.php` |

Comportamiento seguro: si el SMTP falla, `send_mail()` devuelve el motivo sin romper la
página; si no hay nada configurado, se intenta con `mail()` del servidor; y si tampoco,
los códigos se muestran en modo demostración como hasta ahora (nadie se queda
bloqueado).

### Cómo activarlo (2 minutos)

1. Panel de administración → **Correo (SMTP)**.
2. Con **Gmail**: servidor `smtp.gmail.com`, puerto `587`, seguridad `STARTTLS`,
   usuario tu Gmail y como clave una **contraseña de aplicación** (no la normal: se
   crea en `myaccount.google.com/apppasswords` con el doble factor activado).
   Con **Yahoo**: `smtp.mail.yahoo.com`, puerto `465`, seguridad `SSL`.
3. Marca "Activar el envío por SMTP" y "Enviar también las notificaciones al correo".
   Guarda y pulsa **Enviar correo de prueba**.

## 2. Restos del nombre viejo (Violetero) eliminados

Revisión completa de todos los archivos (PHP, CSS, SQL, MD):

- `schema.sql`: encabezado "VIOLETERO" y las instrucciones `CREATE DATABASE violetero`
  / `USE violetero` → **klikcuba**.
- Pie de página: la frase vieja "Hecho con flores violetas." → **"Hecho para Cuba."**;
  la línea ahora queda `© 2026 KlikCuba — Todo en CUP. Hecho para Cuba.`
- Comentario interno con el subdirectorio de ejemplo `/violetcero/` → `/klikcuba/`.

**Importante:** el pie usa el nombre guardado en tu servidor. Si todavía ves
"© 2026 Violetero", tu `includes/config.php` local quedó con el nombre viejo: abre ese
archivo y deja la línea `define('SITE_NAME', 'KlikCuba');` (no hay que tocar nada más).

## Archivos nuevos

| Archivo | Para qué |
| --- | --- |
| `includes/mailer.php` | Ajustes de correo, envío SMTP (PHP puro) y copia de notificaciones al buzón |
| `admin/correo.php` | Panel "Correo (SMTP)": configuración, activación y correo de prueba |

## Archivos modificados

| Archivo | Cambio |
| --- | --- |
| `includes/functions.php` | Carga el mailer y `notify()` manda también el correo |
| `admin/admin-header.php` | Menú "Correo (SMTP)" en Administración |
| `recuperar.php` · `registro.php` · `verificar-correo.php` · `admin/usuarios.php` | Usan `send_mail()` (SMTP si está activo) |
| `admin/seguridad-turnstile.php` | Texto del modo demo apunta al panel de correo |
| `includes/footer.php` · `schema.sql` | Restos de Violetero eliminados |

## Cómo actualizar en tu servidor

Sube los archivos y entra a la tienda: no hay tablas nuevas ni migraciones (los ajustes
viven en la tabla `settings` que ya existe). Luego configura el SMTP en el panel y
envía el correo de prueba.

## Probado

Batería funcional contra un servidor SMTP real de pruebas (arrancado en local con los
tres modos: plano, STARTTLS y SSL): **26 comprobaciones HTTP + 10 de protocolo, todas
pasando** — guardado por la UI, correo de prueba, verificación de registro, código de
recuperación (sin modo demo), contraseña temporal + notificación, avisos de soporte en
las dos direcciones, casilla "notificar" apagada deja de enviar, asuntos y cuerpos con
acentos llegan legibles, y un servidor caído devuelve error controlado sin romper la
web. Además, la batería del sistema de soporte sigue 33/33.

## Fallo típico al configurar (protegido)

- **Poner el correo en el campo «Servidor»** (ej: escribir `astroioxn@gmail.com`
  en Servidor y puerto 587) produce el error
  `No se pudo conectar a astroioxn@gmail.com:587 (getaddrinfo ... Name or service
  not known)`: PHP intenta resolver ese texto como si fuera una máquina y no
  existe. Desde esta versión el panel lo rechaza al guardar con un aviso claro:
  en «Servidor» va el nombre del servidor (`smtp.gmail.com`) y el correo va en
  «Usuario SMTP». Probado de punta a punta con la suite
  `scripts/test-validacion-smtp-host.sh` (6/6).
- **Recordatorio de nombre**: el texto del correo de prueba sale de `SITE_NAME`
  (`admin/correo.php`), que vive en `includes/config.php` del servidor. Si el
  correo de prueba dice «Violetero», falta ejecutar `arreglar-nombre.php`
  (ver CAMBIOS-AUDITORIA.md §2e), que también limpia el «De (nombre)» guardado
  en los ajustes.
