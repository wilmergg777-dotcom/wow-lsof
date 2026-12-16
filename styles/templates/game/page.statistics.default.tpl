{block name="title" prepend}{$LNG.lm_statistics}{/block}
{block name="content"}

{* ============================================================
   ASTROIO STATISTICS v3.2 — Colores Fuerte (Rojo) y Débil (Verde)
   Prefijo CSS: .astrostat_
   FIX v3.2:
     - Fuerte ahora es Rojo (#ff4444) para coincidir con la lógica visual.
     - Débil ahora es Verde (#66ff99).
     - Se mantienen las clases y la estructura intacta.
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
.astrostat_wrap {
    width: 100%;
    padding: 15px;
    box-sizing: border-box;
}

/* ====== Panel principal ====== */
.astrostat_panel {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    padding: 15px;
    color: var(--text-main);
    max-width: 900px;
    margin: 0 auto;
}

/* ====== Título de sección ====== */
.astrostat_section_title {
    color: #ffaa33;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    border-bottom: 1px solid rgba(255, 170, 51, 0.25);
    padding-bottom: 4px;
    margin-bottom: 10px;
    display: block;
    text-shadow: 0 0 8px rgba(255, 170, 51, 0.3);
}

/* ====== Formulario de filtros ====== */
.astrostat_form {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    padding: 10px 12px;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    margin-bottom: 10px;
    transition: 0.2s ease;
}
.astrostat_form:hover {
    border-color: rgba(0, 204, 255, 0.3);
}

.astrostat_filter {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 10.5px;
    color: var(--text-main);
    font-weight: 600;
}
.astrostat_filter label {
    color: var(--text-muted);
    font-weight: 700;
    letter-spacing: 0.3px;
}

/* Selects */
.astrostat_select {
    padding: 5px 24px 5px 10px;
    background: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(0, 204, 255, 0.35);
    border-radius: 8px;
    color: #ffffff;
    font-weight: 700;
    font-size: 11px;
    font-family: inherit;
    cursor: pointer;
    outline: none;
    transition: 0.25s ease;
    appearance: none;
    background-image: linear-gradient(45deg, transparent 50%, #00ccff 50%),
                      linear-gradient(135deg, #00ccff 50%, transparent 50%);
    background-position: calc(100% - 12px) center, calc(100% - 7px) center;
    background-size: 5px 5px, 5px 5px;
    background-repeat: no-repeat;
    min-width: 90px;
}
.astrostat_select:hover,
.astrostat_select:focus {
    border-color: #00ccff;
    box-shadow: 0 0 12px rgba(0, 204, 255, 0.5);
    background: rgba(0, 0, 0, 0.65);
    transform: translateY(-1px);
}
.astrostat_select option {
    background: #0f1624;
    color: #ffffff;
    padding: 4px;
}

/* ====== Contenedor de la tabla de resultados ====== */
.astrostat_results {
    overflow-x: auto;
    border-radius: 10px;
    border: 1px solid rgba(0, 204, 255, 0.15);
    background: rgba(0, 0, 0, 0.3);
    padding: 4px;
    transition: 0.2s ease;
}
.astrostat_results:hover {
    border-color: rgba(0, 204, 255, 0.3);
}

/* ====== Estilos para las sub-tablas incluidas ====== */
.astrostat_results table {
    width: 100%;
    border-collapse: collapse;
    font-size: 10.5px;
    table-layout: fixed;
}

/* ============================================================ */
/* ====== Cabecera - SIN fondo azul, alineada con datos ====== */
/* ============================================================ */
.astrostat_results table thead tr,
.astrostat_results table tr.title,
.astrostat_results table tr:first-child {
    background: rgba(0, 0, 0, 0.35);
}
.astrostat_results table thead th,
.astrostat_results table tr.title th,
.astrostat_results table tr:first-child th {
    padding: 6px 6px;
    font-weight: 700;
    font-size: 10px;
    letter-spacing: 0.3px;
    text-align: left;
    color: #00e0ff;
    border-bottom: 1px solid rgba(0, 204, 255, 0.4);
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.4);
    white-space: nowrap;
    vertical-align: middle;
}

/* ============================================================ */
/* ====== CABECERAS: ANCHOS Y ESPACIADO POR COLUMNA ========= */
/* ============================================================ */

/* ─── Columna 1: POSICIÓN ─── */
.astrostat_results table thead th:nth-child(1),
.astrostat_results table tr.title th:nth-child(1),
.astrostat_results table tr:first-child th:nth-child(1) {
    text-align: center;
    width: 70px;
    padding-left: 15px;
    padding-right: 15px;
}

/* ─── Columna 2: JUGADOR ─── */
.astrostat_results table thead th:nth-child(2),
.astrostat_results table tr.title th:nth-child(2),
.astrostat_results table tr:first-child th:nth-child(2) {
    text-align: left;
    width: auto;
    padding-left: 20px;
    padding-right: 20px;
}

/* ─── Columna 3: ENVIAR ─── */
.astrostat_results table thead th:nth-child(3),
.astrostat_results table tr.title th:nth-child(3),
.astrostat_results table tr:first-child th:nth-child(3) {
    text-align: center;
    width: 90px;
    padding-left: 25px;
    padding-right: 25px;
}

/* ─── Columna 4: ALIANZA ─── */
.astrostat_results table thead th:nth-child(4),
.astrostat_results table tr.title th:nth-child(4),
.astrostat_results table tr:first-child th:nth-child(4) {
    text-align: left;
    width: 170px;
    padding-left: 40px;
    padding-right: 20px;
}

/* ─── Columna 5: PUNTOS ─── */
.astrostat_results table thead th:nth-child(5),
.astrostat_results table tr.title th:nth-child(5),
.astrostat_results table tr:first-child th:nth-child(5) {
    text-align: right;
    width: 120px;
    padding-left: 20px;
    padding-right: 15px;
}

/* Filas */
.astrostat_results table tbody tr {
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(0, 204, 255, 0.06);
    transition: 0.15s ease;
}
.astrostat_results table tbody tr:hover {
    background: rgba(0, 204, 255, 0.07);
}
.astrostat_results table tbody td {
    padding: 4px 6px;
    color: var(--text-main);
    vertical-align: middle;
    line-height: 1.3;
    word-break: break-word;
}

/* ============================================================ */
/* ====== BODY: ANCHOS Y ESPACIADO POR COLUMNA ============== */
/* ============================================================ */

/* ─── Columna 1: POSICIÓN ─── */
.astrostat_results table tbody td:nth-child(1) {
    text-align: center;
    font-family: 'Courier New', monospace;
    font-weight: 700;
    color: #ffaa33;
    width: 70px;
    padding-left: 15px;
    padding-right: 15px;
}

/* ─── Columna 2: JUGADOR ─── */
.astrostat_results table tbody td:nth-child(2) {
    text-align: left;
    width: auto;
    padding-left: 20px;
    padding-right: 20px;
}

/* ─── Columna 3: ENVIAR ─── */
.astrostat_results table tbody td:nth-child(3) {
    text-align: center;
    width: 90px;
    padding-left: 25px;
    padding-right: 25px;
}

/* ─── Columna 4: ALIANZA ─── */
.astrostat_results table tbody td:nth-child(4) {
    text-align: left;
    width: 170px;
    padding-left: 40px;
    padding-right: 20px;
}

/* ─── Columna 5: PUNTOS ─── */
.astrostat_results table tbody td:nth-child(5) {
    text-align: right;
    font-family: 'Courier New', monospace;
    font-weight: 700;
    color: #66ff99;
    width: 120px;
    padding-left: 20px;
    padding-right: 15px;
}

/* Enlaces genéricos */
.astrostat_results table a {
    color: #00e0ff;
    text-decoration: none;
    font-weight: 600;
    transition: 0.15s ease;
}
.astrostat_results table a:hover {
    color: #ffffff;
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.9);
}

/* Flechas de movimiento de rango */
.astrostat_results .up,
.astrostat_results .true {
    color: #66ff99 !important;
    font-weight: 700;
}
.astrostat_results .down,
.astrostat_results .false {
    color: #ff4488 !important;
    font-weight: 700;
}

/* ============================================================ */
/* ====== Marca VIP ======================================== */
/* ============================================================ */
.astrostat_vip_star {
    display: inline-block;
    margin-left: 5px;
    font-size: 13px;
    color: #ffcc00;
    cursor: help;
    text-shadow: 0 0 6px rgba(255, 204, 0, 0.8);
    animation: astrostat_vip_glow 1.6s ease-in-out infinite alternate;
    vertical-align: middle;
    line-height: 1;
}
/* v2.4.14 — Insignia VIP dorada (vip_badge.webp) en la tabla de estadísticas */
.astrostat_vip_badge {
    width: 24px;
    height: auto;
    vertical-align: middle;
    margin-left: 3px;
    cursor: help;
    filter: drop-shadow(0 0 5px rgba(255, 204, 0, 0.75));
    animation: astrostat_vip_glow 1.6s ease-in-out infinite alternate;
}
@keyframes astrostat_vip_glow {
    from { text-shadow: 0 0 4px rgba(255, 204, 0, 0.6); filter: brightness(0.95); }
    to   { text-shadow: 0 0 12px rgba(255, 204, 0, 1); filter: brightness(1.15); }
}

/* ============================================================ */
/* ====== Botón Enviar mensaje ============================ */
/* ============================================================ */
.astrostat_pm_btn {
    display: inline-block;
    font-size: 16px;
    color: #00e0ff;
    text-decoration: none;
    cursor: pointer;
    transition: 0.2s ease;
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.5);
    vertical-align: middle;
    line-height: 1;
}
.astrostat_pm_btn:hover {
    color: #ffffff;
    text-shadow: 0 0 12px rgba(0, 224, 255, 1);
    transform: scale(1.15);
}

/* ════════════════════════════════════════════════════════════ */
/* ═══ COLORES POR RELACIÓN DIPLOMÁTICA ══════════════════════ */
/* ════════════════════════════════════════════════════════════ */

/* Yo mismo (verde lima brillante) */
.astrostat_results table tbody td:nth-child(2) a.rel_yo {
    color: #66ff99 !important;
    font-weight: 800;
    text-shadow: 0 0 8px rgba(102, 255, 153, 0.5);
}

/* Mi alianza (verde) */
.astrostat_results table tbody td:nth-child(2) a.rel_misma_alianza {
    color: #33ff88 !important;
    font-weight: 700;
    text-shadow: 0 0 6px rgba(51, 255, 136, 0.4);
}

/* Amigo (cyan) */
.astrostat_results table tbody td:nth-child(2) a.rel_amigo {
    color: #00e0ff !important;
    font-weight: 700;
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.4);
}

/* Guerra (rojo) */
.astrostat_results table tbody td:nth-child(2) a.rel_guerra {
    color: #ff4444 !important;
    font-weight: 800;
    text-shadow: 0 0 8px rgba(255, 68, 68, 0.6);
}

/* No agresión / NAP (dorado) */
.astrostat_results table tbody td:nth-child(2) a.rel_nap {
    color: #ffcc00 !important;
    font-weight: 700;
    text-shadow: 0 0 6px rgba(255, 204, 0, 0.5);
}

/* Neutral (blanco) */
.astrostat_results table tbody td:nth-child(2) a.rel_default {
    color: #ffffff !important;
    font-weight: 600;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.6);
}

