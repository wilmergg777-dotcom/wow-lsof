{block name="title" prepend}{$LNG.lm_battlesim}{/block}
{block name="content"}

{* ============================================================
   ASTROIO BATTLE SIMULATOR v3.4 — Estilo Xnova (glassmorphism)
   Prefijo CSS: .astrobs_
   Acento del módulo: Rojo (#ef4444)
   FIX v3.4:
     - Se integra selector de Clima.
     - Se mantienen intactos todos los names y sections.
   ============================================================ *}

<style>
/* ====== Variables globales ====== */
:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(15, 23, 42, 0.75);
    --bg-card-solid: rgba(15, 23, 42, 0.85);
    --bg-inner:      rgba(0, 0, 0, 0.35);
    --border-color:  #1e293b;
    --text-main:     #cbd5e1;
    --text-muted:    #94a3b8;
    --text-title:    #ffffff;
    --accent-blue:   #3b82f6;
    --accent-cyan:   #00e0ff;
    --accent-purple: #8b5cf6;
    --accent-gold:   #fbbf24;
    --accent-green:  #4aff88;
    --accent-red:    #ef4444;
}

/* ====== Wrapper ====== */
.astrobs_wrap {
    width: 100%;
    padding: 15px;
    box-sizing: border-box;
}

/* ====== Panel principal ====== */
.astrobs_panel {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    padding: 15px;
    color: var(--text-main);
    max-width: 1050px;
    margin: 0 auto;
    font-family: 'Segoe UI', Roboto, sans-serif;
}

/* ====== Header (acento rojo) ====== */
.astrobs_header {
    text-align: center;
    color: #ffffff;
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 6px 0 10px 0;
    text-shadow: 0 0 14px rgba(239, 68, 68, 0.5);
    border-bottom: 1px solid var(--border-color);
    margin-bottom: 14px;
}

/* ====== Steal row (glassmorphism) ====== */
.astrobs_steal_row {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 10px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 14px;
    font-size: 11.5px;
    transition: 0.2s ease;
}
.astrobs_steal_row:hover {
    border-color: rgba(0, 204, 255, 0.3);
}
.astrobs_steal_row label {
    color: #ffaa33;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-size: 11px;
}
.astrobs_steal_item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    color: var(--text-muted);
    font-weight: 600;
}

/* ====== Inputs ====== */
.astrobs_input {
    width: 90px;
    padding: 6px 10px;
    background: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(0, 204, 255, 0.35);
    border-radius: 8px;
    color: #ffffff;
    font-family: 'Courier New', monospace;
    font-weight: 700;
    font-size: 12px;
    outline: none;
    transition: 0.25s ease;
    text-align: right;
    box-sizing: border-box;
}
.astrobs_input:focus {
    border-color: #00ccff;
    box-shadow: 0 0 12px rgba(0, 204, 255, 0.5);
    background: rgba(0, 0, 0, 0.65);
    transform: translateY(-1px);
}

/* ====== Botón añadir ACS slot ====== */
.astrobs_add_btn {
    display: inline-block;
    padding: 8px 20px;
    background: linear-gradient(135deg, rgba(10, 95, 138, 0.9), rgba(0, 168, 216, 0.9));
    border: 1px solid #00ccff;
    border-radius: 8px;
    color: #ffffff;
    font-weight: 800;
    font-size: 11.5px;
    cursor: pointer;
    transition: 0.25s ease;
    letter-spacing: 1px;
    font-family: inherit;
    box-shadow: 0 3px 10px rgba(0, 168, 216, 0.4);
    text-transform: uppercase;
    margin-bottom: 12px;
}
.astrobs_add_btn:hover {
    background: linear-gradient(135deg, rgba(0, 168, 216, 0.95), rgba(0, 224, 255, 0.95));
    box-shadow: 0 0 16px rgba(0, 224, 255, 0.6);
    transform: translateY(-2px);
}
.astrobs_add_btn:active {
    transform: translateY(0);
}

/* ====== Tabs (jQuery UI) ====== */
#tabs {
    background: transparent;
    border: none;
    padding: 0;
    margin-top: 6px;
}

