{block name="title" prepend}{$LNG.lm_fleet}{/block}
{block name="content"}

{* ============================================================
   ASTROIO FLEET TRACKER v10.0 — TACTICAL RADAR (ANTI-BUCLE)
   ============================================================ *}

<style>
/* ====== Variables globales ====== */
:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(15, 23, 42, 0.75);
    --bg-card-solid: rgba(15, 23, 42, 0.95);
    --border-color:  #1e293b;
    --text-main:     #cbd5e1;
    --text-muted:    #94a3b8;
    --accent-cyan:   #00e0ff;
    --accent-green:  #4aff88;
    --accent-red:    #ef4444;
    --accent-gold:   #fbbf24;
    --accent-blue:   #3b82f6;
    --font-mono:     'Courier New', Courier, monospace;
}

.astroftbl_wrap { width: 100%; padding: 15px; box-sizing: border-box; font-family: 'Inter', 'Segoe UI', Arial, sans-serif; }
.astroftbl_panel { background: var(--bg-card); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px); border: 1px solid var(--border-color); border-radius: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5); padding: 15px; color: var(--text-main); max-width: 1000px; margin: 0 auto 10px auto; }
.astroftbl_section_title { color: var(--accent-cyan); font-weight: 700; font-size: 11px; letter-spacing: 0.6px; text-transform: uppercase; border-bottom: 1px solid rgba(0, 204, 255, 0.2); padding-bottom: 4px; margin-bottom: 8px; display: block; }
.astroftbl_counters { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 8px 12px; background: rgba(0, 0, 0, 0.3); border: 1px solid rgba(0, 204, 255, 0.15); border-radius: 10px; margin-bottom: 15px; flex-wrap: wrap; }
.astroftbl_counter { display: flex; align-items: center; gap: 4px; font-size: 11px; color: var(--text-muted); font-weight: 600; }
.astroftbl_counter b { color: var(--accent-cyan); font-family: var(--font-mono); font-size: 12px; text-shadow: 0 0 6px rgba(0, 224, 255, 0.4); }
.astroftbl_counter.astroftbl_exp b { color: var(--accent-green); text-shadow: 0 0 6px rgba(102, 255, 153, 0.4); }

/* ====== RADAR (COMPACTO) ====== */
.fleet-card { background: rgba(0, 0, 0, 0.25); border: 1px solid var(--border-color); border-radius: 8px; margin-bottom: 10px; box-shadow: 0 4px 10px rgba(0,0,0,0.3); overflow: visible; position: relative; }

/* NUEVOS COLORES DINÁMICOS (AFECTA A BORDE, TEXTO Y NAVE) */
.fleet-card.mission-attack { border-left: 4px solid var(--accent-red); }
.fleet-card.mission-attack .fleet-mission { color: var(--accent-red) !important; text-shadow: 0 0 5px var(--accent-red); }
.fleet-card.mission-attack .traveler-ship { filter: drop-shadow(0 0 10px var(--accent-red)); }

.fleet-card.mission-espionage { border-left: 4px solid var(--accent-gold); }
.fleet-card.mission-espionage .fleet-mission { color: var(--accent-gold) !important; text-shadow: 0 0 5px var(--accent-gold); }
.fleet-card.mission-espionage .traveler-ship { filter: drop-shadow(0 0 10px var(--accent-gold)); }

.fleet-card.mission-transport { border-left: 4px solid var(--accent-green); }
.fleet-card.mission-transport .fleet-mission { color: var(--accent-green) !important; text-shadow: 0 0 5px var(--accent-green); }
.fleet-card.mission-transport .traveler-ship { filter: drop-shadow(0 0 10px var(--accent-green)); }

.fleet-card.mission-deploy { border-left: 4px solid var(--accent-blue); }
.fleet-card.mission-deploy .fleet-mission { color: var(--accent-blue) !important; text-shadow: 0 0 5px var(--accent-blue); }
.fleet-card.mission-deploy .traveler-ship { filter: drop-shadow(0 0 10px var(--accent-blue)); }

.fleet-card.mission-expedition { border-left: 4px solid var(--accent-cyan); }
.fleet-card.mission-expedition .fleet-mission { color: var(--accent-cyan) !important; text-shadow: 0 0 5px var(--accent-cyan); }
.fleet-card.mission-expedition .traveler-ship { filter: drop-shadow(0 0 10px var(--accent-cyan)); }

.fleet-card.mission-default { border-left: 4px solid var(--text-muted); }
.fleet-card.mission-default .fleet-mission { color: var(--text-muted) !important; }

.fleet-header { display: flex; justify-content: space-between; align-items: center; padding: 6px 12px; background: rgba(0,0,0,0.4); border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 10px; font-weight: 700; text-transform: uppercase; flex-wrap: wrap; gap: 4px; }

