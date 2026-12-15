{block name="title" prepend}{$LNG.lm_galaxy}{/block}
{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>


{* ============================================================
   GALAXIA 3D (rama xnova3d) — la galaxia es un visor 3D a
   pantalla completa. La tabla antigua desaparece; sus datos
   pasan a un panel HUD con DOS tablas:
     1. TABLA DE GALAXIA · POSICIONES 1-16 (del sistema actual)
     2. PUNTUACIÓN · TOP DEL UNIVERSO (%%STATPOINTS%% del juego)
   En móvil, las dos tablas cambian con pestañas.
   Acciones reales: doit()/doitAst() (galaxy.js) y fleetTable.
   Navegación sin recargar: game.php?page=galaxy&mode=fetch
   (misma base de datos que el cliente clásico).
   ============================================================ *}

{literal}
<style>
/* ====== contenedor 3D ====== */
#ag3d_app {
    position: relative; width: 100%;
    box-sizing: border-box;
    height: calc(100vh - 96px); min-height: 560px; /* v2.4.17: mas altura en PC, antes 150px y se cortaba */
    background: #0a101e; border-radius: 12px; overflow: hidden;
    font-family: 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    color: #cbd5e1;
    border: 1px solid #1e293b;
}
#ag3d_app::after {
    content: ''; position: absolute; inset: 0; pointer-events: none; z-index: 30;
    background:
        repeating-linear-gradient(0deg, rgba(255,255,255,0.014) 0 1px, transparent 1px 3px),
        radial-gradient(ellipse at center, transparent 55%, rgba(5,8,16,0.55) 100%);
}
#ag3d_canvas { position: absolute; inset: 0; z-index: 1; }
#ag3d_canvas canvas { width: 100%; height: 100%; display: block; }

