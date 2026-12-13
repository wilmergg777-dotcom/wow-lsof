import React, { useState, useEffect, useCallback } from 'react';
import { API_URL } from './config';

// 🎧 13-dic: SOPORTE ADMIN — página independiente (solo se abre desde el menú
// del avatar → "Soporte Admin", visible únicamente para superadmin).
// Reemplaza la pestaña que estaba dentro de Admin Billetera (quitada por
// petición del usuario). Gestiona soporte / bugs / sugerencias:
// responder como equipo, cambiar estado y prioridad, eliminar tickets.

const TIPO_META = { soporte: { icon: '🎧', label: 'Soporte' }, bug: { icon: '🐛', label: 'Bug' }, sugerencia: { icon: '💡', label: 'Sugerencia' } };
const ESTADO_BADGE = {
  abierto: { text: 'ABIERTO', bg: '#00b86b', color: '#04140c' },
  revision: { text: 'EN REVISIÓN', bg: '#3b82f6', color: '#fff' },
  resuelto: { text: 'RESUELTO', bg: '#e2b04a', color: '#231a05' },
  cerrado: { text: 'CERRADO', bg: '#3a3a3d', color: '#cfcfcf' },
};
const btnStyle = (bg) => ({
  background: bg, color: '#fff', border: 'none', borderRadius: '8px',
  padding: '8px 14px', cursor: 'pointer', fontWeight: '600', fontSize: '13px',
});

