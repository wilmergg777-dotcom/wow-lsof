{* ══════════════════════════════════════════════════════════════
   ASTROIO v2.4.30 — PANEL DE SOPORTE UNIFICADO (ADMIN)
   Prefijo CSS: .astrosupa_
   Un solo panel con 3 pestañas que carga las gestiones REALES:
    Tickets → admin.php?page=support
   Bugs → admin.php?page=bugreportadmin
   Sugerencias → admin.php?page=sugerenciaadmin
   - Estética glassmorphism (misma que bugreportAdminPage)
   - Pestañas: sin JS (links) + mejora progresiva con JS (sin recargar)
   - Iframes con carga perezosa (solo al visitar la pestaña)
    CRÍTICO: overall_header/footer del admin intactos
    CRÍTICO: las gestiones internas NO se modifican (100% probadas)
   ══════════════════════════════════════════════════════════════ *}

{literal}
<style>
/* ====== Variables (mismas del panel de bugs) ====== */
:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(15, 23, 42, 0.75);
    --bg-card-solid: rgba(15, 23, 42, 0.85);
    --bg-inner:      rgba(0, 0, 0, 0.35);
    --border-color:  #1e293b;
    --text-main:     #cbd5e1;
    --text-muted:    #94a3b8;
    --text-title:    #ffffff;
    --accent-cyan:   #00e0ff;
    --accent-gold:   #ffaa33;
    --accent-purple: #a78bfa;
    --accent-green:  #4aff88;
    --accent-red:    #ff4488;
}

