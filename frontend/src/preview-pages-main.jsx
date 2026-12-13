// 🔥 SOLO PREVIEW: montar Ranking, Guía, Perfil-hub, Minigames, ServerConfig y Admin (sin App ni login).
import React from 'react';
import { createRoot } from 'react-dom/client';
import Ranking from './Ranking';
import Guia from './Guia';
import Profile from './Profile';
import Minigames from './Minigames';
import ServerConfig from './ServerConfig';
import AdminPanel from './AdminPanel';

const page = new URLSearchParams(window.location.search).get('page') || 'ranking';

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
    {page === 'serverconfig' && <ServerConfigAuto />}
    {page === 'admin' && <AdminPanelWrapper />}
  </React.StrictMode>
);

function MinigamesWrapper() {
  // eslint-disable-next-line no-unused-vars
  const [balance, setBalance] = React.useState(999.84);
  return <Minigames user={{ id: 1 }} balance={balance} setBalance={setBalance} onBack={() => {}} />;
}

// ServerConfig no acepta pestaña inicial: tras montar, clic automático en 🧩 Módulo
function ServerConfigAuto() {
  React.useEffect(() => {
    const t = setTimeout(() => {
      const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Módulo'));
      if (b) b.click();
    }, 400);
    return () => clearTimeout(t);
  }, []);
  return <ServerConfig onBack={() => {}} />;
}

function AdminPanelAuto() {
  React.useEffect(() => {
    const t = setTimeout(() => {
      const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes('Inversiones'));
      if (b) b.click();
    }, 400);
    return () => clearTimeout(t);
  }, []);
  return <AdminPanel user={{ id: 1, rol: 'superadmin' }} onBack={() => {}} />;
}

function AdminPanelWrapper() { return <AdminPanelAuto />; }
