{extends file="layout.full.tpl"}

{block name="content"}
{* AstroIO - Página de Facciones v4.0 (Diseño idéntico a Eventos) *}

<style>
/* ═══════════════════════════════════════════════════════════
   FACCIONES + EVENTOS — AstroIO v4.0
   Prefijo: .ev_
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

.ev_wrap {
    max-width: 1100px;
    margin: 0 auto;
    padding: 20px;
    color: var(--text-main);
    font-family: 'Segoe UI', Tahoma, sans-serif;
}
.ev_title {
    font-size: 26px;
    color: var(--accent-purple);
    text-shadow: 0 0 12px rgba(139, 92, 246, 0.6);
    margin-bottom: 6px;
    letter-spacing: 1px;
}
.ev_subtitle {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 22px;
}

/* ============ MENSAJES ============ */
.ev_msg {
    padding: 14px 18px;
    border-radius: 10px;
    margin-bottom: 20px;
    font-size: 14px;
    border-left: 4px solid;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.ev_msg.success { background: rgba(74, 255, 136, 0.12); border-color: var(--accent-green); color: var(--accent-green); }
.ev_msg.error   { background: rgba(239, 68, 68, 0.12); border-color: var(--accent-red); color: var(--accent-red); }
.ev_msg.info    { background: rgba(0, 224, 255, 0.10); border-color: var(--accent-cyan); color: var(--accent-cyan); }

/* ============ PESTAÑAS ============ */
.ev_tabs { display: flex; gap: 10px; margin-bottom: 20px; border-bottom: 1px solid var(--border-color); padding-bottom: 10px; }
.ev_tab_btn { padding: 10px 20px; background: rgba(15, 23, 42, 0.6); border: 1px solid var(--border-color); border-radius: 8px; color: var(--text-muted); text-decoration: none; font-size: 14px; font-weight: bold; transition: all 0.2s ease; display: flex; align-items: center; gap: 8px; }
.ev_tab_btn:hover { background: rgba(139, 92, 246, 0.15); color: var(--text-title); border-color: var(--accent-purple); }
.ev_tab_btn.active { background: linear-gradient(135deg, #7700cc 0%, #8b5cf6 100%); color: #fff; border-color: var(--accent-purple); box-shadow: 0 0 15px rgba(139, 92, 246, 0.4); }

/* ============ SELECCIÓN DE FACCIÓN ============ */
.fp_grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }
.fp_card { background: var(--bg-card); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px); border: 1px solid var(--border-color); border-radius: 12px; padding: 16px; transition: all 0.25s ease; cursor: pointer; position: relative; overflow: hidden; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35); }
.fp_card:hover { border-color: var(--accent-purple); box-shadow: 0 0 24px rgba(139, 92, 246, 0.35), 0 8px 24px rgba(0, 0, 0, 0.4); transform: translateY(-3px); }
.fp_card.selected { border-color: var(--accent-purple); box-shadow: 0 0 22px rgba(139, 92, 246, 0.5); background: linear-gradient(135deg, rgba(31, 18, 58, 0.85), rgba(48, 26, 80, 0.85)); }
.fp_card.current { border-color: var(--accent-green); box-shadow: 0 0 22px rgba(74, 255, 136, 0.5); background: linear-gradient(135deg, rgba(15, 36, 48, 0.85), rgba(20, 64, 47, 0.85)); }
.fp_card_header { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; padding-bottom: 10px; border-bottom: 1px solid rgba(139, 92, 246, 0.15); }
.fp_icon { font-size: 14px; font-weight: 700; letter-spacing: 1px; padding: 6px 10px; border-radius: 8px; background: rgba(139, 92, 246, 0.15); border: 1px solid rgba(139, 92, 246, 0.3); color: var(--accent-purple); min-width: 60px; text-align: center; }
.fp_name { font-size: 18px; font-weight: bold; letter-spacing: 1px; }
.fp_desc { font-size: 12px; color: var(--text-muted); line-height: 1.5; margin-bottom: 12px; min-height: 32px; }
.fp_bonuses { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-bottom: 14px; }
.fp_bonus { font-size: 11px; padding: 5px 8px; border-radius: 6px; background: rgba(74, 255, 136, 0.08); border: 1px solid rgba(74, 255, 136, 0.25); color: #a8e8c0; display: flex; align-items: center; gap: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; }
.fp_bonus .bval { color: var(--accent-green); font-weight: 700; font-family: 'Courier New', monospace; margin-left: auto; }
.fp_select_btn { width: 100%; padding: 10px; background: linear-gradient(135deg, #7700cc 0%, #8b5cf6 100%); color: #fff; border: 1px solid var(--accent-purple); border-radius: 8px; font-size: 12px; font-weight: bold; letter-spacing: 1.5px; cursor: pointer; transition: all 0.25s ease; text-transform: uppercase; font-family: inherit; }
.fp_select_btn:hover { background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%); box-shadow: 0 0 20px rgba(139, 92, 246, 0.5); transform: translateY(-2px); }
.fp_select_btn:disabled { opacity: 0.5; cursor: not-allowed; background: rgba(30, 41, 59, 0.85); border-color: var(--border-color); color: var(--text-muted); transform: none; box-shadow: none; }
.fp_select_btn.current_btn { background: linear-gradient(135deg, #228833 0%, #4aff88 100%); border-color: var(--accent-green); cursor: default; color: #fff; }

/* ============ MISIONES (ESTILO EVENTOS) ============ */
.ev_section { margin-bottom: 30px; }
.ev_section_title {
    font-size: 16px;
    color: var(--text-title);
    padding: 8px 14px;
    border-radius: 8px;
    margin-bottom: 12px;
    font-weight: 700;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    justify-content: space-between;
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.4);
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.ev_section_title.personal { background: linear-gradient(135deg, rgba(0, 68, 136, 0.85), rgba(0, 119, 204, 0.85)); border-left: 4px solid var(--accent-cyan); }
.ev_section_title.global { background: linear-gradient(135deg, rgba(119, 0, 204, 0.85), rgba(139, 92, 246, 0.85)); border-left: 4px solid var(--accent-purple); }
.ev_section_title .count { font-size: 11px; color: #cceeff; background: rgba(0, 0, 0, 0.3); padding: 2px 8px; border-radius: 10px; text-shadow: none; }

.ev_grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.ev_card {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    padding: 14px;
    transition: all 0.25s ease;
    position: relative;
    display: flex;
    flex-direction: column;
    gap: 8px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.ev_card:hover { border-color: var(--accent-cyan); box-shadow: 0 4px 20px rgba(0, 224, 255, 0.3), 0 4px 20px rgba(0, 0, 0, 0.35); transform: translateY(-2px); }
.ev_card.complete { border-color: var(--accent-green); box-shadow: 0 0 20px rgba(74, 255, 136, 0.3), 0 4px 20px rgba(0, 0, 0, 0.35); }
.ev_card.claimed { opacity: 0.5; border-color: #555; }
.ev_card.claimed:hover { transform: none; box-shadow: none; }

.ev_card_header { display: flex; align-items: center; gap: 10px; padding-bottom: 8px; border-bottom: 1px solid rgba(0, 224, 255, 0.15); }
.ev_card_icon { font-size: 28px; line-height: 1; flex-shrink: 0; }
.ev_card_name { font-size: 14px; font-weight: 700; letter-spacing: 0.5px; flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ev_card_badge { font-size: 10px; padding: 2px 8px; border-radius: 6px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; background: rgba(0, 224, 255, 0.15); color: var(--accent-cyan); border: 1px solid rgba(0, 224, 255, 0.3); }
.ev_card_badge.complete { background: rgba(74, 255, 136, 0.15); color: var(--accent-green); border-color: rgba(74, 255, 136, 0.4); }
.ev_card_desc { font-size: 12px; color: var(--text-muted); line-height: 1.4; min-height: 34px; }

.ev_progress_wrap { display: flex; flex-direction: column; gap: 4px; }
.ev_progress_info { display: flex; justify-content: space-between; font-size: 11px; color: var(--text-muted); font-family: 'Courier New', monospace; }
.ev_progress_bar { height: 12px; background: rgba(0, 0, 0, 0.5); border-radius: 6px; overflow: hidden; border: 1px solid rgba(0, 224, 255, 0.2); position: relative; }
.ev_progress_fill { height: 100%; background: linear-gradient(90deg, #0066cc, var(--accent-cyan)); transition: width 0.5s ease; box-shadow: 0 0 8px rgba(0, 224, 255, 0.6) inset; }
.ev_progress_fill.complete { background: linear-gradient(90deg, #228833, var(--accent-green)); box-shadow: 0 0 8px rgba(74, 255, 136, 0.6) inset; }
.ev_progress_fill.global_bar { background: linear-gradient(90deg, #cc0000, #ff4444); box-shadow: 0 0 8px rgba(255, 68, 68, 0.6) inset; }

.ev_reward_box { display: flex; align-items: center; justify-content: space-between; background: rgba(0, 0, 0, 0.3); backdrop-filter: blur(4px); -webkit-backdrop-filter: blur(4px); border-radius: 6px; padding: 8px 10px; border: 1px dashed rgba(0, 224, 255, 0.25); }
.ev_reward_label { font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 1px; }
.ev_reward_value { font-size: 13px; color: var(--accent-gold); font-weight: 700; font-family: 'Courier New', monospace; text-shadow: 0 0 8px rgba(251, 191, 36, 0.3); }

.ev_claim_btn { width: 100%; padding: 10px; background: linear-gradient(135deg, #228833 0%, #4aff88 100%); color: #fff; border: 1px solid var(--accent-green); border-radius: 6px; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; cursor: pointer; text-transform: uppercase; transition: all 0.25s ease; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4); font-family: inherit; }
.ev_claim_btn:hover { background: linear-gradient(135deg, #4aff88 0%, #86ffb8 100%); box-shadow: 0 0 20px rgba(74, 255, 136, 0.6); transform: translateY(-2px); }
.ev_claimed_btn { width: 100%; padding: 10px; background: rgba(0, 0, 0, 0.4); color: #555; border: 1px solid #444; border-radius: 6px; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; text-align: center; backdrop-filter: blur(4px); }
.ev_pending_btn { width: 100%; padding: 10px; background: rgba(0, 0, 0, 0.4); color: var(--text-muted); border: 1px solid var(--border-color); border-radius: 6px; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; text-transform: uppercase; text-align: center; backdrop-filter: blur(4px); }

/* Inputs para entregar recursos */
.ev_input_group { display: flex; gap: 8px; margin-top: 5px; }
.ev_input_text { flex: 1; padding: 10px; border-radius: 6px; background: rgba(0,0,0,0.5); border: 1px solid #1e293b; color: #fff; font-family: inherit; font-size: 12px; }
.ev_input_text:focus { border-color: var(--accent-cyan); outline: none; }

@media (max-width: 700px) {
    .ev_wrap { padding: 8px !important; }
    .ev_title { font-size: 20px !important; }
    .ev_grid { grid-template-columns: repeat(2, 1fr) !important; gap: 8px !important; }
    .ev_card { padding: 8px !important; border-radius: 8px !important; gap: 6px !important; }
    .ev_card_header { flex-direction: column !important; align-items: center !important; text-align: center !important; gap: 4px !important; padding-bottom: 6px !important; }
    .ev_card_icon { font-size: 24px !important; }
    .ev_card_name { font-size: 11px !important; white-space: normal !important; line-height: 1.1 !important; }
    .ev_card_badge { font-size: 8px !important; padding: 1px 4px !important; }
    .ev_card_desc { font-size: 9px !important; line-height: 1.3 !important; min-height: 35px !important; }
    .ev_progress_info { font-size: 9px !important; flex-direction: column !important; align-items: center !important; gap: 2px !important;}
    .ev_progress_bar { height: 8px !important; }
    .ev_reward_box { flex-direction: column !important; align-items: center !important; padding: 6px 4px !important; gap: 2px !important; }
    .ev_reward_label { font-size: 8px !important; }
    .ev_reward_value { font-size: 10px !important; text-align: center !important; }
    .ev_claim_btn, .ev_claimed_btn, .ev_pending_btn { padding: 6px 2px !important; font-size: 9px !important; letter-spacing: 0px !important; }
    .ev_input_group { flex-direction: column; }
}
</style>

<div class="ev_wrap">

    <div class="ev_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Facciones</div>
    <div class="ev_subtitle">Elige tu facción. La primera elección es gratuita; los cambios cuestan {$changeCost} de Materia Oscura.</div>

    {* ============ ESTADO ============ *}
    <div class="ev_msg info" style="display:flex; justify-content:space-between; align-items:center;">
        <span><strong>FACCIÓN ACTUAL:</strong> {$myFaction.faction_name|default:'Ninguna'}</span>
        <span><strong>TU MO:</strong> {$currentDM}</span>
    </div>

    {* ============ PESTAÑAS ============ *}
    <div class="ev_tabs">
        <a href="game.php?page=faction" class="ev_tab_btn {if $tab_active == 'default'}active{/if}">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Elegir Facción
        </a>
        {if $hasChosen}
            <a href="game.php?page=faction&tab=missions" class="ev_tab_btn {if $tab_active == 'missions'}active{/if}">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Misiones
            </a>
        {/if}
    </div>

    {if $message}
        <div class="ev_msg {$msgType}">{$message}</div>
    {/if}

    {* ═══════════════════════════════════════════════════════ *}
    {* PESTAÑA 1: SELECCIÓN DE FACCIÓN                        *}
    {* ═══════════════════════════════════════════════════════ *}
    {if $tab_active == 'default'}
        <form method="post" action="game.php?page=faction" id="fp_form">
            <input type="hidden" name="action" value="select">
            <input type="hidden" name="faction_id" id="fp_faction_input" value="0">

            <div class="fp_grid">
                {foreach $factions as $faction}
                <div class="fp_card{if $hasChosen && $myFaction && $myFaction.faction_id == $faction.faction_id} current{/if}"
                     data-id="{$faction.faction_id}">
                    <div class="fp_card_header">
                        <div class="fp_icon">{$faction.faction_icon}</div>
                        <div class="fp_name" style="color:{$faction.faction_color};">{$faction.faction_name}</div>
                    </div>
                    <div class="fp_desc">{$faction.faction_desc}</div>

                    <div class="fp_bonuses">
                        {if $faction.bonus_ship_time != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> T. naves<span class="bval">{$faction.bonus_ship_time}%</span></div>{/if}
                        {if $faction.bonus_build_time != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> T. construcción<span class="bval">{$faction.bonus_build_time}%</span></div>{/if}
                        {if $faction.bonus_defense_time != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> T. defensas<span class="bval">{$faction.bonus_defense_time}%</span></div>{/if}
                        {if $faction.bonus_research_time != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg> T. investigación<span class="bval">{$faction.bonus_research_time}%</span></div>{/if}
                        {if $faction.bonus_flight_time != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/><path d="M17.5 8a2.5 2.5 0 1 1 2 4H2"/></svg> T. de vuelo<span class="bval">{$faction.bonus_flight_time}%</span></div>{/if}
                        {if $faction.bonus_fuel != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16"/><path d="M2 21h12"/><path d="M14 9h2a2 2 0 0 1 2 2v7a2 2 0 0 0 2 2 2 2 0 0 0 2-2v-9l-3-3"/><path d="M7 7h4"/></svg> Combustible<span class="bval">{$faction.bonus_fuel}%</span></div>{/if}
                        {if $faction.bonus_resources != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m2 20 8.5-8.5"/><path d="M12.5 8.5 14 10"/><path d="M10 7c3.5-2.5 8-2 10.5 1.5-2.5-1-5.5-.5-7.5 1"/><path d="m14 4.5-4 4"/></svg> Producción<span class="bval">+{$faction.bonus_resources}%</span></div>{/if}
                        {if $faction.bonus_defense_cost != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Coste defensas<span class="bval">{$faction.bonus_defense_cost}%</span></div>{/if}
                        {if $faction.bonus_research_cost != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Coste investigación<span class="bval">{$faction.bonus_research_cost}%</span></div>{/if}
                        {if $faction.bonus_ship_cost != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Coste naves<span class="bval">{$faction.bonus_ship_cost}%</span></div>{/if}
                        {if $faction.bonus_trader_cost != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18"/><path d="M5 7h14"/><path d="m5 7-3 7a3.5 3.5 0 0 0 7 0z"/><path d="m19 7-3 7a3.5 3.5 0 0 0 7 0z"/><path d="M7 21h10"/></svg> Coste mercantes<span class="bval">{$faction.bonus_trader_cost}%</span></div>{/if}
                        {if $faction.bonus_expeditions != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m16.2 7.8-2 6.3-6.4 2.1 2.1-6.4z"/></svg> Expediciones<span class="bval">+{$faction.bonus_expeditions}</span></div>{/if}
                        {if $faction.bonus_exp_resources != 0}<div class="fp_bonus"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Rec. expedición<span class="bval">+{$faction.bonus_exp_resources}%</span></div>{/if}
                    </div>

                    {if $hasChosen && $myFaction && $myFaction.faction_id == $faction.faction_id}
                        <button type="button" class="fp_select_btn current_btn" disabled><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Facción actual</button>
                    {else}
                        <button type="button" class="fp_select_btn">Seleccionar</button>
                    {/if}
                </div>
                {/foreach}
            </div>

            <div style="text-align: center; margin-top: 30px; padding: 20px; background: var(--bg-card); border-radius: 12px; border: 1px solid var(--border-color);">
                <div style="font-size: 13px; color: var(--text-muted); margin-bottom: 12px;" id="fp_hint">
                    {if $hasChosen}
                        Elige otra facción y pulsa confirmar. Se descontarán <strong>{$changeCost}</strong> MO.
                    {else}
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Selecciona una facción para continuar.
                    {/if}
                </div>
                {if $hasChosen}
                    <div style="font-size: 14px; color: var(--accent-purple); font-weight: 700; margin-bottom: 10px;">Coste del cambio: {$changeCost} MO · Tienes: {$currentDM}</div>
                {/if}
                <button type="submit" class="ev_claim_btn" id="fp_submit" disabled style="width: auto; padding: 14px 40px; font-size: 15px;">
                    {if $hasChosen}Cambiar facción{else}Confirmar elección{/if}
                </button>
            </div>
        </form>
    {/if}

    {* ═══════════════════════════════════════════════════════ *}
    {* PESTAÑA 2: MISIONES (ESTILO EVENTOS)                   *}
    {* ═══════════════════════════════════════════════════════ *}
    {if $tab_active == 'missions'}
        
        {* ============ MISIÓN PERSONAL ============ *}
        <div class="ev_section">
            <div class="ev_section_title personal">
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Misión Personal (Diaria)</span>
                <span class="count">Reset 24h</span>
            </div>
            <div class="ev_grid">
                <div class="ev_card{if $personalProgress.claimed} claimed{elseif $personalProgress.progress >= $personalMission.target_amount} complete{/if}">
                    <div class="ev_card_header">
                        <div class="ev_card_icon">{$personalMission.icon|default:''}</div>
                        <div class="ev_card_name">{$personalMission.name|default:'Misión sin nombre'}</div>
                        {if $personalProgress.claimed}
                            <div class="ev_card_badge"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Hecho</div>
                        {elseif $personalProgress.progress >= $personalMission.target_amount}
                            <div class="ev_card_badge complete"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Listo</div>
                        {/if}
                    </div>
                    
                    <div class="ev_card_desc">{$personalMission.description|default:'Completa esta misión para obtener una recompensa.'}</div>

                    {assign var="p_prog" value=$personalProgress.progress|default:0}
                    {assign var="p_target" value=$personalMission.target_amount|default:1}
                    {math equation="min(100, (p/t)*100)" p=$p_prog t=$p_target assign="p_pct"}
                    {assign var="p_done" value=($p_prog >= $p_target)}

                    <div class="ev_progress_wrap">
                        <div class="ev_progress_info">
                            <span>Progreso</span>
                            <span>{$p_prog|number} / {$p_target|number}</span>
                        </div>
                        <div class="ev_progress_bar">
                            <div class="ev_progress_fill{if $p_done} complete{/if}" style="width:{$p_pct}%;"></div>
                        </div>
                    </div>

                    <div class="ev_reward_box">
                        <span class="ev_reward_label">Recompensa</span>
                        <span class="ev_reward_value">
                            {if $personalMission.reward_type == 'ntx20'}
                                {$personalRewardData.amount|default:0} NTX-20
                            {elseif $personalMission.reward_type == 'darkmatter'}
                                {$personalRewardData.amount|default:0} MO
                            {elseif $personalMission.reward_type == 'container'}
                                {$personalRewardData.amount|default:1} Cofre(s)
                            {elseif $personalMission.reward_type == 'ship'}
                                {$personalRewardData.amount|default:1} Nave(s)
                            {elseif $personalMission.reward_type == 'defense'}
                                {$personalRewardData.amount|default:1} Defensa(s)
                            {elseif $personalMission.reward_type == 'resource'}
                                {if $personalRewardData.metal > 0}{$personalRewardData.metal|number} Metal {/if}
                                {if $personalRewardData.crystal > 0}{$personalRewardData.crystal|number} Cristal {/if}
                                {if $personalRewardData.deuterium > 0}{$personalRewardData.deuterium|number} Deuterio{/if}
                            {else}
                                Recursos
                            {/if}
                        </span>
                    </div>

                    {if $personalProgress.claimed}
                        <div class="ev_claimed_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Ya reclamado</div>
                    {elseif $p_done}
                        <form method="post" action="game.php?page=faction&tab=missions" style="margin:0;">
                            <input type="hidden" name="action" value="claimPersonal">
                            <input type="hidden" name="mission_id" value="{$personalMission.id|default:0}">
                            <button type="submit" class="ev_claim_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg> Reclamar</button>
                        </form>
                    {else}
                        {if $personalMission.action_type|default:'' == 'deliver_metal'}
                            <form method="post" action="game.php?page=faction&tab=missions" class="ev_input_group">
                                <input type="hidden" name="action" value="deliver">
                                <input type="number" name="amount" min="1" placeholder="Cant. de metal..." class="ev_input_text" required>
                                <button type="submit" class="ev_claim_btn" style="width:auto; padding:10px 20px;">ENTREGAR</button>
                            </form>
                        {else}
                            <div class="ev_pending_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> En progreso</div>
                        {/if}
                    {/if}
                </div>
            </div>
        </div>

        {* ============ MISIÓN GLOBAL ============ *}
        <div class="ev_section">
            <div class="ev_section_title global">
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> Misión Global de la Facción</span>
                <span class="count">Buff de 5 días</span>
            </div>
            <div class="ev_grid">
                <div class="ev_card{if $globalMission.status == 'bonus_active'} complete{/if}">
                    <div class="ev_card_header">
                        <div class="ev_card_icon">{$globalMission.icon|default:''}</div>
                        <div class="ev_card_name">{$globalMission.name|default:'Misión Global'}</div>
                        {if $globalMission.status == 'bonus_active'}
                            <div class="ev_card_badge complete" style="color:var(--accent-gold); border-color:var(--accent-gold);">BONUS ACTIVO</div>
                        {/if}
                    </div>

                    <div class="ev_card_desc">{$globalMission.description|default:'Toda la facción debe aportar para completar la barra.'}</div>

                    {if $globalMission.status == 'bonus_active'}
                        <div class="ev_reward_box" style="justify-content:center; background:rgba(251, 191, 36, 0.1); border-color:var(--accent-gold);">
                            <span class="ev_reward_value" style="color:var(--accent-gold); font-size: 15px;">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg> Buff activo: {$globalMission.bonus_type|capitalize} (+{$globalMission.bonus_value}%)
                            </span>
                        </div>
                        <div style="font-size: 11px; color: var(--text-muted); text-align: center;">
                            Termina el: {$globalMission.bonus_end|date_format:"%d/%m/%Y a las %H:%M"}
                        </div>
                    {else}
                        {assign var="g_prog" value=$globalMission.progress|default:0}
                        {assign var="g_target" value=$globalMission.target|default:1}
                        {math equation="min(100, (p/t)*100)" p=$g_prog t=$g_target assign="g_pct"}

                        <div class="ev_progress_wrap">
                            <div class="ev_progress_info">
                                <span>HP de la Facción</span>
                                <span>{$g_prog|number} / {$g_target|number}</span>
                            </div>
                            <div class="ev_progress_bar">
                                <div class="ev_progress_fill global_bar" style="width:{$g_pct}%;"></div>
                            </div>
                        </div>

                        <div class="ev_reward_box">
                            <span class="ev_reward_label">Recompensa</span>
                            <span class="ev_reward_value" title="{$globalBuffPool}">1 Buff (Aleatorio)</span>
                        </div>
                        
                        {if $globalBuffPool}
                            <div style="font-size:10px; color:var(--text-muted); margin-top:-4px; text-align:center;">
                                Posibles buffs: {$globalBuffPool}
                            </div>
                        {/if}

                        {if $globalMission.action_type|default:'' == 'deliver_metal'}
                            <form method="post" action="game.php?page=faction&tab=missions" class="ev_input_group">
                                <input type="hidden" name="action" value="deliver">
                                <input type="number" name="amount" min="1" placeholder="Cant. de metal..." class="ev_input_text" required>
                                <button type="submit" class="ev_claim_btn" style="width:auto; padding:10px 20px;">APORTAR</button>
                            </form>
                        {else}
                            <div class="ev_pending_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> En progreso</div>
                        {/if}
                    {/if}
                </div>
            </div>
        </div>
    {/if}

</div>

<script>
(function(){
    var input     = document.getElementById('fp_faction_input');
    var submit    = document.getElementById('fp_submit');
    var hint      = document.getElementById('fp_hint');
    var hasChosen = {if $hasChosen}true{else}false{/if};
    var cost      = {$changeCost};

    if (!input) return; 

    document.querySelectorAll('.fp_card').forEach(function(card){
        card.addEventListener('click', function(){
            if (card.classList.contains('current')) return;

            var id = card.dataset.id;

            document.querySelectorAll('.fp_card').forEach(function(c){
                if (!c.classList.contains('current')) c.classList.remove('selected');
            });
            card.classList.add('selected');
            input.value = id;

            if (!hasChosen) {
                hint.textContent = ' Listo. Pulsa "Confirmar elección".';
                hint.style.color = '#4aff88';
            } else {
                hint.innerHTML = ' Vas a cambiar de facción. Se descontarán <strong>' + cost + '</strong> MO.';
                hint.style.color = '#8b5cf6';
            }
            submit.disabled = false;
        });
    });
})();
</script>
{/block}