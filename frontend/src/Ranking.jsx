import { useState, useEffect } from 'react';
import { API_URL } from './config';

/* 🔥 RANKING — clon de la página Ranking de MTT (captura 12-dic móvil):
   header Back + título, tabs píldora (Salas Casual / Torneos), filtro de
   periodo, PODIO 3D (plata/oro/bronce con laureles) y lista de posiciones. */

const AVATAR_COLORS = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ef4444', '#06b6d4', '#ec4899'];

function Avatar({ user, size = 44 }) {
  const style = {
    width: size, height: size, borderRadius: '50%',
    background: `linear-gradient(180deg, #3a3f4b, #20242c)`,
    border: '2px solid #171a20',
    display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontWeight: 800, color: '#fff', fontSize: size * 0.4, overflow: 'hidden', flexShrink: 0,
  };
  if (user.avatar_url) {
    return <img src={user.avatar_url.startsWith('http') ? user.avatar_url : `${API_URL}${user.avatar_url}`} alt="" style={{ ...style, objectFit: 'cover' }} />;
  }
  return <div style={style}>{(user.username || '?').slice(0, 1).toUpperCase()}</div>;
}

function Podio({ top3, period }) {
  // Cajas del podio estilo MTT: oro al centro (1), plata izquierda (2), bronce derecha (3)
  const cajas = [
    { pos: 1, h: 54, bg: 'linear-gradient(180deg, #f7d774, #c99b2e)', ring: '#ffe9a8', order: 1 },
    { pos: 0, h: 40, bg: 'linear-gradient(180deg, #d7dbe2, #8f959e)', ring: '#eef1f5', order: 0 },
    { pos: 2, h: 46, bg: 'linear-gradient(180deg, #e2a679, #a86b45)', ring: '#f5cdb1', order: 2 },
  ];
  return (
    <div style={{
      borderRadius: '16px', overflow: 'hidden', marginBottom: '14px',
      background: 'radial-gradient(120% 90% at 50% 0%, #1d4ed8 0%, #172554 45%, #0b1020 100%)',
      boxShadow: '0 10px 24px rgba(0,0,0,0.55)',
    }}>
      <div style={{ textAlign: 'center', padding: '16px 12px 6px' }}>
        <div style={{ color: '#93b4ff', fontSize: '0.72rem', fontWeight: 700, letterSpacing: '1px' }}>{period}</div>
        <div style={{ color: '#ffffff', fontSize: '1.05rem', fontWeight: 900, marginTop: '2px' }}>
          {period === 'Esta Semana' ? 'Ranking Semanal' : 'Ranking General'}
        </div>
        <div style={{ color: '#7fa3e8', fontSize: '0.65rem', marginTop: '2px', letterSpacing: '4px' }}>ROYALBET SPORTS</div>
      </div>
      <div style={{ display: 'flex', alignItems: 'flex-end', justifyContent: 'center', gap: 6, padding: '10px 8px 0', position: 'relative' }}>
        {/* Laureles decorativos */}
        <div style={{ position: 'absolute', top: 38, left: '6%', fontSize: '1.6rem', opacity: 0.5 }}>🌿</div>
        <div style={{ position: 'absolute', top: 38, right: '6%', fontSize: '1.6rem', opacity: 0.5, transform: 'scaleX(-1)' }}>🌿</div>
        {cajas.map((c) => {
          const u = top3[c.pos];
          return (
            <div key={c.pos} style={{ flex: 1, maxWidth: 110, display: 'flex', flexDirection: 'column', alignItems: 'center', order: c.order }}>
              <Avatar user={u || { username: '?' }} size={c.pos === 0 ? 56 : 46} />
              <div style={{
                marginTop: 4, marginBottom: 2, width: 22, height: 22, borderRadius: '50%',
                background: c.bg, color: '#1a1408', display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontWeight: 900, fontSize: '0.8rem', border: `2px solid ${c.ring}`, boxShadow: '0 2px 6px rgba(0,0,0,0.4)',
              }}>{c.pos + 1}</div>
              <div style={{
                width: '100%', height: c.h, borderRadius: '8px 8px 0 0', background: c.bg,
                borderTop: `3px solid ${c.ring}`, opacity: u ? 1 : 0.35,
              }} />
              <div style={{ marginTop: -c.h + 6, height: c.h - 6, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-start', paddingTop: 4 }}>
                <div style={{ color: '#10131a', fontWeight: 900, fontSize: '0.68rem', maxWidth: 92, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{u ? u.username : '—'}</div>
                <div style={{ color: 'rgba(16,19,26,0.75)', fontWeight: 800, fontSize: '0.62rem' }}>{u ? `${Number(u.balance_ntx).toLocaleString('es')} NTX` : ''}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function Ranking({ onBack }) {
  const [tab, setTab] = useState('casual');
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    fetch(`${API_URL}/api/games/ranking?limit=50`)
      .then(r => r.json())
      .then(data => { if (alive) setPlayers(Array.isArray(data) ? data : []); })
      .catch(() => {})
      .finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, []);

  const top3 = [players[1], players[0], players[2]]; // plata, oro, bronce
  const resto = players.slice(3);

  return (
    <div style={{ minHeight: '100vh', background: '#0a0c10', color: '#e8eaee', paddingBottom: '40px' }}>
      {/* Header estilo MTT: Back + título centrado */}
      <div style={{
        position: 'sticky', top: 0, zIndex: 20, display: 'flex', alignItems: 'center',
        background: 'rgba(10,12,16,0.92)', backdropFilter: 'blur(8px)', borderBottom: '1px solid #1c1f26',
        padding: 'calc(10px + env(safe-area-inset-top)) 14px 10px',
      }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: '#c8cdd6', fontSize: '0.95rem', display: 'flex', alignItems: 'center', gap: 4, cursor: 'pointer' }}>
          ‹ Volver
        </button>
        <div style={{ flex: 1, textAlign: 'center', fontWeight: 900, fontSize: '1.1rem' }}>Ranking</div>
        <div style={{ width: 60 }} />
      </div>

      <div style={{ padding: '14px' }}>
        {/* Tabs píldora (MTT: Casual Rooms Profits / Tournament Profits) */}
        <div style={{ display: 'flex', gap: 8, marginBottom: 14 }}>
          {[
            { id: 'casual', label: 'Salas Casual', icon: '🎯' },
            { id: 'torneos', label: 'Torneos', icon: '🏆' },
          ].map(t => (
            <button key={t.id} onClick={() => setTab(t.id)} style={{
              flex: 1, padding: '10px 8px', borderRadius: 12, border: 'none', cursor: 'pointer',
              fontWeight: 800, fontSize: '0.85rem', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6,
              background: tab === t.id ? '#1d4ed8' : '#191d24',
              color: tab === t.id ? '#fff' : '#8b919c',
              boxShadow: tab === t.id ? '0 4px 14px rgba(29,78,216,0.35)' : 'none',
            }}>{t.icon} {t.label}</button>
          ))}
        </div>

        {/* Filtro de periodo (MTT: This Week) */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <div style={{ fontWeight: 900, fontSize: '1.05rem' }}>{tab === 'casual' ? 'Beneficios en Salas Casual' : 'Beneficios en Torneos'}</div>
          <div style={{ background: '#191d24', border: '1px solid #262b33', borderRadius: 10, padding: '6px 10px', fontSize: '0.78rem', color: '#c8cdd6', fontWeight: 700 }}>
            Esta Semana ▾
          </div>
        </div>

        {loading ? (
          <div style={{ textAlign: 'center', color: '#8b919c', padding: '40px 0' }}>Cargando ranking…</div>
        ) : players.length === 0 ? (
          <Podio top3={[null, null, null]} period="Esta Semana" />
        ) : (
          <>
            <Podio top3={top3} period="Esta Semana" />
            {/* Lista de posiciones */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              {resto.map((p, i) => (
                <div key={p.id} style={{
                  display: 'flex', alignItems: 'center', gap: 10,
                  background: '#12151b', border: '1px solid #20242c', borderRadius: 12, padding: '8px 12px',
                }}>
                  <div style={{ width: 26, textAlign: 'center', fontWeight: 900, color: '#8b919c', fontSize: '0.9rem' }}>{i + 4}</div>
                  <Avatar user={p} size={36} />
                  <div style={{ flex: 1, fontWeight: 800, fontSize: '0.9rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{p.username}</div>
                  <div style={{ fontWeight: 900, color: '#ffd966', fontSize: '0.9rem' }}>{Number(p.balance_ntx).toLocaleString('es')}</div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
