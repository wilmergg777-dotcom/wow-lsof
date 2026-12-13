{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.war.default.tpl === *}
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


{* ============================================ *}
{*  GUERRA WAR — Página del jugador           *}
{* ============================================ *}

<style>
.astrowar_wrap {
    max-width: 950px;
    margin: 0 auto;
    padding: 8px 0;
    text-align: center;
}
.astrowar_panel {
    display: inline-block;
    text-align: left;
    padding: 12px 16px;
    background: linear-gradient(180deg, #0f1624, #1a2332);
    border: 1px solid rgba(0, 224, 255, 0.15);
    border-radius: 8px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4);
    color: #c8d6e5;
    font-size: 11.5px;
    min-width: 750px;
    max-width: 920px;
}
.astrowar_title {
    font-size: 14px;
    font-weight: 700;
    text-transform: uppercase;
    color: #00ccff;
    text-align: center;
    padding-bottom: 8px;
    margin-bottom: 10px;
    border-bottom: 1px solid rgba(0, 224, 255, 0.25);
    letter-spacing: 0.5px;
    text-shadow: 0 0 8px rgba(0, 204, 255, 0.5);
}
.astrowar_section {
    font-weight: 700;
    color: #00ccff;
    text-transform: uppercase;
    font-size: 11px;
    border-bottom: 1px solid rgba(0, 224, 255, 0.2);
    padding-bottom: 4px;
    margin: 14px 0 8px;
    letter-spacing: 0.4px;
}
.astrowar_row {
    padding: 3px 0;
    font-size: 11.5px;
}
.astrowar_row b { color: #00e0ff; }

/* ============ TABS ============ */
.astrowar_tabs {
    display: flex;
    gap: 4px;
    padding: 6px 0;
    margin-bottom: 6px;
    justify-content: center;
    flex-wrap: wrap;
}
.astrowar_tab {
    display: inline-block;
    padding: 6px 14px;
    font-size: 11px;
    font-weight: 700;
    color: #c8d6e5;
    background: linear-gradient(180deg, #1a2332, #0f1624);
    border: 1px solid rgba(0, 224, 255, 0.2);
    border-radius: 6px;
    text-decoration: none;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    transition: 0.2s ease;
}
.astrowar_tab:hover {
    color: #00e0ff;
    border-color: rgba(0, 224, 255, 0.5);
    box-shadow: 0 0 10px rgba(0, 224, 255, 0.3);
}
.astrowar_tab-active {
    background: linear-gradient(180deg, #7700cc, #aa44ff);
    color: #fff;
    border-color: #aa44ff;
    box-shadow: 0 0 14px rgba(170, 68, 255, 0.45);
}
.astrowar_tab-declare {
    background: linear-gradient(180deg, #3a0010, #5a0015);
    border-color: rgba(255, 68, 68, 0.4);
    color: #ff8888;
}
.astrowar_tab-declare:hover {
    color: #ffcccc;
    border-color: #ff4444;
    box-shadow: 0 0 10px rgba(255, 68, 68, 0.4);
}
.astrowar_tab-declare.astrowar_tab-active {
    background: linear-gradient(180deg, #aa0000, #ff2222);
    color: #fff;
    border-color: #ff4444;
    box-shadow: 0 0 14px rgba(255, 68, 68, 0.6);
}

/* ============ BADGES ============ */
.astrowar_badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.3px;
}
.astrowar_badge-activa  { background: #00aa55; color: #fff; }
.astrowar_badge-pausada { background: #ddaa00; color: #221800; }
.astrowar_badge-cerrada { background: #aa3355; color: #fff; }
.astrowar_badge-warn    { background: #dd8800; color: #fff; }
.astrowar_badge-info    { background: #0066cc; color: #fff; }

/* ============ CLIMA ============ */
.astrowar_clima {
    padding: 10px 14px;
    margin: 8px 0;
    background: linear-gradient(180deg, #2a1a3a, #1a0f24);
    border-left: 3px solid #aa44ff;
    border-radius: 6px;
    color: #d0c8e5;
    font-size: 11.5px;
    box-shadow: 0 0 12px rgba(170, 68, 255, 0.15);
}
.astrowar_clima b { color: #c088ff; }

/* ============ BATALLA ACTIVA ============ */
.astrowar_battle {
    padding: 10px 14px;
    margin: 8px 0;
    background: linear-gradient(180deg, #2a0f1a, #1a0a10);
    border-left: 3px solid #ff4488;
    border-radius: 6px;
    color: #e5c8d0;
    font-size: 11.5px;
    box-shadow: 0 0 12px rgba(255, 68, 136, 0.15);
}
.astrowar_battle b { color: #ff88aa; }

/* ============ SIN ALIANZA ============ */
.astrowar_noally {
    padding: 20px;
    text-align: center;
    background: linear-gradient(180deg, #2a1a0a, #1a0f05);
    border: 1px solid rgba(255, 170, 51, 0.3);
    border-radius: 8px;
    color: #ffcc88;
    font-size: 12px;
    margin: 10px 0;
}

/* ============ PUNTOS ============ */
.astrowar_stats {
    display: flex;
    gap: 10px;
    margin: 8px 0;
    flex-wrap: wrap;
}
.astrowar_stat {
    flex: 1;
    min-width: 140px;
    padding: 8px 12px;
    background: linear-gradient(180deg, #1a2332, #0f1624);
    border: 1px solid rgba(0, 224, 255, 0.15);
    border-radius: 6px;
    text-align: center;
}
.astrowar_stat-label {
    font-size: 10px;
    color: #8899aa;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 4px;
}
.astrowar_stat-value {
    font-size: 16px;
    font-weight: 700;
    color: #ffaa33;
}
.astrowar_stat-value-small {
    font-size: 12px;
    font-weight: 700;
    color: #00e0ff;
}

/* ============ TABLA RANKING ============ */
.astrowar_table {
    width: 100%;
    border-collapse: collapse;
    font-size: 11px;
    margin-top: 4px;
}
.astrowar_table th {
    background: linear-gradient(180deg, #004488, #0077cc);
    color: #fff;
    padding: 6px;
    text-align: left;
    border-bottom: 1px solid #00ccff;
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
}
.astrowar_table td {
    padding: 5px 6px;
    border-bottom: 1px solid rgba(0, 224, 255, 0.08);
    color: #c8d6e5;
}
.astrowar_table tr:hover td {
    background: rgba(0, 224, 255, 0.05);
}
.astrowar_table .rank-1 { color: #ffdd44; font-weight: 700; }
.astrowar_table .rank-2 { color: #ccddff; font-weight: 700; }
.astrowar_table .rank-3 { color: #dd9955; font-weight: 700; }

/* ============ AVISOS ============ */
.astrowar_warn {
    padding: 8px 12px;
    margin: 8px 0;
    background: linear-gradient(180deg, #3a2500, #1a1000);
    border-left: 3px solid #ffaa33;
    border-radius: 6px;
    color: #ffcc88;
    font-size: 11px;
}
.astrowar_ok {
    padding: 8px 12px;
    margin: 8px 0;
    background: linear-gradient(180deg, #003a25, #005538);
    border-left: 3px solid #00ff88;
    border-radius: 6px;
    color: #aaffcc;
    font-size: 11px;
}
.astrowar_empty {
    padding: 15px;
    color: #8899aa;
    font-style: italic;
    font-size: 11px;
    text-align: center;
}
.astrowar_soon {
    padding: 20px;
    text-align: center;
    background: rgba(0, 0, 0, 0.15);
    border: 1px dashed rgba(0, 224, 255, 0.25);
    border-radius: 8px;
    color: #8899aa;
    font-size: 12px;
    font-style: italic;
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<style>
/* ==== WAR 3D: capa visual 3D sobre la pagina del jugador + ajustes moviles ==== */
.astrowar_wrap { position: relative; max-width: 980px; }
.astrowar_wrap::before {
    content: '';
    position: absolute;
    inset: -8px -10px;
    z-index: 0;
    border-radius: 22px;
    background:
        radial-gradient(900px 420px at 50% -10%, rgba(34,84,140,.30), transparent 70%),
        radial-gradient(700px 400px at 100% 110%, rgba(110,50,180,.22), transparent 70%),
        linear-gradient(180deg, #050a14, #081226 55%, #050a14);
}
/* v7.55: en <=1024px el marco decorativo no debe sobresalir del wrap
   (inset -10px desbordaba 10px la pagina con la sidebar activa) */
@media (max-width: 1024px) {
    .astrowar_wrap::before { inset: 0; }
}
.astrowar_panel {
    position: relative;
    z-index: 1;
    background: linear-gradient(180deg, rgba(18,34,60,.86), rgba(10,20,40,.9)) !important;
    border: 1px solid rgba(94,180,255,.32) !important;
    border-radius: 16px !important;
    box-shadow: 0 10px 30px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.08) !important;
}
.astrowar_title { text-shadow: 0 0 14px rgba(80,170,255,.75); }
.astrowar_tab-active {
    background: linear-gradient(180deg, rgba(110,60,220,.75), rgba(60,30,130,.85)) !important;
    box-shadow: 0 0 16px rgba(140,80,255,.5) !important;
}
.astrowar_stat {
    background: linear-gradient(180deg, rgba(22,40,70,.8), rgba(12,22,42,.9)) !important;
    border-color: rgba(94,180,255,.28) !important;
    border-radius: 10px;
}
.w3d-arena-inline { margin: 10px auto; max-width: 640px; }
.w3d-emb-pick { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; }
.w3d-emb-pick button {
    background: none; border: 2px solid transparent; border-radius: 10px;
    cursor: pointer; padding: 2px;
}
.w3d-emb-pick button.sel { border-color: #00e0ff; box-shadow: 0 0 10px rgba(0,224,255,.5); }
.w3d-emb-pick img { width: 52px; height: auto; display: block; filter: drop-shadow(0 4px 6px rgba(0,0,0,.6)); }

/* Movil: el panel nunca debe desbordar la pantalla */
@media (max-width: 768px) {
    .astrowar_panel { min-width: 0 !important; width: 100% !important; }
    .astrowar_wrap { padding: 4px 0; }
    .astrowar_stats { gap: 6px; }
    .astrowar_stat { min-width: 44%; }
    .w3d-emb-pick img { width: 36px !important; }
}
@media (max-width: 480px) {
    .astrowar_stat { min-width: 100%; }
}
</style>

<div class="astrowar_wrap">
<div class="astrowar_panel">

    <div class="astrowar_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> GUERRA WAR</div>

    {* ============================================ *}
    {* TABS                                          *}
    {* ============================================ *}
    <div class="astrowar_tabs">
        <a href="game.php?page=war&tab=temporada"
           class="astrowar_tab {if $war_tab == 'temporada'}astrowar_tab-active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 3h6l1 7 2 2v2H6v-2l2-2z"/></svg> Temporada</a>

        {if $war_is_admin && $war_activa && $war_can_declare.ok}
        <a href="game.php?page=war&tab=declarar"
           class="astrowar_tab astrowar_tab-declare {if $war_tab == 'declarar'}astrowar_tab-active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Declarar</a>
        {/if}

        <a href="game.php?page=war&tab=enviar"
           class="astrowar_tab {if $war_tab == 'enviar'}astrowar_tab-active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Enviar</a>
        <a href="game.php?page=war&tab=ranking"
           class="astrowar_tab {if $war_tab == 'ranking'}astrowar_tab-active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> Ranking</a>
        <a href="game.php?page=war&tab=historial"
           class="astrowar_tab {if $war_tab == 'historial'}astrowar_tab-active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8M16 17H8M10 9H8"/></svg> Historial</a>
        {if $war_canje}
        <a href="game.php?page=war&tab=canje"
           class="astrowar_tab {if $war_tab == 'canje'}astrowar_tab-active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Canjear</a>
        {/if}
    </div>

    {* ============================================ *}
    {* MENSAJE SIN ALIANZA                           *}
    {* ============================================ *}
    {if $war_no_ally}
        <div class="astrowar_noally">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> <b>No perteneces a ninguna alianza</b><br><br>
            Para participar en las Guerras WAR necesitas formar parte de una alianza con al menos 3 miembros.<br><br>
            <a href="game.php?page=alliance" style="color:#00e0ff;"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> Ir a la sección de Alianzas</a>
        </div>
    {else}

        {* ============================================ *}
        {* TAB: TEMPORADA                                *}
        {* ============================================ *}
        {if $war_tab == 'temporada'}

            {* --- Estado de la temporada --- *}
            <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 3h6l1 7 2 2v2H6v-2l2-2z"/></svg> Estado de la Temporada</div>

            <div class="astrowar_row">
                Estado:
                {if $war_season.estado == 'activa' && !$war_season.pausada}
                    <span class="astrowar_badge astrowar_badge-activa"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> ACTIVA</span>
                {elseif $war_season.estado == 'activa' && $war_season.pausada}
                    <span class="astrowar_badge astrowar_badge-pausada"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg> PAUSADA</span>
                    {if $war_season.pausada_hasta}
                        &nbsp;<svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> reanuda sola: <b>{$war_season.pausada_hasta|date_format:"%d/%m %H:%M"}</b>
                    {/if}
                {else}
                    <span class="astrowar_badge astrowar_badge-cerrada"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> SIN TEMPORADA</span>
                {/if}
            </div>

            {if $war_season.estado == 'activa'}
                <div class="astrowar_row">
                    Nombre: <b>{if $war_season.nombre_temporada}{$war_season.nombre_temporada}{else}—{/if}</b>
                </div>
                <div class="astrowar_row">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/><path d="M8 14h3M13 14h3"/></svg> Duración temporada: <b>{$war_season.duracion_horas} horas</b>
                </div>
                <div class="astrowar_row">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Duración de cada batalla: <b>{$war_season.duracion_batalla_horas} horas</b>
                </div>
                <div class="astrowar_row">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Cooldown entre guerras: <b>{$war_season.cooldown_horas} horas</b>
                </div>

                {if $war_season.fecha_fin}
                    <div class="astrowar_row">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Faltan: <b id="astrowar_countdown">calculando...</b>
                    </div>
                {/if}
            {else}
                <div class="astrowar_row" style="color:#8899aa;font-style:italic;">
                    No hay ninguna temporada de guerra activa en este momento.
                </div>
            {/if}

            {* --- Clima activo (si hay batalla) --- *}
            {if $war_clima}
                <div class="astrowar_clima">
                    <b>{$war_clima.emoji} {$war_clima.nombre}</b><br>
                    <span style="font-size:10.5px;color:#aab;">{$war_clima.descripcion}</span><br>
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 7 6 6 4-4 8 8"/><path d="M21 10v7h-7"/></svg> Ataque: <b>{($war_clima.atk * 100)|round}%</b>
                    &nbsp;|&nbsp;
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa: <b>{($war_clima.def * 100)|round}%</b>
                </div>
            {/if}

            {* --- Batalla activa de mi alianza --- *}
            <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Tu Batalla</div>

            {if $war_battle}
                <div class="w3d-arena w3d-arena-inline">
                    <div class="w3d-arena-side">
                        <img class="w3d-emblem" src="{$war_emb_mine}" alt="{$war_ally_name}">
                        <div class="w3d-name">{if $war_battle.atacante_id == $war_ally_id}{$war_battle.atacante_nombre}{else}{$war_battle.defensor_nombre}{/if}</div>
                    </div>
                    <div class="w3d-vs">VS</div>
                    <div class="w3d-arena-side">
                        <img class="w3d-emblem" src="{$war_emb_rival}" alt="">
                        <div class="w3d-name">{if $war_battle.atacante_id == $war_ally_id}{$war_battle.defensor_nombre}{else}{$war_battle.atacante_nombre}{/if}</div>
                    </div>
                </div>
                <div class="astrowar_battle">
                    Inicio: {$war_battle.inicio|date_format:"%d/%m %H:%M"}
                    &nbsp;|&nbsp;
                    Fin: {$war_battle.fin|date_format:"%d/%m %H:%M"}<br>
                    <span style="font-size:10.5px;color:#ff88aa;">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v4M12 18v4M2 12h4M18 12h4M4.9 4.9l2.8 2.8M16.3 16.3l2.8 2.8M19.1 4.9l-2.8 2.8M7.7 16.3l-2.8 2.8"/><circle cx="12" cy="12" r="3"/></svg> ¡Envía tus flotas desde la pestaña "Enviar"!
                    </span>
                </div>
            {else}
                <div class="astrowar_empty">
                    Tu alianza no está en una guerra activa en este momento.
                </div>

                {* --- Info para admins de alianza --- *}
                {if $war_is_admin && $war_activa}
                    {if $war_cooldown > 0}
                        <div class="astrowar_warn">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> <b>Cooldown activo:</b> tu alianza debe esperar antes de declarar una nueva guerra.<br>
                            <span id="astrowar_cooldown" style="font-size:11px;">{$war_cooldown} segundos restantes</span>
                        </div>
                    {elseif $war_can_declare.ok}
                        <div class="astrowar_ok">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> <b>Tu alianza puede declarar guerra.</b>
                            <br><a href="game.php?page=war&tab=declarar" style="color:#aaffcc;"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> Ir a declarar guerra</a>
                        </div>
                    {else}
                        <div class="astrowar_warn">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> <b>No puedes declarar guerra:</b> {$war_can_declare.motivo}
                        </div>
                    {/if}
                {/if}
            {/if}

            {* --- Stats del jugador --- *}
            <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M8 17v-5M13 17V7M18 17v-8"/></svg> Tus Estadísticas</div>

            <div class="astrowar_stats">
                <div class="astrowar_stat">
                    <div class="astrowar_stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> Alianza</div>
                    <div class="astrowar_stat-value-small">{$war_ally_name}</div>
                </div>
                <div class="astrowar_stat">
                    <div class="astrowar_stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Mis Puntos WAR</div>
                    <div class="astrowar_stat-value">{$war_my_pts}</div>
                </div>
                <div class="astrowar_stat">
                    <div class="astrowar_stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Monedas de Guerra</div>
                    <div class="astrowar_stat-value">{$war_my_monedas}</div>
                </div>
                <div class="astrowar_stat">
                    <div class="astrowar_stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> Puntos Alianza</div>
                    <div class="astrowar_stat-value">{$war_ally_pts}</div>
                </div>
            </div>

            {* --- Emblema de la alianza (elige el lider) --- *}
            {if $war_is_admin && count($war_emb_catalog) > 0}
                <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Emblema de la Alianza (queda fijo hasta el cierre de la temporada)</div>
                <div class="w3d-emb-pick">
                    {foreach $war_emb_catalog as $e}
                    <form method="post" action="game.php?page=war&amp;mode=setEmblema" style="margin:0;">
                        <input type="hidden" name="emblema_id" value="{$e.emblema_id}">
                        <button type="submit" class="{if $war_emb_current == $e.emblema_id}sel{/if}">
                            <img src="{$e.url}" alt="Emblema {$e.emblema_id}">
                        </button>
                    </form>
                    {/foreach}
                </div>
            {/if}

            {* --- Mini ranking top 5 --- *}
            {if count($war_ranking) > 0}
                <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Top 5 Ranking Global</div>
                <table class="astrowar_table">
                    <thead>
                        <tr>
                            <th style="width:40px;">#</th>
                            <th>Jugador</th>
                            <th style="width:200px;">Alianza</th>
                            <th style="width:100px;">Puntos</th>
                        </tr>
                    </thead>
                    <tbody>
                        {foreach $war_ranking as $i => $r}
                            {if $i < 5}
                                <tr>
                                    <td class="rank-{$i+1}">{$i+1}</td>
                                    <td>{$r.username}</td>
                                    <td>{if $r.alliance_name}{$r.alliance_name}{else}<i style="color:#667;">—</i>{/if}</td>
                                    <td><b style="color:#ffaa33;">{$r.puntos}</b></td>
                                </tr>
                            {/if}
                        {/foreach}
                    </tbody>
                </table>
            {/if}

        {/if}

        {* ============================================ *}
        {* TAB: DECLARAR GUERRA                          *}
        {* ============================================ *}
        {if $war_tab == 'declarar'}
            {if $war_is_admin && $war_activa && $war_can_declare.ok}
                {include file="page.war.declare.tpl"}
            {else}
                <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Declarar Guerra</div>
                <div class="astrowar_warn">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Solo los administradores de la alianza pueden declarar guerra.
                </div>
            {/if}
        {/if}

        {* ============================================ *}
        {* TAB: ENVIAR FLOTAS                            *}
        {* ============================================ *}
        {if $war_tab == 'enviar'}
            {include file="page.war.send.tpl"}
        {/if}

        {* ============================================ *}
        {* TAB: RANKING                                  *}
        {* ============================================ *}
        {if $war_tab == 'ranking'}
            {include file="page.war.ranking.tpl"}
        {/if}

        {* ============================================ *}
        {* TAB: HISTORIAL                                *}
        {* ============================================ *}
        {if $war_tab == 'historial'}
            {include file="page.war.history.tpl"}
        {/if}

        {* ============================================ *}
        {* TAB: COFRES — ELIMINADO (v4.2)               *}
        {* Los cofres de guerra ya NO se gestionan en el *}
        {* espacio de batalla: se abren SOLO desde el    *}
        {* sistema de contenedores (game.php?page=containers) *}
        {* ============================================ *}

        {* ============================================ *}
        {* TAB: CANJE (ventana de 3 dias tras la temporada) *}
        {* ============================================ *}
        {if $war_tab == 'canje'}
            <div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Canje de Puntos War por NTX-20</div>
            {if $war_canje}
                {if $war_canje_claimed}
                    <div class="astrowar_ok">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Ya canjeaste tus Puntos War en esta temporada.
                        El canje es <b>una sola vez</b> por jugador y temporada.
                    </div>
                {else}
                    <div class="astrowar_row">Tus Puntos War acumulados: <b style="color:#ffaa33;">{$war_my_pts}</b></div>
                    <div class="astrowar_row">Tus Monedas de Guerra (gasto inmediato): <b style="color:#ffaa33;">{$war_my_monedas}</b></div>
                    <div class="astrowar_row" style="color:#ffcc88;">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> La ventana de canje cierra en <b id="astrowar_canje_countdown">calculando...</b>
                    </div>
                    <div style="text-align:center;padding:12px 0;">
                        <form method="post" action="game.php?page=war&amp;mode=canjear">
                            <button type="submit" class="astrowar_tab astrowar_tab-active" style="font-size:13px;padding:10px 22px;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> CANJEAR PUNTOS POR NTX-20</button>
                        </form>
                    </div>
                    <div class="astrowar_warn">
                        El reparto es proporcional a tus Puntos War sobre el pool NTX-20 de la temporada.
                        El NTX-20 entregado es <b>retirable</b> (disponible en tu Wallet).
                        Al empezar una temporada nueva el botón de canje desaparece automáticamente.
                    </div>
                {/if}
            {else}
                <div class="astrowar_empty">
                    La ventana de canje no está abierta. Se abre al terminar cada temporada
                    (3 días por defecto, ampliables por el admin) y se cierra sola al empezar otra.
                </div>
            {/if}
        {/if}

    {/if}

    {* ============================================ *}
    {* BOTÓN VOLVER                                  *}
    {* ============================================ *}
    <div style="text-align:center;padding-top:12px;border-top:1px solid rgba(0,224,255,0.15);margin-top:12px;">
        <a href="game.php?page=overview" class="astrowar_tab"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 4 6 12l12 8z"/></svg> Volver al Resumen</a>
    </div>

</div>
</div>

{* ============================================ *}
{* SCRIPTS: Countdown en vivo                    *}
{* ============================================ *}
{if $war_season.fecha_fin && $war_season.estado == 'activa' && !$war_season.pausada}
<script type="text/javascript">
(function () {
    var fin = {$war_season.fecha_fin} * 1000;
    var el  = document.getElementById('astrowar_countdown');
    if (!el) return;

    function update() {
        var now = new Date().getTime();
        var diff = Math.max(0, Math.floor((fin - now) / 1000));
        if (diff <= 0) {
            el.innerHTML = '<span style="color:#ff4488;">¡Terminada!</span>';
            return;
        }
        var d = Math.floor(diff / 86400);
        var h = Math.floor((diff % 86400) / 3600);
        var m = Math.floor((diff % 3600) / 60);
        var s = diff % 60;
        var txt = '';
        if (d > 0) txt += d + 'd ';
        txt += (h < 10 ? '0' : '') + h + 'h ';
        txt += (m < 10 ? '0' : '') + m + 'm ';
        txt += (s < 10 ? '0' : '') + s + 's';
        el.innerHTML = txt;
    }
    update();
    setInterval(update, 1000);
})();
</script>
{/if}

{* Cuenta atras de la ventana de canje *}
{if $war_canje && !$war_canje_claimed && $war_canje_left > 0}
<script type="text/javascript">
(function () {
    var left = {$war_canje_left};
    var el = document.getElementById('astrowar_canje_countdown');
    if (!el) return;
    function update() {
        if (left <= 0) {
            el.innerHTML = '<span style="color:#ff4488;">Cerrada</span>';
            return;
        }
        var d = Math.floor(left / 86400);
        var h = Math.floor((left % 86400) / 3600);
        var m = Math.floor((left % 3600) / 60);
        var s = left % 60;
        var txt = '';
        if (d > 0) txt += d + 'd ';
        txt += (h < 10 ? '0' : '') + h + 'h ' + (m < 10 ? '0' : '') + m + 'm ' + (s < 10 ? '0' : '') + s + 's';
        el.innerHTML = txt;
        left--;
    }
    update();
    setInterval(update, 1000);
})();
</script>
{/if}

</div>

{/block}