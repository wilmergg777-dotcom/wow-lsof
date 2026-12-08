// ============================================================
// API de la conversación de un ticket
// POST /api/support/[id]/replies — añadir una respuesta:
// - El dueño responde en su ticket (si estaba resuelto o
//   cerrado, se reabre automáticamente).
// - El administrador responde como el equipo (respuesta
//   destacada) y el usuario recibe un aviso en el mini correo.
// ============================================================
import { NextResponse } from 'next/server'
import { db } from '@/lib/db'
import { getSessionUser } from '@/lib/session'
import { clip, rateLimit, RATE } from '@/lib/security'

export async function POST(req: Request, { params }: { params: Promise<{ id: string }> }) {
  const sess = await getSessionUser(req)
  if (!sess) {
    return NextResponse.json({ error: 'Inicia sesión para usar el soporte' }, { status: 401 })
  }
  if (!rateLimit(`support-reply:${sess.user.id}`, RATE.write.max, RATE.write.windowMs)) {
    return NextResponse.json(
      { error: 'Demasiadas respuestas seguidas. Espera unos minutos.' },
      { status: 429 }
    )
  }

  const { id } = await params
  const ticket = await db.supportTicket.findUnique({ where: { id } })
  if (!ticket) {
    return NextResponse.json({ error: 'Ticket no encontrado' }, { status: 404 })
  }
  const isAdmin = sess.user.role === 'administrador'
  if (ticket.userName !== sess.user.name && !isAdmin) {
    return NextResponse.json({ error: 'Este ticket no es tuyo' }, { status: 403 })
  }

  const payload = await req.json().catch(() => ({}))
  const bodyText = clip(payload.body, 1000)
  if (bodyText.length < 2) {
    return NextResponse.json({ error: 'Escribe tu respuesta antes de enviar' }, { status: 400 })
  }

  const reply = await db.supportReply.create({
    data: {
      ticketId: ticket.id,
      author: sess.user.name,
      isAdmin: isAdmin && ticket.userName !== sess.user.name, // el admin responde como equipo
      body: bodyText,
    },
  })

  if (isAdmin && reply.isAdmin) {
    // Respuesta oficial del equipo: avisar al usuario por el mini correo
    await db.notification.create({
      data: {
        toName: ticket.userName,
        title: `El equipo respondió a tu ticket "${ticket.subject}"`,
        body: 'Abre el soporte (botón de la barra superior) para leer la respuesta y contestar si hace falta.',
        kind: 'soporte',
      },
    })
    // Un ticket con respuesta del equipo pasa a "en revisión" si seguía abierto
    if (ticket.status === 'open') {
      await db.supportTicket.update({ where: { id: ticket.id }, data: { status: 'in_progress' } })
    }
  } else if (!isAdmin) {
    // El usuario respondió: avisar a los administradores
    const admins = await db.user.findMany({
      where: { role: 'administrador' },
      select: { name: true },
    })
    const notifications = admins
      .filter((a) => a.name !== sess.user.name)
      .map((a) => ({
        toName: a.name,
        title: `Nueva respuesta en el ticket de ${ticket.userName}`,
        body: `"${ticket.subject}": ${bodyText.slice(0, 120)}${bodyText.length > 120 ? '…' : ''} Revísalo en tu panel del administrador, pestaña Soporte.`,
        kind: 'soporte',
      }))
    if (notifications.length) await db.notification.createMany({ data: notifications })
    // Si el usuario responde en un ticket resuelto o cerrado, se reabre
    if (ticket.status === 'resolved' || ticket.status === 'closed') {
      await db.supportTicket.update({ where: { id: ticket.id }, data: { status: 'open' } })
    }
  }

  return NextResponse.json(reply, { status: 201 })
}
