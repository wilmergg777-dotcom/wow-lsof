{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>
    {* v2.8 — navegación entre los 6 mini juegos (un botón solo si su módulo está activo) *}
    <div class="ws-cats commnav gamestopnav">
        {if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Mini Torneos</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><path d="M8 20v2h8v-2"/><path d="m12.5 17-.5-1-.5 1h1z"/><path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/></svg> Cueva Pirata</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg> Rifas</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/><circle cx="12" cy="12" r="1"/></svg> Lotería</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/></svg> Golpe de Topo</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m17 14 3 3.3a1 1 0 0 1-.7 1.7H4.7a1 1 0 0 1-.7-1.7L7 14h-.3a1 1 0 0 1-.7-1.7L9 9h-.2A1 1 0 0 1 8 7.3L12 3l4 4.3a1 1 0 0 1-.8 1.7H15l3 3.3a1 1 0 0 1-.7 1.7H17Z"/><path d="M12 22v-3"/></svg> Memoria Navideña</a>{/if}
    </div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.raffles.default.tpl === *}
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
.astroraffle_prizes_box {
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid rgba(251, 191, 36, 0.25);
    border-radius: 8px;
    padding: 8px 10px;
    margin-bottom: 10px;
    text-align: left;
}
.astroraffle_prize_line {
    display: flex;
    align-items: flex-start;
    gap: 7px;
    margin-bottom: 4px;
}
.astroraffle_prize_line:last-of-type { margin-bottom: 0; }
.astroraffle_prize_lugar {
    flex: 0 0 auto;
    background: linear-gradient(180deg, #0066cc, #0099ff);
    border: 1px solid #00e0ff;
    color: #fff;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 6px;
    box-shadow: 0 0 6px rgba(0,224,255,.4);
    line-height: 1.4;
}
.astroraffle_prize_txt {
    color: #fbbf24;
    font-size: 11px;
    font-weight: 600;
    line-height: 1.45;
}
.astroraffle_places_badge {
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed rgba(148, 163, 184, 0.3);
    color: #94a3b8;
    font-size: 9.5px;
    text-transform: uppercase;
    letter-spacing: .5px;
}
</style>
{/literal}


<style>
/* ═══════════════════════════════════════════════════════════
   RIFAS — AstroIO v3.0
   Glassmorphism + Acento Cyan
   Prefijo: .astroraffle_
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

.astroraffle_wrap {
    max-width: 900px;
    margin: 0 auto;
    text-align: center;
}
.astroraffle_panel {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    padding: 14px 16px;
    margin-bottom: 14px;
    text-align: left;
    display: inline-block;
    width: 100%;
    box-sizing: border-box;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
}
.astroraffle_title {
    text-transform: uppercase;
    color: var(--accent-cyan);
    font-size: 13px;
    font-weight: bold;
    border-bottom: 1px solid rgba(0, 224, 255, 0.2);
    padding-bottom: 6px;
    margin-bottom: 10px;
    letter-spacing: 0.5px;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.3);
}
.astroraffle_grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
}
.astroraffle_card {
    background: rgba(0, 0, 0, 0.35);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid var(--border-color);
    border-left: 3px solid var(--accent-cyan);
    border-radius: 8px;
    padding: 10px 12px;
    transition: all 0.25s ease;
    cursor: pointer;
    text-align: left;
}
.astroraffle_card:hover {
    border-left-color: var(--accent-cyan);
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.35);
    transform: translateY(-2px);
}
.astroraffle_card.urgent { border-left-color: var(--accent-gold); }
.astroraffle_card.danger { border-left-color: var(--accent-red); }
.astroraffle_card_head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
}
.astroraffle_card_name {
    color: var(--text-title);
    font-weight: bold;
    font-size: 11.5px;
}
.astroraffle_icon {
    display: inline-block;
    width: 22px;
    height: 22px;
    background: linear-gradient(135deg, #0066cc 0%, #00ccff 100%);
    color: #000;
    border-radius: 4px;
    text-align: center;
    line-height: 22px;
    font-weight: bold;
    font-size: 12px;
    margin-right: 6px;
    box-shadow: 0 0 8px rgba(0, 224, 255, 0.4);
}
.astroraffle_bar_wrap {
    background: rgba(0, 0, 0, 0.5);
    border-radius: 4px;
    height: 8px;
    overflow: hidden;
    margin: 6px 0;
    position: relative;
    border: 1px solid var(--border-color);
}
.astroraffle_bar {
    background: linear-gradient(90deg, #0066cc, var(--accent-cyan));
    height: 100%;
    border-radius: 4px;
    transition: width 0.4s ease;
    box-shadow: 0 0 8px rgba(0, 224, 255, 0.5) inset;
}
.astroraffle_bar_txt {
    font-size: 9.5px;
    color: var(--text-muted);
    text-align: right;
}
.astroraffle_row {
    display: flex;
    justify-content: space-between;
    font-size: 10.5px;
    color: var(--text-main);
    margin: 3px 0;
}
.astroraffle_row b { color: var(--text-title); }
.astroraffle_prize {
    color: var(--accent-gold);
    font-weight: bold;
    font-size: 11px;
    margin: 4px 0;
    text-shadow: 0 0 8px rgba(251, 191, 36, 0.3);
}
.astroraffle_winner {
    color: var(--accent-green);
    font-weight: bold;
    font-size: 11px;
    margin: 4px 0;
    text-shadow: 0 0 8px rgba(74, 255, 136, 0.4);
}
.astroraffle_btn {
    display: block;
    text-align: center;
    background: linear-gradient(135deg, #0066cc 0%, #0099ff 100%);
    color: #fff;
    text-decoration: none;
    padding: 6px 10px;
    border-radius: 6px;
    font-size: 10.5px;
    font-weight: bold;
    margin-top: 8px;
    transition: all 0.25s ease;
    border: 1px solid var(--accent-cyan);
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astroraffle_btn:hover {
    background: linear-gradient(135deg, #0099ff 0%, #00ccff 100%);
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.55);
    color: #fff;
    text-decoration: none;
    transform: translateY(-2px);
}
.astroraffle_btn:active {
    transform: translateY(0);
}
.astroraffle_msg {
    padding: 10px 14px;
    border-radius: 8px;
    margin-bottom: 12px;
    font-size: 11.5px;
    text-align: left;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.astroraffle_msg.success {
    background: rgba(74, 255, 136, 0.10);
    border-left: 3px solid var(--accent-green);
    color: var(--accent-green);
}
.astroraffle_msg.error {
    background: rgba(239, 68, 68, 0.10);
    border-left: 3px solid var(--accent-red);
    color: var(--accent-red);
}
.astroraffle_msg.info {
    background: rgba(0, 224, 255, 0.10);
    border-left: 3px solid var(--accent-cyan);
    color: var(--accent-cyan);
}
.astroraffle_empty {
    color: var(--text-muted);
    font-size: 11px;
    text-align: center;
    padding: 20px;
    font-style: italic;
}
.astroraffle_nav {
    margin-bottom: 12px;
    text-align: left;
}
.astroraffle_nav a {
    color: var(--accent-cyan);
    text-decoration: none;
    font-size: 11px;
    margin-right: 14px;
    padding: 4px 8px;
    border-radius: 6px;
    transition: all 0.25s ease;
    border: 1px solid transparent;
}
.astroraffle_nav a:hover {
    background: rgba(0, 224, 255, 0.1);
    border-color: rgba(0, 224, 255, 0.4);
    text-decoration: none;
    transform: translateY(-1px);
}
.astroraffle_nav a.active {
    background: rgba(0, 224, 255, 0.15);
    color: var(--accent-cyan);
    border-color: var(--accent-cyan);
    box-shadow: 0 0 10px rgba(0, 224, 255, 0.3);
}
</style>

<div class="astroraffle_wrap">

    {if $msg}
    <div class="astroraffle_msg {$msg_type}">{$msg}</div>
    {/if}

    <div class="astroraffle_nav">
        <a href="game.php?page=raffles" class="active">Rifas Activas</a>
        <a href="game.php?page=raffles&mode=misBoletos">Mis Boletos</a>
    </div>

    <div class="astroraffle_panel">
        <div class="astroraffle_title">Rifas Activas</div>

        {if $hay_activas}
        <div class="astroraffle_grid">
            {foreach $raffles_activas as $r}
            <div class="astroraffle_card {if $r.tiempo_restante == 'SORTEANDO...'}danger{/if}">
                <div class="astroraffle_card_head">
                    <span class="astroraffle_card_name">
                        <span class="astroraffle_icon">R</span>{$r.titulo}
                    </span>
                </div>

                {* v2.4.22 - TODOS los premios visibles SIN comprar boleto *}
                <div class="astroraffle_prizes_box">
                    {if isset($r.premios_por_lugar) && $r.premios_por_lugar|@count > 0}
                        {foreach $r.premios_por_lugar as $grupo}
                        <div class="astroraffle_prize_line">
                            <span class="astroraffle_prize_lugar">L{$grupo.lugar}</span>
                            <span class="astroraffle_prize_txt">{$grupo.textos_joined|default:''}</span>
                        </div>
                        {/foreach}
                        <div class="astroraffle_places_badge"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg> {$r.premios_por_lugar|@count} lugar{if $r.premios_por_lugar|@count > 1}es{/if} con premio</div>
                    {else}
                        <div class="astroraffle_prize">Premio por anunciar</div>
                    {/if}
                </div>

                <div class="astroraffle_bar_wrap">
                    <div class="astroraffle_bar" style="width: {$r.pct}%"></div>
                </div>
                <div class="astroraffle_bar_txt">{$r.boletos_vendidos} / {$r.max_boletos} boletos</div>

                <div class="astroraffle_row">
                    <span>Tiempo:</span>
                    <b>{$r.tiempo_restante}</b>
                </div>
                <div class="astroraffle_row">
                    <span>Precio:</span>
                    <b>{$r.precio_boleto} {$r.moneda_nombre}</b>
                </div>

                <a href="game.php?page=raffles&mode=view&id={$r.id}" class="astroraffle_btn">VER RIFA</a>
            </div>
            {/foreach}
        </div>
        {else}
        <div class="astroraffle_empty">No hay rifas activas por el momento</div>
        {/if}
    </div>

    {if $hay_finalizadas}
    <div class="astroraffle_panel">
        <div class="astroraffle_title">Rifas Finalizadas</div>
        <div class="astroraffle_grid">
            {foreach $raffles_finalizadas as $r}
            <div class="astroraffle_card">
                <div class="astroraffle_card_head">
                    <span class="astroraffle_card_name">
                        <span class="astroraffle_icon">R</span>{$r.titulo}
                    </span>
                </div>
                <div class="astroraffle_row">
                    <span>Boletos:</span>
                    <b>{$r.boletos_vendidos}</b>
                </div>
                <div class="astroraffle_row">
                    <span>Premios:</span>
                    <b>{$r.premios_resumen|default:$r.premio_principal}</b>
                </div>
                {if isset($r.premios.0.ganador_username) && $r.premios.0.ganador_username}
                <div class="astroraffle_winner">
                    Ganador: {$r.premios.0.ganador_username}
                </div>
                {/if}
                <a href="game.php?page=raffles&mode=view&id={$r.id}" class="astroraffle_btn">VER RESULTADO</a>
            </div>
            {/foreach}
        </div>
    </div>
    {/if}

</div>

</div>

{/block}