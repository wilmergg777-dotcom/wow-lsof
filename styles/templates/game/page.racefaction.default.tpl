{extends file="layout.full.tpl"}

{block name="content"}
{* === ASTROIO v2.4.14 — Reconstruida con el MISMO estilo que page.race y page.faction.
   La versión anterior tenía un CSS propio (.ra_) incompleto: sin tamaño para las
   imágenes (salían gigantes) y con bonos que no existen en la tabla de facciones.
   Fuente del estilo: page.race.default.tpl + page.faction.default.tpl. === *}
{literal}
<style>
/* === ASTROIO v3.0 === */
#content h1, #content h2, #content h3, #content h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
#content a { color:#00e0ff; text-decoration:none; transition:.2s ease }
#content a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
#content table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
#content table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
#content table tr:hover td { background:rgba(0,224,255,.04) }
#content input[type=text], #content input[type=password], #content input[type=email], #content input[type=number], #content input[type=date], #content select, #content textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
#content input[type=text]:focus, #content input[type=password]:focus, #content input[type=email]:focus, #content input[type=number]:focus, #content select:focus, #content textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
#content textarea { width:100%; resize:vertical; font-family:inherit }
#content button, #content input[type=submit], #content input[type=button] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content button:hover, #content input[type=submit]:hover, #content input[type=button]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }
#content button:active, #content input[type=submit]:active, #content input[type=button]:active { transform:translateY(0) }
#content input[type=reset] { background:linear-gradient(180deg,#444,#666); border-color:#888 }
#content select option { background:#0f172a; color:#cbd5e1 }
#content .globalWarning { background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.45); color:#fecaca; border-radius:10px; padding:8px 14px; text-align:center }
@media (max-width:760px) { #content { padding:6px; overflow-x:auto } #content table { font-size:11px } #content table th, #content table td { padding:5px 7px } }
</style>
{/literal}

{* AstroIO - MOP Raza y Facción v2.4.14 *}

<style>
/* ═══════════════════════════════════════════════════════════
   RAZAS — AstroIO v3.0
   Glassmorphism + Acento Cyan
   Prefijo: .rp_
   ═══════════════════════════════════════════════════════════ */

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

.rp_wrap {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
    color: var(--text-main);
    font-family: 'Segoe UI', Tahoma, sans-serif;
}
.rp_title {
    font-size: 26px;
    color: var(--accent-cyan);
    text-shadow: 0 0 12px rgba(0, 224, 255, 0.6);
    margin-bottom: 6px;
    letter-spacing: 1px;
}
.rp_subtitle {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 20px;
}
.rp_status {
    display: flex;
    gap: 14px;
    align-items: center;
    flex-wrap: wrap;
    background: linear-gradient(135deg, rgba(10, 31, 46, 0.75), rgba(18, 48, 69, 0.75));
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid rgba(0, 224, 255, 0.3);
    border-radius: 10px;
    padding: 12px 18px;
    margin-bottom: 22px;
    font-size: 13px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.rp_status .badge {
    background: linear-gradient(135deg, #0066cc 0%, #0099ff 100%);
    color: #fff;
    padding: 4px 10px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 1px;
    border: 1px solid var(--accent-cyan);
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.rp_status .value-dm {
    color: var(--accent-purple);
    font-weight: 700;
    font-family: 'Courier New', monospace;
    text-shadow: 0 0 10px rgba(139, 92, 246, 0.4);
}
.rp_msg {
    padding: 14px 18px;
    border-radius: 10px;
    margin-bottom: 20px;
    font-size: 14px;
    border-left: 4px solid;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.rp_msg.success { background: rgba(74, 255, 136, 0.12); border-color: var(--accent-green); color: var(--accent-green); }
.rp_msg.error   { background: rgba(239, 68, 68, 0.12); border-color: var(--accent-red); color: var(--accent-red); }
.rp_msg.info    { background: rgba(0, 224, 255, 0.10); border-color: var(--accent-cyan); color: var(--accent-cyan); }

.rp_grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
}
.rp_card {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 16px;
    transition: all 0.25s ease;
    cursor: pointer;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.rp_card:hover {
    border-color: var(--accent-cyan);
    box-shadow: 0 0 24px rgba(0, 224, 255, 0.35), 0 8px 24px rgba(0, 0, 0, 0.4);
    transform: translateY(-3px);
}
.rp_card.selected {
    border-color: var(--accent-cyan);
    box-shadow: 0 0 22px rgba(0, 224, 255, 0.5);
    background: linear-gradient(135deg, rgba(18, 36, 58, 0.85), rgba(26, 48, 80, 0.85));
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
}
.rp_card.current {
    border-color: var(--accent-green);
    box-shadow: 0 0 22px rgba(74, 255, 136, 0.5);
    background: linear-gradient(135deg, rgba(15, 36, 48, 0.85), rgba(20, 64, 47, 0.85));
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
}
.rp_card_header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(0, 224, 255, 0.15);
}
.rp_icon {
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 1px;
    padding: 6px 10px;
    border-radius: 8px;
    background: rgba(0, 224, 255, 0.15);
    border: 1px solid rgba(0, 224, 255, 0.3);
    color: var(--accent-cyan);
    min-width: 60px;
    text-align: center;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.4);
}
/* v2.4.10 - Foto de la raza (columna race_img, migration_10).
   Si race_img esta vacio, la plantilla muestra el icono de texto. */
.rp_icon img {
    display: block;
    width: 100%;
    height: 64px;
    object-fit: cover;
    border-radius: 6px;
    margin: 2px 0;
}
.rp_name {
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 1px;
}
.rp_desc {
    font-size: 12px;
    color: var(--text-muted);
    line-height: 1.5;
    margin-bottom: 12px;
    min-height: 32px;
}
.rp_bonuses {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px;
    margin-bottom: 14px;
}
.rp_bonus {
    font-size: 11px;
    padding: 5px 8px;
    border-radius: 6px;
    background: rgba(74, 255, 136, 0.08);
    border: 1px solid rgba(74, 255, 136, 0.25);
    color: #a8e8c0;
    display: flex;
    align-items: center;
    gap: 4px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    min-width: 0;
}
.rp_bonus .bval {
    color: var(--accent-green);
    font-weight: 700;
    font-family: 'Courier New', monospace;
    margin-left: auto;
}
.rp_select_btn {
    width: 100%;
    padding: 10px;
    background: linear-gradient(135deg, #0066cc 0%, #0099ff 100%);
    color: #fff;
    border: 1px solid var(--accent-cyan);
    border-radius: 8px;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 1.5px;
    cursor: pointer;
    transition: all 0.25s ease;
    text-transform: uppercase;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
    font-family: inherit;
}
.rp_select_btn:hover {
    background: linear-gradient(135deg, #0099ff 0%, #00ccff 100%);
    box-shadow: 0 0 20px rgba(0, 224, 255, 0.5);
    transform: translateY(-2px);
}
.rp_select_btn:active {
    transform: translateY(0);
}
.rp_select_btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
    background: rgba(30, 41, 59, 0.85);
    border-color: var(--border-color);
    color: var(--text-muted);
    transform: none;
    box-shadow: none;
}
.rp_select_btn.current_btn {
    background: linear-gradient(135deg, #228833 0%, #4aff88 100%);
    border-color: var(--accent-green);
    cursor: default;
    color: #fff;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.rp_footer {
    text-align: center;
    margin-top: 30px;
    padding: 20px;
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border-radius: 12px;
    border: 1px solid var(--border-color);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
}
.rp_footer .rp_hint {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 12px;
}
.rp_footer .rp_cost {
    font-size: 14px;
    color: var(--accent-purple);
    font-weight: 700;
    margin-bottom: 10px;
    text-shadow: 0 0 10px rgba(139, 92, 246, 0.3);
}
.rp_footer .rp_confirm {
    padding: 14px 40px;
    background: linear-gradient(135deg, #7700cc 0%, #8b5cf6 100%);
    color: #fff;
    border: 1px solid var(--accent-purple);
    border-radius: 10px;
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 2px;
    cursor: pointer;
    transition: all 0.25s ease;
    text-transform: uppercase;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
    font-family: inherit;
}
.rp_footer .rp_confirm:hover:not(:disabled) {
    background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%);
    box-shadow: 0 0 26px rgba(139, 92, 246, 0.6);
    transform: translateY(-2px);
}
.rp_footer .rp_confirm:disabled {
    opacity: 0.4;
    cursor: not-allowed;
    background: rgba(30, 41, 59, 0.85);
    border-color: var(--border-color);
}
@media (max-width: 900px) {
    .rp_wrap { padding: 8px !important; }
    .rp_title { font-size: 20px !important; }
    .rp_subtitle { font-size: 11px !important; margin-bottom: 15px !important; }
    .rp_status { padding: 8px 12px !important; font-size: 11px !important; gap: 8px !important; }

    /* FORZAR 1x2 (2 COLUMNAS) */
    .rp_grid { grid-template-columns: repeat(2, 1fr) !important; gap: 8px !important; }
    .rp_card { padding: 8px !important; }
    .rp_card_header { flex-direction: column !important; text-align: center !important; gap: 4px !important; padding-bottom: 6px !important; margin-bottom: 6px !important; }
    .rp_icon { min-width: 100% !important; font-size: 11px !important; padding: 4px !important; }
    .rp_name { font-size: 13px !important; }

    .rp_desc { font-size: 9px !important; line-height: 1.3 !important; min-height: 45px !important; margin-bottom: 8px !important; }

    /* Los bonuses internos a 1 columna */
    .rp_bonuses { grid-template-columns: 1fr !important; gap: 3px !important; }
    .rp_bonus { font-size: 8px !important; padding: 3px 5px !important; }
    .rp_bonus .bval { font-size: 8px !important; }

    .rp_select_btn { font-size: 9px !important; padding: 6px !important; letter-spacing: 0px !important; }
    .rp_footer { padding: 12px !important; margin-top: 15px !important; }
    .rp_footer .rp_hint { font-size: 11px !important; }
    .rp_footer .rp_cost { font-size: 11px !important; }
    .rp_footer .rp_confirm { font-size: 12px !important; padding: 10px 20px !important; width: 100% !important; }
}
</style>

/* v2.4.14 — Encabezados de sección (Razas / Facciones) */
.rp_section {
    margin: 26px 0 14px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(0, 224, 255, 0.25);
}
.rp_section h2 {
    margin: 0;
    font-size: 17px;
    color: var(--accent-cyan);
    letter-spacing: 1px;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.4);
}


<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ Selección 3D del registro: cabezal y navegación compartida (Oficiales · Raza · Facción) ═══ */
.ws-shophead{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
        padding:12px 16px; background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
        border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45); margin-bottom:12px}
.ws-shophead .brand{font-weight:900; font-size:clamp(14px,3.4vw,17px); display:flex; align-items:center; gap:8px; color:#eaf2ff; flex-wrap:wrap}
.ws-shophead .brand .dot{width:10px; height:10px; border-radius:50%; background:#ff7a18; box-shadow:0 0 10px #ff7a18}
.ws-shophead .brand .brand-sub{font-style:normal; font-weight:600; font-size:clamp(10px,2.2vw,11.5px); color:#8fa3c8}
.ws-shophead .wallet{display:flex; gap:8px; align-items:center; flex-wrap:wrap}
.ws-chip{font-size:clamp(11px,2.4vw,12.5px); font-weight:700; padding:5px 12px; border-radius:999px; white-space:nowrap;
        color:#8fa3c8; border:1px solid rgba(143,163,200,.35); background:rgba(10,16,32,.6);
        display:inline-flex; align-items:center; gap:6px; text-decoration:none}
.ws-chip.cyan{color:#7ee9ff; border-color:rgba(0,240,255,.4)}
.ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.commnav{margin:0 0 12px; padding:12px 16px; border:1px solid rgba(143,163,200,.2); border-radius:14px;
        background:#0d1124; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px)}
.ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
        border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
.ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.commnav .ws-cat{display:inline-flex; align-items:center; gap:6px; text-decoration:none}

/* ═══ Adaptación WAR 3D de Raza y Facción (estilo Cartas de Héroe) ═══ */
.rp_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
        padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.rp_title{color:#eaf2ff; font-weight:900}
.rp_subtitle{color:#8fa3c8}
.rp_status{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:12px}
.rp_status .badge{background:linear-gradient(90deg,#ffd166,#ffb347); color:#2c1c00; border-radius:999px; font-weight:900}
.rp_card{background:#121733; border:1px solid rgba(143,163,200,.3); border-radius:16px; transition:.25s;
        box-shadow:0 10px 22px rgba(0,0,0,.4); position:relative; overflow:hidden; cursor:pointer}
.rp_card::before{content:''; position:absolute; inset:0; background:linear-gradient(160deg, rgba(255,255,255,.07), transparent 45%); pointer-events:none}
.rp_card:hover{transform:translateY(-5px); border-color:rgba(0,240,255,.55); box-shadow:0 16px 34px rgba(0,240,255,.18)}
.rp_card.current{border-color:rgba(102,255,153,.55); box-shadow:0 0 18px rgba(102,255,153,.2)}
.rp_card_header{border-bottom:1px solid rgba(143,163,200,.2)}
/* v7.17 — vuelven las FOTOS REALES de la raza y la faccion en la eleccion de
   la cuenta nueva (razas/raza_*.jpg y facciones/fac_*.jpg del tema). La foto
   cubre SIEMPRE la caja con proporcion (cover + no-repeat), nunca deformada;
   si la columna img viniera vacia se muestra el escudo SVG de siempre. */
.rp_icon.rp_photo{padding:0; min-width:72px; width:72px; height:58px; overflow:hidden;
        background-size:cover; background-position:center; background-repeat:no-repeat;
        background-color:rgba(10,16,24,.6); box-shadow:0 4px 10px rgba(0,0,0,.4); flex:none}
@media (max-width:900px){ .rp_icon.rp_photo{height:70px !important} }
.rp_icon svg, .fp_icon svg{width:56px; height:56px; filter:drop-shadow(0 6px 12px rgba(0,0,0,.55))}
.rp_name, .fp_name{font-weight:900; letter-spacing:.4px}
.rp_desc, .fp_desc{color:#8fa3c8}
.rp_bonus, .fp_bonus{color:#a9c2dd}
.rp_bonus .bval, .fp_bonus .bval{color:#7ee9ff; font-weight:800}
.rp_select_btn{display:inline-block; background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8); color:#031018;
        font-weight:900; border-radius:10px; border:none; cursor:pointer;
        box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 5px 0 #0b7290, 0 9px 20px rgba(0,240,255,.35); transition:.2s}
.rp_select_btn:hover{transform:translateY(-2px)}
.rp_select_btn.current_btn{background:linear-gradient(180deg,#ffe9a8,#ffd166 55%,#d9a013); color:#2c1c00;
        box-shadow:inset 0 1px 0 rgba(255,255,255,.6), 0 5px 0 #8a5c10, 0 9px 20px rgba(255,209,102,.3)}
@media (max-width:520px){ .commnav{padding:8px 9px} .rp_wrap{padding:11px} }
</style>
{/literal}

<div class="rp_wrap">

    {* ===== CABEZAL (v2.6 — mini tienda web 3D, mismo estilo que la Tienda NTX-20) ===== *}
    <div class="ws-shophead">
        <span class="brand"><span class="dot"></span> {$ra_pageTitle} <em class="brand-sub">Elige tu raza y facción · esta decisión es permanente</em></span>
        <span class="wallet">
            {if $hasChosen && $myRace && $myFaction}
                <span class="ws-chip cyan">Raza: {$myRace.race_name}</span>
                <span class="ws-chip cyan">Facción: {$myFaction.faction_name}</span>
            {else}
                <span class="ws-chip cyan">Selecciona raza y facción para comenzar</span>
            {/if}
        </span>
    </div>

    {* ===== NAVEGACIÓN COMPARTIDA (Oficiales · Raza · Facción) ===== *}
    <div class="ws-cats commnav">
        {if isModuleAvailable($smarty.const.MODULE_OFFICIER)}<a href="game.php?page=officier" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg> Oficiales</a>{/if}
        <a href="game.php?page=race" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg> Raza</a>
        {if isModuleAvailable($smarty.const.MODULE_FACTIONS)}<a href="game.php?page=faction" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Facción</a>{/if}
    </div>

    <div class="rp_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 13a7 4 0 0 1 14 0"/><ellipse cx="12" cy="13" rx="10" ry="3.5"/><path d="m8 16.5-1 2.5M16 16.5l1 2.5M12 17v2"/></svg> {$ra_pageTitle}</div>
    <div class="rp_subtitle">Elige tu raza y facción. Esta decisión es permanente.</div>

    {* ============ ESTADO ============ *}
    <div class="rp_status">
        <span class="badge">ESTADO</span>
        {if $hasChosen && $myRace && $myFaction}
            <span>Raza actual: <strong style="color:var(--accent-cyan);">{$myRace.race_name}</strong></span>
            <span>·</span>
            <span>Facción actual: <strong style="color:{$myFaction.faction_color};">{$myFaction.faction_name}</strong></span>
        {else}
            <span style="color:var(--accent-green);"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Aún no has elegido. ¡Esta primera vez es gratis!</span>
        {/if}
    </div>

    {if $message}
        <div class="rp_msg {$msgType}">{$message}</div>
    {/if}

    {* ============ FORMULARIO ============ *}
    <form method="post" action="game.php?page=racefaction" id="rp_form">
        <input type="hidden" name="action" value="select">
        <input type="hidden" name="race_id" id="rp_race_input" value="0">
        <input type="hidden" name="faction_id" id="rp_faction_input" value="0">

        {* --- RAZAS --- *}
        <div class="rp_section">
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 2c0 5 4 7 8 10s4 5 4 10"/><path d="M20 2c0 5-4 7-8 10s-4 5-4 10"/><path d="M7 6h4M13 12h4M7 18h4"/></svg> Razas disponibles</h2>
        </div>
        <div class="rp_grid">
            {foreach $races as $race}
            <div class="rp_card{if $hasChosen && $myRace && $myRace.race_id == $race.race_id} current{/if}" data-type="race" data-id="{$race.race_id}">
                <div class="rp_card_header">
                    {* v7.17 — vuelve la FOTO REAL de la raza (race_img del tema):
                       la eleccion de la cuenta nueva ve la foto, no un escudo SVG.
                       El SVG solo queda como respaldo si race_img viniera vacio. *}
                    <div class="rp_icon{if $race.race_img} rp_photo{/if}"{if $race.race_img} style="background-image:url('{$dpath}{$race.race_img}');"{/if} role="img" aria-label="{$race.race_name}">{if !$race.race_img}<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="rc{$race.race_id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{$race.race_color|default:'#57d2f2'}"/><stop offset="1" stop-color="rgba(8,12,26,.95)"/></linearGradient></defs><path d="M32 4 L54 12 V30 C54 45 44 55 32 60 C20 55 10 45 10 30 V12 Z" fill="url(#rc{$race.race_id})" stroke="rgba(255,255,255,.55)" stroke-width="1.6"/><path d="M32 14 L36.5 24.5 L48 25.5 L39.5 33 L42.5 44 L32 38 L21.5 44 L24.5 33 L16 25.5 L27.5 24.5 Z" fill="rgba(255,255,255,.92)"/></svg>{/if}</div>
                    <div class="rp_name" style="color:{$race.race_color};">{$race.race_name}</div>
                </div>
                <div class="rp_desc">{$race.race_desc}</div>

                <div class="rp_bonuses">
                    {if $race.bonus_attack != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Ataque<span class="bval">+{$race.bonus_attack}%</span></div>{/if}
                    {if $race.bonus_defense != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa<span class="bval">+{$race.bonus_defense}%</span></div>{/if}
                    {if $race.bonus_shield != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2s6 3 6 9c0 5-3 8-6 11-3-3-6-6-6-11 0-6 6-9 6-9z"/><path d="M9 11h6"/></svg> Escudo<span class="bval">+{$race.bonus_shield}%</span></div>{/if}
                    {if $race.bonus_resources != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m2 20 8.5-8.5"/><path d="M12.5 8.5 14 10"/><path d="M10 7c3.5-2.5 8-2 10.5 1.5-2.5-1-5.5-.5-7.5 1"/><path d="m14 4.5-4 4"/></svg> Recursos<span class="bval">+{$race.bonus_resources}%</span></div>{/if}
                    {if $race.bonus_energy != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Energía<span class="bval">+{$race.bonus_energy}%</span></div>{/if}
                    {if $race.bonus_storage != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Almacén<span class="bval">+{$race.bonus_storage}%</span></div>{/if}
                    {if $race.bonus_fleet_storage != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Alm. flota<span class="bval">+{$race.bonus_fleet_storage}%</span></div>{/if}
                    {if $race.bonus_fleet_capacity != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M8 17v-5M13 17V7M18 17v-8"/></svg> Cap. carga<span class="bval">+{$race.bonus_fleet_capacity}%</span></div>{/if}
                    {if $race.bonus_fleet_slots != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Slots flota<span class="bval">+{$race.bonus_fleet_slots}</span></div>{/if}
                    {if $race.bonus_speed != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/><path d="M17.5 8a2.5 2.5 0 1 1 2 4H2"/></svg> Velocidad<span class="bval">+{$race.bonus_speed}%</span></div>{/if}
                    {if $race.bonus_fuel != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16"/><path d="M2 21h12"/><path d="M14 9h2a2 2 0 0 1 2 2v7a2 2 0 0 0 2 2 2 2 0 0 0 2-2v-9l-3-3"/><path d="M7 7h4"/></svg> Combustible<span class="bval">{$race.bonus_fuel}%</span></div>{/if}
                    {if $race.bonus_expeditions != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2 6.3-6.4 2.1 2.1-6.4z"/></svg> Expediciones<span class="bval">+{$race.bonus_expeditions}</span></div>{/if}
                    {if $race.bonus_exp_resources != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Rec. exp.<span class="bval">+{$race.bonus_exp_resources}%</span></div>{/if}
                    {if $race.bonus_exp_darkmatter != 0}<div class="rp_bonus"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path fill="#a855f7" d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg> MO exp.<span class="bval">+{$race.bonus_exp_darkmatter}%</span></div>{/if}
                    {if $race.bonus_spy != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg> Espionaje<span class="bval">+{$race.bonus_spy}%</span></div>{/if}
                    {if $race.bonus_jumpgate != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Salto cuánt.<span class="bval">{$race.bonus_jumpgate}%</span></div>{/if}
                    {if $race.bonus_debris != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> Escombros<span class="bval">+{$race.bonus_debris}%</span></div>{/if}
                    {if $race.bonus_trade_ratio != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m16 3 4 4-4 4"/><path d="M20 7H4"/><path d="m8 21-4-4 4-4"/><path d="M4 17h16"/></svg> Comercio<span class="bval">+{$race.bonus_trade_ratio}%</span></div>{/if}
                </div>

                {if !$hasChosen}
                    <button type="button" class="rp_select_btn">Seleccionar</button>
                {elseif $hasChosen && $myRace && $myRace.race_id == $race.race_id}
                    <button type="button" class="rp_select_btn current_btn" disabled><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Elección actual</button>
                {/if}
            </div>
            {/foreach}
        </div>

        {* --- FACCIONES --- *}
        <div class="rp_section">
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Facciones disponibles</h2>
        </div>
        <div class="rp_grid">
            {foreach $factions as $faction}
            <div class="rp_card{if $hasChosen && $myFaction && $myFaction.faction_id == $faction.faction_id} current{/if}" data-type="faction" data-id="{$faction.faction_id}">
                <div class="rp_card_header">
                    {* v7.17 — vuelve la FOTO REAL de la faccion (faction_img del
                       tema) en la eleccion de la cuenta nueva. El SVG solo queda
                       como respaldo si faction_img viniera vacio. *}
                    <div class="rp_icon{if $faction.faction_img} rp_photo{/if}"{if $faction.faction_img} style="background-image:url('{$dpath}{$faction.faction_img}');"{/if} role="img" aria-label="{$faction.faction_name}">{if !$faction.faction_img}<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="fc{$faction.faction_id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{$faction.faction_color|default:'#a855f7'}"/><stop offset="1" stop-color="rgba(8,12,26,.95)"/></linearGradient></defs><path d="M6 34 C14 24 22 22 32 26 C42 22 50 24 58 34 C50 32 44 33 38 37 L32 33 L26 37 C20 33 14 32 6 34 Z" fill="url(#fc{$faction.faction_id})" stroke="rgba(255,255,255,.4)" stroke-width="1.2"/><path d="M32 10 L43 28 L32 52 L21 28 Z" fill="url(#fc{$faction.faction_id})" stroke="rgba(255,255,255,.6)" stroke-width="1.4"/><path d="M32 20 L38 30 L32 44 L26 30 Z" fill="rgba(255,255,255,.92)"/></svg>{/if}</div>
                    <div class="rp_name" style="color:{$faction.faction_color};">{$faction.faction_name}</div>
                </div>
                <div class="rp_desc">{$faction.faction_desc}</div>

                <div class="rp_bonuses">
                        {if $faction.bonus_ship_time != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> T. naves<span class="bval">{$faction.bonus_ship_time}%</span></div>{/if}
                    {if $faction.bonus_build_time != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> T. construcción<span class="bval">{$faction.bonus_build_time}%</span></div>{/if}
                    {if $faction.bonus_defense_time != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> T. defensas<span class="bval">{$faction.bonus_defense_time}%</span></div>{/if}
                    {if $faction.bonus_research_time != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg> T. investigación<span class="bval">{$faction.bonus_research_time}%</span></div>{/if}
                    {if $faction.bonus_flight_time != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/><path d="M17.5 8a2.5 2.5 0 1 1 2 4H2"/></svg> T. de vuelo<span class="bval">{$faction.bonus_flight_time}%</span></div>{/if}
                    {if $faction.bonus_fuel != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16"/><path d="M2 21h12"/><path d="M14 9h2a2 2 0 0 1 2 2v7a2 2 0 0 0 2 2 2 2 0 0 0 2-2v-9l-3-3"/><path d="M7 7h4"/></svg> Combustible<span class="bval">{$faction.bonus_fuel}%</span></div>{/if}
                    {if $faction.bonus_resources != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m2 20 8.5-8.5"/><path d="M12.5 8.5 14 10"/><path d="M10 7c3.5-2.5 8-2 10.5 1.5-2.5-1-5.5-.5-7.5 1"/><path d="m14 4.5-4 4"/></svg> Producción<span class="bval">+{$faction.bonus_resources}%</span></div>{/if}
                    {if $faction.bonus_defense_cost != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Coste defensas<span class="bval">{$faction.bonus_defense_cost}%</span></div>{/if}
                    {if $faction.bonus_research_cost != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Coste investigación<span class="bval">{$faction.bonus_research_cost}%</span></div>{/if}
                    {if $faction.bonus_ship_cost != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Coste naves<span class="bval">{$faction.bonus_ship_cost}%</span></div>{/if}
                    {if $faction.bonus_trader_cost != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18"/><path d="M5 7h14"/><path d="m5 7-3 7a3.5 3.5 0 0 0 7 0z"/><path d="m19 7-3 7a3.5 3.5 0 0 0 7 0z"/><path d="M7 21h10"/></svg> Coste mercantes<span class="bval">{$faction.bonus_trader_cost}%</span></div>{/if}
                    {if $faction.bonus_expeditions != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2 6.3-6.4 2.1 2.1-6.4z"/></svg> Expediciones<span class="bval">+{$faction.bonus_expeditions}</span></div>{/if}
                    {if $faction.bonus_exp_resources != 0}<div class="rp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Rec. expedición<span class="bval">+{$faction.bonus_exp_resources}%</span></div>{/if}
                </div>

                {if !$hasChosen}
                    <button type="button" class="rp_select_btn">Seleccionar</button>
                {elseif $hasChosen && $myFaction && $myFaction.faction_id == $faction.faction_id}
                    <button type="button" class="rp_select_btn current_btn" disabled><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Elección actual</button>
                {/if}
            </div>
            {/foreach}
        </div>

        {if !$hasChosen}
        <div class="rp_footer">
            <div class="rp_hint" id="rp_hint"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Debes elegir una raza y una facción antes de confirmar.</div>
            <button type="submit" class="rp_confirm" id="rp_submit" disabled>Confirmar elección</button>
        </div>
        {else}
        <div class="rp_footer">
            <div class="rp_hint">Ya has elegido tu raza y facción. Esta decisión es permanente.</div>
        </div>
        {/if}
    </form>

</div>
</div>

<script>
(function(){
    var raceInput    = document.getElementById('rp_race_input');
    var factionInput = document.getElementById('rp_faction_input');
    var submitBtn    = document.getElementById('rp_submit');
    var hint         = document.getElementById('rp_hint');

    if (!raceInput || !factionInput) return;

    document.querySelectorAll('.rp_card[data-type]').forEach(function(card){
        card.addEventListener('click', function(){
            var type = card.dataset.type;
            var id   = card.dataset.id;

            document.querySelectorAll('.rp_card[data-type="'+type+'"]').forEach(function(c){
                c.classList.remove('selected');
            });
            card.classList.add('selected');

            if (type === 'race')    raceInput.value = id;
            if (type === 'faction') factionInput.value = id;

            if (raceInput.value > 0 && factionInput.value > 0) {
                hint.textContent = ' Listo. Pulsa "Confirmar elección".';
                hint.style.color = '#4aff88';
                submitBtn.disabled = false;
            } else {
                var falta = (raceInput.value == 0) ? 'una raza' : 'una facción';
                hint.textContent = ' Aún te falta elegir ' + falta + '.';
                hint.style.color = '#ef4444';
                submitBtn.disabled = true;
            }
        });
    });
})();
</script>
{/block}