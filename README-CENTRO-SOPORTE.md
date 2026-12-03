# 🛠️ AstroIO v2.5.1 — CENTRO DE SOPORTE UNIFICADO

Una sola pantalla (`game.php?page=soporte`) con **3 pestañas** (Tickets / Bugs /
Sugerencias) **y el icono de soporte antiguo (🛠️)**, igual que el sistema de
tickets de siempre.

## 🎯 Reglas de visibilidad (v2.5.1) — LO NUEVO

| Sistema | Quién lo ve |
|---|---|
| 🎫 **Tickets** | **SOLO el creador y los admins**. Son personales entre el usuario y el equipo. Ningún otro jugador los ve. |
| 🐛 **Bugs** | Cuando el admin **ACEPTA** el reporte → pasa a ser público para **todos los jugadores** (En Proceso / Pendiente Update). Los pendientes y cancelados no los ve nadie salvo el admin. |
| 💡 **Sugerencias** | Recién creadas: **En Revisión** (solo autor + admins). Cuando el admin las **APRUEBA** → públicas para **todos los jugadores** + **FORO de comentarios**. Las rechazadas solo las ve el autor (con el motivo). |

### 💬 Foro de sugerencias
- En las sugerencias **aprobadas** (e implementadas) **todos los jugadores pueden
  comentar**, como un foro: cada comentario muestra autor y fecha, el autor de la
  sugerencia se distingue con la etiqueta "autor".
- El autor recibe un **mensaje interno** cada vez que alguien comenta su sugerencia.
- Botón **"💬 Ver foro →"** en cada tarjeta + contador de comentarios.
- Anti-spam del foro: mínimo 5 caracteres, máximo 20 comentarios por día y unos
  segundos entre comentarios.
- El admin puede **borrar comentarios** desde el panel (moderación).

## 📦 Contenido del paquete (rutas del servidor)

```
CHANGES.md                                          ← editado: entrada v2.5.1 (badge de versión)
install-sugerencias.sql                             ← ACTUALIZADO: + tabla uni1_sugerencias_comentarios
admin.php                                           ← editado: bugreportadmin y sugerenciaadmin redirigen al panel unificado
includes/classes/SugerenciasHelper.class.php        ← editado: visibilidad + comentarios + votos
includes/classes/BugReportHelper.class.php          ← editado: aviso al admin apunta al panel unificado
includes/pages/game/ShowSoportePage.class.php       ← editado: "Mis sugerencias" + foro (sugerVer/sugerComentar)
includes/pages/adm/ShowSupportPage.php              ← REESCRITO: panel admin unificado (3 pestañas)
includes/pages/adm/ShowMenuPage.php                 ← editado: contador del botón único
styles/templates/adm/supportAdminPage.tpl           ← NUEVO: plantilla del panel unificado
styles/templates/adm/ShowMenuPage.tpl               ← editado: UN solo botón 🛠️ Centro de Soporte
styles/templates/game/main.navigation.tpl           ← editado: icono 🛠️ (el de siempre)
styles/templates/game/main.navigation_header.tpl    ← editado: icono bug de la cabecera → centro de soporte
styles/templates/game/page.overview.default.tpl     ← editado: botón ticket del overview → centro de soporte
styles/templates/game/page.soporte.default.tpl      ← editado: icono 🛠️ + foro + mis sugerencias
README-CENTRO-SOPORTE.md                            ← este archivo
```

## 🚀 Instalación (4 pasos)

1. **Copia los archivos** del ZIP a la raíz del juego (respeta las rutas).
   Si tu `admin.php` del servidor es distinto al del repo, NO lo sobrescribas:
   solo cambia los cases `bugreportadmin` y `sugerenciaadmin` para que redirijan:
   ```php
   case 'bugreportadmin':
           HTTP::redirectTo('admin.php?page=support&tab=bugs');
   break;
   case 'sugerenciaadmin':
           HTTP::redirectTo('admin.php?page=support&tab=sugerencias');
   break;
   ```
2. **Ejecuta el SQL**: `install-sugerencias.sql` en phpMyAdmin (base del universo,
   prefijo `uni1_`). Crea las 4 tablas (sugerencias, votos, log, **comentarios**).
   Es seguro ejecutarlo varias veces (CREATE TABLE IF NOT EXISTS).
   No toca las tablas de tickets ni bugs.
3. **Borra la caché de plantillas** (`styles/compiled/` o la carpeta `cache/`).
4. Entra al juego → menú lateral → **🛠️ Centro de Soporte**.
   Admin: `admin.php` → menú → **🛠️ Centro de Soporte** (un solo botón).

## 🎮 Cómo funciona

**Jugador — `game.php?page=soporte`:**
- Pestañas server-side: `&tab=tickets|bugs|sugerencias` (sin JS, ideal para la APK).
- Tickets (privados): crear (asunto + categoría + mensaje), hilo con respuestas del
  equipo (BBCode), responder si no está cerrado. Límite: 3 tickets abiertos.
- Bugs: formulario 1 paso (categoría + título + descripción), mismos límites
  anti-spam de siempre (5/día, 10 activos, cooldown 10 min). Lista pública solo con
  lo APROBADO por el admin; el detalle es público en el mismo estado.
- Sugerencias: crear (título + descripción) → "En Revisión". El autor las sigue en
  **📝 Mis sugerencias** con su estado real. Al aprobarse: públicas, votables y con
  **foro de comentarios**. Botón "💬 Ver foro →" para leer y comentar.

**Admin — `admin.php?page=support` (un solo botón):**
- Pestaña 🎫 **Tickets**: lista con contador, abrir hilo, responder, cerrar/reabrir.
- Pestaña 🐛 **Bugs**: pendientes / en proceso / solucionados / historial.
  Acciones: ✔ Aceptar (lo hace público) / ✖ Cancelar (motivo) / 🛠 Solucionado / 🗑 Borrar.
- Pestaña 💡 **Sugerencias**: en revisión / aprobadas / implementadas / rechazadas.
  Acciones: ✔ Aprobar (la hace pública) / ✖ Rechazar (motivo, lo ve el jugador) /
  🚀 Implementada. Detalle con historial + **moderación del foro** (borrar comentarios).
- Los botones viejos (`?page=bugreportadmin`, `?page=sugerenciaadmin`) redirigen a
  su pestaña: ningún enlace antiguo se rompe.
- El contador `(N)` del botón del menú = tickets abiertos + bugs pendientes +
  sugerencias en revisión.

## 🔄 Compatibilidad

- `page.ticket.*` y `page.bugreport.*` intactos: las páginas antiguas siguen
  funcionando como enlaces directos.
- Las notificaciones internas de bugs/sugerencias ya apuntan al panel unificado.
- Si el SQL nuevo no se ejecuta todavía, el menú admin no se rompe: el contador
  cuenta solo tickets.
