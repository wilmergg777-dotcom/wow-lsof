// ============================================================
// API del sistema de soporte (tickets, bugs y sugerencias)
// PARCHES DE SEGURIDAD (iguales al resto de la tienda):
// - El soporte exige sesión: cada usuario solo ve SUS tickets.
// - Límite de tickets abiertos por usuario y tipo en el
//   SERVIDOR (soporte 10 · bugs 3 · sugerencias 5), no se
//   puede saltar editando el navegador.
// - Límite de frecuencia anti-ataque.
// El administrador gestiona todo desde su panel (?all=1).
// ============================================================
import { NextResponse } from 'next/server'
import { db } from '@/lib/db'
import { getSessionUser } from '@/lib/session'
import { clip, rateLimit, RATE } from '@/lib/security'
import {
  SUPPORT_LIMITS,
  SUPPORT_OPEN_STATUSES,
  SUPPORT_TYPES,
  isSupportType,
  type SupportType,
} from '@/lib/support'

// GET /api/support — tickets del usuario con su conversación.
// El administrador puede pedir todos con ?all=1.
export async function GET(req: Request) {
  const sess = await getSessionUser(req)
  if (!sess) {
    return NextResponse.json({ error: 'Inicia sesión para usar el soporte' }, { status: 401 })
  }
  const { searchParams } = new URL(req.url)
  const all = searchParams.get('all') === '1' && sess.user.role === 'administrador'
  const tickets = await db.supportTicket.findMany({
    where: all ? {} : { userName: sess.user.name },
    orderBy: { updatedAt: 'desc' },
    take: 200,
    include: { replies: { orderBy: { createdAt: 'asc' } } },
  })
  return NextResponse.json(tickets)
}

// POST /api/support — abrir un ticket (soporte, bug o sugerencia)
export async function POST(req: Request) {
  const sess = await getSessionUser(req)
  if (!sess) {
    return NextResponse.json({ error: 'Inicia sesión para abrir tickets' }, { status: 401 })
  }
  if (!rateLimit(`support:${sess.user.id}`, RATE.write.max, RATE.write.windowMs)) {
    return NextResponse.json(
      { error: 'Demasiadas acciones seguidas. Espera unos minutos.' },
      { status: 429 }
    )
  }

  const payload = await req.json().catch(() => ({}))
  const { type, subject, body } = payload
  if (!isSupportType(type)) {
    return NextResponse.json(
      { error: 'Elige el tipo de ticket: soporte, bug o sugerencia' },
      { status: 400 }
    )
  }
  const subjectText = clip(subject, 120)
  const bodyText = clip(body, 1500)
  if (subjectText.length < 4) {
    return NextResponse.json({ error: 'Escribe un asunto de al menos 4 letras' }, { status: 400 })
  }
  if (bodyText.length < 10) {
    return NextResponse.json(
      { error: 'Describe tu caso con al menos 10 letras para que el equipo pueda ayudarte' },
      { status: 400 }
    )
  }

  // Límite por usuario y tipo: solo cuentan los tickets abiertos
  const openCount = await db.supportTicket.count({
    where: {
      userName: sess.user.name,
      type,
      status: { in: SUPPORT_OPEN_STATUSES },
    },
  })
  if (openCount >= SUPPORT_LIMITS[type as SupportType]) {
    return NextResponse.json(
      {
        error: `Llegaste al máximo de ${SUPPORT_LIMITS[type as SupportType]} ${SUPPORT_TYPES[type as SupportType].plural} abiertos. Cierra uno o espera la respuesta del equipo antes de abrir otro.`,
      },
      { status: 400 }
    )
  }

  const ticket = await db.supportTicket.create({
    data: {
      userName: sess.user.name,
      type,
      subject: subjectText,
      body: bodyText,
    },
    include: { replies: true },
  })

  // Avisar a los administradores por el mini correo (si el autor no es el admin)
  if (sess.user.role !== 'administrador') {
    const admins = await db.user.findMany({
      where: { role: 'administrador' },
      select: { name: true },
    })
    const notifications = admins
      .filter((a) => a.name !== sess.user.name)
      .map((a) => ({
        toName: a.name,
        title: `Nuevo ticket de ${SUPPORT_TYPES[type as SupportType].label.toLowerCase()}`,
        body: `${sess.user.name} abrió el ticket "${subjectText}". Revísalo en tu panel del administrador, pestaña Soporte.`,
        kind: 'soporte',
      }))
    if (notifications.length) await db.notification.createMany({ data: notifications })
  }

  return NextResponse.json(ticket, { status: 201 })
}
