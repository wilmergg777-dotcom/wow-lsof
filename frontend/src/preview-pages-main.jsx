// 🔥 SOLO PREVIEW: montar Ranking y Guía (sin App ni login).
import React from 'react';
import { createRoot } from 'react-dom/client';
import Ranking from './Ranking';
import Guia from './Guia';

const page = new URLSearchParams(window.location.search).get('page') || 'ranking';

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    {page === 'ranking' ? <Ranking onBack={() => {}} /> : <Guia onBack={() => {}} />}
  </React.StrictMode>
);
