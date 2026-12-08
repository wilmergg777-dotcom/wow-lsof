{block name="title" prepend}Wallet{/block}
{block name="content"}
{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.wallet.default.tpl === *}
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
   DISEÑO WEB3 (Estilo Kriptomat / Ronin) - COMPACTO
   Prefijo: .rn-wallet
   ═══════════════════════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --rn-bg:          rgba(15, 23, 42, 0.65);
    --rn-card:        rgba(15, 23, 42, 0.85);
    --rn-card-hover:  rgba(30, 41, 59, 0.9);
    --rn-border:      rgba(255, 255, 255, 0.08);
    --rn-text-main:   #ffffff;
    --rn-text-muted:  #8b8c98;
    --rn-blue:        #2b6bf3;
    --rn-cyan:        #00e0ff;
    --rn-green:       #4aff88;
    --rn-red:         #ef4444;
    --rn-purple:      #8b5cf6;
    --rn-gold:        #fbbf24;
}

/* Panel principal */
.rn-wallet-wrapper {
    background: var(--rn-bg);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    color: var(--rn-text-main);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    padding: 10px 14px;
    border-radius: 12px;
    max-width: 98%;
    width: 100%;
    margin: 10px auto 0 auto;
    box-sizing: border-box;
    display: grid;
    grid-template-columns: 220px 1fr;
    gap: 12px;
    border: 1px solid var(--rn-border);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

/* ─── SIDEBAR ─── */
.rn-sidebar {
    display: flex;
    flex-direction: column;
    gap: 8px;
    height: fit-content;
}

.rn-profile-card {
    background: var(--rn-card);
    border: 1px solid var(--rn-border);
    border-radius: 10px;
    padding: 10px;
    text-align: center;
}

.rn-avatar {
    width: 40px;
    height: 40px;
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border-radius: 50%;
    margin: 0 auto 6px auto;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 700;
    color: var(--rn-text-muted);
    border: 2px solid var(--rn-border);
}

.rn-username { font-size: 13px; font-weight: 700; margin-bottom: 2px; }
.rn-user-tag { font-size: 9px; color: var(--rn-text-muted); margin-bottom: 8px; }

.rn-tabs { display: flex; gap: 12px; justify-content: center; border-top: 1px solid var(--rn-border); padding-top: 6px; margin-top: 6px; }
.rn-tab { color: var(--rn-text-muted); font-size: 10px; font-weight: 600; cursor: pointer; transition: 0.2s; text-decoration: none; }
.rn-tab:hover, .rn-tab.active { color: var(--rn-text-main); }

.rn-balance-card {
    background: linear-gradient(135deg, #2b6bf3 0%, #1a4bb5 100%);
    border-radius: 10px;
    padding: 10px;
    color: #fff;
    box-shadow: 0 4px 10px rgba(43, 107, 243, 0.3);
}

.rn-balance-label { font-size: 9px; font-weight: 500; opacity: 0.8; margin-bottom: 2px; }
.rn-balance-value { font-size: 16px; font-weight: 700; font-family: 'Inter', monospace; margin-bottom: 8px; letter-spacing: -0.5px; }

/* Separadores de Sistema */
.rn-system-title {
    font-size: 9px;
    color: var(--rn-text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 8px;
    margin-bottom: 4px;
    font-weight: 700;
    text-align: left;
}
.rn-system-divider {
    height: 1px;
    background: rgba(255, 255, 255, 0.1);
    margin: 8px 0;
}

.rn-btn-group { display: flex; gap: 4px; flex-wrap: wrap; }
.rn-btn-circle {
    flex: 1 1 45%; background: rgba(255, 255, 255, 0.15); border: none; border-radius: 6px;
    padding: 4px 0; color: #fff; font-size: 9.5px; font-weight: 600; cursor: pointer;
    transition: 0.2s; text-decoration: none; display: inline-block; text-align: center;
}
.rn-btn-circle:hover { background: rgba(255, 255, 255, 0.25); color: #fff;}

/* BOTÓN QVAPAY NUEVO (Estilo integrado) */
.rn-btn-qvapay {
    flex: 1 1 45%;
    background: rgba(74, 255, 136, 0.15);
    border: 1px solid rgba(74, 255, 136, 0.4);
    border-radius: 6px;
    padding: 6px 0;
    color: var(--rn-green);
    font-size: 9.5px;
    font-weight: 700;
    cursor: pointer;
    transition: 0.2s;
    display: inline-block;
    text-align: center;
    text-decoration: none;
}
.rn-btn-qvapay:hover {
    background: rgba(74, 255, 136, 0.25);
    border-color: var(--rn-green);
    box-shadow: 0 0 10px rgba(74, 255, 136, 0.3);
}

/* ─── MAIN CONTENT (Columna Derecha) ─── */
.rn-main { display: flex; flex-direction: column; gap: 8px; min-width: 0; width: 100%; }

.rn-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; }
.rn-header h1 { font-size: 14px; font-weight: 700; margin: 0; }
.rn-header-actions { display: flex; gap: 6px; }

.rn-btn-outline {
    background: transparent; color: #fff; border: 1px solid var(--rn-border);
    padding: 4px 10px; border-radius: 20px; font-size: 10px; font-weight: 600; cursor: pointer; transition: 0.2s; text-decoration: none;
}
.rn-btn-outline:hover { background: var(--rn-card-hover); border-color: var(--rn-text-muted); color: #fff; }

/* ─── TARJETAS DE ESTADÍSTICAS ─── */
.rn-stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 6px; margin-bottom: 8px; }
.rn-stat-card { background: var(--rn-card); border: 1px solid var(--rn-border); border-radius: 8px; padding: 8px; text-align: left; }
.rn-stat-label { font-size: 8.5px; color: var(--rn-text-muted); margin-bottom: 2px; font-weight: 500; }
.rn-stat-value { font-size: 14px; font-weight: 700; color: var(--rn-text-main); }

.rn-stat-value.cyan   { color: var(--rn-cyan); }
.rn-stat-value.green  { color: var(--rn-green); }
.rn-stat-value.red    { color: var(--rn-red); }
.rn-stat-value.purple { color: var(--rn-purple); }
.rn-stat-value.gold   { color: var(--rn-gold); }

/* ─── GRÁFICO ─── */
.rn-chart-box { background: var(--rn-card); border: 1px solid var(--rn-border); border-radius: 10px; padding: 8px 10px; margin-bottom: 8px; }
.rn-chart-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; flex-wrap: wrap; margin-bottom: 6px; }
.rn-chart-price { font-size: 16px; font-weight: 700; color: #fff; }
.rn-chart-price small { font-size: 9px; color: var(--rn-text-muted); font-weight: 500; margin-left: 4px; }
.rn-chart-times { display: flex; gap: 2px; background: rgba(0,0,0,0.3); padding: 2px; border-radius: 20px; border: 1px solid var(--rn-border); }
.rn-time-btn { background: transparent; border: none; color: var(--rn-text-muted); font-size: 8.5px; font-weight: 600; padding: 2px 6px; border-radius: 12px; cursor: pointer; transition: 0.2s; }
.rn-time-btn:hover { color: #fff; }
.rn-time-btn.active { background: var(--rn-purple); color: #fff; }
#walletPoolChart { min-height: 180px; width: 100%; display: block; }

/* ─── TABLAS QUE OCUPAN TODO EL ANCHO ─── */
.rn-panel-full {
    grid-column: 1 / -1; 
    background: var(--rn-card); 
    border: 1px solid var(--rn-border); 
    border-radius: 10px; 
    padding: 10px 12px; 
    margin-top: 4px;
}

.rn-panel-title { font-size: 11px; font-weight: 600; margin: 0 0 8px 0; display: flex; justify-content: space-between; align-items: center; }

.rn-table { width: 100%; border-collapse: collapse; }
.rn-table th { text-align: left; color: var(--rn-text-muted); font-size: 9px; font-weight: 500; padding-bottom: 4px; border-bottom: 1px solid var(--rn-border); }
.rn-table td { padding: 6px 0; border-bottom: 1px solid var(--rn-border); font-size: 10px; }
.rn-table tr:last-child td { border-bottom: none; }

.rn-alert { padding: 6px 8px; border-radius: 6px; font-size: 9.5px; line-height: 1.4; margin-bottom: 6px; border: 1px solid transparent; }
.rn-alert.ok    { background: rgba(74, 255, 136, 0.1); border-color: rgba(74, 255, 136, 0.3); color: var(--rn-green); }
.rn-alert.err   { background: rgba(239, 68, 68, 0.1);  border-color: rgba(239, 68, 68, 0.3); color: var(--rn-red); }
.rn-alert.info  { background: rgba(0, 224, 255, 0.1);  border-color: rgba(0, 224, 255, 0.3); color: var(--rn-cyan); }
.rn-alert.warn  { background: rgba(251, 191, 36, 0.1); border-color: rgba(251, 191, 36, 0.3); color: var(--rn-gold); }
.rn-alert.purp  { background: rgba(139, 92, 246, 0.1); border-color: rgba(139, 92, 246, 0.3); color: var(--rn-purple); }

.rn-badge { display: inline-block; padding: 1px 5px; border-radius: 20px; font-size: 8px; font-weight: 600; }
.rn-badge.pendiente { background: rgba(251, 191, 36, 0.2); color: var(--rn-gold); }
.rn-badge.info      { background: rgba(0, 224, 255, 0.2);  color: var(--rn-cyan); }
.rn-badge.ok        { background: rgba(74, 255, 136, 0.2); color: var(--rn-green); }
.rn-badge.error     { background: rgba(239, 68, 68, 0.2);  color: var(--rn-red); }
.rn-badge.gray      { background: rgba(139, 140, 152, 0.2);color: var(--rn-text-muted); }

.rn-btn { display: inline-block; padding: 4px 8px; border-radius: 20px; font-size: 9.5px; font-weight: 600; cursor: pointer; text-decoration: none; border: none; transition: 0.2s; text-align: center; }
.rn-btn.sm { padding: 2px 6px; font-size: 8.5px; }
.rn-btn.disabled { opacity: 0.5; cursor: not-allowed; pointer-events: none; }
.rn-btn.gray { background: var(--rn-border); color: #fff; }
.rn-btn.red  { background: rgba(239, 68, 68, 0.15); color: var(--rn-red); border: 1px solid var(--rn-red); }
.rn-btn.red:hover { background: var(--rn-red); color: #fff; }

.rn-btn-upload { display: inline-block; background: var(--rn-green); color: #000; padding: 4px 8px; border-radius: 20px; font-size: 9.5px; font-weight: 700; cursor: pointer; text-decoration: none; transition: 0.2s; box-shadow: 0 0 8px rgba(74, 255, 136, 0.3); }
.rn-btn-upload:hover { box-shadow: 0 0 15px rgba(74, 255, 136, 0.6); color: #000; }

.rn-sol-list { display: flex; flex-direction: column; gap: 4px; }
.rn-sol { background: rgba(0,0,0,0.2); border: 1px solid var(--rn-border); border-radius: 8px; padding: 6px 8px; display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
.rn-sol.datos_enviados { border-color: rgba(74, 255, 136, 0.4); background: rgba(74, 255, 136, 0.05); }
.rn-sol-left { flex: 1; min-width: 140px; }
.rn-sol-id { font-family: monospace; font-size: 8.5px; color: var(--rn-text-muted); }
.rn-sol-amount { font-size: 11px; font-weight: 700; color: var(--rn-cyan); margin: 1px 0; }
.rn-sol-meta { font-size: 8.5px; color: var(--rn-text-muted); }
.rn-sol-right { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }

@media (max-width: 900px) { .rn-wallet-wrapper { grid-template-columns: 1fr; } }
@media (max-width: 480px) {
    .rn-header { flex-direction: column; align-items: flex-start; }
    .rn-btn-group { flex-direction: column; }
    .rn-btn-circle, .rn-btn-qvapay { width: 100%; flex: 1 1 100%; }
    .rn-sol { flex-direction: column; align-items: stretch; }
    .rn-sol-right { align-items: stretch; }
    .rn-chart-times { width: 100%; justify-content: center; }
    .rn-time-btn { flex: 1; }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ Sistema de comercio 3D: cabezal y navegación compartida (Tienda · Mercado · Banco · VIP) ═══ */
.ws-shophead{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	padding:12px 16px; background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
	border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45); margin-bottom:12px}
.ws-shophead .brand{font-weight:900; font-size:clamp(14px,3.4vw,17px); display:flex; align-items:center; gap:8px; color:#eaf2ff; flex-wrap:wrap}
.ws-shophead .brand .dot{width:10px; height:10px; border-radius:50%; background:#ff7a18; box-shadow:0 0 10px #ff7a18}
.ws-shophead .brand .brand-sub{font-style:normal; font-weight:600; font-size:clamp(10px,2.2vw,11.5px); color:#8fa3c8}
.ws-shophead .wallet{display:flex; gap:8px; align-items:center; flex-wrap:wrap}
.ws-coins{color:#2c1c00; background:linear-gradient(90deg,#ffd166,#ffb347); font-weight:900;
	padding:6px 12px; border-radius:999px; font-size:clamp(11.5px,2.6vw,12.5px); font-variant-numeric:tabular-nums;
	display:inline-flex; align-items:center; gap:6px}
.ws-chip{font-size:clamp(11px,2.4vw,12.5px); font-weight:700; padding:5px 12px; border-radius:999px; white-space:nowrap;
	color:#8fa3c8; border:1px solid rgba(143,163,200,.35); background:rgba(10,16,32,.6);
	display:inline-flex; align-items:center; gap:6px; text-decoration:none}
.ws-chip.gold{color:#2c1c00; background:linear-gradient(90deg,#ffd166,#ffb347); border-color:transparent; box-shadow:0 0 12px rgba(255,209,102,.45)}
.ws-chip.cyan{color:#7ee9ff; border-color:rgba(0,240,255,.4)}
.ws-chip.off{color:#fb7185; border-color:rgba(251,113,133,.45)}
.ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.commnav{margin:0 0 12px; padding:12px 16px; border:1px solid rgba(143,163,200,.2); border-radius:14px;
	background:#0d1124; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px)}
.ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
	border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
.ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.commnav .ws-cat{display:inline-flex; align-items:center; gap:6px; text-decoration:none}

/* ═══ Adaptación WAR 3D del Banco ═══ */
.rn-wallet-wrapper{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.rn-profile-card{background:#121733; border:1px solid rgba(143,163,200,.3); border-radius:14px}
.rn-panel-full, .rn-panel{background:#121733; border:1px solid rgba(143,163,200,.3); border-radius:14px;
	box-shadow:0 10px 22px rgba(0,0,0,.4)}
.rn-panel-title{color:#eaf2ff}
.rn-tab{border:1px solid rgba(143,163,200,.3); border-radius:999px; padding:5px 12px; background:rgba(10,16,32,.6); transition:.2s}
.rn-tab.active{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.rn-balance-card{background:linear-gradient(135deg,#ffd166,#ffb347); color:#2c1c00;
	box-shadow:0 10px 24px rgba(255,180,60,.35), inset 0 1px 0 rgba(255,255,255,.5)}
.rn-balance-card .rn-balance-label{opacity:.75}
.rn-btn-circle{background:rgba(3,16,24,.55); border:1px solid rgba(143,163,200,.35); color:#ffd166; font-weight:800;
	border-radius:9px; padding:6px 0; transition:.2s;
	box-shadow:inset 0 1px 0 rgba(255,255,255,.35), 0 4px 0 rgba(0,0,0,.45)}
.rn-btn-circle:hover{background:rgba(255,209,102,.14); color:#ffe9a8}
.rn-btn-qvapay{border-radius:9px; font-weight:800; box-shadow:0 4px 0 rgba(0,0,0,.45)}
</style>
{/literal}

{* ===== HEADER (v2.5 — mini tienda web 3D, mismo estilo que la Tienda NTX-20) ===== *}
<div class="ws-shophead">
	<span class="brand"><span class="dot"></span> Banco NTX-20 <em class="brand-sub">MOP y eventos</em></span>
	<span class="wallet">
		<span class="ws-coins"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v10"/><path d="M14.5 9.3a3.6 3.6 0 0 0-5 0c-1.4 1.5.7 2.7 2.5 2.7s3.9 1.2 2.5 2.7a3.6 3.6 0 0 1-5 0"/></svg> {$nxt20_total} NTX-20</span>
		<span class="ws-chip cyan">Método: {$metodo_retiro}</span>
	</span>
</div>

{* ===== NAVEGACIÓN DEL SISTEMA DE COMERCIO (Tienda · Mercado · Banco · VIP) ===== *}
<div class="ws-cats commnav">
	{if isModuleAvailable($smarty.const.MODULE_SHOP)}<a href="game.php?page=shop" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> Tienda NTX-20</a>{/if}
	{if isModuleAvailable($smarty.const.MODULE_MARKET)}<a href="game.php?page=market" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/><path d="m2 16 3-8 3 8c-.9.7-2 1-3 1s-2.1-.3-3-1Z"/><path d="m16 16 3-8 3 8c-.9.7-2 1-3 1s-2.1-.3-3-1Z"/><path d="M7 21h10"/></svg> Mercado</a>{/if}
	<a href="game.php?page=wallet" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/><line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/><line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/></svg> Banco</a>
	{if isModuleAvailable($smarty.const.MODULE_VIP)}<a href="game.php?page=vip" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg> VIP Prime</a>{/if}
</div>

<div class="rn-wallet-wrapper">
    <!-- SIDEBAR (Columna Izquierda) -->
    <div class="rn-sidebar">
        <div class="rn-profile-card">
            <div class="rn-avatar">{$username|substr:0:1|upper}</div>
            <div class="rn-username">{$username}</div>
            <div class="rn-user-tag">Usuario Verificado</div>
            <!-- Botón Historial -->
            <div class="rn-tabs">
                <a href="game.php?page=wallet&mode=history" class="rn-tab active">Historial</a>
            </div>
        </div>
        
        <div class="rn-balance-card">
            <div class="rn-balance-label">Balance NXT-20 Total</div>
            <div class="rn-balance-value">{$nxt20_total} <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></div>
            
            {* ═══════════════════════════════════════════════════════ *}
            {* LÓGICA DE MÉTODOS DE RETIRO Y CONFIG GLOBAL           *}
            {* ═══════════════════════════════════════════════════════ *}
            
            {if $metodo_retiro == 'CUP'}
                <!-- SISTEMA NACIONAL (CUP) COMPLETO -->
                <div class="rn-system-title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Sistema Nacional (CUP)</div>
                <div class="rn-btn-group">
                    <a href="game.php?page=wallet&mode=deposit" class="rn-btn-circle">Invertir</a>
                    <a href="game.php?page=wallet&mode=withdraw" class="rn-btn-circle">Retirar</a>
                </div>
                {* REGLA: Si es CUP, NO SE MUESTRA NADA DE QVAPAY (ni compra ni retiro) *}
                
            {elseif $metodo_retiro == 'QVAPAY'}
                {if $qvapay_compra_activa || $qvapay_retiro_activa}
                    <!-- SISTEMA INTERNACIONAL (QVAPAY) COMPLETO -->
                    <div class="rn-system-title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> Internacional (QvaPay)</div>
                    <div class="rn-btn-group">
                        {if $qvapay_compra_activa}
                        <a href="game.php?page=wallet&mode=deposit_qvapay" class="rn-btn-qvapay">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Comprar
                        </a>
                        {/if}
                        {if $qvapay_retiro_activa}
                        <a href="game.php?page=wallet&mode=withdraw_qvapay" class="rn-btn-qvapay">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/><path d="M3 3l18 18" opacity="0"/><path d="M4 4l16 16"/></svg> Retirar
                        </a>
                        {/if}
                    </div>
                {else}
                    <div class="rn-alert err" style="margin-top: 10px; text-align: center;">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> El sistema QvaPay está temporalmente deshabilitado por el administrador.
                    </div>
                {/if}
            {/if}
            
        </div>
    </div>

    <!-- MAIN CONTENT (Columna Derecha) -->
    <div class="rn-main">
        <div class="rn-header">
            <h1>Portfolio</h1>
            <div class="rn-header-actions">
                {if $metodo_retiro == 'CUP'}
                    <a href="game.php?page=wallet&mode=setbankdata" class="rn-btn-outline"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/><path d="M6 15h4"/></svg> Datos Bancarios</a>
                {/if}
            </div>
        </div>

        {if $feedback_ok == 'inversion_creada' || $feedback_ok == 'inversion_pendiente'}
            <div class="rn-alert ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Solicitud de inversión creada. Un admin la revisará pronto.</div>
        {elseif $feedback_ok == 'retiro_solicitado'}
            <div class="rn-alert ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Retiro solicitado. Los NXT-20 quedaron BLOQUEADOS hasta que el admin lo procese.</div>
        {elseif $feedback_ok == 'retiro_cancelado'}
            <div class="rn-alert ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Retiro cancelado. Se te devolvieron los NXT-20.</div>
        {elseif $feedback_ok == 'solicitud_cancelada'}
            <div class="rn-alert ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Solicitud cancelada correctamente.</div>
        {elseif $feedback_ok == 'datos_guardados'}
            <div class="rn-alert ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Datos bancarios guardados correctamente.</div>
        {elseif $feedback_ok == 'cambio_solicitado'}
            <div class="rn-alert ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Solicitud de cambio de datos enviada. El admin la revisará.</div>
        {/if}

        {if $feedback_error != ''}
            <div class="rn-alert err"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> {$feedback_error|escape:'html'}</div>
        {/if}

        <!-- Tarjetas: Kyber, Total Retirado y Mínimo de Retiro -->
        <div class="rn-stats-grid">
            <div class="rn-stat-card">
                <div class="rn-stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Kyber en el Banco</div>
                <div class="rn-stat-value cyan">{$kyber_banco} <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg></div>
            </div>
            <div class="rn-stat-card">
                <div class="rn-stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> Total Retirado</div>
                <div class="rn-stat-value red">{$total_retirado} <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></div>
            </div>
            <div class="rn-stat-card">
                <div class="rn-stat-label"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 7 6 6 4-4 8 8"/><path d="M21 10v7h-7"/></svg> Mínimo de Retiro</div>
                <div class="rn-stat-value gold">{$min_retiro_nxt20} <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg></div>
            </div>
        </div>

        {if $retiro_pendiente}
            <div class="rn-panel" style="border-color: rgba(251, 191, 36, 0.4);">
                <div class="rn-panel-title" style="color: var(--rn-gold);">
                    <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> Retiro pendiente #{if $retiro_pendiente.id}{$retiro_pendiente.id}{/if}</span>
                    {if $retiro_pendiente.estado == 'pendiente'}
                        <span class="rn-badge pendiente">Esperando admin</span>
                    {elseif $retiro_pendiente.estado == 'aceptada'}
                        <span class="rn-badge info">Aceptado</span>
                    {/if}
                </div>
                <div style="font-size: 10px; line-height: 1.4;">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg> NXT-20 bloqueados: <strong>{$retiro_pendiente.nxt20}</strong><br>
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Neto a recibir: <strong>{$retiro_pendiente.neto} CUP</strong><br>
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> Solicitado: <strong>{$retiro_pendiente.fecha}</strong>
                </div>
                {if $retiro_pendiente.cancelable}
                    <div style="margin-top: 6px; text-align: right;">
                        <form method="POST" action="game.php?page=wallet&mode=cancelarRetiro" style="display: inline;">
                            <input type="hidden" name="id" value="{$retiro_pendiente.id}">
                            <button type="submit" class="rn-btn red sm" onclick="return confirm('¿Cancelar el retiro? Se te devolverán los NXT-20.');">
                                <svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#ef4444"/></svg> Cancelar retiro
                            </button>
                        </form>
                    </div>
                {/if}
            </div>
        {/if}

        <div class="rn-chart-box">
            <div class="rn-chart-header">
                <div>
                    <div style="font-size: 9px; color: var(--rn-text-muted); font-weight: 500; margin-bottom: 2px;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Kyber en el Banco</div>
                    <div class="rn-chart-price">
                        <span id="walletChartPrice">{$kyber_banco}</span><small><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Kyber</small>
                    </div>
                </div>
                <div class="rn-chart-times" id="walletChartTimes">
                    <button type="button" class="rn-time-btn" data-horas="24">24h</button>
                    <button type="button" class="rn-time-btn active" data-horas="360">15d</button>
                    <button type="button" class="rn-time-btn" data-horas="720">1m</button>
                    <button type="button" class="rn-time-btn" data-horas="0">ALL</button>
                </div>
            </div>
            <div id="chart-error-msg" style="display:none; color: #ef4444; font-size: 10px; text-align: center; padding: 16px;"></div>
            <div id="walletPoolChart"></div>
            <div style="font-size: 8.5px; color: var(--rn-text-muted); text-align: right; margin-top: 4px;">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Snapshot cada 1 hora · <svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#a855f7"/></svg> Kyber banco
            </div>
        </div>
    </div> <!-- Fin del .rn-main -->
	    <!-- TABLAS FULL WIDTH (Ocupan todo el ancho) -->
    <div class="rn-panel-full">
        <div class="rn-panel-title">
            <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M9 12h6M9 16h6"/></svg> Mis Solicitudes Activas</span>
            <span style="font-size: 9px; color: var(--rn-text-muted); font-weight: 400;">{$solicitudes_count} / {$max_solicitudes}</span>
        </div>

        {if $solicitudes_count >= $max_solicitudes}
            <div class="rn-alert warn">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Tenés el máximo de <strong>{$max_solicitudes} solicitudes activas</strong>. Cancelá una para poder crear otra.
            </div>
        {/if}

        {if $solicitudes|@count > 0}
            <div class="rn-sol-list">
                {foreach $solicitudes as $s}
                    <div class="rn-sol {if $s.estado == 'datos_enviados'}datos_enviados{/if}">
                        <div class="rn-sol-left">
                            <div class="rn-sol-id">SOLICITUD #{$s.id}</div>
                            <div class="rn-sol-amount">
                                {$s.cantidad_kyber} <small><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> Kyber</small>
                            </div>
                            <div class="rn-sol-meta">
                                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> {$s.fecha}
                                {if $s.referidor_id > 0}
                                    · <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg> Ref: {$s.nxt20_referidor} <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> NXT-20
                                {/if}
                            </div>
                        </div>
                        <div class="rn-sol-right">
                            <span class="rn-badge {$s.estado_clase}">
                                {$s.estado_label}
                            </span>
                            <div style="display:flex; gap:4px; flex-wrap:wrap; justify-content:flex-end;">
                                {if $s.estado == 'datos_enviados'}
                                    <a class="rn-btn-upload" href="game.php?page=wallet&mode=verSolicitud&id={$s.id}">
                                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5.1 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.5-6.9A2 2 0 0 0 16.8 4H7.2a2 2 0 0 0-1.7 1.1z"/><path d="M12 10V2M8 5l4-3 4 3" opacity="0"/><path d="M12 4v6M9 6l3-3 3 3"/></svg> SUBIR COMPROBANTE
                                    </a>
                                {/if}
                                {if $s.estado == 'pendiente_sin_asignar' || $s.estado == 'pendiente_asignada' || $s.estado == 'datos_enviados'}
                                    <a class="rn-btn gray sm" href="game.php?page=wallet&mode=verSolicitud&id={$s.id}#modal_cancelar">
                                        <svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#ef4444"/></svg> Cancelar
                                    </a>
                                {/if}
                            </div>
                        </div>
                    </div>
                {/foreach}
            </div>
        {else}
            <div style="text-align:center; padding: 8px; color: var(--rn-text-muted); font-size: 10px;">
                No tenés solicitudes activas. ¡Podés crear una nueva! <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5.5 13.5 10 18l-6.5 3z"/><path d="M9 17c4 1 8-1 10-5"/><path d="M14 6l1-2.5M17.5 9l2.5-1M15.5 3.5 17 2"/></svg>
            </div>
        {/if}
    </div>

    <div class="rn-panel-full">
        <div class="rn-panel-title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8M16 17H8M10 9H8"/></svg> Movimientos recientes</div>

        {if $movimientos|@count > 0}
            <table class="rn-table">
                <thead>
                    <tr>
                        <th>Fecha</th>
                        <th>Tipo</th>
                        <th>Moneda</th>
                        <th>Cantidad</th>
                        <th>Detalle</th>
                    </tr>
                </thead>
                <tbody>
                    {foreach $movimientos as $mov}
                        <tr>
                            <td style="color: var(--rn-text-muted); font-size: 9px;">{$mov.fecha}</td>
                            <td>
                                {if $mov.tipo == 'inversion'}
                                    <span class="rn-badge ok">Inversión</span>
                                {elseif $mov.tipo == 'retiro'}
                                    <span class="rn-badge error">Retiro</span>
                                {elseif $mov.tipo == 'referido_inv'}
                                    <span class="rn-badge info">Ref. Inversión</span>
                                {elseif $mov.tipo == 'referido_ret'}
                                    <span class="rn-badge info">Ref. Retiro</span>
                                {elseif $mov.tipo == 'fondo_proyecto'}
                                    <span class="rn-badge info">Fondo Proyecto</span>
                                {elseif $mov.tipo == 'ajuste'}
                                    <span class="rn-badge gray">Ajuste</span>
                                {else}
                                    <span class="rn-badge">{$mov.tipo}</span>
                                {/if}
                            </td>
                            <td style="font-size: 9px;">
                                {if $mov.moneda == 'KYBER'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg> KYBER
                                {elseif $mov.moneda == 'NXT20'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg> NXT-20
                                {else}{$mov.moneda}{/if}
                            </td>
                            <td style="font-family: monospace; font-weight: 600; font-size: 9px;">{$mov.cantidad}</td>
                            <td style="color: var(--rn-text-muted); font-size: 9px;">{$mov.detalle|escape:'html'}</td>
                        </tr>
                    {/foreach}
                </tbody>
            </table>
        {else}
            <div style="text-align:center; padding: 8px; color: var(--rn-text-muted); font-size: 10px;">
                No hay movimientos todavía.
            </div>
        {/if}
    </div>

</div>

<script src="https://cdn.jsdelivr.net/npm/apexcharts@3.45.0/dist/apexcharts.min.js"></script>

<script>
window.addEventListener('load', function() {
    var chartEl = document.querySelector('#walletPoolChart');
    var priceEl = document.querySelector('#walletChartPrice');
    var timeWrap = document.querySelector('#walletChartTimes');
    var errorMsg = document.querySelector('#chart-error-msg');

    if (typeof ApexCharts === 'undefined') {
        if (errorMsg) {
            errorMsg.style.display = 'block';
            errorMsg.innerHTML = ' Error: No se pudo cargar la librería ApexCharts.';
        }
        return;
    }

    if (!chartEl) return;

    chartEl.style.height = '180px';
    chartEl.style.minHeight = '180px';
    chartEl.style.width = '100%';

    var chart = null;
    var currentHoras = 360; 

    function buildAnnotation(lastValue) {
        if (!lastValue) return {};
        return {
            yaxis: [{
                y: lastValue,
                borderColor: 'rgba(139, 92, 246, 0.6)',
                strokeDashArray: 4,
                label: {
                    text: Number(lastValue).toLocaleString('es-AR'),
                    position: 'left',
                    style: {
                        background: '#8b5cf6',
                        color: '#ffffff',
                        fontSize: '9px',
                        fontWeight: 'bold',
                        padding: { left: 4, right: 4, top: 2, bottom: 2 }
                    }
                }
            }]
        };
    }

    function buildOptions(categorias, kyberBanco) {
        var ultimo = kyberBanco.length > 0 ? kyberBanco[kyberBanco.length - 1] : null;

        return {
            chart: {
                type: 'line',
                height: 180,
                background: 'transparent',
                toolbar: { show: false },
                zoom: { enabled: false },
                animations: { enabled: true, speed: 600 },
                fontFamily: 'inherit',
                parentHeightOffset: 0
            },
            series: [
                { name: ' Kyber', data: kyberBanco, type: 'area' }
            ],
            xaxis: {
                categories: categorias,
                labels: {
                    style: { colors: '#64748b', fontSize: '8.5px' },
                    rotate: 0,
                    hideOverlappingLabels: true,
                    trim: true
                },
                axisBorder: { show: false },
                axisTicks: { show: false },
                tooltip: { enabled: false }
            },
            yaxis: {
                labels: {
                    style: { colors: '#64748b', fontSize: '8.5px' },
                    formatter: function(v) { return Number(v).toLocaleString('es-AR'); }
                },
                axisBorder: { show: false },
                axisTicks: { show: false }
            },
            stroke: {
                curve: 'smooth',
                width: 2,
                colors: ['#8b5cf6'],
                dashArray: [0]
            },
            fill: {
                type: ['gradient'],
                gradient: {
                    shade: 'dark',
                    type: 'vertical',
                    shadeIntensity: 0.3,
                    gradientToColors: ['#8b5cf6'],
                    inverseColors: false,
                    opacityFrom: 0.4,
                    opacityTo: 0.0,
                    stops: [0, 100]
                }
            },
            colors: ['#8b5cf6'],
            grid: {
                borderColor: 'rgba(148, 163, 184, 0.15)',
                strokeDashArray: 3,
                xaxis: { lines: { show: true } },
                yaxis: { lines: { show: true } },
                padding: { top: 0, right: 0, bottom: 0, left: 0 }
            },
            dataLabels: { enabled: false },
            markers: { size: 0, strokeWidth: 2, hover: { size: 4, sizeOffset: 0 } },
            tooltip: {
                theme: 'dark',
                style: { fontSize: '10px' },
                x: { show: true },
                y: {
                    formatter: function(v) {
                        return Number(v).toLocaleString('es-AR') + ' Kyber';
                    }
                },
                marker: { show: true },
                followCursor: true
            },
            annotations: buildAnnotation(ultimo),
            noData: {
                text: 'Aún no hay datos suficientes...',
                align: 'center',
                verticalAlign: 'middle',
                style: { color: '#94a3b8', fontSize: '11px' }
            },
            legend: { show: false }
        };
    }

    function cargarGrafico() {
        fetch('game.php?page=wallet&mode=getGrafico&horas=' + currentHoras)
            .then(function(r) { 
                if(!r.ok) throw new Error('Error HTTP: ' + r.status);
                return r.json(); 
            })
            .then(function(data) {
                var categorias = data.map(function(d) { return d.fecha; });
                var kyberBanco = data.map(function(d) { return Number(d.kyber_banco) || 0; });

                if (kyberBanco.length > 0 && priceEl) {
                    var ultimo = kyberBanco[kyberBanco.length - 1];
                    priceEl.textContent = Number(ultimo).toLocaleString('es-AR');
                }

                if (!chart) {
                    chart = new ApexCharts(chartEl, buildOptions(categorias, kyberBanco));
                    chart.render();
                } else {
                    var ultimoVal = kyberBanco.length > 0 ? kyberBanco[kyberBanco.length - 1] : null;
                    chart.updateOptions({
                        xaxis: { categories: categorias },
                        annotations: buildAnnotation(ultimoVal)
                    }, false, false);
                    chart.updateSeries([
                        { name: ' Kyber', data: kyberBanco }
                    ]);
                }
            })
            .catch(function(err) {
                console.error('Error cargando gráfico:', err);
                if (errorMsg) {
                    errorMsg.style.display = 'block';
                    errorMsg.innerHTML = ' Error: ' + err.message;
                }
            });
    }

    if (timeWrap) {
        timeWrap.addEventListener('click', function(e) {
            var btn = e.target.closest('.rn-time-btn');
            if (!btn) return;
            var horas = parseInt(btn.getAttribute('data-horas'), 10);
            if (isNaN(horas)) return;

            var hermanos = timeWrap.querySelectorAll('.rn-time-btn');
            for (var i = 0; i < hermanos.length; i++) {
                hermanos[i].classList.remove('active');
            }
            btn.classList.add('active');

            currentHoras = horas;
            cargarGrafico();
        });
    }

    cargarGrafico();
    setInterval(cargarGrafico, 60 * 60 * 1000); 
});
</script>
</div>

{/block}