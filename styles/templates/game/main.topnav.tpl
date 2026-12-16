<style>
/* ============================================
   ASTROIO - TOP BAR DE RECURSOS (v2.6 PC COMPACTO)
   ============================================ */
/* === Ocultar panel usuario y alertas en escritorio === */
        #astroio-mobile-profile,
        #astroio-mobile-alerts {
                display: none;
        }
/* ====================== */
#astroio-menu-toggle-wrap { display: none !important; }
#header {
    background: rgba(11, 16, 30, 0.72);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border-bottom: 2px solid #00ccff;
    padding: 5px 8px; /* v7.5: marco de la barra de recursos */
    box-shadow: 0 4px 14px rgba(0,0,0,0.5);
    /* v7.5: GRID 4 columnas x 2 filas estilo Nexus Legacy (v7.8:
   Cofres y Norio INTERCAMBIADOS — petición del propietario) —
       fila 1: Metal | Cristal | Deuterio | Norio
       fila 2: Germanio | Cofres | Materia Oscura
       (los recursos quedan uno arriba del otro, en pares) */
    display: grid;
    grid-template-columns: repeat(4, minmax(150px, 1fr));
    gap: 5px;
    align-items: center;
    font-family: 'Segoe UI', Roboto, sans-serif;
}

/* Punto verde CSS (sustituye al emoji del perfil móvil) */
.mp_dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: #22c55e; box-shadow: 0 0 4px rgba(34,197,94,.9); }

/* ===== RECURSOS (Metal, Cristal, Deuterio, Energía) ===== */
#header .res-box {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(0,0,0,0.35);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0,204,255,0.25);
    border-radius: 6px;
    padding: 5px 10px 9px; /* v7.30: 9px abajo para que la barra no tape valores envueltos */
    transition: all 0.25s ease;
    flex-shrink: 0;
    min-width: 0;
    position: relative;
    overflow: hidden;
    margin-right: 0;
}

#header .res-box:hover {
    border-color: #00e0ff;
    box-shadow: 0 0 16px rgba(0,224,255,0.35);
    background: rgba(0,204,255,0.15);
}

/* v7.3: fila superior del chip — el nombre se oculta en PC (lo muestra el tooltip) */
#header .res-top {
    display: flex;
    align-items: center;
    gap: 4px;
    min-width: 0;
}
#header .res-label { display: none; }

#header .res-box.metal {
    border-color: rgba(255,170,51,0.4);
}
#header .res-box.metal:hover {
    border-color: #ffaa33;
    box-shadow: 0 0 16px rgba(255,170,51,0.4);
}

#header .res-box.crystal {
    border-color: rgba(0,204,255,0.4);
}
#header .res-box.crystal:hover {
    border-color: #00ccff;
    box-shadow: 0 0 16px rgba(0,204,255,0.4);
}

#header .res-box.deuterium {
    border-color: rgba(102,255,153,0.4);
}
#header .res-box.deuterium:hover {
    border-color: #66ff99;
    box-shadow: 0 0 16px rgba(102,255,153,0.4);
}

#header .res-box.energy {
    border-color: rgba(255,221,51,0.4);
}
#header .res-box.energy:hover {
    border-color: #ffdd33;
    box-shadow: 0 0 16px rgba(255,221,51,0.4);
}

/* Icono SVG del recurso (CERO emojis: dibujado por código) */
#header .res-icon {
    font-size: 13px;
    line-height: 1;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    filter: drop-shadow(0 0 4px rgba(255,255,255,0.3));
}
#header .res-icon svg { width: 13px; height: 13px; display: block; }

/* Valores (actual / máximo) — v7.25: sin la producción /h y una letra
   más pequeña para que las cantidades NO se queden cortadas.
   v7.30: los valores PUEDEN envolver a una segunda línea limpia y cada
   tramo se recorta con elipsis — así NUNCA se superponen entre sí ni
   con la barrita de llenado (móvil y PCs con poco ancho). */
#header .res-values {
    display: flex;
    align-items: baseline;
    flex-wrap: wrap;
    row-gap: 1px;
    line-height: 1.3;
    gap: 2px;
    font-family: 'Courier New', monospace;
    font-size: 10.5px;
    font-weight: 700;
    flex: 1;
    min-width: 0;
    max-width: 100%;
}

#header .res-current {
    color: #ffffff;
    text-shadow: 0 1px 2px rgba(0,0,0,0.8);
    min-width: 0;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

