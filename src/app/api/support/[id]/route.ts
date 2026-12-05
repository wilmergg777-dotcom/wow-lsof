// ============================================================
// API de un ticket de soporte concreto
// - GET    dueño o administrador: ticket completo + conversación
// - PATCH  administrador: estado y prioridad
//          dueño: cerrar o reabrir SU ticket
// - DELETE solo el administrador (elimina el ticket y sus
//          respuestas, la base lo borra en cascada)
// Cada cambio de estado avisa al usuario por el mini correo.
// ============================================================
import { NextResponse } from 'next/server'
import { db } from '@/lib/db'
import { getSessionUser, requireAdmin } from '@/lib/session'
import { SUPPORT_STATUS, SUPPORT_TYPES, isSupportStatus, isSupportPriority } from '@/lib/support'

async function getTicketFor(req: Request, id: string) {
  const sess = await getSessionUser(req)
  if (!sess) return { error: 'Inicia sesión para usar el soporte', status: 401 as const }
  const ticket = await db.supportTicket.findUnique({
    where: { id },
    include: { replies: { orderBy: { createdAt: 'asc' } } },
  })
  if (!ticket) return { error: 'Ticket no encontrado', status: 404 as const }
  const allowed = ticket.userName === sess.user.name || sess.user.role === 'administrador'
  if (!allowed) return { error: 'Este ticket no es tuyo', status: 403 as const }
  return { sess, ticket }
}

// GET /api/support/[id]
export async function GET(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const found = await getTicketFor(req, (await params).id)
  if ('error' in found) return NextResponse.json({ error: found.error }, { status: found.status })
  return NextResponse.json(found.ticket)
}

// PATCH /api/support/[id]
export async function PATCH(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const found = await getTicketFor(req, (await params).id)
  if ('error' in found) return NextResponse.json({ error: found.error }, { status: found.status })
  const { sess, ticket } = found
  const isAdmin = sess.user.role === 'administrador'
  const payload = await req.json().catch(() => ({}))
  const { status, priority } = payload

  // ---- Administrador: cambia el estado y la prioridad ----
  if (isAdmin) {
    const data: { status?: string; priority?: string } = {}
    if (status !== undefined) {
      if (!isSupportStatus(status)) {
        return NextResponse.json({ error: 'Estado del ticket no válido' }, { status: 400 })
      }
      data.status = status
    }
    if (priority !== undefined) {
      if (!isSupportPriority(priority)) {
        return NextResponse.json({ error: 'Prioridad no válida' }, { status: 400 })
      }
      data.priority = priority
    }
    if (!Object.keys(data).length) {
      return NextResponse.json({ error: 'Nada que actualizar' }, { status: 400 })
    }
    const updated = await db.supportTicket.update({ where: { id: ticket.id }, data })
    // Aviso al usuario si el estado cambió (no cuando solo mueve la prioridad)
    if (data.status && data.status !== ticket.status && ticket.userName !== sess.user.name) {
      await db.notification.create({
        data: {
          toName: ticket.userName,
          title: `Tu ticket "${ticket.subject}" está ${SUPPORT_STATUS[data.status as keyof typeof SUPPORT_STATUS].label.toLowerCase()}`,
          body: `El equipo de ${SUPPORT_TYPES[ticket.type as keyof typeof SUPPORT_TYPES]?.label ?? 'soporte'} actualizó el estado de tu ticket a "${SUPPORT_STATUS[data.status as keyof typeof SUPPORT_STATUS].label}". Abre el soporte para ver la conversación.`,
          kind: 'soporte',
        },
      })
    }
    const withReplies = await db.supportTicket.findUnique({
      where: { id: ticket.id },
      include: { replies: { orderBy: { createdAt: 'asc' } } },
    })
    return NextResponse.json(withReplies)
  }

  // ---- Dueño del ticket: solo cerrar o reabrir el suyo ----
  if (status !== 'closed' && status !== 'open') {
    return NextResponse.json(
      { error: 'Solo puedes cerrar o reabrir tu ticket; el estado lo gestiona el equipo' },
      { status: 403 }
    )
  }
  if (status === 'closed' && ticket.status === 'closed') {
    return NextResponse.json({ error: 'Este ticket ya está cerrado' }, { status: 400 })
  }
  const updated = await db.supportTicket.update({
    where: { id: ticket.id },
    data: { status },
  })
  if (status === 'open' && ticket.status === 'closed') {
    // Reabrir avisa a los administradores (vuelve a la cola de trabajo)
    const admins = await db.user.findMany({
      where: { role: 'administrador' },
      select: { name: true },
    })
    const notifications = admins
      .filter((a) => a.name !== sess.user.name)
      .map((a) => ({
        toName: a.name,
        title: 'Ticket reabierto',
        body: `${sess.user.name} reabrió el ticket "${ticket.subject}". Revísalo en tu panel del administrador, pestaña Soporte.`,
        kind: 'soporte',
      }))
    if (notifications.length) await db.notification.createMany({ data: notifications })
  }
  const withReplies = await db.supportTicket.findUnique({
    where: { id: ticket.id },
    include: { replies: { orderBy: { createdAt: 'asc' } } },
  })
  return NextResponse.json(withReplies)
}

// DELETE /api/support/[id] — solo el administrador
export async function DELETE(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const sess = await requireAdmin(req)
  if (!sess) {
    return NextResponse.json(
      { error: 'Solo el administrador puede eliminar tickets' },
      { status: 403 }
    )
  }
  const { id } = await params
  const ticket = await db.supportTicket.findUnique({ where: { id } })
  if (!ticket) {
    return NextResponse.json({ error: 'Ticket no encontrado' }, { status: 404 })
  }
  await db.supportTicket.delete({ where: { id } })
  return NextResponse.json({ ok: true })
}