#tabs ul {
    list-style: none;
    padding: 0;
    margin: 0 0 10px 0;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    border-bottom: 1px solid rgba(0, 204, 255, 0.15);
    padding-bottom: 8px;
}
#tabs ul li { margin: 0; padding: 0; }
#tabs ul li a {
    display: inline-block;
    padding: 8px 18px;
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 8px;
    color: var(--text-muted);
    font-weight: 800;
    font-size: 11.5px;
    text-decoration: none;
    letter-spacing: 0.8px;
    transition: 0.25s ease;
    text-transform: uppercase;
    cursor: pointer;
}
#tabs ul li a:hover {
    background: rgba(0, 204, 255, 0.1);
    color: #00e0ff;
    border-color: rgba(0, 204, 255, 0.5);
    transform: translateY(-1px);
}
#tabs ul li.ui-tabs-active a,
#tabs ul li.ui-state-active a,
#tabs ul li a.ui-state-active {
    background: linear-gradient(135deg, rgba(10, 95, 138, 0.9), rgba(0, 168, 216, 0.9));
    color: #ffffff;
    border-color: #00e0ff;
    box-shadow: 0 4px 14px rgba(0, 168, 216, 0.5);
}

#tabs > div {
    background: transparent;
    border: none;
    padding: 0;
    color: var(--text-main);
}

/* ====== Columnas Atacante / Defensor ====== */
.astrobs_columns {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-bottom: 14px;
}

.astrobs_col {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    overflow: hidden;
    transition: 0.2s ease;
}
.astrobs_col:hover {
    border-color: rgba(0, 204, 255, 0.3);
}

/* Columna Atacante (roja) */
.astrobs_col--att { border-color: rgba(239, 68, 68, 0.4); }
.astrobs_col--att:hover { border-color: rgba(239, 68, 68, 0.6); }
.astrobs_col--att .astrobs_col_header {
    background: linear-gradient(135deg, rgba(74, 13, 30, 0.9), rgba(138, 21, 56, 0.9));
    border-bottom: 1px solid var(--accent-red);
    color: #ffffff;
    text-shadow: 0 0 12px rgba(239, 68, 68, 0.6);
}
.astrobs_col--att .astrobs_tech_header,
.astrobs_col--att .astrobs_ships_header {
    color: #ff4488;
    border-bottom-color: rgba(255, 68, 136, 0.3);
}

/* Columna Defensor (cyan) */
.astrobs_col--def { border-color: rgba(0, 224, 255, 0.4); }
.astrobs_col--def:hover { border-color: rgba(0, 224, 255, 0.6); }
.astrobs_col--def .astrobs_col_header {
    background: linear-gradient(135deg, rgba(10, 58, 82, 0.9), rgba(10, 95, 138, 0.9));
    border-bottom: 1px solid var(--accent-cyan);
    color: #ffffff;
    text-shadow: 0 0 12px rgba(0, 224, 255, 0.6);
}
.astrobs_col--def .astrobs_tech_header,
.astrobs_col--def .astrobs_ships_header {
    color: #00e0ff;
    border-bottom-color: rgba(0, 224, 255, 0.3);
}

.astrobs_col_header {
    padding: 10px 14px;
    font-size: 13.5px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    text-align: center;
}

.astrobs_col_body {
    padding: 12px 14px;
}

.astrobs_tech_header,
.astrobs_ships_header {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 6px 0 5px 0;
    margin-bottom: 8px;
    border-bottom: 1px solid;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

/* ====== Filas de elemento ====== */
.astrobs_row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 0;
    font-size: 11.5px;
    gap: 8px;
    border-bottom: 1px solid rgba(30, 41, 59, 0.5);
}
.astrobs_row:last-child { border-bottom: none; }

.astrobs_row_name {
    color: var(--text-muted);
    font-weight: 600;
    flex: 1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    font-size: 11.5px;
}

/* ====== Botones reset pequeños ====== */
.astrobs_reset_mini {
    padding: 4px 10px;
    background: rgba(255, 68, 136, 0.1);
    border: 1px solid rgba(255, 68, 136, 0.4);
    border-radius: 6px;
    color: #ff4488;
    font-size: 9.5px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    transition: 0.25s ease;
}
.astrobs_reset_mini:hover {
    background: rgba(255, 68, 136, 0.25);
    color: #ffffff;
    box-shadow: 0 0 8px rgba(255, 68, 136, 0.5);
    transform: translateY(-1px);
}