#header .res-pct { font-size: 10px; color: rgba(255,255,255,0.55); font-weight: 400; }
@media (max-width: 768px) {
    #header .res-pct { font-size: 9px; }
}
#header .res-current.negative {
    color: #ff4488;
}

#header .res-max {
    color: #8aa0b5;
    font-size: 10px;
    font-weight: 600;
    min-width: 0;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* Barra de progreso fina (abajo del todo) */
#header .res-bar {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 3px; /* v7.5: la rayita que diferencia cada recurso */
    background: rgba(0,0,0,0.5);
    overflow: hidden;
}

#header .res-bar-fill {
    height: 100%;
    width: 0%;
    transition: width 0.5s ease;
    background: linear-gradient(90deg, #0066cc, #00ccff);
    box-shadow: 0 0 4px rgba(0,204,255,0.8);
}

#header .res-box.metal .res-bar-fill {
    background: linear-gradient(90deg, #aa6600, #ffaa33);
    box-shadow: 0 0 4px rgba(255,170,51,0.8);
}

#header .res-box.crystal .res-bar-fill {
    background: linear-gradient(90deg, #0066aa, #33ccff);
    box-shadow: 0 0 4px rgba(51,204,255,0.8);
}

#header .res-box.deuterium .res-bar-fill {
    background: linear-gradient(90deg, #006633, #33ff88);
    box-shadow: 0 0 4px rgba(51,255,136,0.8);
}

#header .res-box.energy .res-bar-fill {
    background: linear-gradient(90deg, #aa8800, #ffdd33);
    box-shadow: 0 0 4px rgba(255,221,51,0.8);
}

/* ===== v7.5 — ritmo de producción (+X/h) estilo Nexus ===== */
#header .res-current.rate_pos { color: #4ade80 !important; }
#header .res-current.rate_neg { color: #ff5566 !important; }

/* v7.5: riel de la rayita teñido con el color de cada recurso
   (así la raya se ve siempre y "diferencia" cada recurso) */
#header .res-box.metal .res-bar { background: rgba(255,170,51,0.22) !important; }
#header .res-box.crystal .res-bar { background: rgba(0,204,255,0.22) !important; }
#header .res-box.deuterium .res-bar { background: rgba(102,255,153,0.20) !important; }
#header .res-box.norium .res-bar { background: rgba(179,102,255,0.22) !important; }
#header .res-box.germanium .res-bar { background: rgba(136,170,255,0.22) !important; }

/* ===== NORIO (932) — diamante violeta ===== */
#header .res-box.norium { border-color: rgba(179,102,255,0.4); }
#header .res-box.norium:hover { border-color: #b366ff; box-shadow: 0 0 16px rgba(179,102,255,0.4); }
#header .res-box.norium .res-bar-fill { background: linear-gradient(90deg, #6615cc, #b366ff); box-shadow: 0 0 4px rgba(179,102,255,0.8); }

/* ===== GERMANIO (933) — azul acero ===== */
#header .res-box.germanium { border-color: rgba(136,170,255,0.4); }
#header .res-box.germanium:hover { border-color: #88aaff; box-shadow: 0 0 16px rgba(136,170,255,0.4); }
#header .res-box.germanium .res-bar-fill { background: linear-gradient(90deg, #3346cc, #88aaff); box-shadow: 0 0 4px rgba(136,170,255,0.8); }

/* ===== COFRES (Contenedores) — cofre dorado ===== */
#header .res-box.cofres { border-color: rgba(255,204,0,0.5); background: linear-gradient(135deg, rgba(26,16,0,0.85), rgba(51,31,0,0.85)); }
#header .res-box.cofres:hover { border-color: #ffcc00; box-shadow: 0 0 20px rgba(255,204,0,0.5); }
#header .res-box.cofres .res-icon { color: #ffdd55; filter: drop-shadow(0 0 5px rgba(255,204,0,0.8)); }
#header .res-box.cofres .res-current { color: #ffdd55; }

/* ===== v3.3 — PUNTOS WAR (acumulados de las guerras) — rojo de guerra ===== */
#header .res-box.warpoints { border-color: rgba(255,102,85,0.5); background: linear-gradient(135deg, rgba(30,8,4,0.85), rgba(58,16,8,0.85)); }
#header .res-box.warpoints:hover { border-color: #ff6655; box-shadow: 0 0 20px rgba(255,102,85,0.5); }
#header .res-box.warpoints .res-icon { color: #ff8877; filter: drop-shadow(0 0 5px rgba(255,102,85,0.8)); }
#header .res-box.warpoints .res-current { color: #ff9988; }
#header .res-box.warpoints .res-label { color: #ff9988; }