/* ====== BOTONES HUD (VIRAR / SAC) ====== */
.btn-hud { 
    background: transparent; 
    border: 1px solid rgba(255, 255, 255, 0.3); 
    color: #cbd5e1; 
    padding: 3px 8px; 
    font-size: 9px; 
    font-weight: 600; 
    cursor: pointer; 
    border-radius: 4px; 
    text-transform: uppercase; 
    transition: 0.2s ease; 
}
.btn-hud:hover {
    background: rgba(255, 255, 255, 0.1); 
    border-color: #ffffff; 
    color: #ffffff;
}
/* .btn-hud { background: transparent; border: 1px solid var(--text-muted); color: var(--text-muted); padding: 2px 6px; font-size: 8px; font-weight: bold; cursor: pointer; border-radius: 4px; text-transform: uppercase; } */
.btn-hud.danger { border-color: rgba(239, 68, 68, 0.4); color: #ef4444; }
.btn-hud.danger:hover { background: rgba(239, 68, 68, 0.1); border-color: #ef4444; color: #ffffff; box-shadow: 0 0 8px rgba(239, 68, 68, 0.3); }

.btn-hud.purple { border-color: rgba(204, 102, 255, 0.4); color: #cc66ff; }
.btn-hud.purple:hover { background: rgba(204, 102, 255, 0.1); border-color: #cc66ff; color: #ffffff; box-shadow: 0 0 8px rgba(204, 102, 255, 0.3); }

/* ALTURA REDUCIDA (MÁS COMPACTO) */
.fleet-radar { padding: 2px 15px; display: flex; align-items: center; justify-content: space-between; position: relative; height: 40px; }
.planet-node { display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 2; text-align: center; width: 80px; }
.planet-icon { font-size: 16px; line-height: 1; margin-bottom: 0px; filter: drop-shadow(0 0 8px rgba(255,255,255,0.2)); }
.planet-name { font-size: 8px; font-weight: bold; color: #fff; text-transform: uppercase; white-space: nowrap; }
.planet-coords { font-size: 7px; color: var(--text-muted); font-family: var(--font-mono); margin-top: 0px; }

.radar-track-container { flex: 1; position: relative; height: 100%; margin: 0 10px; display: flex; align-items: center; }
.radar-line { position: absolute; top: 50%; left: 0; width: 100%; height: 2px; background-image: linear-gradient(to right, var(--border-color) 50%, transparent 50%); background-size: 8px 100%; z-index: 1; transform: translateY(-50%); }

.center-node { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); z-index: 2; cursor: help; }
.center-node .planet-name { color: #fff; }
.center-node .planet-coords { color: var(--text-muted); opacity: 0.9; }

.end-node { position: absolute; right: 0; top: 50%; transform: translateY(-50%); z-index: 2; opacity: 0.5; }

.traveler-container { position: absolute; top: 50%; left: 0%; transform: translate(-50%, -50%); display: flex; flex-direction: column; align-items: center; z-index: 3; transition: left 1s linear; cursor: help; }
.traveler-ship { font-size: 16px; line-height: 1; }
/* v7.28: planetas/luna/asteroide y cohete DIBUJADOS POR CODIGO */
.planet-img {
	display: block; width: 30px; height: 30px; border-radius: 50%;
	background: radial-gradient(circle at 32% 30%, #7fd4ff 0%, #2b7fb8 45%, #123a5c 100%);
	border: 1px solid rgba(0, 224, 255, 0.45);
	box-shadow: 0 0 10px rgba(0, 224, 255, 0.35), inset -6px -6px 12px rgba(0, 0, 10, 0.65), inset 2px 2px 6px rgba(255, 255, 255, 0.22);
	margin: 0 auto 2px;
}
.planet-img.moon {
	background:
		radial-gradient(circle at 62% 58%, #6e7f92 0 13%, transparent 14%),
		radial-gradient(circle at 40% 62%, #75879b 0 10%, transparent 11%),
		radial-gradient(circle at 34% 32%, #d7dee8 0%, #8fa0b5 55%, #46576b 100%);
}
.planet-img.asteroid {
	border-radius: 42% 58% 55% 45% / 48% 44% 56% 52%;
	background:
		radial-gradient(circle at 62% 55%, #4a3a28 0 14%, transparent 15%),
		radial-gradient(circle at 38% 64%, #513e2c 0 10%, transparent 11%),
		radial-gradient(circle at 34% 32%, #b9a284 0%, #8a7458 50%, #55432f 100%);
}
.mission-attack .planet-img { border-color: rgba(255, 71, 87, 0.55); box-shadow: 0 0 10px rgba(255, 71, 87, 0.4), inset -6px -6px 12px rgba(0, 0, 10, 0.65); }
.mission-expedition .planet-img { border-color: rgba(0, 224, 255, 0.6); box-shadow: 0 0 12px rgba(0, 224, 255, 0.45), inset -6px -6px 12px rgba(0, 0, 10, 0.7); }
.cohete-svg { width: 28px; height: 28px; display: block; filter: drop-shadow(0 0 6px rgba(140, 220, 255, 0.5)); }
.cohete-svg .cohete-cuerpo { fill: #e6edf3; stroke: #37506d; stroke-width: 0.9; }
.cohete-svg .cohete-tip { fill: #38bdf8; }
.cohete-svg .cohete-aleta { fill: #2b7fb8; }
.cohete-svg .cohete-ventana { fill: #0b1220; stroke: #37506d; stroke-width: 0.8; }
.cohete-svg .cohete-flama { fill: #f59e0b; animation: cohete_flama 0.45s infinite alternate; }
.cohete-svg .cohete-flama2 { fill: #fde047; animation: cohete_flama 0.45s infinite alternate; }
@keyframes cohete_flama { from { opacity: 1; } to { opacity: 0.35; } }
.mission-attack .cohete-svg .cohete-tip { fill: #ff5566; }
.mission-attack .cohete-svg .cohete-aleta { fill: #b8323f; }
.mission-expedition .cohete-svg .cohete-tip { fill: #22d3ee; }
.mission-espionage .cohete-svg .cohete-tip { fill: #f0c040; }
.mission-transport .cohete-svg .cohete-tip { fill: #4ade80; }

.traveler-timer { margin-top: 0px; font-size: 8px; font-weight: bold; color: var(--accent-gold); background: rgba(0,0,0,0.9); padding: 0px 4px; border-radius: 4px; border: 1px solid rgba(255, 184, 0, 0.5); white-space: nowrap; font-family: var(--font-mono); }

/* v7.29 — estela luminosa que sigue a la nave + vaivén de vuelo */
.radar-trail {
    position: absolute; top: 50%; height: 3px; margin-top: -1px;
    left: 3%; width: 0%;
    background: linear-gradient(90deg, rgba(0,240,255,0) 0%, rgba(0,240,255,.25) 55%, rgba(0,240,255,.65) 100%);
    border-radius: 3px;
    box-shadow: 0 0 8px rgba(0,240,255,.45);
    pointer-events: none;
    transition: width .9s linear;
}
@keyframes traveler-bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-2.5px); } }
.traveler-ship svg.cohete-svg { animation: traveler-bob 1.1s ease-in-out infinite; filter: drop-shadow(0 0 4px rgba(0,240,255,.5)); }

/* ====== TOOLTIP PERSONALIZADO ====== */
.hud-tooltip {
    position: absolute;
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    margin-bottom: 10px;
    background: var(--bg-card-solid);
    border: 1px solid var(--accent-cyan);
    border-radius: 6px;
    padding: 8px 10px;
    width: 200px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.8), 0 0 10px rgba(0, 224, 255, 0.2);
    opacity: 0;
    visibility: hidden;
    transition: all 0.2s ease-in-out;
    z-index: 100;
    pointer-events: none;
    font-size: 10px;
    color: var(--text-main);
    text-align: left;
}
.hud-tooltip::after {
    content: '';
    position: absolute;
    top: 100%;
    left: 50%;
    margin-left: -6px;
    border-width: 6px;
    border-style: solid;
    border-color: var(--accent-cyan) transparent transparent transparent;
}
.traveler-container:hover .hud-tooltip,
.center-node:hover .hud-tooltip {
    opacity: 1;
    visibility: visible;
    margin-bottom: 6px;
}
.tooltip-title {
    font-weight: bold;
    color: var(--accent-cyan);
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 3px;
    margin-bottom: 4px;
    text-transform: uppercase;
    font-size: 9px;
    letter-spacing: 0.5px;
}
.tooltip-row {
    display: flex;
    justify-content: space-between;
    margin-bottom: 2px;
}
.tooltip-row span:last-child {
    font-family: var(--font-mono);
    font-weight: bold;
    color: #fff;
}
.tooltip-section-title {
    color: var(--accent-gold);
    margin-top: 6px;
    margin-bottom: 3px;
    font-weight: bold;
    font-size: 9px;
}

/* ====== FORMULARIO Y BOTONES ====== */
.astroftbtns_zone { display: flex; gap: 8px; padding: 10px 12px; background: rgba(0, 0, 0, 0.3); border: 1px solid rgba(0, 204, 255, 0.15); border-radius: 10px; margin-top: 10px; margin-bottom: 10px; flex-wrap: wrap; justify-content: center; }
.astroftbtns_btn { 
    display: inline-block; 
    padding: 8px 16px; 
    background: transparent; 
    border: 1px solid rgba(0, 204, 255, 0.4); 
    border-radius: 6px; 
    color: #00ccff; 
    font-weight: 600; 
    font-size: 11px; 
    text-transform: uppercase; 
    text-decoration: none; 
    transition: 0.2s ease; 
    flex: 1; 
    min-width: 130px; 
    text-align: center; 
    letter-spacing: 0.5px;
}
.astroftbtns_btn:hover { 
    background: rgba(0, 204, 255, 0.1); 
    border-color: #00ccff; 
    color: #ffffff;
    box-shadow: 0 0 10px rgba(0, 204, 255, 0.3);
}
.astroftbtns_btn.astroftbtns_gold { border-color: rgba(255, 170, 51, 0.4); color: #ffaa33; }
.astroftbtns_btn.astroftbtns_gold:hover { background: rgba(255, 170, 51, 0.1); border-color: #ffaa33; color: #ffffff; box-shadow: 0 0 10px rgba(255, 170, 51, 0.3); }

.astroftbtns_btn.astroftbtns_purple { border-color: rgba(204, 102, 255, 0.4); color: #cc66ff; }
.astroftbtns_btn.astroftbtns_purple:hover { background: rgba(204, 102, 255, 0.1); border-color: #cc66ff; color: #ffffff; box-shadow: 0 0 10px rgba(204, 102, 255, 0.3); }

.astroftbtns_btn.astroftbtns_green { border-color: rgba(74, 255, 136, 0.4); color: #4aff88; }
.astroftbtns_btn.astroftbtns_green:hover { background: rgba(74, 255, 136, 0.1); border-color: #4aff88; color: #ffffff; box-shadow: 0 0 10px rgba(74, 255, 136, 0.3); }

.astroftbl_newmission { background: rgba(0, 0, 0, 0.3); border: 1px solid rgba(0, 204, 255, 0.15); border-radius: 10px; padding: 10px 12px; margin-top: 10px; }
.astroftbl_ships_table { width: 100%; border-collapse: collapse; font-size: 10.5px; }
.astroftbl_ships_table tr.astroftbl_head th { background: rgba(0, 0, 0, 0.3); color: var(--accent-cyan); padding: 5px 6px; font-weight: 700; text-align: left; border-bottom: 1px solid rgba(0, 204, 255, 0.2); }
.astroftbl_ships_table tbody tr { border-bottom: 1px dashed rgba(0, 204, 255, 0.08); }
.astroftbl_ships_table tbody td { padding: 3px 6px; color: var(--text-main); }
.astroftbl_ships_table tbody td a { color: var(--accent-cyan); text-decoration: none; font-weight: 600; }
.astroftbl_ships_table tbody td.astroftbl_shipcount { color: var(--accent-green); font-family: var(--font-mono); font-weight: 700; }
.astroftbl_ship_input { padding: 4px 6px; background: rgba(0, 0, 0, 0.5); border: 1px solid rgba(0, 204, 255, 0.35); border-radius: 8px; color: #ffffff; font-family: var(--font-mono); font-weight: 700; font-size: 10.5px; outline: none; text-align: right; width: 70px; }
.astroftbl_ship_input:focus { border-color: #00ccff; box-shadow: 0 0 12px rgba(0, 204, 255, 0.5); }

/* ====== BOTONES DE ACCIÓN (MAX, SELECCIONAR, ETC) ====== */
.astroftbl_link_btn { 
    display: inline-block;
    padding: 4px 10px; 
    background: transparent;
    border: 1px solid rgba(74, 255, 136, 0.4); 
    border-radius: 4px; 
    color: #4aff88; 
    font-weight: 600; 
    font-size: 8px; 
    text-decoration: none; 
    cursor: pointer; 
    transition: 0.2s ease;
    text-transform: uppercase;
}
.astroftbl_link_btn:hover { 
    background: rgba(74, 255, 136, 0.1); 
    border-color: #4aff88; 
    color: #ffffff;
    box-shadow: 0 0 8px rgba(74, 255, 136, 0.3);
}
.astroftbl_link_btn.red {
    border-color: rgba(255, 68, 136, 0.4); 
    color: #ff4488; 
}
.astroftbl_link_btn.red:hover { 
    background: rgba(255, 68, 136, 0.1); 
    border-color: #ff4488; 
    color: #ffffff;
    box-shadow: 0 0 8px rgba(255, 68, 136, 0.3);
}
.astroftbl_submit_row { text-align: center; padding-top: 8px; margin-top: 8px; border-top: 1px solid rgba(0, 204, 255, 0.15); }
/* ====== BOTÓN CONTINUAR ====== */
.astroftbl_submit { 
    display: inline-block; 
    padding: 10px 32px; 
    background: transparent; 
    border: 1px solid rgba(0, 204, 255, 0.4); 
    border-radius: 6px; 
    color: #00ccff; 
    font-weight: 600; 
    font-size: 12px; 
    cursor: pointer; 
    text-transform: uppercase; 
    transition: 0.2s ease; 
    letter-spacing: 0.5px;
}
.astroftbl_submit:hover { 
    background: rgba(0, 204, 255, 0.1); 
    border-color: #00ccff; 
    color: #ffffff; 
    box-shadow: 0 0 10px rgba(0, 204, 255, 0.3);
}

.astroftbl_bonus { background: rgba(0, 0, 0, 0.3); border: 1px solid rgba(255, 170, 51, 0.25); border-radius: 10px; padding: 10px 12px; margin-top: 10px; }
.astroftbl_bonus_title { color: var(--accent-gold); font-weight: 700; font-size: 11px; text-transform: uppercase; border-bottom: 1px solid rgba(255, 170, 51, 0.2); padding-bottom: 4px; margin-bottom: 6px; display: block; }
.astroftbl_bonus_table { width: 100%; border-collapse: collapse; font-size: 10.5px; }
.astroftbl_bonus_table th { color: var(--text-main); padding: 4px 6px; text-align: center; background: rgba(0, 0, 0, 0.3); border-bottom: 1px solid rgba(255, 170, 51, 0.15); }
.astroftbl_bonus_table td { color: var(--accent-green); font-weight: 700; font-family: var(--font-mono); padding: 4px 6px; text-align: center; border-bottom: 1px dashed rgba(255, 170, 51, 0.08); }

/* ============================================================ */
/* ====== RESPONSIVE (MÓVIL) ================================== */
/* ============================================================ */
@media (max-width: 720px) {
    .fleet-radar { padding: 2px 5px; height: 35px; }
    .planet-icon { font-size: 14px; }
    .traveler-ship { font-size: 14px; }
    .planet-img { width: 22px; height: 22px; }
    .traveler-ship svg.cohete-svg { width: 22px; height: 22px; }
    .planet-name { font-size: 6px; }
    .planet-coords { font-size: 6px; }
    .traveler-timer { font-size: 7px; padding: 0px 3px; margin-top: 0px; }
    
    .astroftbtns_zone { display: grid !important; grid-template-columns: 1fr 1fr !important; gap: 4px !important; padding: 6px !important; }
    .astroftbtns_btn { padding: 5px 2px !important; font-size: 8.5px !important; line-height: 1.1 !important; min-width: 0 !important; letter-spacing: 0 !important; }
    
    .astroftbl_submit { padding: 8px 20px !important; font-size: 10px !important; width: 100% !important; max-width: 250px !important; margin: 0 auto !important; display: block !important; }
    
    .astroftbl_ships_table th, .astroftbl_ships_table td { padding: 2px 4px !important; font-size: 9px !important; }
    .astroftbl_ship_input { width: 50px !important; padding: 2px 4px !important; font-size: 10px !important; }
	.fleet-header .btn-hud {
        padding: 3px 6px !important;
        font-size: 8px !important;
        height: auto !important;
        min-height: 0 !important;
        line-height: 1.1 !important;
        margin: 0 !important;
        box-sizing: border-box !important;
        display: inline-block !important;
        vertical-align: middle !important;
    }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: adaptación de la Base de Flotas (estilo Cartas de Héroe) ═══ */
.astroftbl_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.astroftbl_panel{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.aui_hero{background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
	border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45)}
.aui_hero_icon{background:radial-gradient(circle at 30% 25%, #ffd166, #b8860b); color:#2c1c00; border-radius:12px}
.aui_tab{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:999px; font-weight:700; transition:.2s}
.aui_tab:hover{transform:translateY(-2px); border-color:rgba(0,240,255,.5)}
.aui_tab.active{background:rgba(255,122,24,.18); border-color:#ff7a18; color:#fff; box-shadow:0 0 12px rgba(255,122,24,.3)}
.astroftbl_section_title{color:#ffd166; font-weight:800}
.astroftbl_newmission{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.astroftbl_ships_table tr.astroftbl_head th{color:#ffd166}
.astroftbl_ships_table td{border-bottom:1px solid rgba(143,163,200,.16)}
.astroftbl_ship_input{background:#0d1124; border:1px solid rgba(143,163,200,.35); border-radius:8px; color:#eaf2ff}
.astroftbl_counter{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:10px}
.astroftbl_bonus{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
/* v2.7 — los 4 botones de herramientas (Reunir Flotas · Reunir Recursos · Distribuir · Multi-Exped) en 3D */
.astroftbtns_btn{display:inline-flex; align-items:center; gap:6px; font-weight:800; border-radius:10px; transition:.2s;
	background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8); color:#031018;
	box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 3px 0 #0b7290, 0 6px 14px rgba(0,240,255,.3)}
.astroftbtns_btn:hover{transform:translateY(-2px)}
.astroftbtns_gold{background:linear-gradient(180deg,#ffe9a8,#ffd166 55%,#d9a013); color:#2c1c00; box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 3px 0 #8a5c10, 0 6px 14px rgba(255,209,102,.3)}
.astroftbtns_purple{background:linear-gradient(180deg,#d8b4fe,#a855f7 55%,#7c3aed); color:#fff; box-shadow:inset 0 1px 0 rgba(255,255,255,.35), 0 3px 0 #5b21b6, 0 6px 14px rgba(168,85,247,.3)}
.astroftbtns_green{background:linear-gradient(180deg,#a7f3d0,#66ff99 55%,#22c55e); color:#052e12; box-shadow:inset 0 1px 0 rgba(255,255,255,.6), 0 3px 0 #15803d, 0 6px 14px rgba(102,255,153,.3)}
@media (max-width:520px){ .astroftbl_wrap{padding:11px} }
</style>
{/literal}

<div class="astroftbl_wrap">
	<div class="astroftbl_panel">
		<div class="aui_hero">
    <div class="aui_hero_row">
        <div class="aui_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg></div>
        <div class="aui_hero_title">
            <h2>{$LNG.lm_fleet} &mdash; RADAR T&Aacute;CTICO</h2>
            <div class="sub">Flotas en vuelo, expediciones y movimientos en curso</div>
        </div>
    </div>
</div>

		{* ══════════ v6.1 — NAVEGACIÓN ENTRE LAS SECCIONES DE FLOTA ══════════
		   La misma barra que en el Hangar: desde aquí también se puede
		   saltar a Hangar, Defensas o Simulador con un click. *}
		<div class="aui_tabs">
			<a href="game.php?page=shipyard" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg> Hangar</a>
			<a href="game.php?page=shipyard&amp;mode=defense" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg> Defensas</a>
			<a href="game.php?page=fleetTable" class="aui_tab active"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg> Base de flotas</a>
			<a href="game.php?page=battleSimulator" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Simulador</a>
		</div>

		<div class="astroftbl_counters">
			<div class="astroftbl_counter"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$LNG.fl_fleets} <b>{$activeFleetSlots} / {$maxFleetSlots}</b></div>
			<div class="astroftbl_counter astroftbl_exp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m10 13-5-2.2L11 2l5 2.2z"/><path d="m11.8 6.5 3.4 1.5-2.3 4-3.4-1.5z"/><path d="m12.5 12.5-4 8"/><path d="m14.5 15.5 4 6"/></svg> {$LNG.fl_expeditions} <b>{$activeExpedition} / {$maxExpedition}</b></div>
		</div>

		{foreach name=FlyingFleets item=FlyingFleetRow from=$FlyingFleetList}
			{assign var="missionColorClass" value="mission-default"}
			{* v7.28: DIBUJOS POR CODIGO — la nave del radar es un COHETE SVG
			   dibujado en la plantilla (color según la misión) y los nodos
			   planeta/luna/asteroide se DIBUJAN con CSS. Sin imagenes
			   externas ni emojis, como pide el propietario. *}

			{* Lógica de Iconos y Colores Personalizados *}
			{if $FlyingFleetRow.is_incoming}
				{assign var="missionColorClass" value="mission-attack"}
			{elseif $FlyingFleetRow.mission == 15}
				{assign var="missionColorClass" value="mission-expedition"}
			{elseif $FlyingFleetRow.mission == 3}
				{assign var="missionColorClass" value="mission-transport"}
			{elseif $FlyingFleetRow.mission == 6}
				{assign var="missionColorClass" value="mission-espionage"}
			{elseif $FlyingFleetRow.mission == 4}
				{assign var="missionColorClass" value="mission-deploy"}
			{elseif $FlyingFleetRow.mission == 1 || $FlyingFleetRow.mission == 2 || ($FlyingFleetRow.mission >= 20 && $FlyingFleetRow.mission <= 23)}
				{assign var="missionColorClass" value="mission-attack"}
			{/if}

			{* Si es vuelta, forzamos la nave de regreso *}
			{if $FlyingFleetRow.state == 1}
				{assign var="fase" value="VUELTA"}
			{else}
				{assign var="fase" value="IDA"}
			{/if}

			{* v7.28: nodos dibujados por CSS (clases): luna/asteroide/planeta *}
			{assign var="startCls" value=""}
			{if isset($FlyingFleetRow.start_type) && $FlyingFleetRow.start_type == 3}{assign var="startCls" value="moon"}{/if}
			{if $FlyingFleetRow.mission == 15}
				{assign var="destCls" value="asteroid"}
			{elseif isset($FlyingFleetRow.end_type) && $FlyingFleetRow.end_type == 3}
				{assign var="destCls" value="moon"}
			{elseif isset($FlyingFleetRow.end_type) && $FlyingFleetRow.end_type == 2}
				{assign var="destCls" value="asteroid"}
			{else}
				{assign var="destCls" value=""}
			{/if}

			<div class="fleet-card {$missionColorClass}">
				<div class="fleet-header">
					{* AQUÍ APLICAMOS EL COLOR DINÁMICO *}
					<div class="fleet-mission">{$FlyingFleetRow.mission_label} ({$fase})</div>
					<div>
						{if !$isVacation && $FlyingFleetRow.state != 1 && !$FlyingFleetRow.is_incoming}
							<form action="game.php?page=fleetTable&amp;action=sendfleetback" method="post" style="display:inline;">
								<input name="fleetID" value="{$FlyingFleetRow.id}" type="hidden">
								<button type="submit" class="btn-hud danger">VIRAR</button>
							</form>
							{if $FlyingFleetRow.mission == 1}
							<form action="game.php?page=fleetTable&amp;action=acs" method="post" style="display:inline;">
								<input name="fleetID" value="{$FlyingFleetRow.id}" type="hidden">
								<button type="submit" class="btn-hud purple">SAC</button>
							</form>
							{/if}
						{/if}
					</div>
				</div>

				<div class="fleet-radar">
					<div class="planet-node start-node">
						<span class="planet-icon planet-img {$startCls}"></span>
						<span class="planet-name">Origen</span>
						<span class="planet-coords">[{$FlyingFleetRow.startGalaxy}:{$FlyingFleetRow.startSystem}:{$FlyingFleetRow.startPlanet}]</span>
					</div>

					<div class="radar-track-container">
						<div class="radar-line"></div>
						{* v7.29 — estela luminosa que sigue a la nave por la línea *}
						<div class="radar-trail" id="trail_{$smarty.foreach.FlyingFleets.iteration}"></div>

						<div class="planet-node center-node">
							<span class="planet-icon planet-img {$destCls}"></span>
							<span class="planet-name">Destino</span>
							<span class="planet-coords">[{$FlyingFleetRow.endGalaxy}:{$FlyingFleetRow.endSystem}:{$FlyingFleetRow.endPlanet}]</span>
						</div>

						<div class="planet-node end-node">
							<span class="planet-icon planet-img {$startCls}"></span>
							<span class="planet-name">Retorno</span>
							<span class="planet-coords">[{$FlyingFleetRow.startGalaxy}:{$FlyingFleetRow.startSystem}:{$FlyingFleetRow.startPlanet}]</span>
						</div>

						<div class="traveler-container" id="traveler_{$smarty.foreach.FlyingFleets.iteration}"
							 data-fleet-id="{$FlyingFleetRow.id}"
							 data-fleet-end-time="{$FlyingFleetRow.returntime}"
							 data-fleet-total-time="{$FlyingFleetRow.resttime}"
							 data-fleet-start-ts="{$FlyingFleetRow.startts}"
							 data-fleet-end-ts="{$FlyingFleetRow.endts}"
							 data-fleet-state="{$FlyingFleetRow.state}">

							<div class="traveler-ship"><svg class="cohete-svg" viewBox="0 0 24 24" aria-hidden="true"><path class="cohete-flama" d="M11.2 13.5 L10.2 20 L12 18.2 L13.8 20 L12.8 13.5 Z"/><path class="cohete-flama2" d="M11.6 13.5 L11 17.5 L12 16.4 L13 17.5 L12.4 13.5 Z"/><path class="cohete-aleta" d="M8.4 10.2 L5.2 14.6 L8.6 13.4 Z"/><path class="cohete-aleta" d="M15.6 10.2 L18.8 14.6 L15.4 13.4 Z"/><path class="cohete-cuerpo" d="M12 1.5 C15.2 4.6 16.4 8.6 16.4 12.2 C16.4 13.2 16.2 14 15.9 14.6 L8.1 14.6 C7.8 14 7.6 13.2 7.6 12.2 C7.6 8.6 8.8 4.6 12 1.5 Z"/><path class="cohete-tip" d="M12 1.5 C13.6 3 14.7 4.6 15.4 6.4 L8.6 6.4 C9.3 4.6 10.4 3 12 1.5 Z"/><circle class="cohete-ventana" cx="12" cy="9.4" r="1.7"/></svg></div>
							<div class="traveler-timer" id="timer_{$smarty.foreach.FlyingFleets.iteration}">
								{pretty_fly_time({$FlyingFleetRow.resttime})}
							</div>

							<!-- TOOLTIP PERSONALIZADO (Desglose) -->
							<div class="hud-tooltip">
								<div class="tooltip-title">Información de Flota</div>
								
								{* AQUÍ SE MUESTRA EL DESGLOSE DE NAVES *}
								{if isset($FlyingFleetRow.ships_array) && $FlyingFleetRow.ships_array|@count > 0}
									{foreach $FlyingFleetRow.ships_array as $shipId => $count}
										{if $count > 0}
											<div class="tooltip-row">
												<span>{$LNG.tech[$shipId]}:</span>
												<span>{$count|number}</span>
											</div>
										{/if}
									{/foreach}
								{else}
									<div class="tooltip-row">
										<span>Total Naves:</span>
										<span>{$FlyingFleetRow.amount|number}</span>
									</div>
								{/if}

								{* RECURSOS *}
								{if isset($FlyingFleetRow.fleet_resource_metal) && ($FlyingFleetRow.fleet_resource_metal > 0 || $FlyingFleetRow.fleet_resource_crystal > 0 || $FlyingFleetRow.fleet_resource_deuterium > 0)}
									<div class="tooltip-section-title">Recursos</div>
									{if $FlyingFleetRow.fleet_resource_metal > 0}
									<div class="tooltip-row"><span>Metal:</span><span style="color:var(--accent-cyan);">{$FlyingFleetRow.fleet_resource_metal|number}</span></div>
									{/if}
									{if $FlyingFleetRow.fleet_resource_crystal > 0}
									<div class="tooltip-row"><span>Cristal:</span><span style="color:var(--accent-cyan);">{$FlyingFleetRow.fleet_resource_crystal|number}</span></div>
									{/if}
									{if $FlyingFleetRow.fleet_resource_deuterium > 0}
									<div class="tooltip-row"><span>Deuterio:</span><span style="color:var(--accent-cyan);">{$FlyingFleetRow.fleet_resource_deuterium|number}</span></div>
									{/if}
								{/if}
							</div>

						</div>
					</div>
				</div>
			</div>
		{foreachelse}
			<div style="text-align: center; color: var(--text-muted); padding: 30px; border: 1px dashed var(--border-color); border-radius: 8px;">
				[ NO HAY FLOTAS EN VUELO ]
			</div>
		{/foreach}

		<div class="astroftbtns_zone">
			<a href="game.php?page=fleettools&amp;tab=reunir-flotas" class="astroftbtns_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Reunir Flotas</a>
			<a href="game.php?page=fleettools&amp;tab=reunir-recursos" class="astroftbtns_btn astroftbtns_gold"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Reunir Recursos</a>
			<a href="game.php?page=fleettools&amp;tab=distribuir" class="astroftbtns_btn astroftbtns_purple"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.5 9a9 9 0 0 1 14.9-3.4L23 10"/><path d="M1 14l4.6 4.4A9 9 0 0 0 20.5 15"/></svg> Distribuir</a>
			<a href="game.php?page=fleettools&amp;tab=multi-exped" class="astroftbtns_btn astroftbtns_green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg> Multi-Exped</a>
		</div>

		<form action="?page=fleetStep1" method="post">
			<input type="hidden" name="galaxy" value="{$targetGalaxy}">
			<input type="hidden" name="system" value="{$targetSystem}">
			<input type="hidden" name="planet" value="{$targetPlanet}">
			<input type="hidden" name="type" value="{$targetType}">
			<input type="hidden" name="target_mission" value="{$targetMission}">

			<div class="astroftbl_newmission">
				<span class="astroftbl_section_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$LNG.fl_new_mission_title}</span>

				{if count($FleetsOnPlanet) > 0}
				<table class="astroftbl_ships_table">
					<tr class="astroftbl_head">
						<th>{$LNG.fl_ship_type}</th>
						<th>{$LNG.fl_ship_available}</th>
						<th>-</th>
						<th>-</th>
					</tr>
					{foreach $FleetsOnPlanet as $FleetRow}
					{assign var="shipId" value=$FleetRow.id}
					{assign var="shipName" value=$LNG.tech[$shipId]}
					<tr>
						<td>{$shipName}</td>
						<td id="ship{$shipId}_value" class="astroftbl_shipcount">{$FleetRow.count|number}</td>
						{if $FleetRow.speed != 0}
						<td><a href="javascript:maxShip('ship{$shipId}');" class="astroftbl_link_btn">{$LNG.fl_max}</a></td>
						<td><input name="ship{$shipId}" id="ship{$shipId}_input" size="10" value="0" class="astroftbl_ship_input"></td>
						{else}
						<td>&nbsp;</td>
						<td>&nbsp;</td>
						{/if}
					</tr>
					{/foreach}
					<tr>
						<td colspan="2"><a href="javascript:noShips();" class="astroftbl_link_btn red">{$LNG.fl_remove_all_ships}</a></td>
						<td colspan="2" style="text-align: right;"><a href="javascript:maxShips();" class="astroftbl_link_btn">{$LNG.fl_select_all_ships}</a></td>
					</tr>
				</table>
				{else}
				<div style="color: #ef4444; text-align: center; padding: 10px;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> {$LNG.fl_no_ships}</div>
				{/if}

				{if $maxFleetSlots != $activeFleetSlots}
				<div class="astroftbl_submit_row">
					<input type="submit" value="{$LNG.fl_continue}" class="astroftbl_submit">
				</div>
				{/if}
			</div>
		</form>

		<div class="astroftbl_bonus">
			<span class="astroftbl_bonus_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$LNG.fl_bonus}</span>
			<table class="astroftbl_bonus_table">
				<tr>
					<th>{$LNG.fl_bonus_attack}</th>
					<th>{$LNG.fl_bonus_defensive}</th>
					<th>{$LNG.fl_bonus_shield}</th>
				</tr>
				<tr>
					<td>+{$bonusAttack} %</td>
					<td>+{$bonusDefensive} %</td>
					<td>+{$bonusShield} %</td>
				</tr>
				<tr>
					<th>{$LNG.tech.115}</th>
					<th>{$LNG.tech.117}</th>
					<th>{$LNG.tech.118}</th>
				</tr>
				<tr>
					<td>+{$bonusCombustion} %</td>
					<td>+{$bonusImpulse} %</td>
					<td>+{$bonusHyperspace} %</td>
				</tr>
			</table>
		</div>
	</div>
</div>

{/block}

{block name="script" append}
<script src="scripts/game/fleetTable.js"></script>

{literal}
<script>
document.addEventListener("DOMContentLoaded", function() {
    var travelers = document.querySelectorAll('.traveler-container');
    if (travelers.length === 0) return;

    var pageLoadTime = Math.floor(Date.now() / 1000);
    var reloading = false;

    // --- SISTEMA ANTI-BUCLE ---
    function getReloadedList() {
        try { return JSON.parse(sessionStorage.getItem('fleet_reloaded_et') || '[]'); }
        catch (e) { return []; }
    }
    function markReloaded(id) {
        var arr = getReloadedList();
        if (arr.indexOf(id) === -1) {
            arr.push(id);
            try { sessionStorage.setItem('fleet_reloaded_et', JSON.stringify(arr)); } catch (e) {}
        }
    }
    function wasReloaded(id) {
        return getReloadedList().indexOf(id) !== -1;
    }
    // --------------------------

    function updateRadar() {
        if (reloading) return;
        var now = Math.floor(Date.now() / 1000);
        var shouldReload = false;

        travelers.forEach(function(traveler) {
            var endTime = parseInt(traveler.getAttribute('data-fleet-end-time'), 10);
            var totalTime = parseInt(traveler.getAttribute('data-fleet-total-time'), 10);
            var state = parseInt(traveler.getAttribute('data-fleet-state'), 10);
            var fleetId = traveler.getAttribute('data-fleet-id');
            
            var index = traveler.id.replace('traveler_', '');
            var timerEl = document.getElementById('timer_' + index);
            var trailEl = document.getElementById('trail_' + index);

            if (isNaN(endTime) || endTime === 0) {
                if (!isNaN(totalTime) && totalTime > 0) {
                    endTime = pageLoadTime + totalTime;
                    traveler.setAttribute('data-fleet-end-time', endTime);
                } else {
                    return;
                }
            }

            var left = endTime - now;
            var percent = 0;

            /* v7.29 — PROGRESO REAL con timestamps del servidor (estable
               entre recargas): IDA va de ORIGEN (3%) a la MITAD (50%) y la
               VUELTA de la MITAD (50%) al planeta del FINAL (100%). Tras
               virar el motor intercambia start/end, así que la misma
               pareja de timestamps sirve para ambas fases. Fallback al
               método anterior si faltan datos. */
            var startTs = parseInt(traveler.getAttribute('data-fleet-start-ts'), 10);
            var endTs = parseInt(traveler.getAttribute('data-fleet-end-ts'), 10);
            var progresoReal = false;
            if (!isNaN(startTs) && !isNaN(endTs) && endTs > startTs && now >= startTs) {
                var pr = (now - startTs) / (endTs - startTs);
                if (pr < 0) pr = 0;
                if (pr > 1) pr = 1;
                if (state === 0)      percent = 3 + pr * 47;   /* ORIGEN → MITAD */
                else if (state === 1) percent = 50 + pr * 50;  /* MITAD → FINAL */
                else                  percent = 50;           /* en órbita/espera */
                progresoReal = true;
            } else if (!isNaN(totalTime) && totalTime > 0) {
                var progress = (totalTime - left) / totalTime;
                if (progress < 0) progress = 0;
                if (progress > 1) progress = 1;
                if (state === 0) {
                    percent = 3 + (progress * 47);
                    if (percent < 3) percent = 3;
                    if (percent > 50) percent = 50;
                } else {
                    percent = 50 + (progress * 50);
                    if (percent < 50) percent = 50;
                    if (percent > 100) percent = 100;
                }
            } else {
                percent = (state === 0) ? 3 : 50;
            }

            /* estela luminosa detrás de la nave */
            if (trailEl) {
                trailEl.style.left = '3%';
                trailEl.style.width = Math.max(0, percent - 3) + '%';
            }

            traveler.style.left = percent + '%';

            if (left <= 0) {
                if (!wasReloaded(fleetId)) {
                    // Primera vez que llega a 0: Recargar
                    if (timerEl) timerEl.textContent = '00:00:00';
                    traveler.style.left = (state === 0) ? '50%' : '100%';
                    markReloaded(fleetId);
                    shouldReload = true;
                } else {
                    // Ya recargamos y sigue en 0: Mostrar Procesando...
                    if (timerEl) {
                        timerEl.textContent = 'Procesando...';
                        timerEl.style.color = '#ef4444'; // Color rojo
                        timerEl.style.borderColor = '#ef4444';
                    }
                    traveler.style.left = (state === 0) ? '50%' : '100%';
                }
            } else {
                if (timerEl) {
                    var h = Math.floor(left / 3600);
                    var m = Math.floor((left % 3600) / 60);
                    var s = left % 60;
                    timerEl.textContent = (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
                    // Restaurar estilos por si acaso
                    timerEl.style.color = '';
                    timerEl.style.borderColor = '';
                }
            }
        });

        if (shouldReload && !reloading) {
            reloading = true;
            setTimeout(function() { window.location.reload(); }, 1500);
        }
    }

    updateRadar();
    setInterval(updateRadar, 1000);
});
</script>
{/literal}
</div>

{/block}