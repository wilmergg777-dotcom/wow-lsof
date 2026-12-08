{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ══════════════════════════════════════════════════════════════
   ASTROIO v2.5.2 — CENTRO DE SOPORTE UNIFICADO
   Una sola pantalla, 3 pestañas: Tickets | Bugs | Sugerencias
   + foro de comentarios en las sugerencias aprobadas.
   Icono de soporte: el MISMO del sistema antiguo de tickets ().
   LÍMITES (v2.5.2): 5 tickets abiertos · 10 bugs activos · 10
   sugerencias activas — todos los hints leen los valores desde PHP.
   FIX v2.5.2: TODOS los modos reciben msgSuccess/msgError y los
   contadores de las pestañas vía baseAssign() — sin claves indefinidas.
   Estética del juego: glassmorphism oscuro, acento cyan, bordes #1e293b,
   radius 10-12px, hover con glow.
   Prefijo CSS: .astrosop_
   Acentos por pestaña: tickets=cyan, bugs=oro, sugerencias=violeta.
   Sin JavaScript: las pestañas y formularios funcionan solo con links.
   ══════════════════════════════════════════════════════════════ *}

{literal}
<style>
/* ====== Base #content (idéntica al resto de páginas AstroIO v3.0) ====== */
#content h1, #content h2, #content h3, #content h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
#content a { color:#00e0ff; text-decoration:none; transition:.2s ease }
#content a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
#content input[type=text], #content input[type=password], #content input[type=email], #content input[type=number], #content select, #content textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
#content input[type=text]:focus, #content input[type=password]:focus, #content input[type=email]:focus, #content input[type=number]:focus, #content select:focus, #content textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
#content textarea { width:100%; resize:vertical; font-family:inherit }
#content select option { background:#0f172a; color:#cbd5e1 }

/* ====== Variables (mismas del sistema de bugs) ====== */
:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(15, 23, 42, 0.75);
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

/* ====== Wrapper ====== */
.astrosop_wrap {
    max-width: 1100px;
    margin: 0 auto;
    text-align: center;
    color: var(--text-main);
    font-family: 'Segoe UI', Tahoma, sans-serif;
    padding: 15px;
    box-sizing: border-box;
}

/* ====== Hero (patrón aui del juego) ====== */
.astrosop_hero {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 22px 20px 18px;
    margin-bottom: 15px;
    box-shadow: 0 4px 20px rgba(0,0,0,.5);
}
.astrosop_hero_row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    flex-wrap: wrap;
}
.astrosop_hero_icon {
    width: 52px; height: 52px;
    display: flex; align-items: center; justify-content: center;
    font-size: 26px;
    background: rgba(0, 224, 255, 0.08);
    border: 1px solid rgba(0, 224, 255, 0.4);
    border-radius: 12px;
    box-shadow: 0 0 14px rgba(0,224,255,.25);
}
.astrosop_hero_title h2 {
    margin: 0;
    font-size: 22px;
    color: #fff;
    letter-spacing: 1px;
}
.astrosop_hero_title .sub {
    font-size: 11px;
    color: var(--text-muted);
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-top: 4px;
}