/* ===== MATERIA OSCURA (921) — anillo violeta ===== */
#header .res-box.darkmatter { border-color: rgba(170,68,255,0.5); background: linear-gradient(135deg, rgba(26,10,46,0.85) 0%, rgba(42,16,80,0.85) 50%, rgba(26,10,46,0.85) 100%); box-shadow: inset 0 0 20px rgba(170,68,255,0.1); }
#header .res-box.darkmatter:hover { border-color: #cc88ff; box-shadow: 0 0 24px rgba(170,68,255,0.7), inset 0 0 30px rgba(170,68,255,0.2); }
#header .res-box.darkmatter .res-icon { color: #cc88ff; filter: drop-shadow(0 0 8px rgba(170,68,255,1)); }
#header .res-box.darkmatter .res-current { color: #dd99ff; text-shadow: 0 0 8px rgba(170,68,255,0.7); }

/* ===== AVISO DE ADMIN TEMPORAL (SEMI-TRANSPARENTE) ===== */
.infobox {
    background: rgba(255, 200, 0, 0.15);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 200, 0, 0.4);
    border-left: 4px solid #ffcc00;
    color: #ffdd88;
    padding: 8px 14px;
    margin: 6px 12px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3), 0 0 12px rgba(255,200,0,0.15);
    text-align: center;
}

.infobox a {
    color: #ffeeaa !important;
    text-decoration: underline;
    font-weight: 700;
}

.infobox a:hover {
    color: #ffffff !important;
    text-shadow: 0 0 8px rgba(255,204,0,0.8);
}

/* ===== RESPONSIVE ===== */
@media (max-width: 1200px) {
    #header {
        gap: 6px;
    }
    #header .res-box {
        min-width: 130px;
    }
}

/* v7.55: en tablet (769-1024) la sidebar resta ~276px de ancho util;
   el min-width de 130px por caja de recursos desbordaba la cabecera */
@media (min-width: 769px) and (max-width: 1024px) {
    #header .res-box {
        min-width: 0;
    }
}

@media (max-width: 900px) {
    #header {
        gap: 6px;
        padding: 6px 8px;
    }
    #header .res-box {
        min-width: 120px;
        padding: 3px 6px;
        margin-right: 0;
    }
    #header .res-values {
        font-size: 10px;
    }
    #header .res-max {
        font-size: 9px;
    }
    #header .res-icon {
        font-size: 15px;
    }
    #header .heder_res_921 {
        padding: 3px 10px;
    }
    #header .heder_res_921 .res_current {
        font-size: 11px;
    }
}

