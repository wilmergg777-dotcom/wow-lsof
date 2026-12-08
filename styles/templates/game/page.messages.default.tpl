{block name="title" prepend}Mensajes{/block}
{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ============================================================
   MENSAJES v7.1 (AstroIO v2.4.31) — Rediseño estilo fotos v69
   - Cero emojis: todos los iconos son SVG dibujados por código
   - Pestañas Recibidos / Enviados / Público (tipo 50)
   - Lector estable al abrir / reabrir (sin recargar la lista)
   - Botón Bloqueados con modal (tabla msg_blocked, se crea sola)
   - Contador de no leídos del tab en data-unread
   ============================================================ *}
{literal}
<style>
/* === ASTROIO v3.0 (base común de la interfaz) === */
#content h1, #content h2, #content h3, #content h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
#content a { color:#00e0ff; text-decoration:none; transition:.2s ease }
#content a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
#content table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
#content table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
#content input[type=text], #content input[type=password], #content input[type=email], #content input[type=number], #content select, #content textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
#content input[type=text]:focus, #content input[type=password]:focus, #content input[type=email]:focus, #content input[type=number]:focus, #content select:focus, #content textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
#content textarea { width:100%; resize:vertical; font-family:inherit }
#content select option { background:#0f172a; color:#cbd5e1 }
</style>
{/literal}

<style>
/* ============================================================
   MENSAJES v7.1 — interfaz completa (estilo fotos v69)
   ============================================================ */
.content_page { padding: 0 !important; margin: 0 !important; background: transparent !important; }

.msg-wrapper {
    display: flex; flex-direction: column;
    min-height: 480px; height: calc(100vh - 170px);
    max-height: 900px; max-width: 1180px; margin: 0 auto;
    background: rgba(10, 14, 28, 0.72);
    backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(0, 224, 255, 0.22);
    border-radius: 12px; overflow: hidden;
    color: #cbd5e1; font-family: 'Inter', 'Segoe UI', sans-serif;
    box-shadow: 0 10px 40px rgba(0,0,0,.45);
}