body { background: linear-gradient(180deg, #0f1624 0%, #1a2332 100%) !important; }

.astrosupa_wrap {
    max-width: 1400px;
    margin: 0 auto;
    padding: 15px;
    color: var(--text-main);
    font-family: 'Segoe UI', Tahoma, sans-serif;
    box-sizing: border-box;
}

/* ====== Cabecera ====== */
.astrosupa_header {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 18px 25px;
    margin-bottom: 15px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
}
.astrosupa_header_left { display: flex; align-items: center; gap: 14px; }
.astrosupa_icon {
    width: 52px; height: 52px;
    display: flex; align-items: center; justify-content: center;
    font-size: 26px;
    background: rgba(0, 224, 255, 0.08);
    border: 1px solid rgba(0, 224, 255, 0.4);
    border-radius: 12px;
    box-shadow: 0 0 14px rgba(0,224,255,.25);
    flex-shrink: 0;
}
.astrosupa_title {
    font-size: 21px;
    font-weight: 700;
    color: #fff;
    letter-spacing: 1px;
    text-shadow: 0 0 14px rgba(0, 224, 255, 0.45);
    margin: 0;
}
.astrosupa_subtitle {
    font-size: 11.5px;
    color: var(--text-muted);
    font-style: italic;
    margin-top: 3px;
}
.astrosupa_total_pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    padding: 9px 16px;
    font-size: 12px;
    color: var(--text-muted);
    white-space: nowrap;
}
.astrosupa_total_pill b { color: #fff; font-size: 16px; }
.astrosupa_total_pill .nuevo {
    display: inline-flex; align-items: center; justify-content: center;
    min-width: 26px; height: 22px;
    padding: 0 8px;
    border-radius: 11px;
    background: rgba(255, 68, 136, 0.15);
    border: 1px solid rgba(255, 68, 136, 0.55);
    color: #ff88b0;
    font-weight: 700;
    font-size: 12px;
}

/* ====== Stats por sistema ====== */
.astrosupa_stats {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 15px;
}
.astrosupa_stat {
    flex: 1;
    min-width: 220px;
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 14px 16px;
    text-decoration: none;
    transition: all .25s ease;
    cursor: pointer;
    position: relative;
    overflow: hidden;
}
.astrosupa_stat:hover {
    transform: translateY(-3px);
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
}
.astrosupa_stat.tickets:hover { border-color: rgba(0, 224, 255, 0.6); }
.astrosupa_stat.bugs:hover    { border-color: rgba(255, 170, 51, 0.6); }
.astrosupa_stat.sugerencias:hover { border-color: rgba(167, 139, 250, 0.6); }
.astrosupa_stat_top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
}
.astrosupa_stat_nombre {
    font-size: 13px;
    font-weight: 700;
    color: #fff;
    letter-spacing: .5px;
    text-transform: uppercase;
    display: flex;
    align-items: center;
    gap: 8px;
}
.astrosupa_stat.tickets .astrosupa_stat_nombre { color: #00e0ff; }
.astrosupa_stat.bugs .astrosupa_stat_nombre    { color: #ffaa33; }
.astrosupa_stat.sugerencias .astrosupa_stat_nombre { color: #a78bfa; }
.astrosupa_stat_emoji {
    font-size: 20px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid var(--border-color);
    border-radius: 9px;
    width: 36px; height: 36px;
    display: flex; align-items: center; justify-content: center;
}
.astrosupa_stat_datos {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}
.astrosupa_chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid var(--border-color);
    border-radius: 9px;
    padding: 6px 11px;
    font-size: 11.5px;
    color: var(--text-main);
}
.astrosupa_chip b { color: #fff; font-size: 14px; }
.astrosupa_chip.alerta {
    border-color: rgba(255, 68, 136, 0.5);
    background: rgba(255, 68, 136, 0.08);
}
.astrosupa_chip.alerta b { color: #ff88b0; }
.astrosupa_chip.ok b { color: #7dffab; }

/* ====== Pestañas ====== */
.astrosupa_tabs {
    display: flex;
    gap: 8px;
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 8px;
    margin-bottom: 15px;
    flex-wrap: wrap;
}
.astrosupa_tab {
    flex: 1;
    min-width: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 11px 14px;
    border-radius: 9px;
    border: 1px solid transparent;
    color: var(--text-muted);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: .5px;
    text-transform: uppercase;
    text-decoration: none;
    transition: all .25s ease;
    position: relative;
}
.astrosupa_tab:hover { color: #fff; background: rgba(0,224,255,.06); border-color: rgba(0,224,255,.25); }
.astrosupa_tab.activo {
    color: #fff;
    background: rgba(0, 224, 255, 0.1);
    border-color: rgba(0, 224, 255, 0.55);
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.25);
}
.astrosupa_tab.acc-oro.activo {
    background: rgba(255, 170, 51, 0.1);
    border-color: rgba(255, 170, 51, 0.55);
    box-shadow: 0 0 14px rgba(255, 170, 51, 0.25);
}
.astrosupa_tab.acc-violeta.activo {
    background: rgba(167, 139, 250, 0.12);
    border-color: rgba(167, 139, 250, 0.55);
    box-shadow: 0 0 14px rgba(167, 139, 250, 0.3);
}
.astrosupa_tab_badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 24px;
    padding: 1px 8px;
    border-radius: 10px;
    font-size: 11px;
    background: rgba(0, 0, 0, 0.45);
    border: 1px solid var(--border-color);
    color: var(--text-main);
}
.astrosupa_tab_badge.hot {
    background: rgba(255, 68, 136, 0.18);
    border-color: rgba(255, 68, 136, 0.6);
    color: #ff88b0;
}

/* ====== Zona de gestión (iframes) ====== */
.astrosupa_gestion {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    padding: 10px;
}
.astrosupa_frame_zone { position: relative; }
.astrosupa_iframe {
    display: block;
    width: 100%;
    height: 78vh;
    min-height: 560px;
    border: 1px solid var(--border-color);
    border-radius: 10px;
    background: rgba(0, 0, 0, 0.25);
    box-sizing: border-box;
}
.astrosupa_iframe.oculto { display: none; }
.astrosupa_nota {
    margin-top: 10px;
    font-size: 11px;
    color: var(--text-muted);
    text-align: center;
}
.astrosupa_nota a { color: #00e0ff; }
</style>
{/literal}

{include file="overall_header.tpl"}

<div class="astrosupa_wrap">

    <!-- ══════════ CABECERA ══════════ -->
    <div class="astrosupa_header">
        <div class="astrosupa_header_left">
            <div class="astrosupa_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/><path d="m3 3 4 4"/></svg></div>
            <div>
                <h1 class="astrosupa_title">Centro de Soporte — Gestión Unificada</h1>
                <div class="astrosupa_subtitle">Tickets · Reportes de Bug · Sugerencias, todo junto en un solo panel</div>
            </div>
        </div>
        <div class="astrosupa_total_pill">
            Pendientes de atención
            <span class="nuevo">{if $astrosupa_total > 0}{$astrosupa_total}{else}0{/if}</span>
        </div>
    </div>

    <!-- ══════════ STATS POR SISTEMA ══════════ -->
    <div class="astrosupa_stats">
        <a class="astrosupa_stat tickets" href="?page=soporteadmin&amp;tab=tickets" onclick="return astrosupaTab('tickets');">
            <div class="astrosupa_stat_top">
                <span class="astrosupa_stat_nombre"><span class="astrosupa_stat_emoji"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/><path d="m3 3 4 4"/></svg></span> Tickets</span>
            </div>
            <div class="astrosupa_stat_datos">
                <span class="astrosupa_chip {if $astrosupa_tickets_nuevos > 0}alerta{/if}"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#eab308"/></svg> Nuevos: <b>{$astrosupa_tickets_nuevos}</b></span>
                <span class="astrosupa_chip ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> Activos: <b>{$astrosupa_tickets_activos}</b></span>
            </div>
        </a>
        <a class="astrosupa_stat bugs" href="?page=soporteadmin&amp;tab=bugs" onclick="return astrosupaTab('bugs');">
            <div class="astrosupa_stat_top">
                <span class="astrosupa_stat_nombre"><span class="astrosupa_stat_emoji"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V4M9 5.5A3 3 0 0 1 15 5.5"/><path d="M8 10H4M8 14H3M8 18h-4M16 10h4M16 14h5M16 18h4"/></svg></span> Bugs</span>
            </div>
            <div class="astrosupa_stat_datos">
                <span class="astrosupa_chip {if $astrosupa_bugs_pendientes > 0}alerta{/if}"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#eab308"/></svg> Pendientes: <b>{$astrosupa_bugs_pendientes}</b></span>
                <span class="astrosupa_chip ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/></svg> En proceso: <b>{$astrosupa_bugs_activos}</b></span>
            </div>
        </a>
        <a class="astrosupa_stat sugerencias" href="?page=soporteadmin&amp;tab=sugerencias" onclick="return astrosupaTab('sugerencias');">
            <div class="astrosupa_stat_top">
                <span class="astrosupa_stat_nombre"><span class="astrosupa_stat_emoji"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg></span> Sugerencias</span>
            </div>
            <div class="astrosupa_stat_datos">
                <span class="astrosupa_chip {if $astrosupa_suger_pendientes > 0}alerta{/if}"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#eab308"/></svg> En votación: <b>{$astrosupa_suger_pendientes}</b></span>
                <span class="astrosupa_chip ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Aceptadas: <b>{$astrosupa_suger_activas}</b></span>
            </div>
        </a>
    </div>

    <!-- ══════════ PESTAÑAS ══════════ -->
    <div class="astrosupa_tabs">
        <a class="astrosupa_tab {if $astrosupa_tab == 'tickets'}activo{/if}" id="astrosupa_tablink_tickets"
           href="?page=soporteadmin&amp;tab=tickets" onclick="return astrosupaTab('tickets');">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/><path d="m3 3 4 4"/></svg> Tickets
            <span class="astrosupa_tab_badge {if $astrosupa_tickets_nuevos > 0}hot{/if}">{$astrosupa_tickets_nuevos}</span>
        </a>
        <a class="astrosupa_tab acc-oro {if $astrosupa_tab == 'bugs'}activo{/if}" id="astrosupa_tablink_bugs"
           href="?page=soporteadmin&amp;tab=bugs" onclick="return astrosupaTab('bugs');">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V4M9 5.5A3 3 0 0 1 15 5.5"/><path d="M8 10H4M8 14H3M8 18h-4M16 10h4M16 14h5M16 18h4"/></svg> Bugs
            <span class="astrosupa_tab_badge {if $astrosupa_bugs_pendientes > 0}hot{/if}">{$astrosupa_bugs_pendientes}</span>
        </a>
        <a class="astrosupa_tab acc-violeta {if $astrosupa_tab == 'sugerencias'}activo{/if}" id="astrosupa_tablink_sugerencias"
           href="?page=soporteadmin&amp;tab=sugerencias" onclick="return astrosupaTab('sugerencias');">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Sugerencias
            <span class="astrosupa_tab_badge {if $astrosupa_suger_pendientes > 0}hot{/if}">{$astrosupa_suger_pendientes}</span>
        </a>
    </div>

    <!-- ══════════ GESTIÓN REAL (iframes con carga perezosa) ══════════ -->
    <div class="astrosupa_gestion">
        <div class="astrosupa_frame_zone">

            <iframe id="astrosupa_frame_tickets" class="astrosupa_iframe {if $astrosupa_tab != 'tickets'}oculto{/if}"
                    data-src="{$astrosupa_tab_urls.tickets}"
                    {if $astrosupa_tab == 'tickets'}src="{$astrosupa_tab_urls.tickets}"{/if}
                    title="Gestión de Tickets"></iframe>

            <iframe id="astrosupa_frame_bugs" class="astrosupa_iframe {if $astrosupa_tab != 'bugs'}oculto{/if}"
                    data-src="{$astrosupa_tab_urls.bugs}"
                    {if $astrosupa_tab == 'bugs'}src="{$astrosupa_tab_urls.bugs}"{/if}
                    title="Gestión de Bugs"></iframe>

            <iframe id="astrosupa_frame_sugerencias" class="astrosupa_iframe {if $astrosupa_tab != 'sugerencias'}oculto{/if}"
                    data-src="{$astrosupa_tab_urls.sugerencias}"
                    {if $astrosupa_tab == 'sugerencias'}src="{$astrosupa_tab_urls.sugerencias}"{/if}
                    title="Gestión de Sugerencias"></iframe>

        </div>
        <div class="astrosupa_nota">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Cada pestaña carga la gestión real del sistema. También puedes abrirla aparte:
            <a href="{$astrosupa_tab_urls.tickets}" target="_blank">Tickets</a> ·
            <a href="{$astrosupa_tab_urls.bugs}" target="_blank">Bugs</a> ·
            <a href="{$astrosupa_tab_urls.sugerencias}" target="_blank">Sugerencias</a>
        </div>
    </div>

</div>

{literal}
<script>
/* ASTROIO v2.4.30 — Cambio de pestaña sin recargar (mejora progresiva).
   Si JS está desactivado, los links hacen navegación normal igualmente. */
function astrosupaTab(tab) {
    var frames = ['tickets', 'bugs', 'sugerencias'];
    for (var i = 0; i < frames.length; i++) {
        var f  = frames[i];
        var el = document.getElementById('astrosupa_frame_' + f);
        var lk = document.getElementById('astrosupa_tablink_' + f);
        if (!el) continue;
        /* Carga perezosa: solo se carga la primera vez que se visita */
        if (f === tab && !el.getAttribute('src')) {
            var src = el.getAttribute('data-src');
            if (src) { el.setAttribute('src', src); }
        }
        if (el) { el.className = 'astrosupa_iframe' + (f === tab ? '' : ' oculto'); }
        if (lk) { lk.className = lk.className.replace(/ ?activo/g, '') + (f === tab ? ' activo' : ''); }
    }
    return false; /* anula la navegación si JS está activo */
}
</script>
{/literal}

{include file="overall_footer.tpl"}