/* ═══ RESPONSIVE MÓVIL — Grid 6 col + botón gota ═══ */
@media (max-width: 768px) {
        /* ===== PERFIL USUARIO (solo móvil) ===== */
    #astroio-mobile-profile {
        display: flex !important;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 12px;
        padding: 6px 10px;
        background: rgba(11, 16, 30, 0.92);
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);
        border-bottom: 1px solid rgba(0, 204, 255, 0.2);
        font-family: 'Segoe UI', Roboto, sans-serif;
        font-size: 11px;
    }
    #astroio-mobile-profile .user {
        color: #00e0ff;
        font-weight: 700;
    }
    #astroio-mobile-profile .stats {
        color: #88ffbb;
        font-weight: 600;
    }
    #astroio-mobile-profile .time {
        color: #a8b8c8;
        font-family: 'Courier New', monospace;
        font-weight: 700;
    }
    /* ===== FIN PERFIL USUARIO ===== */
        
    #header {
        display: grid !important;
        grid-template-columns: repeat(6, minmax(0, 1fr)) !important;
        gap: 4px !important;
        padding: 1px 3px !important;
        max-width: 480px !important;
        margin: 0 auto !important;
        justify-items: center !important;
        align-items: stretch !important;
    }
    #header .res-box {
        grid-column: span 3 !important;
        min-width: 0 !important;
        width: 100% !important;
        max-width: 170px !important;
        margin: 0 !important;
        /* v7.30: aire para que los valores envueltos no toquen la barrita */
        padding: 3px 6px 9px !important;
        min-height: 30px !important;
    }
    #header .heder_res_ntx,
    #header .heder_res_containers,
    #header .heder_res_921 {
        grid-column: span 2 !important;
        justify-self: center !important;
        min-width: 0 !important;
        width: 100% !important;
        max-width: 100px !important;
        /* CAMBIO 2: Anula el margin-left: auto en móvil para que no se descuadre */
        margin: 0 !important; 
        padding: 2px 4px !important;
        min-height: 26px !important;
        gap: 4px !important;
    }
    /* v7.25: letra más pequeña + porcentaje compacto para que las
       cantidades de recursos se lean COMPLETAS en móvil */
    #header .res-values { font-size: 9px !important; gap: 2px !important; }
    #header .res-max    { font-size: 8.5px !important; }
    #header .res-pct    { font-size: 8px !important; }
    #header .res-icon   { font-size: 15px !important; }

        /* === ALERTAS A TODO EL ANCHO === */
    #astroio-mobile-alerts {
        display: grid !important;
        grid-template-columns: 1fr 1fr 1fr !important;
        width: 100% !important;
        background: rgba(11, 16, 30, 0.95) !important;
        border-bottom: 1px solid rgba(0, 204, 255, 0.2) !important;
        padding: 0 !important;
        margin: 0 !important;
        box-sizing: border-box !important;
    }
    #astroio-mobile-alerts .alert_btn {
        height: 40px !important;
        font-size: 18px !important;
        background: rgba(0,0,0,0.4) !important;
        border-right: 1px solid rgba(255,255,255,0.05) !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 0 !important;
        margin: 0 !important;
        transition: all 0.25s ease !important;
    }
    #astroio-mobile-alerts .alert_btn:last-child { border-right: none !important; }
    
    /* Animaciones de alerta */
    #astroio-mobile-alerts .alert_btn.off {
        opacity: 0.3 !important;
        filter: grayscale(100%) !important;
    }
    #astroio-mobile-alerts .alert_btn.attack.active {
        background: rgba(255, 0, 0, 0.3) !important;
        animation: astroio_alert_red 1s infinite !important;
    }
    #astroio-mobile-alerts .alert_btn.spy.active {
        background: rgba(255, 204, 0, 0.3) !important;
        animation: astroio_alert_yellow 1s infinite !important;
    }
    #astroio-mobile-alerts .alert_btn.transport.active {
        background: rgba(0, 136, 255, 0.3) !important;
        animation: astroio_alert_blue 1s infinite !important;
    }
    @keyframes astroio_alert_red { 0%, 100% { background: rgba(255, 0, 0, 0.55); } 50% { background: rgba(255, 0, 0, 0.05); } }
    @keyframes astroio_alert_yellow { 0%, 100% { background: rgba(255, 204, 0, 0.55); } 50% { background: rgba(255, 204, 0, 0.05); } }
    @keyframes astroio_alert_blue { 0%, 100% { background: rgba(0, 136, 255, 0.55); } 50% { background: rgba(0, 136, 255, 0.05); } }
        /* ======================================== */
        /* ==BOTÓN MENU== */
    #astroio-menu-toggle-wrap {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
        text-align: center !important;
        margin: 4px 0 -12px 0 !important;
        padding: 0 !important;
    }
    #astroio-mobile-toggle {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 46px !important;
        height: 36px !important;
        margin: -4px auto -5px auto !important;
        padding: 8px 0 0 0 !important;
        background: rgba(11, 16, 30, 0.85) !important;
        backdrop-filter: auto !important;
        -webkit-backdrop-filter: blur(6px) !important;
        color: #00e0ff !important;
        cursor: pointer !important;
        clip-path: polygon(0% 0%, 100% 0%, 100% 48%, 96% 62%, 88% 76%, 76% 88%, 62% 96%, 50% 100%, 38% 96%, 24% 88%, 12% 76%, 4% 62%, 0% 48%) !important;
        font-size: 14px !important;
        box-shadow: none !important;
        box-sizing: border-box !important;
        position: sticky !important;
        bottom: 10px !important;
        /* v7.18: el boton del menu queda POR DEBAJO del submenu del avatar
           (antes z-index 100 tapaba la esquina del panel: se veia la punta
           del triangulo flotando encima de la lista). 40 < 50 (#main_header)
           deja el panel encima y el triangulo sigue por encima de #leftmenu. */
        z-index: 40 !important;
    }
    #astroio-mobile-toggle .astroio-toggle-icon {
        display: inline-block !important;
        font-size: 15px !important;
        margin-top: 1px !important;
        transition: transform 0.25s ease !important;
    }
    body.astroio-menu-open #astroio-mobile-toggle .astroio-toggle-icon {
        transform: rotate(180deg) !important;
    }
}

