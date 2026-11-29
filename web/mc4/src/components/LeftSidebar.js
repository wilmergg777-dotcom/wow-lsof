import React from 'react';

// Insignias de rango del servidor MC4 (texto estilizado en lugar de imágenes).
const RANGOS = [
  'RECLUTA',
  'SOLDADO',
  'SARGENTO',
  'TENIENTE',
  'COMANDO',
];

const LeftSidebar = () => {
  return (
    <div className="left-sidebar">
      {RANGOS.map((rango) => (
        <div key={rango} className="rank-chip" title={`Rango: ${rango}`}>
          {rango}
        </div>
      ))}
      <div className="rank-chip carrera">CARRERA</div>
    </div>
  );
};

export default LeftSidebar;