/* ====== topbar HUD ====== */
#ag3d_top {
    position: absolute; top: 0; left: 0; right: 0; z-index: 40;
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    padding: 8px 14px;
    background: rgba(11,16,30,0.72);
    backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
    border-bottom: 2px solid #00ccff;
    box-shadow: 0 4px 20px rgba(0,0,0,.5);
}
#ag3d_marca { font-weight: 700; letter-spacing: 2px; font-size: 15px; color: #fff; white-space: nowrap; }
#ag3d_marca .cian { color: #00e0ff; }
#ag3d_marca .sub { font-size: 9px; letter-spacing: 3px; color: #94a3b8; font-weight: 400; margin-left: 8px; }
.ag3d_chip {
    font-family: 'Courier New', monospace; font-size: 11px; color: #fbbf24;
    background: rgba(0,0,0,.35); border: 1px solid #1e293b;
    border-radius: 8px; padding: 4px 10px; white-space: nowrap;
}
.ag3d_cnts { display: flex; gap: 12px; flex-wrap: wrap; font-size: 10.5px; color: #94a3b8; font-weight: 600; }
.ag3d_cnts b { color: #66ff99; font-family: 'Courier New', monospace; }
#ag3d_top .der { margin-left: auto; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.ag3d_btn {
    background: linear-gradient(180deg, #004488, #00aaff);
    border: 1px solid #00e0ff; color: #fff; cursor: pointer;
    font-size: 11px; font-weight: 700; letter-spacing: .5px;
    padding: 5px 12px; border-radius: 7px; white-space: nowrap;
    font-family: inherit; transition: all .18s;
}
.ag3d_btn:hover { box-shadow: 0 0 12px rgba(0,224,255,.5); }
.ag3d_btn-oro { background: linear-gradient(180deg, #7a5200, #b8860b); border-color: #fbbf24; }
.ag3d_toggle { display: none; }

/* ====== paneles HUD ====== */
.ag3d_panel {
    position: absolute; z-index: 35;
    background: rgba(15,23,42,0.80);
    backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
    border: 1px solid #1e293b; border-radius: 10px;
    box-shadow: 0 4px 20px rgba(0,0,0,.5);
    padding: 12px; overflow-y: auto;
    scrollbar-width: thin; scrollbar-color: rgba(0,224,255,.35) transparent;
}
.ag3d_panel::before, .ag3d_panel::after { content: ''; position: absolute; width: 14px; height: 14px; pointer-events: none; }
.ag3d_panel::before { top: -1px; left: -1px; border-top: 2px solid #00e0ff; border-left: 2px solid #00e0ff; border-top-left-radius: 10px; }
.ag3d_panel::after { bottom: -1px; right: -1px; border-bottom: 2px solid #00e0ff; border-right: 2px solid #00e0ff; border-bottom-right-radius: 10px; }

/* v2.4.34 (petición del propietario): la cabecera verde y el panel rojo se
   eliminan; queda SOLO la barra de navegación G/S flotante arriba-izquierda */
#ag3d_navbar {
    /* v7.13: max-width de seguridad — la barra nunca puede pasar del borde
       derecho del visor (en movil S» e IR quedaban fuera de la pantalla) */
    position: absolute; top: 12px; left: 12px; right: auto; max-width: calc(100% - 24px); box-sizing: border-box; z-index: 40;
    background: rgba(11,16,30,0.78); border: 1px solid rgba(0,204,255,.4); border-radius: 10px;
    padding: 8px 10px; box-shadow: 0 4px 14px rgba(0,0,0,.5);
    backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
}
#ag3d_navbar .ag3d_nav { margin-bottom: 0; flex-wrap: nowrap; }
#ag3d_det { top: 14px; right: 12px; width: clamp(272px, 22vw, 322px); max-height: calc(100% - 26px); display: none; }
/* el panel OBJETIVO SOLO se abre al marcar un planeta */
#ag3d_app.det-open #ag3d_det { display: block; }

.ag3d_pt-titulo {
    font-size: 11px; letter-spacing: 2px; color: #00e0ff;
    border-bottom: 1px solid rgba(0,204,255,.2);
    padding-bottom: 6px; margin-bottom: 8px;
    display: flex; justify-content: space-between; align-items: center; gap: 6px; flex-wrap: wrap;
}
.ag3d_pt-titulo .mono { font-family: 'Courier New', monospace; letter-spacing: 1px; }
.ag3d_orden { display: inline-flex; gap: 4px; }

/* navegación G/S */
.ag3d_nav { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; margin-bottom: 10px; }
.ag3d_mini {
    background: rgba(0, 68, 136, 0.8); border: 1px solid #00e0ff; color: #fff;
    border-radius: 5px; cursor: pointer; padding: 5px 8px;
    font-size: 11px; font-weight: 700; font-family: inherit; letter-spacing: .5px;
    transition: all .15s; white-space: nowrap;
}
.ag3d_mini:hover { background: rgba(0, 119, 204, 0.9); box-shadow: 0 0 8px rgba(0,224,255,.45); }
.ag3d_mini.activo { background: #00e0ff; color: #001522; }
.ag3d_nav input {
    width: 48px; background: #000; color: #0ff; border: 1px solid #00ccff;
    border-radius: 4px; text-align: center; padding: 4px 2px;
    font-family: 'Courier New', monospace; font-size: 12px;
}
.ag3d_nav .sep { width: 6px; }
.ag3d_ir {
    background: linear-gradient(180deg, #0066cc, #0099ff);
    border: 1px solid #00e0ff; color: #fff; font-weight: 700;
    border-radius: 5px; cursor: pointer; padding: 5px 14px; font-size: 11px; letter-spacing: 1px;
    font-family: inherit;
}
.ag3d_ir:hover { box-shadow: 0 0 10px rgba(0,204,255,.5); }

/* dos tablas */
.ag3d_sub {
    font-size: 10px; letter-spacing: 1.5px; color: #00e0ff;
    margin: 6px 0 6px; display: flex; justify-content: space-between; align-items: center;
    flex-wrap: wrap; gap: 4px;
}
.ag3d_bloque { display: flex; flex-direction: column; min-height: 0; }
#ag3d_bloque_gal { flex: 1 1 auto; }
#ag3d_bloque_score { flex: 0 0 auto; margin-top: 8px; }
#ag3d_bloque_score .ag3d_twrap { flex: none; max-height: 172px; }
.ag3d_tabsmv { display: none; gap: 6px; margin-bottom: 8px; }
.ag3d_tabsmv .ag3d_mini { flex: 1; text-align: center; padding: 7px 4px; }

.ag3d_twrap {
    flex: 1; overflow: auto; border-radius: 8px; min-height: 0;
    border: 1px solid rgba(0,204,255,.15); background: rgba(0,0,0,.3);
}
table.ag3d_table { width: 100%; min-width: 292px; border-collapse: collapse; font-size: 10.5px; }
table.ag3d_table th {
    position: sticky; top: 0; z-index: 2;
    background: linear-gradient(135deg, #003366, #005599);
    color: #fff; padding: 4px 5px; font-size: 9px; letter-spacing: .5px; text-align: left;
    white-space: nowrap;
}
table.ag3d_table th:last-child, table.ag3d_table td:last-child { text-align: center; }
table.ag3d_table td { padding: 3px 4px; border-bottom: 1px solid rgba(0,204,255,.07); white-space: nowrap; }
table.ag3d_table td b { font-weight: 600; }
tr.fila { cursor: pointer; }
tr.fila:hover { background: rgba(0,204,255,.09); }
tr.sel { background: rgba(0,224,255,.14) !important; outline: 1px solid rgba(0,224,255,.4); outline-offset: -1px; }
tr.propio { box-shadow: inset 3px 0 0 #4a9eff; background: rgba(74,158,255,.10); }
td.pos { font-family: 'Courier New', monospace; color: #94a3b8; }
td.pts { text-align: right; font-family: 'Courier New', monospace; color: #fbbf24; }
td.rk { text-align: center; font-family: 'Courier New', monospace; font-size: 9px; color: #94a3b8; }
tr.vacia { cursor: pointer; }
tr.vacia td { color: #475569; font-style: italic; }
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 5px; vertical-align: middle; box-shadow: 0 0 6px currentColor; }
.tag-ally { color: #8fa3bf; font-size: 8.5px; }
.ico { font-size: 9px; margin-left: 2px; }
.tu-chip {
    font-size: 8px; letter-spacing: 1px; color: #001522; background: #4a9eff;
    border-radius: 6px; padding: 1px 5px; margin-left: 5px; font-weight: 700;
}

.ag3d_leyenda { display: flex; flex-wrap: wrap; gap: 5px 10px; padding-top: 8px; font-size: 9.5px; color: #94a3b8; }
.ag3d_leyenda i { width: 8px; height: 8px; border-radius: 50%; display: inline-block; margin-right: 3px; }
.ag3d_leyenda .ico { margin: 0 2px 0 0; }

/* panel detalle */
.kv { font-size: 12px; padding: 3px 0; display: flex; justify-content: space-between; gap: 8px; color: #e2e8f0; flex-wrap: wrap; }
.kv b { color: #00e0ff; font-family: 'Courier New', monospace; }
.kv .est { font-weight: 700; }
.acciones { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 10px; }
.btn-accion {
    padding: 7px 4px; border-radius: 7px; border: 1px solid; font-size: 11px;
    cursor: pointer; background: rgba(0,0,0,.35); color: #fff; font-family: inherit; font-weight: 600;
    transition: all .15s;
}
.btn-accion:hover { filter: brightness(1.25); box-shadow: 0 0 8px rgba(0,224,255,.3); }
.acc-espia { border-color: #00e0ff; }
.acc-ataca { border-color: #ff4488; }
.acc-trans { border-color: #4aff88; }
.acc-recic { border-color: #fbbf24; }
.acc-gestion { border-color: #4a9eff; }
.acc-exped { border-color: #b06cff; }
.acc-colon { border-color: #4aff88; }
.ag3d_nota { font-size: 9.5px; color: #94a3b8; margin-top: 10px; line-height: 1.5; }
.ag3d_nota a { color: #00e0ff; text-decoration: none; }
.ag3d_back {
    display: none; width: 100%; margin-bottom: 8px;
    background: rgba(0, 68, 136, 0.8); border: 1px solid #00e0ff; color: #fff;
    border-radius: 6px; cursor: pointer; padding: 6px; font-size: 11px; font-weight: 700;
    font-family: inherit;
}

/* hint + toasts + carga */
#ag3d_hint {
    position: absolute; bottom: 12px; left: 50%; transform: translateX(-50%);
    z-index: 34; font-size: 10.5px; color: #94a3b8;
    background: rgba(11,16,30,.6); border: 1px solid #1e293b;
    padding: 5px 14px; border-radius: 14px; white-space: nowrap;
}
#ag3d_toasts { position: absolute; top: 56px; left: 50%; transform: translateX(-50%); z-index: 50; display: flex; flex-direction: column; gap: 6px; pointer-events: none; width: max-content; max-width: 92%; }
.ag3d_toast {
    background: rgba(11,16,30,.9); border: 1px solid #00e0ff; color: #fff;
    padding: 8px 18px; border-radius: 20px; font-size: 12px;
    box-shadow: 0 0 18px rgba(0,224,255,.25);
    opacity: 0; transition: opacity .3s; text-align: center;
}
.ag3d_toast.visible { opacity: 1; }
#ag3d_carga {
    position: absolute; inset: 0; z-index: 60; background: #0a101e;
    display: flex; flex-direction: column; gap: 16px; align-items: center; justify-content: center;
    color: #00e0ff; letter-spacing: 3px; font-size: 12px; transition: opacity .5s;
}
.ag3d_aro { width: 44px; height: 44px; border: 3px solid rgba(0,224,255,.2); border-top-color: #00e0ff; border-radius: 50%; animation: ag3d_girar 1s linear infinite; }
@keyframes ag3d_girar { to { transform: rotate(360deg); } }

/* formulario de misiles (overlay dentro del visor) */
#ag3d_mis {
    position: absolute; top: 64px; left: 50%; transform: translateX(-50%);
    z-index: 45; width: min(420px, 94%);
    background: rgba(255, 68, 136, 0.08);
    backdrop-filter: blur(4px); -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 68, 136, 0.4);
    border-radius: 10px; padding: 10px 12px; font-size: 10.5px;
}
#ag3d_mis table { width: 100%; border-collapse: collapse; }
#ag3d_mis th {
    padding: 4px 6px; background: linear-gradient(135deg, #770022, #aa0044);
    color: #fff; font-weight: 700; font-size: 10.5px; border-bottom: 1px solid #ff4488;
}
#ag3d_mis td { padding: 4px 6px; color: #cbd5e1; }
#ag3d_mis input[type="text"] {
    padding: 3px 6px; background: rgba(0,0,0,.5); border: 1px solid rgba(255,68,136,.4);
    border-radius: 6px; color: #fff; font-family: 'Courier New', monospace; width: 50px;
}
#ag3d_mis select {
    padding: 3px 8px; background: rgba(0,0,0,.5); border: 1px solid rgba(255,68,136,.4);
    border-radius: 6px; color: #fff; font-weight: 600; cursor: pointer;
}
#ag3d_mis input[type="submit"] {
    padding: 6px 18px; background: linear-gradient(135deg, rgba(170,0,68,.9), rgba(204,34,102,.9));
    border: 1px solid #ff4488; border-radius: 8px; color: #fff; font-weight: 700; cursor: pointer;
    font-family: inherit;
}

/* ====== móvil (v2.4.20: anti-zoom de texto --fz + vista 3D amplia) ====== */
@media (max-width: 900px) {
    /* text-size-adjust: evita el "font boosting" del WebView dentro del HUD.
       El zoom de texto heredado del sistema (textZoom) se compensa con
       var(--fz): galaxy3d.js lo mide al cargar (1 limpio; ~0.66 con 1.5×). */
    #ag3d_app, #ag3d_app button, #ag3d_app input, #ag3d_app table {
        text-size-adjust: 100%; -webkit-text-size-adjust: 100%; }
    #ag3d_app { height: calc(100vh - 70px); height: calc(100dvh - 70px); min-height: 500px; }
    /* barra superior finísima */
    #ag3d_top { padding: 2px 5px; gap: 3px; }
    #ag3d_marca { font-size: calc(10px * var(--fz, 1)); letter-spacing: .5px; }
    #ag3d_marca .sub { display: none; }
    .ag3d_chip { font-size: calc(8px * var(--fz, 1)); padding: 1px 5px; }
    .ag3d_btn { font-size: calc(8.5px * var(--fz, 1)); line-height: 1.2; padding: 2px 6px; border-radius: 5px; letter-spacing: 0; }
    /* v7.13 — FIX barra G/S cortada en movil (foto del propietario 9/12/2026):
       ingame.css en movil fuerza a TODOS los botones "padding:10px 14px;
       font-size:13px; min-height:40px" con !important y war3d-adapt.css agranda
       todos los <button> del #content, asi que la barra G/S media 535px y se
       salia de la pantalla: S» e IR quedaban FUERA. Ahora la barra ocupa justo
       el ancho del visor (left+right 5px) y los botones vuelven al tamano
       compacto del HUD con !important para ganar a esas reglas globales.
       Verificado por render: todo visible desde 360px hasta PC. */
    #ag3d_navbar { top: 5px; left: 5px; right: 5px; width: auto; max-width: none; padding: 4px 6px; }
    #ag3d_navbar .ag3d_nav { flex-wrap: nowrap !important; gap: 3px !important; margin-bottom: 0; }
    #ag3d_navbar .ag3d_mini, #ag3d_navbar .ag3d_ir {
        padding: 3px 7px !important; min-height: 0 !important; height: auto !important;
        font-size: calc(10px * var(--fz, 1)) !important; line-height: 1.2 !important;
        border-radius: 6px !important; transform: none !important;
    }
    #ag3d_navbar .ag3d_mini:hover, #ag3d_navbar .ag3d_ir:hover { transform: none !important; }
    #ag3d_navbar .ag3d_ir { padding: 3px 9px !important; }
    #ag3d_navbar .ag3d_nav input {
        flex: 1 1 0 !important; min-width: 0 !important; width: auto !important;
        height: auto !important; min-height: 0 !important;
        padding: 3px 2px !important; font-size: calc(10px * var(--fz, 1)) !important;
    }
    #ag3d_navbar .ag3d_nav .sep { width: 3px; }
    /* panel de posiciones ALTO: caben las 16 posiciones sin scroll.
       v7.16 — OBJETIVO compacto en la esquinita superior derecha (foto del
       propietario 9/12/2026): antes era una hoja inferior que cubria el 62%
       de la pantalla y tapaba la galaxia entera. Ahora es una tarjeta pequeña
       bajo la barra G/S, a la derecha; la galaxia sigue viéndose debajo. */
    #ag3d_det { top: 40px; bottom: auto; left: auto; right: 5px; width: min(62vw, 224px); max-height: calc(100% - 50px); display: none; padding: 7px 8px; }
    #ag3d_det .det-img { width: 34px; height: 34px; }
    #ag3d_det .kv { font-size: calc(10px * var(--fz, 1)); padding: 2px 0; }
    #ag3d_det .btn-accion { padding: 4px 2px !important; min-height: 0 !important; height: auto !important; font-size: calc(9px * var(--fz, 1)) !important; line-height: 1.25 !important; border-radius: 6px !important; transform: none !important; }
    #ag3d_det .ag3d_nota { font-size: calc(8.5px * var(--fz, 1)); margin-top: 6px; }
    /* los avisos pasan abajo: arriba ahora vive la tarjeta OBJETIVO */
    #ag3d_toasts { top: auto; bottom: 12px; }
    /* la leyenda de colores se quita en móvil (robaba 3 filas) */
    .ag3d_leyenda { display: none; }
    /* títulos y pestañas compactos */
    .ag3d_pt-titulo { font-size: calc(10px * var(--fz, 1)); margin-bottom: 5px; padding-bottom: 4px; }
    .ag3d_sub { font-size: calc(9px * var(--fz, 1)); margin: 4px 0; }
    .ag3d_tabsmv { display: flex; margin-bottom: 5px; }
    .ag3d_tabsmv .ag3d_mini { padding: 4px 4px; }
    /* tabla compacta: fila fina para ver 1-16 de una vez */
    table.ag3d_table { font-size: calc(9.5px * var(--fz, 1)); min-width: 0; }
    table.ag3d_table th { padding: 2px 4px; font-size: calc(8.5px * var(--fz, 1)); }
    table.ag3d_table td { padding: 1px 3px; }
    .thumb { width: 12px; height: 12px; margin: 0 3px 1px 0; }
    .ico { font-size: calc(8px * var(--fz, 1)); }
    .tu-chip { font-size: calc(7px * var(--fz, 1)); padding: 0 4px; }
    .tag-ally { font-size: calc(8px * var(--fz, 1)); }
    /* detalle */
    .btn-accion { padding: 4px 3px; font-size: calc(10px * var(--fz, 1)); }
    .kv { font-size: calc(11px * var(--fz, 1)); }
    .det-img { width: 44px; height: 44px; }
    .ag3d_back { display: block; margin-bottom: 6px; padding: 4px; font-size: calc(10px * var(--fz, 1)); }

    .ag3d_cnts { display: none; }
    .ag3d_toggle { display: inline-block; }
    #ag3d_app.det-open #ag3d_det { display: block; }
    #ag3d_app.det-open #ag3d_pos { display: none; }
    #ag3d_app.pos-off #ag3d_pos { display: none; }
    #ag3d_app.score-mv #ag3d_bloque_gal { display: none; }
    #ag3d_app:not(.score-mv) #ag3d_bloque_score { display: none; }
    #ag3d_app.score-mv #ag3d_bloque_score { flex: 1 1 auto; margin-top: 0; }
    #ag3d_app.score-mv #ag3d_bloque_score .ag3d_twrap { flex: 1; max-height: none; }
    #ag3d_hint { display: none; }
}

    /* ===== imágenes REALES del juego en el HUD (xnova3d) ===== */
    .thumb { width: 16px; height: 16px; border-radius: 50%; vertical-align: middle;
             margin: 0 4px 2px 0; border: 1px solid rgba(0,224,255,.35); }
    .det-img { width: 54px; height: 54px; border-radius: 10px; object-fit: cover;
               border: 1px solid rgba(0,224,255,.4); float: right; margin: 0 0 4px 8px; }

    /* ===== v7.60: mision DESTACADA al pulsar un asteroide o los escombros ===== */
    @keyframes ag3d_destacar {
        0%, 100% { box-shadow: 0 0 0 1px #00e0ff, 0 0 10px rgba(0,224,255,.55); }
        50%      { box-shadow: 0 0 0 2px #00e0ff, 0 0 18px rgba(0,224,255,.95); }
    }
    #ag3d_detbody .btn-accion.destacar {
        animation: ag3d_destacar 1.1s ease-in-out 3;
        border-color: #00e0ff !important;
        color: #00e0ff !important;
    }
</style>
{/literal}

<div id="ag3d_app">

    <div id="ag3d_canvas"></div>

    <!-- ====== v2.4.34 BARRA DE NAVEGACIÓN G/S (la cabecera verde se elimina
         por petición del propietario; estos controles suben donde estaba) ====== -->
    <div id="ag3d_navbar">
        <div class="ag3d_nav">
            <button class="ag3d_mini" id="ag3d_gm" title="Galaxia anterior">G«</button>
            <input id="ag3d_in_g" value="{$galaxy}" inputmode="numeric" aria-label="Galaxia">
            <button class="ag3d_mini" id="ag3d_gp" title="Galaxia siguiente">G»</button>
            <span class="sep"></span>
            <button class="ag3d_mini" id="ag3d_sm" title="Sistema anterior">S«</button>
            <input id="ag3d_in_s" value="{$system}" inputmode="numeric" aria-label="Sistema">
            <button class="ag3d_mini" id="ag3d_sp" title="Sistema siguiente">S»</button>
            <button class="ag3d_ir" id="ag3d_ir">IR</button>
        </div>
    </div>

    <!-- contadores que galaxy.js (fleetAjax) actualiza al enviar flotas; ocultos
         porque la cabecera se eliminó, pero galaxy.js necesita que las IDs existan -->
    <div style="display:none">
        <span id="elementID210">{$spyprobes|number_format}</span>
        <span id="elementID209">{$recyclers|number_format}</span>
        <span id="elementID219">{$grecyclers|number_format}</span>
        <span id="slots">{$maxfleetcount}</span>
        <span id="missiles">{$currentmip|number_format}</span>
    </div>

    <!-- ====== FORMULARIO DE MISILES (acción sendMissle clásica) ====== -->    <!-- ====== FORMULARIO DE MISILES (acción sendMissle clásica) ====== -->
    {if $action == 'sendMissle'}
    <div id="ag3d_mis">
        <form action="?page=fleetMissile" method="post">
            <input type="hidden" name="galaxy" value="{$galaxy}">
            <input type="hidden" name="system" value="{$system}">
            <input type="hidden" name="planet" value="{$planet}">
            <input type="hidden" name="type" value="{$type}">
            <table class="table569">
                <tr>
                    <th colspan="2"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$LNG.gl_missil_launch} [{$galaxy}:{$system}:{$planet}]</th>
                </tr>
                <tr>
                    <td>{$missile_count} <input type="text" name="SendMI" size="2" maxlength="7"></td>
                    <td>{$LNG.gl_objective}:
                        {html_options name=Target options=$missileSelector}
                    </td>
                </tr>
                <tr>
                    <th colspan="2" style="text-align:center;">
                        <input type="submit" value="{$LNG.gl_missil_launch_action}">
                    </th>
                </tr>
            </table>
        </form>
    </div>
    {/if}

    <!-- v2.4.34: el panel izquierdo (tablas GALAXIA/PUNTUACIÓN, leyenda y
         contadores) se elimina por petición del propietario -->

    <!-- ====== PANEL DERECHO: DETALLE + ACCIONES REALES ====== -->
    <div class="ag3d_panel" id="ag3d_det">
        <div id="ag3d_detbody"></div>
    </div>

    <div id="ag3d_hint">Arrastrar: girar · Rueda / pellizco: zoom · <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> cambiar sistema · Clic: seleccionar</div>
    <div id="ag3d_toasts"></div>
    <div id="ag3d_carga"><div class="ag3d_aro"></div><div>CARGANDO GALAXIA…</div></div>

    <!-- tabla de estado de flotas oculta: galaxy.js (fleetAjax) escribe aquí
         y actualiza los contadores #slots / #elementID210 / #elementID209 / #elementID219 -->
    <div style="display:none">
        <table><tbody>
            <tr id="fleetstatusrow"><th colspan="8"></th></tr>
        </tbody></table>
    </div>

</div>

<script type="text/javascript">
    window.ASTRO_G3D = {$astro3d|json};
    status_ok               = '{$LNG.gl_ajax_status_ok}';
    status_fail             = '{$LNG.gl_ajax_status_fail}';
    MaxFleetSetting         = {$settings_fleetactions};
</script>

{* v2.4.17 — FIX CRÍTICO: el visor no arrancaba porque este <script> faltaba.
   Sube ?v= cada vez que cambies galaxy3d.js para forzar la descarga nueva. *}
<script type="text/javascript" src="scripts/game/galaxy3d.js?v=astro3d36"></script>

</div>

{/block}
