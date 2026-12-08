{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/adm/pvpAdminPage.tpl === *}
{literal}
<style>
/* === ASTROIO v3.0 === */
h1, h2, h3, h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
a { color:#00e0ff; text-decoration:none; transition:.2s ease }
a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
table tr:hover td { background:rgba(0,224,255,.04) }
input[type=text], input[type=password], input[type=email], input[type=number], input[type=date], select, textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
input[type=text]:focus, input[type=password]:focus, input[type=email]:focus, input[type=number]:focus, select:focus, textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
textarea { width:100%; resize:vertical; font-family:inherit }
button, input[type=submit], input[type=button] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
button:hover, input[type=submit]:hover, input[type=button]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }
button:active, input[type=submit]:active, input[type=button]:active { transform:translateY(0) }
input[type=reset] { background:linear-gradient(180deg,#444,#666); border-color:#888 }
select option { background:#0f172a; color:#cbd5e1 }
.globalWarning { background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.45); color:#fecaca; border-radius:10px; padding:8px 14px; text-align:center }
@media (max-width:760px) { { padding:6px; overflow-x:auto } table { font-size:11px } table th, table td { padding:5px 7px } }
</style>
{/literal}

{include file="overall_header.tpl"}

<style>
/* ═══════════════════════════════════════════════════════════
   AstroIO — Panel Admin PvP
   v3.1 — Doble Riel (NTX-20 / UNTX-20)
   Prefijo: pvpAdmin*

   FIX v3.1:
     - Añadidos boxes de desglose por riel en stats
     - Tablas de arenas/torneos muestran pool_ntx20 y pool_untx20
     - Textos de "NTX-20" hardcodeado reemplazados por "su riel"
     - Form de refund ahora es "saldo" (auto-detecta riel)
     - Labels de precios clarifican que son BASE NTX-20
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

/* ─── RESET GLOBAL ──────────────────────────────────────── */
.pvpAdminWrap *,
.pvpAdminWrap *::before,
.pvpAdminWrap *::after {
    box-sizing: border-box;
}

/* ─── FONDO DEL BODY ADMIN ──────────────────────────────── */
body#menu {
    background: linear-gradient(180deg, #1a0d0d 0%, #1a2332 100%) !important;
}

/* ─── WRAPPER ───────────────────────────────────────────── */
.pvpAdminWrap {
    max-width: 1100px;
    margin: 0 auto;
    padding: 12px;
    color: #c8d6e5;
    font-family: 'Segoe UI', Roboto, sans-serif;
    font-size: 12px;
}

.pvpAdminWrap h1 {
    color: #ff8888;
    font-size: 18px;
    margin: 0 0 6px 0;
    text-shadow: 0 0 12px rgba(239, 68, 68, 0.5);
    letter-spacing: 0.5px;
}

.pvpAdminWrap .pvpSub {
    color: #8899aa;
    font-size: 11px;
    margin-bottom: 12px;
}

/* ─── PESTAÑAS ──────────────────────────────────────────── */
.pvpTabs {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(255, 50, 50, 0.2);
}

.pvpTab {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 600;
    border-radius: 6px;
    text-decoration: none;
    color: #8899aa;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(120, 120, 120, 0.2);
    transition: all 0.2s ease;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}

.pvpTab:hover {
    color: #ffffff;
    background: rgba(255, 80, 80, 0.1);
    border-color: rgba(255, 100, 100, 0.4);
    transform: translateY(-1px);
}

.pvpTab.active {
    color: #ffffff;
    background: linear-gradient(135deg, #cc2222, #ff6666);
    border-color: #ff6666;
    box-shadow: 0 0 12px rgba(255, 50, 50, 0.4);
}

.pvpTab.tab-yellow.active {
    background: linear-gradient(135deg, #cc9900, #ffcc33);
    color: #111;
    border-color: #ffdd88;
    box-shadow: 0 0 12px rgba(255, 200, 50, 0.4);
}

.pvpTab.tab-blue.active {
    background: linear-gradient(135deg, #0066cc, #0099ff);
    border-color: #00ccff;
    box-shadow: 0 0 12px rgba(0, 200, 255, 0.4);
}

.pvpTab.tab-green.active {
    background: linear-gradient(135deg, #008844, #00cc66);
    border-color: #66ff99;
    box-shadow: 0 0 12px rgba(0, 200, 100, 0.4);
}

.pvpTab.tab-cyan.active {
    background: linear-gradient(135deg, #008888, #00dddd);
    border-color: #88ffff;
    box-shadow: 0 0 12px rgba(0, 200, 200, 0.4);
}

/* ─── TARJETAS ──────────────────────────────────────────── */
.pvpCard {
    background: rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid rgba(255, 80, 80, 0.25);
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 10px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
}

.pvpCard.red    { border-color: rgba(255, 80, 80, 0.35); }
.pvpCard.yellow { border-color: rgba(255, 200, 50, 0.35); }
.pvpCard.blue   { border-color: rgba(0, 200, 255, 0.35); }
.pvpCard.green  { border-color: rgba(0, 200, 100, 0.35); }
.pvpCard.cyan   { border-color: rgba(0, 220, 220, 0.35); }

.pvpCard h2 {
    font-size: 13px;
    margin: 0 0 10px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.pvpCard h2.red    { color: #ff8888; }
.pvpCard h2.yellow { color: #ffdd88; }
.pvpCard h2.blue   { color: #88ddff; }
.pvpCard h2.green  { color: #88ffbb; }
.pvpCard h2.cyan   { color: #88ffff; }

/* ─── STATS GRID ────────────────────────────────────────── */
.pvpStatsGrid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 8px;
    margin-bottom: 12px;
}

.pvpStatBox {
    background: rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid rgba(255, 80, 80, 0.3);
    border-radius: 6px;
    padding: 10px;
    text-align: center;
    transition: 0.25s ease;
    min-width: 0;
    overflow: hidden;
}
.pvpStatBox:hover {
    transform: translateY(-2px);
}

.pvpStatBox.red    { border-color: rgba(255, 80, 80, 0.35); }
.pvpStatBox.yellow { border-color: rgba(255, 200, 50, 0.35); }
.pvpStatBox.green  { border-color: rgba(0, 255, 130, 0.35); }
.pvpStatBox.blue   { border-color: rgba(0, 200, 255, 0.35); }
.pvpStatBox.cyan   { border-color: rgba(0, 220, 220, 0.35); }

.pvpStatLabel {
    font-size: 10px;
    color: #8899aa;
    margin-bottom: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.pvpStatValue {
    font-size: 18px;
    font-weight: bold;
    font-family: 'Courier New', monospace;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.pvpStatBox.red    .pvpStatValue { color: #ff8888; text-shadow: 0 0 8px rgba(239, 68, 68, 0.4); }
.pvpStatBox.yellow .pvpStatValue { color: #ffdd88; text-shadow: 0 0 8px rgba(251, 191, 36, 0.4); }
.pvpStatBox.green  .pvpStatValue { color: #88ffbb; text-shadow: 0 0 8px rgba(74, 255, 136, 0.4); }
.pvpStatBox.blue   .pvpStatValue { color: #88ddff; text-shadow: 0 0 8px rgba(100, 200, 255, 0.4); }
.pvpStatBox.cyan   .pvpStatValue { color: #88ffff; text-shadow: 0 0 8px rgba(136, 255, 255, 0.4); }

/* ─── INPUTS ────────────────────────────────────────────── */
.pvpInput {
    width: 100%;
    margin-top: 4px;
    padding: 6px 8px;
    background: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(255, 80, 80, 0.3);
    color: #ffffff;
    border-radius: 5px;
    font-size: 12px;
    font-family: 'Courier New', monospace;
    box-sizing: border-box;
    outline: none;
    transition: 0.25s ease;
}

.pvpInput.yellow { border-color: rgba(255, 200, 50, 0.4); }
.pvpInput.blue   { border-color: rgba(0, 200, 255, 0.4); }
.pvpInput.green  { border-color: rgba(0, 200, 100, 0.4); }

.pvpInput:focus {
    outline: none;
    border-color: #ff6666;
    box-shadow: 0 0 8px rgba(255, 80, 80, 0.4);
    background: rgba(0, 0, 0, 0.65);
}

.pvpLabel {
    font-size: 11px;
    color: #aabbcc;
    display: block;
}

/* ─── GRIDS ─────────────────────────────────────────────── */
.pvpGrid2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
.pvpGrid3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.pvpGrid4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }

/* ─── BOTONES ───────────────────────────────────────────── */
.pvpBtn {
    display: inline-block;
    padding: 8px 16px;
    border: none;
    border-radius: 6px;
    font-size: 12px;
    font-weight: bold;
    cursor: pointer;
    text-decoration: none;
    text-align: center;
    transition: all 0.2s ease;
    font-family: inherit;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}

.pvpBtn.red {
    background: linear-gradient(135deg, #cc2222, #ff6666);
    color: #fff;
    box-shadow: 0 3px 10px rgba(255, 50, 50, 0.4);
}
.pvpBtn.red:hover { transform: translateY(-1px); box-shadow: 0 5px 14px rgba(255, 50, 50, 0.6); }

.pvpBtn.yellow {
    background: linear-gradient(135deg, #cc9900, #ffcc33);
    color: #1a1a1a;
    box-shadow: 0 3px 10px rgba(255, 200, 50, 0.4);
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.2);
}
.pvpBtn.yellow:hover { transform: translateY(-1px); box-shadow: 0 5px 14px rgba(255, 200, 50, 0.6); }

.pvpBtn.blue {
    background: linear-gradient(135deg, #0066cc, #0099ff);
    color: #fff;
    box-shadow: 0 3px 10px rgba(0, 170, 255, 0.4);
}
.pvpBtn.blue:hover { transform: translateY(-1px); box-shadow: 0 5px 14px rgba(0, 170, 255, 0.6); }

.pvpBtn.green {
    background: linear-gradient(135deg, #008844, #00cc66);
    color: #fff;
    box-shadow: 0 3px 10px rgba(0, 200, 100, 0.4);
}
.pvpBtn.green:hover { transform: translateY(-1px); box-shadow: 0 5px 14px rgba(0, 200, 100, 0.6); }

.pvpBtn.cyan {
    background: linear-gradient(135deg, #008888, #00dddd);
    color: #fff;
    box-shadow: 0 3px 10px rgba(0, 200, 200, 0.4);
}
.pvpBtn.cyan:hover { transform: translateY(-1px); box-shadow: 0 5px 14px rgba(0, 220, 220, 0.6); }

.pvpBtn.small { padding: 4px 10px; font-size: 10px; }
.pvpBtn.ghost {
    background: rgba(255, 255, 255, 0.05);
    color: #8899aa;
    border: 1px solid rgba(120, 120, 120, 0.3);
}
.pvpBtn.ghost:hover { color: #fff; border-color: #fff; }

/* ─── TABLAS ────────────────────────────────────────────── */
.pvpTable {
    width: 100%;
    border-collapse: collapse;
    font-size: 11px;
    table-layout: fixed;
}

.pvpTable thead th {
    padding: 6px 8px;
    text-align: left;
    color: #ff8888;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    border-bottom: 1px solid rgba(255, 80, 80, 0.25);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.pvpTable thead.yellow th { color: #ffdd88; border-bottom-color: rgba(255, 200, 50, 0.3); }
.pvpTable thead.green th  { color: #88ffbb; border-bottom-color: rgba(0, 200, 100, 0.3); }

.pvpTable tbody td {
    padding: 6px 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    color: #c8d6e5;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.pvpTable tbody tr {
    transition: 0.2s ease;
}
.pvpTable tbody tr:hover { background: rgba(255, 80, 80, 0.04); }

.pvpTable .center { text-align: center; }
.pvpTable .right  { text-align: right; }

/* ─── BADGES ────────────────────────────────────────────── */
.pvpBadge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.3px;
    white-space: nowrap;
}

.pvpBadge.red    { background: rgba(255, 50, 50, 0.25); color: #ff8888; border: 1px solid rgba(255, 80, 80, 0.5); }
.pvpBadge.yellow { background: rgba(255, 200, 50, 0.25); color: #ffee88; border: 1px solid rgba(255, 200, 50, 0.5); }
.pvpBadge.green  { background: rgba(0, 200, 100, 0.2); color: #88ffbb; border: 1px solid rgba(0, 255, 130, 0.5); }
.pvpBadge.blue   { background: rgba(0, 200, 255, 0.2); color: #88ddff; border: 1px solid rgba(0, 200, 255, 0.5); }

/* ─── MENSAJES FLASH ────────────────────────────────────── */
.pvpFlash {
    padding: 10px 14px;
    margin-bottom: 12px;
    border-radius: 8px;
    font-size: 12px;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.pvpFlash.success { background: rgba(0, 200, 100, 0.15); border: 1px solid rgba(0, 255, 130, 0.5); color: #88ffbb; }
.pvpFlash.error   { background: rgba(255, 50, 50, 0.15); border: 1px solid rgba(255, 80, 80, 0.5); color: #ffbbbb; }
.pvpFlash.info    { background: rgba(0, 200, 255, 0.15); border: 1px solid rgba(0, 200, 255, 0.5); color: #88ddff; }

/* ─── ACCIONES CARD ─────────────────────────────────────── */
.pvpActionCard {
    background: linear-gradient(135deg, rgba(60, 15, 15, 0.5), rgba(40, 20, 20, 0.5));
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid rgba(255, 80, 80, 0.35);
    border-left: 3px solid #ff4444;
    border-radius: 8px;
    padding: 14px 16px;
    margin-bottom: 10px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
}

.pvpActionCard h2 {
    color: #ff8888;
    font-size: 13px;
    margin: 0 0 10px 0;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(255, 80, 80, 0.2);
}

.pvpActionCard p {
    font-size: 11px;
    color: #aabbcc;
    margin-bottom: 10px;
    line-height: 1.6;
}

/* ─── UTILIDADES ────────────────────────────────────────── */
.pvpToggle_label {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 10px;
    border-radius: 6px;
    cursor: pointer;
    transition: 0.25s ease;
}
.pvpToggle_label.red {
    background: rgba(255, 50, 50, 0.05);
    border: 1px solid rgba(255, 100, 100, 0.25);
}
.pvpToggle_label.red:hover {
    background: rgba(255, 50, 50, 0.12);
}
.pvpToggle_label.yellow {
    background: rgba(255, 200, 50, 0.05);
    border: 1px solid rgba(255, 200, 50, 0.25);
}
.pvpToggle_label.yellow:hover {
    background: rgba(255, 200, 50, 0.12);
}

.pvpToggle_label input[type="checkbox"] {
    width: 16px;
    height: 16px;
    cursor: pointer;
}

.pvpToggle_label .pvpToggle_red    { color: #ff8888; font-weight: bold; font-size: 12px; }
.pvpToggle_label .pvpToggle_yellow { color: #ffdd88; font-weight: bold; font-size: 12px; }

.pvpSection_title {
    font-size: 12px;
    margin: 10px 0 6px;
    padding-bottom: 4px;
}
.pvpSection_title.red    { color: #ff8888; border-bottom: 1px solid rgba(255, 80, 80, 0.3); }
.pvpSection_title.yellow { color: #ffdd88; border-bottom: 1px solid rgba(255, 200, 50, 0.3); }

.pvpCenter { text-align: center; }
.pvpCenter_actions {
    text-align: center;
    margin-top: 12px;
}
.pvpEmpty {
    text-align: center;
    color: #8899aa;
    padding: 20px;
    font-style: italic;
}

.pvpFooter {
    text-align: center;
    font-size: 10px;
    color: #8899aa;
    margin-top: 16px;
}

/* Acciones dentro de cards (botones agrupados) */
.pvpActions_row {
    display: flex;
    gap: 8px;
    justify-content: center;
    flex-wrap: wrap;
    margin-top: 10px;
}

/* Info block */
.pvpInfoBlock {
    text-align: center;
    padding: 10px 0;
    font-size: 11px;
    color: #aabbcc;
}
.pvpInfoBlock b { color: #ffdd88; }

/* Info links */
.pvpInfoLinks p {
    line-height: 1.8;
    margin: 0;
}
.pvpInfoLinks a {
    color: #88ddff;
    text-decoration: none;
}
.pvpInfoLinks a:hover {
    color: #ffffff;
    text-decoration: underline;
}
.pvpInfoLinks .label { color: #88ffbb; }

/* ─── RESPONSIVE ────────────────────────────────────────── */
@media (max-width: 1200px) {
    .pvpGrid4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 720px) {
    .pvpAdminWrap {
        padding: 8px;
    }
    .pvpAdminWrap h1 {
        font-size: 15px;
    }
    .pvpGrid2,
    .pvpGrid3,
    .pvpGrid4 {
        grid-template-columns: 1fr;
    }
    .pvpStatsGrid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 6px;
    }
    .pvpStatValue {
        font-size: 14px;
    }
    .pvpTab {
        font-size: 10px;
        padding: 5px 9px;
    }
    .pvpCard {
        padding: 10px;
    }
    .pvpBtn {
        font-size: 11px;
        padding: 7px 12px;
    }
    .pvpBtn.small {
        font-size: 9px;
        padding: 3px 8px;
    }
    .pvpTable {
        font-size: 10px;
    }
    .pvpTable thead th,
    .pvpTable tbody td {
        padding: 5px 4px;
    }
}
</style>

<div class="pvpAdminWrap">
    <h1><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> PANEL ADMIN — SISTEMA PvP</h1>
    <p class="pvpSub">
        Gestiona arenas, torneos, precios y recompensas del sistema PvP.
        Los cambios se aplican inmediatamente.
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> <b>Los precios se guardan en BASE NTX-20</b>: los jugadores QVAPAY pagan ×2 en UNTX-20.
    </p>

    {* FLASH MESSAGE *}
    {if $message != ''}
        <div class="pvpFlash {if $msgType == 'success'}success{elseif $msgType == 'error'}error{else}info{/if}">
            {$message}
        </div>
    {/if}

    {* PESTAÑAS *}
    <div class="pvpTabs">
        <a href="admin.php?page=pvpadmin&tab=dashboard"
           class="pvpTab {if $active_tab == 'dashboard'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M8 17v-5M13 17V7M18 17v-8"/></svg> Dashboard</a>
        <a href="admin.php?page=pvpadmin&tab=arenas"
           class="pvpTab tab-blue {if $active_tab == 'arenas'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21v-6a8 8 0 0 1 16 0v6"/><path d="M2 21h20"/><path d="M9 21v-3a3 3 0 0 1 6 0v3"/></svg> Arenas</a>
        <a href="admin.php?page=pvpadmin&tab=tournaments"
           class="pvpTab tab-yellow {if $active_tab == 'tournaments'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneos</a>
        <a href="admin.php?page=pvpadmin&tab=history"
           class="pvpTab tab-green {if $active_tab == 'history'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8M16 17H8M10 9H8"/></svg> Historial</a>
        <a href="admin.php?page=pvpadmin&tab=actions"
           class="pvpTab tab-cyan {if $active_tab == 'actions'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 4 12 11"/><path d="M9.5 13.5 3 20l1 1 6.5-6.5"/><path d="M11 9l4 4"/><path d="M19 4l1-1"/></svg> Acciones</a>
    </div>

    {* ═══════════════════════════════════════════════════════════
     * PESTAÑA: DASHBOARD
     * ═══════════════════════════════════════════════════════════ *}
    {if $active_tab == 'dashboard'}

        <div class="pvpStatsGrid">
            <div class="pvpStatBox red">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21v-6a8 8 0 0 1 16 0v6"/><path d="M2 21h20"/><path d="M9 21v-3a3 3 0 0 1 6 0v3"/></svg> Arenas esperando</div>
                <div class="pvpStatValue">{$stats.arenas_waiting}</div>
            </div>
            <div class="pvpStatBox red">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Arenas activas</div>
                <div class="pvpStatValue">{$stats.arenas_active}</div>
            </div>
            <div class="pvpStatBox green">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Arenas finalizadas</div>
                <div class="pvpStatValue">{$stats.arenas_finished}</div>
            </div>
            <div class="pvpStatBox yellow">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneos activos</div>
                <div class="pvpStatValue">{$stats.tournaments_active}</div>
            </div>
            <div class="pvpStatBox green">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneos finalizados</div>
                <div class="pvpStatValue">{$stats.tournaments_finished}</div>
            </div>
            <div class="pvpStatBox blue">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16.5 4.4a4 4 0 0 1 0 7.2"/><path d="M17.5 14.6a7 7 0 0 1 4.5 6.4"/></svg> Jugadores en arenas</div>
                <div class="pvpStatValue">{$stats.players_in_arenas}</div>
            </div>
        </div>

        {* Botes separados por riel *}
        <div class="pvpStatsGrid">
            <div class="pvpStatBox yellow">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> Bote Arenas NTX-20</div>
                <div class="pvpStatValue">{$stats.prize_pool_arenas_ntx20|number_format}</div>
            </div>
            <div class="pvpStatBox cyan">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> Bote Arenas UNTX-20</div>
                <div class="pvpStatValue">{$stats.prize_pool_arenas_untx20|number_format}</div>
            </div>
            <div class="pvpStatBox yellow">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> Bote Torneos NTX-20</div>
                <div class="pvpStatValue">{$stats.prize_pool_tourneys_ntx20|number_format}</div>
            </div>
            <div class="pvpStatBox cyan">
                <div class="pvpStatLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> Bote Torneos UNTX-20</div>
                <div class="pvpStatValue">{$stats.prize_pool_tourneys_untx20|number_format}</div>
            </div>
        </div>

        <div class="pvpCard red">
            <h2 class="red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Configuración Global del Sistema PvP</h2>

            <p style="font-size:10px;color:#8899aa;margin-bottom:10px;font-style:italic;">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Todos los precios se guardan en <b style="color:#ffdd88;">BASE NTX-20</b>.
                Los jugadores QVAPAY pagan automáticamente el doble en UNTX-20.
            </p>

            <form method="POST" action="admin.php?page=pvpadmin&mode=saveConfig&tab=dashboard">

                {* Toggles de activación *}
                <div class="pvpGrid2" style="margin-bottom: 12px;">
                    <label class="pvpToggle_label red">
                        <input type="checkbox" name="arena_enabled" value="1" {if $config.arena_enabled}checked{/if}>
                        <span class="pvpToggle_red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21v-6a8 8 0 0 1 16 0v6"/><path d="M2 21h20"/><path d="M9 21v-3a3 3 0 0 1 6 0v3"/></svg> Arenas habilitadas</span>
                    </label>
                    <label class="pvpToggle_label yellow">
                        <input type="checkbox" name="tournament_enabled" value="1" {if $config.tournament_enabled}checked{/if}>
                        <span class="pvpToggle_yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneos habilitados</span>
                    </label>
                </div>

                <h3 class="pvpSection_title red">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Precios de Arenas (BASE NTX-20)
                </h3>
                <div class="pvpGrid4" style="margin-bottom:12px;">
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> 1v1 Mínimo (base)
                        <input type="number" name="arena_1v1_min" min="0" value="{$config.arena_1v1_min|default:10}" class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> 1v1 Máximo (base)
                        <input type="number" name="arena_1v1_max" min="0" value="{$config.arena_1v1_max|default:10000}" class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Precio 2v2 (base)
                        <input type="number" name="arena_2v2_price" min="0" value="{$config.arena_2v2_price|default:50}" class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Precio 3v3 (base)
                        <input type="number" name="arena_3v3_price" min="0" value="{$config.arena_3v3_price|default:100}" class="pvpInput">
                    </label>
                </div>

                <h3 class="pvpSection_title red">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Tiempos de Arenas
                </h3>
                <div class="pvpGrid4" style="margin-bottom:12px;">
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Expiración (h)
                        <input type="number" name="arena_expire_hours" min="1" max="168" value="{$config.arena_expire_hours|default:24}" class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Duración (h)
                        <input type="number" name="arena_duration_hours" min="1" max="168" value="{$config.arena_duration_hours|default:48}" class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Extra empate (h)
                        <input type="number" name="arena_extra_hours" min="1" max="24" value="{$config.arena_extra_hours|default:5}" class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg> Reclamar en (días)
                        <input type="number" name="arena_claim_days" min="1" max="30" value="{$config.arena_claim_days|default:4}" class="pvpInput">
                    </label>
                </div>

                <h3 class="pvpSection_title yellow">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Configuración de Torneos
                </h3>
                <div class="pvpGrid4" style="margin-bottom:12px;">
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/><path d="M3 3l18 18" opacity="0"/><path d="M4 4l16 16"/></svg> Comisión % (destruido)
                        <input type="number" name="tournament_commission" min="0" max="100" value="{$config.tournament_commission|default:5}" class="pvpInput yellow">
                    </label>
                </div>

                <div class="pvpCenter_actions">
                    <button type="submit" class="pvpBtn red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg> Guardar Configuración</button>
                </div>
            </form>
        </div>

    {/if}

    {* ═══════════════════════════════════════════════════════════
     * PESTAÑA: ARENAS
     * ═══════════════════════════════════════════════════════════ *}
    {if $active_tab == 'arenas'}

        <div class="pvpCard blue">
            <h2 class="blue">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21v-6a8 8 0 0 1 16 0v6"/><path d="M2 21h20"/><path d="M9 21v-3a3 3 0 0 1 6 0v3"/></svg> Arenas Activas / En Espera
                <span class="pvpBadge blue" style="margin-left:6px;">{$arenas|@count}</span>
            </h2>

            {if $arenas|@count > 0}
                <table class="pvpTable">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Creador</th>
                            <th class="center">Modo</th>
                            <th class="center">Estado</th>
                            <th class="center">Jugadores</th>
                            <th class="right">Bote NTX</th>
                            <th class="right">Bote UNTX</th>
                            <th class="center">Creada</th>
                            <th class="center">Acción</th>
                        </tr>
                    </thead>
                    <tbody>
                        {foreach $arenas as $a}
                            <tr>
                                <td>#{$a.id}</td>
                                <td style="color:#ffdd88;font-weight:bold;">{$a.creator_name|default:'—'}</td>
                                <td class="center">
                                    <span class="pvpBadge red">{$a.mode_label}</span>
                                </td>
                                <td class="center">{$a.status_label}</td>
                                <td class="center">
                                    <span style="color:#88ffbb;font-weight:bold;">{$a.player_count}</span>
                                    <span style="color:#8899aa;">/ {$a.max_players}</span>
                                </td>
                                <td class="right" style="color:#ffdd88;font-weight:bold;">{$a.pool_ntx20_fmt}</td>
                                <td class="right" style="color:#88ddff;font-weight:bold;">{$a.pool_untx20_fmt}</td>
                                <td class="center" style="font-size:10px;color:#8899aa;">{$a.created_fmt}</td>
                                <td class="center">
                                    <a href="admin.php?page=pvpadmin&mode=cancelArena&id={$a.id}&tab=arenas"
                                       class="pvpBtn small red"
                                       onclick="return confirm('¿Cancelar arena #{$a.id}?\n\nSe devolverá la entrada a TODOS los participantes en su riel.');">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 2h8l6 6v8l-6 6H8l-6-6V8z"/><path d="M9 9l6 6M15 9l-6 6"/></svg> Cancelar
                                    </a>
                                </td>
                            </tr>
                        {/foreach}
                    </tbody>
                </table>
            {else}
                <p class="pvpEmpty">
                    No hay arenas activas en este momento.
                </p>
            {/if}
        </div>

    {/if}

    {* ═══════════════════════════════════════════════════════════
     * PESTAÑA: TORNEOS
     * ═══════════════════════════════════════════════════════════ *}
    {if $active_tab == 'tournaments'}

        {* --- Torneo activo --- *}
        {if $active_tournament}

            <div class="pvpCard yellow">
                <h2 class="yellow">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneo Activo #{$active_tournament.id}
                    <span class="pvpBadge yellow" style="margin-left:6px;">
                        {if $active_tournament.status == 'registration'}Inscripción{else}En Curso{/if}
                    </span>
                </h2>

                <div class="pvpGrid4" style="margin-bottom:10px;">
                    <div>
                        <div style="font-size:10px;color:#8899aa;">Tipo</div>
                        <div style="color:#ffdd88;font-weight:bold;font-size:14px;">{$active_tournament.type|upper}</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#8899aa;">Modo</div>
                        <div style="color:#ffdd88;font-weight:bold;font-size:14px;">
                            {if $active_tournament.mode == 'double_elimination'}Doble{else}Simple{/if}
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#8899aa;">Jugadores</div>
                        <div style="color:#88ffbb;font-weight:bold;font-size:14px;">
                            {$active_tournament.current_players}/{$active_tournament.max_players}
                        </div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#8899aa;">Bote NTX-20</div>
                        <div style="color:#ffdd88;font-weight:bold;font-size:14px;">{$active_tournament.pool_ntx20_fmt}</div>
                    </div>
                    <div>
                        <div style="font-size:10px;color:#8899aa;">Bote UNTX-20</div>
                        <div style="color:#88ddff;font-weight:bold;font-size:14px;">{$active_tournament.pool_untx20_fmt}</div>
                    </div>
                </div>

                <div class="pvpInfoBlock">
                    Inscripciones cierran: <b>{$active_tournament.reg_ends_fmt}</b><br>
                    Entrada 1v1 (base): <b>{$active_tournament.entry_fee_fmt} NTX-20</b>
                    · Entrada Alianza (base): <b>{$active_tournament.afee_fmt} NTX-20</b>
                </div>

                <div class="pvpActions_row">
                    {if $active_tournament.status == 'registration'}
                        <a href="admin.php?page=pvpadmin&mode=forceCloseRegistration&id={$active_tournament.id}&tab=tournaments"
                           class="pvpBtn small blue"
                           onclick="return confirm('¿Forzar cierre de inscripciones AHORA?\n\nSe generará el bracket con los jugadores actuales.');">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Forzar Cierre
                        </a>
                    {/if}
                    <a href="admin.php?page=pvpadmin&mode=cancelTournament&id={$active_tournament.id}&reason=Cancelado+por+admin&tab=tournaments"
                       class="pvpBtn small red"
                       onclick="return confirm('¿Cancelar torneo #{$active_tournament.id}?\n\nSe devolverá la entrada a TODOS los inscritos en su riel.');">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 2h8l6 6v8l-6 6H8l-6-6V8z"/><path d="M9 9l6 6M15 9l-6 6"/></svg> Cancelar Torneo
                    </a>
                </div>
            </div>

            {* --- Jugadores inscritos --- *}
            {if $active_tournament_players|@count > 0}
                <div class="pvpCard yellow">
                    <h2 class="yellow">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16.5 4.4a4 4 0 0 1 0 7.2"/><path d="M17.5 14.6a7 7 0 0 1 4.5 6.4"/></svg> Jugadores Inscritos
                        <span class="pvpBadge yellow" style="margin-left:6px;">{$active_tournament_players|@count}</span>
                    </h2>

                    <table class="pvpTable">
                        <thead class="yellow">
                            <tr>
                                <th>ID</th>
                                <th>Jugador / Alianza</th>
                                <th class="center">Fuente</th>
                                <th class="center">Estado</th>
                                <th class="center">Acción</th>
                            </tr>
                        </thead>
                        <tbody>
                            {foreach $active_tournament_players as $p}
                                <tr>
                                    <td>#{$p.id}</td>
                                    <td>
                                        {if $p.is_alliance == 1}
                                            <span style="color:#88ddff;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> [{$p.ally_tag}] {$p.ally_name}</span>
                                        {else}
                                            <span style="color:#ffdd88;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$p.username}</span>
                                        {/if}
                                    </td>
                                    <td class="center" style="font-size:10px;">
                                        {if $p.payment_source == 'bank'}<span class="pvpBadge blue"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M4 17h16"/><path d="M12 2 3 8h18z"/><path d="M6 11v6M10 11v6M14 11v6M18 11v6"/></svg> Banco</span>
                                        {elseif $p.payment_source == 'user'}<span class="pvpBadge yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> Cuenta</span>
                                        {else}<span style="color:#667788;">—</span>{/if}
                                    </td>
                                    <td class="center">
                                        {if $p.eliminated == 1}
                                            <span class="pvpBadge red"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> Eliminado</span>
                                        {elseif $p.final_position > 0}
                                            <span class="pvpBadge green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> #{$p.final_position}</span>
                                        {else}
                                            <span class="pvpBadge green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Activo</span>
                                        {/if}
                                    </td>
                                    <td class="center">
                                        {if $p.eliminated == 0}
                                            <a href="admin.php?page=pvpadmin&mode=disqualifyPlayer&tournament_id={$active_tournament.id}&player_id={$p.id}&reason=Descalificado+por+admin&tab=tournaments"
                                               class="pvpBtn small red"
                                               onclick="return confirm('¿Descalificar a este jugador?\n\nNO se le devolverá la entrada.');">
                                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m5.6 5.6 12.8 12.8"/></svg> Descalificar
                                            </a>
                                        {/if}
                                    </td>
                                </tr>
                            {/foreach}
                        </tbody>
                    </table>
                </div>
            {/if}

        {else}

            <div class="pvpCard yellow">
                <h2 class="yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M12 8v8M8 12h8"/></svg> Crear Nuevo Torneo</h2>
                <p style="color:#aabbcc;font-size:11px;margin-bottom:12px;">
                    No hay ningún torneo activo. Puedes crear uno nuevo aquí.<br>
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Los precios son <b style="color:#ffdd88;">BASE NTX-20</b>. Los jugadores QVAPAY pagan ×2 en UNTX-20.
                </p>

                <form method="POST" action="admin.php?page=pvpadmin&mode=createTournament&tab=tournaments">
                    <div class="pvpGrid3" style="margin-bottom:12px;">
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Tipo
                            <select name="type" class="pvpInput yellow">
                                <option value="1v1">1v1 Individual</option>
                                <option value="alliance">Alianza</option>
                            </select>
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Modo
                            <select name="tmode" class="pvpInput yellow">
                                <option value="single">Eliminación Simple</option>
                                <option value="double_elimination">Doble Oportunidad</option>
                            </select>
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16.5 4.4a4 4 0 0 1 0 7.2"/><path d="M17.5 14.6a7 7 0 0 1 4.5 6.4"/></svg> Máx. Jugadores
                            <select name="max_players" class="pvpInput yellow">
                                <option value="8">8</option>
                                <option value="16">16</option>
                                <option value="32">32</option>
                            </select>
                        </label>
                    </div>

                    <div class="pvpGrid4" style="margin-bottom:12px;">
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Entrada 1v1 (base NTX-20)
                            <input type="number" name="entry_fee" min="0" value="100" class="pvpInput yellow">
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Entrada Alianza (base NTX-20)
                            <input type="number" name="alliance_entry_fee" min="0" value="500" class="pvpInput yellow">
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Duración ronda (h)
                            <input type="number" name="round_hours" min="24" max="48" value="24" class="pvpInput yellow">
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Ventana inscripción (h)
                            <input type="number" name="registration_hours" min="1" max="168" value="24" class="pvpInput yellow">
                        </label>
                    </div>

                    <div class="pvpGrid4" style="margin-bottom:12px;">
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/><path d="M3 3l18 18" opacity="0"/><path d="M4 4l16 16"/></svg> Comisión %
                            <input type="number" name="commission" min="0" max="100" value="{$config.tournament_commission|default:5}" class="pvpInput yellow">
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="14" r="6"/><path d="m8.5 9-2-7 5.5 3 5.5-3-2 7"/></svg> 1º puesto %
                            <input type="number" name="w1" min="0" max="100" value="70" class="pvpInput yellow">
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="14" r="6"/><path d="m8.5 9-2-7 5.5 3 5.5-3-2 7"/></svg> 2º puesto %
                            <input type="number" name="w2" min="0" max="100" value="20" class="pvpInput yellow">
                        </label>
                        <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="14" r="6"/><path d="m8.5 9-2-7 5.5 3 5.5-3-2 7"/></svg> 3º puesto %
                            <input type="number" name="w3" min="0" max="100" value="10" class="pvpInput yellow">
                        </label>
                    </div>

                    <div class="pvpCenter">
                        <button type="submit" class="pvpBtn yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M12 8v8M8 12h8"/></svg> Crear Torneo</button>
                    </div>
                </form>
            </div>

        {/if}

    {/if}

    {* ═══════════════════════════════════════════════════════════
     * PESTAÑA: HISTORIAL
     * ═══════════════════════════════════════════════════════════ *}
    {if $active_tab == 'history'}

        <div class="pvpCard green">
            <h2 class="green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21v-6a8 8 0 0 1 16 0v6"/><path d="M2 21h20"/><path d="M9 21v-3a3 3 0 0 1 6 0v3"/></svg> Arenas Recientes (finalizadas / canceladas)</h2>

            {if $history_arenas|@count > 0}
                <table class="pvpTable">
                    <thead class="green">
                        <tr>
                            <th>ID</th>
                            <th>Creador</th>
                            <th class="center">Modo</th>
                            <th class="center">Estado</th>
                            <th class="right">Bote NTX</th>
                            <th class="right">Bote UNTX</th>
                            <th class="center">Ganador</th>
                            <th class="center">Finalizó</th>
                        </tr>
                    </thead>
                    <tbody>
                        {foreach $history_arenas as $a}
                            <tr>
                                <td>#{$a.id}</td>
                                <td>{$a.creator_name|default:'—'}</td>
                                <td class="center"><span class="pvpBadge red">{$a.mode_label}</span></td>
                                <td class="center">{$a.status_label}</td>
                                <td class="right" style="color:#ffdd88;">{$a.pool_ntx20_fmt}</td>
                                <td class="right" style="color:#88ddff;">{$a.pool_untx20_fmt}</td>
                                <td class="center">
                                    {if $a.status == 'finished'}
                                        <span class="pvpBadge green">Equipo {$a.winner_team}</span>
                                    {else}
                                        <span style="color:#8899aa;">—</span>
                                    {/if}
                                </td>
                                <td class="center" style="font-size:10px;color:#8899aa;">{$a.finished_fmt}</td>
                            </tr>
                        {/foreach}
                    </tbody>
                </table>
            {else}
                <p class="pvpEmpty">
                    No hay arenas finalizadas todavía.
                </p>
            {/if}
        </div>

        <div class="pvpCard yellow">
            <h2 class="yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneos Recientes</h2>

            {if $recent_tournaments|@count > 0}
                <table class="pvpTable">
                    <thead class="yellow">
                        <tr>
                            <th>ID</th>
                            <th class="center">Tipo</th>
                            <th class="center">Modo</th>
                            <th class="center">Estado</th>
                            <th class="center">Jugadores</th>
                            <th class="right">Bote NTX</th>
                            <th class="right">Bote UNTX</th>
                            <th class="center">Finalizó</th>
                        </tr>
                    </thead>
                    <tbody>
                        {foreach $recent_tournaments as $t}
                            <tr>
                                <td>#{$t.id}</td>
                                <td class="center">{$t.type}</td>
                                <td class="center">
                                    {if $t.mode == 'double_elimination'}Doble{else}Simple{/if}
                                </td>
                                <td class="center">{$t.status_label}</td>
                                <td class="center" style="color:#88ffbb;">{$t.current_players}/{$t.max_players}</td>
                                <td class="right" style="color:#ffdd88;">{$t.pool_ntx20_fmt}</td>
                                <td class="right" style="color:#88ddff;">{$t.pool_untx20_fmt}</td>
                                <td class="center" style="font-size:10px;color:#8899aa;">{$t.finished_fmt}</td>
                            </tr>
                        {/foreach}
                    </tbody>
                </table>
            {else}
                <p class="pvpEmpty">
                    No hay torneos finalizados todavía.
                </p>
            {/if}
        </div>

    {/if}

    {* ═══════════════════════════════════════════════════════════
     * PESTAÑA: ACCIONES
     * ═══════════════════════════════════════════════════════════ *}
    {if $active_tab == 'actions'}

        <div class="pvpActionCard">
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 4 12 11"/><path d="M9.5 13.5 3 20l1 1 6.5-6.5"/><path d="M11 9l4 4"/><path d="M19 4l1-1"/></svg> Forzar Cron PvP</h2>
            <p>
                Ejecuta manualmente el cron PvP sin esperar al ciclo automático de 5 minutos.<br>
                Procesa: arenas expiradas · arenas activas · cierres de inscripción · resolución de rondas · notificaciones.
            </p>
            <div class="pvpCenter">
                <a href="admin.php?page=pvpadmin&mode=forceCron&tab=actions"
                   class="pvpBtn cyan"
                   onclick="return confirm('¿Ejecutar el cron PvP AHORA?');">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Ejecutar Cron Ahora
                </a>
            </div>
        </div>

        <div class="pvpActionCard">
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Devolver Saldo a un Jugador</h2>
            <p>
                Devuelve manualmente saldo a un jugador (por ejemplo, si hubo un bug o una cancelación manual).<br>
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> El sistema <b>detecta automáticamente el riel del jugador</b>:
                si es CUP se acredita en <b>NTX-20</b>, si es QVAPAY en <b>UNTX-20</b>.<br>
                Esta acción queda registrada en el log PvP.
            </p>

            <form method="POST" action="admin.php?page=pvpadmin&mode=refundUser&tab=actions"
                  onsubmit="return confirm('¿Confirmar devolución de saldo?');">
                <div class="pvpGrid3" style="margin-bottom:10px;">
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8.5" cy="10" r="2"/><path d="M6 16c.6-1.5 1.5-2 2.5-2s1.9.5 2.5 2"/><path d="M14 9h4M14 13h4"/></svg> ID del jugador
                        <input type="number" name="user_id" min="1" required class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Cantidad (en su moneda)
                        <input type="number" name="amount" min="1" required class="pvpInput">
                    </label>
                    <label class="pvpLabel"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg> Motivo
                        <input type="text" name="reason" value="Devolución manual" class="pvpInput">
                    </label>
                </div>
                <div class="pvpCenter">
                    <button type="submit" class="pvpBtn yellow"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Devolver Saldo</button>
                </div>
            </form>
        </div>

        <div class="pvpActionCard">
            <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/></svg> Información</h2>
            <div class="pvpInfoLinks">
                <p>
                    <span class="label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Configuración:</span> <a href="admin.php?page=pvpadmin&tab=dashboard">Dashboard</a><br>
                    <span class="label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21v-6a8 8 0 0 1 16 0v6"/><path d="M2 21h20"/><path d="M9 21v-3a3 3 0 0 1 6 0v3"/></svg> Arenas activas:</span> <a href="admin.php?page=pvpadmin&tab=arenas">Arenas</a><br>
                    <span class="label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Torneos:</span> <a href="admin.php?page=pvpadmin&tab=tournaments">Torneos</a><br>
                    <span class="label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8M16 17H8M10 9H8"/></svg> Historial:</span> <a href="admin.php?page=pvpadmin&tab=history">Historial</a>
                </p>
            </div>
        </div>

    {/if}

    <p class="pvpFooter">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 20h18"/><path d="M5 20V9M19 20V9"/><rect x="5" y="4" width="14" height="5"/><path d="M9 4v5M13 4v5"/></svg> Panel Admin PvP — AstroIO v2.0 · Doble Riel (NTX-20 / UNTX-20)
    </p>
</div>

{include file="overall_footer.tpl"}