{include file="overall_header.tpl"}

{* ============================================================
   ASTROIO v2.4.15 — PANEL ADMIN: EVENTOS DE ASTEROIDE
   Evento 1: Asteroide Gigante (cada 16 días)
   Evento 2: PVE — Asteroide con Flota NPC (zona PVE)
   ============================================================ *}

<style>
.ast_ev_wrap { max-width: 1100px; margin: 20px auto; padding: 0 15px 40px 15px; font-family: 'Segoe UI', Tahoma, sans-serif; color: #cbd5e1; font-size: 13px; }
.ast_ev_header { display:flex; align-items:center; justify-content:space-between; background:linear-gradient(135deg,rgba(30,41,59,.9),rgba(15,23,42,.9)); border:1px solid #1e293b; border-left:4px solid #38bdf8; border-radius:10px; padding:14px 18px; margin-bottom:18px; box-shadow:0 4px 20px rgba(0,0,0,.5); }
.ast_ev_title { font-size:18px; font-weight:800; color:#fff; letter-spacing:.5px; }
.ast_ev_sub { font-size:11px; color:#94a3b8; margin-top:3px; }
.ast_ev_status { font-size:12px; font-weight:700; padding:5px 14px; border-radius:20px; text-transform:uppercase; letter-spacing:1px; }
.ast_ev_on  { background:rgba(74,255,136,.15); color:#4aff88; border:1px solid #4aff88; box-shadow:0 0 12px rgba(74,255,136,.4); }
.ast_ev_off { background:rgba(148,163,184,.15); color:#94a3b8; border:1px solid #94a3b8; }
.ast_ev_msg { padding:12px 16px; border-radius:8px; margin-bottom:16px; font-weight:700; font-size:13px; }
.ast_ev_ok  { background:rgba(74,255,136,.15); border:1px solid #4aff88; color:#4aff88; }
.ast_ev_err { background:rgba(239,68,68,.15); border:1px solid #ef4444; color:#ef4444; }
.ast_ev_panel { background:rgba(15,23,42,.75); border:1px solid #1e293b; border-radius:12px; padding:18px; margin-bottom:22px; box-shadow:0 4px 18px rgba(0,0,0,.45); }
.ast_ev_panel_h { display:flex; align-items:center; gap:10px; margin-bottom:14px; padding-bottom:10px; border-bottom:1px solid #1e293b; }
.ast_ev_panel_h h2 { margin:0; font-size:16px; color:#fff; }
.ast_ev_panel_h .ast_ev_badge { font-size:10px; font-weight:800; padding:3px 10px; border-radius:12px; letter-spacing:1px; text-transform:uppercase; }
.ast_ev_badge_g { background:rgba(56,189,248,.15); color:#38bdf8; border:1px solid #38bdf8; }
.ast_ev_badge_p { background:rgba(239,68,68,.15); color:#f87171; border:1px solid #f87171; }
.ast_ev_grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; }
.ast_ev_field { background:rgba(0,0,0,.35); border:1px solid #26334d; border-radius:8px; padding:10px 12px; }
.ast_ev_field label { display:block; font-size:11px; color:#94a3b8; text-transform:uppercase; letter-spacing:.8px; margin-bottom:6px; font-weight:700; }
.ast_ev_field input[type=text], .ast_ev_field input[type=number] { width:100%; box-sizing:border-box; background:rgba(0,0,0,.5); border:1px solid rgba(56,189,248,.35); border-radius:6px; padding:6px 9px; color:#fff; font-size:13px; }
.ast_ev_field input:focus { outline:none; border-color:#38bdf8; box-shadow:0 0 10px rgba(56,189,248,.35); }
.ast_ev_field.wide { grid-column:1 / -1; }
.ast_ev_field textarea { width:100%; box-sizing:border-box; background:rgba(0,0,0,.5); border:1px solid rgba(248,113,113,.35); border-radius:6px; padding:6px 9px; color:#fff; font-size:12px; font-family:'Courier New',monospace; resize:vertical; min-height:44px; }
.ast_ev_hint { font-size:10.5px; color:#64748b; margin-top:5px; line-height:1.4; }
.ast_ev_switch { display:flex; align-items:center; gap:10px; background:rgba(0,0,0,.35); border:1px solid #26334d; border-radius:8px; padding:10px 12px; }
.ast_ev_switch label { font-size:12px; font-weight:700; color:#cbd5e1; cursor:pointer; }
.ast_ev_actions { display:flex; gap:10px; flex-wrap:wrap; margin-top:14px; }
.ast_ev_btn { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:8px 16px; font-size:11.5px; font-weight:700; cursor:pointer; text-transform:uppercase; letter-spacing:.5px; transition:.2s ease; }
.ast_ev_btn:hover { box-shadow:0 0 16px rgba(0,224,255,.5); transform:translateY(-1px); }
.ast_ev_btn_red { background:linear-gradient(180deg,#b91c1c,#ef4444); border-color:#f87171; }
.ast_ev_btn_gray { background:linear-gradient(180deg,#475569,#64748b); border-color:#94a3b8; }
.ast_ev_state { background:rgba(0,0,0,.3); border:1px dashed #26334d; border-radius:8px; padding:10px 14px; margin-bottom:14px; font-size:12px; line-height:1.7; }
.ast_ev_state b { color:#fff; }
.ast_ev_state .ok { color:#4aff88; } .ast_ev_state .ko { color:#94a3b8; }
.ast_ev_table { width:100%; border-collapse:collapse; margin-top:10px; font-size:12px; }
.ast_ev_table th { background:rgba(56,189,248,.12); color:#7dd3fc; padding:7px 9px; border-bottom:1px solid #26334d; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.8px; }
.ast_ev_table td { padding:7px 9px; border-bottom:1px solid rgba(38,51,77,.6); }
.ast_ev_pill { font-size:10px; font-weight:800; padding:2px 9px; border-radius:10px; text-transform:uppercase; }
.ast_ev_pill_red { background:rgba(239,68,68,.15); color:#f87171; border:1px solid #f87171; }
.ast_ev_pill_green { background:rgba(74,255,136,.15); color:#4aff88; border:1px solid #4aff88; }
.ast_ev_pill_yellow { background:rgba(255,193,7,.15); color:#fbbf24; border:1px solid #fbbf24; }
.ast_ev_form_inline { display:inline; }
</style>

<div class="ast_ev_wrap">

    {* ============ CABECERA ============ *}
    <div class="ast_ev_header">
        <div>
            <div class="ast_ev_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="15.5" cy="15.5" r="4.5"/><path d="M12 12 3 3"/><path d="M10 15H6M12.5 18.5 10 21M15 11V7M18 9l3-3"/></svg> Eventos de Asteroide</div>
            <div class="ast_ev_sub">Evento 1: Asteroide Gigante (cada N días) · Evento 2: PVE con flota NPC (zona PVE) — independientes entre sí</div>
        </div>
    </div>

    {if $message}<div class="ast_ev_msg ast_ev_ok">{$message}</div>{/if}
    {if $error}<div class="ast_ev_msg ast_ev_err">{$error}</div>{/if}

    {* ==================================================== *}
    {* ============ EVENTO 1: ASTEROIDE GIGANTE =========== *}
    {* ==================================================== *}
    <div class="ast_ev_panel">
        <div class="ast_ev_panel_h">
            <span class="ast_ev_badge ast_ev_badge_g">Evento 1</span>
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 20 3 13l4-6 6-4 8 6-2 11z"/><path d="m9 9 3 4"/></svg> Asteroide Gigante Automático</h2>
            <span style="flex:1"></span>
            {if $giant_cfg.enabled == 1}
                <span class="ast_ev_status ast_ev_on">Activado</span>
            {else}
                <span class="ast_ev_status ast_ev_off">Desactivado</span>
            {/if}
        </div>

        <div class="ast_ev_state">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 3h6l1 7 2 2v2H6v-2l2-2z"/></svg> <b>Estado actual:</b>
            {if $giant_active}
                <span class="ok">Asteroide ACTIVO en [{$giant_active.galaxy}:{$giant_active.system}:{$giant_active.planet}]</span> —
                expira el {$giant_active.expires_at|date_format:"%d/%m/%Y %H:%M"} —
                {if $giant_active.claimed_by > 0}primer reclamador: usuario #{$giant_active.claimed_by}{else}sin reclamador todavía{/if} —
                metal {$giant_active.metal|number} · cristal {$giant_active.crystal|number} · deuterio {$giant_active.deuterium|number}
                {if $giant_active.drop_type} · drop {$giant_active.drop_type} x{$giant_active.drop_amount} pendiente{/if}
            {else}
                <span class="ko">No hay asteroide gigante en el mapa</span> —
                próximo programado: <b>{$next_giant_str}</b>
                {if $giant_cfg.last_spawn_at > 0} (último generado: {$giant_cfg.last_spawn_at|date_format:"%d/%m/%Y %H:%M"}){/if}
            {/if}
            <br>Cron diferido cada 5 min (igual que los asteroides normales). Bypass manual: <b>?force_ast_cron=1</b> en cualquier página del juego.
        </div>

        <form method="post">
            <input type="hidden" name="action" value="save_giant">
            <div class="ast_ev_grid">
                <div class="ast_ev_field ast_ev_switch">
                    <input type="checkbox" id="g_enabled" name="g_enabled" {if $giant_cfg.enabled == 1}checked{/if} style="transform:scale(1.4)">
                    <label for="g_enabled">Evento 1 ACTIVADO (cron automático)</label>
                </div>
                <div class="ast_ev_field">
                    <label>Cada cuántos días sale</label>
                    <input type="number" name="g_interval_days" value="{$giant_cfg.interval_days|default:16}" min="1" max="365">
                    <div class="ast_ev_hint">El servidor tiene 16 días por defecto. Tras recolectarse o expirar, cuenta N días más.</div>
                </div>
                <div class="ast_ev_field">
                    <label>Días que dura en el mapa</label>
                    <input type="number" name="g_duration_days" value="{$giant_cfg.duration_days|default:7}" min="1" max="30">
                    <div class="ast_ev_hint">Si nadie lo agota, expira y desaparece.</div>
                </div>
                <div class="ast_ev_field">
                    <label>Metal mínimo</label>
                    <input type="number" name="g_min_metal" value="{$giant_cfg.min_metal|default:5000000}" min="0">
                </div>
                <div class="ast_ev_field">
                    <label>Metal máximo</label>
                    <input type="number" name="g_max_metal" value="{$giant_cfg.max_metal|default:50000000}" min="0">
                </div>
                <div class="ast_ev_field">
                    <label>Cristal (% del metal: mínimo)</label>
                    <input type="number" name="g_crystal_min" value="{$giant_cfg.crystal_pct_min|default:60}" min="0" max="100">
                </div>
                <div class="ast_ev_field">
                    <label>Cristal (% del metal: máximo)</label>
                    <input type="number" name="g_crystal_max" value="{$giant_cfg.crystal_pct_max|default:90}" min="0" max="100">
                </div>
                <div class="ast_ev_field">
                    <label>Deuterio (% del metal: mínimo)</label>
                    <input type="number" name="g_deut_min" value="{$giant_cfg.deut_pct_min|default:20}" min="0" max="100">
                </div>
                <div class="ast_ev_field">
                    <label>Deuterio (% del metal: máximo)</label>
                    <input type="number" name="g_deut_max" value="{$giant_cfg.deut_pct_max|default:40}" min="0" max="100">
                </div>
                <div class="ast_ev_field">
                    <label>Bonus extra (%)</label>
                    <input type="number" name="g_bonus" value="{$giant_cfg.bonus_percent|default:50}" min="0" max="500">
                    <div class="ast_ev_hint">Se añade gratis sobre lo que recoja cada flota (+50% por defecto).</div>
                </div>
                <div class="ast_ev_field">
                    <label>Prob. de DROP único (%)</label>
                    <input type="number" name="g_drop_chance" value="{$giant_cfg.drop_chance|default:25}" min="0" max="100">
                    <div class="ast_ev_hint">El drop (Norio o Germanio) se lo lleva el PRIMER reclamador.</div>
                </div>
                <div class="ast_ev_field">
                    <label>Drop: cantidad mínima</label>
                    <input type="number" name="g_drop_min" value="{$giant_cfg.drop_min|default:100}" min="0">
                </div>
                <div class="ast_ev_field">
                    <label>Drop: cantidad máxima</label>
                    <input type="number" name="g_drop_max" value="{$giant_cfg.drop_max|default:1000}" min="0">
                </div>
            </div>
            <div class="ast_ev_actions">
                <button type="submit" class="ast_ev_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg> Guardar Evento 1</button>
            </div>
        </form>

        <div class="ast_ev_actions">
            <form method="post" class="ast_ev_form_inline">
                <input type="hidden" name="action" value="spawn_giant">
                <button type="submit" class="ast_ev_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 20 3 13l4-6 6-4 8 6-2 11z"/><path d="m9 9 3 4"/></svg> Generar asteroide AHORA</button>
            </form>
            <form method="post" class="ast_ev_form_inline">
                <input type="hidden" name="action" value="clear_giant">
                <button type="submit" class="ast_ev_btn ast_ev_btn_red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18"/><path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M10 11v6M14 11v6"/></svg> Eliminar activo</button>
            </form>
            <form method="post" class="ast_ev_form_inline">
                <input type="hidden" name="action" value="reset_giant">
                <button type="submit" class="ast_ev_btn ast_ev_btn_gray"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Salir en el próximo ciclo</button>
            </form>

            {* ASTROIO v2.4.18 — FECHA/HORA EXACTA DE ACTIVACIÓN *}
            <form method="post" class="ast_ev_form_inline" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;width:100%;margin-top:4px;">
                <input type="hidden" name="action" value="schedule_giant">
                <label for="g_datetime" style="font-weight:700;white-space:nowrap;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Activar el día:</label>
                <input type="datetime-local" id="g_datetime" name="g_datetime" value="{$giant_next_input}" style="background:#0f1624;color:#00e0ff;border:1px solid #00ccff;border-radius:6px;padding:6px 8px;font-family:inherit;">
                <button type="submit" class="ast_ev_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg> Fijar fecha de activación</button>
                <span class="ast_ev_hint" style="margin:0;">El asteroide gigante sale SOLO en esa fecha y hora (si ya pasó, sale en ≤5 min). Después sigue el ciclo normal de N días. Guarda también la fecha en el próximo programado de arriba.</span>
            </form>
        </div>
    </div>

    {* ==================================================== *}
    {* ============ EVENTO 2: PVE CON FLota NPC =========== *}
    {* ==================================================== *}
    <div class="ast_ev_panel">
        <div class="ast_ev_panel_h">
            <span class="ast_ev_badge ast_ev_badge_p">Evento 2</span>
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Asteroide PVE — Flota NPC</h2>
            <span style="flex:1"></span>
            {if $pve_cfg.enabled == 1}
                <span class="ast_ev_status ast_ev_on">Activado</span>
            {else}
                <span class="ast_ev_status ast_ev_off">Desactivado</span>
            {/if}
        </div>

        <div class="ast_ev_state">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 3h6l1 7 2 2v2H6v-2l2-2z"/></svg> <b>Estado actual:</b>
            {if $pve_spawns_count > 0}
                <span class="ok">{$pve_spawns_count} asteroide(s) PVE activo(s) en el mapa</span> (máximo configurado: <b>{$pve_cfg.max_simultaneous}</b>)
            {else}
                <span class="ko">No hay asteroides PVE en el mapa</span>
            {/if}
            — próximo ciclo programado: <b>{$next_pve_str}</b>
            <br>Cada asteroide PVE es un planeta fantasma con flota NPC: se ATACA con la misión normal (1) y se RECICLA con la misión de escombros (8) tras derrotar al NPC. Iconos en galaxia: <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> rojo = NPC vivo · <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> amarillo = regenerándose · <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> verde = reciclable.
        </div>

        {if $pve_spawns_count > 0}
        <table class="ast_ev_table">
            <tr>
                <th>#</th><th>Coordenada</th><th>Nivel</th><th>NPC</th><th>Regeneración</th><th>Expira</th><th>Reclamado por</th><th>Botín base</th><th></th>
            </tr>
            {foreach from=$pve_spawns item=row}
            <tr>
                <td>{$row.id}</td>
                <td>[{$row.galaxy}:{$row.system}:{$row.planet}]</td>
                <td>{$row.fleet_level}</td>
                <td>
                    {if $row.npc_status == 'alive'}<span class="ast_ev_pill ast_ev_pill_red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Vivo</span>
                    {elseif $row.npc_status == 'regen'}<span class="ast_ev_pill ast_ev_pill_yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Regenerándose</span>
                    {else}<span class="ast_ev_pill ast_ev_pill_green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Derrotado</span>{/if}
                </td>
                <td>{$row.regen_at_str}</td>
                <td>{$row.expires_at_str}</td>
                <td>{$row.claimed_by_str}</td>
                <td>M {$row.metal|number} · C {$row.crystal|number} · D {$row.deuterium|number}</td>
                <td>
                    <form method="post" class="ast_ev_form_inline">
                        <input type="hidden" name="action" value="delete_pve_spawn">
                        <input type="hidden" name="spawn_id" value="{$row.id}">
                        <button type="submit" class="ast_ev_btn ast_ev_btn_red" style="padding:4px 10px;">Borrar</button>
                    </form>
                </td>
            </tr>
            {/foreach}
        </table>
        {/if}

        <form method="post" style="margin-top:14px;">
            <input type="hidden" name="action" value="save_pve">
            <div class="ast_ev_grid">
                <div class="ast_ev_field ast_ev_switch">
                    <input type="checkbox" id="p_enabled" name="p_enabled" {if $pve_cfg.enabled == 1}checked{/if} style="transform:scale(1.4)">
                    <label for="p_enabled">Evento 2 ACTIVADO (cron automático)</label>
                </div>
                <div class="ast_ev_field">
                    <label>Cada cuántos días rellena el mapa</label>
                    <input type="number" name="p_interval_days" value="{$pve_cfg.interval_days|default:3}" min="1" max="365">
                </div>
                <div class="ast_ev_field">
                    <label>Horas que dura en el mapa</label>
                    <input type="number" name="p_duration_hours" value="{$pve_cfg.duration_hours|default:48}" min="1" max="720">
                </div>
                <div class="ast_ev_field">
                    <label>Cantidad simultánea (máximo)</label>
                    <input type="number" name="p_max_simultaneous" value="{$pve_cfg.max_simultaneous|default:3}" min="1" max="10">
                </div>
                <div class="ast_ev_field">
                    <label>Galaxias PVE (separadas por coma)</label>
                    <input type="text" name="p_galaxies" value="{$pve_cfg.pve_galaxies|default:'5,6'}">
                    <div class="ast_ev_hint">Vacío = puede salir en cualquier galaxia del universo.</div>
                </div>
                <div class="ast_ev_field">
                    <label>Núcleo: metal mínimo</label>
                    <input type="number" name="p_min_metal" value="{$pve_cfg.min_metal|default:10000000}" min="0">
                </div>
                <div class="ast_ev_field">
                    <label>Núcleo: metal máximo</label>
                    <input type="number" name="p_max_metal" value="{$pve_cfg.max_metal|default:80000000}" min="0">
                    <div class="ast_ev_hint">El cristal sale del 60–90% y hay botín en deuterio al reclamar.</div>
                </div>
                <div class="ast_ev_field">
                    <label>Bonus del primer reciclador (%)</label>
                    <input type="number" name="p_bonus" value="{$pve_cfg.bonus_percent|default:100}" min="0" max="500">
                </div>
                <div class="ast_ev_field ast_ev_switch">
                    <input type="checkbox" id="p_guaranteed_drop" name="p_guaranteed_drop" {if $pve_cfg.guaranteed_drop == 1}checked{/if} style="transform:scale(1.4)">
                    <label for="p_guaranteed_drop">Contenedor GARANTIZADO al primer reciclador</label>
                </div>
                <div class="ast_ev_field">
                    <label>Regeneración NPC: horas</label>
                    <input type="number" name="p_regen_hours" value="{$pve_cfg.npc_regen_hours|default:2}" min="0" max="72">
                </div>
                <div class="ast_ev_field">
                    <label>Regeneración NPC: % de flota</label>
                    <input type="number" name="p_regen_percent" value="{$pve_cfg.npc_regen_percent|default:50}" min="0" max="100">
                </div>
                <div class="ast_ev_field">
                    <label>Tecnología NPC: Armas</label>
                    <input type="number" name="p_tech_attack" value="{$pve_cfg.npc_tech_attack|default:8}" min="0" max="50">
                </div>
                <div class="ast_ev_field">
                    <label>Tecnología NPC: Escudos</label>
                    <input type="number" name="p_tech_shield" value="{$pve_cfg.npc_tech_shield|default:8}" min="0" max="50">
                </div>
                <div class="ast_ev_field">
                    <label>Tecnología NPC: Blindaje</label>
                    <input type="number" name="p_tech_armor" value="{$pve_cfg.npc_tech_armor|default:8}" min="0" max="50">
                </div>
                <div class="ast_ev_field wide">
                    <label>Flota NPC — nivel FÁCIL (idUnidad:cantidad; idUnidad:cantidad; …)</label>
                    <textarea name="p_fleet_easy">{$pve_cfg.fleet_easy|default:'204:500;205:200;206:100'}</textarea>
                    <div class="ast_ev_hint">IDs: 204 cazador ligero · 205 cazador pesado · 206 crucero · 207 nave de batalla · 211 bombardero · 213 destructor · 214 estrella de la muerte · 215 acorazado · 222 Titan Estelar · 223 Coloso de Guerra · 224 Acorazado de Élite · 225 Fragata Pesada · 401–418 defensas (415 Torreta de Riel · 416 Cañón de Antimateria · 417 Bastión Estelar · 418 Escudo Deflector).</div>
                </div>
                <div class="ast_ev_field wide">
                    <label>Flota NPC — nivel MEDIO</label>
                    <textarea name="p_fleet_medium">{$pve_cfg.fleet_medium|default:'204:1500;205:800;206:400;207:100'}</textarea>
                </div>
                <div class="ast_ev_field wide">
                    <label>Flota NPC — nivel DIFÍCIL</label>
                    <textarea name="p_fleet_hard">{$pve_cfg.fleet_hard|default:'204:5000;205:2500;206:1500;207:500;215:200;213:100'}</textarea>
                </div>
            </div>
            <div class="ast_ev_actions">
                <button type="submit" class="ast_ev_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg> Guardar Evento 2</button>
            </div>
        </form>

        <div class="ast_ev_actions">
            <form method="post" class="ast_ev_form_inline">
                <input type="hidden" name="action" value="spawn_pve">
                <button type="submit" class="ast_ev_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Rellenar asteroides PVE AHORA</button>
            </form>
            <form method="post" class="ast_ev_form_inline">
                <input type="hidden" name="action" value="reset_pve">
                <button type="submit" class="ast_ev_btn ast_ev_btn_gray"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Rellenar en el próximo ciclo</button>
            </form>

            {* ASTROIO v2.4.18 — FECHA/HORA EXACTA DE ACTIVACIÓN *}
            <form method="post" class="ast_ev_form_inline" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;width:100%;margin-top:4px;">
                <input type="hidden" name="action" value="schedule_pve">
                <label for="p_datetime" style="font-weight:700;white-space:nowrap;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Rellenar el día:</label>
                <input type="datetime-local" id="p_datetime" name="p_datetime" value="{$pve_next_input}" style="background:#0f1624;color:#00e0ff;border:1px solid #00ccff;border-radius:6px;padding:6px 8px;font-family:inherit;">
                <button type="submit" class="ast_ev_btn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg> Fijar fecha de activación</button>
                <span class="ast_ev_hint" style="margin:0;">La zona PVE se rellena SOLO en esa fecha y hora (si ya pasó, en ≤5 min). Después sigue el ciclo normal de N días.</span>
            </form>
        </div>
    </div>

</div>

{include file="overall_footer.tpl"}
