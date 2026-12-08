'use client'
// ============================================================
// GESTIÓN DEL SISTEMA DE SOPORTE (panel del administrador)
// Pestaña "Soporte" del panel: aquí el equipo gestiona los
// tickets que abren los usuarios (soporte, bugs y sugerencias):
// - Lee la conversación completa de cada ticket
// - Responde como el equipo (avisa al usuario por mini correo)
// - Cambia el estado (abierto, en revisión, resuelto, cerrado)
// - Sube o baja la prioridad (baja, normal, alta)
// - Elimina tickets (spam o duplicados)
// Límites de abiertos por usuario (los aplica la API):
// soporte 10 · reportes de bug 3 · sugerencias 5.
// ============================================================
import { useCallback, useEffect, useState } from 'react'
import {
  Bug,
  LifeBuoy,
  Lightbulb,
  MessageSquare,
  RefreshCw,
  Send,
  Trash2,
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
  type SupportPriority,
  type SupportStatus,
  type SupportTicketData,
  type SupportType,
} from '@/lib/support'

const TYPE_ICONS: Record<SupportType, typeof Bug> = {
  soporte: LifeBuoy,
  bug: Bug,
  sugerencia: Lightbulb,
}

export function SupportAdminSection() {
  const user = useStore((s) => s.user)
  const [tickets, setTickets] = useState<SupportTicketData[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [filterType, setFilterType] = useState<'todos' | SupportType>('todos')
  const [onlyOpen, setOnlyOpen] = useState(false)
  const [search, setSearch] = useState('')
  const [reply, setReply] = useState('')
  const [sendingReply, setSendingReply] = useState(false)
  const [confirmDelete, setConfirmDelete] = useState(false)

  const load = useCallback(() => {
    setLoading(true)
    api<SupportTicketData[]>('/api/support?all=1')
      .then(setTickets)
      .catch((e) => toast.error((e as Error).message))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const selected = tickets.find((t) => t.id === selectedId) ?? null

  // Contadores por tipo (abiertos = open + in_progress)
  const countOpen = (type: SupportType) =>
    tickets.filter(
      (t) => t.type === type && (SUPPORT_OPEN_STATUSES as string[]).includes(t.status)
    ).length

  const visible = tickets
    .filter((t) => filterType === 'todos' || t.type === filterType)
    .filter((t) => !onlyOpen || (SUPPORT_OPEN_STATUSES as string[]).includes(t.status))
    .filter(
      (t) =>
        !search.trim() ||
        t.subject.toLowerCase().includes(search.trim().toLowerCase()) ||
        t.userName.toLowerCase().includes(search.trim().toLowerCase())
    )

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
      setReply('')
      toast.success('Respuesta enviada: el usuario recibe un aviso en su mini correo')
    } catch (e) {
      toast.error((e as Error).message)
    } finally {
      setSendingReply(false)
    }
  }

  const patchTicket = async (data: Record<string, string>, okMsg: string) => {
    if (!selected) return
    try {
      const fresh = await api<SupportTicketData>(`/api/support/${selected.id}`, {
        method: 'PATCH',
        body: JSON.stringify(data),
      })
      setTickets((prev) => prev.map((t) => (t.id === fresh.id ? fresh : t)))
      toast.success(okMsg)
    } catch (e) {
      toast.error((e as Error).message)
    }
  }

  const deleteTicket = async () => {
    if (!selected) return
    try {
      await api(`/api/support/${selected.id}`, { method: 'DELETE' })
      setTickets((prev) => prev.filter((t) => t.id !== selected.id))
      setSelectedId(null)
      setConfirmDelete(false)
      toast.success('Ticket eliminado junto con su conversación')
    } catch (e) {
      toast.error((e as Error).message)
    }
  }

  return (
    <div className="flex flex-col gap-4">
      {/* Resumen por tipo */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {(Object.keys(SUPPORT_TYPES) as SupportType[]).map((t) => {
          const Icon = TYPE_ICONS[t]
          const meta = SUPPORT_TYPES[t]
          return (
            <div key={t} className="bg-white rounded-lg border border-[#e3e6e6] p-5">
              <div className="flex items-center justify-between gap-2">
                <p className="text-[14px] font-bold text-[#0F1111] flex items-center gap-2">
                  <span
                    className="inline-flex items-center justify-center w-8 h-8 rounded-full shrink-0"
                    style={{ backgroundColor: meta.bg }}
                  >
                    <Icon className="w-4 h-4" style={{ color: meta.color }} />
                  </span>
                  {meta.label}
                </p>
                <span
                  className="text-[13px] font-bold rounded-full px-2.5 py-0.5"
                  style={{ color: meta.color, backgroundColor: meta.bg }}
                >
                  {countOpen(t)} abiertos
                </span>
              </div>
              <p className="text-[12px] text-[#565959] mt-2">
                Máximo por usuario: {SUPPORT_LIMITS[t]} abiertos a la vez.
              </p>
            </div>
          )
        })}
      </div>

      {/* Filtros */}
      <div className="bg-white rounded-lg border border-[#e3e6e6] p-4 flex items-center gap-2 flex-wrap">
        <button
          onClick={load}
          className="p-2 rounded-full border border-[#d5d9d9] hover:bg-[#f7fafa] cursor-pointer"
          aria-label="Actualizar la lista de tickets"
          title="Actualizar"
        >
          <RefreshCw className={`w-4 h-4 text-[#333] ${loading ? 'animate-spin' : ''}`} />
        </button>
        <select
          value={filterType}
          onChange={(e) => setFilterType(e.target.value as 'todos' | SupportType)}
          className="border border-[#d5d9d9] rounded-md px-3 py-2 text-[13px] text-[#0F1111] outline-none cursor-pointer"
          aria-label="Filtrar por tipo"
        >
          <option value="todos">Todos los tipos</option>
          {(Object.keys(SUPPORT_TYPES) as SupportType[]).map((t) => (
            <option key={t} value={t}>
              {SUPPORT_TYPES[t].label}
            </option>
          ))}
        </select>
        <button
          onClick={() => setOnlyOpen((v) => !v)}
          className={`text-[13px] font-bold rounded-full px-4 py-2 border-2 cursor-pointer ${
            onlyOpen
              ? 'bg-[#5B21B6] border-[#5B21B6] text-white'
              : 'bg-white border-[#d5d9d9] text-[#0F1111] hover:border-[#5B21B6]'
          }`}
        >
          Solo abiertos
        </button>
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Buscar por asunto o usuario…"
          className="flex-1 min-w-[180px] border border-[#d5d9d9] rounded-md px-3 py-2 text-[13px] text-[#0F1111] outline-none focus:border-[#5B21B6]"
        />
        <span className="text-[12px] text-[#565959]">
          {visible.length} de {tickets.length} tickets
        </span>
      </div>

      {/* Ticket seleccionado */}
      {selected && (
        <div className="bg-white rounded-lg border-2 border-[#5B21B6] overflow-hidden">
          <div className="p-4 border-b border-[#e3e6e6]" style={{ backgroundColor: SUPPORT_TYPES[selected.type as SupportType]?.bg ?? '#F3E8FF' }}>
            <div className="flex items-center justify-between gap-2 flex-wrap">
              <p className="font-bold text-[15px] text-[#0F1111]">{selected.subject}</p>
              <span className="text-[11px] font-bold rounded-full px-2.5 py-0.5 bg-white text-[#5B21B6]">
                {SUPPORT_TYPES[selected.type as SupportType]?.label ?? selected.type}
              </span>
            </div>
            <p className="text-[12px] text-[#565959] mt-1">
              De <b>{selected.userName}</b> · {new Date(selected.createdAt).toLocaleString('es')} ·
              actualizado el {new Date(selected.updatedAt).toLocaleString('es')}
            </p>
          </div>

          <div className="p-4 flex flex-col gap-3">
            <div className="rounded-lg border border-[#e3e6e6] p-3">
              <p className="text-[12px] font-bold text-[#0F1111]">
                {selected.userName}{' '}
                <span className="font-normal text-[#565959]">
                  · {new Date(selected.createdAt).toLocaleString('es')}
                </span>
              </p>
              <p className="text-[13px] text-[#0F1111] mt-1 whitespace-pre-wrap">{selected.body}</p>
            </div>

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
                <p className="text-[13px] text-[#0F1111] mt-1 whitespace-pre-wrap">{r.body}</p>
              </div>
            ))}

            {/* Controles del administrador */}
            <div className="border-t border-[#e3e6e6] pt-3 flex flex-col gap-3">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-[12px] font-bold text-[#0F1111]">Estado:</span>
                {(Object.keys(SUPPORT_STATUS) as SupportStatus[]).map((st) => (
                  <button
                    key={st}
                    onClick={() => patchTicket({ status: st }, `Estado cambiado a "${SUPPORT_STATUS[st].label}" (el usuario recibe un aviso)`)}
                    className={`text-[12px] font-bold rounded-full px-3 py-1.5 border-2 cursor-pointer ${
                      selected.status === st
                        ? 'bg-[#5B21B6] border-[#5B21B6] text-white'
                        : 'bg-white border-[#d5d9d9] text-[#0F1111] hover:border-[#5B21B6]'
                    }`}
                  >
                    {SUPPORT_STATUS[st].label}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-[12px] font-bold text-[#0F1111]">Prioridad:</span>
                {(Object.keys(SUPPORT_PRIORITY) as SupportPriority[]).map((pr) => (
                  <button
                    key={pr}
                    onClick={() => patchTicket({ priority: pr }, `Prioridad fijada como ${SUPPORT_PRIORITY[pr].label.toLowerCase()}`)}
                    className={`text-[12px] font-bold rounded-full px-3 py-1.5 border-2 cursor-pointer ${
                      selected.priority === pr
                        ? 'text-white border-transparent'
                        : 'bg-white border-[#d5d9d9] text-[#0F1111] hover:border-[#5B21B6]'
                    }`}
                    style={selected.priority === pr ? { backgroundColor: SUPPORT_PRIORITY[pr].color } : undefined}
                  >
                    {SUPPORT_PRIORITY[pr].label}
                  </button>
                ))}
                <span className="flex-1" />
                {confirmDelete ? (
                  <span className="flex items-center gap-2">
                    <span className="text-[12px] font-bold text-[#CC0C39]">
                      ¿Eliminar de verdad?
                    </span>
                    <button
                      onClick={deleteTicket}
                      className="bg-[#CC0C39] hover:bg-[#a50a2d] text-white text-[12px] font-bold rounded-full px-4 py-1.5 cursor-pointer"
                    >
                      Sí, eliminar
                    </button>
                    <button
                      onClick={() => setConfirmDelete(false)}
                      className="border border-[#d5d9d9] hover:bg-[#f7fafa] text-[#0F1111] text-[12px] font-bold rounded-full px-4 py-1.5 cursor-pointer"
                    >
                      Cancelar
                    </button>
                  </span>
                ) : (
                  <button
                    onClick={() => setConfirmDelete(true)}
                    className="flex items-center gap-1.5 border border-[#CC0C39]/50 text-[#CC0C39] hover:bg-[#FDE8E0] text-[12px] font-bold rounded-full px-4 py-1.5 cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" /> Eliminar
                  </button>
                )}
              </div>

              {/* Responder como el equipo */}
              <div>
                <label className="text-[12px] font-bold text-[#0F1111] block mb-1">
                  Responder como el equipo de {STORE_NAME}
                </label>
                <textarea
                  value={reply}
                  onChange={(e) => setReply(e.target.value)}
                  maxLength={1000}
                  rows={3}
                  placeholder="Escribe la respuesta que verá el usuario en su ticket…"
                  className="w-full border border-[#d5d9d9] rounded-md px-3 py-2 text-[14px] text-[#0F1111] outline-none focus:border-[#5B21B6] resize-y"
                />
                <div className="flex items-center justify-between gap-2 mt-2 flex-wrap">
                  <span className="text-[11px] text-[#565959]">{reply.length}/1000</span>
                  <button
                    onClick={sendReply}
                    disabled={sendingReply || reply.trim().length < 2}
                    className="flex items-center gap-1.5 bg-[#FFD814] hover:bg-[#F7CA00] text-[#0F1111] text-[13px] font-bold rounded-full px-6 py-2 cursor-pointer disabled:opacity-60"
                  >
                    <Send className="w-4 h-4" /> {sendingReply ? 'Enviando…' : 'Enviar respuesta'}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Lista de tickets */}
      {tickets.length === 0 ? (
        <div className="bg-white rounded-lg border border-[#e3e6e6] p-10 text-center">
          <LifeBuoy className="w-14 h-14 text-[#5B21B6] mx-auto" strokeWidth={1.4} />
          <p className="text-[15px] font-bold text-[#0F1111] mt-3">
            Todavía no hay tickets de soporte
          </p>
          <p className="text-[13px] text-[#565959] mt-1">
            Cuando los usuarios abran tickets desde el botón Soporte de la barra superior,
            aparecerán aquí para que los gestiones.
          </p>
        </div>
      ) : (
        <div className="flex flex-col gap-2.5">
          {visible.length === 0 && (
            <p className="text-[13px] text-[#565959] text-center py-4">
              Ningún ticket coincide con los filtros elegidos.
            </p>
          )}
          {visible.map((t) => {
            const st = SUPPORT_STATUS[t.status as SupportStatus]
            const meta = SUPPORT_TYPES[t.type as SupportType]
            const replies = t.replies?.length ?? 0
            return (
              <button
                key={t.id}
                onClick={() => {
                  setSelectedId(t.id)
                  setReply('')
                  setConfirmDelete(false)
                }}
                className={`w-full text-left rounded-lg border p-4 transition-all cursor-pointer ${
                  selectedId === t.id
                    ? 'border-[#5B21B6] bg-[#F3E8FF]'
                    : 'border-[#e3e6e6] bg-white hover:border-[#5B21B6] hover:shadow-md'
                }`}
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
                <p className="text-[12px] text-[#565959] mt-1 line-clamp-1">{t.body}</p>
                <div className="flex items-center gap-3 mt-2 text-[11px] text-[#565959] flex-wrap">
                  <span className="font-bold" style={{ color: meta?.color }}>
                    {meta?.label ?? t.type}
                  </span>
                  <span>De {t.userName}</span>
                  <span>{new Date(t.createdAt).toLocaleString('es')}</span>
                  {replies > 0 && (
                    <span className="flex items-center gap-1 font-bold text-[#5B21B6]">
                      <MessageSquare className="w-3.5 h-3.5" /> {replies}
                    </span>
                  )}
                </div>
              </button>
            )
          })}
        </div>
      )}
    </div>
  )
}