/* ====== Botones submit / reset ====== */
.astrobs_submit_row {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding-top: 14px;
    margin-top: 10px;
    border-top: 1px solid rgba(0, 204, 255, 0.15);
}

.astrobs_submit_btn {
    display: inline-block;
    padding: 11px 34px;
    background: linear-gradient(135deg, rgba(10, 95, 138, 0.9) 0%, rgba(0, 168, 216, 0.9) 100%);
    border: 1px solid #00e0ff;
    border-radius: 8px;
    color: #ffffff;
    font-weight: 800;
    font-size: 12.5px;
    cursor: pointer;
    transition: 0.25s ease;
    letter-spacing: 1.2px;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
    font-family: inherit;
    box-shadow: 0 4px 14px rgba(0, 168, 216, 0.45);
    text-transform: uppercase;
}
.astrobs_submit_btn:hover {
    background: linear-gradient(135deg, rgba(0, 168, 216, 0.95) 0%, rgba(0, 224, 255, 0.95) 100%);
    box-shadow: 0 6px 20px rgba(0, 224, 255, 0.7);
    transform: translateY(-2px);
}
.astrobs_submit_btn:active {
    transform: translateY(0);
}

.astrobs_reset_btn {
    display: inline-block;
    padding: 11px 26px;
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 8px;
    color: var(--text-muted);
    font-weight: 800;
    font-size: 12.5px;
    cursor: pointer;
    transition: 0.25s ease;
    letter-spacing: 1.2px;
    font-family: inherit;
    text-transform: uppercase;
}
.astrobs_reset_btn:hover {
    background: rgba(255, 68, 136, 0.1);
    border-color: #ff4488;
    color: #ff4488;
    box-shadow: 0 0 12px rgba(255, 68, 136, 0.5);
    transform: translateY(-2px);
}

/* ====== Fila de espera ====== */
.astrobs_wait {
    text-align: center;
    padding: 16px;
    background: rgba(255, 170, 51, 0.08);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 170, 51, 0.4);
    border-radius: 10px;
    color: #ffaa33;
    font-weight: 800;
    font-size: 12.5px;
    margin-top: 10px;
    letter-spacing: 0.6px;
    text-shadow: 0 0 8px rgba(255, 170, 51, 0.5);
}

