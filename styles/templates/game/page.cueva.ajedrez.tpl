{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ═══ v7.31 — NAVEGACIÓN ENTRE LOS 4 MINIJUEGOS (mismo estilo commnav
   que Pachinko/Crash): Hundir la Flota · Ajedrez Pirata · Pachinko · Crash ═══ *}
<div class="ws-cats commnav gamestopnav">
        <a href="game.php?page=cuevaFlota" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 18c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/><path d="M4 13l2-7h12l2 7"/><path d="M4 13h16"/></svg> Hundir la Flota</a>
        <a href="game.php?page=cuevaFlota&juego=ajedrez" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a4 4 0 0 1 4 4c0 1.7-.9 2.9-2.2 3.4L15 17H9l1.2-6.6C8.9 9.9 8 8.7 8 7a4 4 0 0 1 4-4z"/><path d="M7 21h10"/><path d="M8 17h8"/></svg> Ajedrez Pirata</a>
        <a href="game.php?page=minijuegopachinko" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 8v.01"/><path d="M12 16v.01"/></svg> Pachinko Pirata</a>
        <a href="game.php?page=minijuegocrash" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 17l6-6 4 4 8-8"/><path d="M17 7h4v4"/></svg> Crash del Corsario</a>
</div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.cueva.ajedrez.tpl === *}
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
{literal}
.cp_wrap { max-width: 1100px; margin: 20px auto; padding: 15px; font-family: 'Segoe UI', sans-serif; position: relative; }
.cp_wrap::before, .cp_wrap::after {
    content: ""; position: fixed; border-radius: 50%; pointer-events: none; z-index: 0;
    filter: blur(60px); opacity: .3;
}
.cp_wrap::before { width: 320px; height: 320px; left: -110px; top: 6%; background: radial-gradient(circle, rgba(0,224,255,.4), transparent 70%); animation: cpOrbe 12s ease-in-out infinite; }
.cp_wrap::after  { width: 280px; height: 280px; right: -100px; bottom: 6%; background: radial-gradient(circle, rgba(245,183,62,.3), transparent 70%); animation: cpOrbe 14s ease-in-out infinite reverse; }
@keyframes cpOrbe { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(26px,-34px) scale(1.12); } }
.cp_wrap > * { position: relative; z-index: 1; }

