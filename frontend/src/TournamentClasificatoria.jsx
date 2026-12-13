import React, { useState, useEffect, useCallback } from 'react';
import { API_URL } from './config';

// 🏆 RONDA 16 (13-dic): TABLA DE CLASIFICATORIA (clon del estilo ClubGG)
// Se abre desde la burbuja flotante del lobby. Muestra:
// - Título y premio NTX-20 del torneo
// - Desde cuándo empezó y cuándo termina (con cuenta atrás en vivo)
// - Tabla de posiciones en vivo + MI posición destacada
// - Si ya terminó: el ganador y el premio entregado

const fmtPts = (n) => Number(n || 0).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function restante(endAt, serverOffset) {
  const ms = new Date(endAt).getTime() - (Date.now() + serverOffset);
  if (ms <= 0) return 'Finalizado';
  const s = Math.floor(ms / 1000);
  const d = Math.floor(s / 86400);
  const h = Math.floor((s % 86400) / 3600);
  const m = Math.floor((s % 3600) / 60);
  if (d > 0) return `${d}d ${h}h ${m}m`;
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m ${s % 60}s`;
}

const fecha = (d) => (d ? new Date(d).toLocaleString('es-ES', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—');

const TournamentClasificatoria = ({ user, onBack }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [serverOffset, setServerOffset] = useState(0);
  const [, setTick] = useState(0); // reloj de la cuenta atrás

  const load = useCallback(async () => {
    try {
      const r = await fetch(`${API_URL}/api/tournaments/leaderboard`, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error al cargar');
      setServerOffset(new Date(d.server_time).getTime() - Date.now());
      setData(d);
      setError('');
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);
  useEffect(() => {
    const a = setInterval(load, 20000);            // refresco de datos
    const b = setInterval(() => setTick(t => t + 1), 1000); // cuenta atrás
    return () => { clearInterval(a); clearInterval(b); };
  }, [load]);

  const t = data?.tournament;
  const medallas = ['🥇', '🥈', '🥉'];

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#0a0a0a', color: 'white', paddingBottom: '90px' }}>
      {/* HEADER */}
      <div style={{ display: 'flex', alignItems: 'center', padding: '15px 20px', position: 'sticky', top: 0, backgroundColor: '#0a0a0a', zIndex: 10, borderBottom: '1px solid #1c1c1e' }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: 'white', fontSize: '26px', cursor: 'pointer', marginRight: '12px', lineHeight: 1 }}>‹</button>
        <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 800 }}>Tabla de Clasificación</h2>
      </div>

      {loading ? (
        <p style={{ color: '#718096', padding: '40px 20px', textAlign: 'center' }}>Cargando clasificatoria...</p>
      ) : error ? (
        <p style={{ color: '#ef4444', padding: '40px 20px', textAlign: 'center' }}>{error}</p>
      ) : !t ? (
        <div style={{ padding: '60px 24px', textAlign: 'center' }}>
          <div style={{ fontSize: '46px', marginBottom: '12px' }}>🏆</div>
          <p style={{ color: '#a0aec0', fontSize: '15px', lineHeight: 1.6 }}>
            Ahora mismo no hay ninguna clasificatoria activa.<br />
            Cuando el administrador cree una, aparecerá una burbuja flotante en el lobby.
          </p>
        </div>
      ) : (
        <div style={{ padding: '16px 16px 0' }}>
          {/* TARJETA DEL TORNEO */}
          <div style={{ background: 'linear-gradient(135deg, #123524 0%, #0b1f16 100%)', border: '1px solid #1f6b45', borderRadius: '16px', padding: '18px', marginBottom: '14px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
              <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 800, color: '#fff' }}>🏆 {t.name}</h3>
              {t.status === 'active'
                ? <span style={{ background: '#00b86b', color: '#04140c', fontSize: '11px', fontWeight: 800, padding: '4px 10px', borderRadius: '20px', whiteSpace: 'nowrap' }}>EN VIVO</span>
                : <span style={{ background: '#3a3a3d', color: '#cfcfcf', fontSize: '11px', fontWeight: 800, padding: '4px 10px', borderRadius: '20px', whiteSpace: 'nowrap' }}>TERMINADO</span>}
            </div>

            <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px', marginTop: '12px' }}>
              <span style={{ fontSize: '13px', color: '#9ad8b8' }}>Premio al 1er puesto:</span>
              <span style={{ fontSize: '24px', fontWeight: 900, color: '#e2b04a' }}>{Number(t.prize_ntx).toLocaleString('en-US')} NTX-20</span>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '12px', fontSize: '12.5px', color: '#c8d6cf' }}>
              <span style={{ background: 'rgba(255,255,255,0.06)', padding: '5px 10px', borderRadius: '8px' }}>▶ Empezó: {fecha(t.start_at)}</span>
              <span style={{ background: 'rgba(255,255,255,0.06)', padding: '5px 10px', borderRadius: '8px' }}>
                ⏳ Termina: {fecha(t.end_at)}
                {t.status === 'active' && <b style={{ color: '#00e676', marginLeft: '6px' }}>({restante(t.end_at, serverOffset)})</b>}
              </span>
            </div>
            <p style={{ margin: '10px 0 0', fontSize: '11.5px', color: '#7fa890' }}>
              Los puntos son tus NTX-20 NETOS ganados en las mesas de poker durante el periodo. La tabla se actualiza mano a mano.
            </p>
          </div>

          {/* GANADOR (si ya terminó) */}
          {t.status === 'finished' && t.awarded_username && (
            <div style={{ background: '#121212', border: '1px solid #e2b04a55', borderRadius: '14px', padding: '14px', marginBottom: '14px', textAlign: 'center' }}>
              <div style={{ fontSize: '15px', color: '#e2b04a', fontWeight: 800 }}>🥇 {t.awarded_username} — {fmtPts(t.awarded_points)} pts</div>
              <div style={{ fontSize: '12.5px', color: '#a0aec0', marginTop: '4px' }}>Premio de {Number(t.prize_ntx).toLocaleString('en-US')} NTX-20 entregado automáticamente</div>
            </div>
          )}

          {/* MI POSICIÓN (si salgo del top 50) */}
          {data.me && data.me.position > 50 && (
            <div style={{ background: '#121212', border: '1px solid #1f6b45', borderRadius: '12px', padding: '12px 14px', marginBottom: '14px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontWeight: 800, color: '#00e676' }}>#{data.me.position} · {data.me.username} (tú)</span>
                <span style={{ color: '#e2b04a', fontWeight: 800 }}>{fmtPts(data.me.points)} pts</span>
              </div>
            </div>
          )}

          {/* TABLA DE POSICIONES */}
          <div style={{ background: '#121212', border: '1px solid #2d3748', borderRadius: '14px', overflow: 'hidden' }}>
            <div style={{ display: 'flex', padding: '12px 14px', borderBottom: '1px solid #2d3748', color: '#718096', fontSize: '12px', fontWeight: 700 }}>
              <span style={{ width: '46px' }}>Puesto</span>
              <span style={{ flex: 1 }}>Jugador</span>
              <span style={{ width: '92px', textAlign: 'right' }}>Puntos</span>
            </div>
            {(data.top || []).map(r => {
              const esYo = user && r.user_id === user.id;
              return (
                <div key={r.user_id} style={{
                  display: 'flex', alignItems: 'center', padding: '11px 14px',
                  borderBottom: '1px solid #1c1c1e',
                  background: esYo ? 'rgba(0,230,118,0.10)' : 'transparent',
                  borderLeft: esYo ? '3px solid #00e676' : '3px solid transparent',
                }}>
                  <span style={{ width: '46px', fontSize: '14px', fontWeight: 800, color: r.position <= 3 ? '#e2b04a' : '#cfd8e3' }}>
                    {r.position <= 3 ? medallas[r.position - 1] : `#${r.position}`}
                  </span>
                  <span style={{ flex: 1, fontSize: '13.5px', fontWeight: esYo ? 800 : 500, color: esYo ? '#00e676' : '#fff' }}>
                    {r.username}{esYo ? ' (tú)' : ''}
                  </span>
                  <span style={{ width: '92px', textAlign: 'right', fontSize: '13.5px', fontWeight: 800, color: '#e2b04a' }}>{fmtPts(r.points)}</span>
                </div>
              );
            })}
            {!(data.top || []).length && (
              <p style={{ color: '#718096', fontSize: '13px', padding: '22px 14px', textAlign: 'center', margin: 0 }}>
                Sin puntos todavía — juega manos en las mesas de poker para entrar en la tabla.
              </p>
            )}
          </div>
          <p style={{ color: '#4a5568', fontSize: '11px', textAlign: 'center', marginTop: '10px' }}>La tabla se actualiza automáticamente cada 20 segundos</p>
        </div>
      )}
    </div>
  );
};

export default TournamentClasificatoria;
