import React, { useState, useEffect } from 'react';
import axios from 'axios';
import MapRotation from './MapRotation';

// URL del backend de la web (cámbiala o define REACT_APP_API_URL al compilar)
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

// Datos de ejemplo del servidor MC4: se muestran cuando el backend no responde,
// para que la web siempre se vea completa.
const SESION_DE_EJEMPLO = {
  numPlayers: 12,
  maxPlayers: 12,
  ping: 24,
  tickrate: 60,
  settingsLabel: [
    ['Modo', 'Batalla por equipos'],
    ['Mapa', 'Venice'],
    ['Jugadores', '12'],
    ['Puntuación límite', '150'],
    ['Duración de partida', '10 min'],
  ],
  advancedLabel: [
    ['Anti-cheat', 'Activo'],
    ['Ping máximo', '150 ms'],
    ['Vehículos', 'No'],
    ['Armas del mapa', 'Sí'],
    ['Fuego aliado', 'No'],
  ],
  rulesLabel: [
    ['Regla 1', 'No hacer trampas ni usar cheats'],
    ['Regla 2', 'Respeto entre jugadores'],
    ['Regla 3', 'Prohibido abusar de fallos del juego'],
    ['Regla 4', 'Reporta abusos a los administradores'],
  ],
};

const MainScreen = () => {
  const styles = {
    mainScreen: {
      display: 'flex',
      flexDirection: 'column',
      margin: 'auto',
      padding: '1rem',
    },
    topButtonContainer: {
      display: 'flex',
      marginBottom: '1rem',
      alignItems: 'center',
    },
    migas: {
      border: 'none',
      background: 'transparent',
      padding: '0.5rem',
      cursor: 'pointer',
      color: '#9aa08d',
      fontFamily: 'inherit',
      fontWeight: 'normal',
      letterSpacing: '0.14em',
      margin: '0.5rem',
      fontSize: '0.95rem',
    },
    backButton: {
      backgroundColor: 'transparent',
      border: 'none',
      margin: '1rem',
      color: '#9aa08d',
      cursor: 'pointer',
    },
    scrollableContent: {
      flex: 1,
      overflowY: 'auto',
      maxHeight: '80vh',
    },
    serverInfo: {
      fontSize: '42px',
      fontWeight: 'bold',
      letterSpacing: '0.08em',
      color: '#e8a33d',
      borderBottom: '1px solid rgba(232, 163, 61, 0.35)',
      paddingBottom: '0.4rem',
      maxWidth: '900px',
    },
    serverName: {
      fontSize: '34px',
      fontWeight: 'bold',
      letterSpacing: '0.06em',
    },
    detalle: {
      color: '#9aa08d',
      letterSpacing: '0.14em',
      fontSize: '0.9rem',
    },
    descripcion: {
      color: '#c9c7bd',
      maxWidth: '760px',
      lineHeight: 1.45,
    },
    buttonContainer: {
      display: 'flex',
      margin: '1rem 0',
    },
    playerInfo: {
      display: 'flex',
      alignItems: 'center',
      margin: '1rem 0',
    },
    stat: {
      width: '160px',
      letterSpacing: '0.12em',
      color: '#e8e6df',
    },
    statValor: {
      color: '#ffc46b',
    },
    serverSettings: {
      display: 'flex',
      flexWrap: 'wrap',
      gap: '3rem',
      padding: '0.5rem',
      margin: '1rem 0',
    },
    columnaTitulo: {
      letterSpacing: '0.16em',
      color: '#e8a33d',
      fontWeight: 'bold',
      display: 'block',
      marginBottom: '0.5rem',
    },
    filaAjuste: {
      display: 'flex',
      justifyContent: 'space-between',
      gap: '1.2rem',
      backgroundColor: 'transparent',
      borderBottom: '1px solid rgba(232, 163, 61, 0.18)',
      color: '#e8e6df',
      width: '230px',
      padding: '0.45rem 0.2rem',
      fontSize: '0.9rem',
    },
    clave: { color: '#9aa08d', whiteSpace: 'nowrap' },
    valor: { color: '#e8e6df', fontWeight: 600 },
    avisoDemo: {
      marginTop: '0.8rem',
      padding: '0.5rem 0.9rem',
      maxWidth: '760px',
      fontSize: '0.85rem',
      color: '#ffc46b',
      border: '1px dashed rgba(232, 163, 61, 0.5)',
      backgroundColor: 'rgba(232, 163, 61, 0.06)',
      letterSpacing: '0.06em',
    },
  };

  const [sessionData, setSessionData] = useState(null);
  const [usandoEjemplo, setUsandoEjemplo] = useState(false);

  useEffect(() => {
    const cargar = async () => {
      try {
        // Si más adelante el servidor MC4 publica sesiones reales, aquí se
        // consultan por su identificador en lugar de "demo".
        const response = await axios.get(`${API_URL}/api/sessions/demo`);
        setSessionData(response.data);
      } catch (error) {
        // Sin backend disponible: se muestran los datos de ejemplo.
        setSessionData(SESION_DE_EJEMPLO);
        setUsandoEjemplo(true);
      }
    };
    cargar();
  }, []);

  if (!sessionData) {
    return <div>Cargando información del servidor...</div>;
  }

  return (
    <div className="main-screen" style={styles.mainScreen}>
      <div className="top-button-container" style={styles.topButtonContainer}>
        <button style={styles.backButton} title="Volver">
          <span style={{ color: '#e8a33d', fontWeight: 'bold' }}>{'‹'}</span>
        </button>
        <button style={styles.migas}>MULTIJUGADOR</button>
        <span style={styles.migas}>/</span>
        <button style={styles.migas}>BUSCADOR DE SERVIDORES</button>
        <span style={styles.migas}>/</span>
      </div>
      <span style={styles.serverInfo}>INFORMACIÓN DEL SERVIDOR</span>
      <div className="scrollable-content" style={styles.scrollableContent}>
        <span style={styles.serverName}>MC4 LATINO — SERVIDOR PRIVADO</span>
        <p style={styles.detalle}>
          BATALLA POR EQUIPOS — VENICE — PÚBLICO — 60 Hz
        </p>
        <p style={styles.descripcion}>
          Servidor privado de la comunidad para Modern Combat 4: Zero Hour,
          hospedado en VPS y conectado por red virtual. Anti-cheat activo.
          Lee las reglas antes de jugar y respeta al resto de jugadores.
        </p>
        <div className="button-container" style={styles.buttonContainer}>
          <button className="mc4-btn principal">UNIRSE</button>
          <button className="mc4-btn">ESPECTAR</button>
          <button className="mc4-btn">
            <span style={{ marginRight: '6px', color: '#ffc46b' }}>{'★'}</span>
            136
          </button>
        </div>
        <div style={styles.playerInfo}>
          <h2 style={styles.stat}>
            JUGADORES
            <br />
            {sessionData.numPlayers}/{sessionData.maxPlayers || 12}
          </h2>
          <h2 style={styles.stat}>
            PING
            <br />
            <span style={styles.statValor}>{sessionData.ping} ms</span>
          </h2>
          <h2 style={styles.stat}>
            TICKRATE
            <br />
            <span style={styles.statValor}>{sessionData.tickrate} Hz</span>
          </h2>
        </div>
        <div style={styles.serverSettings}>
          <div>
            <span style={styles.columnaTitulo}>AJUSTES</span>
            {sessionData.settingsLabel.map(([clave, valor], index) => (
              <div key={`a-${index}`} style={styles.filaAjuste}>
                <span style={styles.clave}>{clave}</span>
                <span style={styles.valor}>{valor}</span>
              </div>
            ))}
          </div>
          <div>
            <span style={styles.columnaTitulo}>AVANZADO</span>
            {sessionData.advancedLabel.map(([clave, valor], index) => (
              <div key={`b-${index}`} style={styles.filaAjuste}>
                <span style={styles.clave}>{clave}</span>
                <span style={styles.valor}>{valor}</span>
              </div>
            ))}
          </div>
          <div>
            <span style={styles.columnaTitulo}>REGLAS</span>
            {sessionData.rulesLabel.map(([clave, valor], index) => (
              <div key={`c-${index}`} style={styles.filaAjuste}>
                <span style={styles.clave}>{clave}</span>
                <span style={styles.valor}>{valor}</span>
              </div>
            ))}
          </div>
        </div>
        <MapRotation />
        {usandoEjemplo && (
          <div style={styles.avisoDemo}>
            Mostrando datos de ejemplo: inicia el backend de la web para ver
            los datos en vivo del servidor.
          </div>
        )}
      </div>
    </div>
  );
};

export default MainScreen;
