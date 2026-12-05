# Cambio 12: Sistema de Soporte integrado (tickets, bugs y sugerencias)

Fecha: 2 de diciembre de 2026 · Rama: `tieda-Vio`

## Qué se agregó

### 1. Botón "Soporte" en la barra superior

En la barra violeta de arriba, **entre el buscador y la cuenta** (zona central de la barra,
junto al área del saldo/billetera) hay un botón nuevo con icono de salvavidas y el texto
"Soporte". Al pulsarlo se abre el sistema de soporte en una ventana modal, sin salir de la
página donde estés. Muestra una insignia amarilla con la cantidad de tickets abiertos que
tienes (se actualiza cada 15 segundos).

Además, el enlace **"Servicio al Cliente"** de la barra secundaria (la de "Todo", "Mini
Tiendas"…) también abre el mismo sistema de soporte (antes no hacía nada).

### 2. Sistema de soporte (ventana modal, estilo de la tienda)

Ventana con cabecera violeta (los mismos colores de la marca: `#5B21B6` → `#4C1D95`) y tres
pestañas, inspirado en la captura de referencia pero con el estilo de Violetero:

| Pestaña | Qué es | Máximo ABIERTO por usuario |
| --- | --- | --- |
| **Soporte** | Dudas con pedidos, pagos, la cuenta… | **10** tickets |
| **Bugs** | Reportes de fallos de la web | **3** reportes |
| **Sugerencias** | Ideas para mejorar la tienda | **5** sugerencias |

- El contador de cada pestaña muestra "X de N abiertos", igual que la referencia.
- Los límites se aplican **en el servidor**: no se pueden saltar editando el navegador.
  Solo cuentan los tickets **abiertos o en revisión**; al cerrar uno se libera el cupo.
- Cada ticket tiene asunto + descripción, conversación con el equipo, estado
  (Abierto / En revisión / Resuelto / Cerrado) y fecha.
- El usuario puede **cerrar su ticket** o **reabrirlo**; si responde en uno resuelto o
  cerrado, se reabre solo.
- Las respuestas del equipo avisan al usuario por el **mini correo interno** (pestaña con
  la insignia del sobre) y quedan en la conversación del ticket.
- Sin cuenta no se puede abrir tickets (se pide iniciar sesión, como en la billetera).

### 3. Gestión del soporte en el panel del administrador

Pestaña nueva **"Soporte"** en el Panel del administrador (con insignia roja de tickets
pendientes, se revisa cada 20 s). Desde ahí el administrador puede:

- Ver el **resumen por tipo** (cuántos abiertos hay de soporte, bugs y sugerencias).
- **Filtrar** por tipo, solo abiertos y buscar por asunto o nombre de usuario.
- Abrir un ticket y leer **toda la conversación**.
- **Responder como el equipo** (la respuesta se destaca en violeta para el usuario y le
  llega el aviso por el mini correo).
- Cambiar el **estado**: Abierto → En revisión → Resuelto → Cerrado (cada cambio avisa al
  usuario por el mini correo).
- Fijar la **prioridad**: Baja / Normal / Alta.
- **Eliminar** un ticket (con confirmación), por ejemplo spam o duplicados.

## Archivos nuevos

| Archivo | Para qué |
| --- | --- |
| `src/lib/support.ts` | Tipos, estados, colores y **límites** del soporte (cambiar los máximos aquí) |
| `src/app/api/support/route.ts` | API: listar y crear tickets (aplica los límites por usuario) |
| `src/app/api/support/[id]/route.ts` | API: leer, cambiar estado/prioridad y eliminar un ticket |
| `src/app/api/support/[id]/replies/route.ts` | API: conversación del ticket (usuario ↔ equipo) |
| `src/components/store/SupportCenter.tsx` | Ventana modal de soporte para los usuarios |
| `src/components/store/SupportAdmin.tsx` | Pestaña "Soporte" del panel del administrador |

## Archivos modificados

| Archivo | Cambio |
| --- | --- |
| `prisma/schema.prisma` | Modelos nuevos `SupportTicket` y `SupportReply` |
| `src/lib/store.ts` | Estado global `supportOpen` + acciones `openSupport` / `closeSupport` |
| `src/components/store/TopNav.tsx` | Botón "Soporte" en la barra superior + "Servicio al Cliente" abre el soporte |
| `src/components/store/StoreApp.tsx` | Monta el modal `<SupportModal />` |
| `src/components/store/AdminPanel.tsx` | Pestaña "Soporte" con insignia de pendientes |

## Cómo activarlo

```bash
# 1. Actualizar la base de datos con las tablas nuevas (SQLite, sin perder datos)
npm run db:push

# 2. Arrancar la web
npm run dev        # desarrollo
npm run build && npm run start   # producción
```

> La primera vez que uses la web después de actualizar, Prisma crea las dos tablas nuevas
> automáticamente si arrancas con `npm run db:push`. No se pierde ningún dato: solo se
> **añaden** tablas.

## Para cambiar los límites

Los máximos están en un solo lugar: `SUPPORT_LIMITS` en `src/lib/support.ts`.

```ts
export const SUPPORT_LIMITS: Record<SupportType, number> = {
  soporte: 10,     // tickets de soporte
  bug: 3,          // reportes de bug
  sugerencia: 5,   // sugerencias
}
```

Cambia los números y listo: el servidor, el contador de la ventana y el panel del
administrador usan siempre esos valores.
