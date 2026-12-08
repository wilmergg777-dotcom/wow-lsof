'use client'
// ============================================================
// SISTEMA DE SOPORTE DE VIOLETERO (modal, estilo de la tienda)
// Un solo sistema de tickets con tres pestañas:
// - Soporte:    dudas con pedidos, pagos, la cuenta…
// - Bugs:       reportes de fallos de la web
// - Sugerencias: ideas para mejorar
// Se abre con el botón de la barra superior (entre el buscador
// y la cuenta). Máximo de tickets ABIERTOS por usuario y tipo:
// soporte 10 · bugs 3 · sugerencias 5; cerrar uno libera el
// cupo. Las respuestas del equipo avisan por el mini correo.
// ============================================================
import { useCallback, useEffect, useState } from 'react'
import {
  Bug,
  ChevronLeft,
  LifeBuoy,
  Lightbulb,
  MessageSquare,
  Plus,
  RefreshCw,
  Send,
  X,
} from 'lucide-react'
import { toast } from 'sonner'
import { useStore, STORE_NAME } from '@/lib/store'
import { api } from '@/lib/api'
import {
  SUPPORT_LIMITS,
  SUPPORT_OPEN_STATUSES,
  SUPPORT_PRIORITY,
  SUPPORT_STATUS,
  SUPPORT_TYPES,
  supportLimitMessage,
  type SupportStatus,
  type SupportTicketData,
  type SupportType,
} from '@/lib/support'

const TYPE_ICONS: Record<SupportType, typeof Bug> = {
  soporte: LifeBuoy,
  bug: Bug,
  sugerencia: Lightbulb,
}

// ---------- Contador de tickets abiertos (para la insignia) ----------
export function useSupportOpenCount() {
  const user = useStore((s) => s.user)
  const supportOpen = useStore((s) => s.supportOpen)
  const [count, setCount] = useState(0)

  const load = useCallback(() => {
    if (!user.name || user.name === 'Invitado') {
      setCount(0)
      return
    }
    api<SupportTicketData[]>('/api/support')
      .then((list) =>
        setCount(
          list.filter((t) => (SUPPORT_OPEN_STATUSES as string[]).includes(t.status)).length
        )
      )
      .catch(() => {})
  }, [user.name])

  useEffect(() => {
    load()
    const t = setInterval(load, 15000) // como el mini correo, revisa cada 15 s
    return () => clearInterval(t)
  }, [load, supportOpen])

  return count
}