/* ═══ v3.7 — el bloque del perfil (Angigg / Online / 24h / fecha) se muestra
   en la VISTA MÓVIL (pantalla estrecha: el celular con la vista PC = 1024 o
   una ventana chica del PC). El PC a pantalla completa no cambia nada. ═══ */
@media (max-width: 1279px) {
    #astroio-mobile-profile {
        display: flex !important;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 12px;
        padding: 6px 10px;
        background: rgba(11, 16, 30, 0.92);
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);
        border-bottom: 1px solid rgba(0, 204, 255, 0.2);
        font-family: 'Segoe UI', Roboto, sans-serif;
        font-size: 11px;
    }
    #astroio-mobile-profile .user { color: #00e0ff; font-weight: 700; }
    #astroio-mobile-profile .stats { color: #88ffbb; font-weight: 600; }
    #astroio-mobile-profile .time { color: #a8b8c8; font-family: 'Courier New', monospace; font-weight: 700; }
}

</style>
<!-- PERFIL USUARIO -->
        <div id="astroio-mobile-profile">
                <span class="stats"><span class="astroio_online_pill"><span class="online_dot"></span><b>{$onlineNow}</b>&nbsp;Online</span></span>
                <span class="user"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> {$username}</span>
                <span class="stats"><span class="mp_dot"></span>24h: {$onlineCount}/{$totalCount}</span>
                <span class="time"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg> {$servertime}</span>
        </div>

