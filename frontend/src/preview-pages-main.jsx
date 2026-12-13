// 🔥 SOLO PREVIEW: páginas aisladas sin App ni login (con datos simulados).
import React from 'react';
import { createRoot } from 'react-dom/client';
import Ranking from './Ranking';
import Guia from './Guia';
import Profile from './Profile';
import Minigames from './Minigames';
import ServerConfig from './ServerConfig';
import AdminPanel from './AdminPanel';
import TournamentClasificatoria from './TournamentClasificatoria';

const page = new URLSearchParams(window.location.search).get('page') || 'ranking';

// ─── MOCKS (para ver la UI con datos, sin backend) ───
const mañana = new Date(Date.now() + 86400000).toISOString();
const ayer = new Date(Date.now() - 5 * 3600000).toISOString();
const MOCKS = {
  '/api/tournaments/leaderboard': {
    tournament: { id: 1, name: 'Gran Clasificatoria de la Semana', prize_ntx: 500, start_at: ayer, end_at: mañana, status: 'active', awarded_username: null, awarded_points: null },
    server_time: new Date().toISOString(),
    top: [
      { user_id: 7, username: 'CORSARIO88', points: 310.42, position: 1 },
      { user_id: 1, username: 'Neit', points: 214.5, position: 2 },
      { user_id: 4, username: 'MaríaP', points: 118.02, position: 3 },
      { user_id: 9, username: 'ElTigre', points: 76.9, position: 4 },
      { user_id: 12, username: 'LunaBet', points: 51.33, position: 5 },
    ],
    me: { position: 2, points: 214.5, username: 'Neit' },
  },
  '/api/admin/settings': { retiros_activos: true, inversiones_activas: false, bonus_porcentaje: 10, bonus_limite_total: 1000, bonus_usado: 250 },
  '/api/admin/pending': { deposits: [{ id: 12, username: 'ElTigre', amount_ntx: 150, status: 'pending', created_at: ayer }], withdrawals: [{ id: 8, username: 'MaríaP', amount_ntx: 75.5, status: 'pending', created_at: ayer }], reserves: { balance_ntx: 48210.33 } },
  '/api/admin/my-taken': { deposits: [], withdrawals: [] },
  '/api/tournaments/admin/list': {
    tournaments: [
      { id: 1, name: 'Gran Clasificatoria de la Semana', prize_ntx: 500, start_at: ayer, end_at: mañana, status: 'active', players: 14, top_points: 310.42, awarded_username: null },
      { id: 2, name: 'Clasificatoria Flash', prize_ntx: 120, start_at: '2026-12-10 10:00', end_at: '2026-12-11 10:00', status: 'finished', players: 9, top_points: 88.2, awarded_username: 'CORSARIO88' },
    ],
    server_time: new Date().toISOString(),
  },
};
const realFetch = window.fetch.bind(window);
window.fetch = (url, opts) => {
  const path = String(url);
  for (const k of Object.keys(MOCKS)) {
    if (path.includes(k)) return Promise.resolve(new Response(JSON.stringify(MOCKS[k]), { status: 200, headers: { 'Content-Type': 'application/json' } }));
  }
  return realFetch(url, opts);
};

const IconsProxy = new Proxy({}, { get: () => () => <span style={{ width: 16, display: 'inline-block' }} /> });

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    {page === 'ranking' && <Ranking onBack={() => {}} />}
    {page === 'guia' && <Guia onBack={() => {}} />}
    {page === 'me' && (
      <Profile
        user={{ id: 1, username: 'Neit', unique_id: 'Neith', avatar_url: '' }}
        balance={2511}
        profileData={{ username: 'Neit', avatar_url: '' }}
        setProfileData={() => {}}
        isEditingProfile={false}
        setIsEditingProfile={() => {}}
        handleSaveProfile={() => {}}
        profileTab="hub"
        setProfileTab={() => {}}
        Icons={IconsProxy}
        onNavigate={() => {}}
        modOn={() => true}
      />
    )}
    {page === 'minigames' && <MinigamesWrapper />}
    {page === 'clasificatoria' && <TournamentClasificatoria user={{ id: 1 }} onBack={() => {}} />}
    {page === 'serverconfig' && <ServerConfigAuto />}
    {page === 'admin' && <AdminPanelAuto />}
  </React.StrictMode>
);

function MinigamesWrapper() {
  const [balance, setBalance] = React.useState(999.84);
  return <Minigames user={{ id: 1 }} balance={balance} setBalance={setBalance} onBack={() => {}} />;
}

// Clic automático en una pestaña concreta tras montar
function TabAuto({ texto }) {
  React.useEffect(() => {
    const t = setTimeout(() => {
      const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes(texto));
      if (b) b.click();
    }, 400);
    return () => clearTimeout(t);
  }, []);
  return null;
}
function ServerConfigAuto() { return (<><TabAuto texto="Clasificatoria" /><ServerConfig onBack={() => {}} /></>); }
function AdminPanelAuto() { return (<><TabAuto texto="Inversiones" /><AdminPanel user={{ id: 1, rol: 'superadmin' }} onBack={() => {}} /></>); }
