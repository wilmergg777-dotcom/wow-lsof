{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.pve.empire.tpl === *}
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
/* ═══════════════════════════════════════════════════════════
   PvE — Imperio Caído
   AstroIO v3.0 — Glassmorphism + Acento Naranja/Dorado
   Prefijo: .astropve_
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
    --accent-orange: #ff8822;
    --accent-green:  #4aff88;
    --accent-red:    #ef4444;
}

.astropve_wrap {
    padding: 20px;
    color: var(--text-main);
}

.astropve_title {
    color: var(--accent-orange);
    text-align: center;
    font-size: 24px;
    margin-bottom: 10px;
    text-shadow: 0 0 14px rgba(255, 136, 34, 0.6);
    letter-spacing: 1px;
}

.astropve_subtitle {
    text-align: center;
    color: var(--text-muted);
    margin-bottom: 30px;
    font-size: 12px;
    line-height: 1.8;
}
.astropve_subtitle .warn  { color: #ffdd88; }
.astropve_subtitle .green { color: #88ffbb; }

/* ─── TABS ─────────────────────────────────────────────── */
.astropve_tabs {
    max-width: 900px;
    margin: 0 auto 25px;
    display: flex;
    gap: 10px;
    justify-content: center;
    flex-wrap: wrap;
}

