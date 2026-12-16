{block name="title" prepend}{$pageTitle}{/block}
{block name="content"}
{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/shared.mission.raport.tpl === *}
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
/* ═══════════════════════════════════════════════════ */
/* REPORTE DE BATALLA — Estilo AstroIO / Althar-Nova  */
/* Prefijo: .astrorap_                                */
/* v1.2 - Añadido visual para Buff Climático          */
/* ═══════════════════════════════════════════════════ */

.astrorap_wrap {
    max-width: 980px;
    margin: 0 auto;
    padding: 18px 12px 40px;
    font-family: Verdana, Arial, sans-serif;
    font-size: 11px;
    color: #c8d6e5;
    min-height: 100vh;
    position: relative;
    text-align: center;

    background-image: url('./styles/theme/gow/img/battle_report.webp');
    background-size: cover;
    background-position: center top;
    background-attachment: fixed;
    background-repeat: no-repeat;
    background-color: #050810;
}

/* Capa oscura encima para leer el texto */
.astrorap_wrap::before {
    content: "";
    position: fixed;
    inset: 0;
    background: radial-gradient(
        ellipse at center,
        rgba(5,8,16,0.35) 0%,
        rgba(5,8,16,0.80) 65%,
        rgba(5,8,16,0.95) 100%
    );
    pointer-events: none;
    z-index: 0;
}
.astrorap_wrap > * { position: relative; z-index: 1; }

