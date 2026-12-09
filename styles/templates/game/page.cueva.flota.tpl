{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ═══ v7.31 — NAVEGACIÓN ENTRE LOS 4 MINIJUEGOS (mismo estilo commnav
   que Pachinko/Crash): Hundir la Flota · Ajedrez Pirata · Pachinko · Crash ═══ *}
<div class="ws-cats commnav gamestopnav">
	<a href="game.php?page=cuevaFlota" class="ws-cat{if $smarty.get.juego|default:'' ne 'ajedrez'} here{/if}"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 18c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/><path d="M4 13l2-7h12l2 7"/><path d="M4 13h16"/></svg> Hundir la Flota</a>
	<a href="game.php?page=cuevaFlota&juego=ajedrez" class="ws-cat{if $smarty.get.juego|default:'' eq 'ajedrez'} here{/if}"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a4 4 0 0 1 4 4c0 1.7-.9 2.9-2.2 3.4L15 17H9l1.2-6.6C8.9 9.9 8 8.7 8 7a4 4 0 0 1 4-4z"/><path d="M7 21h10"/><path d="M8 17h8"/></svg> Ajedrez Pirata</a>
	<a href="game.php?page=minijuegopachinko" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v.01"/><path d="M12 16v.01"/></svg> Pachinko Pirata</a>
	<a href="game.php?page=minijuegocrash" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17l6-6 4 4 8-8"/><path d="M17 7h4v4"/></svg> Crash del Corsario</a>
</div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.cueva.flota.tpl === *}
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


{assign var=juego_actual value="flota"}
{if isset($juego) && $juego == 'ajedrez'}{assign var=juego_actual value="ajedrez"}{/if}
{if $smarty.get.juego|default:'' == 'ajedrez'}{assign var=juego_actual value="ajedrez"}{/if}

<style>
{literal}
:root {
    --cueva-bg: rgba(13, 21, 40, 0.82);
    --cueva-bg-hover: rgba(30, 41, 59, 0.85);
    --cueva-border: #22314e;
    --cueva-cyan: #00e0ff;
    --cueva-gold: #f5b73e;
    --cueva-green: #4aff88;
    --cueva-red: #ef4444;
    --cueva-purple: #8b5cf6;
}

.cueva_wrap { max-width: 1200px; margin: 20px auto; padding: 15px; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; position: relative; }
/* Orbes flotantes decorativos del fondo */
.cueva_wrap::before, .cueva_wrap::after {
    content: ""; position: fixed; border-radius: 50%; pointer-events: none; z-index: 0;
    filter: blur(60px); opacity: .35;
}
.cueva_wrap::before { width: 340px; height: 340px; left: -120px; top: 10%; background: radial-gradient(circle, rgba(0,224,255,.4), transparent 70%); animation: cuevaOrbe 11s ease-in-out infinite; }
.cueva_wrap::after  { width: 300px; height: 300px; right: -110px; bottom: 8%; background: radial-gradient(circle, rgba(245,183,62,.35), transparent 70%); animation: cuevaOrbe 13s ease-in-out infinite reverse; }
@keyframes cuevaOrbe { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(30px,-40px) scale(1.15); } }
.cueva_wrap > * { position: relative; z-index: 1; }

/* HEADER */
.cueva_header_top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; gap: 10px; flex-wrap: wrap; }
.btn_volver {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(13, 21, 40, 0.8); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
    border: 1px solid #22314e; color: #00e0ff;
    padding: 9px 18px; border-radius: 10px; font-size: 13px; font-weight: 700;
    text-decoration: none; text-transform: uppercase; transition: all 0.3s ease;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
}
.btn_volver:hover {
    background: rgba(0, 224, 255, 0.12); border-color: #00e0ff; color: #fff;
    box-shadow: 0 0 18px rgba(0, 224, 255, 0.4); transform: translateX(-3px);
}
.cueva_titulo { font-size: clamp(20px, 3vw, 26px); color: #fff; text-shadow: 0 0 14px rgba(0, 224, 255, 0.55); font-weight: 800; display: flex; align-items: center; gap: 10px; }
.cueva_titulo svg { width: 26px; height: 26px; color: var(--cueva-gold); filter: drop-shadow(0 0 10px rgba(245,183,62,.5)); animation: cuevaFloat 3.8s ease-in-out infinite; }
@keyframes cuevaFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }

/* Tarjetas de vidrio con profundidad */
.cueva_card {
    background: var(--cueva-bg);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    border: 1px solid var(--cueva-border);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255,255,255,.05);
    transition: transform .3s ease, border-color .3s ease, box-shadow .3s ease;
}
.cueva_card:hover {
    transform: translateY(-3px);
    border-color: rgba(0, 224, 255, 0.45);
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.5), 0 0 24px rgba(0, 224, 255, 0.08);
}
.cueva_card_header {
    font-size: 16px; color: var(--cueva-cyan); font-weight: 700;
    border-bottom: 1px solid rgba(0, 224, 255, 0.22);
    padding-bottom: 10px; margin-bottom: 15px;
    display: flex; justify-content: space-between; align-items: center;
}
.cueva_card_header svg { width: 18px; height: 18px; vertical-align: -4px; filter: drop-shadow(0 0 6px rgba(0,224,255,.5)); }

