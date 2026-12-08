<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>
{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.war.report.tpl === *}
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
{*  TAB: INFORME DETALLADO DE BATALLA        *}
{* ============================================ *}

<div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M9 12h6M9 16h6"/></svg> Informe de Batalla #{$war_battle.id}</div>

{* ============================================ *}
{* 1) CABECERA: ATACANTE vs DEFENSOR            *}
{* ============================================ *}
<div class="astrowar_report_head">
    <div class="astrowar_report_side astrowar_report_side-atk">
        <div class="astrowar_report_label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> ATACANTE</div>
        <div class="astrowar_report_name"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$war_battle.atacante_nombre}</div>
    </div>

    <div class="astrowar_report_vs">VS</div>

    <div class="astrowar_report_side astrowar_report_side-def">
        <div class="astrowar_report_label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> DEFENSOR</div>
        <div class="astrowar_report_name"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$war_battle.defensor_nombre}</div>
    </div>
</div>

{* ============================================ *}
{* 2) DATOS GENERALES                           *}
{* ============================================ *}
<div class="astrowar_report_meta">
    <div class="astrowar_report_meta_item">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Inicio: <b>{$war_battle.inicio|date_format:"%d/%m/%Y %H:%M"}</b>
    </div>
    <div class="astrowar_report_meta_item">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Fin: <b>{$war_battle.fin|date_format:"%d/%m/%Y %H:%M"}</b>
    </div>
    <div class="astrowar_report_meta_item">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M8 17v-5M13 17V7M18 17v-8"/></svg> Rondas jugadas: <b>{$war_report.rondas|@count}</b>
    </div>
    <div class="astrowar_report_meta_item">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 3h6l1 7 2 2v2H6v-2l2-2z"/></svg> Estado:
        <b>
        {if $war_battle.estado == 'finalizada'}
            FINALIZADA
        {elseif $war_battle.estado == 'cancelada'}
            CANCELADA
        {else}
            EN CURSO
        {/if}
        </b>
    </div>
</div>

{* ============================================ *}
{* 3) CLIMA                                     *}
{* ============================================ *}
{if $war_clima}
<div class="astrowar_clima" style="margin:12px 0;">
    <b>{$war_clima.emoji} {$war_clima.nombre}</b><br>
    <span style="font-size:10.5px;color:#aab;">{$war_clima.descripcion}</span><br>
    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 7 6 6 4-4 8 8"/><path d="M21 10v7h-7"/></svg> Ataque: <b>{($war_clima.atk * 100)|round}%</b>
    &nbsp;|&nbsp;
    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa: <b>{($war_clima.def * 100)|round}%</b>
</div>
{/if}

{* ============================================ *}
{* 4) RESULTADO FINAL                           *}
{* ============================================ *}
<div class="astrowar_report_result">
    {if $war_battle.resultado_final == 'victoria_atacante'}
        <div class="astrowar_report_resbox astrowar_report_resbox-atk">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> VICTORIA DEL ATACANTE
            <div class="astrowar_report_resbox_sub">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$war_battle.atacante_nombre}
            </div>
        </div>
    {elseif $war_battle.resultado_final == 'victoria_defensor'}
        <div class="astrowar_report_resbox astrowar_report_resbox-def">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> VICTORIA DEL DEFENSOR
            <div class="astrowar_report_resbox_sub">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$war_battle.defensor_nombre}
            </div>
        </div>
    {elseif $war_battle.resultado_final == 'empate'}
        <div class="astrowar_report_resbox astrowar_report_resbox-tie">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.9-3.9a2 2 0 0 1 0-2.8l.8-.8a2 2 0 0 1 2.8 0L21 8"/><path d="M3 8l4.5-2.5a2 2 0 0 1 2.5.5L14 10"/><path d="m3 8 4 4 2-2"/></svg> EMPATE
            <div class="astrowar_report_resbox_sub">
                Nadie se llevó la victoria
            </div>
        </div>
    {else}
        <div class="astrowar_report_resbox astrowar_report_resbox-cancel">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> BATALLA CANCELADA
        </div>
    {/if}
</div>