.cp_header { background: linear-gradient(165deg, rgba(13,21,40,.9), rgba(9,14,26,.94)); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); border: 1px solid #22314e; border-radius: 16px; padding: 20px; margin-bottom: 20px; text-align: center; box-shadow: 0 14px 34px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05); animation: cpFlota 6s ease-in-out infinite; }
@keyframes cpFlota { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
.cp_title { font-size: clamp(18px, 3vw, 24px); color: #fff; font-weight: 800; margin-bottom: 10px; display: flex; align-items: center; justify-content: center; gap: 10px; }
.cp_title svg { width: 24px; height: 24px; color: #f5b73e; filter: drop-shadow(0 0 8px rgba(245,183,62,.5)); }
.cp_stats { display: flex; justify-content: center; gap: 24px; font-size: 14px; color: #cbd5e1; margin-bottom: 10px; flex-wrap: wrap; }
.cp_stats b { color: #f5b73e; }
.cp_turno { padding: 10px 22px; border-radius: 999px; font-weight: bold; display: inline-block; margin-top: 10px; letter-spacing: .5px; }
.cp_turno.mio { background: rgba(74, 255, 136, 0.14); color: #4aff88; border: 1px solid #4aff88; box-shadow: 0 0 18px rgba(74,255,136,.3); animation: cpPulso 2s infinite; }
.cp_turno.suyo { background: rgba(239, 68, 68, 0.14); color: #ef4444; border: 1px solid #ef4444; }
.cp_turno.espera { background: rgba(148, 163, 184, 0.14); color: #94a3b8; border: 1px solid #94a3b8; }
.cp_turno.fin { background: rgba(251, 191, 36, 0.14); color: #f5b73e; border: 1px solid #f5b73e; }
@keyframes cpPulso { 0%,100% { box-shadow: 0 0 12px rgba(74,255,136,.25); } 50% { box-shadow: 0 0 26px rgba(74,255,136,.5); } }

.cp_timer_box { background: rgba(2,8,18,.55); border: 1px solid #22314e; border-radius: 12px; padding: 10px 22px; margin-top: 15px; display: inline-block; box-shadow: inset 0 2px 8px rgba(0,0,0,.4); }
.cp_timer_box span { color: #cbd5e1; font-weight: bold; font-size: 14px; }
#cp_timer { font-size: 24px; color: #f5b73e; margin-left: 10px; font-weight: bold; font-family: 'Courier New', monospace; }

.cp_grids { display: flex; gap: 20px; justify-content: center; flex-wrap: wrap; }
.cp_box { background: linear-gradient(165deg, rgba(13,21,40,.9), rgba(9,14,26,.94)); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); border: 1px solid #22314e; border-radius: 16px; padding: 20px; box-shadow: 0 14px 34px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05); transition: transform .3s ease, border-color .3s ease; }
.cp_box:hover { transform: translateY(-3px); border-color: rgba(0,224,255,.4); }
.cp_box h3 { margin: 0 0 15px 0; color: #cbd5e1; text-align: center; font-size: 16px; text-transform: uppercase; letter-spacing: 1.5px; }
.cp_box_tablero { padding: clamp(12px, 3vw, 30px); width: 100%; max-width: 560px; }

#chessboard { margin: 0 auto; width: 100%; max-width: 480px; }
.chessboard-brd { border-radius: 10px; overflow: hidden; box-shadow: 0 0 26px rgba(0, 224, 255, 0.25), 0 14px 30px rgba(0,0,0,.5); }

.cp_mov_box { background: linear-gradient(165deg, rgba(13,21,40,.9), rgba(9,14,26,.94)); border: 1px solid #22314e; border-radius: 16px; padding: 15px; margin-top: 20px; max-width: 800px; margin-left: auto; margin-right: auto; box-shadow: 0 10px 26px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.05); }
.cp_mov_box h3 { color: #cbd5e1; margin: 0 0 10px 0; font-size: 14px; text-transform: uppercase; letter-spacing: 1px; }
#movimientos { color: #94a3b8; font-family: 'Courier New', monospace; font-size: 13px; background: rgba(0,0,0,0.4); padding: 10px; border-radius: 8px; max-height: 120px; overflow-y: auto; line-height: 1.5; box-shadow: inset 0 2px 8px rgba(0,0,0,.4); }

.cp_actions { text-align: center; margin-top: 20px; }
.cp_btn { padding: 12px 26px; border: none; border-radius: 10px; font-weight: 700; font-size: 14px; cursor: pointer; color: #fff; text-transform: uppercase; letter-spacing: 1px; transition: 0.25s; display: inline-flex; align-items: center; gap: 8px; }
.cp_btn:hover { transform: translateY(-2px); }
.cp_btn:active { transform: translateY(0) scale(.98); }
.cp_btn_green { background: linear-gradient(135deg, #15803d, #22c55e); box-shadow: 0 8px 20px rgba(34, 197, 94, 0.35), inset 0 1px 0 rgba(255,255,255,.3); }
.cp_btn_red { background: linear-gradient(135deg, #b91c1c, #ef4444); box-shadow: 0 8px 20px rgba(239, 68, 68, 0.35), inset 0 1px 0 rgba(255,255,255,.25); }
.cp_btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

.cp_alert { padding: 14px; border-radius: 10px; margin-bottom: 15px; font-weight: bold; text-align: center; display: none; animation: cpAlerta .3s ease; }
@keyframes cpAlerta { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; transform: none; } }
.cp_alert_ok { background: rgba(74, 255, 136, 0.14); color: #4aff88; border: 1px solid #4aff88; box-shadow: 0 0 18px rgba(74,255,136,.2); }
.cp_alert_err { background: rgba(239, 68, 68, 0.14); color: #ef4444; border: 1px solid #ef4444; box-shadow: 0 0 18px rgba(239,68,68,.2); }

.cp_modal { display: none; position: fixed; inset: 0; background: rgba(2, 6, 14, 0.88); z-index: 9999; backdrop-filter: blur(5px); -webkit-backdrop-filter: blur(5px); align-items: center; justify-content: center; }
.cp_modal_caja { background: linear-gradient(165deg, rgba(17,26,46,.97), rgba(9,14,26,.98)); padding: 40px; border-radius: 16px; border: 2px solid #f5b73e; text-align: center; max-width: min(500px, 92vw); box-shadow: 0 0 44px rgba(245,183,62,.25), 0 20px 40px rgba(0,0,0,.5); animation: cpPop .35s ease; }
@keyframes cpPop { from { opacity: 0; transform: scale(.92) translateY(12px); } to { opacity: 1; transform: none; } }
.cp_modal_caja h2 { color: #f5b73e; font-size: 28px; margin-top: 0; text-shadow: 0 0 14px rgba(245,183,62,.4); }
.cp_modal_caja p { color: #cbd5e1; font-size: 16px; margin-bottom: 25px; line-height: 1.6; }

/* v3.2 — botón de sonido + confeti de victoria */
.cueva_sfx_btn { position:absolute; top:10px; right:10px; z-index:50; width:42px; height:42px; border-radius:12px; border:1px solid rgba(0,224,255,.35); background:rgba(13,21,40,.85); color:#00e0ff; cursor:pointer; display:flex; align-items:center; justify-content:center; box-shadow:0 6px 16px rgba(0,0,0,.4); transition:.25s; }
.cueva_sfx_btn svg { width:20px; height:20px; }
.cueva_sfx_btn:hover { transform:translateY(-2px); box-shadow:0 0 14px rgba(0,224,255,.4); }
.cueva_sfx_btn.off { color:#64748b; border-color:#334155; }
.cp_confeti { position:fixed; top:-12px; z-index:9992; width:9px; height:14px; border-radius:2px; pointer-events:none; animation:cpCae linear forwards; }
@keyframes cpCae { 0% { transform:translateY(-20px) rotate(0); opacity:1 } 100% { transform:translateY(105vh) rotate(720deg); opacity:.2 } }

/* v3.2 — efectos del jaque mate y del jaque */
.cp_mate_flash { position:fixed; inset:0; pointer-events:none; z-index:9990; background:radial-gradient(circle, rgba(245,183,62,.55), rgba(0,0,0,0) 60%); animation:cpFlash .9s ease-out forwards; }
.cp_mate_flash.derrota { background:radial-gradient(circle, rgba(239,68,68,.5), rgba(0,0,0,0) 60%); }
@keyframes cpFlash { 0% { opacity:0 } 25% { opacity:1 } 100% { opacity:0 } }
.cp_mate_titulo { position:fixed; left:50%; top:38%; transform:translate(-50%,-50%); z-index:9999; font-size:clamp(2rem, 8vw, 4rem); font-weight:900; color:#f5b73e; text-shadow:0 0 30px rgba(245,183,62,.7), 0 4px 12px rgba(0,0,0,.8); letter-spacing:3px; animation:cpTitulo 1.6s ease-out forwards; pointer-events:none; }
@keyframes cpTitulo { 0% { opacity:0; transform:translate(-50%,-50%) scale(.5) } 30% { opacity:1; transform:translate(-50%,-50%) scale(1.15) } 55% { transform:translate(-50%,-50%) scale(1) } 75% { opacity:1 } 100% { opacity:0; transform:translate(-50%,-50%) scale(1.05) } }
.cp_king_fall { animation:cpKing 1.2s ease-in forwards !important; filter:grayscale(.4) brightness(.85); }
@keyframes cpKing { 0% { transform:rotate(0) } 30% { transform:rotate(8deg) } 100% { transform:rotate(78deg) translateX(14%) translateY(8%) } }
.cp_jaque { position:absolute; inset:-2px; border-radius:12px; pointer-events:none; animation:cpJaqueA 1s ease-out forwards; box-shadow:0 0 0 2px rgba(239,68,68,.9), 0 0 24px rgba(239,68,68,.6); }
@keyframes cpJaqueA { 0% { opacity:0 } 25% { opacity:1 } 100% { opacity:0 } }
</style>
{/literal}<!-- v7.53: cierre del literal del CSS; sin esta linea el literal de
linea 42 seguia abierto y el HTML de abajo (mi_nombre, estado, turno,
url_lobby...) se quedaba SIN procesar y Smarty moria con el error de
"missing or misspelled literal closing tag" al compilar la pagina -->

<div class="cp_wrap">

    <!-- HEADER -->
    <div class="cp_header">
        <div class="cp_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="6" r="3"/><path d="M9.5 9 8 20h8L14.5 9"/><path d="M6 20h12"/></svg> Ajedrez - Sala #{$sala_id}</div>
        <div class="cp_stats">
            <span>Yo: <b>{$mi_nombre}</b> ({if $soy_blancas}Blancas{else}Negras{/if})</span>
            <span>Pozo: <b>{$pozo|number_format:0:',':'.'} {$moneda_label}</b></span>
            <span>Rival: <b>{$rival_nombre}</b></span>
        </div>

        {if $estado == 'jugando' && $sala_estado == 'jugando'}
            {if $mi_turno}
                <div class="cp_turno mio"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Es tu turno</div>
            {else}
                <div class="cp_turno suyo"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Esperando al rival...</div>
            {/if}
            <div class="cp_timer_box">
                <span>Tiempo de turno:</span>
                <span id="cp_timer">01:00</span>
            </div>
        {else}
            <div class="cp_turno fin"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22V4s1-1 4-1 5 2 8 2 4-1 4-1v11s-1 1-4 1-5-2-8-2-4 1-4 1"/><path d="M6 8h4M10 6h4M14 8h4M6 12h4M10 10h4M14 12h4"/></svg> Partida finalizada</div>
        {/if}
    </div>

    <div id="cp_alert" class="cp_alert"></div>

    <!-- TABLERO -->
    <div class="cp_grids">
        <div class="cp_box cp_box_tablero">
            <h3>Tablero</h3>
            <div id="chessboard"></div>
        </div>
    </div>

    <!-- MOVIMIENTOS -->
    <div class="cp_mov_box">
        <h3>Movimientos</h3>
        <div id="movimientos">{$historial}</div>
    </div>

    <!-- ACCIONES -->
    {if $estado == 'jugando' && $sala_estado == 'jugando'}
    <div class="cp_actions">
        <button class="cp_btn cp_btn_red" id="btn_rendirse"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22V4s1-1 4-1 5 2 8 2 4-1 4-1v11s-1 1-4 1-5-2-8-2-4 1-4 1"/></svg> Rendirse</button>
    </div>
    {/if}

</div>

<!-- MODAL FIN -->
<div class="cp_modal" id="modal_fin">
    <div class="cp_modal_caja">
        <h2 id="modal_titulo"></h2>
        <p id="modal_mensaje"></p>
        <a href="{$url_lobby}" class="cp_btn cp_btn_green" style="text-decoration:none;">Volver al Lobby</a>
    </div>
</div>

<!-- CDNs: jQuery + chessboard.js + chess.js -->
<script src="styles/theme/gow/war/js/jquery.min.js"></script>
<link rel="stylesheet" href="styles/theme/gow/war/js/chessboard.min.css">
<script src="styles/theme/gow/war/js/chessboard.min.js"></script>
<script src="styles/theme/gow/war/js/chess.min.js"></script>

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
// v3.1: piezas dibujadas por código (SVG inline en data-URIs) — sin depender
// de chessboardjs.com ni de ningún otro CDN externo. CERO emojis: todo SVG.
var PIEZAS_CUEVA = (function(){
    var FORMAS = {
        p: '<circle cx="50" cy="28" r="11"/><path d="M44 37 C42 46 38 54 34 60 L66 60 C62 54 58 46 56 37 Z"/><path d="M30 62 L70 62 L74 74 Q75 80 68 80 L32 80 Q25 80 26 74 Z"/>',
        r: '<path d="M30 18 L30 30 L70 30 L70 18 L61 18 L61 24 L55 24 L55 18 L45 18 L45 24 L39 24 L39 18 Z"/><path d="M36 30 L33 58 L67 58 L64 30 Z"/><rect x="30" y="58" width="40" height="6" rx="2"/><path d="M28 64 L72 64 L76 76 Q77 82 70 82 L30 82 Q23 82 24 76 Z"/>',
        n: '<path d="M30 82 L30 76 C30 62 34 54 44 46 C42 42 43 37 47 33 L46 22 L56 30 C60 24 68 23 72 28 C69 30 69 34 71 37 C79 44 83 54 83 62 C83 70 78 74 71 74 L64 74 C60 68 56 66 52 68 C48 70 46 74 46 78 L46 82 Z"/>',
        b: '<circle cx="50" cy="14" r="5"/><path d="M50 20 C62 30 68 44 68 54 C68 64 59 70 50 70 C41 70 32 64 32 54 C32 44 38 30 50 20 Z"/><rect x="36" y="70" width="28" height="7" rx="3"/><path d="M32 77 L68 77 L72 85 Q73 89 66 89 L34 89 Q27 89 28 85 Z"/>',
        q: '<path d="M28 44 L36 20 L45 40 L50 14 L55 40 L64 20 L72 44 Z"/><circle cx="36" cy="16" r="4"/><circle cx="50" cy="10" r="4"/><circle cx="64" cy="16" r="4"/><path d="M38 48 C40 58 36 64 33 68 L67 68 C64 64 60 58 62 48 Z"/><path d="M30 70 L70 70 L74 80 Q75 86 68 86 L32 86 Q25 86 26 80 Z"/>',
        k: '<path d="M46 8 L54 8 L54 14 L60 14 L60 22 L54 22 L54 28 L46 28 L46 22 L40 22 L40 14 L46 14 Z"/><path d="M34 32 C40 27 44 27 50 30 C56 27 60 27 66 32 L62 44 L38 44 Z"/><path d="M38 46 C42 56 38 62 35 66 L65 66 C62 62 58 56 62 46 Z"/><path d="M30 68 L70 68 L74 80 Q75 86 68 86 L32 86 Q25 86 26 80 Z"/>'
    };
    function svg(color, tipo) {
        var claro = (color === 'w');
        var fill = claro ? '#f6f8fc' : '#2b3648';
        var trazo = claro ? '#2b3648' : '#f6f8fc';
        var extra = '';
        if (tipo === 'n') { extra = '<circle cx="60" cy="36" r="2.5" fill="' + trazo + '" stroke="none"/>'; }
        if (tipo === 'b') { extra = '<path d="M50 32 L50 54" stroke="' + trazo + '" stroke-width="3" fill="none"/>'; }
        return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            + '<ellipse cx="50" cy="88" rx="27" ry="4" fill="rgba(0,0,0,0.22)" stroke="none"/>'
            + '<g fill="' + fill + '" stroke="' + trazo + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">'
            + FORMAS[tipo] + extra + '</g></svg>');
    }
    var MAPA = {};
    // chessboardjs usa códigos como wK/wQ/wR/wB/wN pero wP (solo peón en minúscula)
    var A_MAYUS = { p: 'P', r: 'R', n: 'N', b: 'B', q: 'Q', k: 'K' };
    ['w', 'b'].forEach(function(c) { for (var t in FORMAS) { MAPA[c + A_MAYUS[t]] = svg(c, t); } });
    return MAPA;
})();

(function(){
    var URL_AJAX     = '{/literal}{$url_ajax}{literal}';
    var SALA_ID      = {/literal}{$sala_id}{literal};
    var MI_ID        = {/literal}{$mi_id}{literal};
    var RIVAL_ID     = {/literal}{$rival_id}{literal};
    var SOY_BLANCAS  = {/literal}{if $soy_blancas}true{else}false{/if}{literal};
    var FEN_INICIAL  = '{/literal}{$fen}{literal}';
    var ESTADO       = '{/literal}{$estado}{literal}';
    var GANADOR      = {/literal}{if $ganador !== null}{$ganador}{else}null{/if}{literal};
    var TIEMPO_INICIAL = {/literal}{$time_left}{literal};
    var POZO         = {/literal}{$pozo}{literal};
    var MONEDA       = '{/literal}{$moneda_label}{literal}';

    var STATE = {
        miTurno: {/literal}{if $mi_turno}true{else}false{/if}{literal},
        enJuego: (ESTADO === 'jugando')
    };

    var board = null;
    var game  = new Chess(FEN_INICIAL);
    var timerInterval = null;

    // v3.1: preservar el icono SVG del botón al cambiar el texto
    function btnBusy($btn, texto) { $btn.data('html_original', $btn.html()).prop('disabled', true).text(texto); }
    function btnReset($btn) { var h = $btn.data('html_original'); if (h) { $btn.html(h); } $btn.prop('disabled', false); }

    // v3.2 — efectos dramáticos del final y avisos de jaque
    function fxMate(gane) {
        var flash = document.createElement('div');
        flash.className = 'cp_mate_flash' + (gane ? '' : ' derrota');
        document.body.appendChild(flash);
        var tit = document.createElement('div');
        tit.className = 'cp_mate_titulo';
        tit.textContent = '¡JAQUE MATE!';
        document.body.appendChild(tit);
        setTimeout(function(){ flash.remove(); tit.remove(); }, 1800);
    }
    function fxReyCaido(gane) {
        var perdedor = gane ? 'b' : 'w';
        var tablero = game.board();
        var sq = null;
        for (var f = 0; f < 8; f++) {
            for (var c = 0; c < 8; c++) {
                var pieza = tablero[f][c];
                if (pieza && pieza.type === 'k' && pieza.color === perdedor) {
                    sq = 'abcdefgh'[c] + (8 - f);
                }
            }
        }
        if (!sq) return;
        var $rey = $('.square-' + sq + ' img[class*=piece]');
        if ($rey.length) { $rey.addClass('cp_king_fall'); }
    }
    function fxJaque() {
        var brd = document.querySelector('.chessboard-brd');
        if (!brd) return;
        var f = document.createElement('div');
        f.className = 'cp_jaque';
        brd.appendChild(f);
        setTimeout(function(){ f.remove(); }, 1100);
    }
    function contarPiezas(tablero) {
        var n = 0;
        for (var f = 0; f < 8; f++) { for (var c = 0; c < 8; c++) { if (tablero[f][c]) n++; } }
        return n;
    }
    CuevaSFX.boton(document.querySelector('.cp_wrap'));

    function alerta(tipo, texto) {
        var cls = (tipo === 'ok') ? 'cp_alert_ok' : 'cp_alert_err';
        $('#cp_alert').attr('class', 'cp_alert ' + cls).html(texto).fadeIn();
        if (tipo === 'ok') setTimeout(function(){ $('#cp_alert').fadeOut(); }, 4000);
    }

    function actualizarHistorial(pgn) {
        $('#movimientos').text(pgn || '—');
        $('#movimientos').scrollTop($('#movimientos')[0].scrollHeight);
    }

    function onDrop(source, target) {
        if (!STATE.enJuego || !STATE.miTurno) return 'snapback';

        // Promoción automática a Dama (simplificación)
        var move = game.move({ from: source, to: target, promotion: 'q' });
        if (move === null) return 'snapback';

        board.position(game.fen(), false);
        actualizarHistorial(game.pgn());
        CuevaSFX.play(move.captured ? 'captura' : 'move');

        var estado  = 'jugando';
        var ganador = null;
        var motivo  = null;

        if (game.in_checkmate()) {
            estado = 'jaque_mate';
            var winnerColor = (game.turn() === 'w') ? 'b' : 'w';
            if (winnerColor === 'w') {
                ganador = SOY_BLANCAS ? MI_ID : RIVAL_ID;
            } else {
                ganador = SOY_BLANCAS ? RIVAL_ID : MI_ID;
            }
            motivo = 'Jaque mate';
        } else if (game.in_stalemate()) {
            estado = 'ahogado';
            motivo = 'Rey ahogado';
        } else if (game.in_threefold_repetition()) {
            estado = 'tablas';
            motivo = 'Triple repetición';
        } else if (game.insufficient_material()) {
            estado = 'tablas';
            motivo = 'Material insuficiente';
        } else if (game.in_draw()) {
            estado = 'tablas';
            motivo = 'Tablas';
        }

        var payload = {
            accion:    'mover_ajedrez',
            sala:      SALA_ID,
            fen:       game.fen(),
            historial: game.pgn(),
            estado:    estado
        };
        if (ganador !== null) payload.ganador = ganador;
        if (motivo  !== null) payload.motivo  = motivo;

        STATE.miTurno = false;

        $.post(URL_AJAX, payload)
        .done(function(r){
            if (!r.ok) {
                alerta('err', r.error || 'Movimiento rechazado');
                game.undo();
                board.position(game.fen(), false);
                STATE.miTurno = true;
                return;
            }
            if (estado !== 'jugando') {
                finalizarPartida(estado, ganador);
            }
        })
        .fail(function(){
            alerta('err', 'Error de conexión');
            game.undo();
            board.position(game.fen(), false);
            STATE.miTurno = true;
        });
    }

    function iniciarTimer(segundos) {
        if (timerInterval) clearInterval(timerInterval);
        var tiempo = parseInt(segundos);
        if (isNaN(tiempo) || tiempo < 0) tiempo = 0;

        function pintar() {
            var m = Math.floor(tiempo / 60);
            var s = tiempo % 60;
            var txt = (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
            $('#cp_timer').text(txt);
            if (tiempo <= 10) {
                $('#cp_timer').css('color', '#ef4444');
            } else {
                $('#cp_timer').css('color', '#fbbf24');
            }
        }
        pintar();

        if (tiempo <= 0) { verificarTimeout(); return; }

        timerInterval = setInterval(function(){
            tiempo--;
            pintar();
            if (tiempo <= 0) {
                clearInterval(timerInterval);
                verificarTimeout();
            }
        }, 1000);
    }

    function verificarTimeout() {
        $.post(URL_AJAX, { accion: 'check_ajedrez', sala: SALA_ID })
        .done(function(r){
            if (r.ok && r.estado !== 'jugando') {
                finalizarPartida(r.estado, r.ganador);
            } else {
                location.reload();
            }
        });
    }

    function finalizarPartida(estado, ganador) {
        STATE.enJuego = false;
        STATE.miTurno = false;
        if (timerInterval) clearInterval(timerInterval);

        var gane = (ganador !== null && parseInt(ganador) === parseInt(MI_ID));
        var titulo = 'Partida finalizada';
        var mensaje = '';

        if (estado === 'jaque_mate') {
            titulo = gane ? '¡JAQUE MATE - VICTORIA!' : 'JAQUE MATE - DERROTA';
            mensaje = gane ? 'Has ganado el pozo de <b>' + POZO + '</b> ' + MONEDA
                           : 'Has perdido el pozo de <b>' + POZO + '</b> ' + MONEDA;
        } else if (estado === 'timeout') {
            titulo = gane ? '¡VICTORIA POR TIMEOUT!' : 'DERROTA POR TIMEOUT';
            mensaje = gane ? 'El rival no movió a tiempo. Ganaste <b>' + POZO + '</b> ' + MONEDA
                           : 'No moviste a tiempo. Perdiste <b>' + POZO + '</b> ' + MONEDA;
        } else if (estado === 'rendicion') {
            titulo = gane ? '¡VICTORIA!' : 'TE RENDISTE';
            mensaje = gane ? 'El rival se rindió. Ganaste <b>' + POZO + '</b> ' + MONEDA
                           : 'Has perdido el pozo de <b>' + POZO + '</b> ' + MONEDA;
        } else if (estado === 'tablas') {
            titulo = 'TABLAS';
            mensaje = 'La partida terminó en tablas. Se devuelve la apuesta a ambos jugadores.';
        } else if (estado === 'ahogado') {
            titulo = 'REY AHOGADO (TABLAS)';
            mensaje = 'Rey ahogado. Se devuelve la apuesta a ambos jugadores.';
        } else if (estado === 'cancelada') {
            titulo = 'PARTIDA CANCELADA';
            mensaje = 'La partida fue cancelada. Se devuelve la apuesta a ambos jugadores.';
        } else {
            mensaje = 'La partida ha finalizado.';
        }

        $('#modal_titulo').text(titulo);
        $('#modal_mensaje').html(mensaje);
        $('#modal_fin').css('display', 'flex');

        // v3.2 — destello, título gigante, confeti y el REY PERDEDOR CAE
        if (estado === 'jaque_mate') {
            CuevaSFX.play('mate');
            fxMate(gane);
            fxReyCaido(gane);
        } else if (gane) {
            CuevaSFX.play('victoria');
        } else if (estado === 'rendicion' || estado === 'timeout') {
            CuevaSFX.play('derrota');
        } else {
            CuevaSFX.play('ok');
        }
        if (gane) { CuevaSFX.confeti(); }
    }

    function polling() {
        if (!STATE.enJuego) return;

        $.post(URL_AJAX, { accion: 'check_ajedrez', sala: SALA_ID })
        .done(function(r){
            if (!r.ok) return;

            if (r.estado !== 'jugando' || r.sala_estado !== 'jugando') {
                finalizarPartida(r.estado, r.ganador);
                return;
            }

            if (r.fen !== game.fen()) {
                var piezasAntes = contarPiezas(game.board());
                game.load(r.fen);
                board.position(r.fen, true);
                if (r.historial) actualizarHistorial(r.historial);
                STATE.miTurno = r.mi_turno;
                iniciarTimer(r.time_left);
                // v3.2 — sonido de la jugada del rival, aviso de turno y jaque
                CuevaSFX.play(contarPiezas(game.board()) < piezasAntes ? 'captura' : 'move');
                if (STATE.miTurno) { CuevaSFX.play('turno'); }
                if (game.in_check()) { CuevaSFX.play('jaque'); fxJaque(); }
            }
        });
    }

    $('#btn_rendirse').on('click', function(){
        if (!confirm('¿Rendirse? Perderás el pozo de ' + POZO + ' ' + MONEDA + '.')) return;
        var $btn = $(this);
        btnBusy($btn, 'Rindiéndose...');
        $.post(URL_AJAX, { accion: 'rendirse', sala: SALA_ID })
        .done(function(r){
            if (r.ok) {
                finalizarPartida('rendicion', RIVAL_ID);
            } else {
                alerta('err', r.error || 'No se pudo procesar la rendición');
                btnReset($btn);
            }
        })
        .fail(function(){
            alerta('err', 'Error de conexión');
            btnReset($btn);
        });
    });

    $(document).ready(function(){
        board = Chessboard('chessboard', {
            position: FEN_INICIAL,
            orientation: SOY_BLANCAS ? 'white' : 'black',
            draggable: true,
            onDrop: onDrop,
            pieceTheme: function(piece) { return PIEZAS_CUEVA[piece]; },
            showNotation: true
        });

        $(window).on('resize', function(){ if (board) board.resize(); });

        actualizarHistorial(game.pgn());

        if (ESTADO !== 'jugando') {
            finalizarPartida(ESTADO, GANADOR);
            return;
        }

        if (TIEMPO_INICIAL > 0) {
            iniciarTimer(TIEMPO_INICIAL);
        } else {
            verificarTimeout();
        }

        setInterval(polling, 3000);
    });
})();
{/literal}
</script>

</div>

{/block}