{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.war.history.tpl === *}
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
{*  TAB: HISTORIAL DE BATALLAS               *}
{* ============================================ *}

<div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8M16 17H8M10 9H8"/></svg> Historial de Batallas</div>

{if $war_history|@count > 0}

    <div class="astrowar_hist_list">

        {foreach $war_history as $h}
            <div class="astrowar_hist_card astrowar_hist-{$h.mi_resultado}">

                {* --- Cabecera: resultado + clima --- *}
                <div class="astrowar_hist_head">
                    {if $h.mi_resultado == 'victoria'}
                        <span class="astrowar_hist_badge astrowar_hist_badge-win"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> VICTORIA</span>
                    {elseif $h.mi_resultado == 'derrota'}
                        <span class="astrowar_hist_badge astrowar_hist_badge-lose"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/><path d="M12 5.7 10 10l3 3-2 5"/></svg> DERROTA</span>
                    {elseif $h.mi_resultado == 'empate'}
                        <span class="astrowar_hist_badge astrowar_hist_badge-tie"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.9-3.9a2 2 0 0 1 0-2.8l.8-.8a2 2 0 0 1 2.8 0L21 8"/><path d="M3 8l4.5-2.5a2 2 0 0 1 2.5.5L14 10"/><path d="m3 8 4 4 2-2"/></svg> EMPATE</span>
                    {else}
                        <span class="astrowar_hist_badge astrowar_hist_badge-cancel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> CANCELADA</span>
                    {/if}

                    {if $h.clima_nombre}
                        <span class="astrowar_hist_clima"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 15a4.5 4.5 0 0 0 0-9 6 6 0 0 0-11.4 1.7A4 4 0 0 0 5.5 15z"/><path d="M8 19l-1 2.5M12 19l-1 2.5M16 19l-1 2.5"/></svg> {$h.clima_nombre}</span>
                    {/if}
                </div>

                {* --- Enfrentamiento --- *}
                <div class="astrowar_hist_match">
                    {if $h.es_atacante}
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> <b>{$h.atacante_nombre}</b> <span class="astrowar_hist_arrow">vs</span> <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$h.defensor_nombre}
                    {else}
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$h.atacante_nombre} <span class="astrowar_hist_arrow">vs</span> <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> <b>{$h.defensor_nombre}</b>
                    {/if}
                    <span class="astrowar_hist_mi">({if $h.es_atacante}atacante{else}defensor{/if})</span>
                </div>

                {* --- Fecha --- *}
                <div class="astrowar_hist_date">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Inicio: <b>{$h.inicio|date_format:"%d/%m/%Y %H:%M"}</b>
                    &nbsp;·&nbsp;
                    Fin: <b>{$h.fin|date_format:"%d/%m/%Y %H:%M"}</b>
                </div>

                {* --- Botón ver informe --- *}
                <div class="astrowar_hist_action">
                    <a href="game.php?page=war&amp;mode=report&amp;id={$h.id}"
                       class="astrowar_btn astrowar_btn-view">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M9 12h6M9 16h6"/></svg> VER INFORME DETALLADO
                    </a>
                </div>

            </div>
        {/foreach}

    </div>

    <div style="text-align:center;font-size:10px;color:#8899aa;margin-top:10px;">
        Mostrando las últimas {$war_history|@count} batallas de tu alianza.
    </div>

{else}

    <div class="astrowar_empty">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="12" rx="2"/><path d="M12 8v8"/><path d="M3 8a6 6 0 0 1 9 5"/></svg> Tu alianza no tiene batallas registradas todavía.
        <br><br>
        Cuando tu alianza participe en una guerra, aparecerá aquí.
    </div>

{/if}

<style>
.astrowar_hist_list {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-top: 8px;
}
.astrowar_hist_card {
    padding: 12px 14px;
    background: linear-gradient(180deg, #1a2332, #0f1624);
    border: 1px solid rgba(0, 224, 255, 0.15);
    border-left: 4px solid #556677;
    border-radius: 8px;
    transition: 0.2s ease;
}
.astrowar_hist_card:hover {
    border-color: rgba(0, 224, 255, 0.4);
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.15);
    transform: translateX(2px);
}
.astrowar_hist-victoria  { border-left-color: #00ff88; }
.astrowar_hist-derrota   { border-left-color: #ff4488; }
.astrowar_hist-empate    { border-left-color: #ffaa33; }
.astrowar_hist-cancelada { border-left-color: #556677; opacity: 0.7; }

.astrowar_hist_head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    flex-wrap: wrap;
    gap: 6px;
}

.astrowar_hist_badge {
    padding: 3px 10px;
    border-radius: 5px;
    font-size: 10px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.astrowar_hist_badge-win    { background: linear-gradient(135deg, #008844, #00cc66); color: #fff; }
.astrowar_hist_badge-lose   { background: linear-gradient(135deg, #aa0044, #ff4488); color: #fff; }
.astrowar_hist_badge-tie    { background: linear-gradient(135deg, #aa8800, #ffaa33); color: #221800; }
.astrowar_hist_badge-cancel { background: #333a44; color: #8899aa; }

.astrowar_hist_clima {
    font-size: 10px;
    color: #c088ff;
    background: rgba(170, 68, 255, 0.1);
    padding: 2px 8px;
    border-radius: 4px;
    border: 1px solid rgba(170, 68, 255, 0.3);
}

.astrowar_hist_match {
    font-size: 12px;
    color: #c8d6e5;
    padding: 6px 0;
    margin-bottom: 4px;
}
.astrowar_hist_match b { color: #00e0ff; }
.astrowar_hist_arrow {
    color: #ff4488;
    font-weight: 700;
    margin: 0 4px;
    font-size: 11px;
}
.astrowar_hist_mi {
    color: #8899aa;
    font-size: 10px;
    font-style: italic;
    margin-left: 6px;
}

.astrowar_hist_date {
    font-size: 10.5px;
    color: #8899aa;
    margin-bottom: 8px;
}
.astrowar_hist_date b { color: #c8d6e5; }

.astrowar_hist_action {
    text-align: right;
    padding-top: 6px;
    border-top: 1px solid rgba(0, 224, 255, 0.08);
}

.astrowar_btn-view {
    background: linear-gradient(180deg, #004488, #0066cc) !important;
    padding: 6px 14px !important;
    font-size: 10.5px !important;
}
.astrowar_btn-view:hover {
    background: linear-gradient(180deg, #0066cc, #0099ff) !important;
    box-shadow: 0 0 14px rgba(0, 150, 255, 0.5) !important;
}
</style>