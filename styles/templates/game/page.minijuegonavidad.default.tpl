{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>
    {* v2.8 — navegación entre los 6 mini juegos (un botón solo si su módulo está activo) *}
    <div class="ws-cats commnav gamestopnav">
        {if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Mini Torneos</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><path d="M8 20v2h8v-2"/><path d="m12.5 17-.5-1-.5 1h1z"/><path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/></svg> Cueva Pirata</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg> Rifas</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/><circle cx="12" cy="12" r="1"/></svg> Lotería</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/></svg> Golpe de Topo</a>{/if}
        <a href="game.php?page=minijuegopachinko" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg> Pachinko</a>
        <a href="game.php?page=minijuegocrash" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg> Crash</a>
        {if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Memoria Navideña</a>{/if}
    </div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.minijuegonavidad.default.tpl === *}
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


<style>
/* Estilos idénticos a los que te pasé antes, pero SIN la sección de Ranking */
.astronavidad_wrap {
    background: rgba(15, 23, 42, 0.75);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 15px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    max-width: 900px;
    margin: 15px auto;
    color: #cbd5e1;
    font-family: 'Segoe UI', Roboto, sans-serif;
}
.astronavidad_header {
    background: linear-gradient(135deg, rgba(200, 30, 30, 0.85), rgba(150, 20, 20, 0.85));
    border-left: 4px solid #ffdd88;
    border-radius: 10px;
    padding: 12px 18px;
    font-weight: 700;
    font-size: 15px;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: #ffffff;
    margin-bottom: 15px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
    text-align: center;
}
.astronavidad_stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 15px;
}
.astronavidad_stat_card {
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid rgba(148, 163, 184, 0.3);
    border-radius: 10px;
    padding: 10px;
    text-align: center;
}
.astronavidad_stat_label {
    font-size: 10px;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
}
.astronavidad_stat_value {
    font-size: 16px;
    font-weight: 700;
    color: #cbd5e1;
    font-family: 'Courier New', monospace;
}
.astronavidad_stat_value.cyan { color: #00e0ff; }
.astronavidad_cooldown {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid #ef4444;
    border-left: 4px solid #ef4444;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 15px;
    text-align: center;
    animation: astronavidad_pulse 2s infinite;
}
@keyframes astronavidad_pulse {
    0%, 100% { box-shadow: 0 0 15px rgba(239, 68, 68, 0.5); }
    50%      { box-shadow: 0 0 25px rgba(239, 68, 68, 0.85); }
}
.astronavidad_cooldown_title {
    color: #ef4444;
    font-weight: 700;
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
}
.astronavidad_cooldown_time {
    font-family: 'Courier New', monospace;
    font-size: 24px;
    font-weight: 700;
    color: #ffffff;
}
.astronavidad_game_panel {
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 15px;
}
.astronavidad_controls {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    margin-bottom: 15px;
    flex-wrap: wrap;
}
.astronavidad_control_item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    font-weight: 600;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.astronavidad_control_value {
    font-family: 'Courier New', monospace;
    font-size: 20px;
    font-weight: 700;
    color: #00e0ff;
    min-width: 40px;
    text-align: center;
}
.astronavidad_control_value.warning { color: #fbbf24; }
.astronavidad_control_value.danger { color: #ef4444; animation: astronavidad_pulse 0.8s infinite; }
.astronavidad_start_btn {
    background: linear-gradient(135deg, rgba(74, 255, 136, 0.85), rgba(0, 200, 100, 0.85));
    color: #0f1624;
    border: 2px solid #4aff88;
    border-radius: 8px;
    padding: 10px 25px;
    font-size: 13px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
    cursor: pointer;
    transition: all 0.25s ease;
    box-shadow: 0 0 20px rgba(74, 255, 136, 0.4);
    font-family: 'Segoe UI', sans-serif;
}
.astronavidad_start_btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #4aff88, #00ff88);
    transform: translateY(-2px);
    box-shadow: 0 0 30px rgba(74, 255, 136, 0.8);
}
.astronavidad_start_btn:disabled {
    background: rgba(100, 116, 139, 0.4);
    border-color: #64748b;
    color: #94a3b8;
    cursor: not-allowed;
    box-shadow: none;
    opacity: 0.6;
}
/* v2.4.36 (petición del propietario, foto): tablero con marco dorado */
.astronavidad_board {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    max-width: 540px;
    margin: 0 auto;
    padding: 10px;
    background: rgba(4, 10, 20, 0.5);
    border: 1px solid rgba(217, 169, 60, 0.28);
    border-radius: 14px;
    box-shadow: inset 0 2px 18px rgba(0,0,0,.55), 0 4px 16px rgba(0,0,0,.4);
}
/* ─── v2.4.36 REDISEÑO DE CARTAS (petición del propietario, foto): el
       reverso.webp se veía recortado/descentrado dentro de las cartas, así
       que el reverso ahora se DIBUJA POR CÓDIGO (SVG navideño dorado sobre
       verde profundo) y las caras llevan marco dorado con tapete azul noche
       para que las imágenes 1.75:1 (norio/germanio) floten sin bandas feas.
       Formato apaisado 1.5:1 de v2.4.33 se conserva (es el de las imágenes
       1248x832). CERO emojis: todo SVG por código según convención. ─── */
.astronavidad_card {
    position: relative;
    width: 100%;
    padding-bottom: 66.66%;
    perspective: 600px;
    cursor: pointer;
    transition: transform .2s ease;
}
.astronavidad_card:not(.flipped):not(.matched):hover { transform: translateY(-2px); }
.astronavidad_card_inner {
    position: absolute;
    inset: 0;
    transition: transform 0.6s;
    transform-style: preserve-3d;
}
.astronavidad_card.flipped .astronavidad_card_inner {
    transform: rotateY(180deg);
}
.astronavidad_card_face {
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden; /* v7.44 — volteo fiable en todos los navegadores */
    overflow: hidden;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    border: 2px solid #d9a93c;
    box-shadow: inset 0 0 0 1px rgba(247,215,116,.25), inset 0 5px 16px rgba(0,0,0,.6), 0 3px 8px rgba(0,0,0,.5);
    background-size: contain;
    background-position: center;
    background-repeat: no-repeat;
}
/* reverso: verde navideño + SVG dorado dibujado por código (lo inyecta el JS) */
.astronavidad_card_back {
    background: linear-gradient(160deg, #10341f, #0a2415 55%, #10341f);
    color: #64748b;
}
.astronavidad_card_back svg { display: block; width: 100%; height: 100%; }
/* cara: tapete azul noche tras la ilustración */
.astronavidad_card_front {
    background-color: #0a1626;
    /* v7.34 — FIX: sin background-size/position el navegador pintaba la
       imagen a tamaño NATURAL (1248x832) dentro de una carta de ~90px y
       solo se veía la esquina superior izquierda (fondo oscuro de la escena
       → cartas "negras"). Ahora la imagen cubre la carta y queda centrada:
       los jugadores ven el objeto completo para encontrar las parejas. */
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    transform: rotateY(180deg);
}
/* v7.44 — identidad de la cara: icono en medallon + nombre en cinta dorada */
.astronavidad_face_stack {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 7%;
    z-index: 2;
}
.astronavidad_face_icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 52%;
    aspect-ratio: 1 / 1;
    padding: 9%;
    box-sizing: border-box;
    background: rgba(6, 12, 22, 0.66);
    border: 1.5px solid rgba(217, 169, 60, 0.55);
    border-radius: 50%;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.65);
}
.astronavidad_face_icon svg { display: block; width: 100%; height: 100%; }
.astronavidad_face_name {
    font-weight: 800;
    font-size: 11px;
    line-height: 1;
    letter-spacing: 0.5px;
    color: #ffe9b0;
    background: rgba(6, 12, 22, 0.78);
    border: 1px solid rgba(217, 169, 60, 0.55);
    border-radius: 6px;
    padding: 3px 7px;
    white-space: nowrap;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.6);
}
@media (max-width: 720px) {
    .astronavidad_face_name { font-size: 9px; padding: 2px 5px; }
}
.astronavidad_card.matched .astronavidad_card_front {
    border-color: #4aff88;
    box-shadow: inset 0 0 0 1px rgba(74,255,136,.35), inset 0 5px 16px rgba(0,0,0,.6), 0 0 18px rgba(74,255,136,.55);
}
.astronavidad_result {
    background: linear-gradient(135deg, rgba(74, 255, 136, 0.15), rgba(0, 200, 100, 0.15));
    border: 2px solid #4aff88;
    border-radius: 10px;
    padding: 20px;
    margin-top: 15px;
    text-align: center;
    animation: astronavidad_pulse 2s infinite;
}
.astronavidad_result.error {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.15), rgba(180, 50, 50, 0.15));
    border-color: #ef4444;
}
.astronavidad_result_title {
    font-size: 18px;
    font-weight: 800;
    color: #4aff88;
    margin-bottom: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
}
.astronavidad_result.error .astronavidad_result_title { color: #ef4444; }
.astronavidad_result_body {
    font-size: 13px;
    color: #cbd5e1;
    line-height: 1.8;
}
.astronavidad_result_reward {
    font-size: 14px;
    color: #fbbf24;
    font-weight: 700;
    margin-top: 8px;
}
.hidden { display: none !important; }
@media (max-width: 720px) {
    .astronavidad_stats { grid-template-columns: 1fr; }
    .astronavidad_controls { flex-direction: column; }
    .astronavidad_board { grid-template-columns: repeat(4, 1fr); gap: 5px; }
    .astronavidad_card_face { font-size: 24px; }
}
</style>

<div class="astronavidad_wrap">

    <div class="astronavidad_header"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2 6 10h12z"/><path d="M12 7 5 16h14z"/><path d="M12 22v-4"/></svg> Memoria Navideña</div>

    <div class="astronavidad_stats">
        <div class="astronavidad_stat_card">
            <div class="astronavidad_stat_label">Última partida</div>
            <div class="astronavidad_stat_value cyan">
                {if $navidad_stats.last_play > 0}
                    Hace {$navidad_stats.last_play|date_format:"%H:%M"}
                {else}
                    Nunca
                {/if}
            </div>
        </div>
        <div class="astronavidad_stat_card">
            <div class="astronavidad_stat_label">Partidas hoy</div>
            <div class="astronavidad_stat_value">{$navidad_stats.plays_today}</div>
        </div>
        <div class="astronavidad_stat_card">
            <div class="astronavidad_stat_label">Partidas totales</div>
            <div class="astronavidad_stat_value">{$navidad_stats.total_plays}</div>
        </div>
    </div>

    <div id="navidad_cooldown_box" class="astronavidad_cooldown {if $navidad_stats.can_play}hidden{/if}">
        <div class="astronavidad_cooldown_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="m5 3-2 3M19 3l2 3"/></svg> Cooldown activo</div>
        <div class="astronavidad_cooldown_time" id="navidad_cooldown_timer">{$navidad_stats.cooldown_text}</div>
        <div style="font-size: 11px; margin-top: 8px; color: #94a3b8;">Podés volver a jugar cuando termine el contador</div>
    </div>

    <div class="astronavidad_game_panel">
        <div class="astronavidad_controls">
            <div class="astronavidad_control_item">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Tiempo: <span class="astronavidad_control_value" id="navidad_timer">{$navidad_config.duration}</span>s
            </div>
            <div class="astronavidad_control_item">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Parejas: <span class="astronavidad_control_value" id="navidad_pairs">0</span>/10
            </div>
            <button id="navidad_start_btn" class="astronavidad_start_btn" {if !$navidad_stats.can_play}disabled{/if}><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 4l12 8-12 8z"/></svg> Iniciar Juego</button>
        </div>

        <div class="astronavidad_board" id="navidad_board"></div>

        <div id="navidad_result" class="astronavidad_result hidden">
            <div class="astronavidad_result_title" id="navidad_result_title">¡Fin del juego!</div>
            <div class="astronavidad_result_body" id="navidad_result_body"></div>
            <div class="astronavidad_result_reward" id="navidad_result_reward"></div>
        </div>
    </div>
</div>

{/block}

{block name="script" append}
<script>
/* v7.53 — FIX ERROR SMARTY "Unexpected ':'": el JS de arriba usa object
   literals que Smarty intentaba compilar como etiquetas suyas -> Syntax
   error al compilar la pagina (la linea del literal de METAL). Ahora el
   JS entero va dentro de un bloque literal: Smarty NO lo toca. Los 2
   valores que venian de PHP se pasan por variables globales ANTES del
   bloque literal:
     NAVIDAD_CONFIG        (antes var CONFIG con el JSON de PHP)
     NAVIDAD_COOLDOWN_LEFT (antes el if de Smarty dentro del JS)
   La logica del juego NO cambia ni una linea. */
var NAVIDAD_CONFIG = {$navidad_config_json};
var NAVIDAD_COOLDOWN_LEFT = {if !$navidad_stats.can_play}{$navidad_stats.cooldown_left}{else}0{/if};
{literal}
(function() {
    'use strict';
    
    var CONFIG = NAVIDAD_CONFIG;
    var PAIRS = 10;
    var BASE_PATH = 'styles/theme/gow/minijuego/navidad/';
    var IMAGES = { 
        1: BASE_PATH + 'metal.webp', 
        2: BASE_PATH + 'cristal.webp', 
        3: BASE_PATH + 'deuterio.webp', 
        4: BASE_PATH + 'nave.webp', 
        5: BASE_PATH + 'defensa.webp', 
        6: BASE_PATH + 'mo.webp', 
        7: BASE_PATH + 'cofres.webp', 
        8: BASE_PATH + 'especial.webp',
        // ASTROIO v2.4.13 — recursos nuevos
        9: BASE_PATH + 'norio.webp', 
        10: BASE_PATH + 'germanio.webp'
    };
    /* v7.44 — identidad de cada carta: icono SVG por codigo (cero emojis,
       convencion del proyecto) + nombre. Es lo que el jugador ve SIEMPRE al
       voltear, aunque la foto tarde: las dos cartas de una pareja son
       identicas entre si y distinguibles de las demas. */
    var FACE_META = {
        1:  {name: 'METAL',     icon: '<svg viewBox="0 0 64 64"><path d="M8 50 H56 L51 43 H13 Z" fill="#9aa3b2" stroke="#6c7583" stroke-width="2"/><path d="M10 43 L18 35 H34 L42 43 Z" fill="#cfd6e0" stroke="#7d8794" stroke-width="2"/><path d="M26 35 L32 28 H46 L52 35 Z" fill="#e9eef5" stroke="#7d8794" stroke-width="2"/></svg>'},
        2:  {name: 'CRISTAL',   icon: '<svg viewBox="0 0 64 64"><path d="M32 8 L44 26 L32 56 L20 26 Z" fill="#7fe4ff" stroke="#2aa7cc" stroke-width="2"/><path d="M32 8 L38 26 L32 56 L26 26 Z" fill="#c8f4ff"/><path d="M16 30 L22 38 L14 50 Z" fill="#9feaff" stroke="#2aa7cc" stroke-width="2"/><path d="M48 30 L42 38 L50 50 Z" fill="#9feaff" stroke="#2aa7cc" stroke-width="2"/></svg>'},
        3:  {name: 'DEUTERIO',  icon: '<svg viewBox="0 0 64 64"><rect x="26" y="8" width="12" height="8" rx="2" fill="#9ae66e"/><path d="M28 16 V26 L16 48 a6 6 0 0 0 6 8 h20 a6 6 0 0 0 6-8 L36 26 V16 Z" fill="#123c1e" stroke="#3ecf5a" stroke-width="2"/><path d="M22 36 h20 l6 12 a6 6 0 0 1-6 8 H22 a6 6 0 0 1-6-8 Z" fill="#37d24a"/><circle cx="28" cy="44" r="2.4" fill="#c9ffd0"/><circle cx="36" cy="47" r="1.8" fill="#c9ffd0"/></svg>'},
        4:  {name: 'NAVE',      icon: '<svg viewBox="0 0 64 64"><path d="M6 40 Q22 28 42 30 L58 34 L42 40 Z" fill="#e8eef6" stroke="#5a7896" stroke-width="2"/><path d="M24 30 Q36 18 50 26 L42 30 Z" fill="#7cc4ff" stroke="#5a7896" stroke-width="2"/><circle cx="46" cy="34" r="3" fill="#37e0ff"/><path d="M10 40 L2 47 L16 45 Z" fill="#ff9d3c"/></svg>'},
        5:  {name: 'DEFENSA',   icon: '<svg viewBox="0 0 64 64"><rect x="26" y="16" width="26" height="9" rx="3" fill="#a8723a" stroke="#5e3a17" stroke-width="2" transform="rotate(20 39 20)"/><circle cx="54" cy="30" r="4" fill="#7d5326" stroke="#5e3a17" stroke-width="2"/><circle cx="32" cy="42" r="11" fill="#8a5a2b" stroke="#5e3a17" stroke-width="2"/><circle cx="32" cy="42" r="4.5" fill="#ffd77a"/></svg>'},
        6:  {name: 'M. OSCURA', icon: '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="16" fill="#2a0a3e"/><path d="M32 20 A12 12 0 0 1 44 32" stroke="#b06cff" stroke-width="3" fill="none"/><path d="M32 25 A7 7 0 0 1 39 32" stroke="#d9a9ff" stroke-width="2.5" fill="none"/><path d="M32 44 A12 12 0 0 1 20 32" stroke="#8a4bd6" stroke-width="3" fill="none"/><circle cx="32" cy="32" r="3.4" fill="#e8ccff"/></svg>'},
        7:  {name: 'COFRES',    icon: '<svg viewBox="0 0 64 64"><path d="M10 28 Q10 14 32 14 Q54 14 54 28 Z" fill="#a8723a" stroke="#5e3a17" stroke-width="2"/><rect x="10" y="28" width="44" height="22" rx="3" fill="#8a5a2b" stroke="#5e3a17" stroke-width="2"/><rect x="28" y="24" width="8" height="12" rx="2" fill="#ffd77a" stroke="#8a6a1a" stroke-width="1.5"/><circle cx="32" cy="29" r="1.6" fill="#8a6a1a"/></svg>'},
        8:  {name: 'ESPECIAL',  icon: '<svg viewBox="0 0 64 64"><rect x="12" y="26" width="40" height="26" rx="3" fill="#c0392b" stroke="#7e1f14" stroke-width="2"/><rect x="28" y="26" width="8" height="26" fill="#ffd77a"/><path d="M32 26 C26 12 16 14 20 22 C23 27 28 26 32 26 Z" fill="#ffb347"/><path d="M32 26 C38 12 48 14 44 22 C41 27 36 26 32 26 Z" fill="#ffb347"/><circle cx="32" cy="39" r="3.5" fill="#ffe08a"/></svg>'},
        9:  {name: 'NORIO',     icon: '<svg viewBox="0 0 64 64"><path d="M18 18 H46 L49 52 a4 4 0 0 1-4 4 H19 a4 4 0 0 1-4-4 Z" fill="#c0392b" stroke="#7e1f14" stroke-width="2"/><ellipse cx="32" cy="18" rx="14" ry="4" fill="#e05d3a"/><path d="M32 30 c5 6 7 9 7 13 a7 7 0 0 1-14 0 c0-4 2-7 7-13 Z" fill="#ff9d3c"/><path d="M32 36 c2.5 3.5 3.5 5.5 3.5 8 a3.5 3.5 0 0 1-7 0 c0-2.5 1-4.5 3.5-8 Z" fill="#ffe08a"/></svg>'},
        10: {name: 'GERMANIO',  icon: '<svg viewBox="0 0 64 64"><path d="M20 14 H44 L54 28 L32 54 L10 28 Z" fill="#9fe8ff" stroke="#2a86b8" stroke-width="2"/><path d="M20 14 L26 28 L32 14 L38 28 L44 14 M10 28 H54 M26 28 L32 54 L38 28" stroke="#2a86b8" stroke-width="1.6" fill="none"/><path d="M20 14 L44 14 L54 28 H10 Z" fill="#c8f4ff" opacity=".7"/></svg>'}
    };
    /* v2.4.36: el reverso ya no carga reverso.png (se veía recortado y
       descentrado en las cartas); se dibuja por código, imposible de romper */
    var SVG_REVERSO = '<svg viewBox="0 0 300 200" preserveAspectRatio="xMidYMid meet" aria-hidden="true"> <defs> <radialGradient id="anr_glow" cx="50%" cy="50%" r="55%"> <stop offset="0" stop-color="rgba(247,215,116,0.16)"/><stop offset="1" stop-color="rgba(247,215,116,0)"/> </radialGradient> <linearGradient id="anr_gold" x1="0" y1="0" x2="0" y2="1"> <stop offset="0" stop-color="#f7d774"/><stop offset=".5" stop-color="#dcae44"/><stop offset="1" stop-color="#b8862b"/> </linearGradient> <filter id="anr_soft" x="-40%" y="-40%" width="180%" height="180%"> <feGaussianBlur stdDeviation="1.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge> </filter> </defs> <rect width="300" height="200" fill="url(#anr_glow)"/> <rect x="8" y="8" width="284" height="184" rx="9" fill="none" stroke="url(#anr_gold)" stroke-width="2.4"/> <rect x="15" y="15" width="270" height="170" rx="6" fill="none" stroke="url(#anr_gold)" stroke-width="1" opacity=".65"/> <g stroke="url(#anr_gold)" stroke-width="1.6" fill="none" opacity=".9"> <path d="M26 34 q0 -10 10 -10"/><path d="M274 34 q0 -10 -10 -10"/> <path d="M26 166 q0 10 10 10"/><path d="M274 166 q0 10 -10 10"/> </g> <g fill="url(#anr_gold)" opacity=".95"> <circle cx="36" cy="24" r="1.8"/><circle cx="264" cy="24" r="1.8"/> <circle cx="36" cy="176" r="1.8"/><circle cx="264" cy="176" r="1.8"/> <circle cx="150" cy="26" r="1.5"/><circle cx="150" cy="174" r="1.5"/> </g> <g filter="url(#anr_soft)" stroke="url(#anr_gold)" stroke-width="2.6" stroke-linecap="round" fill="none"> <g><path d="M150 100 L150 46"/><path d="M150 84 L140 74"/><path d="M150 84 L160 74"/><path d="M150 67 L142 59"/><path d="M150 67 L158 59"/><path d="M150 43 l3.6 4.2 -3.6 4.2 -3.6 -4.2 z" fill="url(#anr_gold)" stroke="none"/></g> <g transform="rotate(60 150 100)"><path d="M150 100 L150 46"/><path d="M150 84 L140 74"/><path d="M150 84 L160 74"/><path d="M150 67 L142 59"/><path d="M150 67 L158 59"/><path d="M150 43 l3.6 4.2 -3.6 4.2 -3.6 -4.2 z" fill="url(#anr_gold)" stroke="none"/></g> <g transform="rotate(120 150 100)"><path d="M150 100 L150 46"/><path d="M150 84 L140 74"/><path d="M150 84 L160 74"/><path d="M150 67 L142 59"/><path d="M150 67 L158 59"/><path d="M150 43 l3.6 4.2 -3.6 4.2 -3.6 -4.2 z" fill="url(#anr_gold)" stroke="none"/></g> <g transform="rotate(180 150 100)"><path d="M150 100 L150 46"/><path d="M150 84 L140 74"/><path d="M150 84 L160 74"/><path d="M150 67 L142 59"/><path d="M150 67 L158 59"/><path d="M150 43 l3.6 4.2 -3.6 4.2 -3.6 -4.2 z" fill="url(#anr_gold)" stroke="none"/></g> <g transform="rotate(240 150 100)"><path d="M150 100 L150 46"/><path d="M150 84 L140 74"/><path d="M150 84 L160 74"/><path d="M150 67 L142 59"/><path d="M150 67 L158 59"/><path d="M150 43 l3.6 4.2 -3.6 4.2 -3.6 -4.2 z" fill="url(#anr_gold)" stroke="none"/></g> <g transform="rotate(300 150 100)"><path d="M150 100 L150 46"/><path d="M150 84 L140 74"/><path d="M150 84 L160 74"/><path d="M150 67 L142 59"/><path d="M150 67 L158 59"/><path d="M150 43 l3.6 4.2 -3.6 4.2 -3.6 -4.2 z" fill="url(#anr_gold)" stroke="none"/></g> </g> <circle cx="150" cy="100" r="6.5" fill="url(#anr_gold)"/> <circle cx="150" cy="100" r="3" fill="#fff3d0"/> <g stroke="rgba(247,215,116,0.55)" stroke-width="1.3" stroke-linecap="round" fill="none"> <g transform="translate(66 52) scale(.85)"><path d="M0 -7 V7"/><path d="M-6 -3.5 L6 3.5"/><path d="M-6 3.5 L6 -3.5"/><path d="M-3.5 -6 L3.5 6"/><path d="M-3.5 6 L3.5 -6"/></g> <g transform="translate(234 52) scale(.85)"><path d="M0 -7 V7"/><path d="M-6 -3.5 L6 3.5"/><path d="M-6 3.5 L6 -3.5"/><path d="M-3.5 -6 L3.5 6"/><path d="M-3.5 6 L3.5 -6"/></g> <g transform="translate(66 148) scale(.85)"><path d="M0 -7 V7"/><path d="M-6 -3.5 L6 3.5"/><path d="M-6 3.5 L6 -3.5"/><path d="M-3.5 -6 L3.5 6"/><path d="M-3.5 6 L3.5 -6"/></g> <g transform="translate(234 148) scale(.85)"><path d="M0 -7 V7"/><path d="M-6 -3.5 L6 3.5"/><path d="M-6 3.5 L6 -3.5"/><path d="M-3.5 -6 L3.5 6"/><path d="M-3.5 6 L3.5 -6"/></g> </g> <g transform="translate(150 17)"><path d="M0 0 q-7 -6 -13 -1 q-6 5 2 8 q7 3 11 -7 z" fill="#2f9e44" stroke="#1e7a33" stroke-width="1"/><path d="M0 0 q7 -6 13 -1 q6 5 -2 8 q-7 3 -11 -7 z" fill="#37b24d" stroke="#1e7a33" stroke-width="1"/><circle cx="-3.5" cy="2" r="2.6" fill="#e03131"/><circle cx="1.5" cy="3.5" r="2.6" fill="#f03e3e"/><circle cx="3" cy="-.5" r="2.4" fill="#c92a2a"/></g> <g transform="translate(150 183) rotate(180)"><path d="M0 0 q-7 -6 -13 -1 q-6 5 2 8 q7 3 11 -7 z" fill="#2f9e44" stroke="#1e7a33" stroke-width="1"/><path d="M0 0 q7 -6 13 -1 q6 5 -2 8 q-7 3 -11 -7 z" fill="#37b24d" stroke="#1e7a33" stroke-width="1"/><circle cx="-3.5" cy="2" r="2.6" fill="#e03131"/><circle cx="1.5" cy="3.5" r="2.6" fill="#f03e3e"/><circle cx="3" cy="-.5" r="2.4" fill="#c92a2a"/></g> </svg>';

    // v7.34 — Precarga de las 10 caras: sin esto, el primer volteo de cada
    // pareja descargaba ~500KB al instante y la carta se veía NEGRA un
    // instante (background-color) mientras llegaba la imagen.
    (function precargarCartas() {
        for (var pk in IMAGES) {
            var imgPk = new Image();
            imgPk.src = IMAGES[pk];
        }
    })();

    // Copiado exactamente del Topo: cooldownTimer dentro de gameState
    var gameState = {
        running: false, 
        pairsFound: 0, 
        timeLeft: CONFIG.duration, 
        token: null,
        cards: [], 
        flipped: [], 
        matched: [], 
        lock: false, 
        timer: null,
        cooldownTimer: null
    };
    
    var elTimer, elPairs, elStartBtn, elBoard, elResult, elResultTitle, elResultBody, elResultReward, elCooldownBox, elCooldownTimer;

    function formatCooldown(seconds) {
        seconds = parseInt(seconds, 10) || 0;
        if (seconds <= 0) return '0s';
        var h = Math.floor(seconds / 3600);
        var m = Math.floor((seconds % 3600) / 60);
        var s = seconds % 60;
        if (h > 0) return h + 'h ' + m + 'm';
        if (m > 0) return m + 'm ' + s + 's';
        return s + 's';
    }

    function showResult(title, body, reward, isError) {
        elResultTitle.textContent = title;
        elResultBody.innerHTML = body;
        elResultReward.innerHTML = reward || '';
        elResult.classList.remove('hidden');
        if (isError) elResult.classList.add('error');
        else elResult.classList.remove('error');
    }

    function hideResult() { elResult.classList.add('hidden'); }

    function createBoard() {
        elBoard.innerHTML = '';
        gameState.cards = [];
        gameState.flipped = [];
        gameState.matched = [];
        gameState.lock = false;

        var deck = [];
        for (var i = 1; i <= PAIRS; i++) { deck.push(i); deck.push(i); }
        for (var j = deck.length - 1; j > 0; j--) {
            var k = Math.floor(Math.random() * (j + 1));
            var tmp = deck[j]; deck[j] = deck[k]; deck[k] = tmp;
        }

        for (var idx = 0; idx < deck.length; idx++) {
            var pairId = deck[idx];
            var card = document.createElement('div');
            card.className = 'astronavidad_card';
            card.dataset.pair = pairId;

            var inner = document.createElement('div'); inner.className = 'astronavidad_card_inner';
            
            var back = document.createElement('div'); back.className = 'astronavidad_card_face astronavidad_card_back';
            back.innerHTML = SVG_REVERSO;
            
            var front = document.createElement('div'); front.className = 'astronavidad_card_face astronavidad_card_front';
            if (IMAGES[pairId]) {
                front.style.backgroundImage = 'url(' + IMAGES[pairId] + ')';
            }
            /* v7.44 — identidad SIEMPRE visible: icono + nombre dibujados en
               el DOM. Si la foto tarda o falla, la carta sigue siendo
               reconocible y las dos de la pareja son identicas. */
            var meta = FACE_META[pairId] || {icon: '', name: '?'};
            front.innerHTML = '<div class="astronavidad_face_stack">' +
                '<span class="astronavidad_face_icon">' + meta.icon + '</span>' +
                '<span class="astronavidad_face_name">' + meta.name + '</span></div>';

            inner.appendChild(back); inner.appendChild(front); card.appendChild(inner); elBoard.appendChild(card);
            gameState.cards.push(card);
        }
    }

    function flipCard(card) {
        if (!gameState.running || gameState.lock) return;
        if (card.classList.contains('flipped') || card.classList.contains('matched')) return;
        card.classList.add('flipped');
        gameState.flipped.push(card);
        if (gameState.flipped.length === 2) checkMatch();
    }

    function checkMatch() {
        gameState.lock = true;
        var c1 = gameState.flipped[0], c2 = gameState.flipped[1];
        if (c1.dataset.pair === c2.dataset.pair) {
            c1.classList.add('matched'); c2.classList.add('matched');
            gameState.matched.push(c1.dataset.pair);
            gameState.pairsFound++;
            elPairs.textContent = gameState.pairsFound;
            gameState.flipped = [];
            gameState.lock = false;
            if (gameState.pairsFound === PAIRS) endGame(true);
        } else {
            setTimeout(function() {
                c1.classList.remove('flipped'); c2.classList.remove('flipped');
                gameState.flipped = [];
                gameState.lock = false;
            }, 1000);
        }
    }

    function startTimer() {
        gameState.timer = setInterval(function() {
            if (!gameState.running) return;
            gameState.timeLeft--;
            elTimer.textContent = gameState.timeLeft;
            elTimer.classList.remove('warning', 'danger');
            if (gameState.timeLeft <= 5) elTimer.classList.add('danger');
            else if (gameState.timeLeft <= 10) elTimer.classList.add('warning');
            if (gameState.timeLeft <= 0) endGame(false);
        }, 1000);
    }

    function stopTimers() {
        if (gameState.timer) { clearInterval(gameState.timer); gameState.timer = null; }
    }

    function startGame() {
        elStartBtn.disabled = true;
        elStartBtn.textContent = ' Cargando...';
        hideResult();
        var xhr = new XMLHttpRequest();
        xhr.open('GET', 'game.php?page=minijuegonavidad&mode=start', true);
        xhr.onreadystatechange = function() {
            if (xhr.readyState !== 4) return;
            if (xhr.status !== 200) { onStartError('Error de conexión'); return; }
            var data; try { data = JSON.parse(xhr.responseText); } catch (e) { onStartError('Respuesta inválida'); return; }
            if (!data.success) {
                if (data.error === 'cooldown') onStartError('Cooldown activo: ' + (data.cooldown_text || ''));
                else onStartError('Error: ' + data.error);
                return;
            }
            gameState.token = data.token;
            beginGame();
        };
        xhr.send();
    }

    function onStartError(msg) {
        elStartBtn.disabled = false;
        elStartBtn.textContent = '▶ Iniciar Juego';
        showResult(' Error', msg, '', true);
    }

    function beginGame() {
        gameState.running = true;
        gameState.pairsFound = 0;
        gameState.timeLeft = CONFIG.duration;
        elTimer.textContent = CONFIG.duration;
        elPairs.textContent = '0';
        elTimer.classList.remove('warning', 'danger');
        elStartBtn.textContent = ' Jugando...';
        createBoard();
        startTimer();
    }

    function endGame(won) {
        if (!gameState.running) return;
        gameState.running = false;
        stopTimers();
        elStartBtn.disabled = true;
        elStartBtn.textContent = ' Guardando...';
        var parejas = gameState.matched;
        var xhr = new XMLHttpRequest();
        xhr.open('POST', 'game.php?page=minijuegonavidad&mode=finish', true);
        xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
        xhr.onreadystatechange = function() {
            if (xhr.readyState !== 4) return;
            if (xhr.status !== 200) { onEndError('Error de conexión'); return; }
            var data; try { data = JSON.parse(xhr.responseText); } catch (e) { onEndError('Respuesta inválida'); return; }
            if (!data.success) { onEndError('Error: ' + data.error); return; }
            onEndSuccess(data, won);
        };
        var body = 'token=' + encodeURIComponent(gameState.token);
        for (var i = 0; i < parejas.length; i++) body += '&parejas[]=' + encodeURIComponent(parejas[i]);
        xhr.send(body);
    }

    function onEndError(msg) {
        elStartBtn.textContent = '▶ Iniciar Juego';
        showResult(' Error al guardar', msg, '', true);
        startCooldownCountdown(CONFIG.cooldownHours * 3600);
    }

    function onEndSuccess(data, won) {
        var bodyHtml = 'Parejas encontradas: <strong style="color:#00e0ff;">' + data.parejas + '/10</strong>';
        var rewardHtml = '';
        if (data.recompensas && data.recompensas.length > 0) {
            rewardHtml = '<div style="margin-top:8px;">';
            for (var i = 0; i < data.recompensas.length; i++) rewardHtml += '<div style="color:#fbbf24; font-weight:700;"> ' + data.recompensas[i].texto + '</div>';
            rewardHtml += '</div>';
        } else {
            rewardHtml = '<span style="color:#94a3b8;">No encontraste ninguna pareja</span>';
        }
        var title = won ? ' ¡Completaste todas las parejas!' : ' ¡Fin del tiempo!';
        showResult(title, bodyHtml, rewardHtml, false);
        startCooldownCountdown(CONFIG.cooldownHours * 3600);
        setTimeout(function() { window.location.reload(); }, 5000);
        elStartBtn.textContent = ' Completado';
    }

    // ─── FUNCIÓN DEL COOLDOWN EXACTAMENTE IGUAL AL TOPO ───
    function startCooldownCountdown(seconds) {
        elCooldownBox.classList.remove('hidden');
        var remaining = parseInt(seconds, 10) || 0;
        
        if (gameState.cooldownTimer) {
            clearInterval(gameState.cooldownTimer);
        }
        
        function tick() {
            if (remaining <= 0) {
                clearInterval(gameState.cooldownTimer);
                elCooldownTimer.textContent = '¡Listo!';
                elStartBtn.disabled = false;
                elStartBtn.textContent = '▶ Iniciar Juego';
                return;
            }
            elCooldownTimer.textContent = formatCooldown(remaining);
            remaining--;
        }
        
        tick();
        gameState.cooldownTimer = setInterval(tick, 1000);
    }

    function init() {
        elTimer = document.getElementById('navidad_timer');
        elPairs = document.getElementById('navidad_pairs');
        elStartBtn = document.getElementById('navidad_start_btn');
        elBoard = document.getElementById('navidad_board');
        elResult = document.getElementById('navidad_result');
        elResultTitle = document.getElementById('navidad_result_title');
        elResultBody = document.getElementById('navidad_result_body');
        elResultReward = document.getElementById('navidad_result_reward');
        elCooldownBox = document.getElementById('navidad_cooldown_box');
        elCooldownTimer = document.getElementById('navidad_cooldown_timer');

        createBoard();

        document.addEventListener('pointerdown', function(e) {
            if (!elBoard) return;
            var card = e.target.closest ? e.target.closest('.astronavidad_card') : null;
            if (!card) return;
            if (!elBoard.contains(card)) return;
            e.preventDefault();
            flipCard(card);
        }, true);

        if (!window.PointerEvent) {
            document.addEventListener('mousedown', function(e) {
                if (!elBoard) return;
                var card = e.target.closest ? e.target.closest('.astronavidad_card') : null;
                if (!card) return;
                if (!elBoard.contains(card)) return;
                e.preventDefault();
                flipCard(card);
            }, true);
        }

        elStartBtn.addEventListener('click', function() { if (!elStartBtn.disabled) startGame(); });
        
        // Arrancar countdown si está en cooldown (v7.53: valor por global,
        // sin etiquetas Smarty dentro del JS)
        if (NAVIDAD_COOLDOWN_LEFT > 0) {
            startCooldownCountdown(NAVIDAD_COOLDOWN_LEFT);
        }
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
{/literal}
</script>

{/block}