/* ---------- CABECERA ---------- */
.msg-header { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; background: rgba(13, 18, 36, 0.85); border-bottom: 1px solid rgba(0, 224, 255, 0.18); }
.msg-header h2 { margin: 0; font-size: 19px; color: #fff; display: flex; align-items: center; gap: 10px; font-weight: 700; }
.msg-title-icon { width: 34px; height: 34px; border-radius: 9px; background: rgba(0, 212, 255, 0.12); border: 1px solid rgba(0, 212, 255, 0.35); display: flex; align-items: center; justify-content: center; color: #00d4ff; flex-shrink: 0; }
.msg-title-icon svg { width: 18px; height: 18px; }
.msg-header-btns { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

.msg-btn { padding: 8px 14px; border-radius: 7px; font-size: 12.5px; font-weight: 700; cursor: pointer; border: none; display: inline-flex; align-items: center; gap: 7px; transition: 0.2s; font-family: inherit; }
.msg-btn svg { width: 14px; height: 14px; flex-shrink: 0; }
.msg-btn-danger { background: rgba(239, 68, 68, 0.12); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.5); }
.msg-btn-danger:hover { background: #ef4444; color: #fff; box-shadow: 0 0 14px rgba(239,68,68,.4); }
.msg-btn-primary { background: #00d4ff; color: #04121c; }
.msg-btn-primary:hover { box-shadow: 0 0 16px rgba(0, 212, 255, 0.65); }
.msg-btn-neutral { background: rgba(148, 163, 184, 0.08); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.35); }
.msg-btn-neutral:hover { border-color: #00d4ff; color: #fff; }
.msg-btn-success { background: rgba(0, 212, 255, 0.12); color: #00d4ff; border: 1px solid rgba(0, 212, 255, 0.45); }
.msg-btn-success:hover { background: #00d4ff; color: #04121c; }

/* ---------- PESTAÑAS PRINCIPALES ---------- */
.msg-tabs { display: flex; gap: 10px; padding: 12px 20px 4px 20px; background: transparent; }
.msg-tab { padding: 9px 18px; font-size: 13px; font-weight: 700; color: #94a3b8; border-radius: 8px; cursor: pointer; transition: 0.2s; background: rgba(30, 41, 59, 0.5); border: 1px solid transparent; display: inline-flex; align-items: center; gap: 7px; font-family: inherit; }
.msg-tab svg { width: 14px; height: 14px; }
.msg-tab:hover { background: rgba(0, 212, 255, 0.1); color: #fff; }
.msg-tab.active { background: #00d4ff; color: #04121c; font-weight: 800; }

/* ---------- FILTROS ---------- */
.msg-subtabs { display: flex; flex-wrap: wrap; gap: 6px; padding: 10px 20px 12px 20px; background: transparent; border-bottom: 1px solid rgba(0, 224, 255, 0.1); }
.msg-subtab { padding: 6px 14px; font-size: 11px; font-weight: 600; color: #94a3b8; background: rgba(0, 0, 0, 0.3); border: 1px solid rgba(0, 212, 255, 0.15); border-radius: 20px; cursor: pointer; transition: 0.2s; position: relative; font-family: inherit; }
.msg-subtab:hover { border-color: #00d4ff; color: #fff; }
.msg-subtab.active { background: #00d4ff; border-color: #00d4ff; color: #04121c; font-weight: 700; }
.msg-subtab.has-unread { border-color: rgba(0, 212, 255, 0.55); color: #7dd3fc; }
.msg-subtab.has-unread::after { content: ''; display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #00d4ff; box-shadow: 0 0 6px rgba(0, 212, 255, 0.9); margin-left: 7px; vertical-align: middle; animation: subtle-pulse 2.5s ease-in-out infinite; }
@keyframes subtle-pulse { 0%, 100% { box-shadow: 0 0 6px rgba(0, 212, 255, 0.9); } 50% { box-shadow: 0 0 10px rgba(0, 212, 255, 1); } }

/* ---------- CUERPO: LISTA + LECTOR ---------- */
.msg-body { display: flex; flex: 1; overflow: hidden; min-height: 0; }
.msg-list { width: 380px; flex-shrink: 0; border-right: 1px solid rgba(0, 224, 255, 0.15); overflow-y: auto; background: rgba(0,0,0,0.14); }
.msg-list::-webkit-scrollbar, .msg-reader::-webkit-scrollbar { width: 6px; }
.msg-list::-webkit-scrollbar-thumb, .msg-reader::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }
.msg-reader { flex: 1; padding: 18px 22px; overflow-y: auto; background: transparent; display: flex; flex-direction: column; min-width: 0; }

.msg-item { padding: 11px 14px; border-bottom: 1px solid rgba(255,255,255,0.05); cursor: pointer; display: flex; gap: 10px; align-items: center; transition: 0.2s; position: relative; }
.msg-item:hover { background: rgba(0, 212, 255, 0.06); }
.msg-item.unread { border-left: 3px solid #00d4ff; background: rgba(0, 212, 255, 0.05); }
.msg-item.active { background: rgba(0, 212, 255, 0.14); border-left: 3px solid #00d4ff; }
.msg-item.unread::after { content: ''; position: absolute; right: 12px; top: 50%; transform: translateY(-50%); width: 8px; height: 8px; background: #00d4ff; border-radius: 50%; box-shadow: 0 0 8px rgba(0, 212, 255, 0.8); }
.msg-avatar { width: 34px; height: 34px; background: #16203a; border: 1px solid rgba(0,212,255,0.25); border-radius: 9px; display: flex; align-items: center; justify-content: center; color: #00d4ff; flex-shrink: 0; }
.msg-avatar svg { width: 16px; height: 16px; }
.msg-item-body { flex: 1; overflow: hidden; min-width: 0; }
.msg-item-sender { font-size: 11.5px; color: #00d4ff; font-weight: 700; margin-bottom: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.msg-item-subject { font-size: 12.5px; color: #fff; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.msg-item.unread .msg-item-subject { color: #ffffff; font-weight: 700; }
.msg-item:not(.unread) .msg-item-subject { color: #94a3b8; font-weight: 500; }
.msg-item:not(.unread) .msg-item-sender { color: #64748b; }
.msg-item:not(.unread) { opacity: 0.88; }
.msg-item-date { font-size: 10px; color: #64748b; white-space: nowrap; align-self: center; margin-left: 8px; flex-shrink: 0; }

/* ---------- LECTOR ---------- */
.msg-reader-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.msg-reader-header { border-bottom: 1px solid rgba(0, 212, 255, 0.14); padding-bottom: 14px; margin-bottom: 16px; }
.msg-reader-header h3 { color: #fff; margin: 0; font-size: 19px; font-weight: 700; line-height: 1.35; }
.msg-reader-close { background: rgba(148,163,184,.08); border: 1px solid rgba(148,163,184,.3); color: #94a3b8; width: 30px; height: 30px; border-radius: 7px; cursor: pointer; font-size: 16px; line-height: 1; transition: .2s; flex-shrink: 0; }
.msg-reader-close:hover { color: #fff; border-color: #00d4ff; }
.msg-reader-meta { font-size: 12px; color: #94a3b8; margin-top: 10px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.msg-chip { display: inline-flex; align-items: center; padding: 2px 10px; border-radius: 20px; font-size: 11px; font-weight: 800; letter-spacing: .3px; }
.chip-50   { background: rgba(34,197,94,.15);  color: #4ade80; border: 1px solid rgba(34,197,94,.45); }
.chip-1    { background: rgba(0,212,255,.12);  color: #00d4ff; border: 1px solid rgba(0,212,255,.45); }
.chip-2    { background: rgba(249,115,22,.12); color: #fb923c; border: 1px solid rgba(249,115,22,.45); }
.chip-3    { background: rgba(239,68,68,.12);  color: #f87171; border: 1px solid rgba(239,68,68,.45); }
.chip-4    { background: rgba(168,85,247,.12); color: #c084fc; border: 1px solid rgba(168,85,247,.45); }
.chip-0    { background: rgba(250,204,21,.12); color: #facc15; border: 1px solid rgba(250,204,21,.45); }
.chip-15   { background: rgba(59,130,246,.12); color: #60a5fa; border: 1px solid rgba(59,130,246,.45); }
.chip-999  { background: rgba(148,163,184,.12);color: #94a3b8; border: 1px solid rgba(148,163,184,.45); }
.chip-5, .chip-99 { background: rgba(148,163,184,.12); color: #94a3b8; border: 1px solid rgba(148,163,184,.45); }

/* FIX v2.4.31 "el mensaje se pinta mal": el texto guardado trae <br> + \n
   (makebr). Con pre-wrap salían DOBLES saltos y el cuadro quedaba descuadrado.
   white-space normal deja un solo salto por <br>. */
.msg-reader-body { font-size: 13.5px; line-height: 1.75; color: #cbd5e1; white-space: normal; word-wrap: break-word; overflow-wrap: break-word; flex: 1; }
.msg-reader-body a { color: #00e0ff; }

.msg-reader-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: auto; padding-top: 18px; }

/* ---------- INFORMES DE ESPIONAJE dentro del lector (se mantiene) ---------- */
.spyRaport { font-size: 11px !important; color: #cbd5e1 !important; width: 100% !important; display: block !important; }
.spyRaportHead { font-size: 13px !important; font-weight: bold !important; padding: 10px 0 !important; text-align: left !important; border-bottom: 1px solid rgba(255,255,255,0.1) !important; margin-bottom: 10px !important; }
.spyRaportHead a { color: #00e0ff !important; text-decoration: none !important; }
.spyRaportContainer { display: block !important; margin-bottom: 15px !important; background: rgba(0,0,0,0.2) !important; border: 1px solid rgba(255,255,255,0.05) !important; border-radius: 6px !important; padding: 10px !important; }
.spyRaportContainerHead { font-size: 12px !important; font-weight: bold !important; padding: 5px 10px !important; margin: -10px -10px 10px -10px !important; background: rgba(255,255,255,0.05) !important; border-bottom: 1px solid rgba(255,255,255,0.1) !important; border-radius: 6px 6px 0 0 !important; text-align: center !important; text-transform: uppercase !important; color: #fff !important; }
.spyRaportContainerRow { display: flex !important; flex-wrap: wrap !important; padding: 4px 0 !important; border-bottom: 1px dotted rgba(255,255,255,0.1) !important; align-items: center !important; margin: 0 !important; clear: both !important; }
.spyRaportContainerRow:last-child { border-bottom: none !important; }
.spyRaportContainerCell { width: 50% !important; box-sizing: border-box !important; font-size: 11px !important; line-height: 1.3 !important; padding: 2px 5px !important; display: block !important; float: none !important; margin: 0 !important; }
.spyRaportContainerCell:nth-child(odd) { text-align: left !important; color: #e2e8f0 !important; }
.spyRaportContainerCell:nth-child(even) { text-align: right !important; color: #00e0ff !important; font-weight: bold !important; font-family: 'Courier New', monospace !important; }
.spyRaportFooter { margin-top: 10px !important; padding-top: 10px !important; border-top: 1px solid rgba(255,255,255,0.1) !important; text-align: center !important; font-size: 11px !important; margin-bottom: 0 !important; padding-bottom: 0 !important; }
.spyRaportFooter a { display: inline-block !important; margin: 4px !important; padding: 6px 16px !important; background: rgba(0, 224, 255, 0.1) !important; border: 1px solid rgba(0, 224, 255, 0.4) !important; border-radius: 4px !important; color: #00e0ff !important; text-decoration: none !important; font-weight: bold !important; transition: all 0.2s ease !important; }
.spyRaportFooter a:hover { background: rgba(0, 224, 255, 0.3) !important; box-shadow: 0 0 10px rgba(0, 224, 255, 0.5) !important; color: #fff !important; }
.msg-reader-body > div:last-child { margin-bottom: 0 !important; padding-bottom: 0 !important; }

/* ---------- VACÍOS ---------- */
.msg-empty { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; min-height: 180px; color: #475569; text-align: center; padding: 40px 20px; }
.msg-empty svg { width: 46px; height: 46px; margin-bottom: 14px; opacity: 0.4; }
.msg-empty p { margin: 0; font-size: 13px; }

/* ---------- MODALES ---------- */
.msg-modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,0.75); backdrop-filter: blur(6px); display: none; align-items: center; justify-content: center; z-index: 9999; }
.msg-modal-bg.open { display: flex; }
.msg-modal { background: #0d1226; border: 1px solid #1e293b; border-radius: 12px; width: 520px; max-width: 95%; padding: 24px; box-shadow: 0 20px 60px rgba(0,0,0,0.9); box-sizing: border-box; max-height: 88vh; overflow-y: auto; }
.msg-modal h3 { color: #fff; margin: 0 0 16px 0; font-size: 17px; display: flex; align-items: center; justify-content: space-between; }
.msg-modal-x { cursor: pointer; color: #64748b; font-size: 22px; line-height: 1; }
.msg-modal-x:hover { color: #fff; }
.msg-modal label { display: block; font-size: 11px; color: #94a3b8; font-weight: 700; margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.6px; }
.msg-modal input, .msg-modal textarea { width: 100%; padding: 10px 12px; margin-bottom: 15px; background: rgba(0,0,0,0.4); border: 1px solid #334155; border-radius: 6px; color: #fff; font-family: inherit; font-size: 13px; box-sizing: border-box; }
.msg-modal input:focus, .msg-modal textarea:focus { border-color: #00d4ff; outline: none; box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.15); }
.msg-modal textarea { min-height: 180px; resize: vertical; }
.msg-modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 5px; }
.msg-btn-cancel { background: transparent; border: 1px solid #334155; color: #94a3b8; padding: 9px 18px; border-radius: 6px; cursor: pointer; font-weight: 700; font-size: 13px; font-family: inherit; }
.msg-btn-cancel:hover { border-color: #fff; color: #fff; }
.msg-btn-send { background: #00d4ff; border: none; color: #04121c; padding: 9px 18px; border-radius: 6px; cursor: pointer; font-weight: 800; font-size: 13px; font-family: inherit; }
.msg-btn-send:hover { box-shadow: 0 0 12px rgba(0, 212, 255, 0.6); }

/* ---------- MODAL BLOQUEADOS ---------- */
.blk-desc { font-size: 12px; color: #94a3b8; margin: -6px 0 14px 0; line-height: 1.5; }
.blk-list { display: flex; flex-direction: column; gap: 6px; margin-bottom: 16px; }
.blk-empty { font-size: 12px; color: #64748b; text-align: center; padding: 10px 0; margin: 0; }
.blk-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; background: rgba(148,163,184,.06); border: 1px solid rgba(148,163,184,.2); border-radius: 7px; padding: 8px 12px; }
.blk-row b { color: #e2e8f0; font-size: 13px; }
.blk-row small { color: #64748b; font-size: 10px; }
.blk-row .blk-del { background: transparent; border: 1px solid rgba(239,68,68,.4); color: #f87171; width: 26px; height: 26px; border-radius: 6px; cursor: pointer; font-size: 13px; line-height: 1; transition: .2s; flex-shrink: 0; }
.blk-row .blk-del:hover { background: #ef4444; color: #fff; }
.blk-row-left { display: flex; flex-direction: column; gap: 1px; min-width: 0; }

/* ---------- RESPONSIVE MÓVIL ---------- */
@media (max-width: 768px) {
    .msg-body { flex-direction: column !important; overflow: visible !important; }
    .msg-list { width: 100% !important; max-height: 40vh !important; border-right: none !important; border-bottom: 1px solid rgba(0, 224, 255, 0.15) !important; box-sizing: border-box !important; }
    .msg-reader { width: 100% !important; min-height: 55vh !important; padding: 14px !important; box-sizing: border-box !important; }
    .msg-header { flex-direction: column !important; align-items: stretch !important; gap: 10px !important; padding: 12px 14px !important; }
    .msg-header h2 { justify-content: center !important; }
    .msg-header-btns { justify-content: center !important; }
    .msg-btn { flex: 1 1 auto; justify-content: center; font-size: 12px; padding: 10px 12px; }
    .msg-tabs, .msg-subtabs { padding: 8px 10px !important; justify-content: center !important; flex-wrap: wrap; }
    .msg-subtab { font-size: 10px; padding: 5px 10px; }
    .msg-wrapper { height: auto !important; max-height: none !important; min-height: 0 !important; width: 100% !important; max-width: 100% !important; border-radius: 8px !important; }
}
</style>

<div class="msg-wrapper">

    <div class="msg-header">
        <h2>
            <span class="msg-title-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7l9 6 9-6M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2z"/></svg></span>
            Mensajes
        </h2>
        <div class="msg-header-btns">
            <button class="msg-btn msg-btn-success" onclick="Message.markAllRead();">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg>
                Marcar todo leído
            </button>
            <button class="msg-btn msg-btn-danger" onclick="if(confirm('¿Borrar TODOS los mensajes de esta bandeja?'))Message.deleteAll();">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2"/><path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14z"/></svg>
                Eliminar Todos
            </button>
            <button class="msg-btn msg-btn-neutral" onclick="Message.openBlockModal();">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/></svg>
                Bloqueados
            </button>
            <button class="msg-btn msg-btn-primary" onclick="Message.openNewMessage();">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/></svg>
                Nuevo Mensaje
            </button>
        </div>
    </div>

    <div class="msg-tabs">
        <button class="msg-tab" id="msg_tab_100" onclick="Message.getMessages(100,1); Message.setActive(this);">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.45 5.11L2 12v6a2 2 0 002 2h16a2 2 0 002-2v-6l-3.45-6.89A2 2 0 0016.76 4H7.24a2 2 0 00-1.79 1.11z"/></svg>
            Recibidos
        </button>
        <button class="msg-tab" id="msg_tab_999" onclick="Message.getMessages(999,1); Message.setActive(this);">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/></svg>
            Enviados
        </button>
        <button class="msg-tab" id="msg_tab_50" onclick="Message.getMessages(50,1); Message.setActive(this);">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg>
            Público
        </button>
    </div>

    <div class="msg-subtabs">
        <button class="msg-subtab active" id="tab_cat_100"
                data-category="100"
                data-unread="{$CategoryList.100.unread|default:0}"
                onclick="Message.getMessages(100,1); Message.setActive(this);">Todos</button>

        <button class="msg-subtab" id="tab_cat_101"
                data-category="101"
                data-unread="{$CategoryList.101.unread|default:0}"
                onclick="Message.getMessages(101,1); Message.setActive(this);">No leídos</button>

        <button class="msg-subtab" id="tab_cat_1"
                data-category="1"
                data-unread="{$CategoryList.1.unread|default:0}"
                onclick="Message.getMessages(1,1); Message.setActive(this);">Jugadores</button>

        <button class="msg-subtab" id="tab_cat_2"
                data-category="2"
                data-unread="{$CategoryList.2.unread|default:0}"
                onclick="Message.getMessages(2,1); Message.setActive(this);">Alianza</button>

        <button class="msg-subtab" id="tab_cat_4"
                data-category="4"
                data-unread="{$CategoryList.4.unread|default:0}"
                onclick="Message.getMessages(4,1); Message.setActive(this);">Sistema</button>

        <button class="msg-subtab" id="tab_cat_3"
                data-category="3"
                data-unread="{$CategoryList.3.unread|default:0}"
                onclick="Message.getMessages(3,1); Message.setActive(this);">Batallas</button>

        <button class="msg-subtab" id="tab_cat_0"
                data-category="0"
                data-unread="{$CategoryList.0.unread|default:0}"
                onclick="Message.getMessages(0,1); Message.setActive(this);">Espionaje</button>

        <button class="msg-subtab" id="tab_cat_15"
                data-category="15"
                data-unread="{$CategoryList.15.unread|default:0}"
                onclick="Message.getMessages(15,1); Message.setActive(this);">Expediciones</button>
    </div>

    <div class="msg-body">
        <div class="msg-list" id="message_list">
            <div class="msg-empty">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 7l9 6 9-6M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2z"/></svg>
                <p>Cargando mensajes...</p>
            </div>
        </div>
        <div class="msg-reader" id="message_content">
            <div class="msg-empty">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 7l9 6 9-6M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2z"/></svg>
                <p>Selecciona un mensaje para leerlo</p>
            </div>
        </div>
    </div>
</div>

{* ---------- MODAL NUEVO MENSAJE ---------- *}
<div class="msg-modal-bg" id="newMsgModal">
    <div class="msg-modal">
        <h3>Nuevo Mensaje <span class="msg-modal-x" onclick="Message.closeNewMessage();">&times;</span></h3>
        <label>Destinatario</label>
        <input type="text" id="new_msg_to" placeholder="Escribe el nombre del jugador...">
        <label>Asunto</label>
        <input type="text" id="new_msg_subject" placeholder="Asunto del mensaje...">
        <label>Mensaje</label>
        <textarea id="new_msg_body" rows="10" placeholder="Escribe tu mensaje aquí..."></textarea>
        <div class="msg-modal-actions">
            <button class="msg-btn-cancel" onclick="Message.closeNewMessage();">Cancelar</button>
            <button class="msg-btn-send" onclick="Message.sendMessage();">Enviar</button>
        </div>
    </div>
</div>

{* ---------- MODAL BLOQUEADOS (foto 3) ---------- *}
<div class="msg-modal-bg" id="blkModal">
    <div class="msg-modal">
        <h3>Bloqueados <span class="msg-modal-x" onclick="Message.closeBlockModal();">&times;</span></h3>
        <p class="blk-desc">Los mensajes de los remitentes bloqueados no aparecen en tu bandeja de Recibidos.</p>
        <div class="blk-list" id="blk_list">
            <p class="blk-empty">Cargando...</p>
        </div>
        <label>Bloquear remitente</label>
        <input type="text" id="blk_name" placeholder="Nombre exacto del jugador..." maxlength="64">
        <div class="msg-modal-actions">
            <button class="msg-btn-cancel" onclick="Message.closeBlockModal();">Cerrar</button>
            <button class="msg-btn-send" onclick="Message.blockSender();">Bloquear</button>
        </div>
    </div>
</div>

<script>
/* ═══════════════════════════════════════════════════════════
   Arranque: cargar SIEMPRE una bandeja al entrar (fix del
   "no sale la interfaz de mensajes"). Si la URL trae
   &category=X se usa esa; si no, "Todos" (100).
   ═══════════════════════════════════════════════════════════ */
document.addEventListener('DOMContentLoaded', function() {
    Message.pintarBotonesNoLeidos();
    var startCat = {$category|default:0};
    var startSide = {$side|default:1};
    if (!startCat) startCat = 100;
    Message.getMessages(startCat, startSide);
    Message.marcarTabActivo(startCat);
});
</script>

{/block}
{block name="script" append}</div>

{/block}