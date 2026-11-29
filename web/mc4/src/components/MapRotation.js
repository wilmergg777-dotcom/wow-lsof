import React from 'react';
import '../styles/MapRotation.css';

// Rotación de mapas del servidor MC4 (nombres reales de los mapas base
// de Modern Combat 4: Zero Hour). Los fondos son mosaicos CSS militares;
// más adelante se pueden sustituir por capturas propias de cada mapa.
const MAPAS = [
  ['Venice', 'BATALLA POR EQUIPOS'],
  ['Bulldog', 'CONTROL DE ZONA'],
  ['Scramble', 'BATALLA'],
  ['Que Creek', 'BATALLA POR EQUIPOS'],
  ['Sanctuary', 'CONTROL DE ZONA'],
  ['Death Valley', 'ESCUADRÓN DE BOMBAS'],
  ['Mob Hotel', 'BATALLA POR EQUIPOS'],
  ['Black Cobra', 'BATALLA'],
  ['Shrapnel', 'CONTROL DE ZONA'],
  ['Chasm', 'BATALLA POR EQUIPOS'],
  ['Venice', 'BATALLA'],
  ['Bulldog', 'ESCUADRÓN DE BOMBAS'],
];

const MapRotation = () => {
  return (
    <div>
      <span className="rotacion-mapas">ROTACIÓN DE MAPAS</span>
      <div className="image-grid">
        {MAPAS.map(([nombre, modo], index) => (
          <div key={`${nombre}-${index}`} className="image-card">
            <div className="mapa-fondo" />
            <div className="image-text">
              <span className="modo">{modo}</span>
              <br />
              <span className="nombre">{nombre}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default MapRotation;