<div id="header">

        {* ═══ v7.5 — RECURSOS ESTILO NEXUS LEGACY (petición del propietario) ═══
           Dos filas, uno arriba del otro:
             fila 1:  Metal | Cristal | Deuterio | Norio
             fila 2:  Germanio | Cofres | Materia Oscura
           Cada uno con su rayita de llenado. Fuera NTX-20, fuera los botones
           de comerciar. IDs del ticker intactos — el contador en vivo sigue.
           CERO emojis. ═══ *}

        {* — fila 1 — Metal (arriba, con Germanio debajo) — *}
                        <div class="res-box metal" data-tooltip-content="{$LNG.tech.901}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7.5 4.4v9.2L12 21l-7.5-4.4V7.4z"/><circle cx="12" cy="12" r="3"/></svg></span>
                                        <span class="res-label">{$LNG.tech.901}</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_{$resourceTable[901].name}" data-real="{$resourceTable[901].current}">{shortly_number($resourceTable[901].current)}{if $resourceTable[901].pct} <span class="res-pct">({$resourceTable[901].pct}%)</span>{/if}</span>
                                        <span class="res-max">/ <span id="max_{$resourceTable[901].name}" data-real="{$resourceTable[901].max}">{shortly_number($resourceTable[901].max)}</span></span>
                                </span>
                                <div class="res-bar"><div class="res-bar-fill bar_901" style="width: 0%;"></div></div>
                        </div>
        {* — fila 1 — Cristal (al lado del metal, con Norio debajo) — *}
                        <div class="res-box crystal" data-tooltip-content="{$LNG.tech.902}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21L8.5 9 12 3l3.5 6z"/></svg></span>
                                        <span class="res-label">{$LNG.tech.902}</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_{$resourceTable[902].name}" data-real="{$resourceTable[902].current}">{shortly_number($resourceTable[902].current)}{if $resourceTable[902].pct} <span class="res-pct">({$resourceTable[902].pct}%)</span>{/if}</span>
                                        <span class="res-max">/ <span id="max_{$resourceTable[902].name}" data-real="{$resourceTable[902].max}">{shortly_number($resourceTable[902].max)}</span></span>
                                </span>
                                <div class="res-bar"><div class="res-bar-fill bar_902" style="width: 0%;"></div></div>
                        </div>
        {* — fila 1 — Deuterio (al lado del cristal, con Materia Oscura debajo) — *}
                        <div class="res-box deuterium" data-tooltip-content="{$LNG.tech.903}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v6L4.5 19a2 2 0 0 0 1.8 2.9h11.4a2 2 0 0 0 1.8-2.9L14 9V3"/><line x1="8.5" y1="3" x2="15.5" y2="3"/><line x1="7.5" y1="14" x2="16.5" y2="14"/></svg></span>
                                        <span class="res-label">{$LNG.tech.903}</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_{$resourceTable[903].name}" data-real="{$resourceTable[903].current}">{shortly_number($resourceTable[903].current)}{if $resourceTable[903].pct} <span class="res-pct">({$resourceTable[903].pct}%)</span>{/if}</span>
                                        <span class="res-max">/ <span id="max_{$resourceTable[903].name}" data-real="{$resourceTable[903].max}">{shortly_number($resourceTable[903].max)}</span></span>
                                </span>
                                <div class="res-bar"><div class="res-bar-fill bar_903" style="width: 0%;"></div></div>
                        </div>
        {* — fila 1 — ENERGIA del planeta (a la derecha del Deuterio):
           v7.39 — disponible = produccion + consumo, porque el motor guarda
           energy_used YA NEGATIVO (class.PlanetRessUpdate: temp[911]['minus']
           se acumula con signo); verde si sobra energia, ROJO si falta
           (negativa), como en el Xnova viejo y en ShowImperiumPage — *}
                        <div class="res-box energy" data-tooltip-content="{$LNG.tech.911}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg></span>
                                        <span class="res-label">{$LNG.tech.911}</span>
                                </span>
                                <span class="res-values">
                                        {* v7.39 — DISPONIBLE / TOTAL del propietario: disponible =
                                           produccion + consumo (consumo ya negativo). El v7.22 restaba
                                           el consumo negativo y SUMABA el doble: por eso salia 31,5 K
                                           sobre 15,6 K y el rojo de energia negativa nunca saltaba *}
                                        <span class="res-current {if ($resourceTable[911].max + $resourceTable[911].used) < 0}rate_neg{else}rate_pos{/if}" data-real="{$resourceTable[911].max + $resourceTable[911].used}">{shortly_number($resourceTable[911].max + $resourceTable[911].used)}</span>
                                        <span class="res-max">/ <span data-real="{$resourceTable[911].max}">{shortly_number($resourceTable[911].max)}</span></span>
                                </span>
                        </div>
        {* — fila 1 — NORIO: ocupa el puesto que tenía Cofres (v7.8: intercambio
           Cofres ↔ Norio marcados en verde/azul en la foto, petición del propietario) — *}
                        <div class="res-box norium" data-tooltip-content="{$LNG.tech.932}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/><path d="M5 12h14"/></svg></span>
                                        <span class="res-label">{$LNG.tech.932}</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_{$resourceTable[932].name}" data-real="{$resourceTable[932].current}">{shortly_number($resourceTable[932].current)}{if $resourceTable[932].pct} <span class="res-pct">({$resourceTable[932].pct}%)</span>{/if}</span>
                                        <span class="res-max">/ <span id="max_{$resourceTable[932].name}" data-real="{$resourceTable[932].max}">{shortly_number($resourceTable[932].max)}</span></span>
                                </span>
                                <div class="res-bar"><div class="res-bar-fill bar_932" style="width: 0%;"></div></div>
                        </div>
        {* — fila 2 — GERMANIO (debajo del metal) — *}
                        <div class="res-box germanium" data-tooltip-content="{$LNG.tech.933}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="9" height="7" rx="1"/><rect x="13" y="4" width="9" height="7" rx="1"/><rect x="7" y="13" width="10" height="7" rx="1"/></svg></span>
                                        <span class="res-label">{$LNG.tech.933}</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_{$resourceTable[933].name}" data-real="{$resourceTable[933].current}">{shortly_number($resourceTable[933].current)}{if $resourceTable[933].pct} <span class="res-pct">({$resourceTable[933].pct}%)</span>{/if}</span>
                                        <span class="res-max">/ <span id="max_{$resourceTable[933].name}" data-real="{$resourceTable[933].max}">{shortly_number($resourceTable[933].max)}</span></span>
                                </span>
                                <div class="res-bar"><div class="res-bar-fill bar_933" style="width: 0%;"></div></div>
                        </div>
        {* — fila 2 — COFRES (Contenedores): ocupa el puesto que tenía Norio
           (v7.8: intercambio Cofres ↔ Norio, petición del propietario) — *}
                        <div class="res-box cofres" data-tooltip-content="Contenedores (Cofres)<br>Ábrelos para conseguir recompensas">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg></span>
                                        <span class="res-label">Cofres</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_containers" data-real="{$containers|default:0}">{$containers|default:0}</span>
                                </span>
                        </div>
        {* — fila 2 — MATERIA OSCURA (debajo del deuterio) — *}
                        <div class="res-box darkmatter" data-tooltip-content="{$LNG.tech.921}">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-25 12 12)"/></svg></span>
                                        <span class="res-label">{$LNG.tech.921}</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_darkmatter" data-real="{$resourceTable[921].current}">{shortly_number($resourceTable[921].current)}</span>
                                </span>
                        </div>
        {* — fila 2 — PUNTOS WAR (v3.3): acumulados en las guerras, última posición
           de la fila 2 (v7.8: intercambio Cofres ↔ Norio, petición del propietario) — *}
                        <a class="res-box warpoints" href="game.php?page=war" data-tooltip-content="Puntos War<br>Se ganan luchando en las guerras WAR y se canjean en su tienda">
                                <span class="res-top">
                                        <span class="res-icon"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 4.5l5.5 5.5M20.5 4.5L15 10"/><path d="M3.5 4.5l1.2-.8 4.5 6.2-1.4 1.4-4.6-5.6z"/><path d="M20.5 4.5l-1.2-.8-4.5 6.2 1.4 1.4 4.6-5.6z"/><path d="M5 20l7-7M19 20l-7-7"/><circle cx="12" cy="14.5" r="1.6"/></svg></span>
                                        <span class="res-label">Puntos War</span>
                                </span>
                                <span class="res-values">
                                        <span class="res-current" id="current_warpoints" data-real="{$warPuntos|default:0}">{$warPuntos|default:0}</span>
                                </span>
                        </a>

        <div class="clear"></div>

        {if !$vmode}
        <script type="text/javascript">
        var viewShortlyNumber   = {$shortlyNumber|json};
        var vacation                    = {$vmode};
        $(function() {
        {foreach $resourceTable as $resourceID => $resourceData}
        {if isset($resourceData.production)}
                resourceTicker({
                        available: {$resourceData.current|json},
                        limit: [0, {$resourceData.max|json}],
                        production: {$resourceData.production|json},
                        valueElem: "current_{$resourceData.name}",
                        valuePoursent: "bar_{$resourceID}"
                }, true);
        {/if}
        {/foreach}
        });
        </script>
        <script src="scripts/game/topnav.js"></script>
        {if $hasGate}<script src="scripts/game/gate.js"></script>{/if}
        {/if}
