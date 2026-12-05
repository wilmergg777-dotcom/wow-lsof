// ============================================================
// SISTEMA DE SOPORTE DE VIOLETERO — tipos, estados y límites
// Compartido entre el servidor (API) y la interfaz.
//
// Un solo sistema de tickets con tres tipos de asunto:
// - soporte:    dudas con pedidos, pagos, la cuenta…
// - bug:        reportes de fallos de la web
// - sugerencia: ideas para mejorar la tienda
//
// Máximo de tickets ABIERTOS por usuario y tipo (a la vez):
// soporte 10 · bugs 3 · sugerencias 5. Los tickets cerrados o
// resueltos no cuentan: al cerrar uno se libera el cupo.
// ============================================================

export type SupportType = 'soporte' | 'bug' | 'sugerencia'
export type SupportStatus = 'open' | 'in_progress' | 'resolved' | 'closed'
export type SupportPriority = 'baja' | 'normal' | 'alta'

// Máximo de tickets abiertos por usuario y tipo
export const SUPPORT_LIMITS: Record<SupportType, number> = {
  soporte: 10, // tickets de soporte
  bug: 3, // reportes de bug
  sugerencia: 5, // sugerencias
}

export const SUPPORT_TYPES: Record<
  SupportType,
  { label: string; singular: string; plural: string; hint: string; color: string; bg: string }
> = {
  soporte: {
    label: 'Soporte',
    singular: 'ticket de soporte',
    plural: 'tickets de soporte',
    hint: 'Dudas con tus pedidos, pagos, tu cuenta o cualquier gestión en la tienda.',
    color: '#5B21B6',
    bg: '#F3E8FF',
  },
  bug: {
    label: 'Bugs',
    singular: 'reporte de bug',
    plural: 'reportes de bug',
    hint: 'Algo no funciona o se ve mal: cuéntanos qué pasó y dónde para poder arreglarlo.',
    color: '#C7511F',
    bg: '#FDE8E0',
  },
  sugerencia: {
    label: 'Sugerencias',
    singular: 'sugerencia',
    plural: 'sugerencias',
    hint: 'Ideas para mejorar Violetero: productos, entregas, diseño… todo cuenta.',
    color: '#1D6F42',
    bg: '#E7F7E7',
  },
}

export const SUPPORT_STATUS: Record<SupportStatus, { label: string; color: string; bg: string }> = {
  open: { label: 'Abierto', color: '#B45309', bg: '#FEF3C7' },
  in_progress: { label: 'En revisión', color: '#5B21B6', bg: '#F3E8FF' },
  resolved: { label: 'Resuelto', color: '#007600', bg: '#E7F7E7' },
  closed: { label: 'Cerrado', color: '#565959', bg: '#EDEDED' },
}

export const SUPPORT_PRIORITY: Record<SupportPriority, { label: string; color: string }> = {
  baja: { label: 'Baja', color: '#565959' },
  normal: { label: 'Normal', color: '#B45309' },
  alta: { label: 'Alta', color: '#CC0C39' },
}

// Estados que cuentan para el límite de tickets abiertos
export const SUPPORT_OPEN_STATUSES: SupportStatus[] = ['open', 'in_progress']

// Texto del aviso cuando el usuario llega al máximo de un tipo
export function supportLimitMessage(type: SupportType): string {
  const limit = SUPPORT_LIMITS[type]
  const name = SUPPORT_TYPES[type].plural
  return `Llegaste al máximo de ${limit} ${name} abiertos al mismo tiempo. Cierra uno o espera la respuesta del equipo antes de abrir otro.`
}

// ---------- Validación (la usa la API) ----------
export function isSupportType(v: unknown): v is SupportType {
  return v === 'soporte' || v === 'bug' || v === 'sugerencia'
}

export function isSupportStatus(v: unknown): v is SupportStatus {
  return v === 'open' || v === 'in_progress' || v === 'resolved' || v === 'closed'
}

export function isSupportPriority(v: unknown): v is SupportPriority {
  return v === 'baja' || v === 'normal' || v === 'alta'
}

// ---------- Tipos para la interfaz ----------
export type SupportReplyData = {
  id: string
  ticketId: string
  author: string
  isAdmin: boolean
  body: string
  createdAt: string
}

export type SupportTicketData = {
  id: string
  userName: string
  type: SupportType | string
  subject: string
  body: string
  status: SupportStatus | string
  priority: SupportPriority | string
  createdAt: string
  updatedAt: string
  replies?: SupportReplyData[]
}