{* ============================================ *}
{* 5) BONUSES DEL BANCO APLICADOS               *}
{* ============================================ *}
{if $war_report.bonusA.attack > 0 || $war_report.bonusA.defense > 0 || $war_report.bonusD.attack > 0 || $war_report.bonusD.defense > 0}
<div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8L21.5 17.5l-1.8.7L19 20l-.7-1.8L16.5 17.5l1.8-.7z"/></svg> Bonuses del Banco aplicados</div>
<div class="astrowar_report_bonus_grid">
    <div class="astrowar_report_bonus_col astrowar_report_bonus_col-atk">
        <div class="astrowar_report_bonus_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$war_battle.atacante_nombre}</div>
        <div class="astrowar_report_bonus_row">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Ataque: <b>+{$war_report.bonusA.attack}%</b>
        </div>
        <div class="astrowar_report_bonus_row">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa: <b>+{$war_report.bonusA.defense}%</b>
        </div>
    </div>
    <div class="astrowar_report_bonus_col astrowar_report_bonus_col-def">
        <div class="astrowar_report_bonus_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> {$war_battle.defensor_nombre}</div>
        <div class="astrowar_report_bonus_row">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Ataque: <b>+{$war_report.bonusD.attack}%</b>
        </div>
        <div class="astrowar_report_bonus_row">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa: <b>+{$war_report.bonusD.defense}%</b>
        </div>
    </div>
</div>
{/if}

{* ============================================ *}
{* 6) RONDAS DEL COMBATE                        *}
{* ============================================ *}
<div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Rondas del combate</div>

{if $war_report.rondas|@count > 0}

    <div class="astrowar_report_rounds">

        {foreach $war_report.rondas as $r}
            <div class="astrowar_report_round">

                <div class="astrowar_report_round_head">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M8 17v-5M13 17V7M18 17v-8"/></svg> RONDA {$r.ronda}
                </div>

                <div class="astrowar_report_round_grid">

                    {* --- Atacante --- *}
                    <div class="astrowar_report_round_side astrowar_report_round_side-atk">
                        <div class="astrowar_report_round_title">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> ATACANTE
                        </div>
                        <div class="astrowar_report_round_power">
                            Poder: <b>{$r.poderA}</b>
                        </div>

                        {if $r.bajasA|@count > 0}
                            <div class="astrowar_report_round_bajas_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="11" r="1.6"/><circle cx="15" cy="11" r="1.6"/><path d="M9 20v-2M12 21v-2M15 20v-2"/><path d="M12 2a7.5 7.5 0 0 0-7.5 7.5c0 2.2 1 3.9 2.5 5V19h10v-4.5c1.5-1.1 2.5-2.8 2.5-5A7.5 7.5 0 0 0 12 2z"/></svg> Bajas:</div>
                            <div class="astrowar_report_round_bajas">
                                {foreach $r.bajasA as $unit => $cant}
                                    <div class="astrowar_report_round_baja">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$unit|replace:'_':' '}: <b>{$cant}</b>
                                    </div>
                                {/foreach}
                            </div>
                        {else}
                            <div class="astrowar_report_round_nobajas">Sin bajas</div>
                        {/if}
                    </div>

                    {* --- Defensor --- *}
                    <div class="astrowar_report_round_side astrowar_report_round_side-def">
                        <div class="astrowar_report_round_title">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> DEFENSOR
                        </div>
                        <div class="astrowar_report_round_power">
                            Poder: <b>{$r.poderD}</b>
                        </div>

                        {if $r.bajasD|@count > 0}
                            <div class="astrowar_report_round_bajas_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="11" r="1.6"/><circle cx="15" cy="11" r="1.6"/><path d="M9 20v-2M12 21v-2M15 20v-2"/><path d="M12 2a7.5 7.5 0 0 0-7.5 7.5c0 2.2 1 3.9 2.5 5V19h10v-4.5c1.5-1.1 2.5-2.8 2.5-5A7.5 7.5 0 0 0 12 2z"/></svg> Bajas:</div>
                            <div class="astrowar_report_round_bajas">
                                {foreach $r.bajasD as $unit => $cant}
                                    <div class="astrowar_report_round_baja">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$unit|replace:'_':' '}: <b>{$cant}</b>
                                    </div>
                                {/foreach}
                            </div>
                        {else}
                            <div class="astrowar_report_round_nobajas">Sin bajas</div>
                        {/if}
                    </div>

                </div>

            </div>
        {/foreach}

    </div>

{else}

    <div class="astrowar_empty">
        No hay rondas registradas (la batalla se canceló o no tuvo participantes).
    </div>

{/if}