</div>
        <!-- ALERTAS (Full Width) -->
        <div id="astroio-mobile-alerts">
                <div class="alert_btn attack {if !empty($globalAlerts.attack)}active{else}off{/if}" title="Ataque"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="4" x2="20" y2="20"/><line x1="20" y1="4" x2="4" y2="20"/><path d="M8 3H3v5"/><path d="M16 21h5v-5"/><path d="M16 3h5v5"/><path d="M8 21H3v-5"/></svg></div>
                <div class="alert_btn spy {if !empty($globalAlerts.spy)}active{else}off{/if}" title="Espionaje"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/></svg></div>
                <div class="alert_btn transport {if !empty($globalAlerts.transport)}active{else}off{/if}" title="Transporte"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="1.5" y="6" width="13" height="10" rx="1"/><path d="M14.5 9.5h4.2L21.5 13v3h-7"/><circle cx="6" cy="18.2" r="1.7"/><circle cx="17.5" cy="18.2" r="1.7"/></svg></div>
        </div>
        <!-------------------------->
        <!-- BOTON MENU -->
        <div id="astroio-menu-toggle-wrap">
                <button id="astroio-mobile-toggle" type="button" aria-label="Abrir menú">
                        <span class="astroio-toggle-icon"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 6 8 12 8-12z"/></svg></span>
                </button>
        </div>
        <!---------------->
        {if $closed}
        <div class="infobox">{$LNG.ov_closed}</div>
        {elseif $delete}
        <div class="infobox">{$delete}</div>
        {elseif $vacation}
        <div class="infobox">{$LNG.ov_vacation_mode} {$vacation}</div>
        {/if}
{literal}
<style>
/* ═══════════════════════════════════════════════════════════════
   ASTROIO v7.6 — RECURSOS ESTILO NEXUS LEGACY (foto del propietario)
   Sin cajas: objetos transparentes con icono circular de color,
   valor blanco + ritmo de color + barrita fina inline por recurso.
   El orden (Metal/Germanio | Cristal/Norio | Deuterio/Materia
   Oscura | Cofres) y los IDs del ticker quedan intactos. CERO emojis.
   ═══════════════════════════════════════════════════════════════ */

/* ---- Objeto de recurso: transparente, sin caja ---- */
#header .res-box {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        backdrop-filter: none !important;
        border-radius: 10px !important;
        padding: 5px 8px 5px 4px !important;
        justify-content: flex-start !important;
}
/* v7.30 — FIX superposición: el .res-top (icono) podía encoger hasta
   width 0 y entonces el número se pintaba ENCIMA del badge circular
   (móvil y algunos navegadores de PC). Ahora el icono siempre mide lo
   suyo y los valores ocupan el resto, envolviendo a una 2ª línea
   limpia o recortándose con elipsis — nunca se superponen. */
