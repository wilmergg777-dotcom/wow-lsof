# Cambio: Sistema de Soporte integrado (tickets, bugs y sugerencias) — versión PHP

Rama: `php` · Fecha: 2 de diciembre de 2026

## Qué se agregó

### 1. Botón "Soporte" en la barra superior — entre el buscador y el Saldo

En la barra violeta de arriba, **justo en el medio entre el buscador y el chip de Saldo**,
hay un botón nuevo con icono de salvavidas y el texto "Soporte" (en móvil queda solo el
icono, igual que el saldo). Muestra una insignia amarilla con la cantidad de tickets
abiertos que tienes. También aparece:

- En el menú desplegable de tu cuenta: **"Soporte y reportes"**.
- En el pie de la web, columna Ayuda: **"Soporte, bugs y sugerencias"**.

### 2. Centro de soporte para los usuarios (`soporte.php`)

Página con cabecera violeta y **tres pestañas** con contador:

| Pestaña | Qué es | Máximo ABIERTO por usuario |
| --- | --- | --- |
| **Soporte** | Dudas con pedidos, pagos, la cuenta… | **5** tickets |
| **Bugs** | Reportes de fallos de la web | **10** reportes |
| **Sugerencias** | Ideas para mejorar la tienda | **5** sugerencias |

- Contador "X de N abiertos" + botón amarillo **"+ Abrir un ticket"**.
- Lista de tickets del tipo elegido con insignia de estado, respuestas del equipo y fechas.
- Si llegas al máximo: aviso amarillo y el botón se desactiva. **Cerrar un ticket libera
  el cupo** (los resueltos y cerrados no cuentan para el límite).
- El límite se aplica **en el servidor** (al guardar) y también se comprueba al abrir el
  formulario: no se puede saltar manipulando el navegador.
- Sin sesión te manda a iniciar sesión, como en el resto de la tienda.

### 3. Ticket y conversación (`soporte-nuevo.php`, `soporte-ticket.php`)

- Formulario con asunto (120) y descripción (1500 letras), con límite de frecuencia
  anti-ataque (rate_limit) y CSRF, igual que el resto de la web.
- Conversación ordenada: tu descripción, las respuestas del **equipo** (destacadas en
  violeta) y tus respuestas.
- El usuario puede **cerrar su ticket** o **reabrirlo**. Si responde en uno resuelto o
  cerrado, se **reabre automáticamente** para el equipo.
- Cada respuesta del equipo avisa al usuario por las **notificaciones** (campanita), con
  enlace directo al ticket. Cuando un usuario abre un ticket o reabre uno, avisa a los
  administradores.

### 4. Gestión del soporte en el panel del administrador (`admin/soporte.php`)

Menú nuevo **"Soporte"** en Administración (con insignia roja de tickets pendientes):

- **Resumen por tipo**: abiertos y total de soporte, bugs y sugerencias.
- **Filtros**: por tipo, "solo abiertos" y búsqueda por asunto, usuario o texto.
- **Gestionar un ticket**: conversación completa, **responder como el equipo**, cambiar el
  **estado** (Abierto → En revisión → Resuelto → Cerrado) y la **prioridad**
  (Baja / Normal / Alta), y **eliminar** el ticket con confirmación.
- Cada cambio de estado y respuesta avisa al usuario por notificaciones.
- Queda registrado en el registro de seguridad (security_log) como el resto de acciones.

## Archivos nuevos

| Archivo | Para qué |
| --- | --- |
| `includes/support.php` | Límites, tipos, estados, prioridades, conteos y **migración de tablas** |
| `soporte.php` | Centro de soporte del usuario (pestañas y lista de tickets) |
| `soporte-nuevo.php` | Formulario "Abrir un ticket" |
| `soporte-ticket.php` | Conversación del ticket (responder, cerrar, reabrir) |
| `admin/soporte.php` | Gestión del soporte en el panel del administrador |

## Archivos modificados

| Archivo | Cambio |
| --- | --- |
| `includes/auth.php` | Carga `includes/support.php` y ejecuta su auto-migración |
| `includes/functions.php` | Iconos nuevos (life-buoy, bug, lightbulb, plus, chevron-left) + tablas del soporte en `ensure_core_tables()` |
| `includes/header.php` | Botón "Soporte" entre el buscador y el Saldo + enlace en el menú de la cuenta |
| `includes/footer.php` | Enlace de soporte en la columna Ayuda |
| `assets/style.css` | Estilos del soporte (chips, tarjetas, conversación, insignia admin) |
| `admin/admin-header.php` | Menú "Soporte" con insignia de pendientes |
| `schema.sql` | Tablas `support_tickets` y `support_replies` (MySQL) |
| `install.php` | Crea las dos tablas en instalaciones nuevas (MySQL y SQLite) |

## Cómo activarlo en tu servidor

**No necesitas tocar phpMyAdmin ni importar nada:** la web crea las tablas sola la primera
vez que se abre (auto-migración, igual que las migraciones anteriores). Si prefieres
forzarlo, sube los archivos y entra a cualquier página de la tienda: las tablas
`support_tickets` y `support_replies` se crean automáticamente sin perder datos.

Si quieres crearlas a mano: importa las dos tablas nuevas del final de `schema.sql`.

## Para cambiar los límites

Los máximos están en un solo lugar: `support_limits()` en `includes/support.php`.

```php
function support_limits(): array {
    return ['soporte' => 5, 'bug' => 10, 'sugerencia' => 5];
}
```

Cambia los números y listo: el servidor, los contadores, los formularios y el panel del
administrador usan siempre esos valores.