{* ============================================ *}
{* 7) BAJAS TOTALES                             *}
{* ============================================ *}
{if $war_report.bajasA|@count > 0 || $war_report.bajasD|@count > 0}
<div class="astrowar_section"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="11" r="1.6"/><circle cx="15" cy="11" r="1.6"/><path d="M9 20v-2M12 21v-2M15 20v-2"/><path d="M12 2a7.5 7.5 0 0 0-7.5 7.5c0 2.2 1 3.9 2.5 5V19h10v-4.5c1.5-1.1 2.5-2.8 2.5-5A7.5 7.5 0 0 0 12 2z"/></svg> Bajas totales</div>

<div class="astrowar_report_totales_grid">
    <div class="astrowar_report_totales_col astrowar_report_totales_col-atk">
        <div class="astrowar_report_totales_title">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$war_battle.atacante_nombre}
        </div>
        {if $war_report.bajasA|@count > 0}
            {foreach $war_report.bajasA as $unit => $cant}
                <div class="astrowar_report_totales_row">
                    {$unit|replace:'_':' '}: <b>{$cant}</b>
                </div>
            {/foreach}
        {else}
            <div class="astrowar_report_totales_row" style="color:#66ff99;">
                Sin bajas
            </div>
        {/if}
    </div>
    <div class="astrowar_report_totales_col astrowar_report_totales_col-def">
        <div class="astrowar_report_totales_title">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> {$war_battle.defensor_nombre}
        </div>
        {if $war_report.bajasD|@count > 0}
            {foreach $war_report.bajasD as $unit => $cant}
                <div class="astrowar_report_totales_row">
                    {$unit|replace:'_':' '}: <b>{$cant}</b>
                </div>
            {/foreach}
        {else}
            <div class="astrowar_report_totales_row" style="color:#66ff99;">
                Sin bajas
            </div>
        {/if}
    </div>
</div>
{/if}

{* ============================================ *}
{* 8) BOTÓN VOLVER                              *}
{* ============================================ *}
<div style="text-align:center;padding-top:12px;border-top:1px solid rgba(0,224,255,0.15);margin-top:16px;">
    <a href="game.php?page=war&amp;tab=historial" class="astrowar_tab"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 4 6 12l12 8z"/></svg> Volver al Historial</a>
</div>

<style>
/* ============================================
   INFORME DE BATALLA
   ============================================ */