.astropve_tab {
    flex: 1;
    min-width: 180px;
    max-width: 240px;
    padding: 12px 20px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: bold;
    text-align: center;
    text-decoration: none;
    transition: all 0.25s ease;
    display: inline-block;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astropve_tab:hover {
    transform: translateY(-2px);
}

.astropve_tab.main {
    background: rgba(139, 92, 246, 0.15);
    color: #dd99ff;
    border: 1px solid rgba(139, 92, 246, 0.5);
}
.astropve_tab.main:hover {
    background: rgba(139, 92, 246, 0.25);
    box-shadow: 0 0 14px rgba(139, 92, 246, 0.4);
}

.astropve_tab.empire {
    background: linear-gradient(135deg, #cc5500, #ff8822);
    color: #fff;
    border: 1px solid var(--accent-orange);
    box-shadow: 0 4px 14px rgba(255, 136, 34, 0.5);
}
.astropve_tab.empire:hover {
    box-shadow: 0 6px 20px rgba(255, 136, 34, 0.7);
}

.astropve_tab.achievements {
    background: rgba(251, 191, 36, 0.15);
    color: #ffdd88;
    border: 1px solid rgba(251, 191, 36, 0.5);
}
.astropve_tab.achievements:hover {
    background: rgba(251, 191, 36, 0.25);
    box-shadow: 0 0 14px rgba(251, 191, 36, 0.4);
}

/* ─── MENSAJES FLASH ────────────────────────────────────── */
.astropve_msg {
    max-width: 900px;
    margin: 0 auto 20px;
    padding: 15px 20px;
    border-radius: 10px;
    text-align: center;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.astropve_msg.error {
    background: rgba(239, 68, 68, 0.15);
    border: 1px solid rgba(239, 68, 68, 0.5);
    color: #ffbbbb;
}
.astropve_msg.success {
    background: rgba(74, 255, 136, 0.15);
    border: 1px solid rgba(74, 255, 136, 0.5);
    color: #88ffbb;
}

/* ─── INVITACIONES PENDIENTES ──────────────────────────── */
.astropve_invites {
    max-width: 900px;
    margin: 0 auto 25px;
    padding: 18px;
    background: rgba(0, 200, 255, 0.08);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 2px solid rgba(0, 200, 255, 0.5);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
}
.astropve_invites_title {
    font-size: 15px;
    font-weight: bold;
    color: #88ddff;
    margin-bottom: 12px;
}
.astropve_invites_count {
    color: #ffffff;
    background: linear-gradient(135deg, #0066cc, #0099ff);
    padding: 2px 10px;
    border-radius: 10px;
    border: 1px solid var(--accent-cyan);
    box-shadow: 0 0 8px rgba(0, 224, 255, 0.4);
}
.astropve_invite_item {
    padding: 12px;
    background: rgba(0, 0, 0, 0.35);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid var(--border-color);
    border-left: 3px solid #00aaff;
    border-radius: 8px;
    margin-bottom: 8px;
}
.astropve_invite_row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
}
.astropve_invite_name {
    font-size: 13px;
    font-weight: bold;
    color: #88ddff;
    margin-bottom: 4px;
}
.astropve_invite_info {
    font-size: 11px;
    color: #aabbcc;
    line-height: 1.6;
}
.astropve_invite_info .inviter { color: #ffdd88; font-weight: bold; }
.astropve_invite_info .deadline { color: #ffaa66; font-weight: bold; }

.astropve_btn_accept {
    padding: 8px 16px;
    background: linear-gradient(135deg, #228833, #4aff88);
    color: #fff;
    border: 1px solid var(--accent-green);
    border-radius: 6px;
    font-size: 11px;
    font-weight: bold;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.25s ease;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
    display: inline-block;
}
.astropve_btn_accept:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 14px rgba(74, 255, 136, 0.5);
}

.astropve_btn_reject {
    padding: 8px 16px;
    background: rgba(239, 68, 68, 0.25);
    color: #ff8888;
    border: 1px solid rgba(239, 68, 68, 0.5);
    border-radius: 6px;
    font-size: 11px;
    font-weight: bold;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.25s ease;
    display: inline-block;
}
.astropve_btn_reject:hover {
    background: rgba(239, 68, 68, 0.35);
    transform: translateY(-2px);
    box-shadow: 0 0 14px rgba(239, 68, 68, 0.4);
}

/* ─── SECCIÓN IMPERIOS ─────────────────────────────────── */
.astropve_empires {
    max-width: 900px;
    margin: 0 auto;
}
.astropve_empires_title {
    color: #ffdd88;
    font-size: 16px;
    margin-bottom: 15px;
    text-shadow: 0 0 10px rgba(251, 191, 36, 0.4);
}
.astropve_empires_count {
    display: inline-block;
    margin-left: 8px;
    padding: 2px 10px;
    background: rgba(251, 191, 36, 0.25);
    border: 1px solid rgba(251, 191, 36, 0.6);
    border-radius: 10px;
    font-size: 11px;
    color: #ffee88;
}

/* ─── CARD DE IMPERIO ─────────────────────────────────── */
.astropve_empire {
    background: rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid rgba(251, 191, 36, 0.35);
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 20px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    transition: 0.25s ease;
}
.astropve_empire:hover {
    border-color: rgba(251, 191, 36, 0.6);
    box-shadow: 0 8px 30px rgba(251, 191, 36, 0.2), 0 4px 20px rgba(0, 0, 0, 0.5);
}

.astropve_empire_head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 12px;
    flex-wrap: wrap;
    gap: 10px;
}
.astropve_empire_name {
    font-size: 17px;
    font-weight: bold;
    color: #ffdd88;
    margin-bottom: 4px;
    text-shadow: 0 0 10px rgba(251, 191, 36, 0.4);
}
.astropve_empire_coords {
    font-size: 11px;
    color: var(--text-muted);
}
.astropve_empire_coords .faction { color: #ffaa66; font-weight: bold; }

.astropve_empire_attacks {
    text-align: right;
}
.astropve_empire_attacks_lbl {
    font-size: 10px;
    color: var(--text-muted);
}
.astropve_empire_attacks_val {
    font-size: 14px;
    font-weight: bold;
}
.astropve_empire_attacks_val.ok  { color: #88ffbb; }
.astropve_empire_attacks_val.bad { color: #ff8888; }
.astropve_empire_expire {
    font-size: 10px;
    color: var(--text-muted);
    margin-top: 4px;
}
.astropve_empire_expire .time { color: #ffaa66; font-weight: bold; }

/* ─── BARRA HP ─────────────────────────────────────────── */
.astropve_hp_wrap {
    margin-bottom: 12px;
}
.astropve_hp_head {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #aabbcc;
    margin-bottom: 5px;
}
.astropve_hp_head .hp_val { color: #ffdd88; font-weight: bold; }
.astropve_hp_bar {
    height: 12px;
    background: rgba(0, 0, 0, 0.5);
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(251, 191, 36, 0.3);
}
.astropve_hp_fill {
    height: 100%;
    background: linear-gradient(90deg, #ef4444, #fbbf24, #fde047);
    transition: width 0.5s;
    box-shadow: 0 0 8px rgba(251, 191, 36, 0.4) inset;
}

/* ─── STATS EMPIRE ─────────────────────────────────────── */
.astropve_empire_stats {
    display: flex;
    gap: 20px;
    font-size: 11px;
    color: #aabbcc;
    margin-bottom: 15px;
    flex-wrap: wrap;
}
.astropve_empire_stats .dmg   { color: #ff8888; font-weight: bold; }
.astropve_empire_stats .total { color: #88ccff; font-weight: bold; }

/* ─── CAJA DE BOTÍN ────────────────────────────────────── */
.astropve_loot {
    margin-bottom: 15px;
    padding: 12px 14px;
    background: linear-gradient(135deg, rgba(0, 100, 40, 0.15), rgba(0, 60, 20, 0.15));
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border-left: 3px solid #00cc66;
    border-radius: 8px;
}
.astropve_loot_title {
    font-size: 12px;
    font-weight: bold;
    color: #88ffbb;
    margin-bottom: 8px;
}
.astropve_loot_preview {
    display: flex;
    gap: 16px;
    font-size: 12px;
    flex-wrap: wrap;
    margin-bottom: 6px;
}
.astropve_loot_preview .metal   { color: #ffcc88; font-weight: bold; }
.astropve_loot_preview .crystal { color: #88ddff; font-weight: bold; }
.astropve_loot_preview .deut    { color: #aaffaa; font-weight: bold; }
.astropve_loot_info {
    font-size: 10px;
    color: var(--text-muted);
    line-height: 1.5;
}
.astropve_loot_info b { color: var(--text-title); }

/* ─── ACS ABIERTOS ─────────────────────────────────────── */
.astropve_acs {
    margin-bottom: 15px;
    padding: 12px;
    background: rgba(0, 200, 255, 0.08);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0, 200, 255, 0.35);
    border-radius: 8px;
}
.astropve_acs_title {
    font-size: 12px;
    font-weight: bold;
    color: #88ddff;
    margin-bottom: 8px;
}
.astropve_acs_item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    font-size: 11px;
    color: #aabbcc;
    border-top: 1px solid rgba(0, 200, 255, 0.15);
    flex-wrap: wrap;
    gap: 8px;
}
.astropve_acs_item:first-child { border-top: none; }
.astropve_acs_name { color: #88ddff; font-weight: bold; }

.astropve_btn_join {
    display: inline-block;
    padding: 5px 14px;
    background: linear-gradient(135deg, #0066cc, #00aaff);
    color: #fff;
    border: 1px solid var(--accent-cyan);
    border-radius: 5px;
    font-size: 10px;
    font-weight: bold;
    text-decoration: none;
    cursor: pointer;
    transition: all 0.25s ease;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astropve_btn_join:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.5);
}

/* ─── BOTONES DE ATAQUE ────────────────────────────────── */
.astropve_actions {
    border-top: 1px solid rgba(251, 191, 36, 0.25);
    padding-top: 15px;
}
.astropve_actions_row {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    justify-content: center;
}

.astropve_btn_attack {
    display: inline-block;
    padding: 12px 32px;
    background: linear-gradient(135deg, #aa2200, #ef4444);
    color: #fff;
    border: 1px solid var(--accent-red);
    border-radius: 8px;
    font-size: 13px;
    font-weight: bold;
    text-decoration: none;
    box-shadow: 0 4px 14px rgba(239, 68, 68, 0.5);
    transition: all 0.25s ease;
    cursor: pointer;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astropve_btn_attack:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(239, 68, 68, 0.7);
}

.astropve_btn_acs {
    display: inline-block;
    padding: 12px 32px;
    background: linear-gradient(135deg, #0066cc, #00aaff);
    color: #fff;
    border: 1px solid var(--accent-cyan);
    border-radius: 8px;
    font-size: 13px;
    font-weight: bold;
    text-decoration: none;
    box-shadow: 0 4px 14px rgba(0, 170, 255, 0.5);
    transition: all 0.25s ease;
    cursor: pointer;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astropve_btn_acs:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 170, 255, 0.7);
}

.astropve_warning {
    padding: 12px 20px;
    background: rgba(251, 191, 36, 0.1);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(251, 191, 36, 0.3);
    border-radius: 8px;
    font-size: 12px;
    color: #ffdd88;
    text-align: center;
}

.astropve_limit {
    text-align: center;
    padding: 10px;
    background: rgba(239, 68, 68, 0.1);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(239, 68, 68, 0.3);
    border-radius: 8px;
    font-size: 12px;
    color: #ff8888;
}

/* ─── EMPTY STATE ──────────────────────────────────────── */
.astropve_empty {
    background: rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid rgba(251, 191, 36, 0.3);
    border-radius: 12px;
    padding: 40px 20px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
}
.astropve_empty_icon {
    font-size: 40px;
    margin-bottom: 15px;
    display: block;
}
.astropve_empty_text {
    font-size: 14px;
    color: var(--text-muted);
    margin-bottom: 8px;
}
.astropve_empty_sub {
    font-size: 11px;
    color: #667788;
    line-height: 1.6;
}

/* ─── NAV INFERIOR ─────────────────────────────────────── */
.astropve_nav_back {
    max-width: 900px;
    margin: 30px auto 0;
    text-align: center;
}
.astropve_btn_back {
    display: inline-block;
    padding: 10px 30px;
    background: rgba(139, 92, 246, 0.15);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    color: #dd99ff;
    border: 1px solid rgba(139, 92, 246, 0.45);
    border-radius: 8px;
    font-size: 12px;
    font-weight: bold;
    text-decoration: none;
    transition: all 0.25s ease;
}
.astropve_btn_back:hover {
    background: rgba(139, 92, 246, 0.25);
    transform: translateY(-2px);
    box-shadow: 0 0 14px rgba(139, 92, 246, 0.4);
}

.astropve_footer {
    text-align: center;
    font-size: 11px;
    color: var(--text-muted);
    margin-top: 30px;
}

/* ─── RESPONSIVE ───────────────────────────────────────── */
@media (max-width: 720px) {
	/* Wrap padding global */
	.astropve_wrap { padding: 12px; }
    /* 2 botones (Tabs) por fila */
    .astropve_tabs {
        display: grid !important;
        grid-template-columns: 1fr 1fr !important;
		gap: 10px !important; /* Más espacio entre ellos */
		margin-bottom: 15px !important;
    }
    .astropve_tab {
        min-width: 0 !important;
        max-width: 100% !important;
        width: 100% !important;
        padding: 6px 3px !important;
        font-size: 10px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
    }
	/* Hace que el botón huérfano (Logros) ocupe todo el ancho */
    .astropve_tab:last-child:nth-child(odd) {
        grid-column: 1 / -1 !important;
    }

    /* Cabecera del imperio apilada */
    .astropve_empire_head { 
        flex-direction: column; 
        align-items: flex-start;
    }
    .astropve_empire_attacks { 
        text-align: left; 
        margin-top: 10px;
    }

    /* Botones de ataque 2 por fila (1x2) y sin desbordar */
    .astropve_actions_row {
        display: grid !important;
        grid-template-columns: 1fr 1fr !important;
        gap: 10px !important;
        width: 100%;
    }
    .astropve_btn_attack, 
    .astropve_btn_acs {
        width: 100% !important;
        padding: 8px 5px !important;
        font-size: 11px !important;
        text-align: center !important;
        box-sizing: border-box !important; /* Evita que se salgan */
        word-break: break-word !important;
    }

    /* Ajustar botones de invitar/rechazar para que quepan */
    .astropve_invite_row {
        flex-direction: column !important;
        align-items: flex-start !important;
    }
    .astropve_invite_row > div:last-child {
        width: 100%;
        display: grid !important;
        grid-template-columns: 1fr 1fr !important;
        gap: 8px;
        margin-top: 8px;
    }
	/* Balance badge */
    .astropve_balance_bar { flex-direction: column !important; gap: 8px; }
    .astropve_balance_badge {
        width: 100% !important;
        max-width: 100% !important;
        padding: 11px 10px !important;
        justify-content: center !important;
        box-sizing: border-box !important;
    }
    .astropve_btn_accept, 
    .astropve_btn_reject {
        width: 100% !important;
        text-align: center !important;
        box-sizing: border-box !important;
        font-size: 10px !important;
        padding: 6px !important;
    }

    /* Botón de volver alineado */
    .astropve_btn_back {
        width: 100% !important;
        box-sizing: border-box !important;
        display: block;
    }
	/* HP head: permitir wrap si los números son largos */
    .astropve_hp_head { flex-wrap: wrap !important; gap: 4px !important; }

    /* Faction name largo en coords */
    .astropve_empire_coords { overflow-wrap: anywhere !important; }
}
</style>

<div class="astropve_wrap">
    <h1 class="astropve_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M4 17h16"/><path d="M12 2 3 8h18z"/><path d="M6 11v6M10 11v6M14 11v6M18 11v6"/></svg> IMPERIO CAÍDO</h1>

    <p class="astropve_subtitle">
        Ataca los imperios caídos usando el sistema nativo de flotas de XNova.<br>
        <b class="warn"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Coordina con tu alianza usando ACS para maximizar el daño.</b><br>
        <b class="green"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Al destruir un imperio, sus recursos se reparten entre los atacantes según el daño hecho.</b>
    </p>

    {* ═══════════════════════════════════════════════════════════
     * MENÚ PESTAÑAS
     * ═══════════════════════════════════════════════════════════ *}
    <div class="astropve_tabs">
        <a href="game.php?page=pve" class="astropve_tab main">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 10v11h14V10"/><path d="M10 21v-6h4v6"/></svg> Panel Principal
        </a>
        <a href="game.php?page=pve&mode=empire" class="astropve_tab empire">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M4 17h16"/><path d="M12 2 3 8h18z"/><path d="M6 11v6M10 11v6M14 11v6M18 11v6"/></svg> Imperio Caído
        </a>
        <a href="game.php?page=pve&mode=achievements" class="astropve_tab achievements">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> Logros
        </a>
    </div>

    {* ═══════════════════════════════════════════════════════════
     * MENSAJES FLASH
     * ═══════════════════════════════════════════════════════════ *}
    {if $attackError}
        <div class="astropve_msg error">
            {$attackError}
        </div>
    {/if}

    {if $attackResult}
        <div class="astropve_msg success">
            {if isset($attackResult.message)}{$attackResult.message}{/if}
        </div>
    {/if}

    {* ═══════════════════════════════════════════════════════════
     * INVITACIONES PENDIENTES
     * ═══════════════════════════════════════════════════════════ *}
    {if $pendingInvitesCount > 0}
        <div class="astropve_invites">
            <div class="astropve_invites_title">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5.1 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.5-6.9A2 2 0 0 0 16.8 4H7.2a2 2 0 0 0-1.7 1.1z"/></svg> Tienes <span class="astropve_invites_count">{$pendingInvitesCount}</span> invitación{if $pendingInvitesCount != 1}es{/if} pendiente{if $pendingInvitesCount != 1}s{/if} a ACS
            </div>

            {foreach $pendingInvites as $inv}
                <div class="astropve_invite_item">
                    <div class="astropve_invite_row">
                        <div>
                            <div class="astropve_invite_name">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M4 17h16"/><path d="M12 2 3 8h18z"/><path d="M6 11v6M10 11v6M14 11v6M18 11v6"/></svg> {$inv.empire_name} [{$inv.empire_galaxy}:{$inv.empire_system}:{$inv.empire_planet}]
                            </div>
                            <div class="astropve_invite_info">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> Invitado por: <b class="inviter">{$inv.inviter_name}</b><br>
                                {if $inv.invite_type == 'ally'}
                                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> <b>Invitación de alianza</b><br>
                                {else}
                                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16.5 4.4a4 4 0 0 1 0 7.2"/><path d="M17.5 14.6a7 7 0 0 1 4.5 6.4"/></svg> <b>Invitación privada</b><br>
                                {/if}
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="m5 3-2 3M19 3l2 3"/></svg> Unirse antes de: <b class="deadline">{$inv.ankunft|date_format:"%d/%m/%Y %H:%M"}</b>
                            </div>
                        </div>
                        <div style="display: flex; gap: 8px;">
                            <a href="game.php?page=pve&mode=acceptInvite&invite_id={$inv.id}"
                               onclick="return confirm('¿Aceptar esta invitación?\n\nLuego podrás seleccionar tus naves y unirte al ataque.');"
                               class="astropve_btn_accept">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Aceptar
                            </a>
                            <a href="game.php?page=pve&mode=rejectInvite&invite_id={$inv.id}"
                               onclick="return confirm('¿Rechazar esta invitación?');"
                               class="astropve_btn_reject">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> Rechazar
                            </a>
                        </div>
                    </div>
                </div>
            {/foreach}
        </div>
    {/if}

    {* ═══════════════════════════════════════════════════════════
     * IMPERIOS ACTIVOS
     * ═══════════════════════════════════════════════════════════ *}
    <div class="astropve_empires">
        <h2 class="astropve_empires_title">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Imperios Activos
            {if $empiresCount > 0}
                <span class="astropve_empires_count">{$empiresCount}</span>
            {/if}
        </h2>

        {if $empiresCount > 0}
            {foreach $empires as $e}
                <div class="astropve_empire">

                    {* ─── Cabecera del imperio ─── *}
                    <div class="astropve_empire_head">
                        <div>
                            <div class="astropve_empire_name">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M4 17h16"/><path d="M12 2 3 8h18z"/><path d="M6 11v6M10 11v6M14 11v6M18 11v6"/></svg> {$e.name}
                            </div>
                            <div class="astropve_empire_coords">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/></svg> [{$e.galaxy}:{$e.system}:{$e.planet}] • Facción: <b class="faction">{$e.faction_name}</b>
                            </div>
                        </div>
                        <div class="astropve_empire_attacks">
                            <div class="astropve_empire_attacks_lbl">Ataques restantes</div>
                            <div class="astropve_empire_attacks_val {if $e.can_attack}ok{else}bad{/if}">
                                {$e.max_attacks - $e.my_attacks} / {$e.max_attacks}
                            </div>
                            <div class="astropve_empire_expire">
                                Expira en: <b class="time">{$e.time_left_fmt}</b>
                            </div>
                        </div>
                    </div>

                    {* ─── Barra HP ─── *}
                    <div class="astropve_hp_wrap">
                        <div class="astropve_hp_head">
                            <span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path fill="#ef4444" d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg> HP del Imperio</span>
                            <span><b class="hp_val">{$e.hp_fmt}</b> / {$e.hp_max_fmt} ({$e.hp_percent}%)</span>
                        </div>
                        <div class="astropve_hp_bar">
                            <div class="astropve_hp_fill" style="width: {$e.hp_percent}%;"></div>
                        </div>
                    </div>

                    {* ─── Stats del imperio ─── *}
                    <div class="astropve_empire_stats">
                        <div><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Daño recibido: <b class="dmg">{$e.dmg_fmt}</b></div>
                        <div><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Ataques totales: <b class="total">{$e.total_attacks}</b></div>
                    </div>

                    {* ─── BOTÍN DEL IMPERIO ─── *}
                    <div class="astropve_loot">
                        <div class="astropve_loot_title">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Botín del Imperio
                        </div>

                        {* Preview opcional — solo si el controller pasa $e.loot_preview *}
                        {if isset($e.loot_preview) && ($e.loot_preview.metal > 0 || $e.loot_preview.crystal > 0 || $e.loot_preview.deuterium > 0)}
                            <div class="astropve_loot_preview">
                                {if $e.loot_preview.metal > 0}
                                    <div><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l8.7 5v10L12 22l-8.7-5V7z"/><circle cx="12" cy="12" r="3.5"/></svg> Metal: <b class="metal">{$e.loot_preview.metal|number_format:0:',':'.'}</b></div>
                                {/if}
                                {if $e.loot_preview.crystal > 0}
                                    <div><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Cristal: <b class="crystal">{$e.loot_preview.crystal|number_format:0:',':'.'}</b></div>
                                {/if}
                                {if $e.loot_preview.deuterium > 0}
                                    <div><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v6L4.5 19a2 2 0 0 0 1.8 2.9h11.4a2 2 0 0 0 1.8-2.9L14 9V3"/><line x1="8.5" y1="3" x2="15.5" y2="3"/><line x1="7.5" y1="14" x2="16.5" y2="14"/></svg> Deuterio: <b class="deut">{$e.loot_preview.deuterium|number_format:0:',':'.'}</b></div>
                                {/if}
                            </div>
                        {/if}

                        <div class="astropve_loot_info">
                            Al destruirlo, sus recursos se reparten <b>proporcionalmente al daño</b> entre todos los atacantes.<br>
                            El botín va a tu <b>planeta principal</b> y se reclama desde el <b>Panel PvE</b>.
                        </div>
                    </div>

                    {* ─── ACS abiertos ─── *}
                    {if isset($openAcsByEmpire[$e.id]) && $openAcsByEmpire[$e.id]|@count > 0}
                        <div class="astropve_acs">
                            <div class="astropve_acs_title">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.9-3.9a2 2 0 0 1 0-2.8l.8-.8a2 2 0 0 1 2.8 0L21 8"/><path d="M3 8l4.5-2.5a2 2 0 0 1 2.5.5L14 10"/><path d="m3 8 4 4 2-2"/></svg> Ataques ACS abiertos:
                            </div>
                            {foreach $openAcsByEmpire[$e.id] as $acs}
                                <div class="astropve_acs_item">
                                    <div>
                                        <b class="astropve_acs_name">{$acs.name}</b> •
                                        {if $acs.visibility == 'public'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> Público{elseif $acs.visibility == 'ally'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V7l2-2V3h2v2h2V3h2v2h2V3h2v2l2 2v14"/><path d="M9 21v-5a3 3 0 0 1 6 0v5"/></svg> Alianza{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16.5 4.4a4 4 0 0 1 0 7.2"/><path d="M17.5 14.6a7 7 0 0 1 4.5 6.4"/></svg> Invitados{/if} •
                                        {$acs.participants} jugador{if $acs.participants != 1}es{/if} •
                                        {$acs.total_ships|number_format:0:',':'.'} naves
                                    </div>
                                    <div>
                                        {* v4.4: URL directa a fleetTable con coords del imperio *}
                                        <a href="game.php?page=fleetTable&galaxy={$e.galaxy}&system={$e.system}&planet={$e.planet}&planettype=1&target_mission=1&acs_id={$acs.id}"
                                           class="astropve_btn_join">
                                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.9-3.9a2 2 0 0 1 0-2.8l.8-.8a2 2 0 0 1 2.8 0L21 8"/><path d="M3 8l4.5-2.5a2 2 0 0 1 2.5.5L14 10"/><path d="m3 8 4 4 2-2"/></svg> Unirse
                                        </a>
                                    </div>
                                </div>
                            {/foreach}
                        </div>
                    {/if}

                    {* ─── Botones de ataque ─── *}
                    {if $e.can_attack}
                        <div class="astropve_actions">
                            <div class="astropve_actions_row">

                                {* Botón: Atacar solo (v4.4: URL directa a fleetTable) *}
                                {if isset($e.ghost_planet_id) && $e.ghost_planet_id > 0}
                                    <a href="game.php?page=fleetTable&galaxy={$e.galaxy}&system={$e.system}&planet={$e.planet}&planettype=1&target_mission=1"
                                       class="astropve_btn_attack">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Atacar
                                    </a>

                                    {* Botón: Atacar con ACS (abre configurador) — sin cambios *}
                                    <a href="game.php?page=pve&mode=acsSetup&empire_id={$e.id}"
                                       class="astropve_btn_acs">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.9-3.9a2 2 0 0 1 0-2.8l.8-.8a2 2 0 0 1 2.8 0L21 8"/><path d="M3 8l4.5-2.5a2 2 0 0 1 2.5.5L14 10"/><path d="m3 8 4 4 2-2"/></svg> Atacar con ACS
                                    </a>
                                {else}
                                    <div class="astropve_warning">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Este imperio aún no tiene cuenta fantasma asignada. Contacta al administrador.
                                    </div>
                                {/if}

                            </div>
                        </div>
                    {elseif !$e.can_attack}
                        <div class="astropve_limit">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> Has alcanzado el límite de ataques a este imperio.
                        </div>
                    {/if}

                </div>
            {/foreach}
        {else}
            <div class="astropve_empty">
                <span class="astropve_empty_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M4 17h16"/><path d="M12 2 3 8h18z"/><path d="M6 11v6M10 11v6M14 11v6M18 11v6"/></svg></span>
                <div class="astropve_empty_text">
                    No hay imperios activos en este momento.
                </div>
                <div class="astropve_empty_sub">
                    Los imperios aparecen cuando el administrador los activa.<br>
                    ¡Mantente atento a las notificaciones!
                </div>
            </div>
        {/if}
    </div>

    {* ═══════════════════════════════════════════════════════════
     * NAVEGACIÓN INFERIOR
     * ═══════════════════════════════════════════════════════════ *}
    <div class="astropve_nav_back">
        <a href="game.php?page=pve" class="astropve_btn_back">
            <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> Volver al Panel PvE
        </a>
    </div>

    <p class="astropve_footer">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 20h18"/><path d="M5 20V9M19 20V9"/><rect x="5" y="4" width="14" height="5"/><path d="M9 4v5M13 4v5"/></svg> Módulo Imperio Caído — AstroIO v4.4
    </p>
</div>

</div>

{/block}