/* ====== Pestañas (3 opciones unificadas) ====== */
.astrosop_tabs {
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
.astrosop_tab {
    flex: 1;
    min-width: 140px;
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
.astrosop_tab:hover { color: #fff; background: rgba(0,224,255,.06); border-color: rgba(0,224,255,.25); }
.astrosop_tab.activo {
    color: #fff;
    background: rgba(0, 224, 255, 0.1);
    border-color: rgba(0, 224, 255, 0.55);
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.25);
}
.astrosop_tab.acc-oro.activo {
    background: rgba(255, 170, 51, 0.1);
    border-color: rgba(255, 170, 51, 0.55);
    box-shadow: 0 0 14px rgba(255, 170, 51, 0.25);
}
.astrosop_tab.acc-violeta.activo {
    background: rgba(167, 139, 250, 0.12);
    border-color: rgba(167, 139, 250, 0.55);
    box-shadow: 0 0 14px rgba(167, 139, 250, 0.3);
}
.astrosop_tab_badge {
    display: inline-block;
    min-width: 22px;
    padding: 1px 7px;
    border-radius: 10px;
    font-size: 11px;
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid var(--border-color);
    color: var(--text-main);
}

/* ====== Toolbar (contador + refrescar + acción) ====== */
.astrosop_toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 15px;
}
.astrosop_toolbar_info {
    font-size: 12px;
    color: var(--text-muted);
}
.astrosop_toolbar_info b { color: #fff; }
.astrosop_toolbar_acciones {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}
.astrosop_btn_refrescar {
    display: inline-block;
    padding: 8px 12px;
    border-radius: 8px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid var(--border-color);
    color: var(--text-main);
    font-size: 13px;
    text-decoration: none;
    transition: all .25s ease;
}
.astrosop_btn_refrescar:hover {
    color: #fff;
    border-color: rgba(0,224,255,.5);
    box-shadow: 0 0 10px rgba(0,224,255,.3);
    transform: translateY(-2px);
}

/* Botón de acción principal — color según pestaña (heredado de la wrap) */
.astrosop_btn_accion {
    display: inline-block;
    background: linear-gradient(135deg, rgba(0, 102, 204, 0.9), rgba(0, 153, 255, 0.9));
    color: #fff;
    font-size: 12.5px;
    font-weight: 700;
    padding: 9px 20px;
    border-radius: 8px;
    text-decoration: none;
    text-transform: uppercase;
    letter-spacing: .5px;
    border: 1px solid #00ccff;
    transition: all .25s ease;
    box-shadow: 0 4px 12px rgba(0, 153, 255, 0.3);
}
.astrosop_btn_accion:hover {
    background: linear-gradient(135deg, rgba(0, 153, 255, 0.95), rgba(0, 204, 255, 0.95));
    box-shadow: 0 0 18px rgba(0, 224, 255, 0.5);
    transform: translateY(-2px);
    color: #fff;
}
.acc-oro .astrosop_btn_accion {
    background: linear-gradient(135deg, rgba(170, 102, 0, 0.9), rgba(255, 170, 51, 0.9));
    border-color: #ffcc66;
    box-shadow: 0 4px 12px rgba(255, 170, 51, 0.35);
}
.acc-oro .astrosop_btn_accion:hover {
    background: linear-gradient(135deg, rgba(255, 170, 51, 0.95), rgba(255, 204, 102, 0.95));
    box-shadow: 0 0 18px rgba(255, 170, 51, 0.6);
    color: #1a1000;
}
.acc-violeta .astrosop_btn_accion {
    background: linear-gradient(135deg, rgba(109, 40, 217, 0.9), rgba(167, 139, 250, 0.9));
    border-color: #c4b5fd;
    box-shadow: 0 4px 12px rgba(167, 139, 250, 0.35);
}
.acc-violeta .astrosop_btn_accion:hover {
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.95), rgba(196, 181, 253, 0.95));
    box-shadow: 0 0 18px rgba(167, 139, 250, 0.6);
    color: #fff;
}
.astrosop_btn_accion:active { transform: translateY(0); }

