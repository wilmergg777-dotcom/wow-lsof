import React, { useState, useEffect, useCallback } from 'react';
import { API_URL } from './config';

// 🎧 RONDA 17 (13-dic): CENTRO DE SOPORTE (idea copiada de la rama `tienda`)
// Tres tipos: Soporte (dudas) / Bugs (fallos) / Sugerencias (ideas)
// Límites de abiertos por tipo (5/10/5) que se liberan al cerrar un ticket.
// Conversación por ticket con respuestas del equipo destacadas + notificaciones.

const TIPOS = [
  { key: 'soporte', icon: '🎧', label: 'Soporte', plural: 'tickets de soporte', max: 5 },
  { key: 'bug', icon: '🐛', label: 'Reportar Bug', plural: 'reportes de bug', max: 10 },
  { key: 'sugerencia', icon: '💡', label: 'Sugerencia', plural: 'sugerencias', max: 5 },
];

const ESTADO_BADGE = {
  abierto:  { text: 'ABIERTO',   bg: '#00b86b', color: '#04140c' },
  revision: { text: 'EN REVISIÓN', bg: '#3b82f6', color: '#fff' },
  resuelto: { text: 'RESUELTO',  bg: '#e2b04a', color: '#231a05' },
  cerrado:  { text: 'CERRADO',   bg: '#3a3a3d', color: '#cfcfcf' },
};
const fecha = (d) => (d ? new Date(d).toLocaleString('es-ES', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—');

const Soporte = ({ user, onBack }) => {
  const [tipo, setTipo] = useState('soporte');
  const [data, setData] = useState({ tickets: [], abiertos: { soporte: 0, bug: 0, sugerencia: 0 }, max: 5 });
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState(null);
  const [nuevoAbierto, setNuevoAbierto] = useState(false);
  const [form, setForm] = useState({ asunto: '', mensaje: '' });
  const [busy, setBusy] = useState(null);
  const [detalle, setDetalle] = useState(null);      // ticket abierto en vista conversación
  const [respuesta, setRespuesta] = useState('');

  const meta = TIPOS.find(t => t.key === tipo);

  const load = useCallback(async (t = tipo) => {
    setLoading(true);
    try {
      const r = await fetch(`${API_URL}/api/support/tickets?tipo=${t}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      const d = await r.json();
      if (r.ok) setData(d); else setMsg({ ok: false, text: d.error || 'Error al cargar' });
    } catch (e) {
      setMsg({ ok: false, text: 'Error al cargar' });
    } finally {
      setLoading(false);
    }
  }, [tipo]);

  useEffect(() => { load(tipo); if (detalle && detalle.ticket?.id) abrirDetalle(detalle.ticket.id); /* refresca el detalle al cambiar de pestaña */ // eslint-disable-next-line
  }, [tipo]); // eslint-disable-line

  const abrirDetalle = async (id) => {
    try {
      const r = await fetch(`${API_URL}/api/support/tickets/${id}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      const d = await r.json();
      if (r.ok) setDetalle(d); else setMsg({ ok: false, text: d.error });
    } catch (e) {
      setMsg({ ok: false, text: 'Error al cargar el ticket' });
    }
  };

  const crearTicket = async () => {
    setMsg(null);
    setBusy('crear');
    try {
      const r = await fetch(`${API_URL}/api/support/tickets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ tipo, asunto: form.asunto, mensaje: form.mensaje }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error al crear');
      setMsg({ ok: true, text: d.message });
      setForm({ asunto: '', mensaje: '' });
      setNuevoAbierto(false);
      load(tipo);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(null);
    }
  };

  const responder = async () => {
    if (!respuesta.trim() || !detalle) return;
    setBusy('responder');
    try {
      const r = await fetch(`${API_URL}/api/support/tickets/${detalle.ticket.id}/reply`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ mensaje: respuesta }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setRespuesta('');
      abrirDetalle(detalle.ticket.id);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(null);
    }
  };

  const cambiarEstado = async (cerrar) => {
    if (!detalle) return;
    setBusy('estado');
    try {
      const r = await fetch(`${API_URL}/api/support/tickets/${detalle.ticket.id}/close`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ cerrar }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setMsg({ ok: true, text: d.message });
      abrirDetalle(detalle.ticket.id);
      load(tipo);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setBusy(null);
    }
  };

  const cupoLleno = (data.abiertos?.[tipo] || 0) >= data.max;

  // ─── VISTA CONVERSACIÓN ───
  if (detalle) {
    const t = detalle.ticket;
    const badge = ESTADO_BADGE[t.estado] || ESTADO_BADGE.abierto;
    return (
      <div style={{ minHeight: '100vh', backgroundColor: '#0a0a0a', color: 'white', paddingBottom: '90px' }}>
        <div style={{ display: 'flex', alignItems: 'center', padding: '15px 20px', position: 'sticky', top: 0, backgroundColor: '#0a0a0a', zIndex: 10, borderBottom: '1px solid #1c1c1e' }}>
          <button onClick={() => setDetalle(null)} style={{ background: 'none', border: 'none', color: 'white', fontSize: '26px', cursor: 'pointer', marginRight: '12px', lineHeight: 1 }}>‹</button>
          <div style={{ flex: 1, minWidth: 0 }}>
            <h2 style={{ margin: 0, fontSize: '16px', fontWeight: 800, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{t.asunto}</h2>
            <span style={{ fontSize: '11px', color: '#718096' }}>#{t.id} · {TIPOS.find(x => x.key === t.tipo)?.label}</span>
          </div>
          <span style={{ background: badge.bg, color: badge.color, fontSize: '10.5px', fontWeight: 800, padding: '4px 10px', borderRadius: '20px', whiteSpace: 'nowrap' }}>{badge.text}</span>
        </div>

        <div style={{ padding: '14px 16px' }}>
          {msg && <p style={{ color: msg.ok ? '#00e676' : '#ef4444', fontSize: '13.5px' }}>{msg.text}</p>}
          {detalle.messages.map(m => (
            <div key={m.id} style={{
              maxWidth: '92%', marginBottom: '10px', padding: '10px 13px', borderRadius: '14px',
              marginLeft: m.es_equipo ? 'auto' : 0,
              background: m.es_equipo ? 'linear-gradient(135deg, #123524 0%, #0b1f16 100%)' : '#1a202c',
              border: m.es_equipo ? '1px solid #1f6b45' : '1px solid #2d3748',
            }}>
              <div style={{ fontSize: '10.5px', fontWeight: 800, color: m.es_equipo ? '#00e676' : '#718096', marginBottom: '4px' }}>
                {m.es_equipo ? '🎧 EQUIPO ROYALBET' : `${user?.username || 'Tú'}`} · {fecha(m.created_at)}
              </div>
              <div style={{ fontSize: '13.5px', lineHeight: 1.55, color: '#e2e8f0', whiteSpace: 'pre-wrap' }}>{m.mensaje}</div>
            </div>
          ))}

          {t.estado !== 'cerrado' && (
            <>
              <textarea
                value={respuesta} onChange={e => setRespuesta(e.target.value)} rows={3}
                placeholder="Escribe tu respuesta..."
                style={{ width: '100%', background: '#121212', border: '1px solid #2d3748', borderRadius: '10px', color: '#fff', padding: '11px 13px', fontSize: '13.5px', marginTop: '8px', resize: 'vertical' }}
              />
              <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
                <button onClick={responder} disabled={busy === 'responder' || !respuesta.trim()} style={{ flex: 1, background: '#00b86b', color: '#04140c', border: 'none', borderRadius: '10px', padding: '12px', fontSize: '14px', fontWeight: 800, cursor: 'pointer' }}>
                  {busy === 'responder' ? 'Enviando...' : 'Responder'}
                </button>
                <button onClick={() => cambiarEstado(true)} disabled={busy === 'estado'} style={{ background: '#3a3a3d', color: '#fff', border: 'none', borderRadius: '10px', padding: '12px 16px', fontSize: '13px', fontWeight: 700, cursor: 'pointer' }}>
                  Cerrar ticket
                </button>
              </div>
            </>
          )}
          {t.estado === 'cerrado' && (
            <button onClick={() => cambiarEstado(false)} disabled={busy === 'estado'} style={{ width: '100%', background: '#2b6cb0', color: '#fff', border: 'none', borderRadius: '10px', padding: '12px', fontSize: '14px', fontWeight: 800, cursor: 'pointer', marginTop: '8px' }}>
              Reabrir ticket
            </button>
          )}
        </div>
      </div>
    );
  }

  // ─── VISTA LISTA ───
  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#0a0a0a', color: 'white', paddingBottom: '90px' }}>
      <div style={{ display: 'flex', alignItems: 'center', padding: '15px 20px', position: 'sticky', top: 0, backgroundColor: '#0a0a0a', zIndex: 10, borderBottom: '1px solid #1c1c1e' }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: 'white', fontSize: '26px', cursor: 'pointer', marginRight: '12px', lineHeight: 1 }}>‹</button>
        <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 800 }}>🎧 Soporte y reportes</h2>
      </div>

      <div style={{ padding: '14px 16px' }}>
        {/* TRES PESTAÑAS CON CONTADOR (idea tienda) */}
        <div style={{ display: 'flex', gap: '6px', marginBottom: '14px' }}>
          {TIPOS.map(tp => (
            <button key={tp.key} onClick={() => setTipo(tp.key)} style={{
              flex: 1, background: tipo === tp.key ? '#1f6b45' : '#121212', border: tipo === tp.key ? '1px solid #00e676' : '1px solid #2d3748',
              borderRadius: '10px', padding: '9px 4px', cursor: 'pointer', color: tipo === tp.key ? '#fff' : '#a0aec0',
            }}>
              <div style={{ fontSize: '15px' }}>{tp.icon}</div>
              <div style={{ fontSize: '10.5px', fontWeight: 800 }}>{tp.label}</div>
              <div style={{ fontSize: '9.5px', color: '#9ad8b8' }}>{data.abiertos?.[tp.key] || 0}/{tp.max} abiertos</div>
            </button>
          ))}
        </div>

        {msg && <p style={{ color: msg.ok ? '#00e676' : '#ef4444', fontSize: '13.5px' }}>{msg.text}</p>}

        {/* NUEVO TICKET */}
        {nuevoAbierto ? (
          <div style={{ background: '#121212', border: '1px solid #1f6b45', borderRadius: '12px', padding: '14px', marginBottom: '14px' }}>
            <label style={{ fontSize: '12px', color: '#a0aec0', display: 'block', marginBottom: '5px' }}>Asunto (máx. 120)</label>
            <input type="text" maxLength={120} value={form.asunto} onChange={e => setForm({ ...form, asunto: e.target.value })}
              placeholder={`Ej: problema con ${meta.label.toLowerCase()}`}
              style={{ width: '100%', background: '#0a0a0a', border: '1px solid #2d3748', borderRadius: '8px', color: '#fff', padding: '10px 12px', fontSize: '13.5px', marginBottom: '10px' }} />
            <label style={{ fontSize: '12px', color: '#a0aec0', display: 'block', marginBottom: '5px' }}>Descripción (máx. 5000)</label>
            <textarea rows={5} maxLength={5000} value={form.mensaje} onChange={e => setForm({ ...form, mensaje: e.target.value })}
              placeholder="Cuéntanos con detalle qué pasó..."
              style={{ width: '100%', background: '#0a0a0a', border: '1px solid #2d3748', borderRadius: '8px', color: '#fff', padding: '10px 12px', fontSize: '13.5px', resize: 'vertical' }} />
            <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
              <button onClick={crearTicket} disabled={busy === 'crear' || !form.asunto.trim() || !form.mensaje.trim()}
                style={{ flex: 1, background: '#00b86b', color: '#04140c', border: 'none', borderRadius: '10px', padding: '12px', fontSize: '14px', fontWeight: 800, cursor: 'pointer' }}>
                {busy === 'crear' ? 'Enviando...' : `Enviar ${meta.label.toLowerCase()}`}
              </button>
              <button onClick={() => setNuevoAbierto(false)} style={{ background: '#3a3a3d', color: '#fff', border: 'none', borderRadius: '10px', padding: '12px 16px', fontSize: '13px', fontWeight: 700, cursor: 'pointer' }}>Cancelar</button>
            </div>
          </div>
        ) : cupoLleno ? (
          <p style={{ background: '#3d2f10', border: '1px solid #e2b04a66', color: '#e2b04a', borderRadius: '10px', padding: '10px 13px', fontSize: '13px' }}>
            ⚠️ Llegaste al máximo de {meta.max} {meta.plural} abiertos. Cierra uno antes de abrir otro.
          </p>
        ) : (
          <button onClick={() => { setNuevoAbierto(true); setMsg(null); }} style={{
            width: '100%', background: '#00b86b', color: '#04140c', border: 'none', borderRadius: '12px',
            padding: '13px', fontSize: '15px', fontWeight: 800, cursor: 'pointer', marginBottom: '14px',
          }}>
            + Abrir un ticket de {meta.label.toLowerCase()}
          </button>
        )}

        {/* LISTA DE TICKETS */}
        {loading ? (
          <p style={{ color: '#718096', textAlign: 'center' }}>Cargando...</p>
        ) : (
          <>
            {data.tickets.map(t => {
              const badge = ESTADO_BADGE[t.estado] || ESTADO_BADGE.abierto;
              return (
                <div key={t.id} onClick={() => abrirDetalle(t.id)} style={{
                  background: '#121212', border: '1px solid #2d3748', borderRadius: '12px',
                  padding: '12px 14px', marginBottom: '8px', cursor: 'pointer',
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
                    <span style={{ fontSize: '13.5px', fontWeight: 700, color: '#fff', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      #{t.id} · {t.asunto}
                    </span>
                    <span style={{ background: badge.bg, color: badge.color, fontSize: '9.5px', fontWeight: 800, padding: '3px 8px', borderRadius: '14px', whiteSpace: 'nowrap' }}>{badge.text}</span>
                  </div>
                  <div style={{ fontSize: '11px', color: '#718096', marginTop: '4px' }}>Actualizado: {fecha(t.updated_at)}</div>
                </div>
              );
            })}
            {!data.tickets.length && (
              <p style={{ color: '#718096', fontSize: '13px', textAlign: 'center', padding: '26px 10px' }}>
                No tienes {meta.plural} todavía.<br />Escríbenos y el equipo te responde al buzón de mensajes.
              </p>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default Soporte;