const AdminSoporte = ({ onBack }) => {
  const [supList, setSupList] = useState({ tickets: [], resumen: [], pendientes: 0 });
  const [supFilters, setSupFilters] = useState({ tipo: '', soloAbiertos: true, q: '' });
  const [supDetail, setSupDetail] = useState(null);
  const [supReply, setSupReply] = useState('');
  const [supBusy, setSupBusy] = useState(null);
  const [msg, setMsg] = useState(null);
  const authHeaders = () => ({ 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` });

  const loadSoporte = useCallback(async (f = supFilters) => {
    try {
      const qs = new URLSearchParams();
      if (f.tipo) qs.set('tipo', f.tipo);
      if (f.soloAbiertos) qs.set('soloAbiertos', '1');
      if (f.q) qs.set('q', f.q);
      const r = await fetch(`${API_URL}/api/support/admin/list?${qs}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      const d = await r.json();
      if (r.ok) setSupList(d); else setMsg({ ok: false, text: d.error || 'Error cargando soporte' });
    } catch (e) {
      setMsg({ ok: false, text: 'Error cargando soporte' });
    }
  }, []);

  useEffect(() => { loadSoporte(); }, []); // eslint-disable-line

  const abrirTicket = async (id) => {
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${id}`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      const d = await r.json();
      if (r.ok) setSupDetail(d); else setMsg({ ok: false, text: d.error || 'Error' });
    } catch (e) {
      setMsg({ ok: false, text: 'Error cargando el ticket' });
    }
  };

  const supResponder = async () => {
    if (!supReply.trim() || !supDetail) return;
    setSupBusy('reply');
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${supDetail.ticket.id}/reply`, {
        method: 'POST', headers: authHeaders(), body: JSON.stringify({ mensaje: supReply }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setMsg({ ok: true, text: d.message });
      setSupReply('');
      abrirTicket(supDetail.ticket.id);
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setSupBusy(null);
    }
  };

  const supEstado = async (estado, prioridad) => {
    if (!supDetail) return;
    setSupBusy('estado');
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${supDetail.ticket.id}/status`, {
        method: 'POST', headers: authHeaders(), body: JSON.stringify({ estado, prioridad }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setMsg({ ok: true, text: d.message });
      abrirTicket(supDetail.ticket.id);
      loadSoporte();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setSupBusy(null);
    }
  };

  const supEliminar = async () => {
    if (!supDetail) return;
    if (!window.confirm(`¿Eliminar el ticket #${supDetail.ticket.id} con toda su conversación?`)) return;
    setSupBusy('delete');
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${supDetail.ticket.id}`, { method: 'DELETE', headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setMsg({ ok: true, text: d.message });
      setSupDetail(null);
      loadSoporte();
    } catch (e) {
      setMsg({ ok: false, text: e.message });
    } finally {
      setSupBusy(null);
    }
  };

  return (
    <div style={{ backgroundColor: '#0b0b0d', minHeight: '100vh', color: 'white', paddingBottom: '40px' }}>
      <div style={{ display: 'flex', alignItems: 'center', padding: '15px 20px', position: 'sticky', top: 0, backgroundColor: '#0b0b0d', zIndex: 10 }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: 'white', fontSize: '24px', cursor: 'pointer', marginRight: '15px' }}>‹</button>
        <h2 style={{ margin: 0, fontSize: '22px', fontWeight: 800, flex: 1 }}>🎧 Soporte Admin</h2>
        {supList.pendientes > 0 && (
          <span style={{ background: '#e2b04a', color: '#231a05', fontWeight: 800, fontSize: '12px', padding: '4px 12px', borderRadius: '16px' }}>{supList.pendientes} pendientes</span>
        )}
      </div>

      <div style={{ padding: '16px 20px' }}>
        {msg && <p style={{ color: msg.ok ? '#00e676' : '#ef4444', fontSize: '13px', marginTop: 0 }}>{msg.text}</p>}

        {supDetail ? (
          /* ── DETALLE DEL TICKET ── */
          <>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
              <button onClick={() => setSupDetail(null)} style={{ background: '#1c1c1e', border: '1px solid #2a2a2c', color: '#fff', borderRadius: '8px', padding: '6px 12px', cursor: 'pointer', fontSize: '12.5px' }}>‹ Volver</button>
              <h3 style={{ color: '#00e676', fontSize: '1rem', margin: 0, flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {TIPO_META[supDetail.ticket.tipo]?.icon} #{supDetail.ticket.id} · {supDetail.ticket.asunto}
              </h3>
              <span style={{ background: ESTADO_BADGE[supDetail.ticket.estado].bg, color: ESTADO_BADGE[supDetail.ticket.estado].color, fontSize: '10px', fontWeight: 800, padding: '3px 9px', borderRadius: '14px', whiteSpace: 'nowrap' }}>
                {ESTADO_BADGE[supDetail.ticket.estado].text}
              </span>
            </div>
            <p style={{ color: '#718096', fontSize: '0.74rem', marginTop: 0 }}>
              {supDetail.ticket.username} · {TIPO_META[supDetail.ticket.tipo]?.label} · prioridad {supDetail.ticket.prioridad} · {new Date(supDetail.ticket.created_at).toLocaleString()}
            </p>
            {supDetail.messages.map(m => (
              <div key={m.id} style={{ maxWidth: '88%', marginBottom: '8px', padding: '9px 12px', borderRadius: '12px', marginLeft: m.es_equipo ? 'auto' : 0, background: m.es_equipo ? 'rgba(0,230,118,0.08)' : '#1a202c', border: m.es_equipo ? '1px solid #1f6b45' : '1px solid #2d3748' }}>
                <div style={{ fontSize: '10px', fontWeight: 800, color: m.es_equipo ? '#00e676' : '#718096', marginBottom: '3px' }}>
                  {m.es_equipo ? '🎧 EQUIPO' : supDetail.ticket.username} · {new Date(m.created_at).toLocaleString()}
                </div>
                <div style={{ fontSize: '13px', lineHeight: 1.5, color: '#e2e8f0', whiteSpace: 'pre-wrap' }}>{m.mensaje}</div>
              </div>
            ))}
            <textarea value={supReply} onChange={e => setSupReply(e.target.value)} rows={3} placeholder="Responder como el EQUIPO (llega al buzón del usuario)..."
              style={{ width: '100%', maxWidth: '560px', background: '#1a202c', border: '1px solid #2d3748', borderRadius: '10px', color: '#fff', padding: '11px 13px', fontSize: '13px', marginTop: '8px', resize: 'vertical' }} />
            <div style={{ display: 'flex', gap: '8px', marginTop: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
              <button onClick={supResponder} disabled={supBusy === 'reply' || !supReply.trim()} style={btnStyle('#2b6cb0')}>{supBusy === 'reply' ? 'Enviando...' : '📤 Responder al usuario'}</button>
              <select value={supDetail.ticket.estado} onChange={e => supEstado(e.target.value, supDetail.ticket.prioridad)} disabled={supBusy === 'estado'}
                style={{ background: '#1a202c', color: '#fff', border: '1px solid #2d3748', borderRadius: '8px', padding: '8px 10px', fontSize: '13px', cursor: 'pointer' }}>
                <option value="abierto">Estado: Abierto</option>
                <option value="revision">Estado: En revisión</option>
                <option value="resuelto">Estado: Resuelto</option>
                <option value="cerrado">Estado: Cerrado</option>
              </select>
              <select value={supDetail.ticket.prioridad} onChange={e => supEstado(supDetail.ticket.estado, e.target.value)} disabled={supBusy === 'estado'}
                style={{ background: '#1a202c', color: '#fff', border: '1px solid #2d3748', borderRadius: '8px', padding: '8px 10px', fontSize: '13px', cursor: 'pointer' }}>
                <option value="baja">Prioridad: Baja</option>
                <option value="normal">Prioridad: Normal</option>
                <option value="alta">Prioridad: Alta</option>
              </select>
              <button onClick={supEliminar} disabled={supBusy === 'delete'} style={btnStyle('#e53e3e')}>🗑 Eliminar</button>
            </div>
          </>
        ) : (
          /* ── LISTA + RESUMEN + FILTROS ── */
          <>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '12px' }}>
              {['soporte', 'bug', 'sugerencia'].map(t => {
                const r = supList.resumen.find(x => x.tipo === t);
                return (
                  <span key={t} style={{ background: '#1a202c', border: '1px solid #2d3748', borderRadius: '10px', padding: '6px 12px', fontSize: '12px' }}>
                    {TIPO_META[t].icon} {TIPO_META[t].label}: <b style={{ color: r?.abiertos ? '#e2b04a' : '#00e676' }}>{r?.abiertos || 0}</b> abiertos / {r?.total || 0} total
                  </span>
                );
              })}
            </div>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '12px' }}>
              <select value={supFilters.tipo} onChange={e => { const f = { ...supFilters, tipo: e.target.value }; setSupFilters(f); loadSoporte(f); }}
                style={{ background: '#1a202c', color: '#fff', border: '1px solid #2d3748', borderRadius: '8px', padding: '8px 10px', fontSize: '13px', cursor: 'pointer' }}>
                <option value="">Todos los tipos</option>
                <option value="soporte">🎧 Soporte</option>
                <option value="bug">🐛 Bugs</option>
                <option value="sugerencia">💡 Sugerencias</option>
              </select>
              <label style={{ color: '#ccc', fontSize: '13px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <input type="checkbox" checked={supFilters.soloAbiertos} onChange={e => { const f = { ...supFilters, soloAbiertos: e.target.checked }; setSupFilters(f); loadSoporte(f); }} style={{ width: '16px', height: '16px', cursor: 'pointer' }} />
                Solo abiertos
              </label>
              <input type="text" value={supFilters.q} placeholder="Buscar asunto o usuario..." onChange={e => { const f = { ...supFilters, q: e.target.value }; setSupFilters(f); loadSoporte(f); }}
                style={{ background: '#1a202c', color: '#fff', border: '1px solid #2d3748', borderRadius: '8px', padding: '8px 12px', fontSize: '13px', width: '200px' }} />
            </div>
            {supList.tickets.map(t => {
              const badge = ESTADO_BADGE[t.estado];
              return (
                <div key={t.id} onClick={() => abrirTicket(t.id)} style={{ background: '#1a202c', border: '1px solid #2d3748', borderRadius: '10px', padding: '11px 14px', marginBottom: '8px', cursor: 'pointer', maxWidth: '640px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span>{TIPO_META[t.tipo]?.icon}</span>
                    <span style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.88rem', flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      #{t.id} · {t.asunto}
                    </span>
                    <span style={{ background: badge.bg, color: badge.color, fontSize: '9.5px', fontWeight: 800, padding: '3px 8px', borderRadius: '14px', whiteSpace: 'nowrap' }}>{badge.text}</span>
                  </div>
                  <div style={{ color: '#718096', fontSize: '0.72rem', marginTop: '4px' }}>
                    {t.username} · 💬 {t.mensajes} · {new Date(t.updated_at).toLocaleString()}
                  </div>
                </div>
              );
            })}
            {!supList.tickets.length && <p style={{ color: '#666', fontSize: '0.85rem' }}>No hay tickets con esos filtros.</p>}
          </>
        )}
      </div>
    </div>
  );
};

export default AdminSoporte;
