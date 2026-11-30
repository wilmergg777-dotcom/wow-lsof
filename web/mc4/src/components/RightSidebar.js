import React, { useState } from 'react';
import '../styles/RightSidebar.css';
import online from "../assets/online.png";
import offline from "../assets/offline.png";

const RightSidebar = () => {
  const [isExpanded, setIsExpanded] = useState(false);

  const handleMouseEnter = () => setIsExpanded(true);
  const handleMouseLeave = () => setIsExpanded(false);

  return (
    <div
      className={`right-sidebar ${isExpanded ? 'expanded' : ''}`}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
    >
      <div className="estado">
        <img src={online} alt="En línea" />
        <span>JUGADORES EN LÍNEA</span>
      </div>
      <div className="estado">
        <img src={offline} alt="Desconectado" />
        <span>JUGADORES DESCONECTADOS</span>
      </div>
    </div>
  );
};

export default RightSidebar;