// ---------- Modal de soporte ----------
export function SupportModal() {
  const open = useStore((s) => s.supportOpen)
  const closeSupport = useStore((s) => s.closeSupport)
  const openView = useStore((s) => s.openView)
  const user = useStore((s) => s.user)

  const [tab, setTab] = useState<SupportType>('soporte')
  const [view, setView] = useState<'list' | 'new' | 'detail'>('list')
  const [tickets, setTickets] = useState<SupportTicketData[]>([])
  const [selected, setSelected] = useState<SupportTicketData | null>(null)
  const [loading, setLoading] = useState(false)
  // Formulario de ticket nuevo
  const [subject, setSubject] = useState('')
  const [body, setBody] = useState('')
  const [sending, setSending] = useState(false)
  // Formulario de respuesta
  const [reply, setReply] = useState('')
  const [sendingReply, setSendingReply] = useState(false)

  const isGuest = !user.name || user.name === 'Invitado'

  const load = useCallback(() => {
    if (isGuest) return
    setLoading(true)
    api<SupportTicketData[]>('/api/support')
      .then(setTickets)
      .catch((e) => toast.error((e as Error).message))
      .finally(() => setLoading(false))
  }, [isGuest])

  useEffect(() => {
    if (open && !isGuest) load()
    if (!open) {
      setView('list')
      setSelected(null)
    }
  }, [open, isGuest, load])

  if (!open) return null

  const mine = tickets.filter((t) => t.type === tab)
  const openOfTab = mine.filter((t) => (SUPPORT_OPEN_STATUSES as string[]).includes(t.status))
  const limit = SUPPORT_LIMITS[tab]
  const atLimit = openOfTab.length >= limit
  const meta = SUPPORT_TYPES[tab]
  const TypeIcon = TYPE_ICONS[tab]

  const openTicket = (t: SupportTicketData) => {
    setSelected(t)
    setReply('')
    setView('detail')
  }

  const submitTicket = async () => {
    setSending(true)
    try {
      const created = await api<SupportTicketData>('/api/support', {
        method: 'POST',
        body: JSON.stringify({ type: tab, subject, body }),
      })
      toast.success('Ticket enviado: el equipo te responderá aquí y por el mini correo')
      setSubject('')
      setBody('')
      await load()
      openTicket(created)
    } catch (e) {
      toast.error((e as Error).message)
    } finally {
      setSending(false)
    }
  }

  const sendReply = async () => {
    if (!selected) return
    setSendingReply(true)
    try {
      await api(`/api/support/${selected.id}/replies`, {
        method: 'POST',
        body: JSON.stringify({ body: reply }),
      })
      const fresh = await api<SupportTicketData>(`/api/support/${selected.id}`)
      setTickets((prev) => prev.map((t) => (t.id === fresh.id ? fresh : t)))
      setSelected(fresh)
      setReply('')
      toast.success('Respuesta enviada al equipo')
    } catch (e) {
      toast.error((e as Error).message)
    } finally {
      setSendingReply(false)
    }
  }

  const setTicketStatus = async (status: SupportStatus) => {
    if (!selected) return
    try {
      const fresh = await api<SupportTicketData>(`/api/support/${selected.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ status }),
      })
      setTickets((prev) => prev.map((t) => (t.id === fresh.id ? fresh : t)))
      setSelected(fresh)
      toast.success(status === 'closed' ? 'Ticket cerrado' : 'Ticket reabierto')
    } catch (e) {
      toast.error((e as Error).message)
    }
  }

  return (
    <div
      className="fixed inset-0 z-[60] bg-black/60 flex items-start sm:items-center justify-center p-3 overflow-y-auto"
      onClick={closeSupport}
      role="dialog"
      aria-label="Sistema de soporte"
    >
      <div
        className="bg-white rounded-lg shadow-2xl w-full max-w-[780px] border border-[#d5d9d9] overflow-hidden my-2"
        onClick={(e) => e.stopPropagation()}
        style={{ fontFamily: 'Arial, Helvetica, sans-serif' }}
      >
        {/* Cabecera violeta, como la billetera */}
        <div className="p-5 text-white" style={{ background: 'linear-gradient(120deg, #5B21B6, #4C1D95)' }}>
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <span className="bg-white/15 border border-white/25 rounded-lg p-2.5 shrink-0">
                <LifeBuoy className="w-6 h-6" strokeWidth={1.8} />
              </span>
              <div className="min-w-0">
                <h2 className="text-[22px] font-bold leading-tight">Soporte de {STORE_NAME}</h2>
                <p className="text-[11px] tracking-wide text-white/80 mt-0.5 font-bold">
                  CONTACTA CON EL EQUIPO · INFORMA DE BUGS · ENVÍA SUGERENCIAS
                </p>
              </div>
            </div>
            <button
              onClick={closeSupport}
              className="p-1.5 rounded hover:bg-white/15 cursor-pointer shrink-0"
              aria-label="Cerrar el soporte"
            >
              <X className="w-6 h-6" />
            </button>
          </div>

          {/* Pestañas de tipo (solo en la lista) */}
          {view === 'list' && (
            <div className="flex gap-1.5 mt-4 flex-wrap">
              {(Object.keys(SUPPORT_TYPES) as SupportType[]).map((t) => {
                const Icon = TYPE_ICONS[t]
                return (
                  <button
                    key={t}
                    onClick={() => setTab(t)}
                    className={`flex items-center gap-1.5 rounded-full px-4 py-1.5 text-[13px] font-bold cursor-pointer border transition-colors ${
                      tab === t
                        ? 'bg-white text-[#5B21B6] border-white'
                        : 'bg-white/10 text-white border-white/25 hover:bg-white/20'
                    }`}
                  >
                    <Icon className="w-4 h-4" /> {SUPPORT_TYPES[t].label}
                  </button>
                )
              })}
            </div>
          )}
        </div>

        <div className="p-4 max-h-[65vh] overflow-y-auto">
          {isGuest ? (
            /* Sin cuenta: el soporte es personal, hace falta sesión */
            <div className="bg-[#FEF3C7] border border-[#B45309]/30 rounded-lg p-5">
              <p className="text-[14px] font-bold text-[#B45309]">
                Inicia sesión para usar el soporte
              </p>
              <p className="text-[13px] text-[#B45309] mt-1">
                Los tickets se guardan en tu cuenta para que el equipo pueda responderte y tú
                puedas ver el historial en cualquier momento.
              </p>
              <button
                onClick={() => {
                  closeSupport()
                  openView('login')
                }}
                className="mt-3 bg-[#FFD814] hover:bg-[#F7CA00] text-[#0F1111] text-[14px] font-bold rounded-full px-8 py-2 cursor-pointer"
              >
                Iniciar sesión o registrarme
              </button>
            </div>
          ) : view === 'list' ? (
            /* ---------- Lista de tickets del tipo elegido ---------- */
            <>
              <div className="flex items-center justify-between gap-2 flex-wrap mb-3">
                <p className="text-[13px] font-bold text-[#0F1111]">
                  {openOfTab.length} de {limit} {meta.plural} abiertos
                </p>
                <div className="flex items-center gap-2">
                  <button
                    onClick={load}
                    className="p-2 rounded-full border border-[#d5d9d9] hover:bg-[#f7fafa] cursor-pointer"
                    aria-label="Actualizar la lista de tickets"
                    title="Actualizar"
                  >
                    <RefreshCw className={`w-4 h-4 text-[#333] ${loading ? 'animate-spin' : ''}`} />
                  </button>
                  <button
                    onClick={() => {
                      setSubject('')
                      setBody('')
                      setView('new')
                    }}
                    disabled={atLimit}
                    title={atLimit ? supportLimitMessage(tab) : 'Abrir un ticket'}
                    className={`flex items-center gap-1.5 text-[13px] font-bold rounded-full px-5 py-2 cursor-pointer ${
                      atLimit
                        ? 'bg-[#EDEDED] text-[#565959] cursor-not-allowed'
                        : 'bg-[#FFD814] hover:bg-[#F7CA00] text-[#0F1111]'
                    }`}
                  >
                    <Plus className="w-4 h-4" /> Abrir un ticket
                  </button>
                </div>
              </div>

              {atLimit && (
                <p className="bg-[#FEF3C7] border border-[#B45309]/30 text-[#B45309] text-[12px] font-bold rounded-md px-3 py-2 mb-3">
                  {supportLimitMessage(tab)}
                </p>
              )}

              {mine.length === 0 ? (
                /* Vacío, como la referencia pero en violeta */
                <div className="text-center py-12">
                  <span
                    className="inline-flex items-center justify-center w-16 h-16 rounded-full"
                    style={{ backgroundColor: meta.bg }}
                  >
                    <TypeIcon className="w-8 h-8" style={{ color: meta.color }} strokeWidth={1.6} />
                  </span>
                  <p className="text-[15px] font-bold text-[#0F1111] mt-4">Ningún ticket aquí</p>
                  <p className="text-[13px] text-[#565959] mt-1 max-w-[420px] mx-auto">
                    Cuando necesites al equipo, abre uno con el botón amarillo y su respuesta
                    volverá a esta pantalla.
                  </p>
                  <p className="text-[12px] text-[#565959] mt-3 italic">{meta.hint}</p>
                </div>
              ) : (
                <div className="flex flex-col gap-2.5">
                  {mine.map((t) => {
                    const st = SUPPORT_STATUS[t.status as SupportStatus]
                    const pr = SUPPORT_PRIORITY[t.priority as keyof typeof SUPPORT_PRIORITY]
                    const replies = t.replies?.length ?? 0
                    return (
                      <button
                        key={t.id}
                        onClick={() => openTicket(t)}
                        className="w-full text-left bg-white rounded-lg border border-[#e3e6e6] hover:border-[#5B21B6] hover:shadow-md transition-all p-4 cursor-pointer"
                      >
                        <div className="flex items-center justify-between gap-2 flex-wrap">
                          <p className="font-bold text-[14px] text-[#0F1111]">{t.subject}</p>
                          <span
                            className="text-[11px] font-bold rounded-full px-2.5 py-0.5 whitespace-nowrap"
                            style={{ color: st?.color, backgroundColor: st?.bg }}
                          >
                            {st?.label ?? t.status}
                          </span>
                        </div>
                        <p className="text-[12px] text-[#565959] mt-1 line-clamp-2">{t.body}</p>
                        <div className="flex items-center gap-3 mt-2 text-[11px] text-[#565959] flex-wrap">
                          <span>{new Date(t.createdAt).toLocaleString('es')}</span>
                          {replies > 0 ? (
                            <span className="flex items-center gap-1 font-bold text-[#5B21B6]">
                              <MessageSquare className="w-3.5 h-3.5" /> {replies}{' '}
                              {replies === 1 ? 'respuesta' : 'respuestas'}
                            </span>
                          ) : (
                            <span>Sin respuestas todavía</span>
                          )}
                          {pr?.label === 'Alta' && (
                            <span className="font-bold" style={{ color: pr.color }}>
                              Prioridad {pr.label.toLowerCase()}
                            </span>
                          )}
                        </div>
                      </button>
                    )
                  })}
                </div>
              )}
            </>
          ) : view === 'new' ? (
            /* ---------- Formulario de ticket nuevo ---------- */
            <>
              <button
                onClick={() => setView('list')}
                className="flex items-center gap-1 text-[13px] font-bold text-[#5B21B6] hover:underline cursor-pointer mb-3"
              >
                <ChevronLeft className="w-4 h-4" /> Volver a mis tickets
              </button>
              <div className="bg-white rounded-lg border border-[#e3e6e6] p-5">
                <div className="flex items-center gap-2">
                  <span
                    className="inline-flex items-center justify-center w-9 h-9 rounded-full shrink-0"
                    style={{ backgroundColor: meta.bg }}
                  >
                    <TypeIcon className="w-5 h-5" style={{ color: meta.color }} />
                  </span>
                  <div>
                    <p className="text-[15px] font-bold text-[#0F1111]">
                      Nuevo {meta.singular}
                    </p>
                    <p className="text-[12px] text-[#565959]">{meta.hint}</p>
                  </div>
                </div>
                <div className="mt-4">
                  <label className="text-[12px] font-bold text-[#0F1111] block mb-1">
                    Asunto
                  </label>
                  <input
                    value={subject}
                    onChange={(e) => setSubject(e.target.value)}
                    maxLength={120}
                    placeholder={
                      tab === 'bug'
                        ? 'Ej: El carrito se vacía al recargar la página'
                        : tab === 'sugerencia'
                          ? 'Ej: Me gustaría pagar con transferencia por*zona wifi'
                          : 'Ej: Mi pedido no llega y ya pasó el tiempo estimado'
                    }
                    className="w-full border border-[#d5d9d9] rounded-md px-3 py-2 text-[14px] text-[#0F1111] outline-none focus:border-[#5B21B6]"
                  />
                  <p className="text-[11px] text-[#565959] mt-1 text-right">
                    {subject.length}/120
                  </p>
                </div>
                <div className="mt-3">
                  <label className="text-[12px] font-bold text-[#0F1111] block mb-1">
                    Describe tu caso
                  </label>
                  <textarea
                    value={body}
                    onChange={(e) => setBody(e.target.value)}
                    maxLength={1500}
                    rows={6}
                    placeholder={
                      tab === 'bug'
                        ? '¿Qué hiciste, qué esperabas y qué pasó? Si puedes, dime en qué pantalla ocurrió.'
                        : 'Cuenta los detalles: números de pedido, fechas, nombres… lo que ayude al equipo a ayudarte.'
                    }
                    className="w-full border border-[#d5d9d9] rounded-md px-3 py-2 text-[14px] text-[#0F1111] outline-none focus:border-[#5B21B6] resize-y"
                  />
                  <p className="text-[11px] text-[#565959] mt-1 text-right">{body.length}/1500</p>
                </div>
                <div className="flex items-center justify-between gap-3 mt-4 flex-wrap">
                  <p className="text-[12px] text-[#565959]">
                    Límite de {meta.plural} abiertos: {openOfTab.length} de {limit} usados.
                  </p>
                  <button
                    onClick={submitTicket}
                    disabled={sending}
                    className="bg-[#FFD814] hover:bg-[#F7CA00] text-[#0F1111] text-[14px] font-bold rounded-full px-8 py-2 cursor-pointer disabled:opacity-60"
                  >
                    {sending ? 'Enviando…' : 'Enviar ticket'}
                  </button>
                </div>
              </div>
            </>
          ) : (
            /* ---------- Conversación del ticket ---------- */
            selected && (
              <>
                <button
                  onClick={() => setView('list')}
                  className="flex items-center gap-1 text-[13px] font-bold text-[#5B21B6] hover:underline cursor-pointer mb-3"
                >
                  <ChevronLeft className="w-4 h-4" /> Volver a mis tickets
                </button>
                <div className="bg-white rounded-lg border border-[#e3e6e6] overflow-hidden">
                  <div className="p-4 border-b border-[#e3e6e6]" style={{ backgroundColor: meta.bg }}>
                    <div className="flex items-center justify-between gap-2 flex-wrap">
                      <p className="font-bold text-[15px] text-[#0F1111]">{selected.subject}</p>
                      <span
                        className="text-[11px] font-bold rounded-full px-2.5 py-0.5"
                        style={{
                          color: SUPPORT_STATUS[selected.status as SupportStatus]?.color,
                          backgroundColor: '#fff',
                        }}
                      >
                        {SUPPORT_STATUS[selected.status as SupportStatus]?.label ?? selected.status}
                      </span>
                    </div>
                    <p className="text-[11px] text-[#565959] mt-1">
                      Abierto el {new Date(selected.createdAt).toLocaleString('es')} ·{' '}
                      {meta.singular}
                    </p>
                  </div>

                  <div className="p-4 flex flex-col gap-3">
                    {/* Primer mensaje del usuario */}
                    <div className="rounded-lg border border-[#e3e6e6] p-3">
                      <p className="text-[12px] font-bold text-[#0F1111]">
                        {selected.userName} <span className="font-normal text-[#565959]">· {new Date(selected.createdAt).toLocaleString('es')}</span>
                      </p>
                      <p className="text-[13px] text-[#0F1111] mt-1 whitespace-pre-wrap">
                        {selected.body}
                      </p>
                    </div>

                    {/* Conversación */}
                    {(selected.replies ?? []).map((r) => (
                      <div
                        key={r.id}
                        className={`rounded-lg p-3 ${
                          r.isAdmin
                            ? 'border border-[#5B21B6]/40 bg-[#F3E8FF]'
                            : 'border border-[#e3e6e6] bg-white'
                        }`}
                      >
                        <p className="text-[12px] font-bold text-[#0F1111]">
                          {r.isAdmin ? `Equipo de ${STORE_NAME}` : r.author}{' '}
                          <span className="font-normal text-[#565959]">
                            · {new Date(r.createdAt).toLocaleString('es')}
                          </span>
                        </p>
                        <p className="text-[13px] text-[#0F1111] mt-1 whitespace-pre-wrap">
                          {r.body}
                        </p>
                      </div>
                    ))}

                    {selected.status === 'closed' && (
                      <p className="text-[12px] text-[#565959] italic">
                        Este ticket está cerrado. Si respondes, se reabre automáticamente para el
                        equipo.
                      </p>
                    )}

                    {/* Responder */}
                    <div className="border-t border-[#e3e6e6] pt-3">
                      <label className="text-[12px] font-bold text-[#0F1111] block mb-1">
                        Responder al equipo
                      </label>
                      <textarea
                        value={reply}
                        onChange={(e) => setReply(e.target.value)}
                        maxLength={1000}
                        rows={3}
                        placeholder="Escribe tu respuesta…"
                        className="w-full border border-[#d5d9d9] rounded-md px-3 py-2 text-[14px] text-[#0F1111] outline-none focus:border-[#5B21B6] resize-y"
                      />
                      <div className="flex items-center justify-between gap-2 mt-2 flex-wrap">
                        <div className="flex gap-2">
                          {selected.status !== 'closed' ? (
                            <button
                              onClick={() => setTicketStatus('closed')}
                              className="border border-[#d5d9d9] hover:bg-[#f7fafa] text-[#0F1111] text-[13px] font-bold rounded-full px-5 py-2 cursor-pointer"
                            >
                              Cerrar mi ticket
                            </button>
                          ) : (
                            <button
                              onClick={() => setTicketStatus('open')}
                              className="border border-[#d5d9d9] hover:bg-[#f7fafa] text-[#0F1111] text-[13px] font-bold rounded-full px-5 py-2 cursor-pointer"
                            >
                              Reabrir el ticket
                            </button>
                          )}
                        </div>
                        <button
                          onClick={sendReply}
                          disabled={sendingReply || reply.trim().length < 2}
                          className="flex items-center gap-1.5 bg-[#FFD814] hover:bg-[#F7CA00] text-[#0F1111] text-[13px] font-bold rounded-full px-6 py-2 cursor-pointer disabled:opacity-60"
                        >
                          <Send className="w-4 h-4" /> {sendingReply ? 'Enviando…' : 'Enviar'}
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              </>
            )
          )}
        </div>
      </div>
    </div>
  )
}