/* ====== Listas y tarjetas ====== */
.astrosop_list { display: flex; flex-direction: column; gap: 10px; }
.astrosop_card {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    padding: 14px 18px;
    text-align: left;
    transition: all .25s ease;
    position: relative;
}
.astrosop_card:hover {
    border-color: rgba(0, 204, 255, 0.5);
    box-shadow: 0 0 18px rgba(0, 224, 255, 0.3);
    transform: translateY(-2px);
}
.astrosop_card_head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 8px;
}
.astrosop_card_id {
    color: #00ccff;
    font-weight: 700;
    font-family: 'Courier New', monospace;
    font-size: 12px;
    white-space: nowrap;
}
.astrosop_card_titulo {
    color: var(--text-title);
    font-size: 14px;
    font-weight: 700;
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.astrosop_card_estado {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .5px;
    white-space: nowrap;
}
.astrosop_card_meta {
    display: flex;
    gap: 15px;
    font-size: 11px;
    color: var(--text-muted);
    flex-wrap: wrap;
}
.astrosop_card_meta span { display: inline-flex; align-items: center; gap: 4px; }
.astrosop_card_desc {
    font-size: 12px;
    color: var(--text-main);
    margin-top: 8px;
    line-height: 1.5;
    max-height: 60px;
    overflow: hidden;
    text-align: left;
}
.astrosop_card_respuesta {
    background: rgba(0, 0, 0, 0.35);
    border-left: 3px solid #66ff99;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 11px;
    color: #88ffbb;
    margin-top: 10px;
    text-align: left;
}
.astrosop_card_respuesta.azul { border-left-color: #00ccff; color: #a8e8ff; }
.astrosop_card_foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 12px;
}
.astrosop_btn_ver {
    display: inline-block;
    background: linear-gradient(135deg, rgba(0, 102, 204, 0.9), rgba(0, 153, 255, 0.9));
    color: #fff;
    font-size: 11px;
    font-weight: 700;
    padding: 7px 18px;
    border-radius: 8px;
    text-decoration: none;
    text-transform: uppercase;
    letter-spacing: .5px;
    border: 1px solid #00ccff;
    transition: all .25s ease;
}
.astrosop_btn_ver:hover {
    background: linear-gradient(135deg, rgba(0, 153, 255, 0.95), rgba(0, 204, 255, 0.95));
    box-shadow: 0 0 14px rgba(0, 224, 255, 0.6);
    transform: translateY(-2px);
    color: #fff;
}
.astrosop_btn_ver:active { transform: translateY(0); }

/* ====== Botón de voto (sugerencias) ====== */
.astrosop_voto {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    text-decoration: none;
    background: rgba(167, 139, 250, 0.1);
    border: 1px solid rgba(167, 139, 250, 0.45);
    color: #c4b5fd;
    transition: all .25s ease;
}
.astrosop_voto:hover {
    background: rgba(167, 139, 250, 0.25);
    box-shadow: 0 0 12px rgba(167, 139, 250, 0.4);
    transform: translateY(-2px);
    color: #fff;
}
.astrosop_voto.votado {
    background: rgba(74, 255, 136, 0.1);
    border-color: rgba(74, 255, 136, 0.5);
    color: #7dffab;
}
.astrosop_voto.inactivo {
    opacity: .45;
    cursor: default;
    pointer-events: none;
}

/* ====== Estado vacío ====== */
.astrosop_empty {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px dashed rgba(0, 204, 255, 0.3);
    border-radius: 12px;
    padding: 45px 20px;
    text-align: center;
    color: var(--text-muted);
    font-size: 13px;
}
.astrosop_empty .astrosop_empty_icon {
    font-size: 42px;
    display: block;
    margin-bottom: 14px;
    opacity: .5;
}

/* ====== Formularios ====== */
.astrosop_form {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 22px 20px;
    text-align: left;
}
.astrosop_form label {
    display: block;
    font-size: 11px;
    font-weight: 700;
    color: var(--accent-cyan);
    text-transform: uppercase;
    letter-spacing: .5px;
    margin: 14px 0 6px;
}
.astrosop_form label:first-of-type { margin-top: 0; }
.astrosop_form input[type=text], .astrosop_form select, .astrosop_form textarea {
    width: 100%;
}
.astrosop_form textarea { min-height: 110px; font-size: 13px; line-height: 1.5; }
.astrosop_form_hint {
    font-size: 10.5px;
    color: var(--text-muted);
    margin-top: 4px;
}
.astrosop_form_acciones {
    display: flex;
    gap: 10px;
    justify-content: flex-end;
    margin-top: 18px;
    flex-wrap: wrap;
}
.astrosop_btn_enviar {
    background: linear-gradient(180deg, #0066cc, #0099ff);
    color: #fff;
    border: 1px solid #00e0ff;
    border-radius: 8px;
    padding: 10px 26px;
    font-size: 12.5px;
    font-weight: 700;
    font-family: inherit;
    cursor: pointer;
    text-transform: uppercase;
    letter-spacing: .5px;
    transition: all .25s ease;
}
.astrosop_btn_enviar:hover {
    box-shadow: 0 0 18px rgba(0, 224, 255, .5);
    transform: translateY(-2px);
}
.astrosop_btn_enviar:active { transform: translateY(0); }
.acc-oro .astrosop_btn_enviar { background: linear-gradient(180deg, #aa6600, #ffaa33); border-color: #ffcc66; }
.acc-violeta .astrosop_btn_enviar { background: linear-gradient(180deg, #6d28d9, #a78bfa); border-color: #c4b5fd; }
.astrosop_btn_gris {
    display: inline-block;
    background: linear-gradient(135deg, rgba(51, 68, 85, 0.9), rgba(85, 102, 119, 0.9));
    color: #fff;
    font-size: 12px;
    font-weight: bold;
    padding: 9px 20px;
    border-radius: 8px;
    text-decoration: none;
    text-transform: uppercase;
    letter-spacing: 1px;
    border: 1px solid #667788;
    transition: all .25s ease;
}
.astrosop_btn_gris:hover {
    background: linear-gradient(135deg, rgba(85, 102, 119, 0.95), rgba(102, 119, 136, 0.95));
    box-shadow: 0 0 14px rgba(100, 120, 140, 0.5);
    transform: translateY(-2px);
    color: #fff;
}

/* ====== Hilo de ticket ====== */
.astrosop_hilo { display: flex; flex-direction: column; gap: 10px; text-align: left; }
.astrosop_hilo_msg {
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid rgba(0, 204, 255, 0.15);
    border-radius: 10px;
    padding: 12px 16px;
}
.astrosop_hilo_msg.admin {
    border-color: rgba(74, 255, 136, 0.4);
    background: rgba(74, 255, 136, 0.05);
}
/* ====== Foro de sugerencias (v2.5.1) ====== */
.astrosop_hilo_msg.mio {
    border-color: rgba(167, 139, 250, 0.45);
    background: rgba(167, 139, 250, 0.06);
}
.astrosop_hilo_msg.autor {
    border-color: rgba(0, 224, 255, 0.5);
    background: rgba(0, 119, 204, 0.08);
}
.astrosop_fornav {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
    margin-top: 12px;
}
.astrosop_hilo_head {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    font-size: 11px;
    color: var(--text-muted);
    margin-bottom: 8px;
}
.astrosop_hilo_head b { color: #fff; font-size: 12px; }
.astrosop_hilo_texto {
    font-size: 13px;
    line-height: 1.55;
    color: var(--text-main);
    word-wrap: break-word;
}

/* ====== Mensajes flash ====== */
.astrosop_msg {
    padding: 12px 18px;
    border-radius: 10px;
    margin-bottom: 15px;
    font-size: 13px;
    font-weight: bold;
    text-align: center;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.astrosop_msg.success {
    background: rgba(102, 255, 153, 0.1);
    border: 1px solid rgba(102, 255, 153, 0.4);
    color: #66ff99;
}
.astrosop_msg.error {
    background: rgba(255, 68, 136, 0.1);
    border: 1px solid rgba(255, 68, 136, 0.4);
    color: #ff4488;
}

/* ====== Pie ====== */
.astrosop_pie { margin-top: 20px; text-align: center; }

/* ====== Responsive ====== */
@media (max-width: 720px) {
    .astrosop_wrap { padding: 10px; }
    .astrosop_hero_row { gap: 10px; }
    .astrosop_hero_title h2 { font-size: 18px; }
    .astrosop_tab { min-width: 100%; }
    .astrosop_toolbar_acciones { width: 100%; justify-content: stretch; }
    .astrosop_btn_accion { flex: 1; text-align: center; }
    .astrosop_card { padding: 12px 14px; }
    .astrosop_card_titulo { white-space: normal; }
    .astrosop_form_acciones .astrosop_btn_enviar,
    .astrosop_form_acciones .astrosop_btn_gris { flex: 1; text-align: center; }
}
</style>
{/literal}

<div class="astrosop_wrap {if $tab == 'bugs'}acc-oro{elseif $tab == 'sugerencias'}acc-violeta{else}acc-cyan{/if}">

    {* ===== Mensajes flash ===== *}
    {if $msgSuccess}<div class="astrosop_msg success">{$msgSuccess}</div>{/if}
    {if $msgError}<div class="astrosop_msg error">{$msgError}</div>{/if}

    {* ===== HERO ===== *}
    <div class="astrosop_hero">
        <div class="astrosop_hero_row">
            <div class="astrosop_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/><path d="m3 3 4 4"/></svg></div>
            <div class="astrosop_hero_title">
                <h2>CENTRO DE SOPORTE</h2>
                <div class="sub">Contacta con el equipo · informa de bugs · envía sugerencias</div>
            </div>
        </div>
    </div>

    {* ===== PESTAÑAS ===== *}
    <div class="astrosop_tabs">
        <a href="game.php?page=soporte&tab=tickets" class="astrosop_tab {if $tab == 'tickets'}activo{/if}">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/><path d="m3 3 4 4"/></svg> Tickets <span class="astrosop_tab_badge">{$ticketList|count}</span>
        </a>
        <a href="game.php?page=soporte&tab=bugs" class="astrosop_tab acc-oro {if $tab == 'bugs'}activo{/if}">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V4M9 5.5A3 3 0 0 1 15 5.5"/><path d="M8 10H4M8 14H3M8 18h-4M16 10h4M16 14h5M16 18h4"/></svg> Bugs <span class="astrosop_tab_badge">{$bugList|count}</span>
        </a>
        <a href="game.php?page=soporte&tab=sugerencias" class="astrosop_tab acc-violeta {if $tab == 'sugerencias'}activo{/if}">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Sugerencias <span class="astrosop_tab_badge">{$sugerList|count}</span>
        </a>
    </div>

    {* ═══════════════════════════════════════════════════════
       MODO: FORMULARIO DE NUEVO TICKET
       ═══════════════════════════════════════════════════════ *}
    {if $modo == 'ticketCrear'}
        <div class="astrosop_form">
            <form action="game.php?page=soporte&mode=ticketEnviar" method="post">
                <label for="asunto">Asunto</label>
                <input type="text" name="subject" id="asunto" maxlength="100" placeholder="Resumen corto de tu consulta">
                <label for="categoria">Categoría</label>
                <select name="category" id="categoria">
                    {foreach $categoryList as $catID => $catName}
                        <option value="{$catID}">{$catName}</option>
                    {/foreach}
                </select>
                <label for="mensaje">Mensaje</label>
                <textarea name="message" id="mensaje" placeholder="Explicá tu consulta con el mayor detalle posible"></textarea>
                <div class="astrosop_form_hint"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 11v5"/><path d="M12 8h.01"/></svg> Podés tener hasta {$maxTickets} tickets abiertos a la vez. El equipo te responde en el mismo hilo.</div>
                <div class="astrosop_form_acciones">
                    <a href="game.php?page=soporte&tab=tickets" class="astrosop_btn_gris"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/></svg> Cancelar</a>
                    <button type="submit" class="astrosop_btn_enviar"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6z"/><path d="M13 5v14"/></svg> Abrir ticket</button>
                </div>
            </form>
        </div>

    {* ═══════════════════════════════════════════════════════
       MODO: HILO DE UN TICKET
       ═══════════════════════════════════════════════════════ *}
    {elseif $modo == 'ticketVer'}
        <div class="astrosop_toolbar">
            <div class="astrosop_toolbar_info">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6z"/><path d="M13 5v14"/></svg> Ticket <b>#{$ticketID}</b> ·
                {if $status == 0}<span style="color:#ffdd88"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#eab308"/></svg> Abierto — esperando respuesta del equipo</span>
                {elseif $status == 1}<span style="color:#00ccff"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#3b82f6"/></svg> Respondido — el equipo te contestó</span>
                {else}<span style="color:#ff4488"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#ef4444"/></svg> Cerrado</span>{/if}
            </div>
            <div class="astrosop_toolbar_acciones">
                <a href="game.php?page=soporte&tab=tickets" class="astrosop_btn_refrescar"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/></svg> Volver a la lista</a>
            </div>
        </div>

        <div class="astrosop_hilo">
            {foreach $answerList as $a}
                <div class="astrosop_hilo_msg {if $a.ownerName == 'Support'}admin{/if}">
                    <div class="astrosop_hilo_head">
                        <b><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> {$a.ownerName}</b>
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg> {$a.time}</span>
                    </div>
                    <div class="astrosop_hilo_texto">{$a.message}</div>
                </div>
            {/foreach}
        </div>

        {if $status != 2}
            <div class="astrosop_form" style="margin-top:15px">
                <form action="game.php?page=soporte&mode=ticketResponder&id={$ticketID}" method="post">
                    <label for="respuesta">Responder</label>
                    <textarea name="message" id="respuesta" placeholder="Escribí tu respuesta al equipo..."></textarea>
                    <div class="astrosop_form_acciones">
                        <button type="submit" class="astrosop_btn_enviar"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> Enviar respuesta</button>
                    </div>
                </form>
            </div>
        {else}
            <div class="astrosop_msg error" style="margin-top:15px">Este ticket está cerrado. Si el problema continúa, abrí uno nuevo.</div>
        {/if}

    {* ═══════════════════════════════════════════════════════
       MODO: FORMULARIO DE REPORTE DE BUG
       ═══════════════════════════════════════════════════════ *}
    {elseif $modo == 'bugNuevo'}
        <div class="astrosop_form">
            <form action="game.php?page=soporte&mode=bugEnviar" method="post">
                <label for="bugcat">Categoría del bug</label>
                <select name="categoria" id="bugcat">
                    {foreach $categorias as $c}
                        <option value="{$c.clave}">{$c.emoji} {$c.nombre}</option>
                    {/foreach}
                </select>
                <label for="bugtit">Título</label>
                <input type="text" name="titulo" id="bugtit" maxlength="200" placeholder="¿Qué falló? (mínimo 5 caracteres)">
                <label for="bugdesc">Descripción</label>
                <textarea name="descripcion" id="bugdesc" placeholder="¿Qué pasó? ¿Dónde? ¿Qué esperabas que pasara? (mínimo 30 caracteres)"></textarea>
                <div class="astrosop_form_hint"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> Límites anti-spam: máximo {$maxBugDia} reportes por día y {$maxBugActivos} activos, con 10 minutos entre reportes. Cuando el admin acepte tu reporte, será visible para todos los jugadores.</div>
                <div class="astrosop_form_acciones">
                    <a href="game.php?page=soporte&tab=bugs" class="astrosop_btn_gris"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/></svg> Cancelar</a>
                    <button type="submit" class="astrosop_btn_enviar"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V4M9 5.5A3 3 0 0 1 15 5.5"/><path d="M8 10H4M8 14H3M8 18h-4M16 10h4M16 14h5M16 18h4"/></svg> Enviar reporte</button>
                </div>
            </form>
        </div>

    {* ═══════════════════════════════════════════════════════
       MODO: FORMULARIO DE SUGERENCIA
       ═══════════════════════════════════════════════════════ *}
    {elseif $modo == 'sugerNueva'}
        <div class="astrosop_form">
            <form action="game.php?page=soporte&mode=sugerEnviar" method="post">
                <label for="sugtit">Título de tu idea</label>
                <input type="text" name="titulo" id="sugtit" maxlength="200" placeholder="Resumí tu idea en una frase (mínimo 5 caracteres)">
                <label for="sugdesc">Descripción</label>
                <textarea name="descripcion" id="sugdesc" placeholder="Contanos la idea: qué mejoraría, cómo funcionaría y por qué le vendría bien al juego (mínimo 30 caracteres)"></textarea>
                <div class="astrosop_form_hint"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> El equipo revisa cada idea: cuando la apruebe será pública y la comunidad podrá votarla y comentarla en su foro. Máximo {$maxSugerActivas} activas y {$maxSugerDia} por día.</div>
                <div class="astrosop_form_acciones">
                    <a href="game.php?page=soporte&tab=sugerencias" class="astrosop_btn_gris"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/></svg> Cancelar</a>
                    <button type="submit" class="astrosop_btn_enviar"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Enviar sugerencia</button>
                </div>
            </form>
        </div>

    {* ═══════════════════════════════════════════════════════
       MODO: FORO DE UNA SUGERENCIA (v2.5.1)
       ═══════════════════════════════════════════════════════ *}
    {elseif $modo == 'sugerVer' && $sugerencia}
        <div class="astrosop_toolbar">
            <div class="astrosop_toolbar_info">
                <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg> Foro de la sugerencia <b>#{$sugerencia.id}</b>
            </div>
            <div class="astrosop_toolbar_acciones">
                <a href="game.php?page=soporte&tab=sugerencias" class="astrosop_btn_refrescar"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/></svg> Volver a las sugerencias</a>
            </div>
        </div>

        {* Tarjeta de la sugerencia (la abrió el autor) *}
        <div class="astrosop_card" style="margin-bottom:12px">
            <div class="astrosop_card_head">
                <span class="astrosop_card_id">#{$sugerencia.id}</span>
                <span class="astrosop_card_titulo">{$sugerencia.titulo}</span>
                <span class="astrosop_card_estado"
                      style="background: {$sugerencia.estado_info.color}22; color: {$sugerencia.estado_info.color}; border: 1px solid {$sugerencia.estado_info.color};">
                    {$sugerencia.estado_info.icono} {$sugerencia.estado_info.texto}
                </span>
            </div>
            <div class="astrosop_card_meta">
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> {$sugerencia.autor}</span>
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> {$sugerencia.fecha_creacion|date_format:"%d/%m/%Y %H:%M"}</span>
                <span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$sugerencia.votos} voto{if $sugerencia.votos != 1}s{/if}</span>
                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> {$comentarios|count} comentario{if $comentarios|count != 1}s{/if}</span>
            </div>
            <div class="astrosop_card_desc" style="max-height:none">{$sugerencia.descripcion}</div>
            {if $sugerencia.nota_admin && $sugerencia.estado == 'implementada'}
                <div class="astrosop_card_respuesta azul">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> <strong>El equipo:</strong> {$sugerencia.nota_admin}{if $sugerencia.admin_nombre} — {$sugerencia.admin_nombre}{/if}
                </div>
            {/if}
            <div class="astrosop_fornav">
                {if $sugerencia.user_id == $userId}
                    <span class="astrosop_voto inactivo" title="Es tu sugerencia"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$sugerencia.votos} · tuya</span>
                {elseif $sugerencia.estado == 'aceptada' && isset($misVotos[$sugerencia.id])}
                    <a href="game.php?page=soporte&mode=sugerVotar&id={$sugerencia.id}" class="astrosop_voto votado" title="Click para quitar tu voto"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$sugerencia.votos} · votada</a>
                {elseif $sugerencia.estado == 'aceptada'}
                    <a href="game.php?page=soporte&mode=sugerVotar&id={$sugerencia.id}" class="astrosop_voto" title="Sumar mi voto"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> Votar</a>
                {else}
                    <span class="astrosop_voto inactivo" title="Votación cerrada"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$sugerencia.votos}</span>
                {/if}
            </div>
        </div>

        {* Hilo de comentarios tipo foro *}
        <div class="astrosop_hilo">
            {if $comentarios}
                {foreach $comentarios as $c}
                    <div class="astrosop_hilo_msg {if $c.user_id == $sugerencia.user_id}autor{elseif $c.user_id == $userId}mio{/if}">
                        <div class="astrosop_hilo_head">
                            <b><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> {$c.autor}{if $c.user_id == $sugerencia.user_id} · autor{elseif $c.user_id == $userId} · tú{/if}</b>
                            <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg> {$c.fecha_fmt}</span>
                        </div>
                        <div class="astrosop_hilo_texto">{$c.comentario|escape|nl2br}</div>
                    </div>
                {/foreach}
            {else}
                <div class="astrosop_empty" style="padding:25px 20px">
                    <span class="astrosop_empty_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg></span>
                    <strong>Sé el primero en comentar esta sugerencia.</strong><br>
                    ¡Deja tu opinión para la comunidad!
                </div>
            {/if}
        </div>

        {* Formulario de comentario — abierto para todos en sugerencias públicas *}
        <div class="astrosop_form" style="margin-top:15px">
            <form action="game.php?page=soporte&mode=sugerComentar&id={$sugerencia.id}" method="post">
                <label for="sugcom">Comentar como en un foro</label>
                <textarea name="comentario" id="sugcom" placeholder="Escribe tu opinión, tu apoyo o tu idea para mejorar esta sugerencia... (mínimo 5 caracteres)"></textarea>
                <div class="astrosop_form_hint"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> Comentarios visibles para todos los jugadores. Máximo 20 por día, con unos segundos entre comentarios.</div>
                <div class="astrosop_form_acciones">
                    <button type="submit" class="astrosop_btn_enviar"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> Publicar comentario</button>
                </div>
            </form>
        </div>

    {* ═══════════════════════════════════════════════════════
       MODO HUB — LISTAS DE LAS 3 PESTAÑAS
       ═══════════════════════════════════════════════════════ *}
    {else}

        <div class="astrosop_toolbar">
            <div class="astrosop_toolbar_info">
                {if $tab == 'tickets'}
                    <b>{$ticketsAbiertos} de {$maxTickets}</b> tickets abiertos
                {elseif $tab == 'bugs'}
                    <b>{$bugStats.aceptados}</b> en proceso · <b>{$bugStats.solucionados}</b> solucionados
                {else}
                    <b>{$sugerStats.pendientes}</b> en revisión · <b>{$sugerStats.implementadas}</b> implementadas
                {/if}
            </div>
            <div class="astrosop_toolbar_acciones">
                <a href="game.php?page=soporte&tab={$tab}" class="astrosop_btn_refrescar" title="Refrescar">⟳</a>
                {if $tab == 'tickets'}
                    <a href="game.php?page=soporte&mode=ticketCrear" class="astrosop_btn_accion">+ Abrir un ticket</a>
                {elseif $tab == 'bugs'}
                    <a href="game.php?page=soporte&mode=bugNuevo" class="astrosop_btn_accion">+ Reportar bug</a>
                {else}
                    <a href="game.php?page=soporte&mode=sugerNueva" class="astrosop_btn_accion">+ Nueva sugerencia</a>
                {/if}
            </div>
        </div>

        {* ---------- LISTA: TICKETS ---------- *}
        {if $tab == 'tickets'}
            {if $ticketList}
                <div class="astrosop_list">
                    {foreach $ticketList as $t}
                        <div class="astrosop_card">
                            <div class="astrosop_card_head">
                                <span class="astrosop_card_id">#{$t.ticketID}</span>
                                <span class="astrosop_card_titulo">{$t.subject}</span>
                                <span class="astrosop_card_estado"
                                      style="background: {$t.estado_info.color}22; color: {$t.estado_info.color}; border: 1px solid {$t.estado_info.color};">
                                    {$t.estado_info.icono} {$t.estado_info.texto}
                                </span>
                            </div>
                            <div class="astrosop_card_meta">
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> {$t.answer} respuesta{if $t.answer != 1}s{/if}</span>
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> {$t.time}</span>
                            </div>
                            <div class="astrosop_card_foot">
                                <span></span>
                                <a href="game.php?page=soporte&tab=tickets&mode=ticketVer&id={$t.ticketID}" class="astrosop_btn_ver">Ver hilo <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg></a>
                            </div>
                        </div>
                    {/foreach}
                </div>
            {else}
                <div class="astrosop_empty">
                    <span class="astrosop_empty_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6z"/><path d="M13 5v14"/></svg></span>
                    <strong>Ningún ticket todavía.</strong><br>
                    Cuando necesites al equipo, abrí uno aquí y su respuesta volverá a esta pantalla.
                </div>
            {/if}

        {* ---------- LISTA: BUGS ---------- *}
        {elseif $tab == 'bugs'}
            {if $bugList}
                <div class="astrosop_list">
                    {foreach $bugList as $r}
                        <div class="astrosop_card">
                            <div class="astrosop_card_head">
                                <span class="astrosop_card_id">#{$r.id}</span>
                                <span class="astrosop_card_titulo">{$r.titulo}</span>
                                <span class="astrosop_card_estado"
                                      style="background: {$r.estado_info.color}22; color: {$r.estado_info.color}; border: 1px solid {$r.estado_info.color};">
                                    {$r.estado_info.icono} {$r.estado_info.texto}
                                </span>
                            </div>
                            <div class="astrosop_card_meta">
                                <span>{$r.categoria_emoji} {$r.categoria_nombre}</span>
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> {$r.fecha_creacion|date_format:"%d/%m/%Y"}</span>
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> reportado por {$r.jugador}</span>
                            </div>
                            {if $r.respuesta_admin}
                                <div class="astrosop_card_respuesta">
                                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> <strong>Respuesta del admin:</strong> {$r.respuesta_admin}
                                </div>
                            {/if}
                            <div class="astrosop_card_foot">
                                <span></span>
                                <a href="game.php?page=bugreport&mode=ver&id={$r.id}" class="astrosop_btn_ver">Ver detalle <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg></a>
                            </div>
                        </div>
                    {/foreach}
                </div>
            {else}
                <div class="astrosop_empty">
                    <span class="astrosop_empty_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V4M9 5.5A3 3 0 0 1 15 5.5"/><path d="M8 10H4M8 14H3M8 18h-4M16 10h4M16 14h5M16 18h4"/></svg></span>
                    <strong>Ningún bug publicado todavía.</strong><br>
                    Los reportes aparecen aquí cuando un admin los acepta.
                </div>
            {/if}

        {* ---------- LISTA: SUGERENCIAS ---------- *}
        {else}
            {if $sugerList}
                <div class="astrosop_list">
                    {foreach $sugerList as $s}
                        <div class="astrosop_card">
                            <div class="astrosop_card_head">
                                <span class="astrosop_card_id">#{$s.id}</span>
                                <span class="astrosop_card_titulo">{$s.titulo}</span>
                                <span class="astrosop_card_estado"
                                      style="background: {$s.estado_info.color}22; color: {$s.estado_info.color}; border: 1px solid {$s.estado_info.color};">
                                    {$s.estado_info.icono} {$s.estado_info.texto}
                                </span>
                            </div>
                            <div class="astrosop_card_meta">
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg> {$s.autor}</span>
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> {$s.fecha_creacion|date_format:"%d/%m/%Y"}</span>
                                <span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$s.votos} voto{if $s.votos != 1}s{/if}</span>
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> {$s.comentarios} comentario{if $s.comentarios != 1}s{/if}</span>
                            </div>
                            <div class="astrosop_card_desc">{$s.descripcion}</div>
                            {if $s.nota_admin && $s.estado == 'implementada'}
                                <div class="astrosop_card_respuesta azul">
                                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> <strong>El equipo:</strong> {$s.nota_admin}
                                </div>
                            {/if}
                            <div class="astrosop_card_foot">
                                {if $s.user_id == $userId}
                                    <span class="astrosop_voto inactivo" title="Es tu sugerencia"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$s.votos} · tuya</span>
                                {elseif $s.estado == 'aceptada' && isset($misVotos[$s.id])}
                                    <a href="game.php?page=soporte&mode=sugerVotar&id={$s.id}" class="astrosop_voto votado" title="Click para quitar tu voto"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$s.votos} · votada</a>
                                {elseif $s.estado == 'aceptada'}
                                    <a href="game.php?page=soporte&mode=sugerVotar&id={$s.id}" class="astrosop_voto" title="Sumar mi voto"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> Votar</a>
                                {else}
                                    <span class="astrosop_voto inactivo" title="Votación cerrada"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$s.votos}</span>
                                {/if}
                                <a href="game.php?page=soporte&tab=sugerencias&mode=sugerVer&id={$s.id}" class="astrosop_btn_ver"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> Ver foro <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg></a>
                            </div>
                        </div>
                    {/foreach}
                </div>
            {else}
                <div class="astrosop_empty">
                    <span class="astrosop_empty_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg></span>
                    <strong>Aún no hay sugerencias aprobadas.</strong><br>
                    ¿Tenés una idea para mejorar el juego? Envíala: cuando el equipo la apruebe, toda la comunidad podrá verla, votarla y comentarla.
                </div>
            {/if}

            {* ---- MIS SUGERENCIAS (v2.5.1) — las propias, en cualquier estado ---- *}
            {if $misSugerencias}
                <h3 style="margin:22px 0 10px; font-size:15px"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg> Mis sugerencias <span style="font-size:11px; color:#94a3b8; font-weight:400">(solo tú las ves aquí, con su estado real)</span></h3>
                <div class="astrosop_list">
                    {foreach $misSugerencias as $s}
                        <div class="astrosop_card" style="border-style:dashed">
                            <div class="astrosop_card_head">
                                <span class="astrosop_card_id">#{$s.id}</span>
                                <span class="astrosop_card_titulo">{$s.titulo}</span>
                                <span class="astrosop_card_estado"
                                      style="background: {$s.estado_info.color}22; color: {$s.estado_info.color}; border: 1px solid {$s.estado_info.color};">
                                    {$s.estado_info.icono} {$s.estado_info.texto}
                                </span>
                            </div>
                            <div class="astrosop_card_meta">
                                <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg> {$s.fecha_creacion|date_format:"%d/%m/%Y"}</span>
                                <span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 18 8-12 8 12z"/></svg> {$s.votos} voto{if $s.votos != 1}s{/if}</span>
                                {if $s.estado == 'aceptada' || $s.estado == 'implementada'}
                                    <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> {$s.comentarios} comentario{if $s.comentarios != 1}s{/if}</span>
                                {/if}
                            </div>
                            {if $s.estado == 'rechazada' && $s.nota_admin}
                                <div class="astrosop_card_respuesta">
                                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> <strong>Motivo del rechazo:</strong> {$s.nota_admin}
                                </div>
                            {/if}
                            {if $s.estado == 'aceptada' || $s.estado == 'implementada'}
                                <div class="astrosop_card_foot">
                                    <span style="font-size:11px;color:#88ffbb"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> Pública: todos los jugadores pueden verla y comentarla</span>
                                    <a href="game.php?page=soporte&tab=sugerencias&mode=sugerVer&id={$s.id}" class="astrosop_btn_ver"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg> Ver foro <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg></a>
                                </div>
                            {elseif $s.estado == 'pendiente'}
                                <div class="astrosop_card_foot">
                                    <span style="font-size:11px;color:#ffdd88"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12"/><path d="M6 21h12"/><path d="M7 3c0 5 2 6.5 5 9s5 4 5 9"/><path d="M17 3c0 5-2 6.5-5 9s-5 4-5 9"/></svg> En revisión del equipo. Cuando la aprueben será pública para todo el juego.</span>
                                    <span></span>
                                </div>
                            {/if}
                        </div>
                    {/foreach}
                </div>
            {/if}
        {/if}
    {/if}

    <div class="astrosop_pie">
        <a href="game.php?page=overview" class="astrosop_btn_gris"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 6 6v4"/></svg> Volver al Inicio</a>
    </div>

</div>

</div>

{/block}
