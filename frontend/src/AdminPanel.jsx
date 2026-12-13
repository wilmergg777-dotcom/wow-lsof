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

  // 🔥 13-dic: el interruptor de INVERSIONES / RETIRO queda MUERTO (decorativo):
  // esas funciones son fijas y están siempre activas. La gestión de los demás
  // módulos se movió a Config Servidor → pestaña 🧩 Módulo.

  const fmt = (n) => Number(n || 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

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
        {[['pending', 'Pendientes'], ['taken', 'Mis solicitudes tomadas'], ['inversiones', 'Inversiones · Retiro']].map(([key, label]) => (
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
            <h3 style={{ color: '#00e676', fontSize: '1rem' }}>Inversiones y Retiro</h3>
            <div style={{ background: '#1a202c', border: '1px solid #2d3748', borderRadius: '10px', padding: '14px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', maxWidth: '560px', marginTop: '10px' }}>
              <div>
                <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.92rem' }}>Activar inversiones o retiro 🔒</div>
                <div style={{ color: '#718096', fontSize: '0.74rem', marginTop: '3px' }}>
                  Fijo: las inversiones y el retiro están SIEMPRE activos. Este botón es decorativo y no hace nada.
                </div>
              </div>
              <div style={{ width: '52px', height: '28px', borderRadius: '14px', background: '#00b86b', position: 'relative', cursor: 'not-allowed', opacity: 0.55, flexShrink: 0 }} title="Fijo — siempre activo">
                <div style={{ position: 'absolute', top: '3px', left: '27px', width: '22px', height: '22px', borderRadius: '50%', background: '#fff' }} />
              </div>
            </div>
            <p style={{ color: '#718096', fontSize: '0.78rem', marginTop: '14px' }}>
              Las demás funciones del casino (módulos) se administran en Configuración del Sistema → pestaña 🧩 Módulo.
            </p>
          </>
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