/* Saldos */
.cueva_saldos { display: flex; gap: 16px; font-size: 14px; color: #cbd5e1; flex-wrap: wrap; }
.cueva_saldos span { background: rgba(0, 0, 0, 0.35); padding: 7px 14px; border-radius: 10px; border-left: 3px solid var(--cueva-cyan); box-shadow: inset 0 1px 0 rgba(255,255,255,.05); }
.cueva_saldos b { color: var(--cueva-gold); }

/* Formulario */
.cueva_form_row { display: flex; gap: 15px; align-items: flex-end; flex-wrap: wrap; }
.cueva_input_group { display: flex; flex-direction: column; gap: 5px; }
.cueva_input_group label { font-size: 11px; color: #8fa3c8; font-weight: 600; text-transform: uppercase; letter-spacing: .6px; }
.cueva_input, .cueva_select {
    background: rgba(0, 0, 0, 0.45); border: 1px solid var(--cueva-border);
    color: #fff; padding: 10px 15px; border-radius: 10px; font-size: 14px;
    outline: none; transition: all 0.25s;
    box-shadow: inset 0 2px 6px rgba(0,0,0,.45);
}
.cueva_input:focus, .cueva_select:focus { border-color: var(--cueva-cyan); box-shadow: 0 0 14px rgba(0, 224, 255, 0.3), inset 0 2px 6px rgba(0,0,0,.45); }
.cueva_input { width: 130px; }

/* Botones con brillo y presión 3D */
.cueva_btn {
    padding: 10px 20px; border: none; border-radius: 10px; cursor: pointer;
    font-weight: 700; font-size: 13px; text-transform: uppercase; letter-spacing: 1px;
    transition: all 0.25s; display: inline-flex; align-items: center; gap: 8px;
    position: relative; overflow: hidden; color: #fff;
}
.cueva_btn svg { width: 15px; height: 15px; }
.cueva_btn:hover { transform: translateY(-2px); }
.cueva_btn:active { transform: translateY(0) scale(.98); }
.cueva_btn_cyan { background: linear-gradient(135deg, #0052b4, #0099ff); box-shadow: 0 8px 20px rgba(0, 153, 255, 0.35), inset 0 1px 0 rgba(255,255,255,.3); }
.cueva_btn_gold { background: linear-gradient(135deg, #b45309, #f59e0b 55%, #fbbf24); box-shadow: 0 8px 20px rgba(245, 158, 11, 0.35), inset 0 1px 0 rgba(255,255,255,.3); }
.cueva_btn_green { background: linear-gradient(135deg, #15803d, #22c55e); box-shadow: 0 8px 20px rgba(34, 197, 94, 0.35), inset 0 1px 0 rgba(255,255,255,.3); }
.cueva_btn_red { background: linear-gradient(135deg, #b91c1c, #ef4444); box-shadow: 0 8px 20px rgba(239, 68, 68, 0.35), inset 0 1px 0 rgba(255,255,255,.25); }
.cueva_btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

/* Tablas */
.cueva_table { width: 100%; border-collapse: collapse; font-size: 13px; }
.cueva_table th { text-align: left; padding: 10px; color: #8fa3c8; border-bottom: 1px solid var(--cueva-border); font-size: 11px; text-transform: uppercase; letter-spacing: .6px; }
.cueva_table td { padding: 12px 10px; border-bottom: 1px solid rgba(30, 41, 59, 0.55); color: #cbd5e1; vertical-align: middle; }
.cueva_table tbody tr { transition: background .2s ease, transform .2s ease; }
.cueva_table tbody tr:hover { background: rgba(0, 224, 255, 0.05); }

/* Badges con brillo */
.cueva_badge { padding: 4px 9px; border-radius: 6px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .4px; }
.badge_ntx { background: rgba(59, 130, 246, 0.18); color: #93c5fd; border: 1px solid #3b82f6; box-shadow: 0 0 10px rgba(59,130,246,.25); }
.badge_untx { background: rgba(251, 191, 36, 0.16); color: #fde047; border: 1px solid #fbbf24; box-shadow: 0 0 10px rgba(251,191,36,.25); }
.badge_deut { background: rgba(74, 255, 136, 0.16); color: #86efac; border: 1px solid #4aff88; box-shadow: 0 0 10px rgba(74,255,136,.25); }
.badge_dust { background: rgba(139, 92, 246, 0.16); color: #c4b5fd; border: 1px solid #8b5cf6; box-shadow: 0 0 10px rgba(139,92,246,.25); }
.badge_blocked { background: rgba(255, 255, 255, 0.08); color: #94a3b8; border: 1px solid #475569; }

/* Alertas con entrada animada */
.cueva_alert { padding: 12px 15px; border-radius: 10px; margin-bottom: 15px; font-weight: 600; display: none; font-size: 14px; animation: cuevaAlerta .3s ease; }
@keyframes cuevaAlerta { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; transform: none; } }
.alert_error { background: rgba(239, 68, 68, 0.16); border: 1px solid #ef4444; color: #fca5a5; box-shadow: 0 0 18px rgba(239,68,68,.2); }
.alert_success { background: rgba(74, 255, 136, 0.14); border: 1px solid #4aff88; color: #86efac; box-shadow: 0 0 18px rgba(74,255,136,.2); }
.alert_info { background: rgba(0, 224, 255, 0.14); border: 1px solid #00e0ff; color: #67e8f9; box-shadow: 0 0 18px rgba(0,224,255,.2); }

/* Modal Planeta */
.cueva_modal { display: none; position: fixed; inset: 0; background: rgba(2, 6, 14, 0.85); z-index: 9999; backdrop-filter: blur(5px); -webkit-backdrop-filter: blur(5px); align-items: center; justify-content: center; }
.cueva_modal_content { background: linear-gradient(165deg, rgba(17, 26, 46, .97), rgba(9, 14, 26, .98)); padding: 28px; border-radius: 16px; border: 1px solid var(--cueva-cyan); width: min(380px, 92vw); text-align: center; box-shadow: 0 0 44px rgba(0, 224, 255, 0.25), 0 20px 40px rgba(0,0,0,.5); animation: cuevaPop .3s ease; }
@keyframes cuevaPop { from { opacity: 0; transform: scale(.92) translateY(10px); } to { opacity: 1; transform: none; } }
.cueva_modal_content h3 { color: var(--cueva-cyan); margin-top: 0; }

/* Pantalla de Búsqueda con RADAR */
.cueva_search_screen {
    text-align: center; padding: 40px 20px; position: relative;
    background: rgba(2, 8, 18, 0.45); border-radius: 14px; border: 1px solid rgba(0, 224, 255, 0.35);
    overflow: hidden;
}
.cueva_search_screen::before {
    content: ""; position: absolute; left: 50%; top: 42%; width: 340px; height: 340px; margin: -170px 0 0 -170px;
    border-radius: 50%;
    background: conic-gradient(from 0deg, rgba(0, 224, 255, 0.45), rgba(0,224,255,.08) 55deg, transparent 80deg, transparent 360deg);
    animation: cuevaRadar 2.6s linear infinite; opacity: .5; pointer-events: none;
}
.cueva_search_screen::after {
    content: ""; position: absolute; left: 50%; top: 42%; width: 210px; height: 210px; margin: -105px 0 0 -105px;
    border-radius: 50%; border: 1px solid rgba(0, 224, 255, 0.4);
    animation: cuevaAnillo 2.6s ease-out infinite; pointer-events: none;
}
@keyframes cuevaRadar { to { transform: rotate(360deg); } }
@keyframes cuevaAnillo { 0% { transform: scale(.4); opacity: .9; } 100% { transform: scale(1.6); opacity: 0; } }
.cueva_timer {
    font-size: clamp(2.6rem, 8vw, 3.5rem); font-weight: 800; color: var(--cueva-gold);
    text-shadow: 0 0 24px rgba(251, 191, 36, 0.6); margin: 15px 0; position: relative;
    font-family: 'Courier New', monospace;
}
@media (max-width: 720px) {
    .cueva_card { padding: 15px; overflow-x: auto; }
    .cueva_form_row { gap: 10px; }
    .cueva_table { font-size: 12px; min-width: 480px; }
    .cueva_table th, .cueva_table td { padding: 8px 6px; }
}

/* v3.2 — botón de sonido + confeti de victoria */
.cueva_sfx_btn { position:absolute; top:10px; right:10px; z-index:50; width:42px; height:42px; border-radius:12px; border:1px solid rgba(0,224,255,.35); background:rgba(13,21,40,.85); color:#00e0ff; cursor:pointer; display:flex; align-items:center; justify-content:center; box-shadow:0 6px 16px rgba(0,0,0,.4); transition:.25s; }
.cueva_sfx_btn svg { width:20px; height:20px; }
.cueva_sfx_btn:hover { transform:translateY(-2px); box-shadow:0 0 14px rgba(0,224,255,.4); }
.cueva_sfx_btn.off { color:#64748b; border-color:#334155; }
.cp_confeti { position:fixed; top:-12px; z-index:9992; width:9px; height:14px; border-radius:2px; pointer-events:none; animation:cpCae linear forwards; }
@keyframes cpCae { 0% { transform:translateY(-20px) rotate(0); opacity:1 } 100% { transform:translateY(105vh) rotate(720deg); opacity:.2 } }
</style>
{/literal}

<div class="cueva_wrap">

    <!-- HEADER CON BOTÓN VOLVER -->
    <div class="cueva_header_top">
        <a href="game.php?page=cueva" class="btn_volver">
            <span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg></span> Volver al Mercado
        </a>
        <div class="cueva_titulo">
            {if $juego_actual == 'ajedrez'}
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="6" r="3"/><path d="M9.5 9 8 20h8L14.5 9"/><path d="M6 20h12"/></svg></span> Ajedrez Pirata
            {else}
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 15h18l-2 5H5z"/><path d="M6 15V9h12v6"/><path d="M9 9V5h6v4"/></svg></span> Hundir la Flota
            {/if}
        </div>
    </div>

    <!-- ALERTAS -->
    <div id="cueva_alert" class="cueva_alert"></div>

    <!-- SALDOS -->
    <div class="cueva_card" style="padding: 15px 20px;">
        <div class="cueva_saldos">
            <span>Tu saldo: <b>{$saldo_riel|number_format:0:',':'.'} {$moneda_riel}</b></span>
            <span>Materia Oscura: <b>{$saldo_darkmatter|number_format:0:',':'.'}</b></span>
            {if $factor_riel == 2}
                <span style="border-left-color: var(--cueva-gold); color: var(--cueva-gold);">Modo Internacional (Apuesta x2)</span>
            {/if}
        </div>
    </div>

    <!-- CREAR MESA (FORMULARIO) -->
    <div class="cueva_card" id="cueva_card_crear">
        <div class="cueva_card_header">
            <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg> Crear Mesa</span>
        </div>
        
        <div class="cueva_form_row">
            <div class="cueva_input_group">
                <label>Tipo de Apuesta</label>
                <select id="cueva_tipo" class="cueva_select">
                    {if $tipo_riel == 'NTX'}
                        <option value="NTX">NTX-20</option>
                    {else}
                        <option value="UNTX">UNTX-20</option>
                    {/if}
                    {if $planetas|@count > 0}
                        <option value="DEUT">Deuterio</option>
                    {/if}
                    <option value="DUST">Materia Oscura</option>
                </select>
            </div>

            <div class="cueva_input_group" id="cueva_box_planeta" style="display:none;">
                <label>Planeta (Deuterio)</label>
                <select id="cueva_planeta" class="cueva_select">
                    {foreach from=$planetas item=p}
                        <option value="{$p.id}">{$p.name} - {$p.deuterium|number_format:0:',':'.'}</option>
                    {/foreach}
                </select>
            </div>

            <div class="cueva_input_group">
                <label>Apuesta Base</label>
                <input type="number" id="cueva_apuesta" class="cueva_input" min="1" value="100">
            </div>

            <div class="cueva_input_group">
                <label>&nbsp;</label>
                <div style="font-size: 13px; color: #94a3b8; padding-bottom: 10px;" id="cueva_costo"></div>
            </div>

            <div class="cueva_input_group">
                <label>&nbsp;</label>
                <button type="button" id="cueva_btn_crear" class="cueva_btn cueva_btn_green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Crear Mesa</button>
            </div>
            
            <div class="cueva_input_group">
                <label>&nbsp;</label>
                <button type="button" id="cueva_btn_buscar" class="cueva_btn cueva_btn_gold"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Búsqueda Rápida</button>
            </div>
        </div>
    </div>

    <!-- PANTALLA DE BÚSQUEDA (OCULTA POR DEFECTO) -->
    <div class="cueva_card" id="cueva_pantalla_busqueda" style="display: none;">
        <div class="cueva_card_header" style="justify-content: center; border-bottom: none;">
            <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg> Buscando Partida...</span>
        </div>
        <div class="cueva_search_screen">
            <p style="color: #cbd5e1; font-size: 1.1rem; margin-bottom: 0;">Buscando rival con tus mismas condiciones. Si no aparece nadie, tu sala se creará automáticamente en:</p>
            <div class="cueva_timer" id="cueva_timer_contador">05:00</div>
            <p style="color: #94a3b8; font-size: 13px; margin-bottom: 25px;">No cierres esta ventana.</p>
            <button type="button" id="cueva_btn_cancelar_busqueda" class="cueva_btn cueva_btn_red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> Cancelar Búsqueda</button>
        </div>
    </div>

    <!-- MIS PARTIDAS -->
    {if $mis_partidas|@count > 0}
    <div class="cueva_card">
        <div class="cueva_card_header">
            {if $juego_actual == 'ajedrez'}
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="6" r="3"/><path d="M9.5 9 8 20h8L14.5 9"/><path d="M6 20h12"/></svg> Mis Partidas Activas</span>
            {else}
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 15h18l-2 5H5z"/><path d="M6 15V9h12v6"/><path d="M9 9V5h6v4"/></svg> Mis Partidas Activas</span>
            {/if}
        </div>
        <table class="cueva_table">
            <thead>
                <tr>
                    <th>Sala</th>
                    <th>Rival</th>
                    <th>Moneda</th>
                    <th>Pozo</th>
                    <th>Estado</th>
                    <th>Acción</th>
                </tr>
            </thead>
            <tbody>
                {foreach from=$mis_partidas item=pa}
                <tr>
                    <td>#{$pa.sala_id}</td>
                    <td>{if $pa.rival}{$pa.rival}{else}<i>Esperando rival...</i>{/if}</td>
                    <td><span class="cueva_badge badge_{$pa.tipo_apuesta|lower}">{$pa.moneda_label}</span></td>
                    <td style="color: var(--cueva-gold); font-weight: bold;">{$pa.pozo|number_format:0:',':'.'}</td>
                    <td>
                        {if $juego_actual == 'ajedrez'}
                            {if $pa.fase == 'esperando'}
                                <span style="color: var(--cueva-gold); font-weight: bold;">Esperando rival...</span>
                            {elseif $pa.fase == 'jugando'}
                                {if $pa.mi_turno}
                                    <span style="color: var(--cueva-green); font-weight: bold;">¡Tu Turno!</span>
                                {else}
                                    Turno del Rival
                                {/if}
                            {else}
                                Finalizada
                            {/if}
                        {else}
                            {if $pa.fase == 'colocacion'}
                                Colocando flota
                            {elseif $pa.fase == 'disparos'}
                                {if $pa.mi_turno}
                                    <span style="color: var(--cueva-green); font-weight: bold;">¡Tu Turno!</span>
                                {else}
                                    Turno del Rival
                                {/if}
                            {/if}
                        {/if}
                    </td>
                    <td>
                        {if $juego_actual == 'ajedrez'}
                            <a href="game.php?page=cuevaAjedrez&sala={$pa.sala_id}" class="cueva_btn cueva_btn_cyan" style="padding: 6px 12px; font-size: 11px; text-decoration: none;">Entrar</a>
                        {else}
                            {if $pa.fase == 'colocacion' || $pa.mi_turno}
                                <a href="game.php?page=cuevaPartida&sala={$pa.sala_id}" class="cueva_btn cueva_btn_cyan" style="padding: 6px 12px; font-size: 11px; text-decoration: none;">Entrar</a>
                            {else}
                                <a href="game.php?page=cuevaPartida&sala={$pa.sala_id}" class="cueva_btn" style="padding: 6px 12px; font-size: 11px; background: #334155; color: #fff; text-decoration: none;">Ver Tablero</a>
                            {/if}
                        {/if}
                        {if $juego_actual == 'flota' && $pa.fase == 'colocacion' && $pa.es_creador}
                            <button type="button" class="cueva_btn cueva_btn_red btn-cancelar" data-sala="{$pa.sala_id}" style="padding: 6px 12px; font-size: 11px;">Cancelar</button>
                        {/if}
                        {if $juego_actual == 'ajedrez' && $pa.es_creador && $pa.fase == 'esperando'}
                            <button type="button" class="cueva_btn cueva_btn_red btn-cancelar" data-sala="{$pa.sala_id}" style="padding: 6px 12px; font-size: 11px;">Cancelar</button>
                        {/if}
                        {if $juego_actual == 'ajedrez' && $pa.es_creador && $pa.fase == 'jugando'}
                            <button type="button" class="cueva_btn cueva_btn_red btn-cancelar" data-sala="{$pa.sala_id}" style="padding: 6px 12px; font-size: 11px;">Cancelar</button>
                        {/if}
                    </td>
                </tr>
                {/foreach}
            </tbody>
        </table>
    </div>
    {/if}

    <!-- SALAS ABIERTAS -->
    <div class="cueva_card">
        <div class="cueva_card_header">
            {if $juego_actual == 'ajedrez'}
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="6" r="3"/><path d="M9.5 9 8 20h8L14.5 9"/><path d="M6 20h12"/></svg> Salas Abiertas</span>
            {else}
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 10c2-3 4-3 6 0s4 3 6 0 4-3 6 0"/><path d="M2 16c2-3 4-3 6 0s4 3 6 0 4-3 6 0"/></svg> Salas Abiertas</span>
            {/if}
        </div>
        
        {if $salas|@count == 0}
            <div style="text-align: center; color: #94a3b8; padding: 20px;">No hay salas abiertas. ¡Creá una!</div>
        {else}
        <table class="cueva_table">
            <thead>
                <tr>
                    <th>Creador</th>
                    <th>Moneda</th>
                    <th>Apuesta</th>
                    <th>Pozo</th>
                    <th>Creada</th>
                    <th>Acción</th>
                </tr>
            </thead>
            <tbody>
                {foreach from=$salas item=s}
                <tr>
                    <td style="font-weight: bold; color: #fff;">{$s.creador}</td>
                    <td><span class="cueva_badge badge_{$s.tipo_apuesta|lower}">{$s.moneda_label}</span></td>
                    <td>{$s.apuesta_base|number_format:0:',':'.'}</td>
                    <td style="color: var(--cueva-gold); font-weight: bold;">{$s.pozo|number_format:0:',':'.'}</td>
                    <td style="font-size: 11px; color: #64748b;">{$s.fecha_creacion}</td>
                    <td>
                        {if $s.compatible}
                            {if $s.tipo_apuesta == 'DEUT'}
                                <button type="button" class="cueva_btn cueva_btn_green btn-aceptar-deut" data-sala="{$s.id}" style="padding: 6px 12px; font-size: 11px;">Aceptar (Elegir Planeta)</button>
                            {else}
                                <button type="button" class="cueva_btn cueva_btn_green btn-aceptar" data-sala="{$s.id}" style="padding: 6px 12px; font-size: 11px;">Aceptar</button>
                            {/if}
                        {else}
                            <span class="cueva_badge badge_blocked">Otra Moneda</span>
                        {/if}
                    </td>
                </tr>
                {/foreach}
            </tbody>
        </table>
        {/if}
    </div>

</div>

<!-- MODAL PARA ELEGIR PLANETA AL ACEPTAR DEUTERIO -->
<div id="cueva_modal_planeta" class="cueva_modal">
    <div class="cueva_modal_content">
        <h3>Elegir Planeta</h3>
        <p style="color: #cbd5e1; font-size: 13px; margin-bottom: 15px;">Selecciona desde qué planeta vas a apostar el deuterio.</p>
        <select id="cueva_modal_select_planeta" class="cueva_select" style="width: 100%; margin-bottom: 15px;">
            {foreach from=$planetas item=p}
                <option value="{$p.id}">{$p.name} - {$p.deuterium|number_format:0:',':'.'}</option>
            {/foreach}
        </select>
        <div style="display: flex; gap: 10px; justify-content: center;">
            <button type="button" id="cueva_modal_cancelar" class="cueva_btn cueva_btn_red" style="padding: 8px 15px;">Cancelar</button>
            <button type="button" id="cueva_modal_confirmar" class="cueva_btn cueva_btn_green" style="padding: 8px 15px;">Confirmar</button>
        </div>
    </div>
</div>

<script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
<script>
{literal}
/* v3.2 — CuevaSFX: sonidos de la Cueva Pirata generados POR CÓDIGO
   (Web Audio API — CERO archivos externos, CERO emojis). Incluye el
   botón de sonido con preferencia persistente y el confeti de victoria. */
var CuevaSFX = (function(){
    var ctx = null;
    var activo = true;
    try { activo = localStorage.getItem('cueva_sfx') !== '0'; } catch (e) {}
    function getCtx() {
        if (!activo) return null;
        try {
            var AC = window.AudioContext || window.webkitAudioContext;
            if (!AC) return null;
            if (!ctx) ctx = new AC();
            if (ctx.state === 'suspended') { ctx.resume(); }
            return ctx;
        } catch (e) { return null; }
    }
    function tono(t, f0, f1, dur, tipo, vol) {
        var c = getCtx(); if (!c) return;
        var o = c.createOscillator(), g = c.createGain();
        o.type = tipo || 'sine';
        o.frequency.setValueAtTime(f0, t);
        if (f1 && f1 !== f0) { o.frequency.exponentialRampToValueAtTime(f1, t + dur); }
        g.gain.setValueAtTime(0.0001, t);
        g.gain.exponentialRampToValueAtTime(vol || 0.15, t + 0.015);
        g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
        o.connect(g); g.connect(c.destination);
        o.start(t); o.stop(t + dur + 0.05);
    }
    function ruido(t, dur, f0, f1, vol) {
        var c = getCtx(); if (!c) return;
        var n = Math.max(1, Math.floor(c.sampleRate * dur));
        var buf = c.createBuffer(1, n, c.sampleRate);
        var d = buf.getChannelData(0);
        for (var i = 0; i < n; i++) { d[i] = (Math.random() * 2 - 1) * (1 - i / n); }
        var src = c.createBufferSource(); src.buffer = buf;
        var flt = c.createBiquadFilter(); flt.type = 'lowpass';
        flt.frequency.setValueAtTime(f0 || 1200, t);
        if (f1) { flt.frequency.exponentialRampToValueAtTime(f1, t + dur); }
        var g = c.createGain();
        g.gain.setValueAtTime(vol || 0.25, t);
        g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
        src.connect(flt); flt.connect(g); g.connect(c.destination);
        src.start(t);
    }
    function play(nombre) {
        try {
            var c = getCtx(); if (!c) return;
            var t = c.currentTime + 0.01;
            switch (nombre) {
                case 'click':   tono(t, 520, 700, 0.07, 'square', 0.06); break;
                case 'ok':      tono(t, 523, 0, 0.10, 'triangle', 0.12); tono(t + 0.09, 659, 0, 0.10, 'triangle', 0.12); tono(t + 0.18, 784, 0, 0.16, 'triangle', 0.12); break;
                case 'err':     tono(t, 200, 150, 0.18, 'sawtooth', 0.12); tono(t + 0.15, 160, 120, 0.22, 'sawtooth', 0.10); break;
                case 'disparo': ruido(t, 0.18, 2200, 300, 0.30); tono(t, 320, 90, 0.16, 'sawtooth', 0.10); break;
                case 'agua':    ruido(t, 0.5, 900, 200, 0.22); tono(t, 220, 80, 0.30, 'sine', 0.08); break;
                case 'tocado':  ruido(t, 0.45, 1600, 180, 0.40); tono(t, 140, 45, 0.35, 'square', 0.18); break;
                case 'hundido': ruido(t, 0.8, 1800, 90, 0.50); tono(t, 120, 35, 0.60, 'sawtooth', 0.22); ruido(t + 0.4, 0.5, 500, 80, 0.30); tono(t + 0.45, 80, 40, 0.40, 'sine', 0.18); break;
                case 'victoria': tono(t, 523, 0, 0.16, 'triangle', 0.14); tono(t + 0.13, 659, 0, 0.16, 'triangle', 0.14); tono(t + 0.26, 784, 0, 0.16, 'triangle', 0.14); tono(t + 0.39, 1047, 0, 0.30, 'triangle', 0.14); tono(t + 0.72, 1047, 0, 0.45, 'triangle', 0.12); break;
                case 'derrota': tono(t, 392, 370, 0.30, 'triangle', 0.14); tono(t + 0.30, 330, 300, 0.30, 'triangle', 0.12); tono(t + 0.60, 262, 220, 0.50, 'triangle', 0.12); break;
                case 'move':    tono(t, 300, 240, 0.06, 'triangle', 0.14); ruido(t, 0.05, 1500, 800, 0.08); break;
                case 'captura': tono(t, 240, 180, 0.08, 'square', 0.13); ruido(t, 0.18, 800, 200, 0.20); break;
                case 'jaque':   tono(t, 880, 880, 0.12, 'square', 0.10); tono(t + 0.14, 880, 880, 0.12, 'square', 0.10); break;
                case 'mate':    tono(t, 660, 660, 0.18, 'sawtooth', 0.12); tono(t + 0.20, 550, 550, 0.18, 'sawtooth', 0.12); tono(t + 0.42, 440, 330, 0.50, 'sawtooth', 0.16); ruido(t + 0.42, 0.6, 900, 100, 0.30); break;
                case 'turno':   tono(t, 988, 0, 0.10, 'sine', 0.10); tono(t + 0.10, 1319, 0, 0.18, 'sine', 0.10); break;
            }
        } catch (e) {}
    }
    function confeti() {
        var colores = ['#f5b73e', '#00e0ff', '#ffffff', '#4aff88', '#ff88aa'];
        for (var i = 0; i < 46; i++) {
            var p = document.createElement('div');
            p.className = 'cp_confeti';
            p.style.left = (Math.random() * 100) + 'vw';
            p.style.background = colores[i % colores.length];
            p.style.animationDuration = (0.9 + Math.random() * 0.8) + 's';
            p.style.animationDelay = (Math.random() * 0.5) + 's';
            document.body.appendChild(p);
            (function(node){ setTimeout(function(){ node.remove(); }, 2800); })(p);
        }
    }
    function boton(contenedor) {
        if (!contenedor || document.getElementById('cueva_sfx_btn')) return;
        var b = document.createElement('button');
        b.id = 'cueva_sfx_btn'; b.type = 'button';
        b.title = 'Sonidos de la Cueva Pirata (activar/desactivar)';
        var icoOn  = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5L6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/></svg>';
        var icoOff = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5L6 9H2v6h4l5 4z"/><line x1="22" y1="9" x2="16" y2="15"/><line x1="16" y1="9" x2="22" y2="15"/></svg>';
        function pintar() {
            b.className = 'cueva_sfx_btn' + (activo ? ' on' : ' off');
            b.innerHTML = activo ? icoOn : icoOff;
        }
        pintar();
        b.addEventListener('click', function(e) {
            e.stopPropagation();
            activo = !activo;
            try { localStorage.setItem('cueva_sfx', activo ? '1' : '0'); } catch (e2) {}
            pintar();
            if (activo) { play('ok'); }
        });
        contenedor.appendChild(b);
    }
    return { play: play, confeti: confeti, boton: boton };
})();
{/literal}
</script>

<script>
{literal}
(function(){
    var URL_AJAX = 'game.php?page=cuevaAjax';
    var FACTOR   = {/literal}{$factor_riel}{literal};
    var MONEDA   = '{/literal}{$moneda_riel}{literal}';
    var JUEGO    = '{/literal}{$juego_actual}{literal}';
    var URL_TABLERO = (JUEGO === 'ajedrez') ? 'game.php?page=cuevaAjedrez' : 'game.php?page=cuevaPartida';

    var intervaloPolling = null;
    var intervaloContador = null;
    var salaBusquedaActual = null;

    // v3.1: preservar el icono SVG de los botones al cambiar el texto
    function btnBusy($btn, texto) { $btn.data('html_original', $btn.html()).prop('disabled', true).text(texto); }
    function btnReset($btn) { var h = $btn.data('html_original'); if (h) { $btn.html(h); } $btn.prop('disabled', false); }

    function actualizarFormulario() {
        var tipo = $('#cueva_tipo').val();
        
        if (tipo === 'DEUT') {
            $('#cueva_box_planeta').show();
        } else {
            $('#cueva_box_planeta').hide();
        }

        var base = parseInt($('#cueva_apuesta').val() || 0, 10);
        if (tipo === 'UNTX') {
            $('#cueva_costo').html('Costo real: <b style="color:var(--cueva-gold)">' + (base*2) + ' UNTX-20</b>');
        } else if (tipo === 'NTX') {
            $('#cueva_costo').html('Costo real: <b style="color:var(--cueva-cyan)">' + base + ' NTX-20</b>');
        } else {
            $('#cueva_costo').html('');
        }
    }
    $('#cueva_tipo').on('change', actualizarFormulario);
    $('#cueva_apuesta').on('input', actualizarFormulario);
    actualizarFormulario();

    function msg(tipo, texto) {
        CuevaSFX.play((tipo === 'error') ? 'err' : (texto.indexOf('¡Rival encontrado') !== -1) ? 'victoria' : 'ok');
        var cls = 'alert_info';
        if (tipo === 'error') cls = 'alert_error';
        if (tipo === 'success') cls = 'alert_success';
        
        $('#cueva_alert').attr('class', 'cueva_alert ' + cls).html(texto).fadeIn();
        if (tipo !== 'error') {
            setTimeout(function(){ $('#cueva_alert').fadeOut(); }, 4000);
        }
        $('html, body').animate({ scrollTop: 0 }, 300);
    }

    // Función para iniciar la búsqueda con contador
    function iniciarBusquedaUI(salaId, tiempoInicial) {
        salaBusquedaActual = salaId;
        $('#cueva_card_crear').slideUp();
        $('#cueva_pantalla_busqueda').slideDown();

        // Si el tiempo no es válido, forzamos 5 minutos por defecto
        var tiempoRestante = parseInt(tiempoInicial);
        if (isNaN(tiempoRestante) || tiempoRestante <= 0) {
            tiempoRestante = 300; 
        }

        if (intervaloContador) clearInterval(intervaloContador);
        if (intervaloPolling) clearInterval(intervaloPolling);

        // Actualizar el texto inmediatamente para que no se vea el 05:00 si ya pasó tiempo
        var m = Math.floor(tiempoRestante / 60);
        var s = tiempoRestante % 60;
        $('#cueva_timer_contador').text((m<10?'0':'')+m+':'+(s<10?'0':'')+s);

        // Contador visual (baja 1 segundo a la vez)
        intervaloContador = setInterval(function() {
            tiempoRestante--;
            var minutos = Math.floor(tiempoRestante / 60);
            var segundos = tiempoRestante % 60;
            var formato = (minutos < 10 ? "0" : "") + minutos + ":" + (segundos < 10 ? "0" : "") + segundos;
            
            $('#cueva_timer_contador').text(formato);

            if (tiempoRestante <= 0) {
                clearInterval(intervaloContador);
                // FORZAR VERIFICACIÓN AL LLEGAR A CERO
                $.post(URL_AJAX, { accion: 'check_busqueda' }, function(res) {
                    if (res.status === 'now_public') {
                        msg('info', 'No se encontró rival. Tu sala se ha creado y es pública.');
                        setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + res.sala_id; }, 1500);
                    } else if (res.status === 'matched') {
                        msg('success', '¡Rival encontrado! Iniciando partida...');
                        setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + res.sala_id; }, 1500);
                    }
                });
            }
        }, 1000);

        // Polling al servidor cada 5 segundos
        intervaloPolling = setInterval(function() {
            $.post(URL_AJAX, { accion: 'check_busqueda' })
            .done(function(res) {
                if (res.status === 'matched') {
                    detenerBusqueda();
                    msg('success', '¡Rival encontrado! Iniciando partida...');
                    setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + res.sala_id; }, 1500);
                } 
                else if (res.status === 'now_public') {
                    detenerBusqueda();
                    msg('info', 'No se encontró rival. Tu sala ahora es pública.');
                    setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + res.sala_id; }, 1500);
                } 
                else if (res.status === 'not_found') {
                    detenerBusqueda();
                    msg('error', 'La búsqueda fue cancelada.');
                    setTimeout(function(){ location.reload(); }, 2000);
                }
            });
        }, 5000);
    }

    // Función para detener los intervalos
    function detenerBusqueda() {
        if (intervaloPolling) clearInterval(intervaloPolling);
        if (intervaloContador) clearInterval(intervaloContador);
    }

    // EVENTO: Crear Sala
    $('#cueva_btn_crear').on('click', function(e){
        e.preventDefault();
        var tipo = $('#cueva_tipo').val();
        var apuesta = $('#cueva_apuesta').val();
        var planeta = (tipo === 'DEUT') ? $('#cueva_planeta').val() : null;

        if (apuesta <= 0) { msg('error', 'Apuesta inválida'); return; }

        var $btn = $(this);
        btnBusy($btn, 'Creando...');
        
        $.post(URL_AJAX, { accion: 'crear_sala', tipo: tipo, apuesta: apuesta, planeta: planeta, juego: JUEGO })
        .done(function(r){
            if (r.ok) {
                msg('success', '¡Sala creada! Yendo al tablero...');
                setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + r.sala_id; }, 1000);
            } else {
                msg('error', r.error || 'Error desconocido');
                btnReset($btn);
            }
        })
        .fail(function(){
            msg('error', 'Error de conexión');
            btnReset($btn);
        });
    });

    // EVENTO: Búsqueda Rápida
    $('#cueva_btn_buscar').on('click', function(e){
        e.preventDefault();
        var tipo = $('#cueva_tipo').val();
        var apuesta = $('#cueva_apuesta').val();
        var planeta = (tipo === 'DEUT') ? $('#cueva_planeta').val() : null;

        if (apuesta <= 0) { msg('error', 'Apuesta inválida'); return; }

        var $btn = $(this);
        btnBusy($btn, 'Buscando...');

        $.post(URL_AJAX, { accion: 'buscar_rapida', tipo: tipo, apuesta: apuesta, planeta: planeta, juego: JUEGO })
        .done(function(r){
            if (r.ok) {
                if (r.matcheada) {
                    msg('success', '¡Rival encontrado! Iniciando partida...');
                    setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + r.sala_id; }, 1500);
                } else {
                    // Activamos la pantalla de búsqueda con contador
                    iniciarBusquedaUI(r.sala_id, 300);
                }
            } else {
                msg('error', r.error || 'Error desconocido');
                btnReset($btn);
            }
        })
        .fail(function(){
            msg('error', 'Error de conexión');
            btnReset($btn);
        });
    });

    // EVENTO: Cancelar Búsqueda (cuando está en el contador)
    $('#cueva_btn_cancelar_busqueda').on('click', function(e){
        e.preventDefault();
        if (!salaBusquedaActual) return;
        
        var $btn = $(this);
        btnBusy($btn, 'Cancelando...');
        
        $.post(URL_AJAX, { accion: 'cancelar_sala', sala: salaBusquedaActual })
        .done(function(r){
            detenerBusqueda();
            if (r.ok) {
                msg('success', 'Búsqueda cancelada. Apuesta devuelta.');
                setTimeout(function(){ location.reload(); }, 1200);
            } else {
                msg('error', r.error || 'No se pudo cancelar.');
                setTimeout(function(){ location.reload(); }, 2000);
            }
        })
        .fail(function(){
            detenerBusqueda();
            msg('error', 'Error de conexión');
            setTimeout(function(){ location.reload(); }, 2000);
        });
    });

    // Aceptar Sala (Moneda Normal)
    $(document).on('click', '.btn-aceptar', function(e){
        e.preventDefault();
        var sala = $(this).data('sala');
        if (!confirm('¿Aceptar la sala #' + sala + '?')) return;

        var $btn = $(this);
        btnBusy($btn, 'Uniendo...');

        $.post(URL_AJAX, { accion: 'aceptar_sala', sala: sala, juego: JUEGO })
        .done(function(r){
            if (r.ok) {
                msg('success', '¡Partida iniciada! Yendo al tablero...');
                setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + sala; }, 1000);
            } else {
                msg('error', r.error || 'Error desconocido');
                btnReset($btn);
            }
        })
        .fail(function(){
            msg('error', 'Error de conexión');
            btnReset($btn);
        });
    });

    // Aceptar Sala (Deuterio - Pide Planeta)
    var salaDeuterioPendiente = null;
    $(document).on('click', '.btn-aceptar-deut', function(e){
        e.preventDefault();
        salaDeuterioPendiente = $(this).data('sala');
        $('#cueva_modal_planeta').css('display', 'flex');
    });

    $('#cueva_modal_cancelar').on('click', function(e){
        e.preventDefault();
        salaDeuterioPendiente = null;
        $('#cueva_modal_planeta').hide();
    });

    $('#cueva_modal_confirmar').on('click', function(e){
        e.preventDefault();
        var planeta = $('#cueva_modal_select_planeta').val();
        if (!salaDeuterioPendiente || !planeta) return;

        var sala = salaDeuterioPendiente;
        var $btn = $(this);
        btnBusy($btn, 'Uniendo...');

        $.post(URL_AJAX, { accion: 'aceptar_sala', sala: sala, planeta: planeta, juego: JUEGO })
        .done(function(r){
            if (r.ok) {
                msg('success', '¡Partida iniciada!');
                setTimeout(function(){ location.href = URL_TABLERO + '&sala=' + sala; }, 1000);
            } else {
                msg('error', r.error || 'Error desconocido');
                btnReset($btn);
            }
        })
        .fail(function(){
            msg('error', 'Error de conexión');
            btnReset($btn);
        });
    });

    // Cancelar Sala (en la lista de partidas)
    $(document).on('click', '.btn-cancelar', function(e){
        e.preventDefault();
        var sala = $(this).data('sala');
        if (!confirm('¿Cancelar la sala #' + sala + '? Se te devolverá la apuesta.')) return;

        var $btn = $(this);
        btnBusy($btn, 'Cancelando...');

        $.post(URL_AJAX, { accion: 'cancelar_sala', sala: sala })
        .done(function(r){
            if (r.ok) {
                msg('success', 'Sala cancelada. Apuesta devuelta.');
                setTimeout(function(){ location.reload(); }, 1200);
            } else {
                msg('error', r.error || 'Error desconocido');
                btnReset($btn);
            }
        })
        .fail(function(){
            msg('error', 'Error de conexión');
            btnReset($btn);
        });
    });

    // AUTO-DETECTAR BÚSQUEDA AL CARGAR (v3.1): el servidor informa sala_id y
    // tiempo exacto; nada de adivinar escaneando la tabla del DOM.
    $(document).on('click', '.cueva_btn, .btn_volver', function(){ CuevaSFX.play('click'); });
    CuevaSFX.boton(document.querySelector('.cueva_wrap'));

    $(document).ready(function() {
        $.post(URL_AJAX, { accion: 'check_busqueda' })
        .done(function(res) {
            if (res.status === 'waiting' && res.sala_id) {
                iniciarBusquedaUI(res.sala_id, res.time_left);
            } else if (res.status === 'matched' || res.status === 'now_public') {
                location.href = URL_TABLERO + '&sala=' + res.sala_id;
            }
        });
    });

})();
{/literal}
</script>

</div>

{/block}