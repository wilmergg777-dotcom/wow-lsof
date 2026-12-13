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
import Tienda from './Tienda';
import Soporte from './Soporte';
import AdminSoporte from './AdminSoporte';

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
  '/api/shop/items': {
    emotes: [
      { id: 13, item_type: 'emote', name: 'Fiesta', value: '🎉', icon: '🎉', description: '¡Celebra la mano ganada!', consumable: 0, price_ntx: 2, sort_order: 4, owned: true },
      { id: 16, item_type: 'emote', name: 'Cool', value: '😎', icon: '😎', description: 'Todo bajo control', consumable: 0, price_ntx: 2, sort_order: 7, owned: false },
      { id: 26, item_type: 'emote', name: 'Fuego', value: '🔥', icon: '🔥', description: '¡Estoy en racha!', consumable: 0, price_ntx: 3, sort_order: 17, owned: false },
    ],
    gifts: [
      { id: 50, item_type: 'gift', name: 'Cerveza', value: 'beer', icon: '🍺', description: '¡Brindemos por la victoria!', consumable: 1, price_ntx: 8, sort_order: 1, owned: true, qty: 3 },
      { id: 53, item_type: 'gift', name: 'Rosas', value: 'roses', icon: '🌹', description: 'Transmite amor sin fin', consumable: 1, price_ntx: 10, sort_order: 4, owned: false, qty: 0 },
    ],
    cardStyles: [
      { id: 1, item_type: 'card_style', name: 'Clásico', value: 'clasico', icon: '🃏', description: 'El estilo original, gratis para todos.', consumable: 0, price_ntx: 0, sort_order: 0, owned: true, equipped: true },
      { id: 2, item_type: 'card_style', name: 'Neón', value: 'neon', icon: '💠', description: 'Cartas oscuras con borde cian brillante.', consumable: 0, price_ntx: 5, sort_order: 1, owned: false, equipped: false },
      { id: 3, item_type: 'card_style', name: 'Vintage', value: 'vintage', icon: '🎩', description: 'Papel antiguo estilo salón del oeste.', consumable: 0, price_ntx: 8, sort_order: 2, owned: false, equipped: false },
      { id: 4, item_type: 'card_style', name: 'Esmeralda', value: 'esmeralda', icon: '🍀', description: 'Verde casino con brillo esmeralda.', consumable: 0, price_ntx: 12, sort_order: 3, owned: false, equipped: false },
      { id: 5, item_type: 'card_style', name: 'Real Púrpura', value: 'royal', icon: '👑', description: 'Estilo de la realeza, púrpura brillante.', consumable: 0, price_ntx: 20, sort_order: 4, owned: false, equipped: false },
      { id: 6, item_type: 'card_style', name: 'Dorado', value: 'dorado', icon: '🏆', description: 'Oro puro en cada mano que ganes.', consumable: 0, price_ntx: 30, sort_order: 5, owned: false, equipped: false },
    ],
    equippedCardStyle: 1,
  },
  '/api/shop/inventory': [
    { id: 13, item_type: 'emote', name: 'Fiesta', value: '🎉', icon: '🎉', price_ntx: 2, consumable: 0, qty: 1 },
    { id: 50, item_type: 'gift', name: 'Cerveza', value: 'beer', icon: '🍺', price_ntx: 8, consumable: 1, qty: 3 },
  ],
  '/api/support/tickets': {
    tickets: [
      { id: 3, tipo: 'bug', asunto: 'El bote se ve con decimales raros', estado: 'revision', prioridad: 'alta', created_at: ayer, updated_at: new Date().toISOString() },
      { id: 2, tipo: 'soporte', asunto: 'No llegó mi premio de la clasificatoria', estado: 'abierto', prioridad: 'normal', created_at: ayer, updated_at: ayer },
      { id: 1, tipo: 'sugerencia', asunto: 'Más estilos de cartas por favor', estado: 'resuelto', prioridad: 'baja', created_at: '2026-12-10 09:00', updated_at: '2026-12-11 09:00' },
    ],
    abiertos: { soporte: 1, bug: 1, sugerencia: 0 },
    max: 5,
  },
  '/api/support/admin/list': {
    tickets: [
      { id: 3, tipo: 'bug', asunto: 'El bote se ve con decimales raros', username: 'CORSARIO88', estado: 'revision', prioridad: 'alta', mensajes: 3, created_at: ayer, updated_at: new Date().toISOString() },
      { id: 2, tipo: 'soporte', asunto: 'No llegó mi premio de la clasificatoria', username: 'Neit', estado: 'abierto', prioridad: 'normal', mensajes: 1, created_at: ayer, updated_at: ayer },
      { id: 1, tipo: 'sugerencia', asunto: 'Más estilos de cartas por favor', username: 'MaríaP', estado: 'resuelto', prioridad: 'baja', mensajes: 4, created_at: '2026-12-10 09:00', updated_at: '2026-12-11 09:00' },
    ],
    resumen: [
      { tipo: 'soporte', abiertos: 1, total: 6 },
      { tipo: 'bug', abiertos: 1, total: 4 },
      { tipo: 'sugerencia', abiertos: 0, total: 3 },
    ],
    pendientes: 2,
  },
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
    {page === 'tienda' && <Tienda user={{ id: 1 }} fetchBalance={() => {}} onGoWallet={() => {}} onBack={() => {}} />}
    {page === 'soporte' && <Soporte user={{ id: 1, username: 'Neit' }} onBack={() => {}} />}
    {page === 'serverconfig' && <ServerConfigAuto />}
    {page === 'admin' && <AdminPanelAuto />}
    {page === 'adminsoporte' && <AdminPanelAuto />}
    {page === 'soporte-admin' && <AdminSoporte onBack={() => {}} />}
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
function AdminSoporteAuto() { return (<><TabAuto texto="Soporte" /><AdminPanel user={{ id: 1, rol: 'superadmin' }} onBack={() => {}} /></>); }