/* ====== Responsive ====== */
@media (max-width: 900px) {
    .astrobs_wrap { padding: 10px; }
    .astrobs_panel { padding: 12px; }
    .astrobs_columns { grid-template-columns: 1fr; gap: 10px; }
    .astrobs_submit_btn,
    .astrobs_reset_btn {
        width: 100%;
        padding: 11px 18px;
    }
    .astrobs_submit_row { flex-direction: column-reverse; }
    .astrobs_input { width: 80px; font-size: 11.5px; }
    .astrobs_header { font-size: 14px; }
    .astrobs_col_header { font-size: 12px; padding: 8px 10px; }
    .astrobs_row { font-size: 11px; }
    .astrobs_row_name { font-size: 11px; }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: adaptación del Simulador de Batalla (estilo Cartas de Héroe) ═══ */
.astrobs_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.astrobs_panel{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.aui_tab{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:999px; font-weight:700; transition:.2s}
.aui_tab:hover{transform:translateY(-2px); border-color:rgba(0,240,255,.5)}
.aui_tab.active{background:rgba(255,122,24,.18); border-color:#ff7a18; color:#fff; box-shadow:0 0 12px rgba(255,122,24,.3)}
.astrobs_header{color:#eaf2ff}
.astrobs_columns{gap:12px}
.astrobs_col{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.astrobs_col_header{color:#ffd166; font-weight:800; border-bottom:1px solid rgba(143,163,200,.3)}
.astrobs_row{border-bottom:1px solid rgba(143,163,200,.14)}
.astrobs_row_name{color:#cbd5e1}
.astrobs_ships_header{color:#ffd166; font-weight:800}
.astrobs_input{background:#0d1124; border:1px solid rgba(143,163,200,.35); border-radius:8px; color:#eaf2ff}
.astrobs_steal_row{border-bottom:1px solid rgba(143,163,200,.14)}
.astrobs_add_btn{background:linear-gradient(180deg,#a7f3d0,#66ff99 55%,#22c55e); color:#052e12; font-weight:800;
	border-radius:10px; box-shadow:inset 0 1px 0 rgba(255,255,255,.6), 0 3px 0 #15803d, 0 6px 14px rgba(102,255,153,.3); transition:.2s}
.astrobs_add_btn:hover{transform:translateY(-2px)}
.astrobs_reset_btn{background:linear-gradient(180deg,#fecdd3,#fb7185 55%,#e11d48); color:#fff; font-weight:800;
	border-radius:10px; box-shadow:inset 0 1px 0 rgba(255,255,255,.35), 0 3px 0 #9f1239, 0 6px 14px rgba(251,113,133,.3); transition:.2s}
.astrobs_reset_btn:hover{transform:translateY(-2px)}
@media (max-width:520px){ .astrobs_wrap{padding:11px} }
</style>
{/literal}

<div class="astrobs_wrap">

    {* ══════════ v6.1 — NAVEGACIÓN ENTRE LAS SECCIONES DE FLOTA ══════════
       La misma barra que en el Hangar y la Base de flotas: desde el
       simulador también se salta a Hangar, Defensas o Base de flotas. *}
    <div class="aui_tabs">
        <a href="game.php?page=shipyard" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg> Hangar</a>
        <a href="game.php?page=shipyard&amp;mode=defense" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg> Defensas</a>
        <a href="game.php?page=fleetTable" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg> Base de flotas</a>
        <a href="game.php?page=battleSimulator" class="aui_tab active"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Simulador</a>
    </div>

    <div class="astrobs_panel">

        <div class="astrobs_header"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$LNG.lm_battlesim}</div>

        <form id="form" name="battlesim">
            <input type="hidden" name="slots" id="slots" value="{$Slots + 1}">

            {* ============ SELECTOR DE CLIMA (NUEVO) ============ *}
            <div class="astrobs_steal_row" style="border-color: rgba(0, 224, 255, 0.4);">
                <label style="color: #00e0ff;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 15a4.5 4.5 0 0 0 0-9 6 6 0 0 0-11.4 1.7A4 4 0 0 0 5.5 15z"/><path d="M8 19l-1 2.5M12 19l-1 2.5M16 19l-1 2.5"/></svg> {$LNG.tech.0|default:'Clima'}:</label>
                <select name="clima_id" id="clima_id" class="astrobs_input" style="width: 300px; text-align: left; padding: 6px 10px;">
                    <option value="0">Sin clima (Normal)</option>
                    {foreach $climasList as $clima}
                        <option value="{$clima.id}" {if $clima.id == $climaId}selected{/if}>
                            {if $clima.clave == 'despejado'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg> Cielo Despejado
                            {elseif $clima.clave == 'brisa_solar'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="3"/><path d="M8 2.5v1.5M2.5 8H4M4.2 4.2 3.2 3.2M11.8 4.2l1-1"/><path d="M13.5 20a4 4 0 0 1 0-8 5 5 0 0 1 9.4 1.5A3.5 3.5 0 0 1 21.5 20z"/></svg> Brisa Solar
                            {elseif $clima.clave == 'viento_estelar'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 4 13c0-5 4-9 10-10 3 6 2 12-3 17z"/><path d="M4 21c3-5 7-9 12-12"/></svg> Viento Estelar Suave
                            {elseif $clima.clave == 'cristalino'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8L21.5 17.5l-1.8.7L19 20l-.7-1.8L16.5 17.5l1.8-.7z"/></svg> Cielo Cristalino
                            {elseif $clima.clave == 'niebla'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18M6 12h13M4 16h15M8 20h9"/></svg> Niebla Densísima
                            {elseif $clima.clave == 'tormenta_solar'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Tormenta Solar
                            {elseif $clima.clave == 'meteoros'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="15.5" cy="15.5" r="4.5"/><path d="M12 12 3 3"/><path d="M10 15H6M12.5 18.5 10 21M15 11V7M18 9l3-3"/></svg> Lluvia de Meteoros
                            {elseif $clima.clave == 'nebulosa'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Nebulosa Mineral
                            {elseif $clima.clave == 'plasma'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg> Nube de Plasma
                            {elseif $clima.clave == 'eclipse'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 3v18"/></svg> Eclipse Solar
                            {elseif $clima.clave == 'campo_mag'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 12a3 3 0 1 1 3 3 6 6 0 1 1-6-6 9 9 0 0 1 9 9"/></svg> Campo Magnético
                            {elseif $clima.clave == 'aurora'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Aurora Cósmica
                            {elseif $clima.clave == 'agujero'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="13" rx="8" ry="4"/><path d="M4 13c0 2.6 3.6 4.5 8 4.5s8-1.9 8-4.5"/></svg> Agujero de Gusano
                            {elseif $clima.clave == 'singularidad'}<svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#111827"/></svg> Singularidad
                            {else}{$clima.nombre}{/if}
                            
                            {if $clima.factor_ataque != 1} (Atk: {if $clima.factor_ataque > 1}+{/if}{math equation="round((x-1)*100)" x=$clima.factor_ataque}%){/if}
                            {if $clima.factor_defensa != 1} (Def: {if $clima.factor_defensa > 1}+{/if}{math equation="round((x-1)*100)" x=$clima.factor_defensa}%){/if}
                        </option>
                    {/foreach}
                </select>
            </div>

            {* ============ RECURSOS ROBADOS (STEAL) ============ *}
            <div class="astrobs_steal_row">
                <label><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> {$LNG.bs_steal}</label>
                <span class="astrobs_steal_item">
                    {$LNG.tech.901}:
                    <input type="text" size="10" value="{if isset($battleinput.0.1.901)}{$battleinput.0.1.901}{else}0{/if}" name="battleinput[0][1][901]" class="astrobs_input">
                </span>
                <span class="astrobs_steal_item">
                    {$LNG.tech.902}:
                    <input type="text" size="10" value="{if isset($battleinput.0.1.902)}{$battleinput.0.1.902}{else}0{/if}" name="battleinput[0][1][902]" class="astrobs_input">
                </span>
                <span class="astrobs_steal_item">
                    {$LNG.tech.903}:
                    <input type="text" size="10" value="{if isset($battleinput.0.1.903)}{$battleinput.0.1.903}{else}0{/if}" name="battleinput[0][1][903]" class="astrobs_input">
                </span>
                {* ASTROIO v2.4.12 — Recursos nuevos (norio / germanio) del defensor *}
                <span class="astrobs_steal_item">
                    {$LNG.tech.932}:
                    <input type="text" size="10" value="{if isset($battleinput.0.1.932)}{$battleinput.0.1.932}{else}0{/if}" name="battleinput[0][1][932]" class="astrobs_input">
                </span>
                <span class="astrobs_steal_item">
                    {$LNG.tech.933}:
                    <input type="text" size="10" value="{if isset($battleinput.0.1.933)}{$battleinput.0.1.933}{else}0{/if}" name="battleinput[0][1][933]" class="astrobs_input">
                </span>
            </div>

            {* ============ BOTÓN AÑADIR SLOT ============ *}
            <div>
                <input type="button" onClick="return add();" value="+ {$LNG.bs_add_acs_slot}" class="astrobs_add_btn">
            </div>

            {* ============ TABS (jQuery UI) ============ *}
            <div class="astrobs_tabs">
                <div id="tabs">
                    <ul>
                        {section name=tab start=0 loop=$Slots}
                            <li><a href="#tabs-{$smarty.section.tab.index}">{$LNG.bs_acs_slot} {$smarty.section.tab.index + 1}</a></li>
                        {/section}
                    </ul>

                    {section name=content start=0 loop=$Slots}
                    <div id="tabs-{$smarty.section.content.index}">

                        <div class="astrobs_columns">

                            {* ══════════════════════════════════════════
                               COLUMNA ATACANTE
                               ══════════════════════════════════════════ *}
                            <div class="astrobs_col astrobs_col--att">

                                <div class="astrobs_col_header"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$LNG.bs_atter}</div>

                                <div class="astrobs_col_body">

                                    {* ── Tecnologías ── *}
                                    <div class="astrobs_tech_header">
                                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg> {$LNG.bs_techno}</span>
                                        <button type="button" class="reset astrobs_reset_mini">{$LNG.bs_reset}</button>
                                    </div>

                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.109}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.0.109)}{$battleinput.{$smarty.section.content.index}.0.109}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][0][109]" class="astrobs_input">
                                    </div>
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.110}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.0.110)}{$battleinput.{$smarty.section.content.index}.0.110}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][0][110]" class="astrobs_input">
                                    </div>
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.111}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.0.111)}{$battleinput.{$smarty.section.content.index}.0.111}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][0][111]" class="astrobs_input">
                                    </div>

                                    {* ── Naves ── *}
                                    <div class="astrobs_ships_header" style="margin-top:12px;">
                                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$LNG.bs_names}</span>
                                        <button type="button" class="reset astrobs_reset_mini">{$LNG.bs_reset}</button>
                                    </div>

                                    {foreach $fleetList as $id}
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.$id}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.0.$id)}{$battleinput.{$smarty.section.content.index}.0.$id}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][0][{$id}]" class="astrobs_input">
                                    </div>
                                    {/foreach}

                                </div>
                            </div>

                            {* ══════════════════════════════════════════
                               COLUMNA DEFENSOR
                               ══════════════════════════════════════════ *}
                            <div class="astrobs_col astrobs_col--def">

                                <div class="astrobs_col_header"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> {$LNG.bs_deffer}</div>

                                <div class="astrobs_col_body">

                                    {* ── Tecnologías ── *}
                                    <div class="astrobs_tech_header">
                                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg> {$LNG.bs_techno}</span>
                                        <button type="button" class="reset astrobs_reset_mini">{$LNG.bs_reset}</button>
                                    </div>

                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.109}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.1.109)}{$battleinput.{$smarty.section.content.index}.1.109}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][1][109]" class="astrobs_input">
                                    </div>
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.110}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.1.110)}{$battleinput.{$smarty.section.content.index}.1.110}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][1][110]" class="astrobs_input">
                                    </div>
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.111}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.1.111)}{$battleinput.{$smarty.section.content.index}.1.111}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][1][111]" class="astrobs_input">
                                    </div>

                                    {* ── Naves ── *}
                                    <div class="astrobs_ships_header" style="margin-top:12px;">
                                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$LNG.bs_names}</span>
                                        <button type="button" class="reset astrobs_reset_mini">{$LNG.bs_reset}</button>
                                    </div>

                                    {foreach $fleetList as $id}
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.$id}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.1.$id)}{$battleinput.{$smarty.section.content.index}.1.$id}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][1][{$id}]" class="astrobs_input">
                                    </div>
                                    {/foreach}

                                    {* ── Defensas (solo en slot 0) ── *}
                                    {if $smarty.section.content.index == 0}
                                    <div class="astrobs_ships_header" style="margin-top:12px;">
                                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> {$LNG.bs_names}</span>
                                        <button type="button" class="reset astrobs_reset_mini">{$LNG.bs_reset}</button>
                                    </div>

                                    {foreach $defensiveList as $id}
                                    <div class="astrobs_row">
                                        <span class="astrobs_row_name">{$LNG.tech.$id}:</span>
                                        <input type="text" size="10" value="{if isset($battleinput.{$smarty.section.content.index}.1.$id)}{$battleinput.{$smarty.section.content.index}.1.$id}{else}0{/if}" name="battleinput[{$smarty.section.content.index}][1][{$id}]" class="astrobs_input">
                                    </div>
                                    {/foreach}
                                    {/if}

                                </div>
                            </div>

                        </div>

                    </div>
                    {/section}
                </div>
            </div>

            {* ============ BOTONES SUBMIT / RESET ============ *}
            <div id="submit" class="astrobs_submit_row">
                <input type="reset" value="{$LNG.bs_cancel}" class="astrobs_reset_btn">
                <input type="button" onClick="return check();" value="{$LNG.bs_send}" class="astrobs_submit_btn">
            </div>

            {* ============ FILA DE ESPERA ============ *}
            <div id="wait" style="display:none;">
                <div class="astrobs_wait"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> {$LNG.bs_wait}</div>
            </div>

        </form>

    </div>

</div>
</div>

{/block}