/* FUERTE (F) - Rojo puro */
.astrostat_results table tbody td:nth-child(2) a.rel_fuerte {
    color: #ff4444 !important;
    font-weight: 800;
    text-shadow: 0 0 8px rgba(255, 68, 68, 0.6);
}

/* DÉBIL (D) - Verde puro */
.astrostat_results table tbody td:nth-child(2) a.rel_debil {
    color: #66ff99 !important;
    font-weight: 700;
    text-shadow: 0 0 6px rgba(102, 255, 153, 0.5);
}

/* Hover universal: siempre ilumina en cyan */
.astrostat_results table tbody td:nth-child(2) a:hover {
    color: #00ffff !important;
    text-shadow: 0 0 10px rgba(0, 255, 255, 1) !important;
}

/* ─── Leyenda de colores ─── */
.astrostat_legend {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    padding: 10px 12px;
    margin-top: 10px;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    font-size: 10.5px;
    justify-content: center;
    align-items: center;
    transition: 0.2s ease;
}
.astrostat_legend:hover {
    border-color: rgba(0, 204, 255, 0.3);
}
.astrostat_legend_item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    color: var(--text-main);
    font-weight: 600;
}
.astrostat_legend_dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    box-shadow: 0 0 6px currentColor;
}
.astrostat_legend_dot.yo      { background: #66ff99; color: #66ff99; }
.astrostat_legend_dot.misma   { background: #33ff88; color: #33ff88; }
.astrostat_legend_dot.amigo   { background: #00e0ff; color: #00e0ff; }
.astrostat_legend_dot.guerra  { background: #ff4444; color: #ff4444; }
.astrostat_legend_dot.nap     { background: #ffcc00; color: #ffcc00; }
.astrostat_legend_dot.default { background: #ffffff; color: #ffffff; }
.astrostat_legend_dot.fuerte  { background: #ff4444; color: #ff4444; }
.astrostat_legend_dot.debil   { background: #66ff99; color: #66ff99; }

/* ====== Responsive ====== */
@media (max-width: 720px) {
    .astrostat_wrap { padding: 10px; }
    .astrostat_panel { padding: 12px; max-width: 100%; }
    .astrostat_form { flex-direction: column; align-items: stretch; }
    .astrostat_filter { justify-content: space-between; }
    .astrostat_select { width: 100%; }
    .astrostat_results table { font-size: 10px; }
    .astrostat_results table tbody td { padding: 3px 4px; }
    .astrostat_vip_star { font-size: 12px; }
    .astrostat_vip_badge { width: 20px; }
    .astrostat_pm_btn { font-size: 14px; }
    .astrostat_legend { gap: 8px; font-size: 9.5px; }

    .astrostat_results table thead th:nth-child(4),
    .astrostat_results table tbody td:nth-child(4) {
        padding-left: 15px;
        width: 110px;
    }
    .astrostat_results table thead th:nth-child(3),
    .astrostat_results table tbody td:nth-child(3) {
        width: 55px;
        padding-left: 8px;
        padding-right: 8px;
    }
    .astrostat_results table thead th:nth-child(2),
    .astrostat_results table tbody td:nth-child(2) {
        padding-left: 10px;
        padding-right: 10px;
    }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ Ranking 3D: cabezal y navegación compartida (Puntuación · Salón de la Fama · Récords · Top de Batalla) ═══ */
.ws-shophead{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	padding:12px 16px; background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
	border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45); margin-bottom:12px}
.ws-shophead .brand{font-weight:900; font-size:clamp(14px,3.4vw,17px); display:flex; align-items:center; gap:8px; color:#eaf2ff; flex-wrap:wrap}
.ws-shophead .brand .dot{width:10px; height:10px; border-radius:50%; background:#ff7a18; box-shadow:0 0 10px #ff7a18}
.ws-shophead .brand .brand-sub{font-style:normal; font-weight:600; font-size:clamp(10px,2.2vw,11.5px); color:#8fa3c8}
.ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.commnav{margin:0 0 12px; padding:12px 16px; border:1px solid rgba(143,163,200,.2); border-radius:14px;
	background:#0d1124; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px)}
.ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
	border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
.ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.commnav .ws-cat{display:inline-flex; align-items:center; gap:6px; text-decoration:none}

/* ═══ Adaptación WAR 3D de Puntuación (estilo Cartas de Héroe) ═══ */
.astrostat_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.astrostat_panel{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.astrostat_section_title{color:#eaf2ff}
.astrostat_filter{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:12px}
.astrostat_form{color:#8fa3c8}
.astrostat_select{background:#0d1124; border:1px solid rgba(143,163,200,.35); border-radius:10px; color:#eaf2ff; font-weight:600}
.astrostat_legend{color:#8fa3c8}
.astrostat_legend_item{color:#a9c2dd}
.astrostat_legend_dot{border-radius:50%}
.astrostat_results table{border-collapse:separate; border-spacing:0 4px; width:100%}
.astrostat_results th{color:#ffd166; font-weight:800; letter-spacing:.5px; border-bottom:1px solid rgba(143,163,200,.35)}
.astrostat_results td{background:rgba(18,23,51,.85); border-top:1px solid rgba(143,163,200,.16); border-bottom:1px solid rgba(143,163,200,.16)}
.astrostat_results td:first-child{border-left:1px solid rgba(143,163,200,.16); border-radius:10px 0 0 10px}
.astrostat_results td:last-child{border-right:1px solid rgba(143,163,200,.16); border-radius:0 10px 10px 0}
.astrostat_results tr:hover td{background:rgba(0,240,255,.06)}
.astrostat_pm_btn{display:inline-block; background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8); color:#031018;
	font-weight:800; border-radius:8px; box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 3px 0 #0b7290, 0 6px 14px rgba(0,240,255,.3); transition:.2s}
.astrostat_pm_btn:hover{transform:translateY(-2px)}
.astrostat_racecrest{filter:drop-shadow(0 2px 4px rgba(0,0,0,.5))}
@media (max-width:520px){ .commnav{padding:8px 9px} .astrostat_wrap{padding:11px} }
</style>
{/literal}

<div class="astrostat_wrap">

    {* ===== CABEZAL (v2.7 — mini tienda web 3D, mismo estilo que la Tienda NTX-20) ===== *}
    <div class="ws-shophead">
        <span class="brand"><span class="dot"></span> Puntuación <em class="brand-sub">Competencia · jugadores y alianzas del universo</em></span>
        <span class="wallet"></span>
    </div>

    {* ===== NAVEGACIÓN COMPARTIDA (Puntuación · Salón de la Fama · Récords · Top de Batalla) ===== *}
    <div class="ws-cats commnav">
        {if isModuleAvailable($smarty.const.MODULE_STATISTICS)}<a href="game.php?page=statistics" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/></svg> Puntuación</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_BATTLEHALL)}<a href="game.php?page=battleHall" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Salón de la Fama</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_RECORDS)}<a href="game.php?page=records" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg> Récords</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_BATTLEHALL)}<a href="game.php?page=battleHall&amp;order=units&amp;sort=DESC" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 17.5 3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/><path d="M19 21l2-2"/></svg> Top de Batalla</a>{/if}
    </div>

	<div class="astrostat_panel">

		<span class="astrostat_section_title">
			<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M8 17v-5M13 17V7M18 17v-8"/></svg> {$LNG.st_statistics} ({$LNG.st_updated}: {$stat_date})
		</span>

		{* ============ FORMULARIO DE FILTROS ============ *}
		<form name="stats" id="stats" method="post" action="">

			<div class="astrostat_form">

				<div class="astrostat_filter">
					<label for="who">{$LNG.st_show}</label>
					<select name="who" id="who" onchange="$('#stats').submit();" class="astrostat_select">
						{html_options options=$Selectors.who selected=$who}
					</select>
				</div>

				<div class="astrostat_filter">
					<label for="type">{$LNG.st_per}</label>
					<select name="type" id="type" onchange="$('#stats').submit();" class="astrostat_select">
						{html_options options=$Selectors.type selected=$type}
					</select>
				</div>

				<div class="astrostat_filter">
					<label for="range">{$LNG.st_in_the_positions}</label>
					<select name="range" id="range" onchange="$('#stats').submit();" class="astrostat_select">
						{html_options options=$Selectors.range selected=$range}
					</select>
				</div>

			</div>

		</form>

		{* ============ TABLA DE RESULTADOS ============ *}
		<div class="astrostat_results">

			{if $who == 1}
				{include file="shared.statistics.playerTable.tpl"}
			{elseif $who == 2}
				{include file="shared.statistics.allianceTable.tpl"}
			{/if}

		</div>

		{* ============ LEYENDA DE COLORES (solo jugadores) ============ *}
		{if $who == 1}
		<div class="astrostat_legend">
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot yo"></span> Yo</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot misma"></span> Mi alianza</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot amigo"></span> Amigo</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot guerra"></span> Guerra</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot nap"></span> No agresión</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot default"></span> Neutral</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot fuerte"></span> Fuerte (F)</span>
			<span class="astrostat_legend_item"><span class="astrostat_legend_dot debil"></span> Débil (D)</span>
		</div>
		{/if}

	</div>

</div>
</div>

{/block}