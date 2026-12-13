import React, { useState, useEffect, useCallback } from 'react';
import { API_URL } from './config';

// 🔥 ADMIN PANEL — Billetera (reconstruido)
// Gestiona solicitudes de depósito/retiro pendientes (tomar → aprobar/rechazar)
// y muestra el Fondo del Proyecto (bank_reserves). Requiere rol admin/superadmin.

const AdminPanel = ({ user, onBack }) => {
  const [pending, setPending] = useState({ deposits: [], withdrawals: [], reserves: { balance_ntx: 0 } });
  const [taken, setTaken] = useState({ deposits: [], withdrawals: [] });
  const [tab, setTab] = useState('pending');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(null);
  const [toast, setToast] = useState(null);

  const showToast = (msg, type = 'ok') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  const authHeaders = () => ({ Authorization: `Bearer ${localStorage.getItem('token')}` });

  const load = useCallback(async () => {
    try {
      const [p, t] = await Promise.all([
        fetch(`${API_URL}/api/admin/pending`, { headers: authHeaders() }),
        fetch(`${API_URL}/api/admin/my-taken`, { headers: authHeaders() }),
      ]);
      if (p.ok) setPending(await p.json());
      if (t.ok) setTaken(await t.json());
    } catch (e) {
      showToast('Error cargando datos', 'error');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  // 🔥 13-dic: interruptores FUNCIONALES de Inversiones / Retiros (wallet_settings)
  const [settings, setSettings] = useState({ inversiones_activas: true, retiros_activos: true });
  const [settingBusy, setSettingBusy] = useState(null);
  const loadSettings = useCallback(async () => {
    try {
      const r = await fetch(`${API_URL}/api/admin/settings`, { headers: authHeaders() });
      if (r.ok) {
        const d = await r.json();
        setSettings({ inversiones_activas: !!d.inversiones_activas, retiros_activos: !!d.retiros_activos });
      }
    } catch (e) { /* silencioso: se reintentará al volver a la pestaña */ }
  }, []);
  useEffect(() => { loadSettings(); }, [loadSettings]);

  const nombreSetting = (k) => (k === 'inversiones_activas' ? 'Inversiones' : 'Retiros');
  const alternarSetting = async (setting, value) => {
    setSettingBusy(setting);
    const prev = settings;
    setSettings(s => ({ ...s, [setting]: value }));
    try {
      const r = await fetch(`${API_URL}/api/admin/settings/toggle`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ setting, value }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      showToast(value
        ? `${nombreSetting(setting)} ACTIVADOS — el botón ya aparece en la billetera`
        : `${nombreSetting(setting)} DESACTIVADOS — el botón se ocultó de la billetera`);
    } catch (e) {
      setSettings(prev);
      showToast(e.message, 'error');
    } finally {
      setSettingBusy(null);
    }
  };

  const act = async (path, requestId) => {
    setBusy(requestId);
    try {
      const res = await fetch(`${API_URL}/api/admin/${path}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeaders() },
        body: JSON.stringify({ request_id: requestId }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Error en la operación');
      showToast(data.message || 'Operación realizada');
      await load();
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setBusy(null);
    }
  };

  const fmt = (n) => Number(n || 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  // 🎧 13-dic: SOPORTE (soporte / bugs / sugerencias — idea de la rama tienda)
  const TIPO_META = { soporte: { icon: '🎧', label: 'Soporte' }, bug: { icon: '🐛', label: 'Bug' }, sugerencia: { icon: '💡', label: 'Sugerencia' } };
  const ESTADO_BADGE = {
    abierto: { text: 'ABIERTO', bg: '#00b86b', color: '#04140c' },
    revision: { text: 'EN REVISIÓN', bg: '#3b82f6', color: '#fff' },
    resuelto: { text: 'RESUELTO', bg: '#e2b04a', color: '#231a05' },
    cerrado: { text: 'CERRADO', bg: '#3a3a3d', color: '#cfcfcf' },
  };
  const [supList, setSupList] = useState({ tickets: [], resumen: [], pendientes: 0 });
  const [supFilters, setSupFilters] = useState({ tipo: '', soloAbiertos: true, q: '' });
  const [supDetail, setSupDetail] = useState(null);
  const [supReply, setSupReply] = useState('');
  const [supBusy, setSupBusy] = useState(null);
  const supHeaders = () => ({ 'Content-Type': 'application/json', ...authHeaders() });

  const loadSoporte = useCallback(async (f = supFilters) => {
    try {
      const qs = new URLSearchParams();
      if (f.tipo) qs.set('tipo', f.tipo);
      if (f.soloAbiertos) qs.set('soloAbiertos', '1');
      if (f.q) qs.set('q', f.q);
      const r = await fetch(`${API_URL}/api/support/admin/list?${qs}`, { headers: authHeaders() });
      const d = await r.json();
      if (r.ok) setSupList(d); else showToast(d.error || 'Error cargando soporte', 'error');
    } catch (e) {
      showToast('Error cargando soporte', 'error');
    }
  }, []);

  const abrirTicket = async (id) => {
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${id}`, { headers: authHeaders() });
      const d = await r.json();
      if (r.ok) setSupDetail(d); else showToast(d.error || 'Error', 'error');
    } catch (e) {
      showToast('Error cargando el ticket', 'error');
    }
  };

  const supResponder = async () => {
    if (!supReply.trim() || !supDetail) return;
    setSupBusy('reply');
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${supDetail.ticket.id}/reply`, {
        method: 'POST', headers: supHeaders(), body: JSON.stringify({ mensaje: supReply }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      showToast(d.message);
      setSupReply('');
      abrirTicket(supDetail.ticket.id);
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setSupBusy(null);
    }
  };

  const supEstado = async (estado, prioridad) => {
    if (!supDetail) return;
    setSupBusy('estado');
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${supDetail.ticket.id}/status`, {
        method: 'POST', headers: supHeaders(), body: JSON.stringify({ estado, prioridad }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      showToast(d.message);
      abrirTicket(supDetail.ticket.id);
      loadSoporte();
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setSupBusy(null);
    }
  };

  const supEliminar = async () => {
    if (!supDetail) return;
    if (!window.confirm(`¿Eliminar el ticket #${supDetail.ticket.id} con toda su conversación?`)) return;
    setSupBusy('delete');
    try {
      const r = await fetch(`${API_URL}/api/support/admin/tickets/${supDetail.ticket.id}`, { method: 'DELETE', headers: authHeaders() });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      showToast(d.message);
      setSupDetail(null);
      loadSoporte();
    } catch (e) {
      showToast(e.message, 'error');
    } finally {
      setSupBusy(null);
    }
  };

  // Carga la lista de soporte al entrar a la pestaña (y refresca al volver)
  useEffect(() => { if (tab === 'soporte') { setSupDetail(null); loadSoporte(); } }, [tab]); // eslint-disable-line

  const Row = ({ r, kind }) => (
    <div style={{ background: '#1a202c', border: '1px solid #2d3748', borderRadius: '10px', padding: '12px 14px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', marginBottom: '8px' }}>
      <div style={{ minWidth: 0 }}>
        <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.9rem' }}>
          #{r.id} · {r.username} · <span style={{ color: '#e2b04a' }}>{fmt(r.amount_ntx ?? r.amount)} NTX-20</span>
        </div>
        <div style={{ color: '#718096', fontSize: '0.72rem', marginTop: '2px' }}>
          {r.status} · {r.created_at ? new Date(r.created_at).toLocaleString() : ''}
        </div>
      </div>
      <div style={{ display: 'flex', gap: '6px', flexShrink: 0 }}>
        {kind === 'deposit' ? (
          <>
            {r.status === 'pending' && <button onClick={() => act('deposits/take', r.id)} disabled={busy === r.id} style={btnStyle('#2b6cb0')}>Tomar</button>}
            {r.status === 'taken' && <button onClick={() => act('deposits/approve', r.id)} disabled={busy === r.id} style={btnStyle('#00b86b')}>Aprobar</button>}
          </>
        ) : (
          <>
            {r.status === 'pending' && <button onClick={() => act('withdrawals/take', r.id)} disabled={busy === r.id} style={btnStyle('#2b6cb0')}>Tomar</button>}
            {r.status === 'taken' && (
              <>
                <button onClick={() => act('withdrawals/approve', r.id)} disabled={busy === r.id} style={btnStyle('#00b86b')}>Aprobar</button>
                <button onClick={() => act('withdrawals/reject', r.id)} disabled={busy === r.id} style={btnStyle('#e53e3e')}>Rechazar</button>
              </>
            )}
          </>
        )}
      </div>
    </div>
  );

  const btnStyle = (bg) => ({
    background: bg, color: '#fff', border: 'none', borderRadius: '8px',
    padding: '8px 14px', fontWeight: 'bold', fontSize: '0.8rem', cursor: 'pointer',
  });

  return (
    <div style={{ backgroundColor: '#0b0b0d', minHeight: '100vh', color: 'white', paddingBottom: '40px' }}>
      <div style={{ display: 'flex', alignItems: 'center', padding: '15px 20px', position: 'sticky', top: 0, backgroundColor: '#0b0b0d', zIndex: 10 }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: 'white', fontSize: '24px', cursor: 'pointer', marginRight: '15px' }}>‹</button>
        <h2 style={{ margin: 0, fontSize: '24px', fontWeight: 800, flex: 1 }}>Admin · Gestión del Casino</h2>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: '#1c1c1e', border: '1px solid #2a2a2c', padding: '7px 16px', borderRadius: '20px' }}>
          <span style={{ color: '#718096', fontSize: '12px' }}>Fondo del Proyecto</span>
          <span style={{ color: '#e2b04a', fontWeight: 'bold' }}>{fmt(pending.reserves?.balance_ntx)} NTX-20</span>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '9px', padding: '8px 20px 4px' }}>
        {[['pending', 'Pendientes'], ['taken', 'Mis solicitudes tomadas'], ['inversiones', 'Inversiones · Retiro'], ['soporte', '🎧 Soporte']].map(([key, label]) => (
          <button key={key} onClick={() => setTab(key)} style={{
            padding: '9px 18px', borderRadius: '10px', cursor: 'pointer', fontWeight: '600', fontSize: '13.5px',
            background: tab === key ? '#3a3a3d' : '#1c1c1e',
            color: tab === key ? 'white' : '#9a9a9e',
            border: tab === key ? '1px solid #4a4a4d' : '1px solid #2a2a2c',
          }}>{label}</button>
        ))}
      </div>

      <div style={{ padding: '16px 20px' }}>
        {loading ? (
          <p style={{ color: '#666' }}>Cargando...</p>
        ) : tab === 'inversiones' ? (
          <>
            <h3 style={{ color: '#00e676', fontSize: '1rem' }}>Inversiones y Retiro — activar / desactivar</h3>
            <p style={{ color: '#718096', fontSize: '0.78rem', marginBottom: '12px' }}>
              🔥 13-dic: 100% funcional. Desactivado = el botón desaparece de la billetera del usuario. Son dos botones INDEPENDIENTES.
            </p>
            {/* 🔥 DOS INTERRUPTORES FUNCIONALES (wallet_settings vía /api/admin/settings) */}
            {[
              { key: 'inversiones_activas', titulo: 'Inversiones', desc: 'Controla el botón RECIBIR de la billetera del usuario. Desactivado = oculto.' },
              { key: 'retiros_activos', titulo: 'Retiros', desc: 'Controla el botón RETIRAR de la billetera del usuario. Desactivado = oculto.' },
            ].map(sw => (
              <div key={sw.key} style={{ background: '#1a202c', border: '1px solid #2d3748', borderRadius: '10px', padding: '14px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', maxWidth: '560px', marginBottom: '10px' }}>
                <div>
                  <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.92rem' }}>
                    {sw.titulo} <span style={{ color: settings[sw.key] ? '#00b86b' : '#e53e3e', fontSize: '0.72rem', fontWeight: 700 }}>{settings[sw.key] ? '· ACTIVO' : '· DESACTIVADO'}</span>
                  </div>
                  <div style={{ color: '#718096', fontSize: '0.74rem', marginTop: '3px' }}>{sw.desc}</div>
                </div>
                <div
                  onClick={() => alternarSetting(sw.key, !settings[sw.key])}
                  style={{
                    width: '52px', height: '28px', borderRadius: '14px',
                    background: settings[sw.key] ? '#00b86b' : '#3a3a3d',
                    position: 'relative', cursor: settingBusy ? 'wait' : 'pointer',
                    transition: 'background 0.2s', flexShrink: 0, opacity: settingBusy ? 0.6 : 1,
                  }}
                  title={settings[sw.key] ? 'Click para desactivar' : 'Click para activar'}
                >
                  <div style={{ position: 'absolute', top: '3px', left: settings[sw.key] ? '27px' : '3px', width: '22px', height: '22px', borderRadius: '50%', background: '#fff', transition: 'left 0.2s' }} />
                </div>
              </div>
            ))}
            <p style={{ color: '#718096', fontSize: '0.78rem', marginTop: '14px' }}>
              Las demás funciones del casino (módulos) se administran en Configuración del Sistema → pestañas 🧩 Módulo y 🏆 Clasificatoria.
            </p>
          </>
        ) : tab === 'soporte' ? (
          supDetail ? (
            /* ── DETALLE DEL TICKET: conversación + responder + estado ── */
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
            /* ── LISTA DE TICKETS + RESUMEN + FILTROS ── */
            <>
              <h3 style={{ color: '#00e676', fontSize: '1rem', marginTop: 0 }}>🎧 Soporte — {supList.pendientes} pendientes</h3>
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
          )
        ) : tab === 'pending' ? (
          <>
            <h3 style={{ color: '#00e676', fontSize: '1rem' }}>Depósitos pendientes ({pending.deposits?.length || 0})</h3>
            {(pending.deposits || []).map(r => <Row key={`d-${r.id}`} r={r} kind="deposit" />)}
            {!(pending.deposits || []).length && <p style={{ color: '#666', fontSize: '0.85rem' }}>Sin depósitos pendientes.</p>}
            <h3 style={{ color: '#e2b04a', fontSize: '1rem', marginTop: '1.4rem' }}>Retiros pendientes ({pending.withdrawals?.length || 0})</h3>
            {(pending.withdrawals || []).map(r => <Row key={`w-${r.id}`} r={r} kind="withdrawal" />)}
            {!(pending.withdrawals || []).length && <p style={{ color: '#666', fontSize: '0.85rem' }}>Sin retiros pendientes.</p>}
          </>
        ) : (
          <>
            <h3 style={{ color: '#00e676', fontSize: '1rem' }}>Depósitos tomados ({taken.deposits?.length || 0})</h3>
            {(taken.deposits || []).map(r => <Row key={`td-${r.id}`} r={r} kind="deposit" />)}
            {!(taken.deposits || []).length && <p style={{ color: '#666', fontSize: '0.85rem' }}>No has tomado depósitos.</p>}
            <h3 style={{ color: '#e2b04a', fontSize: '1rem', marginTop: '1.4rem' }}>Retiros tomados ({taken.withdrawals?.length || 0})</h3>
            {(taken.withdrawals || []).map(r => <Row key={`tw-${r.id}`} r={r} kind="withdrawal" />)}
            {!(taken.withdrawals || []).length && <p style={{ color: '#666', fontSize: '0.85rem' }}>No has tomado retiros.</p>}
          </>
        )}
      </div>

      {toast && (
        <div style={{
          position: 'fixed', bottom: '30px', left: '50%', transform: 'translateX(-50%)',
          background: toast.type === 'error' ? '#ef4444' : '#00b86b',
          color: 'white', padding: '12px 22px', borderRadius: '25px', fontWeight: 'bold', fontSize: '14px',
          zIndex: 999, boxShadow: '0 6px 20px rgba(0,0,0,0.5)',
        }}>
          {toast.msg}
        </div>
      )}
    </div>
  );
};

export default AdminPanel;
