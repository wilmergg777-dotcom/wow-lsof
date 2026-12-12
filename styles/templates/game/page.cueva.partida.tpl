{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.cueva.partida.tpl === *}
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
.cp_wrap::after  { width: 280px; height: 280px; right: -100px; bottom: 6%; background: radial-gradient(circle, rgba(239,68,68,.3), transparent 70%); animation: cpOrbe 14s ease-in-out infinite reverse; }
@keyframes cpOrbe { 0%,100% { transform: translate(0,0) scale(1); } 50% { transform: translate(26px,-34px) scale(1.12); } }
.cp_wrap > * { position: relative; z-index: 1; }

.cp_header { background: linear-gradient(165deg, rgba(13,21,40,.9), rgba(9,14,26,.94)); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); border: 1px solid #22314e; border-radius: 16px; padding: 20px; margin-bottom: 20px; text-align: center; box-shadow: 0 14px 34px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05); animation: cpFlota 6s ease-in-out infinite; }
@keyframes cpFlota { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
.cp_title { font-size: clamp(18px, 3vw, 24px); color: #fff; font-weight: 800; margin-bottom: 10px; display: flex; align-items: center; justify-content: center; gap: 10px; }
.cp_title svg { width: 24px; height: 24px; color: #00e0ff; filter: drop-shadow(0 0 8px rgba(0,224,255,.5)); }
.cp_stats { display: flex; justify-content: center; gap: 24px; font-size: 14px; color: #cbd5e1; margin-bottom: 10px; flex-wrap: wrap; }
.cp_stats b { color: #f5b73e; }
.cp_turno { padding: 10px 22px; border-radius: 999px; font-weight: bold; display: inline-block; margin-top: 10px; letter-spacing: .5px; }
.cp_turno.mio { background: rgba(74, 255, 136, 0.14); color: #4aff88; border: 1px solid #4aff88; box-shadow: 0 0 18px rgba(74,255,136,.3); animation: cpPulso 2s infinite; }
.cp_turno.suyo { background: rgba(239, 68, 68, 0.14); color: #ef4444; border: 1px solid #ef4444; }
.cp_turno.espera { background: rgba(148, 163, 184, 0.14); color: #94a3b8; border: 1px solid #94a3b8; }
@keyframes cpPulso { 0%,100% { box-shadow: 0 0 12px rgba(74,255,136,.25); } 50% { box-shadow: 0 0 26px rgba(74,255,136,.5); } }

/* RELOJ CONTADOR */
.cp_timer_box { background: rgba(2,8,18,.55); border: 1px solid #22314e; border-radius: 12px; padding: 10px 22px; margin-top: 15px; display: inline-block; box-shadow: inset 0 2px 8px rgba(0,0,0,.4); }
.cp_timer_box span { color: #cbd5e1; font-weight: bold; font-size: 14px; }
#cp_timer { font-size: 24px; color: #f5b73e; margin-left: 10px; font-weight: bold; font-family: 'Courier New', monospace; }

.cp_grids { display: flex; gap: 20px; justify-content: center; flex-wrap: wrap; }
.cp_box { background: linear-gradient(165deg, rgba(13,21,40,.9), rgba(9,14,26,.94)); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); border: 1px solid #22314e; border-radius: 16px; padding: 20px; box-shadow: 0 14px 34px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05); transition: transform .3s ease, border-color .3s ease; }
.cp_box:hover { transform: translateY(-3px); border-color: rgba(0,224,255,.4); }
.cp_box h3 { margin: 0 0 15px 0; color: #cbd5e1; text-align: center; font-size: 16px; text-transform: uppercase; letter-spacing: 1.5px; }

/* TABLERO RESPONSIVE: celdas fluidas con aspecto cuadrado (sin overflow en móvil) */
.cp_grid { display: grid; grid-template-columns: 22px repeat(10, minmax(20px, 1fr)); gap: 3px; max-width: 430px; }
.cp_letra { display: flex; align-items: center; justify-content: center; color: #64748b; font-size: 11px; font-weight: bold; }
.cp_cell { aspect-ratio: 1 / 1; border-radius: 5px; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: bold; transition: 0.2s; cursor: default; position: relative; }
.cp_cell.vacio { background: radial-gradient(circle at 35% 30%, #14294a, #0c1a30 70%); box-shadow: inset 0 1px 3px rgba(0,0,0,.55), inset 0 -1px 0 rgba(255,255,255,.04); }

/* NAVE: casco azul con brillo */
.cp_cell.nave {
    background: linear-gradient(160deg, #60a5fa 0%, #3b82f6 45%, #1d4ed8 100%);
    box-shadow: inset 0 2px 5px rgba(255,255,255,.45), inset 0 -2px 5px rgba(0,0,0,.35), 0 0 8px rgba(59,130,246,.4);
}
/* TOCADO: explosión roja con X */
.cp_cell.tocado { background: radial-gradient(circle at 50% 45%, #f87171, #dc2626 55%, #7f1d1d 100%); color: #fff; box-shadow: inset 0 0 10px #7f1d1d, 0 0 12px rgba(239,68,68,.5); }
.cp_cell.tocado::after { content: "X"; font-size: 20px; font-weight: 900; text-shadow: 0 1px 3px rgba(0,0,0,.7); }
/* HUNDIDO: casilla quemada */
.cp_cell.hundido { background: radial-gradient(circle at 50% 45%, #9f3038, #450a0a 75%); color: #fca5a5; box-shadow: inset 0 0 12px #000; }
.cp_cell.hundido::after { content: "✕"; font-size: 16px; opacity: .85; }
/* AGUA: gota al centro */
.cp_cell.agua { background: radial-gradient(circle at 35% 30%, #14294a, #0c1a30 70%); }
.cp_cell.agua::after { content: ""; width: 8px; height: 8px; border-radius: 50%; background: rgba(127, 190, 255, .55); box-shadow: 0 0 6px rgba(127,190,255,.5); }
.cp_cell.clickable { cursor: pointer; }
.cp_cell.clickable::after { content: ""; position: absolute; inset: 2px; border-radius: 4px; border: 1px dashed rgba(0,224,255,.4); }
.cp_cell.clickable:hover { transform: scale(1.12); box-shadow: 0 0 14px #00e0ff, 0 4px 10px rgba(0,0,0,.5); z-index: 10; }

.cp_actions { text-align: center; margin-top: 20px; }
.cp_btn { padding: 12px 26px; border: none; border-radius: 10px; font-weight: 700; font-size: 14px; cursor: pointer; color: #fff; text-transform: uppercase; letter-spacing: 1px; transition: 0.25s; display: inline-flex; align-items: center; gap: 8px; }
.cp_btn svg { width: 15px; height: 15px; }
.cp_btn:hover { transform: translateY(-2px); }
.cp_btn:active { transform: translateY(0) scale(.98); }
.cp_btn_green { background: linear-gradient(135deg, #15803d, #22c55e); box-shadow: 0 8px 20px rgba(34, 197, 94, 0.35), inset 0 1px 0 rgba(255,255,255,.3); }
.cp_btn_blue { background: linear-gradient(135deg, #0052b4, #0099ff); box-shadow: 0 8px 20px rgba(0, 153, 255, 0.35), inset 0 1px 0 rgba(255,255,255,.3); }
.cp_btn_red { background: linear-gradient(135deg, #b91c1c, #ef4444); box-shadow: 0 8px 20px rgba(239, 68, 68, 0.35), inset 0 1px 0 rgba(255,255,255,.25); }
.cp_btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

.cp_alert { padding: 14px; border-radius: 10px; margin-bottom: 15px; font-weight: bold; text-align: center; display: none; animation: cpAlerta .3s ease; }
@keyframes cpAlerta { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; transform: none; } }
.cp_alert_ok { background: rgba(74, 255, 136, 0.14); color: #4aff88; border: 1px solid #4aff88; box-shadow: 0 0 18px rgba(74,255,136,.2); }
.cp_alert_err { background: rgba(239, 68, 68, 0.14); color: #ef4444; border: 1px solid #ef4444; box-shadow: 0 0 18px rgba(239,68,68,.2); }

.cp_modal { display: none; position: fixed; inset: 0; background: rgba(2, 6, 14, 0.88); z-index: 9999; backdrop-filter: blur(5px); -webkit-backdrop-filter: blur(5px); align-items: center; justify-content: center; }
.cp_modal_caja { background: linear-gradient(165deg, rgba(17,26,46,.97), rgba(9,14,26,.98)); padding: 40px; border-radius: 16px; border: 2px solid #f5b73e; text-align: center; max-width: min(460px, 92vw); box-shadow: 0 0 44px rgba(245,183,62,.25), 0 20px 40px rgba(0,0,0,.5); animation: cpPop .35s ease; }
@keyframes cpPop { from { opacity: 0; transform: scale(.92) translateY(12px); } to { opacity: 1; transform: none; } }
.cp_modal_caja h2 { color: #f5b73e; font-size: 28px; margin-top: 0; text-shadow: 0 0 14px rgba(245,183,62,.4); }
.cp_modal_caja p { color: #cbd5e1; font-size: 16px; margin-bottom: 25px; }

/* v3.2 — botón de sonido + confeti de victoria */
.cueva_sfx_btn { position:absolute; top:10px; right:10px; z-index:50; width:42px; height:42px; border-radius:12px; border:1px solid rgba(0,224,255,.35); background:rgba(13,21,40,.85); color:#00e0ff; cursor:pointer; display:flex; align-items:center; justify-content:center; box-shadow:0 6px 16px rgba(0,0,0,.4); transition:.25s; }
.cueva_sfx_btn svg { width:20px; height:20px; }
.cueva_sfx_btn:hover { transform:translateY(-2px); box-shadow:0 0 14px rgba(0,224,255,.4); }
.cueva_sfx_btn.off { color:#64748b; border-color:#334155; }
.cp_confeti { position:fixed; top:-12px; z-index:9992; width:9px; height:14px; border-radius:2px; pointer-events:none; animation:cpCae linear forwards; }
@keyframes cpCae { 0% { transform:translateY(-20px) rotate(0); opacity:1 } 100% { transform:translateY(105vh) rotate(720deg); opacity:.2 } }

/* v3.2 — efectos de los disparos: splash, destello y hundimiento */
.cp_cell.fx_agua::before { content:""; position:absolute; inset:0; border-radius:5px; background:radial-gradient(circle, rgba(127,190,255,.75), transparent 60%); animation:cpSplash .7s ease-out forwards; }
@keyframes cpSplash { 0% { transform:scale(.2); opacity:1 } 100% { transform:scale(2.2); opacity:0 } }
.cp_cell.fx_blast { animation:cpBlast .55s ease; }
@keyframes cpBlast { 0% { box-shadow:0 0 0 rgba(239,68,68,0) } 35% { box-shadow:0 0 24px 7px rgba(239,68,68,.85) } 100% { box-shadow:0 0 0 rgba(239,68,68,0) } }
.cp_fx_sink { position:absolute; inset:0; pointer-events:none; z-index:5; overflow:visible; }
.cp_fx_sink .cp_ring { position:absolute; inset:-4px; border-radius:50%; border:2px solid rgba(255,120,90,.85); animation:cpRing .9s ease-out forwards; }
.cp_fx_sink .cp_ring:nth-child(2) { animation-delay:.25s; border-color:rgba(255,180,120,.6); }
.cp_fx_sink .cp_ring:nth-child(3) { animation-delay:.5s; border-color:rgba(127,190,255,.5); }
@keyframes cpRing { 0% { transform:scale(.3); opacity:1 } 100% { transform:scale(2.6); opacity:0 } }
.cp_fx_sink .cp_ghost { position:absolute; left:50%; top:50%; width:70%; height:70%; margin:-35% 0 0 -35%; animation:cpSink 1.3s ease-in forwards; filter:drop-shadow(0 0 8px rgba(0,0,0,.6)); }
@keyframes cpSink { 0% { transform:translateY(0) scale(1); opacity:1 } 40% { transform:translateY(-8px) scale(1.12) rotate(-6deg) } 100% { transform:translateY(24px) scale(.7) rotate(-18deg); opacity:0 } }
.cp_fx_sink .cp_bubble { position:absolute; bottom:12%; width:6px; height:6px; border-radius:50%; background:rgba(180,220,255,.7); animation:cpBubble 1s ease-out infinite; }
@keyframes cpBubble { 0% { transform:translateY(0); opacity:.85 } 100% { transform:translateY(-26px); opacity:0 } }
.cp_shake { animation:cpShake .55s ease; }
@keyframes cpShake { 0%,100% { transform:translate(0,0) } 20% { transform:translate(-6px,3px) } 40% { transform:translate(5px,-4px) } 60% { transform:translate(-4px,2px) } 80% { transform:translate(3px,-2px) } }
</style>
{/literal}<!-- v7.53: cierre del literal del CSS; sin esta linea el literal de
linea 33 seguia abierto y el HTML de abajo (rival_nombre, fase, tablero,
url_lobby...) se quedaba SIN procesar y Smarty moria con el error de
"missing or misspelled literal closing tag" al compilar la pagina -->

<div class="cp_wrap">

    <!-- HEADER -->
    <div class="cp_header">
        <div class="cp_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22V4s1-1 4-1 5 2 8 2 4-1 4-1v11s-1 1-4 1-5-2-8-2-4 1-4 1"/></svg><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Hundir la Flota - Sala #{$sala_id}</div>
        <div class="cp_stats">
            <span>Yo: <b>{$mi_nombre}</b></span>
            <span>Pozo: <b>{$pozo|number_format:0:',':'.'} {$moneda_label}</b></span>
            <span>Rival: <b>{if $rival_nombre}{$rival_nombre}{else}Esperando...{/if}</b></span>
        </div>
        <div class="cp_stats" style="margin-top: 10px;">
            <span>Impactos (Yo): <b style="color:#4aff88;">{$mis_impactos} / 20</b></span>
            <span>Impactos (Rival): <b style="color:#ef4444;">{$rival_impactos} / 20</b></span>
        </div>
        
        {if $fase == 'colocacion'}
            <div class="cp_turno espera">Colocando flota</div>
            {if $rival_nombre}
            <div class="cp_timer_box">
                <span>Tiempo para colocar naves:</span>
                <span id="cp_timer">02:00</span>
            </div>
            {/if}
        {elseif $mi_turno}
            <div class="cp_turno mio"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Es tu turno</div>
            <div class="cp_timer_box">
                <span>Tiempo para disparar:</span>
                <span id="cp_timer">01:00</span>
            </div>
        {else}
            <div class="cp_turno suyo"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Esperando al rival...</div>
            <div class="cp_timer_box">
                <span>Tiempo del rival:</span>
                <span id="cp_timer">01:00</span>
            </div>
        {/if}
    </div>

    <div id="cp_alert" class="cp_alert"></div>

    <!-- FASE DE COLOCACIÓN -->
    {if $en_colocacion}
        <div class="cp_grids">
            <div class="cp_box">
                <h3>Tu Flota</h3>
                <div class="cp_grid" id="grid_colocacion">
                    <div></div>
                    {foreach $letras as $letra}
                        <div class="cp_letra">{$letra}</div>
                    {/foreach}
                    {for $fila=1 to 10}
                        <div class="cp_letra">{$fila}</div>
                        {for $col=0 to 9}
                            {assign var=coord value="`$letras[$col]``$fila`"}
                            <div class="cp_cell vacio" data-coord="{$coord}"></div>
                        {/for}
                    {/for}
                </div>
                <div class="cp_actions">
                    {if !$ya_coloque}
                        <button class="cp_btn cp_btn_blue" id="btn_random"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8.5 8.5h.01M15.5 8.5h.01M8.5 15.5h.01M15.5 15.5h.01M12 12h.01"/></svg> Generar Aleatoria</button>
                        <button class="cp_btn cp_btn_green" id="btn_confirmar" disabled><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Confirmar Flota</button>
                    {else}
                        <div class="cp_alert cp_alert_ok" style="display:block;">Flota confirmada. {if $rival_coloco}Iniciando partida...{else}Esperando rival...{/if}</div>
                    {/if}
                </div>
            </div>
        </div>
    {/if}

    <!-- FASE DE DISPAROS -->
    {if $fase == 'disparos' || $fase == 'fin'}
        <div class="cp_grids">
            <!-- Mi Tablero -->
            <div class="cp_box">
                <h3>Tu Tablero</h3>
                <div class="cp_grid">
                    <div></div>
                    {foreach $letras as $letra}
                        <div class="cp_letra">{$letra}</div>
                    {/foreach}
                    {foreach $mi_tablero as $idx => $c}
                        {if $idx % 10 == 0}
                            <div class="cp_letra">{($idx/10)|intval + 1}</div>
                        {/if}
                        <div class="cp_cell {$c.estado}" data-coord="{$c.coord}"></div>
                    {/foreach}
                </div>
            </div>

            <!-- Tablero Rival -->
            <div class="cp_box">
                <h3>Tablero Rival</h3>
                <div class="cp_grid" id="grid_rival">
                    <div></div>
                    {foreach $letras as $letra}
                        <div class="cp_letra">{$letra}</div>
                    {/foreach}
                    {foreach $tablero_rival as $idx => $c}
                        {if $idx % 10 == 0}
                            <div class="cp_letra">{($idx/10)|intval + 1}</div>
                        {/if}
                        <div class="cp_cell {$c.estado} {if $mi_turno && $c.estado == 'vacio'}clickable{/if}" data-coord="{$c.coord}"></div>
                    {/foreach}
                </div>
            </div>
        </div>
        {if $fase == 'disparos'}
            <div class="cp_actions">
                <button class="cp_btn cp_btn_red" id="btn_rendirse"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22V4s1-1 4-1 5 2 8 2 4-1 4-1v11s-1 1-4 1-5-2-8-2-4 1-4 1"/></svg> Rendirse</button>
            </div>
        {/if}
    {/if}

</div>

<!-- MODAL ESPERA (Aparece solo si aún no hay rival) -->
{if !$rival_nombre}
<div class="cp_modal" id="modal_espera" style="display: flex;">
    <div class="cp_modal_caja" style="border-color: #00e0ff;">
        <h2 style="color: #00e0ff;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Esperando Rival</h2>
        <p id="espera_texto">Tu sala se volverá pública en:</p>
        <div id="espera_contador" style="font-size: 3.5rem; color: #fbbf24; font-weight: bold; margin: 15px 0; text-shadow: 0 0 20px rgba(251, 191, 36, 0.6);">05:00</div>
        <p style="font-size: 14px; margin-top: 10px; color: #94a3b8;">No cierres esta ventana. Serás redirigido automáticamente cuando alguien se una.</p>
        <a href="game.php?page=cuevaFlota" class="cp_btn cp_btn_red" style="text-decoration:none;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> Cancelar y Volver</a>
    </div>
</div>
{/if}

<!-- MODAL FIN -->
<div class="cp_modal" id="modal_fin">
    <div class="cp_modal_caja">
        <h2 id="modal_titulo"></h2>
        <p id="modal_mensaje"></p>
        <a href="{$url_lobby}" class="cp_btn cp_btn_green" style="text-decoration:none;">Volver al Lobby</a>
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
    var URL_AJAX = '{/literal}{$url_ajax}{literal}';
    var SALA_ID  = {/literal}{$sala_id}{literal};
    var FASE     = '{/literal}{$fase}{literal}';
    
    var MI_TURNO = {/literal}{if $mi_turno}true{else}false{/if}{literal};
    var TIENE_RIVAL = {/literal}{if $rival_nombre}true{else}false{/if}{literal};
    var YA_COLOQUE = {/literal}{if $ya_coloque}true{else}false{/if}{literal};
    
    // NUEVO: Recibir tiempo exacto y coordenadas de naves guardadas desde el PHP
    var TIEMPO_INICIAL = {/literal}{$time_left}{literal};
    var MIS_NAVES_GUARDADAS = [{/literal}{foreach from=$mi_flota_coords item=c}"{$c}",{/foreach}{literal}];

    var MI_FLOTA = [];
    var LETRAS = ['A','B','C','D','E','F','G','H','I','J'];
    var timerInterval = null;

    // v3.1: preservar el icono SVG del botón al cambiar el texto
    function btnBusy($btn, texto) { $btn.data('html_original', $btn.html()).prop('disabled', true).text(texto); }
    function btnReset($btn) { var h = $btn.data('html_original'); if (h) { $btn.html(h); } $btn.prop('disabled', false); }

    // v3.2 — efectos visuales de los disparos (CERO emojis: la torre es SVG)
    function fxAgua($cell) { $cell.addClass('fx_agua'); setTimeout(function(){ $cell.removeClass('fx_agua'); }, 800); }
    function fxTocado($cell) { $cell.addClass('fx_blast'); setTimeout(function(){ $cell.removeClass('fx_blast'); }, 700); }
    function fxHundido($cell) {
        var html = '<span class="cp_fx_sink">'
                 + '<span class="cp_ring"></span><span class="cp_ring"></span><span class="cp_ring"></span>'
                 + '<svg class="cp_ghost" viewBox="0 0 100 100"><path d="M30 18 L30 30 L70 30 L70 18 L61 18 L61 24 L55 24 L55 18 L45 18 L45 24 L39 24 L39 18 Z" fill="#60a5fa"/><path d="M36 30 L33 58 L67 58 L64 30 Z" fill="#3b82f6"/><rect x="30" y="58" width="40" height="6" rx="2" fill="#2563eb"/><path d="M28 64 L72 64 L76 76 Q77 82 70 82 L30 82 Q23 82 24 76 Z" fill="#1d4ed8"/></svg>'
                 + '<span class="cp_bubble" style="left:20%"></span><span class="cp_bubble" style="left:45%;animation-delay:.3s"></span><span class="cp_bubble" style="left:70%;animation-delay:.6s"></span>'
                 + '</span>';
        $cell.append(html);
        $('#grid_rival').addClass('cp_shake');
        setTimeout(function(){ $cell.find('.cp_fx_sink').remove(); }, 1400);
        setTimeout(function(){ $('#grid_rival').removeClass('cp_shake'); }, 700);
    }
    CuevaSFX.boton(document.querySelector('.cp_wrap'));

    function alerta(tipo, texto) {
        CuevaSFX.play(tipo === 'ok' ? 'ok' : 'err');
        var cls = tipo === 'ok' ? 'cp_alert_ok' : 'cp_alert_err';
        $('#cp_alert').attr('class', 'cp_alert ' + cls).html(texto).fadeIn();
        if (tipo === 'ok') setTimeout(function(){ $('#cp_alert').fadeOut(); }, 4000);
    }

    // --- GENERAR FLOTA ALEATORIA ---
    function generarFlota() {
        var ocupadas = {};
        var naves = [];
        var barcos = [
            {tipo: 'grande',  largo: 6, cant: 1},
            {tipo: 'mediana', largo: 4, cant: 2},
            {tipo: 'pequena', largo: 2, cant: 3}
        ];

        for (var b = 0; b < barcos.length; b++) {
            for (var n = 0; n < barcos[b].cant; n++) {
                var ok = false;
                while (!ok) {
                    var horiz = Math.random() < 0.5;
                    var col = Math.floor(Math.random() * 10);
                    var fila = Math.floor(Math.random() * 10);
                    var casillas = [];
                    var valido = true;

                    for (var i = 0; i < barcos[b].largo; i++) {
                        var c = horiz ? col + i : col;
                        var f = horiz ? fila : fila + i;
                        if (c > 9 || f > 9) { valido = false; break; }
                        var coord = LETRAS[c] + (f + 1);
                        if (ocupadas[coord]) { valido = false; break; }
                        casillas.push(coord);
                    }

                    if (valido) {
                        for (var k = 0; k < casillas.length; k++) ocupadas[casillas[k]] = true;
                        naves.push({tipo: barcos[b].tipo, casillas: casillas});
                        ok = true;
                    }
                }
            }
        }
        return naves;
    }

    function pintarFlota(naves) {
        $('#grid_colocacion .cp_cell').removeClass('nave').addClass('vacio');
        for (var i = 0; i < naves.length; i++) {
            for (var j = 0; j < naves[i].casillas.length; j++) {
                $('#grid_colocacion .cp_cell[data-coord="' + naves[i].casillas[j] + '"]').removeClass('vacio').addClass('nave');
            }
        }
    }

    $('#btn_random').on('click', function(){
        MI_FLOTA = generarFlota();
        pintarFlota(MI_FLOTA);
        $('#btn_confirmar').prop('disabled', false);
        alerta('ok', 'Flota generada. Revisá y confirmá.');
    });

    $('#btn_confirmar').on('click', function(){
        if (MI_FLOTA.length === 0) return;
        btnBusy($(this), 'Confirmando...');
        $.post(URL_AJAX, { accion: 'colocar_flota', sala: SALA_ID, flota: JSON.stringify(MI_FLOTA) })
        .done(function(r){
            if (r.ok) {
                alerta('ok', 'Flota confirmada. Esperando rival...');
                setTimeout(function(){ location.reload(); }, 1500);
            } else {
                alerta('err', r.error);
                btnReset($('#btn_confirmar'));
            }
        });
    });

    // --- DISPARAR ---
    $(document).on('click', '#grid_rival .cp_cell.clickable', function(){
        if (!MI_TURNO) return;
        var coord = $(this).data('coord');
        CuevaSFX.play('disparo');
        if (!confirm('¿Disparar a ' + coord + '?')) return;

        var $cell = $(this);
        $cell.removeClass('clickable');

        $.post(URL_AJAX, { accion: 'disparar', sala: SALA_ID, coord: coord })
        .done(function(r){
            if (!r.ok) {
                alerta('err', r.error);
                $cell.addClass('clickable');
                return;
            }

            $cell.removeClass('vacio');
            if (r.resultado === 'agua') {
                $cell.addClass('agua');
                fxAgua($cell);
                CuevaSFX.play('agua');
                alerta('ok', 'Agua en ' + coord);
            } else if (r.resultado === 'tocado') {
                $cell.addClass('tocado');
                fxTocado($cell);
                CuevaSFX.play('tocado');
                alerta('ok', '¡Tocado en ' + coord + '!');
            } else if (r.resultado === 'hundido') {
                $cell.addClass('hundido');
                fxHundido($cell);
                CuevaSFX.play('hundido');
                alerta('ok', '¡HUNDIDO en ' + coord + '!');
            }

            if (r.victoria) {
                setTimeout(function(){ finPartida(true); }, 800);
            } else {
                setTimeout(function(){ location.reload(); }, 1200);
            }
        })
        .fail(function(){
            alerta('err', 'Error de conexión. La casilla sigue disponible.');
            $cell.addClass('clickable');
        });
    });

    // --- RENDIRSE ---
    $('#btn_rendirse').on('click', function(){
        if (!confirm('¿Rendirse? Perderás el pozo.')) return;
        var $btn = $(this);
        btnBusy($btn, 'Rindiéndose...');
        $.post(URL_AJAX, { accion: 'rendirse', sala: SALA_ID })
        .done(function(r){
            if (r.ok) { finPartida(false); }
            else { alerta('err', r.error || 'No se pudo procesar la rendición'); btnReset($btn); }
        })
        .fail(function(){ alerta('err', 'Error de conexión'); btnReset($btn); });
    });

    // --- FIN DE PARTIDA ---
    function finPartida(gane) {
        $('#modal_titulo').text(gane ? '¡VICTORIA!' : 'DERROTA');
        CuevaSFX.play(gane ? 'victoria' : 'derrota');
        if (gane) { CuevaSFX.confeti(); }
        $('#modal_mensaje').html(gane 
            ? 'Has ganado el pozo de <b>{/literal}{$pozo|number_format:0:',':'.'}{literal} {/literal}{$moneda_label}{literal}</b>'
            : 'Has perdido el pozo de <b>{/literal}{$pozo|number_format:0:',':'.'}{literal} {/literal}{$moneda_label}{literal}</b>');
        $('#modal_fin').css('display', 'flex');
        if (timerInterval) clearInterval(timerInterval);
    }

    // --- FUNCIÓN PARA VERIFICAR TIMEOUT ---
    function verificarEstadoTimeout() {
        $.post(URL_AJAX, { accion: 'check_estado', sala: SALA_ID })
        .done(function(r){
            if (r.estado === 'cancelada') {
                alert('La partida ha sido cancelada por inactividad. Se ha devuelto el dinero.');
                location.href = 'game.php?page=cuevaFlota';
            } else if (r.estado === 'finalizada') {
                finPartida(r.gane_yo);
            } else {
                location.reload();
            }
        });
    }

    // --- LÓGICA DEL CONTADOR VISUAL BLINDADO ---
    function iniciarTimer(segundos) {
        if (timerInterval) clearInterval(timerInterval);
        
        var tiempo = parseInt(segundos);
        // BLINDAJE: Si el tiempo es negativo o inválido, forzar a 0
        if (isNaN(tiempo) || tiempo < 0) {
            tiempo = 0;
        }
        
        function updateUI() {
            var m = Math.floor(tiempo / 60);
            var s = tiempo % 60;
            $('#cp_timer').text((m<10?'0':'')+m+':'+(s<10?'0':'')+s);
            if (tiempo <= 10) $('#cp_timer').css('color', '#ef4444');
            else $('#cp_timer').css('color', '#fbbf24');
        }
        
        updateUI();
        
        // Si al cargar ya es 0 (o negativo), forzar verificación inmediata
        if (tiempo <= 0) {
            verificarEstadoTimeout();
            return;
        }
        
        timerInterval = setInterval(function() {
            tiempo--;
            updateUI();
            
            if (tiempo <= 0) {
                clearInterval(timerInterval);
                verificarEstadoTimeout();
            }
        }, 1000);
    }

    // --- INICIALIZACIÓN AL CARGAR LA PÁGINA ---
    $(document).ready(function() {
        // 1. Redibujar naves si el jugador recargó en la fase de colocación
        if (FASE === 'colocacion' && MIS_NAVES_GUARDADAS.length > 0) {
            for (var i = 0; i < MIS_NAVES_GUARDADAS.length; i++) {
                $('#grid_colocacion .cp_cell[data-coord="' + MIS_NAVES_GUARDADAS[i] + '"]').removeClass('vacio').addClass('nave');
            }
            // Habilitar el botón de confirmar en caso de que recargue y quiera confirmar
            if (!YA_COLOQUE) {
                $('#btn_confirmar').prop('disabled', false);
            }
        }

        // 2. Iniciar el reloj con el tiempo exacto del servidor
        if (TIENE_RIVAL) {
            if (TIEMPO_INICIAL > 0) {
                iniciarTimer(TIEMPO_INICIAL);
            } else {
                // Si el servidor dice que el tiempo es 0 o negativo, forzamos la verificación
                verificarEstadoTimeout();
            }
        }
    });

    // --- TIEMPO DE ESPERA (MODAL) ---
    if (!TIENE_RIVAL) {
        var llaveEspera = 'cueva_espera_' + SALA_ID;
        var start = localStorage.getItem(llaveEspera);
        if (!start) {
            start = Date.now();
            localStorage.setItem(llaveEspera, start);
        }

        var checkEspera = setInterval(function() {
            var ahora = Date.now();
            var pasado = Math.floor((ahora - start) / 1000);
            var restante = 300 - pasado;

            if (restante <= 0) {
                clearInterval(checkEspera);
                $('#espera_texto').html('<b style="color:#fbbf24;">Tu sala ahora es pública.</b><br>Esperando que alguien se una desde el lobby...');
                $('#espera_contador').hide();
            } else {
                var m = Math.floor(restante / 60);
                var s = restante % 60;
                $('#espera_contador').text((m<10?'0':'')+m+':'+(s<10?'0':'')+s);
            }

            $.post(URL_AJAX, { accion: 'check_estado', sala: SALA_ID })
            .done(function(r){
                if (r.ok && r.estado === 'jugando') {
                    clearInterval(checkEspera);
                    localStorage.removeItem(llaveEspera);
                    location.reload();
                }
                if (r.ok && r.estado === 'finalizada') {
                    location.href = 'game.php?page=cuevaFlota';
                }
            });
        }, 2000);
    }

    // --- POLLING (Recarga si cambia el turno o se cancela) ---
    if (FASE === 'disparos' && TIENE_RIVAL) {
        setInterval(function(){
            $.post(URL_AJAX, { accion: 'check_estado', sala: SALA_ID })
            .done(function(r){
                if (r.ok) {
                    if (r.estado === 'finalizada') {
                        finPartida(r.gane_yo);
                    } else if (r.estado === 'cancelada') {
                        alert('La partida ha sido cancelada por inactividad. Se ha devuelto el dinero.');
                        location.href = 'game.php?page=cuevaFlota';
                    } else if (r.mi_turno !== MI_TURNO) {
                        CuevaSFX.play('turno');
                        location.reload();
                    }
                }
            });
        }, 5000);
    }

    // --- AUTO-RECARGA EN COLOCACION ---
    if (FASE === 'colocacion' && TIENE_RIVAL) {
        setInterval(function(){
            $.post(URL_AJAX, { accion: 'check_estado', sala: SALA_ID })
            .done(function(r){
                if (r.ok) {
                    if (r.estado === 'cancelada') {
                        alert('La partida ha sido cancelada por inactividad. Se ha devuelto el dinero.');
                        location.href = 'game.php?page=cuevaFlota';
                    } else if (r.fase !== 'colocacion') {
                        location.reload();
                    }
                }
            });
        }, 4000);
    }
})();
{/literal}
</script>

</div>

{/block}