#header .res-top {
        flex: 0 0 auto !important;
        min-width: 0 !important;
}
#header .res-values {
        flex: 1 1 0 !important;
        min-width: 0 !important;
        max-width: 100% !important;
}
#header .res-box:hover { background: rgba(255,255,255,.05) !important; box-shadow: none !important; }

/* ---- Icono circular de color (badge) ---- */
#header .res-icon {
        width: 24px !important;
        height: 24px !important;
        border-radius: 50% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        flex: 0 0 auto !important;
}
#header .res-icon svg { width: 13px !important; height: 13px !important; display: block; }
#header .res-box.metal      .res-icon { background: radial-gradient(circle at 35% 30%, #7c4a00, #ffd166 140%); box-shadow: 0 0 8px rgba(255,209,102,.55); color: #fff; }
#header .res-box.crystal    .res-icon { background: radial-gradient(circle at 35% 30%, #3b2f8f, #a78bfa 140%); box-shadow: 0 0 8px rgba(167,139,250,.55); color: #fff; }
#header .res-box.deuterium  .res-icon { background: radial-gradient(circle at 35% 30%, #0e4d5e, #22d3ee 140%); box-shadow: 0 0 8px rgba(34,211,238,.55); color: #fff; }
#header .res-box.norium     .res-icon { background: radial-gradient(circle at 35% 30%, #3a3f8f, #8f9dff 140%); box-shadow: 0 0 8px rgba(143,157,255,.55); color: #fff; }
#header .res-box.germanium  .res-icon { background: radial-gradient(circle at 35% 30%, #1e3a8a, #60a5fa 140%); box-shadow: 0 0 8px rgba(96,165,250,.55); color: #fff; }
#header .res-box.darkmatter .res-icon { background: radial-gradient(circle at 35% 30%, #581c87, #c084fc 140%); box-shadow: 0 0 10px rgba(192,132,252,.6); color: #fff; }
#header .res-box.cofres     .res-icon { background: radial-gradient(circle at 35% 30%, #713f12, #facc15 140%); box-shadow: 0 0 8px rgba(250,204,21,.55); color: #fff; }

/* ---- Tipografía estilo Nexus: valor blanco + /tope gris + ritmo de color ---- */
#header .res-top { gap: 8px !important; }
#header .res-values { flex: 0 0 auto !important; font-size: 13px !important; gap: 4px !important; }
#header .res-current {
        color: #ffffff !important;
        font-weight: 800 !important;
        font-size: 13.5px !important;
        font-variant-numeric: tabular-nums !important;
        text-shadow: 0 1px 3px rgba(0,0,0,.8);
}
#header .res-max { color: #8aa0b5 !important; font-size: 10.5px !important; font-weight: 600 !important; }

/* ---- Barrita fina INLINE al lado del valor (riel + llenado) ---- */
#header .res-bar {
        position: static !important;
        width: 64px !important;
        height: 4px !important;
        margin-left: 8px !important;
        flex: 0 0 auto !important;
        border-radius: 4px !important;
        background: rgba(255,255,255,.10) !important;
        overflow: hidden !important;
}
#header .res-bar .res-bar-fill { height: 100% !important; border-radius: 4px !important; transition: width .3s ease; }
#header .res-box.metal      .res-bar { background: rgba(255,209,102,.18) !important; }
#header .res-box.crystal    .res-bar { background: rgba(167,139,250,.18) !important; }
#header .res-box.deuterium  .res-bar { background: rgba(34,211,238,.18) !important; }
#header .res-box.norium     .res-bar { background: rgba(143,157,255,.18) !important; }
#header .res-box.germanium  .res-bar { background: rgba(96,165,250,.18) !important; }
#header .res-box.metal      .res-bar-fill { background: #ffd166 !important; box-shadow: 0 0 6px rgba(255,209,102,.7); }
#header .res-box.crystal    .res-bar-fill { background: #a78bfa !important; box-shadow: 0 0 6px rgba(167,139,250,.7); }
#header .res-box.deuterium  .res-bar-fill { background: #22d3ee !important; box-shadow: 0 0 6px rgba(34,211,238,.7); }
#header .res-box.norium     .res-bar-fill { background: #8f9dff !important; box-shadow: 0 0 6px rgba(143,157,255,.7); }
#header .res-box.germanium  .res-bar-fill { background: #60a5fa !important; box-shadow: 0 0 6px rgba(96,165,250,.7); }
</style>
{/literal}
