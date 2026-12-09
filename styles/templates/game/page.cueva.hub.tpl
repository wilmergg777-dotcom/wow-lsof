{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>
    {* v2.8 — navegación entre los 6 mini juegos (un botón solo si su módulo está activo) *}
    <div class="ws-cats commnav gamestopnav">
        {if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Mini Torneos</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><path d="M8 20v2h8v-2"/><path d="m12.5 17-.5-1-.5 1h1z"/><path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/></svg> Cueva Pirata</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg> Rifas</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/><circle cx="12" cy="12" r="1"/></svg> Lotería</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/></svg> Golpe de Topo</a>{/if}
        <a href="game.php?page=minijuegopachinko" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg> Pachinko</a>
        <a href="game.php?page=minijuegocrash" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg> Crash</a>
        {if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Memoria Navideña</a>{/if}
    </div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.cueva.hub.tpl === *}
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
/* Estilos del Hub Pirata v3.1 — moderno, 3D y flotante */
.hub_wrap { max-width: 1000px; margin: 20px auto; padding: 15px; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; text-align: center; position: relative; }
.hub_title { font-size: clamp(22px, 4vw, 34px); color: #fff; margin-bottom: 10px; text-shadow: 0 0 18px rgba(0, 224, 255, 0.75), 0 0 6px rgba(0,224,255,.5); font-weight: 800; letter-spacing: 2px; display: flex; align-items: center; justify-content: center; gap: 12px; }
.hub_title svg { width: 34px; height: 34px; color: #f5b73e; filter: drop-shadow(0 0 8px rgba(245, 183, 62, .6)); animation: hubFloat 3.6s ease-in-out infinite; }
.hub_title svg:last-child { animation-delay: 1.8s; color: #00e0ff; filter: drop-shadow(0 0 8px rgba(0, 224, 255, .6)); }
.hub_subtitle { color: #a4b0c2; font-size: 14px; margin-bottom: 22px; }

.hub_balance { display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 20px; background: rgba(6, 12, 24, 0.55); border: 1px solid rgba(0, 224, 255, 0.45); border-radius: 999px; padding: 9px 26px; margin-bottom: 30px; font-size: 14px; font-weight: 700; color: #00e0ff; box-shadow: 0 0 18px rgba(0, 224, 255, 0.25), inset 0 0 14px rgba(0,224,255,.08); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); animation: hubFloat 5s ease-in-out infinite; }
.hub_balance span { color: #f5b73e; }
.hub_balance svg { vertical-align: -2px; }

@keyframes hubFloat {
    0%, 100% { transform: translateY(0); }
    50%      { transform: translateY(-9px); }
}

/* Grilla de Juegos */
.hub_grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 22px; margin-bottom: 20px; }

/* Tarjetas con profundidad 3D */
.hub_card {
    background: linear-gradient(165deg, rgba(17, 26, 46, 0.92) 0%, rgba(9, 14, 26, 0.96) 100%);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid #2a3a5a;
    border-radius: 16px;
    padding: 28px 20px 24px;
    position: relative;
    overflow: hidden;
    transition: transform .35s ease, border-color .35s ease, box-shadow .35s ease;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 262px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255,255,255,.06);
}
.hub_card::before {
    content: ""; position: absolute; inset: 0;
    background: linear-gradient(115deg, transparent 30%, rgba(255,255,255,.09) 46%, rgba(255,255,255,.02) 54%, transparent 70%);
    transform: translateX(-120%); transition: transform .7s ease; pointer-events: none;
}
.hub_card:hover::before { transform: translateX(120%); }
.hub_card:hover {
    transform: perspective(850px) rotateX(2.5deg) rotateY(-2.5deg) translateY(-6px);
    border-color: #00e0ff;
    box-shadow: 0 22px 44px rgba(0, 224, 255, 0.18), 0 12px 30px rgba(0, 0, 0, 0.5);
}
.hub_card.locked:hover {
    border-color: #4a4a5a;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.5);
    transform: none;
}
/* v7.23 (foto del propietario): las tarjetas PRÓXIMAMENTE no dejan un
   hueco enorme entre la descripción y el botón */
.hub_card.locked { min-height: 0 !important; }
.hub_card.locked .hub_card_desc { margin-bottom: 14px !important; }

/* Iconos grandes flotando */
.hub_card_icon {
    margin-bottom: 14px;
    display: block;
    line-height: 1;
    text-align: center;
}
.hub_card_icon svg {
    width: 58px; height: 58px; color: #ffd76e;
    filter: drop-shadow(0 6px 10px rgba(0,0,0,.5)) drop-shadow(0 0 14px rgba(255, 215, 110, .35));
    animation: hubFloat 3.8s ease-in-out infinite;
}
.hub_card:nth-child(2) .hub_card_icon svg { animation-delay: .6s; color: #9fe0ff; filter: drop-shadow(0 6px 10px rgba(0,0,0,.5)) drop-shadow(0 0 14px rgba(120, 200, 255, .35)); }
.hub_card_icon[style*="opacity"] svg { animation-duration: 6s; opacity: .45; color: #94a3b8; filter: none; }

.hub_card_title {
    font-size: 20px;
    font-weight: 800;
    color: #fff;
    margin-bottom: 10px;
    letter-spacing: 1px;
    text-transform: uppercase;
    display: block;
    text-shadow: 0 2px 8px rgba(0,0,0,.6);
}
.hub_card_desc {
    font-size: 13px;
    color: #94a3b8;
    margin-bottom: 20px;
    flex-grow: 1;
    line-height: 1.55;
}

/* Botones de las tarjetas */
.hub_btn {
    display: block; width: 100%; padding: 14px 0; border-radius: 10px; border: none;
    font-size: 14px; font-weight: 800; text-transform: uppercase; text-decoration: none;
    transition: all .3s ease; cursor: pointer; letter-spacing: 1px;
    position: relative; overflow: hidden;
}
.hub_btn_gold { background: linear-gradient(135deg, #b45309, #f59e0b 55%, #fbbf24); color: #fff; box-shadow: 0 8px 20px rgba(245, 158, 11, 0.35), inset 0 1px 0 rgba(255,255,255,.35); }
.hub_btn_gold:hover { box-shadow: 0 10px 26px rgba(251, 191, 36, 0.5), inset 0 1px 0 rgba(255,255,255,.4); transform: translateY(-2px) scale(1.02); }
.hub_btn_gold:active { transform: translateY(0) scale(.99); }

.hub_btn_locked { background: rgba(255, 255, 255, 0.05); color: #64748b; cursor: not-allowed; border: 1px solid rgba(255,255,255,0.06); }

/* Tarjetas destacadas */
.hub_card.active { border-color: rgba(251, 191, 36, 0.55); box-shadow: 0 12px 30px rgba(0,0,0,.45), 0 0 22px rgba(251, 191, 36, 0.12), inset 0 1px 0 rgba(255,255,255,.06); }
.hub_card.active .hub_card_icon svg { filter: drop-shadow(0 6px 10px rgba(0,0,0,.5)) drop-shadow(0 0 16px rgba(251, 191, 36, 0.5)); }
.hub_card.active:hover { border-color: #fbbf24; box-shadow: 0 22px 44px rgba(0,0,0,.5), 0 0 30px rgba(251, 191, 36, 0.25); }

/* Etiqueta PRONTO */
.hub_badge_soon {
    position: absolute; top: 14px; right: -30px; background: linear-gradient(135deg, #ef4444, #b91c1c); color: white;
    font-size: 10px; font-weight: bold; padding: 4px 34px; transform: rotate(45deg);
    box-shadow: 0 3px 8px rgba(0,0,0,0.5); letter-spacing: 1px; z-index: 10;
}

@media (max-width: 768px) {
    .hub_grid { grid-template-columns: 1fr; gap: 16px; }
    .hub_title { font-size: 24px; }
    .hub_title svg { width: 26px; height: 26px; }
    .hub_card:hover { transform: translateY(-4px); }
}
</style>
{/literal}

<div class="hub_wrap">
    
    <div class="hub_title"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 15h18l-2 5H5z"/><path d="M6 15V9h12v6"/><path d="M9 9V5h6v4"/></svg> LA CUEVA PIRATA <svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg></div>
    <div class="hub_subtitle">Bienvenido al Mercado Pirata. Elegí tu juego y demostrá quién manda en los mares.</div>
    
    <div class="hub_balance">
        <div><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> Saldo: <span>{$saldo_riel|number_format:0:',':'.'} {$moneda_riel}</span></div>
        <div><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#a855f7"/></svg> MO: <span>{$saldo_darkmatter|number_format:0:',':'.'}</span></div>
    </div>

    <div class="hub_grid">
        
        <!-- JUEGO 1: Hundir la Flota (ACTIVO) -->
        <div class="hub_card active">
            <div>
                <div class="hub_card_icon"><svg class="mico" width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 15h18l-2 5H5z"/><path d="M6 15V9h12v6"/><path d="M9 9V5h6v4"/></svg></div>
                <div class="hub_card_title">Hundir la Flota</div>
                <div class="hub_card_desc">Duelo 1v1 por turnos. Apostá tus NTX-20, posicioná tu flota y destruí las 20 casillas de tu rival.</div>
            </div>
            <a href="game.php?page=cuevaFlota" class="hub_btn hub_btn_gold">Jugar Ahora</a>
        </div>

        <!-- JUEGO 2: Ajedrez (ACTIVO) -->
        <div class="hub_card active">
            <div>
                <div class="hub_card_icon"><svg class="mico" width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="6" r="3"/><path d="M9.5 9 8 20h8L14.5 9"/><path d="M6 20h12"/></svg></div>
                <div class="hub_card_title">Ajedrez Pirata</div>
                <div class="hub_card_desc">Duelo 1v1 clásico. Jugá con blancas o negras, demostrá tu estrategia y llevate el pozo con un jaque mate.</div>
            </div>
            <a href="game.php?page=cuevaFlota&juego=ajedrez" class="hub_btn hub_btn_gold">Jugar Ahora</a>
        </div>

        <!-- JUEGO 3: Dados (BLOQUEADO) -->
        <div class="hub_card locked">
            <div class="hub_badge_soon">PRONTO</div>
            <div>
                <div class="hub_card_icon" style="opacity: 0.5;"><svg class="mico" width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8.5 8.5h.01M15.5 8.5h.01M8.5 15.5h.01M15.5 15.5h.01M12 12h.01"/></svg></div>
                <div class="hub_card_title" style="color: #94a3b8;">Dados del Capitán</div>
                <div class="hub_card_desc">Tirá los dados contra la casa. Adiviná el número y duplicá tu apuesta al instante.</div>
            </div>
            <button class="hub_btn hub_btn_locked" disabled>Próximamente</button>
        </div>

        <!-- JUEGO 4: Blackjack (BLOQUEADO) -->
        <div class="hub_card locked">
            <div class="hub_badge_soon">PRONTO</div>
            <div>
                <div class="hub_card_icon" style="opacity: 0.5;"><svg class="mico" width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M12 6l3 8-3-2-3 2z"/></svg></div>
                <div class="hub_card_title" style="color: #94a3b8;">Blackjack Pirata</div>
                <div class="hub_card_desc">El clásico juego de cartas. Sumá 21 sin pasarte y vencé al crupier para llevarte el pozo.</div>
            </div>
            <button class="hub_btn hub_btn_locked" disabled>Próximamente</button>
        </div>

        <!-- JUEGO 5: Pachinko (ACTIVO) — apuestas de Materia Oscura -->
        <div class="hub_card active">
            <div>
                <div class="hub_card_icon"><svg class="mico" width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4" r="2"/><path d="M5 10v3a7 7 0 0 0 14 0v-3"/><path d="M12 15v6"/><circle cx="6" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="14" cy="10" r="1.2"/><circle cx="18" cy="10" r="1.2"/></svg></div>
                <div class="hub_card_title">Pachinko Pirata</div>
                <div class="hub_card_desc">La máquina de la cueva. Apostá Materia Oscura, soltá la bolita y llevate el pozo según donde caiga. Si ganás se suma al instante; si perdés se descuenta.</div>
            </div>
            <a href="game.php?page=minijuegopachinko" class="hub_btn hub_btn_gold">Jugar Ahora</a>
        </div>

        <!-- JUEGO 6: Crash (ACTIVO) — apuestas de Materia Oscura -->
        <div class="hub_card active">
            <div>
                <div class="hub_card_icon"><svg class="mico" width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21l6-6"/><path d="M13 5l6 6-9 9H5v-5z"/></svg></div>
                <div class="hub_card_title">Crash del Corsario</div>
                <div class="hub_card_desc">Retirate antes de que explote. El multiplicador sube y sube: cobrá a tiempo y tu apuesta de Materia Oscura se multiplica; si te quedás, la perdés.</div>
            </div>
            <a href="game.php?page=minijuegocrash" class="hub_btn hub_btn_gold">Jugar Ahora</a>
        </div>

    </div>

</div>

</div>

{/block}