.astrowar_report_head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin: 10px 0;
    flex-wrap: wrap;
}
.astrowar_report_side {
    flex: 1;
    min-width: 200px;
    padding: 10px 14px;
    border-radius: 8px;
    text-align: center;
    border: 2px solid;
}
.astrowar_report_side-atk {
    background: linear-gradient(180deg, #3a1a0a, #1a0a05);
    border-color: #ff6633;
}
.astrowar_report_side-def {
    background: linear-gradient(180deg, #0a1a3a, #050a1a);
    border-color: #3399ff;
}
.astrowar_report_label {
    font-size: 9.5px;
    color: #8899aa;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 4px;
    font-weight: 700;
}
.astrowar_report_name {
    font-size: 13px;
    font-weight: 800;
    color: #fff;
}
.astrowar_report_side-atk .astrowar_report_name { color: #ffaa88; }
.astrowar_report_side-def .astrowar_report_name { color: #88ccff; }

.astrowar_report_vs {
    font-size: 20px;
    font-weight: 900;
    color: #ff4488;
    text-shadow: 0 0 12px rgba(255, 68, 136, 0.6);
    padding: 0 6px;
}

.astrowar_report_meta {
    display: flex;
    gap: 14px;
    flex-wrap: wrap;
    justify-content: center;
    padding: 8px 12px;
    background: rgba(0, 0, 0, 0.25);
    border-radius: 6px;
    margin-bottom: 12px;
    font-size: 10.5px;
}
.astrowar_report_meta_item {
    color: #8899aa;
}
.astrowar_report_meta_item b {
    color: #00e0ff;
}

.astrowar_report_result {
    margin: 12px 0;
    text-align: center;
}
.astrowar_report_resbox {
    padding: 14px 20px;
    border-radius: 10px;
    font-size: 16px;
    font-weight: 900;
    letter-spacing: 1px;
    border: 2px solid;
}
.astrowar_report_resbox-atk {
    background: linear-gradient(135deg, #006633, #00cc66);
    border-color: #00ff88;
    color: #fff;
    box-shadow: 0 0 20px rgba(0, 204, 102, 0.4);
}
.astrowar_report_resbox-def {
    background: linear-gradient(135deg, #003366, #0066cc);
    border-color: #3399ff;
    color: #fff;
    box-shadow: 0 0 20px rgba(51, 153, 255, 0.4);
}
.astrowar_report_resbox-tie {
    background: linear-gradient(135deg, #664400, #cc8800);
    border-color: #ffaa33;
    color: #221800;
    box-shadow: 0 0 20px rgba(255, 170, 51, 0.4);
}
.astrowar_report_resbox-cancel {
    background: #333a44;
    border-color: #556677;
    color: #aabbcc;
}
.astrowar_report_resbox_sub {
    font-size: 11px;
    font-weight: 500;
    margin-top: 4px;
    opacity: 0.85;
}

/* ============ BONUSES ============ */
.astrowar_report_bonus_grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
}
.astrowar_report_bonus_col {
    padding: 10px 14px;
    background: linear-gradient(180deg, #1a2332, #0f1624);
    border-left: 3px solid;
    border-radius: 6px;
}
.astrowar_report_bonus_col-atk { border-left-color: #ff6633; }
.astrowar_report_bonus_col-def { border-left-color: #3399ff; }
.astrowar_report_bonus_title {
    font-size: 11px;
    font-weight: 800;
    color: #fff;
    margin-bottom: 6px;
}
.astrowar_report_bonus_row {
    font-size: 11px;
    color: #c8d6e5;
    padding: 2px 0;
}
.astrowar_report_bonus_row b { color: #00e0ff; }

/* ============ RONDAS ============ */
.astrowar_report_rounds {
    display: flex;
    flex-direction: column;
    gap: 10px;
}
.astrowar_report_round {
    background: linear-gradient(180deg, #1a2332, #0f1624);
    border: 1px solid rgba(0, 224, 255, 0.15);
    border-radius: 8px;
    overflow: hidden;
}
.astrowar_report_round_head {
    padding: 6px 12px;
    background: linear-gradient(180deg, #004488, #0066cc);
    color: #fff;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}
.astrowar_report_round_grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    padding: 10px;
}
.astrowar_report_round_side {
    padding: 8px 10px;
    background: rgba(0, 0, 0, 0.25);
    border-radius: 6px;
    border-left: 3px solid;
}
.astrowar_report_round_side-atk { border-left-color: #ff6633; }
.astrowar_report_round_side-def { border-left-color: #3399ff; }

.astrowar_report_round_title {
    font-size: 10.5px;
    font-weight: 800;
    color: #fff;
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
}
.astrowar_report_round_power {
    font-size: 10.5px;
    color: #8899aa;
    margin-bottom: 6px;
}
.astrowar_report_round_power b {
    color: #ffaa33;
    font-family: 'Courier New', monospace;
    font-size: 12px;
}
.astrowar_report_round_bajas_title {
    font-size: 9.5px;
    color: #ff8888;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 2px;
}
.astrowar_report_round_bajas {
    font-size: 10px;
}
.astrowar_report_round_baja {
    color: #c8d6e5;
    padding: 1px 0;
}
.astrowar_report_round_baja b { color: #ff4488; }
.astrowar_report_round_nobajas {
    font-size: 10px;
    color: #66ff99;
    font-style: italic;
}

/* ============ BAJAS TOTALES ============ */
.astrowar_report_totales_grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-top: 8px;
}
.astrowar_report_totales_col {
    padding: 10px 14px;
    background: linear-gradient(180deg, #1a2332, #0f1624);
    border-left: 3px solid;
    border-radius: 6px;
}
.astrowar_report_totales_col-atk { border-left-color: #ff6633; }
.astrowar_report_totales_col-def { border-left-color: #3399ff; }
.astrowar_report_totales_title {
    font-size: 11px;
    font-weight: 800;
    color: #fff;
    margin-bottom: 6px;
    padding-bottom: 4px;
    border-bottom: 1px solid rgba(0, 224, 255, 0.1);
}
.astrowar_report_totales_row {
    font-size: 10.5px;
    color: #c8d6e5;
    padding: 2px 0;
}
.astrowar_report_totales_row b { color: #ff4488; }

/* ============ RESPONSIVE ============ */
@media (max-width: 720px) {
    .astrowar_report_bonus_grid,
    .astrowar_report_round_grid,
    .astrowar_report_totales_grid {
        grid-template-columns: 1fr;
    }
    .astrowar_report_head {
        flex-direction: column;
    }
    .astrowar_report_vs {
        padding: 6px 0;
    }
}
</style>
</div>