/* ═══════════ CABECERA VS ═══════════ */
.astrorap_vs {
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    gap: 12px;
    align-items: center;
    margin-bottom: 18px;
    padding: 10px 0;
    border-bottom: 1px solid rgba(0,204,255,0.15);
}
.astrorap_vs_name {
    font-size: 18px;
    font-weight: bold;
    color: #7a8aa0;
    letter-spacing: 0.5px;
    padding: 6px 10px;
    border-radius: 6px;
    background: rgba(0,0,0,0.3);
    transition: 0.2s ease;
}
.astrorap_vs_name.winner {
    color: #4aff88;
    text-shadow: 0 0 14px rgba(74,255,136,0.6);
}
.astrorap_vs_name.loser { color: #ff6b7a; }
.astrorap_vs_label {
    font-size: 14px;
    color: #4a9eff;
    font-weight: bold;
    letter-spacing: 2px;
    text-shadow: 0 0 8px rgba(74,158,255,0.5);
}

/* Fecha */
.astrorap_date {
    text-align: center;
    color: #7a8aa0;
    font-size: 11px;
    margin-bottom: 20px;
    letter-spacing: 0.5px;
    line-height: 1.6;
}
.astrorap_date b { color: #c8d6e5; }

/* ═══════════ ETIQUETA DE RONDA ═══════════ */
.astrorap_round_label {
    text-align: center;
    margin: 22px 0 10px;
    color: #4a9eff;
    font-size: 13px;
    font-weight: bold;
    text-shadow: 0 0 10px rgba(74,158,255,0.5);
    letter-spacing: 1px;
    position: relative;
}
.astrorap_round_label::before,
.astrorap_round_label::after {
    content: "";
    position: absolute;
    top: 50%;
    width: 30%;
    height: 1px;
    background: linear-gradient(to right, transparent, #1e3a5a, transparent);
}
.astrorap_round_label::before { left: 0; }
.astrorap_round_label::after  { right: 0; }
.astrorap_round_label span {
    display: block;
    color: #4a5568;
    font-size: 9px;
    font-weight: normal;
    letter-spacing: 2px;
    text-transform: uppercase;
    text-shadow: none;
}

/* ═══════════ FILA DE RONDA ═══════════ */
.astrorap_round {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    align-items: start;
    position: relative;
}
.astrorap_side {
    display: flex;
    flex-direction: column;
    gap: 10px;
    min-width: 0;
}

/* ═══════════ TARJETA DE JUGADOR ═══════════ */
.astrorap_card {
    background: linear-gradient(135deg, rgba(15,30,50,0.88), rgba(8,20,35,0.96));
    border: 1px solid #1e3a5a;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(0,0,0,0.5);
    text-align: left;
}
.astrorap_card.attacker  { border-left: 3px solid #4a9eff; }
.astrorap_card.defender  { border-left: 3px solid #4a9eff; }
.astrorap_card.defeated  { border-left: 3px solid #ff3355 !important; opacity: 0.75; }

/* Cabecera tarjeta */
.astrorap_card_head {
    padding: 7px 10px;
    background: linear-gradient(135deg, rgba(74,158,255,0.15), rgba(74,158,255,0.04));
    border-bottom: 1px solid #1e3a5a;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    user-select: none;
}
.astrorap_card.defeated .astrorap_card_head {
    background: linear-gradient(135deg, #4a1520, #6a2030);
}
.astrorap_card_name {
    color: #4a9eff;
    font-size: 11px;
    font-weight: bold;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.astrorap_card.defeated .astrorap_card_name { color: #ff6b7a; }
.astrorap_toggle {
    color: #4a9eff;
    font-size: 16px;
    font-weight: bold;
    line-height: 1;
    padding: 0 6px;
    background: rgba(74,158,255,0.12);
    border-radius: 4px;
    min-width: 20px;
    text-align: center;
}
.astrorap_card.defeated .astrorap_toggle {
    color: #ff6b7a;
    background: rgba(255,51,85,0.15);
}

/* Bonos */
.astrorap_card_bonus {
    padding: 4px 10px;
    font-size: 9.5px;
    color: #7a8aa0;
    background: rgba(0,0,0,0.25);
    border-bottom: 1px solid #142a40;
    text-align: center;
    letter-spacing: 0.3px;
}

/* Vista previa cuando está cerrado */
.astrorap_summary {
    text-align: center;
    padding: 8px 10px;
    font-size: 10px;
    color: #7a8aa0;
    background: rgba(0,0,0,0.15);
    border-bottom: 1px solid #142a40;
}
.astrorap_summary b {
    color: #4a9eff;
    font-weight: bold;
    font-size: 11px;
}
.astrorap_summary .red {
    color: #ff3355;
    font-weight: bold;
}

/* Grid de naves */
.astrorap_ships {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1px;
    background: #0a1828;
    padding: 1px;
}
.astrorap_ship {
    display: grid;
    grid-template-columns: 44px 1fr auto;
    gap: 6px;
    align-items: center;
    padding: 5px 7px;
    background: rgba(10,25,45,0.6);
    transition: background 0.15s ease;
}
.astrorap_ship:hover { background: rgba(20,45,75,0.85); }
.astrorap_ship_img {
    width: 44px;
    height: 36px;
    object-fit: contain;
    filter: drop-shadow(0 0 3px rgba(74,158,255,0.35));
}
.astrorap_ship_info { min-width: 0; }
.astrorap_ship_name {
    color: #c8d6e5;
    font-size: 10px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    line-height: 1.2;
}
.astrorap_ship_count {
    color: #fff;
    font-size: 11px;
    font-weight: bold;
    margin-top: 1px;
}
.astrorap_ship_stats {
    font-size: 9px;
    color: #7a8aa0;
    text-align: right;
    line-height: 1.4;
    min-width: 44px;
}
.astrorap_ship_stats b { color: #c8d6e5; font-weight: normal; }

/* Tarjeta destruida */
.astrorap_empty {
    text-align: center;
    padding: 22px 10px;
    color: #ff3355;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 2px;
    text-transform: uppercase;
    text-shadow: 0 0 8px rgba(255,51,85,0.5);
}

/* ═══════════ BARRA DE BALANCE ═══════════ */
.astrorap_balance {
    margin: 12px auto 4px;
    max-width: 620px;
    height: 12px;
    background: #0a1828;
    border: 1px solid #1e3a5a;
    border-radius: 6px;
    overflow: hidden;
    position: relative;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.5);
}
.astrorap_balance_fill {
    height: 100%;
    background: linear-gradient(90deg, #4a9eff 0%, #4aff88 100%);
    box-shadow: 0 0 10px rgba(74,255,136,0.4);
    transition: width 0.6s ease;
}
.astrorap_balance_marker {
    position: absolute;
    right: 3px;
    top: 50%;
    transform: translateY(-50%);
    width: 6px;
    height: 6px;
    background: #fff;
    border-radius: 50%;
    box-shadow: 0 0 6px rgba(255,255,255,0.9);
}

/* Info de daños bajo la barra */
.astrorap_round_info {
    text-align: center;
    font-size: 9.5px;
    color: #7a8aa0;
    margin-bottom: 6px;
    line-height: 1.6;
}
.astrorap_round_info b { color: #4a9eff; }
.astrorap_round_info .def { color: #ff6b7a; }

/* ═══════════ RESULTADO FINAL (MEJORADO) ═══════════ */
.astrorap_result {
    text-align: center;
    font-size: 24px;
    font-weight: bold;
    padding: 22px 12px;
    margin: 35px auto 20px;
    max-width: 680px;
    letter-spacing: 2px;
    line-height: 1.4;
    text-transform: uppercase;
    border-radius: 10px;
    border: 1px solid #1e3a5a;
    background: radial-gradient(ellipse at center, rgba(74,158,255,0.1) 0%, rgba(10,25,45,0.85) 100%);
    box-shadow: 0 0 25px rgba(0,0,0,0.6), inset 0 0 15px rgba(74,158,255,0.1);
}
.astrorap_result.a, .astrorap_result.r {
    color: #4aff88;
    text-shadow: 0 0 18px rgba(74,255,136,0.8), 0 0 35px rgba(74,255,136,0.4);
    border-color: rgba(74,255,136,0.3);
}
.astrorap_result.draw {
    color: #ffaa33;
    text-shadow: 0 0 18px rgba(255,170,51,0.8), 0 0 35px rgba(255,170,51,0.4);
    border-color: rgba(255,170,51,0.3);
}

/* Barra final (verde al 100%) */
.astrorap_balance.final .astrorap_balance_fill {
    width: 100% !important;
    background: linear-gradient(90deg, #4aff88 0%, #4aff88 100%);
}

/* ═══════════ NUEVO PANEL DE ESTADÍSTICAS (GRID) ═══════════ */
.astrorap_stats_grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    max-width: 820px;
    margin: 20px auto;
}

.astrorap_stat_card {
    background: linear-gradient(180deg, rgba(15,30,50,0.9), rgba(8,20,35,0.95));
    border: 1px solid #1e3a5a;
    border-radius: 8px;
    padding: 16px 12px;
    text-align: center;
    position: relative;
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(0,0,0,0.6);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.astrorap_stat_card:hover {
    transform: translateY(-3px);
    border-color: #4a9eff;
}
.astrorap_stat_card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0; height: 3px;
}
.astrorap_stat_card.card-attacker::before { background: #ff6b7a; box-shadow: 0 0 10px #ff6b7a; }
.astrorap_stat_card.card-defender::before { background: #4a9eff; box-shadow: 0 0 10px #4a9eff; }
.astrorap_stat_card.card-debris::before   { background: #ffaa33; box-shadow: 0 0 10px #ffaa33; }
.astrorap_stat_card.card-loot::before     { background: #4aff88; box-shadow: 0 0 10px #4aff88; }

/* Forzamos a que la tarjeta de Saqueo se vaya a la columna del medio */
.astrorap_stat_card.card-loot {
    grid-column: 2;
}

.astrorap_stat_icon {
    font-size: 20px;
    margin-bottom: 6px;
}
.astrorap_stat_title {
    color: #7a8aa0;
    font-size: 9px;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.astrorap_stat_value {
    color: #fff;
    font-size: 15px;
    font-weight: bold;
    line-height: 1.5;
}
.astrorap_stat_value .m { color: #4a9eff; }
.astrorap_stat_value .c { color: #4aff88; }
.astrorap_stat_value .d { color: #a078ff; }
.astrorap_stat_value .n { color: #ffb347; }
.astrorap_stat_value .g { color: #7dd3fc; }
.astrorap_stat_value .red { color: #ff6b7a; }

/* ═══════════ CAJA DE LUNA (MÍSTICA) ═══════════ */
.astrorap_moon_box {
    max-width: 720px;
    margin: 20px auto;
    padding: 16px 20px;
    background: linear-gradient(135deg, rgba(20,10,35,0.8), rgba(10,5,20,0.9));
    border: 1px solid #4a2a6a;
    border-radius: 10px;
    text-align: center;
    color: #c8b0e8;
    font-size: 11px;
    line-height: 1.8;
    box-shadow: 0 0 20px rgba(74,42,106,0.3), inset 0 0 15px rgba(74,42,106,0.1);
    position: relative;
}
.astrorap_moon_box::before {
    content: "";
    position: absolute;
    top: -12px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 24px;
    filter: drop-shadow(0 0 8px rgba(160,120,255,0.8));
}
.astrorap_moon_box b {
    color: #d0b0ff;
    font-size: 13px;
    text-shadow: 0 0 10px rgba(160,120,255,0.6);
}

/* ═══════════ RESPONSIVE ═══════════ */
@media (max-width: 720px) {
    .astrorap_wrap { font-size: 10.5px; padding: 12px 8px 30px; }
    .astrorap_round { grid-template-columns: 1fr; gap: 8px; }
    .astrorap_ships { grid-template-columns: 1fr; }
    .astrorap_ship { grid-template-columns: 38px 1fr auto; padding: 4px 6px; }
    .astrorap_ship_img { width: 38px; height: 30px; }
    .astrorap_vs_name { font-size: 14px; }
    .astrorap_result { font-size: 17px; padding: 15px 10px; }
    .astrorap_round_label::before,
    .astrorap_round_label::after { width: 20%; }
    .astrorap_stats_grid { grid-template-columns: 1fr; gap: 10px; }
    .astrorap_moon_box::before { display: none; } /* Ocultar luna en móviles pequeños para no romper */
    
    /* En móviles, quitamos la regla para que el saqueo se ponga uno debajo del otro */
    .astrorap_stat_card.card-loot { grid-column: auto; }
}
</style>

<div class="astrorap_wrap">

    {* ═══════════ CABECERA VS (modo topkb) ═══════════ *}
    {if isset($Info)}
        <div class="astrorap_vs">
            <div class="astrorap_vs_name attacker {if $Raport.result == 'a'}winner{elseif $Raport.result == 'r'}loser{/if}">{$Info.0}</div>
            <div class="astrorap_vs_label">VS</div>
            <div class="astrorap_vs_name defender {if $Raport.result == 'r'}winner{elseif $Raport.result == 'a'}loser{/if}">{$Info.1}</div>
        </div>
    {/if}

    {* ═══════════ TÍTULO Y FECHA ═══════════ *}
    <div class="astrorap_date">
        {if $Raport.mode == 1}{$LNG.sys_destruc_title}{else}{$LNG.sys_attack_title}{/if}<br>
        <b>{$Raport.time}</b>
    </div>

    {* ═══════════ CLIMA DE LA BATALLA (NUEVO) ═══════════ *}
    {if isset($climaInfo) && $climaInfo}
    <div style="margin: 10px auto 20px; padding: 12px; background: linear-gradient(135deg, rgba(15,30,50,0.9), rgba(8,20,35,0.95)); border: 1px solid #4a9eff; border-radius: 8px; max-width: 680px; text-align: center; box-shadow: 0 4px 15px rgba(0,0,0,0.5);">
        <b style="color: #4a9eff; font-size: 14px; letter-spacing: 1px;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 15a4.5 4.5 0 0 0 0-9 6 6 0 0 0-11.4 1.7A4 4 0 0 0 5.5 15z"/><path d="M8 19l-1 2.5M12 19l-1 2.5M16 19l-1 2.5"/></svg> CLIMA DURANTE LA BATALLA</b><br>
        <span style="font-size: 16px; font-weight: bold; color: #fff; display: block; margin: 6px 0;">
            {if $climaInfo.clave == 'despejado'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg> Cielo Despejado
            {elseif $climaInfo.clave == 'brisa_solar'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="3"/><path d="M8 2.5v1.5M2.5 8H4M4.2 4.2 3.2 3.2M11.8 4.2l1-1"/><path d="M13.5 20a4 4 0 0 1 0-8 5 5 0 0 1 9.4 1.5A3.5 3.5 0 0 1 21.5 20z"/></svg> Brisa Solar
            {elseif $climaInfo.clave == 'viento_estelar'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 4 13c0-5 4-9 10-10 3 6 2 12-3 17z"/><path d="M4 21c3-5 7-9 12-12"/></svg> Viento Estelar Suave
            {elseif $climaInfo.clave == 'cristalino'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8L21.5 17.5l-1.8.7L19 20l-.7-1.8L16.5 17.5l1.8-.7z"/></svg> Cielo Cristalino
            {elseif $climaInfo.clave == 'niebla'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18M6 12h13M4 16h15M8 20h9"/></svg> Niebla Densísima
            {elseif $climaInfo.clave == 'tormenta_solar'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Tormenta Solar
            {elseif $climaInfo.clave == 'meteoros'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="15.5" cy="15.5" r="4.5"/><path d="M12 12 3 3"/><path d="M10 15H6M12.5 18.5 10 21M15 11V7M18 9l3-3"/></svg> Lluvia de Meteoros
            {elseif $climaInfo.clave == 'nebulosa'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Nebulosa Mineral
            {elseif $climaInfo.clave == 'plasma'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg> Nube de Plasma
            {elseif $climaInfo.clave == 'eclipse'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 3v18"/></svg> Eclipse Solar
            {elseif $climaInfo.clave == 'campo_mag'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 12a3 3 0 1 1 3 3 6 6 0 1 1-6-6 9 9 0 0 1 9 9"/></svg> Campo Magnético
            {elseif $climaInfo.clave == 'aurora'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Aurora Cósmica
            {elseif $climaInfo.clave == 'agujero'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="13" rx="8" ry="4"/><path d="M4 13c0 2.6 3.6 4.5 8 4.5s8-1.9 8-4.5"/></svg> Agujero de Gusano
            {elseif $climaInfo.clave == 'singularidad'}<svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#111827"/></svg> Singularidad
            {/if}
        </span>
        <i style="font-size: 11px; color: #9ca3af;">"{$climaInfo.descripcion}"</i><br>
        
        <div style="margin-top: 8px; font-size: 11px; color: #cbd5e1; background: rgba(0,0,0,0.3); padding: 6px; border-radius: 4px;">
            <b>Ataque:</b> {if $climaInfo.factor_ataque > 1}+{/if}{math equation="round((x-1)*100)" x=$climaInfo.factor_ataque format="%d"}% | 
            <b>Defensa:</b> {if $climaInfo.factor_defensa > 1}+{/if}{math equation="round((x-1)*100)" x=$climaInfo.factor_defensa format="%d"}% | 
            <b>Bajas:</b> {if $climaInfo.factor_bajas > 1}+{/if}{math equation="round((x-1)*100)" x=$climaInfo.factor_bajas format="%d"}% | 
            <b>Botín:</b> {if $climaInfo.factor_botin > 1}+{/if}{math equation="round((x-1)*100)" x=$climaInfo.factor_botin format="%d"}%
        </div>

        {* v1.2 — BUFF CLIMÁTICO APLICADO *}
        {if isset($buffInfo) && $buffInfo}
        <div style="margin-top: 8px; padding: 8px; background: rgba(74,255,136,0.1); border: 1px solid rgba(74,255,136,0.3); border-radius: 4px; font-size: 12px; color: #4aff88; text-align: center; box-shadow: inset 0 0 10px rgba(74,255,136,0.05);">
            <b><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> BUFF APLICADO:</b> 
            {if $buffInfo.clave == 'estabilizador_menor'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="3"/><path d="M8 2.5v1.5M2.5 8H4M4.2 4.2 3.2 3.2M11.8 4.2l1-1"/><path d="M13.5 20a4 4 0 0 1 0-8 5 5 0 0 1 9.4 1.5A3.5 3.5 0 0 1 21.5 20z"/></svg> Estabilizador Menor (-50% penalización)
            {elseif $buffInfo.clave == 'estabilizador_mayor'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Estabilizador Mayor (Neutraliza penalización)
            {elseif $buffInfo.clave == 'dominio'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Dominio Climático (Invierte penalización a bonus)
            {else}{$buffInfo.nombre}{/if}
        </div>
        {/if}
        {* FIN BUFF *}

    </div>
    {/if}
    {* ═══════════ FIN CLIMA ═══════════ *}

    {* ═══════════ RONDAS ═══════════ *}
    {foreach $Raport.rounds as $Round => $RoundInfo}

        <div class="astrorap_round_label">
            <span>Ronda</span>
            {$Round}
        </div>

        <div class="astrorap_round">

            {* ─── LADO ATACANTE ─── *}
            <div class="astrorap_side">
                {foreach $RoundInfo.attacker as $Player}
                    {$PlayerInfo = $Raport.players[$Player.userID]}
                    <div class="astrorap_card attacker {if empty($Player.ships)}defeated{/if}">
                        <div class="astrorap_card_head" onclick="astrorapToggle(this)">
                            <span class="astrorap_card_name">
                                {$LNG.sys_attack_attacker_pos} {$PlayerInfo.name}
                                {if isset($Info)}
                                    ([XX:XX:XX])
                                {else}
                                    ([{$PlayerInfo.koords[0]}:{$PlayerInfo.koords[1]}:{$PlayerInfo.koords[2]}]{if isset($PlayerInfo.koords[3])} ({$LNG["type_planet_short_{$PlayerInfo.koords[3]}"]}){/if})
                                {/if}
                            </span>
                            <span class="astrorap_toggle">+</span>
                        </div>

                        <div class="astrorap_card_bonus">
                            {$LNG.sys_ship_weapon} +{$PlayerInfo.tech[0]}% &middot;
                            {$LNG.sys_ship_shield} +{$PlayerInfo.tech[1]}% &middot;
                            {$LNG.sys_ship_armour} +{$PlayerInfo.tech[2]}%
                        </div>

                        <div class="astrorap_summary">
                            {if !empty($Player.ships)}
                                {assign var="totalShips" value=0}
                                {foreach $Player.ships as $ShipID => $ShipData}
                                    {assign var="totalShips" value=$totalShips + $ShipData[0]}
                                {/foreach}
                                <b>{$totalShips|number}</b> {$LNG.sys_units}
                            {else}
                                <span class="red">{$LNG.sys_destroyed}</span>
                            {/if}
                        </div>

                        {if !empty($Player.ships)}
                            <div class="astrorap_ships" style="display:none">
                                {foreach $Player.ships as $ShipID => $ShipData}
                                    <div class="astrorap_ship">
                                        <img class="astrorap_ship_img"
                                             src="./styles/theme/gow/gebaeude/{$ShipID}.gif"
                                             alt=""
                                             onerror="this.style.display='none'">
                                        <div class="astrorap_ship_info">
                                            <div class="astrorap_ship_name">{$LNG.shortNames.{$ShipID}}</div>
                                            <div class="astrorap_ship_count">{$ShipData[0]|number}</div>
                                        </div>
                                        <div class="astrorap_ship_stats">
                                            <b>{$ShipData[1]|number}</b><br>
                                            <b>{$ShipData[2]|number}</b><br>
                                            <b>{$ShipData[3]|number}</b>
                                        </div>
                                    </div>
                                {/foreach}
                            </div>
                        {else}
                            <div class="astrorap_empty" style="display:none">{$LNG.sys_destroyed}</div>
                        {/if}
                    </div>
                {/foreach}
            </div>

            {* ─── LADO DEFENSOR ─── *}
            <div class="astrorap_side">
                {foreach $RoundInfo.defender as $Player}
                    {$PlayerInfo = $Raport.players[$Player.userID]}
                    <div class="astrorap_card defender {if empty($Player.ships)}defeated{/if}">
                        <div class="astrorap_card_head" onclick="astrorapToggle(this)">
                            <span class="astrorap_card_name">
                                {$LNG.sys_attack_defender_pos} {$PlayerInfo.name}
                                {if isset($Info)}
                                    ([XX:XX:XX])
                                {else}
                                    ([{$PlayerInfo.koords[0]}:{$PlayerInfo.koords[1]}:{$PlayerInfo.koords[2]}]{if isset($PlayerInfo.koords[3])} ({$LNG["type_planet_short_{$PlayerInfo.koords[3]}"]}){/if})
                                {/if}
                            </span>
                            <span class="astrorap_toggle">+</span>
                        </div>

                        <div class="astrorap_card_bonus">
                            {$LNG.sys_ship_weapon} +{$PlayerInfo.tech[0]}% &middot;
                            {$LNG.sys_ship_shield} +{$PlayerInfo.tech[1]}% &middot;
                            {$LNG.sys_ship_armour} +{$PlayerInfo.tech[2]}%
                        </div>

                        <div class="astrorap_summary">
                            {if !empty($Player.ships)}
                                {assign var="totalShips" value=0}
                                {foreach $Player.ships as $ShipID => $ShipData}
                                    {assign var="totalShips" value=$totalShips + $ShipData[0]}
                                {/foreach}
                                <b>{$totalShips|number}</b> {$LNG.sys_units}
                            {else}
                                <span class="red">{$LNG.sys_destroyed}</span>
                            {/if}
                        </div>

                        {if !empty($Player.ships)}
                            <div class="astrorap_ships" style="display:none">
                                {foreach $Player.ships as $ShipID => $ShipData}
                                    <div class="astrorap_ship">
                                        <img class="astrorap_ship_img"
                                             src="./styles/theme/gow/gebaeude/{$ShipID}.gif"
                                             alt=""
                                             onerror="this.style.display='none'">
                                        <div class="astrorap_ship_info">
                                            <div class="astrorap_ship_name">{$LNG.shortNames.{$ShipID}}</div>
                                            <div class="astrorap_ship_count">{$ShipData[0]|number}</div>
                                        </div>
                                        <div class="astrorap_ship_stats">
                                            <b>{$ShipData[1]|number}</b><br>
                                            <b>{$ShipData[2]|number}</b><br>
                                            <b>{$ShipData[3]|number}</b>
                                        </div>
                                    </div>
                                {/foreach}
                            </div>
                        {else}
                            <div class="astrorap_empty" style="display:none">{$LNG.sys_destroyed}</div>
                        {/if}
                    </div>
                {/foreach}
            </div>

        </div>

        {* ─── BARRA DE BALANCE DE LA RONDA ─── *}
        {if !$RoundInfo@last && isset($RoundInfo.info)}
            {assign var="att_dmg" value=$RoundInfo.info[3]}
            {assign var="def_dmg" value=$RoundInfo.info[1]}
            {assign var="total_dmg" value=$att_dmg + $def_dmg}
            {if $total_dmg > 0}
                {math equation="(a/(a+b))*100" a=$att_dmg b=$def_dmg assign=balance}
            {else}
                {assign var="balance" value=50}
            {/if}
            <div class="astrorap_balance">
                <div class="astrorap_balance_fill" style="width: {$balance|round}%"></div>
                <div class="astrorap_balance_marker"></div>
            </div>
            <div class="astrorap_round_info">
                {$LNG.fleet_attack_1} <b>{$RoundInfo.info[0]|number}</b> {$LNG.fleet_attack_2} <b>{$RoundInfo.info[3]|number}</b> {$LNG.damage} &middot;
                {$LNG.fleet_defs_1} <span class="def">{$RoundInfo.info[2]|number}</span> {$LNG.fleet_defs_2} <span class="def">{$RoundInfo.info[1]|number}</span> {$LNG.damage}
            </div>
        {/if}

    {/foreach}

    {* ═══════════ RESULTADO FINAL (NUEVO DISEÑO) ═══════════ *}
    <div class="astrorap_result {if $Raport.result == 'a'}a{elseif $Raport.result == 'r'}r{else}draw{/if}">
        {if $Raport.result == "a"}{$LNG.sys_attacker_won}
        {elseif $Raport.result == "r"}{$LNG.sys_defender_won}
        {else}{$LNG.sys_both_won}{/if}
    </div>

    <div class="astrorap_balance final">
        <div class="astrorap_balance_fill" style="width: 100%"></div>
        <div class="astrorap_balance_marker"></div>
    </div>

    {* ═══════════ NUEVO PANEL DE ESTADÍSTICAS (GRID) ═══════════ *}
    <div class="astrorap_stats_grid">
        
        {* 1. Tarjeta: Pérdidas Atacante *}
        <div class="astrorap_stat_card card-attacker">
            <div class="astrorap_stat_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg></div>
            <div class="astrorap_stat_title">{$LNG.sys_attacker_lostunits}</div>
            <div class="astrorap_stat_value red">
                <b>{$Raport['units'][0]|number}</b> {$LNG.sys_units}
            </div>
        </div>

        {* 2. Tarjeta: Pérdidas Defensor *}
        <div class="astrorap_stat_card card-defender">
            <div class="astrorap_stat_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg></div>
            <div class="astrorap_stat_title">{$LNG.sys_defender_lostunits}</div>
            <div class="astrorap_stat_value red">
                <b>{$Raport['units'][1]|number}</b> {$LNG.sys_units}
            </div>
        </div>

        {* 3. Tarjeta: Escombros (Movida a la primera fila) *}
        <div class="astrorap_stat_card card-debris">
            <div class="astrorap_stat_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M19.1 4.9l-2.8 2.8M7.7 16.3l-2.8 2.8"/><circle cx="12" cy="12" r="3"/></svg></div>
            <div class="astrorap_stat_title">{$LNG.debree_field_1}</div>
            <div class="astrorap_stat_value">
                {if !empty($Raport.debris)}
                    {foreach $Raport.debris as $elementID => $amount}
                        <span class="{if $elementID == 901}m{elseif $elementID == 902}c{elseif $elementID == 903}d{elseif $elementID == 932}n{elseif $elementID == 933}g{/if}">
                            {$amount|number}
                        </span>
                        <span style="font-size:10px; color:#7a8aa0;">{$LNG.tech.$elementID}</span>
                        {if !$amount@last}<br>{/if}
                    {/foreach}
                {else}
                    <span style="color:#4a5568;">-</span>
                {/if}
            </div>
        </div>

        {* 4. Tarjeta: Saqueo (Botín) - Forzada al centro de la segunda fila *}
        <div class="astrorap_stat_card card-loot">
            <div class="astrorap_stat_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg></div>
            <div class="astrorap_stat_title">{$LNG.sys_loot_title}</div>
            <div class="astrorap_stat_value">
                {if !empty($Raport.loot)}
                    {foreach $Raport.loot as $elementID => $amount}
                        <span class="{if $elementID == 901}m{elseif $elementID == 902}c{elseif $elementID == 903}d{elseif $elementID == 932}n{elseif $elementID == 933}g{/if}">
                            {$amount|number}
                        </span>
                        <span style="font-size:10px; color:#7a8aa0;">{$LNG.tech.$elementID}</span>
                        {if !$amount@last}<br>{/if}
                    {/foreach}
                {elseif !empty($Raport.steal)}
                    {* Algunos motores usan steal en vez de loot *}
                    {foreach $Raport.steal as $elementID => $amount}
                        <span class="{if $elementID == 901}m{elseif $elementID == 902}c{elseif $elementID == 903}d{elseif $elementID == 932}n{elseif $elementID == 933}g{/if}">
                            {$amount|number}
                        </span>
                        <span style="font-size:10px; color:#7a8aa0;">{$LNG.tech.$elementID}</span>
                        {if !$amount@last}<br>{/if}
                    {/foreach}
                {else}
                    <span style="color:#4a5568;">-</span>
                {/if}
            </div>
        </div>

    </div>

    {* ═══════════ INFO DE LUNA (NUEVO DISEÑO MÍSTICO) ═══════════ *}
    {if $Raport.mode == 1}
        <div class="astrorap_moon_box">
            {if $Raport.moon.moonDestroySuccess == -1}
                {$LNG.sys_destruc_stop}
            {else}
                {sprintf($LNG.sys_destruc_lune, "{$Raport.moon.moonDestroyChance}")}<br>
                {$LNG.sys_destruc_mess1}
                {if $Raport.moon.moonDestroySuccess == 1}
                    &mdash; {$LNG.sys_destruc_reussi}
                {elseif $Raport.moon.moonDestroySuccess == 0}
                    &mdash; {$LNG.sys_destruc_null}
                {/if}
                <br>
                {sprintf($LNG.sys_destruc_rip, "{$Raport.moon.fleetDestroyChance}")}
                {if $Raport.moon.fleetDestroySuccess == 1}
                    <br>{$LNG.sys_destruc_echec}
                {/if}
            {/if}
        </div>
    {else}
        {if isset($Raport.moon.moonChance)}
            <div class="astrorap_moon_box">
                {$LNG.sys_moonproba} <b>{$Raport.moon.moonChance} %</b>
                {if !empty($Raport.moon.moonName)}
                    <br>
                    {if isset($Info)}
                        {sprintf($LNG.sys_moonbuilt, "{$Raport.moon.moonName}", "XX", "XX", "XX")}
                    {else}
                        {sprintf($LNG.sys_moonbuilt, "{$Raport.moon.moonName}", "{$Raport.koords[0]}", "{$Raport.koords[1]}", "{$Raport.koords[2]}")}
                    {/if}
                {/if}
            </div>
        {/if}
    {/if}

    {* ═══════════ INFO ADICIONAL ═══════════ *}
    {if !empty($Raport.additionalInfo)}
        <div class="astrorap_info_box" style="max-width:720px; margin:12px auto; padding:12px 16px; background:rgba(10,25,45,0.65); border:1px solid #1e3a5a; border-radius:8px; text-align:center; color:#7a8aa0; font-size:10.5px; line-height:1.9;">
            {$Raport.additionalInfo}
        </div>
    {/if}

    {* ═══════════ v7.33 — BOTÓN DE REVANCHA (solo participantes) ═══════════ *}
    {if isset($revancha) && !empty($revancha.url)}
        <div style="max-width:720px; margin:14px auto; text-align:center;">
            <a href="{$revancha.url}" class="astrorap_revancha_btn" style="display:inline-block; padding:10px 26px; border-radius:10px; font-weight:700; text-decoration:none; color:#fff; background:linear-gradient(135deg,#e63946,#9d0208); box-shadow:0 2px 10px rgba(230,57,70,.45); border:1px solid rgba(255,255,255,.25);">
                {$revancha.texto}
            </a>
        </div>
    {/if}

</div>

<script>
/* ═══════════ ACORDEÓN DE TARJETAS ═══════════ */
function astrorapToggle(head) {
    var card = head.parentNode;
    var target = card.querySelector('.astrorap_ships, .astrorap_empty');
    var summary = card.querySelector('.astrorap_summary');
    var toggle = head.querySelector('.astrorap_toggle');
    if (!target) return;
    if (target.style.display === 'none') {
        target.style.display = '';
        if (summary) summary.style.display = 'none';
        toggle.textContent = '\u2212';
    } else {
        target.style.display = 'none';
        if (summary) summary.style.display = '';
        toggle.textContent = '+';
    }
}
</script>

{/block}