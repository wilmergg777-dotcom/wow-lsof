import React, { useState, useEffect } from 'react';
import { API_URL } from './config';

const ServerConfig = ({ onBack }) => {
  // Estado para controlar qué pestaña está activa
  const [activeTab, setActiveTab] = useState('discord');

  // --- ESTADOS DE DISCORD ---
  const [config, setConfig] = useState({
    discord_client_id: '',
    discord_client_secret: '',
    discord_redirect_uri: ''
  });
  const [loading, setLoading] = useState(false);
  const [mensaje, setMensaje] = useState('');

  // --- ESTADOS DE SMTP (CORREO) ---
  const [smtpConfig, setSmtpConfig] = useState({
    smtp_host: '',
    smtp_port: '587',
    smtp_user: '',
    smtp_pass: '',
    smtp_from_email: '',
    smtp_from_name: 'RoyalBET',
    smtp_secure: false
  });
  const [smtpLoading, setSmtpLoading] = useState(false);
  const [smtpMensaje, setSmtpMensaje] = useState('');
  const [testEmail, setTestEmail] = useState('');
  const [testLoading, setTestLoading] = useState(false);
  const [testMensaje, setTestMensaje] = useState('');

  // --- ESTADOS DE ANUNCIOS GLOBALES ---
  const [announcementData, setAnnouncementData] = useState({
    title: '',
    message: '',
    sendToWeb: true,
    sendToEmail: false
  });
  const [announcementLoading, setAnnouncementLoading] = useState(false);
  const [announcementMsg, setAnnouncementMsg] = useState('');

  // --- 🔥 13-dic: SECCIÓN "MÓDULO" — funciones activables del casino ---
  // (movidas desde Admin · Billetera; allí quedó solo el interruptor muerto
  // de inversiones/retiro, que es decorativo: siempre están activos)
  const [modulos, setModulos] = useState([]);
  const [modulosLoading, setModulosLoading] = useState(true);
  const [moduloMsg, setModuloMsg] = useState('');
  const [moduloBusy, setModuloBusy] = useState(null);

  const cargarModulos = async () => {
    setModulosLoading(true);
    try {
      const r = await fetch(`${API_URL}/api/modules`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      if (r.ok) setModulos(await r.json());
    } catch (e) {
      setModuloMsg('Error cargando módulos');
    } finally {
      setModulosLoading(false);
    }
  };

  const alternarModulo = async (m) => {
    const next = !m.enabled;
    setModulos(list => list.map(x => x.module_key === m.module_key ? { ...x, enabled: next ? 1 : 0 } : x));
    setModuloBusy(m.module_key);
    try {
      const r = await fetch(`${API_URL}/api/admin/modules`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ module_key: m.module_key, enabled: next }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setModuloMsg(d.message || `Módulo ${m.module_key} ${next ? 'activado' : 'desactivado'}`);
    } catch (e) {
      setModulos(list => list.map(x => x.module_key === m.module_key ? { ...x, enabled: m.enabled } : x));
      setModuloMsg(e.message);
    } finally {
      setModuloBusy(null);
      setTimeout(() => setModuloMsg(''), 3000);
    }
  };

  useEffect(() => { if (activeTab === 'modulo') cargarModulos(); }, [activeTab]);

  // --- 🏆 RONDA 16: CLASIFICATORIAS (crear torneo con premio NTX-20) ---
  const [torneo, setTorneo] = useState({ name: '', prize: '', start: '', end: '' });
  const [torneos, setTorneos] = useState([]);
  const [torneoLoading, setTorneoLoading] = useState(false);
  const [torneoMsg, setTorneoMsg] = useState(null);
  const [torneoBusy, setTorneoBusy] = useState(null);

  const cargarTorneos = async () => {
    setTorneoLoading(true);
    try {
      const r = await fetch(`${API_URL}/api/tournaments/admin/list`, { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
      const d = await r.json();
      if (r.ok) setTorneos(d.tournaments || []);
      else setTorneoMsg({ ok: false, text: d.error || 'Error cargando clasificatorias' });
    } catch (e) {
      setTorneoMsg({ ok: false, text: 'Error cargando clasificatorias' });
    } finally {
      setTorneoLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab !== 'clasificatoria') return;
    cargarTorneos();
    // valores por defecto del periodo: ahora ~ ahora + 1 día (formato datetime-local)
    const toLocal = (d) => {
      const p = (n) => String(n).padStart(2, '0');
      return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;
    };
    const ahora = new Date();
    const fin = new Date(Date.now() + 86400000);
    setTorneo(t => ({ ...t, start: t.start || toLocal(ahora), end: t.end || toLocal(fin) }));
  }, [activeTab]);

  const crearTorneo = async () => {
    setTorneoMsg(null);
    setTorneoBusy('create');
    try {
      const r = await fetch(`${API_URL}/api/tournaments/admin/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ name: torneo.name, prize_ntx: Number(torneo.prize), start_at: torneo.start, end_at: torneo.end }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error al crear');
      setTorneoMsg({ ok: true, text: d.message });
      setTorneo({ name: '', prize: '', start: torneo.start, end: torneo.end });
      cargarTorneos();
    } catch (e) {
      setTorneoMsg({ ok: false, text: e.message });
    } finally {
      setTorneoBusy(null);
    }
  };

  const accionTorneo = async (id, accion) => {
    setTorneoMsg(null);
    setTorneoBusy(`${accion}-${id}`);
    try {
      const r = await fetch(`${API_URL}/api/tournaments/admin/${accion}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${localStorage.getItem('token')}` },
        body: JSON.stringify({ id }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || 'Error');
      setTorneoMsg({ ok: true, text: d.message });
      cargarTorneos();
    } catch (e) {
      setTorneoMsg({ ok: false, text: e.message });
    } finally {
      setTorneoBusy(null);
    }
  };

  // Cargar configuración de Discord
  useEffect(() => {
    const fetchConfig = async () => {
      try {
        const token = localStorage.getItem('token');
        const res = await fetch(`${API_URL}/api/admin/server-config`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          if (data) setConfig(prev => ({ ...prev, ...data }));
        }
      } catch (error) {
        console.error("Error al cargar configuración de Discord");
      }
    };
    fetchConfig();
  }, []);

  // Cargar configuración SMTP
  useEffect(() => {
    const fetchSmtpConfig = async () => {
      try {
        const token = localStorage.getItem('token');
        const res = await fetch(`${API_URL}/api/admin/smtp-config`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          if (data) {
            setSmtpConfig({
              ...data,
              smtp_secure: data.smtp_secure === 1 || data.smtp_secure === true
            });
          }
        }
      } catch (error) {
        console.error("Error al cargar configuración SMTP");
      }
    };
    fetchSmtpConfig();
  }, []);

  // --- MANEJADORES DISCORD ---
  const handleChange = (e) => {
    setConfig({ ...config, [e.target.name]: e.target.value });
  };

  const handleSave = async () => {
    setLoading(true);
    setMensaje('');
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/admin/server-config`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify(config)
      });
      if (res.ok) {
        setMensaje('✅ Configuración guardada correctamente');
      } else {
        const errorData = await res.json();
        setMensaje(`❌ Error: ${errorData.error || 'No se pudo guardar'}`);
      }
    } catch (error) {
      setMensaje('❌ Error de conexión con el servidor');
    }
    setLoading(false);
  };

  // --- MANEJADORES SMTP ---
  const handleSmtpChange = (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    setSmtpConfig({ ...smtpConfig, [e.target.name]: value });
  };

  const handleSaveSmtp = async () => {
    setSmtpLoading(true);
    setSmtpMensaje('');
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/admin/smtp-config`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify(smtpConfig)
      });
      if (res.ok) {
        setSmtpMensaje('✅ Configuración SMTP guardada correctamente');
      } else {
        const errorData = await res.json();
        setSmtpMensaje(`❌ Error: ${errorData.error || 'No se pudo guardar'}`);
      }
    } catch (error) {
      setSmtpMensaje('❌ Error de conexión con el servidor');
    }
    setSmtpLoading(false);
  };

  const handleTestSmtp = async () => {
    if (!testEmail) {
      setTestMensaje('❌ Debes ingresar un correo de destino');
      return;
    }
    setTestLoading(true);
    setTestMensaje('');
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/admin/smtp-test`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({ test_email: testEmail })
      });
      const data = await res.json();
      if (res.ok) {
        setTestMensaje('✅ Correo de prueba enviado. Revisa tu bandeja.');
      } else {
        setTestMensaje(`❌ Error: ${data.error || 'No se pudo enviar'}`);
      }
    } catch (error) {
      setTestMensaje('❌ Error de conexión al enviar prueba');
    }
    setTestLoading(false);
  };

  // --- MANEJADOR ANUNCIOS GLOBALES ---
  const handleSendAnnouncement = async () => {
    if (!announcementData.title.trim() || !announcementData.message.trim()) {
      setAnnouncementMsg('❌ El título y el mensaje son obligatorios');
      return;
    }
    if (!announcementData.sendToWeb && !announcementData.sendToEmail) {
      setAnnouncementMsg('❌ Debes seleccionar al menos un método de envío (Web o Correo)');
      return;
    }

    setAnnouncementLoading(true);
    setAnnouncementMsg('');
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/admin/announcements`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify(announcementData)
      });
      const data = await res.json();
      if (res.ok) {
        setAnnouncementMsg('✅ Anuncio enviado a todos los usuarios correctamente.');
        setAnnouncementData({ title: '', message: '', sendToWeb: true, sendToEmail: false });
      } else {
        setAnnouncementMsg(`❌ Error: ${data.error || 'No se pudo enviar el anuncio'}`);
      }
    } catch (error) {
      setAnnouncementMsg('❌ Error de conexión con el servidor');
    }
    setAnnouncementLoading(false);
  };

  // 🔥 R13: ACREDITAR SALDO NTX-20 MANUAL — buscar jugador por ID y acreditarle
  const [creditId, setCreditId] = useState('');
  const [creditInfo, setCreditInfo] = useState(null);
  const [creditAmount, setCreditAmount] = useState('');
  const [creditMsg, setCreditMsg] = useState('');
  const [creditLoading, setCreditLoading] = useState(false);

  const buscarJugador = async () => {
    setCreditMsg('');
    if (!creditId || isNaN(Number(creditId)) || Number(creditId) < 1) { setCreditMsg('⚠️ Escribe un ID numérico válido.'); return; }
    setCreditLoading(true);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/admin/users/${Number(creditId)}`, { headers: { Authorization: `Bearer ${token}` } });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'No se pudo buscar el jugador');
      setCreditInfo(data.user);
    } catch (err) {
      setCreditInfo(null);
      setCreditMsg(`❌ ${err.message}`);
    } finally {
      setCreditLoading(false);
    }
  };

  const acreditarSaldo = async () => {
    setCreditMsg('');
    const amt = Number(creditAmount);
    if (!creditInfo) { setCreditMsg('⚠️ Busca primero al jugador por su ID.'); return; }
    if (!amt || amt <= 0 || !Number.isInteger(amt)) { setCreditMsg('⚠️ Escribe una cantidad entera de NTX-20 válida.'); return; }
    setCreditLoading(true);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_URL}/api/admin/users/${creditInfo.id}/credit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ amount: amt })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'No se pudo acreditar el saldo');
      setCreditInfo(prev => ({ ...prev, balance_ntx: data.new_balance }));
      setCreditAmount('');
      setCreditMsg(`✅ ${data.message}. Nuevo saldo: ${data.new_balance} NTX-20.`);
    } catch (err) {
      setCreditMsg(`❌ ${err.message}`);
    } finally {
      setCreditLoading(false);
    }
  };

  // --- ESTILOS REUTILIZABLES ---
  const inputStyle = {
    width: '100%', padding: '12px', background: '#121212', border: '1px solid #333', borderRadius: '8px', color: 'white', fontSize: '14px'
  };
  
  const labelStyle = {
    color: '#ccc', fontSize: '12px', marginBottom: '5px', display: 'block', fontWeight: 'bold'
  };

  const btnStyle = {
    padding: '12px 24px', background: '#00e676', color: 'black', border: 'none', borderRadius: '8px', fontWeight: 'bold', fontSize: '15px', cursor: 'pointer'
  };

  return (
    <main className="main-area" style={{ backgroundColor: '#0a0a0a', minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      
      {/* HEADER */}
      <div style={{ display: 'flex', alignItems: 'center', padding: '20px', borderBottom: '1px solid #222' }}>
        <button onClick={onBack} style={{ background: 'none', border: 'none', color: 'white', fontSize: '24px', marginRight: '15px', cursor: 'pointer' }}>←</button>
        <h2 style={{ margin: 0, fontSize: '20px', color: 'white' }}>Configuración del Sistema</h2>
      </div>

      {/* CONTENEDOR PRINCIPAL */}
      <div style={{ display: 'flex', flexDirection: 'column', flex: 1, padding: '20px' }}>
        
        {/* 🔥 PESTAÑAS HORIZONTALES 🔥 */}
        <div style={{ display: 'flex', gap: '5px', borderBottom: '1px solid #2d3748', marginBottom: '1.5rem', overflowX: 'auto' }}>
          {[
            { id: 'discord', label: '🤖 Discord (OAuth2)' },
            { id: 'modulo', label: '🧩 Módulo' },
            { id: 'clasificatoria', label: '🏆 Clasificatoria' },
            { id: 'email', label: '📧 Servidor de Correos' },
            { id: 'announcements', label: '📢 Anuncios Globales' },
            { id: 'saldo', label: '💰 Acreditar Saldo' },
            { id: 'payments', label: '💳 Pasarelas de Pago' },
            { id: 'api', label: '🔑 API Keys' }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              style={{
                padding: '12px 20px',
                background: 'transparent',
                border: 'none',
                borderBottom: activeTab === tab.id ? '3px solid #00e676' : '3px solid transparent',
                color: activeTab === tab.id ? '#00e676' : '#a0aec0',
                fontWeight: 'bold',
                cursor: 'pointer',
                fontSize: '0.95rem',
                transition: '0.2s',
                whiteSpace: 'nowrap'
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* ÁREA DE CONTENIDO DINÁMICO */}
        <div style={{ backgroundColor: '#1a1a1a', borderRadius: '12px', padding: '25px', minWidth: '300px' }}>
          
          {/* --- MÓDULO: DISCORD --- */}
          {/* --- 🏆 CLASIFICATORIAS (Ronda 16, estilo ClubGG) --- */}
          {activeTab === 'clasificatoria' && (
            <div style={{ animation: 'fadeIn 0.3s' }}>
              <h3 style={{ color: '#e2b04a', marginTop: 0 }}>🏆 Crear una tabla de clasificación</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px', marginBottom: '18px', lineHeight: '1.5' }}>
                Los puntos son los NTX-20 <b>netos</b> ganados por cada jugador en las mesas de poker durante el periodo.
                Al terminar el tiempo, el premio se acredita <b>automáticamente</b> al 1er puesto y recibe una notificación.
              </p>

              {torneoMsg && (
                <p style={{ color: torneoMsg.ok ? '#00e676' : '#ef4444', fontSize: '14px', marginBottom: '12px' }}>{torneoMsg.text}</p>
              )}

              <div style={{ maxWidth: '560px' }}>
                <label style={{ color: '#a0aec0', fontSize: '13px', display: 'block', marginBottom: '6px' }}>Título</label>
                <input
                  type="text" value={torneo.name} maxLength={120}
                  onChange={e => setTorneo({ ...torneo, name: e.target.value })}
                  placeholder="Ej: Gran Clasificatoria de la Semana"
                  style={inputStyle}
                />

                <label style={{ color: '#a0aec0', fontSize: '13px', display: 'block', margin: '14px 0 6px' }}>
                  Periodo en la tabla de clasificación
                </label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                  <input type="datetime-local" value={torneo.start} onChange={e => setTorneo({ ...torneo, start: e.target.value })} style={inputStyle} />
                  <span style={{ color: '#a0aec0' }}>~</span>
                  <input type="datetime-local" value={torneo.end} onChange={e => setTorneo({ ...torneo, end: e.target.value })} style={inputStyle} />
                </div>

                <label style={{ color: '#a0aec0', fontSize: '13px', display: 'block', margin: '14px 0 6px' }}>
                  Recompensa — puesto 1
                </label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ color: '#a0aec0', fontSize: '13px' }}>🥇 1º</span>
                  <input
                    type="number" min="1" step="0.01" value={torneo.prize}
                    onChange={e => setTorneo({ ...torneo, prize: e.target.value })}
                    placeholder="Premio en NTX-20 (ej: 500)"
                    style={inputStyle}
                  />
                  <span style={{ color: '#e2b04a', fontWeight: 800, fontSize: '13px', whiteSpace: 'nowrap' }}>NTX-20</span>
                </div>

                <button
                  onClick={crearTorneo}
                  disabled={torneoBusy === 'create' || !torneo.name || !torneo.prize || !torneo.start || !torneo.end}
                  style={{ ...btnStyle, background: '#00b86b', color: '#04140c', marginTop: '18px', padding: '12px 34px', fontSize: '15px', fontWeight: 800, cursor: torneoBusy === 'create' ? 'wait' : 'pointer' }}
                >
                  {torneoBusy === 'create' ? 'Creando...' : 'Crear'}
                </button>
              </div>

              {/* LISTA DE CLASIFICATORIAS */}
              <h3 style={{ color: '#e2b04a', marginTop: '26px' }}>Clasificatorias creadas</h3>
              {torneoLoading ? (
                <p style={{ color: '#666' }}>Cargando...</p>
              ) : (
                <>
                  {torneos.map(t => {
                    const activo = t.status === 'active';
                    return (
                      <div key={t.id} style={{ background: '#121212', border: '1px solid #2d3748', borderRadius: '10px', padding: '12px 14px', marginBottom: '8px', maxWidth: '560px' }}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
                          <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.92rem' }}>#{t.id} · {t.name}</div>
                          <span style={{ fontSize: '10.5px', fontWeight: 800, padding: '3px 9px', borderRadius: '14px', background: activo ? '#00b86b' : (t.status === 'cancelled' ? '#e53e3e' : '#3a3a3d'), color: activo ? '#04140c' : '#fff', whiteSpace: 'nowrap' }}>
                            {activo ? 'ACTIVA' : (t.status === 'cancelled' ? 'CANCELADA' : 'FINALIZADA')}
                          </span>
                        </div>
                        <div style={{ color: '#718096', fontSize: '0.74rem', marginTop: '4px', lineHeight: 1.5 }}>
                          🗓 {new Date(t.start_at).toLocaleString()} ~ {new Date(t.end_at).toLocaleString()} · 👥 {t.players} jugadores · Líder: {t.top_points != null ? `${Number(t.top_points).toLocaleString('en-US')} pts` : '—'}
                        </div>
                        <div style={{ color: '#e2b04a', fontSize: '0.78rem', marginTop: '3px', fontWeight: 700 }}>
                          Premio: {Number(t.prize_ntx).toLocaleString('en-US')} NTX-20 {t.awarded_username ? `→ entregado a ${t.awarded_username}` : ''}
                        </div>
                        {activo && (
                          <div style={{ display: 'flex', gap: '8px', marginTop: '9px' }}>
                            <button onClick={() => accionTorneo(t.id, 'finish')} disabled={torneoBusy === `finish-${t.id}`} style={{ ...btnStyle, background: '#2b6cb0', color: '#fff', fontSize: '12px', padding: '7px 12px', cursor: 'pointer' }}>
                              🏁 Terminar ahora (entrega premio)
                            </button>
                            <button onClick={() => accionTorneo(t.id, 'cancel')} disabled={torneoBusy === `cancel-${t.id}`} style={{ ...btnStyle, background: '#e53e3e', color: '#fff', fontSize: '12px', padding: '7px 12px', cursor: 'pointer' }}>
                              ✖ Cancelar
                            </button>
                          </div>
                        )}
                      </div>
                    );
                  })}
                  {!torneos.length && <p style={{ color: '#666', fontSize: '0.85rem' }}>Todavía no has creado clasificatorias.</p>}
                </>
              )}
            </div>
          )}

          {/* --- 🔥 SECCIÓN MÓDULO (13-dic): funciones del casino on/off --- */}
          {activeTab === 'modulo' && (
            <div style={{ animation: 'fadeIn 0.3s' }}>
              <h3 style={{ color: '#e2b04a', marginTop: 0 }}>🧩 Módulo — funciones del casino</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px', marginBottom: '6px', lineHeight: '1.5' }}>
                Desactivado = la página y sus entradas de navegación desaparecen para <b>todos</b> (usuarios y admin). Los cambios son instantáneos.
              </p>
              <p style={{ color: '#718096', fontSize: '12.5px', marginBottom: '18px' }}>
                🔒 Inversiones y retiro NO están aquí: son fijos y están siempre activos (en Admin · Billetera quedó su interruptor decorativo).
              </p>

              {moduloMsg && <p style={{ color: moduloMsg.includes('Error') || moduloMsg.includes('error') ? '#ef4444' : '#00e676', fontSize: '14px', marginBottom: '10px' }}>{moduloMsg}</p>}

              {modulosLoading ? (
                <p style={{ color: '#666' }}>Cargando módulos...</p>
              ) : (
                <>
                  {modulos
                    .filter(m => !/inversion|retiro/i.test(m.module_key))
                    .map(m => (
                      <div key={m.module_key} style={{ background: '#121212', border: '1px solid #2d3748', borderRadius: '10px', padding: '12px 14px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', marginBottom: '8px', maxWidth: '560px' }}>
                        <div>
                          <div style={{ color: '#fff', fontWeight: 'bold', fontSize: '0.92rem' }}>{m.label}</div>
                          <div style={{ color: '#718096', fontSize: '0.72rem' }}>{m.module_key} · {m.enabled ? 'ACTIVO' : 'DESACTIVADO'}</div>
                        </div>
                        <div onClick={() => moduloBusy === null && alternarModulo(m)} style={{ width: '52px', height: '28px', borderRadius: '14px', background: m.enabled ? '#00b86b' : '#3a3a3d', position: 'relative', cursor: moduloBusy ? 'wait' : 'pointer', transition: 'background 0.2s', flexShrink: 0 }}>
                          <div style={{ position: 'absolute', top: '3px', left: m.enabled ? '27px' : '3px', width: '22px', height: '22px', borderRadius: '50%', background: '#fff', transition: 'left 0.2s' }} />
                        </div>
                      </div>
                    ))}
                  {!modulos.filter(m => !/inversion|retiro/i.test(m.module_key)).length && (
                    <p style={{ color: '#666', fontSize: '0.85rem' }}>Sin módulos cargados en la base de datos.</p>
                  )}
                </>
              )}
            </div>
          )}

          {activeTab === 'discord' && (
            <div style={{ animation: 'fadeIn 0.3s' }}>
              <h3 style={{ color: '#00e676', marginTop: 0 }}>🤖 Integración con Discord</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px', marginBottom: '25px', lineHeight: '1.5' }}>
                Estas credenciales permiten que cualquier usuario inicie sesión en RoyalBET usando su cuenta de Discord de forma global.
              </p>

              <div style={{ marginBottom: '15px' }}>
                <label style={labelStyle}>Discord Client ID</label>
                <input type="text" name="discord_client_id" value={config.discord_client_id || ''} onChange={handleChange} placeholder="Ej: 123456789012345678" style={inputStyle} />
              </div>

              <div style={{ marginBottom: '15px' }}>
                <label style={labelStyle}>Discord Client Secret</label>
                <input type="password" name="discord_client_secret" value={config.discord_client_secret || ''} onChange={handleChange} placeholder={config.secret_configured ? 'Configurado — dejar vacío para mantener' : '••••••••••••••••••••••••••••'} style={inputStyle} />
                {config.secret_configured && <p style={{ color: '#718096', fontSize: '0.75rem', margin: '4px 0 0 0' }}>El secreto no se muestra por seguridad. Déjalo vacío para conservar el actual.</p>}
              </div>

              <div style={{ marginBottom: '25px' }}>
                <label style={labelStyle}>Redirect URI (URL de redirección)</label>
                <input type="text" name="discord_redirect_uri" value={config.discord_redirect_uri || ''} onChange={handleChange} placeholder="http://localhost:3000/api/auth/discord/callback" style={inputStyle} />
              </div>

              {mensaje && <p style={{ color: mensaje.includes('✅') ? '#00e676' : '#ef4444', fontSize: '14px', marginBottom: '15px' }}>{mensaje}</p>}

              <button onClick={handleSave} disabled={loading} style={{ ...btnStyle, width: '100%', maxWidth: '300px', cursor: loading ? 'not-allowed' : 'pointer' }}>
                {loading ? 'Guardando...' : 'Guardar Discord'}
              </button>
            </div>
          )}

          {/* --- MÓDULO: CORREOS (SMTP) --- */}
          {activeTab === 'email' && (
            <div style={{ animation: 'fadeIn 0.3s' }}>
              <h3 style={{ color: '#3498db', marginTop: 0 }}>📧 Servidor de Correos (SMTP)</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px', marginBottom: '25px' }}>
                Configura aquí el servidor de correos para enviar códigos de verificación, recuperación de contraseñas y notificaciones.
              </p>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '15px' }}>
                <div>
                  <label style={labelStyle}>Host SMTP (Servidor)</label>
                  <input type="text" name="smtp_host" value={smtpConfig.smtp_host || ''} onChange={handleSmtpChange} placeholder="Ej: smtp.gmail.com" style={inputStyle} />
                </div>
                <div>
                  <label style={labelStyle}>Puerto SMTP</label>
                  <input type="number" name="smtp_port" value={smtpConfig.smtp_port || ''} onChange={handleSmtpChange} placeholder="587" style={inputStyle} />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '15px' }}>
                <div>
                  <label style={labelStyle}>Usuario SMTP (Correo)</label>
                  <input type="text" name="smtp_user" value={smtpConfig.smtp_user || ''} onChange={handleSmtpChange} placeholder="tucorreo@gmail.com" style={inputStyle} />
                </div>
                <div>
                  <label style={labelStyle}>Contraseña SMTP</label>
                  <input type="password" name="smtp_pass" value={smtpConfig.smtp_pass || ''} onChange={handleSmtpChange} placeholder={smtpConfig.pass_configured ? 'Configurado — dejar vacío para mantener' : '••••••••••••'} style={inputStyle} />
                  {smtpConfig.pass_configured && <p style={{ color: '#718096', fontSize: '0.75rem', margin: '4px 0 0 0' }}>La contraseña no se muestra por seguridad. Déjala vacía para conservarla.</p>}
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', marginBottom: '15px' }}>
                <div>
                  <label style={labelStyle}>Correo Remitente (From Email)</label>
                  <input type="text" name="smtp_from_email" value={smtpConfig.smtp_from_email || ''} onChange={handleSmtpChange} placeholder="noreply@royalbet.com" style={inputStyle} />
                </div>
                <div>
                  <label style={labelStyle}>Nombre Remitente (From Name)</label>
                  <input type="text" name="smtp_from_name" value={smtpConfig.smtp_from_name || ''} onChange={handleSmtpChange} placeholder="RoyalBET" style={inputStyle} />
                </div>
              </div>

              <div style={{ marginBottom: '25px', display: 'flex', alignItems: 'center', gap: '10px' }}>
                <input type="checkbox" name="smtp_secure" checked={smtpConfig.smtp_secure || false} onChange={handleSmtpChange} style={{ width: '20px', height: '20px', cursor: 'pointer' }} />
                <label style={{ color: '#ccc', fontSize: '14px', cursor: 'pointer' }}>Usar conexión segura (SSL/TLS)</label>
              </div>

              {smtpMensaje && <p style={{ color: smtpMensaje.includes('✅') ? '#00e676' : '#ef4444', fontSize: '14px', marginBottom: '15px' }}>{smtpMensaje}</p>}

              <button onClick={handleSaveSmtp} disabled={smtpLoading} style={{ ...btnStyle, width: '100%', maxWidth: '300px', marginBottom: '30px', cursor: smtpLoading ? 'not-allowed' : 'pointer' }}>
                {smtpLoading ? 'Guardando...' : 'Guardar Configuración SMTP'}
              </button>

              <hr style={{ borderColor: '#333', marginBottom: '30px' }} />

              <h4 style={{ color: '#fff', marginTop: 0, marginBottom: '15px' }}>Probar Envío de Correo</h4>
              <p style={{ color: '#a0aec0', fontSize: '13px', marginBottom: '15px' }}>Guarda la configuración primero, luego envía un correo de prueba.</p>
              
              <div style={{ display: 'flex', gap: '10px', maxWidth: '500px' }}>
                <input type="email" value={testEmail} onChange={(e) => setTestEmail(e.target.value)} placeholder="Tu correo de prueba" style={inputStyle} />
                <button onClick={handleTestSmtp} disabled={testLoading} style={{ ...btnStyle, background: '#3498db', color: '#fff', whiteSpace: 'nowrap', cursor: testLoading ? 'not-allowed' : 'pointer' }}>
                  {testLoading ? 'Enviando...' : 'Enviar Prueba'}
                </button>
              </div>
              {testMensaje && <p style={{ color: testMensaje.includes('✅') ? '#00e676' : '#ef4444', fontSize: '14px', marginTop: '15px' }}>{testMensaje}</p>}
            </div>
          )}

          {/* --- MÓDULO: ANUNCIOS GLOBALES --- */}
          {activeTab === 'announcements' && (
            <div style={{ animation: 'fadeIn 0.3s' }}>
              <h3 style={{ color: '#f39c12', marginTop: 0 }}>📢 Enviar Anuncio Global</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px', marginBottom: '25px', lineHeight: '1.5' }}>
                Envía un mensaje a todos los usuarios registrados. Puedes elegir que les llegue a su buzón en la web, por correo electrónico, o ambos.
              </p>

              <div style={{ marginBottom: '15px' }}>
                <label style={labelStyle}>Título del Anuncio</label>
                <input 
                  type="text" 
                  value={announcementData.title} 
                  onChange={e => setAnnouncementData({...announcementData, title: e.target.value})} 
                  placeholder="Ej: Mantenimiento programado" 
                  style={inputStyle} 
                />
              </div>

              <div style={{ marginBottom: '15px' }}>
                <label style={labelStyle}>Mensaje del Anuncio — sin límite de caracteres, llega al Buzón de Mensajes de TODOS los usuarios</label>
                <textarea 
                  value={announcementData.message} 
                  onChange={e => setAnnouncementData({...announcementData, message: e.target.value})} 
                  placeholder="Escribe aquí el contenido del anuncio..." 
                  rows="5" 
                  style={{...inputStyle, resize: 'vertical'}} 
                />
              </div>

              <div style={{ marginBottom: '25px', display: 'flex', gap: '20px', flexWrap: 'wrap' }}>
                <label style={{ color: '#ccc', fontSize: '14px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <input 
                    type="checkbox" 
                    checked={announcementData.sendToWeb} 
                    onChange={e => setAnnouncementData({...announcementData, sendToWeb: e.target.checked})} 
                    style={{ width: '18px', height: '18px', cursor: 'pointer' }} 
                  />
                  Enviar al Buzón Web
                </label>
                <label style={{ color: '#ccc', fontSize: '14px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <input 
                    type="checkbox" 
                    checked={announcementData.sendToEmail} 
                    onChange={e => setAnnouncementData({...announcementData, sendToEmail: e.target.checked})} 
                    style={{ width: '18px', height: '18px', cursor: 'pointer' }} 
                  />
                  Enviar por Correo Electrónico
                </label>
              </div>

              {announcementMsg && <p style={{ color: announcementMsg.includes('✅') ? '#00e676' : '#ef4444', fontSize: '14px', marginBottom: '15px' }}>{announcementMsg}</p>}

              <button onClick={handleSendAnnouncement} disabled={announcementLoading} style={{ ...btnStyle, background: '#f39c12', width: '100%', maxWidth: '300px', cursor: announcementLoading ? 'not-allowed' : 'pointer' }}>
                {announcementLoading ? 'Enviando...' : 'Enviar Anuncio a Todos'}
              </button>
            </div>
          )}

          {/* --- MÓDULO: ACREDITAR SALDO (R13) --- */}
          {activeTab === 'saldo' && (
            <div style={{ animation: 'fadeIn 0.3s' }}>
              <h3 style={{ color: '#e2b04a', marginTop: 0 }}>💰 Acreditar Saldo NTX-20</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px', marginBottom: '25px', lineHeight: '1.5' }}>
                Busca al jugador por su ID numérico y acredítale la cantidad de NTX-20 que quieras. El jugador recibe una notificación en su buzón al instante.
              </p>

              <div style={{ display: 'flex', gap: '10px', maxWidth: '500px', marginBottom: '15px' }}>
                <input
                  type="number"
                  min="1"
                  value={creditId}
                  onChange={e => { setCreditId(e.target.value); setCreditInfo(null); setCreditMsg(''); }}
                  placeholder="ID del jugador (ej: 7)"
                  style={inputStyle}
                />
                <button onClick={buscarJugador} disabled={creditLoading} style={{ ...btnStyle, background: '#3498db', color: '#fff', whiteSpace: 'nowrap', cursor: creditLoading ? 'not-allowed' : 'pointer' }}>
                  {creditLoading ? 'Buscando...' : '🔍 Buscar'}
                </button>
              </div>

              {creditInfo && (
                <div style={{ background: '#121212', border: '1px solid #2d3748', borderRadius: '8px', padding: '15px', maxWidth: '500px', marginBottom: '15px' }}>
                  <p style={{ margin: '0 0 4px 0', color: '#fff', fontWeight: 'bold' }}>
                    👤 {creditInfo.username} <span style={{ color: '#718096', fontWeight: 'normal' }}>(ID {creditInfo.id})</span>
                  </p>
                  <p style={{ margin: 0, color: '#00e676', fontSize: '14px' }}>
                    Saldo actual: <b>{Number(creditInfo.balance_ntx || 0).toFixed(2)} NTX-20</b>
                  </p>

                  <div style={{ display: 'flex', gap: '10px', marginTop: '15px' }}>
                    <input
                      type="number"
                      min="1"
                      value={creditAmount}
                      onChange={e => setCreditAmount(e.target.value)}
                      placeholder="Cantidad de NTX-20 (ej: 500)"
                      style={inputStyle}
                    />
                    <button onClick={acreditarSaldo} disabled={creditLoading} style={{ ...btnStyle, whiteSpace: 'nowrap', cursor: creditLoading ? 'not-allowed' : 'pointer' }}>
                      {creditLoading ? 'Acreditando...' : 'Acreditar'}
                    </button>
                  </div>
                </div>
              )}

              {creditMsg && <p style={{ color: creditMsg.includes('✅') ? '#00e676' : (creditMsg.includes('⚠️') ? '#f39c12' : '#ef4444'), fontSize: '14px' }}>{creditMsg}</p>}
            </div>
          )}

          {/* --- MÓDULO: PAGOS (Placeholder) --- */}
          {activeTab === 'payments' && (
            <div>
              <h3 style={{ color: '#e2b04a', marginTop: 0 }}>💳 Pasarelas de Pago</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px' }}>Aquí podrás configurar las integraciones con Stripe, PayPal, criptomonedas, etc.</p>
              <div style={{ marginTop: '20px', padding: '20px', border: '1px dashed #444', borderRadius: '8px', textAlign: 'center', color: '#666' }}>
                🚧 En construcción...
              </div>
            </div>
          )}

          {/* --- MÓDULO: API (Placeholder) --- */}
          {activeTab === 'api' && (
            <div>
              <h3 style={{ color: '#e74c3c', marginTop: 0 }}>🔑 API Keys de Seguridad</h3>
              <p style={{ color: '#a0aec0', fontSize: '14px' }}>Genera y gestiona las claves de acceso para servicios externos.</p>
              <div style={{ marginTop: '20px', padding: '20px', border: '1px dashed #444', borderRadius: '8px', textAlign: 'center', color: '#666' }}>
                🚧 En construcción...
              </div>
            </div>
          )}

        </div>
      </div>
    </main>
  );
};

export default ServerConfig;