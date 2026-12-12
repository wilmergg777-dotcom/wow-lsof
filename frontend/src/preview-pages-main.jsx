// 🔥 SOLO PREVIEW: montar Ranking, Guía, Perfil-hub y Minigames (sin App ni login).
import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import Ranking from './Ranking';
import Guia from './Guia';
import Profile from './Profile';
import Minigames from './Minigames';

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
  </React.StrictMode>
);

function MinigamesWrapper() {
  const [balance, setBalance] = useState(999.84);
  return <Minigames user={{ id: 1 }} balance={balance} setBalance={setBalance} onBack={() => {}} />;
}
