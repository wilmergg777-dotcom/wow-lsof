<style>
/* ===== BARRA SUPERIOR ASTROIO (SEMI-TRANSPARENTE) ===== */
#main_header {
        background: rgba(11, 16, 30, 0.72) !important;
        backdrop-filter: blur(6px) !important;
        -webkit-backdrop-filter: blur(6px) !important;
        border-bottom: 2px solid #00ccff !important;
        padding: 5px 10px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.5) !important;
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        font-family: 'Segoe UI', Roboto, sans-serif !important;
}

/* ===== LISTAS IZQUIERDA Y DERECHA ===== */
#main_header .main_list_left ul,
#main_header .main_list_right ul {
        display: flex !important;
        align-items: center !important;
        margin: 0 !important;
        padding: 0 !important;
        list-style: none !important;
        gap: 3px !important;
}

#main_header .main_list_left li,
#main_header .main_list_right li {
        margin: 0 !important;
        padding: 0 !important;
}

/* ===== ENLACES E ICONOS ===== */
#main_header .main_list_left a,
#main_header .main_list_right a {
        color: #66ccff !important;
        font-size: 14px !important;
        transition: all 0.25s ease !important;
        text-decoration: none !important;
        padding: 5px 8px !important;
        border-radius: 6px !important;
        display: inline-block !important;
        line-height: 1 !important;
        border: 1px solid transparent !important;
}



@media (hover: hover) and (pointer: fine) {


  #main_header .main_list_left a:hover,
#main_header .main_list_right a:hover {
        color: #00e0ff !important;
        background: rgba(0, 200, 255, 0.15) !important;
        box-shadow: 0 0 12px rgba(0, 200, 255, 0.3) !important;
        border-color: rgba(0, 200, 255, 0.35) !important;
        transform: translateY(-2px) !important;
}


}

/* ===== BOTÓN DE VERSIÓN ===== */
#main_header .main_list_left a[href*="changelog"] {
        background: linear-gradient(135deg, rgba(0, 136, 68, 0.85), rgba(0, 204, 102, 0.85)) !important;
        color: #fff !important;
        font-weight: 700 !important;
        padding: 4px 10px !important;
        border-radius: 6px !important;
        font-size: 11px !important;
        border: 1px solid #00ff88 !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4) !important;
        backdrop-filter: blur(4px) !important;
        -webkit-backdrop-filter: blur(4px) !important;
}



@media (hover: hover) and (pointer: fine) {


  #main_header .main_list_left a[href*="changelog"]:hover {
        background: linear-gradient(135deg, rgba(0, 204, 102, 0.95), rgba(0, 255, 136, 0.95)) !important;
        box-shadow: 0 0 14px rgba(0, 255, 136, 0.6) !important;
        color: #fff !important;
}


}

/* ===== BOTÓN LOGOUT (ROJO) ===== */
#main_header a[href*="logout"] {
        color: #ff6688 !important;
}



@media (hover: hover) and (pointer: fine) {


  #main_header a[href*="logout"]:hover {
        color: #ff4488 !important;
        background: rgba(255, 68, 136, 0.15) !important;
        box-shadow: 0 0 12px rgba(255, 68, 136, 0.4) !important;
        border-color: rgba(255, 68, 136, 0.45) !important;
}


}

/* ===== SELECTOR DE PLANETA ===== */
#main_header #planetSelectorWrapper {
        display: inline-flex !important;
        align-items: center !important;
}

#main_header #planetSelector {
        background: rgba(0, 0, 0, 0.5) !important;
        backdrop-filter: blur(4px) !important;
        -webkit-backdrop-filter: blur(4px) !important;
        border: 1px solid #00ccff !important;
        color: #00e0ff !important;
        padding: 5px 10px !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
        font-size: 12px !important;
        transition: all 0.25s ease !important;
        cursor: pointer !important;
        font-family: 'Segoe UI', Roboto, sans-serif !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.4) !important;
}



#main_header #planetSelector:focus {
        background: rgba(0, 200, 255, 0.20) !important;
        box-shadow: 0 0 14px rgba(0, 200, 255, 0.5) !important;
        outline: none !important;
        color: #00ffff !important;
}


@media (hover: hover) and (pointer: fine) {


  #main_header #planetSelector:hover {
        background: rgba(0, 200, 255, 0.20) !important;
        box-shadow: 0 0 14px rgba(0, 200, 255, 0.5) !important;
        outline: none !important;
        color: #00ffff !important;
}


}

#main_header #planetSelector option {
        background: #0f1624 !important;
        color: #00e0ff !important;
}

/* ===== FLECHAS DE NAVEGACIÓN DE PLANETA ===== */
#main_header > a[href*="cp="] {
        color: #00e0ff !important;
        transition: all 0.2s ease !important;
        text-decoration: none !important;
}



@media (hover: hover) and (pointer: fine) {


  #main_header > a[href*="cp="]:hover {
        color: #66ffff !important;
        text-shadow: 0 0 12px rgba(0, 224, 255, 0.7) !important;
}


}

#main_header > a[href*="cp="] i {
        font-size: 20px !important;
        margin: 5px !important;
        vertical-align: sub !important;
}

/* ===== NOTIFICACIÓN DE MENSAJES ===== */
#newmes {
        background: linear-gradient(135deg, rgba(170, 0, 68, 0.95), rgba(255, 34, 102, 0.95)) !important;
        color: #fff !important;
        font-weight: 700 !important;
        padding: 1px 6px !important;
        border-radius: 10px !important;
        font-size: 10px !important;
        box-shadow: 0 0 8px rgba(255, 34, 102, 0.6) !important;
        margin-left: 3px !important;
        animation: pulseMsg 2s infinite !important;
}

@keyframes pulseMsg {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
}

/* ===== v2.4.31 PANEL DE NOTIFICACIONES DE LA CAMPANA ===== */
.astroio_bell_wrap { position: relative !important; }
.astroio_bell_panel {
        position: absolute !important;
        top: calc(100% + 10px) !important;
        right: 0 !important;
        width: 300px !important;
        max-width: 86vw !important;
        background: rgba(13, 18, 36, 0.97) !important;
        border: 1px solid rgba(0, 224, 255, 0.25) !important;
        border-radius: 12px !important;
        box-shadow: 0 14px 40px rgba(0, 0, 0, 0.6) !important;
        z-index: 999 !important;
        overflow: hidden !important;
        color: #cbd5e1 !important;
        font-family: 'Inter', 'Segoe UI', sans-serif !important;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
}
.astroio_bell_panel.hidden { display: none !important; }
.bell_panel_head {
        text-align: center !important;
        font-weight: 800 !important;
        font-size: 12.5px !important;
        color: #fff !important;
        padding: 10px 12px 8px 12px !important;
        border-bottom: 1px solid rgba(0, 224, 255, 0.15) !important;
        letter-spacing: .4px;
}
.bell_panel_list { max-height: 320px !important; overflow-y: auto !important; }
.bell_panel_list::-webkit-scrollbar { width: 6px !important; }
.bell_panel_list::-webkit-scrollbar-thumb { background: #334155 !important; border-radius: 3px !important; }
/* ─── v7.35: panel blindado en PC y móvil ─────────────────────────
   En PC los ítems no quedaban apilados y el icono salía a la derecha
   con el texto debajo. Con esto la lista ES una columna (cada mensaje
   debajo del otro) y cada ítem ES una fila: icono SVG a la IZQUIERDA
   y el texto a su lado, en la misma línea, siempre. */
.bell_panel_list {
        display: flex !important;
        flex-direction: column !important;
        width: 100% !important;
}
.bell_panel_item {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        justify-content: flex-start !important;
        width: 100% !important;
        box-sizing: border-box !important;
}
.bell_panel_item .bp_ico { order: 1 !important; }
.bell_panel_item .bp_txt { order: 2 !important; }
.bell_panel_item .bp_time { order: 3 !important; margin-left: 8px !important; }
.bell_panel_item {
        display: flex !important;
        align-items: center !important;
        gap: 10px !important;
        padding: 9px 14px !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
        text-decoration: none !important;
        color: #cbd5e1 !important;
        transition: background .2s ease !important;
        position: relative !important;
}

@media (hover: hover) and (pointer: fine) {

  .bell_panel_item:hover { background: rgba(0, 212, 255, 0.07) !important; text-decoration: none !important; }

}
.bell_panel_item .bp_ico {
        width: 30px !important; height: 30px !important;
        border-radius: 8px !important;
        background: #16203a !important;
        border: 1px solid rgba(0, 212, 255, 0.3) !important;
        color: #00d4ff !important;
        display: flex !important; align-items: center !important; justify-content: center !important;
        flex-shrink: 0 !important;
}
.bell_panel_item .bp_ico svg { width: 14px !important; height: 14px !important; }
.bell_panel_item .bp_txt { min-width: 0 !important; flex: 1 !important; }
/* v7.23: el HTML de las campanas del admin no puede romper el panel */
.bell_panel_item .bp_txt,
.bell_panel_item .bp_txt b,
.bell_panel_item .bp_txt span {
        overflow-wrap: anywhere !important;
        word-break: break-word !important;
        max-width: 100% !important;
        display: block !important;
}
.bell_panel_item .bp_txt b { margin-bottom: 2px !important; }
.bell_panel_item .bp_txt b {
        display: block !important;
        font-size: 11.5px !important;
        color: #e2e8f0 !important;
        font-weight: 700 !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
}
.bell_panel_item .bp_txt span {
        display: block !important;
        font-size: 10.5px !important;
        color: #00d4ff !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        margin-top: 1px !important;
}
.bell_panel_item .bp_time { font-size: 9.5px !important; color: #64748b !important; flex-shrink: 0 !important; }
.bell_panel_item.unread .bp_txt b { color: #fff !important; }
.bell_panel_item.unread::after {
        content: '' !important;
        position: absolute !important;
        left: 4px !important; top: 50% !important; transform: translateY(-50%) !important;
        width: 5px !important; height: 5px !important;
        border-radius: 50% !important;
        background: #00d4ff !important;
        box-shadow: 0 0 6px rgba(0, 212, 255, .9) !important;
}
.bell_panel_empty { font-size: 11.5px !important; color: #64748b !important; text-align: center !important; padding: 18px 12px !important; }
.bell_panel_all {
        display: block !important;
        text-align: center !important;
        font-size: 11.5px !important;
        font-weight: 800 !important;
        color: #00d4ff !important;
        padding: 10px 12px !important;
        border-top: 1px solid rgba(0, 224, 255, 0.15) !important;
        text-decoration: none !important;
        transition: background .2s ease !important;
}

@media (hover: hover) and (pointer: fine) {

  .bell_panel_all:hover { background: rgba(0, 212, 255, 0.08) !important; color: #fff !important; text-decoration: none !important; }

}

/* ===== ICONO PVP EN HEADER ===== */
#main_header .header_pvp_icon {
        color: #ff4444 !important;
        position: relative !important;
        display: inline-flex !important;
        align-items: center !important;
        gap: 4px !important;
        padding: 5px 8px !important;
        border-radius: 6px !important;
        border: 1px solid rgba(255, 68, 68, 0.3) !important;
        background: rgba(255, 68, 68, 0.1) !important;
        transition: all 0.25s ease !important;
        text-decoration: none !important;
}



@media (hover: hover) and (pointer: fine) {


  #main_header .header_pvp_icon:hover {
        color: #ffffff !important;
        background: rgba(255, 50, 50, 0.3) !important;
        box-shadow: 0 0 12px rgba(255, 50, 50, 0.6) !important;
        border-color: #ff4444 !important;
        transform: translateY(-2px) !important;
}


}

#main_header .header_pvp_badge {
        display: inline-block;
        margin-left: 3px;
        padding: 1px 5px;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 0;
        vertical-align: middle;
        line-height: 1.2;
        transition: all 0.3s ease;
}

#main_header .header_pvp_badge.state-far {
        background: rgba(0, 200, 100, 0.18);
        color: #88ffbb;
        border: 1px solid rgba(0, 255, 130, 0.4);
}

#main_header .header_pvp_badge.state-soon {
        background: rgba(255, 200, 0, 0.20);
        color: #ffee88;
        border: 1px solid rgba(255, 220, 50, 0.55);
        animation: astroio_pvp_hdr_pulse 1.5s infinite;
}

#main_header .header_pvp_badge.state-active {
        background: rgba(255, 50, 50, 0.25);
        color: #ffbbbb;
        border: 1px solid rgba(255, 80, 80, 0.65);
        font-weight: 900;
        animation: astroio_pvp_hdr_pulse 0.9s infinite;
}

#main_header .header_pvp_badge.state-off {
        display: none;
}

@keyframes astroio_pvp_hdr_pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%      { opacity: 0.65; transform: scale(1.08); }
}

/* ============================================================
   ASTROIO — Mini Torneos
   ============================================================ */
#main_header .header_tourney_icon {
        color: #ffcc66 !important;
        position: relative !important;
        display: inline-flex !important;
        align-items: center !important;
        gap: 4px !important;
        padding: 5px 8px !important;
        border-radius: 6px !important;
        border: 1px solid transparent !important;
        transition: all 0.25s ease !important;
        text-decoration: none !important;
}



@media (hover: hover) and (pointer: fine) {


  #main_header .header_tourney_icon:hover {
        color: #ffe0a0 !important;
        background: rgba(255, 180, 0, 0.15) !important;
        box-shadow: 0 0 12px rgba(255, 200, 50, 0.5) !important;
        border-color: rgba(255, 200, 50, 0.5) !important;
        transform: translateY(-2px) !important;
}


}

#main_header .header_tourney_icon i {
        font-size: 14px !important;
        line-height: 1 !important;
}

/* ============================================================
   ASTROIO — Botón de Descargas en el Header
   ============================================================ */
#main_header .header_download_icon {
        color: #00e0ff !important;
        display: inline-flex !important;
        align-items: center !important;
        padding: 5px 8px !important;
        border-radius: 6px !important;
        border: 1px solid transparent !important;
        transition: all 0.25s ease !important;
        text-decoration: none !important;
}

@media (hover: hover) and (pointer: fine) {

  #main_header .header_download_icon:hover {
        color: #ffffff !important;
        background: rgba(0, 224, 255, 0.2) !important;
        box-shadow: 0 0 12px rgba(0, 224, 255, 0.5) !important;
        border-color: rgba(0, 224, 255, 0.5) !important;
        transform: translateY(-2px) !important;
}

}

/* ═══════════════════════════════════════════════════════════
   ASTROIO — Botón MENÚ RÁPIDO + responsive móvil
   ═══════════════════════════════════════════════════════════ */
#astroio-nav-toggle-wrap { display: none !important; }

/* ===== v7.6 — parte DERECHA de la barra: Online + Bug + Campana + Avatar ===== */
#main_header .main_list_right { margin-left: auto !important; }
#main_header .main_list_right li.online_wrap { display: flex !important; align-items: center !important; }
#main_header .main_list_right a.bug_direct {
        display: inline-flex !important;
        align-items: center !important;
        gap: 7px !important;
        background: #101a30 !important;
        border: 1px solid rgba(0, 204, 255, 0.4) !important;
        border-radius: 999px !important;
        padding: 5px 12px !important;
        color: #7fdcff !important;
        font-size: 11.5px !important;
        font-weight: 700 !important;
        text-decoration: none !important;
}

@media (hover: hover) and (pointer: fine) {

  #main_header .main_list_right a.bug_direct:hover {
        background: rgba(0, 204, 255, 0.12) !important;
        color: #ffffff !important;
        border-color: #00e0ff !important;
}

}
#main_header .main_list_right a.bug_direct svg { width: 14px !important; height: 14px !important; }

/* ══ v3.8 — la CAMPANA con el mismo círculo que Reportar Bug (petición del
   propietario): los dos botones quedan aparejados, cada uno con su icono. ══ */
#main_header .main_list_right li.astroio_bell_wrap > a.astroio_bell {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        background: #101a30 !important;
        border: 1px solid rgba(0, 204, 255, 0.4) !important;
        border-radius: 999px !important;
        padding: 5px 12px !important;
        color: #7fdcff !important;
        text-decoration: none !important;
}

@media (hover: hover) and (pointer: fine) {

  #main_header .main_list_right li.astroio_bell_wrap > a.astroio_bell:hover {
        background: rgba(0, 204, 255, 0.12) !important;
        color: #ffffff !important;
        border-color: #00e0ff !important;
}

}
#main_header .main_list_right li.astroio_bell_wrap > a.astroio_bell svg { width: 14px !important; height: 14px !important; }

/* ══ ASTROIO v7.7 — SECTOR DE PLANETAS: cápsula a la izquierda (estilo Nexus) ══ */
.main_list_left { position: relative !important; display: flex !important; align-items: center !important; margin-right: auto !important; }
.planet_pill {
    display: inline-flex !important;
    align-items: center !important;
    gap: 9px !important;
    background: rgba(13, 20, 38, .88) !important;
    border: 1px solid #2a3a5c !important;
    border-radius: 12px !important;
    padding: 6px 14px 6px 9px !important;
    cursor: pointer !important;
    font-family: inherit !important;
    transition: border-color .15s ease, background .15s ease !important;
}

@media (hover: hover) and (pointer: fine) {

  .planet_pill:hover { border-color: rgba(0, 240, 255, .55) !important; background: rgba(18, 28, 52, .92) !important; }

}
.apball { width: 24px !important; height: 24px !important; flex: 0 0 auto !important; display: block !important; }
.apball.mini { width: 18px !important; height: 18px !important; }
.planet_pill_info b { display: block !important; font-size: 12.5px !important; line-height: 1.18 !important; font-weight: 800 !important; color: #e6f0ff !important; white-space: nowrap !important; }
.planet_pill_info small { display: block !important; color: #7ee9ff !important; font-size: 10px !important; font-weight: 700 !important; letter-spacing: .05em !important; }
.planet_pill_chev { color: #7ee9ff !important; font-size: 11px !important; transition: transform .2s ease !important; }
.planet_pill.open .planet_pill_chev { transform: rotate(180deg) !important; }
.planet_menu {
    position: absolute !important;
    top: calc(100% + 8px) !important;
    left: 0 !important;
    width: 330px !important;
    max-height: 300px !important;
    overflow-y: auto !important;
    background: rgba(9, 14, 27, .97) !important;
    border: 1px solid #23345a !important;
    border-radius: 12px !important;
    padding: 6px !important;
    z-index: 400 !important;
    box-shadow: 0 14px 34px rgba(0, 0, 0, .55) !important;
}
.planet_menu.hidden { display: none !important; }
#main_header .planet_menu a {
    display: flex !important;
    align-items: center !important;
    gap: 9px !important;
    padding: 7px 10px !important;
    border-radius: 9px !important;
    color: #a8b3cf !important;
    font-size: 12.5px !important;
    font-weight: 600 !important;
    text-decoration: none !important;
    text-align: left !important;
    border: 1px solid transparent !important;
}

@media (hover: hover) and (pointer: fine) {

  #main_header .planet_menu a:hover { background: rgba(0, 240, 255, .08) !important; color: #e6f0ff !important; border-color: rgba(0, 240, 255, .25) !important; }

}
#main_header .planet_menu a.current { background: rgba(0, 240, 255, .12) !important; color: #ffffff !important; border-color: rgba(0, 240, 255, .35) !important; }
.planet_menu .pl_name { flex: 1 1 auto !important; min-width: 0 !important; white-space: nowrap !important; overflow: hidden !important; text-overflow: ellipsis !important; }
.planet_menu .pl_coord { flex: 0 0 auto !important; color: #7ee9ff !important; font-size: 10.5px !important; font-weight: 700 !important; letter-spacing: .04em !important; }

@media screen and (max-width: 768px) {
    #main_header {
        display: flex !important;
        flex-wrap: wrap !important;
        justify-content: center !important;
        align-items: center !important;
        gap: 4px !important;
        padding: 6px 8px !important;
    }
    #main_header > a[href*="cp="]:nth-of-type(1) { order: 1 !important; flex: 0 0 auto !important; min-width: 34px !important; }
    #main_header #planetSelectorWrapper { order: 2 !important; flex: 1 1 auto !important; max-width: calc(100% - 100px) !important; display: flex !important; justify-content: center !important; margin: 0 !important; }
    #main_header > a[href*="cp="]:nth-of-type(2) { order: 3 !important; flex: 0 0 auto !important; min-width: 34px !important; }
    #main_header #planetSelector { width: 100% !important; font-size: 13px !important; padding: 7px 10px !important; text-align: center !important; text-align-last: center !important; -moz-text-align-last: center !important; }
    #main_header > a[href*="cp="] i { font-size: 24px !important; margin: 0 !important; vertical-align: middle !important; }

    #astroio-nav-toggle-wrap { display: inline-flex !important; order: 4 !important; flex: 0 0 auto !important; position: relative !important; }
    #astroio-nav-toggle { display: inline-flex !important; align-items: center !important; justify-content: center !important; padding: 6px 12px !important; background: rgba(11, 16, 30, 0.7) !important; color: #00e0ff !important; border: 1px solid rgba(0, 224, 255, 0.4) !important; border-radius: 50px !important; font-size: 11px !important; font-weight: 700 !important; letter-spacing: 0.5px !important; cursor: pointer !important; white-space: nowrap !important; }
    #astroio-nav-toggle .astroio-nav-icon { display: inline-block !important; font-size: 12px !important; transition: transform 0.25s ease !important; }
    #astroio-nav-toggle.is-open .astroio-nav-icon { transform: rotate(180deg) !important; }
    #astroio-nav-toggle-wrap .astroio-nav-badge { position: absolute !important; top: -6px !important; right: -8px !important; background: #dc3545 !important; color: #fff !important; font-size: 10px !important; font-weight: 700 !important; padding: 2px 6px !important; border-radius: 10px !important; min-width: 16px !important; text-align: center !important; z-index: 20 !important; }

    #main_header .main_list_left  { order: 5 !important; flex: 1 1 100% !important; width: 100% !important; float: none !important; text-align: center !important; }
    #main_header .main_list_right { order: 6 !important; flex: 1 1 100% !important; width: 100% !important; float: none !important; text-align: center !important; }
    #main_header .main_list_left ul,
    #main_header .main_list_right ul { display: flex !important; flex-wrap: wrap !important; justify-content: center !important; gap: 2px !important; padding: 0 !important; margin: 0 !important; }
    #main_header .main_list_left li,
    #main_header .main_list_right li { display: inline-block !important; margin: 0 !important; }
    #main_header .main_list_left a,
    #main_header .main_list_right a { font-size: 12px !important; padding: 5px 7px !important; min-width: 22px !important; min-height: 22px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; }
    #main_header .main_list_left a[href*="changelog"] { font-size: 10px !important; padding: 5px 8px !important; }

    #main_header.astroio-nav-collapsed .main_list_left,
    #main_header.astroio-nav-collapsed .main_list_right { display: none !important; }
}


/* v7.7 — la cápsula de planetas en móvil: compacta y primera */
@media screen and (max-width: 768px) {
    #main_header .main_list_left { order: 0 !important; flex: 0 1 auto !important; width: auto !important; float: none !important; text-align: left !important; }
    .planet_menu { width: min(330px, calc(100vw - 24px)) !important; }
}

/* ===== v3.3 — ICONOS DE COMUNIDADES (WhatsApp / Telegram / Discord) ===== */
#main_header a.comm_link { display: inline-flex !important; align-items: center; justify-content: center; width: 30px; height: 30px; border-radius: 8px; padding: 0 !important; transition: all .25s ease !important; border: 1px solid transparent !important; }
#main_header a.comm_link svg { width: 16px; height: 16px; }
#main_header a.comm_whatsapp { color: #25D366 !important; }

@media (hover: hover) and (pointer: fine) {

  #main_header a.comm_whatsapp:hover { color: #fff !important; background: rgba(37, 211, 102, 0.25) !important; border-color: #25D366 !important; box-shadow: 0 0 12px rgba(37, 211, 102, 0.5) !important; transform: translateY(-2px) !important; }

}
#main_header a.comm_telegram { color: #229ED9 !important; }

@media (hover: hover) and (pointer: fine) {

  #main_header a.comm_telegram:hover { color: #fff !important; background: rgba(34, 158, 217, 0.25) !important; border-color: #229ED9 !important; box-shadow: 0 0 12px rgba(34, 158, 217, 0.5) !important; transform: translateY(-2px) !important; }

}
#main_header a.comm_discord { color: #5865F2 !important; }

@media (hover: hover) and (pointer: fine) {

  #main_header a.comm_discord:hover { color: #fff !important; background: rgba(88, 101, 242, 0.25) !important; border-color: #5865F2 !important; box-shadow: 0 0 12px rgba(88, 101, 242, 0.5) !important; transform: translateY(-2px) !important; }

}
@media screen and (max-width: 768px) {
    #main_header a.comm_link { width: 28px !important; height: 28px !important; }
}

/* ═══ v3.7 — VISTA MÓVIL (petición del propietario, foto marcada): cuando
   la pantalla es estrecha (celular con la vista PC = 1024, o ventana chica
   del PC) no salen las comunidades (WhatsApp/Telegram/Discord) ni el
   contador de jugadores online de esta barra: el online vive en la fila del
   perfil (pastilla verde) y las comunidades solo en el PC a pantalla
   completa. NO anidar: el media va a nivel raíz. ═══ */
@media (max-width: 1279px) {
        #main_header .main_list_right li a.comm_link { display: none !important; }
        #main_header .main_list_right li.online_wrap { display: none !important; }

        /* ═══ v3.8 — FILA ÚNICA (petición del propietario): el selector de planeta
           (#planet_sel_wrap) pegado a la IZQUIERDA y Reportar Bug + campana
           (+ avatar) pegados a la DERECHA, todos en la misma fila. ═══ */
        #main_header { display: flex !important; flex-wrap: wrap !important; align-items: center !important; }
        #main_header .main_list_left { order: 1 !important; flex: 0 1 auto !important; width: auto !important; margin-right: auto !important; }
        #main_header .main_list_right { order: 2 !important; flex: 0 0 auto !important; width: auto !important; margin-left: 0 !important; text-align: right !important; }
        #main_header .main_list_right ul { flex-wrap: nowrap !important; justify-content: flex-end !important; }
        #main_header .main_list_right li { display: inline-block !important; margin: 0 !important; }
}
</style>

<div id="main_header">
        {* ══════════════════════════════════════════════════════════════
           ASTROIO v7.7 (petición del propietario): SECTOR DE PLANETAS
           arriba a la IZQUIERDA de la barra superior (estilo Nexus
           Legacy). La tarjeta de planeta SALIÓ del panel izquierdo.
           El planeta se DIBUJA por código (esfera SVG con degradado
           según el tipo: desierto/jungla/océano/templado/hielo/gaseoso/
           luna + continentes + sombra creciente + atmósfera) — CERO
           emojis y CERO fotos. El menú sale hacia abajo, anclado a la
           parte izquierda, con una bola dibujada por planeta (paleta
           según el ID del planeta).
           ══════════════════════════════════════════════════════════════ *}
        <div class="main_list_left" id="planet_sel_wrap">
                <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
                <defs>
                        <radialGradient id="apgg0" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#f2cf9a"/><stop offset="45%" stop-color="#d8a25e"/><stop offset="100%" stop-color="#8a5a2b"/></radialGradient>
                        <radialGradient id="apgg1" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#a6e8b4"/><stop offset="45%" stop-color="#58b96b"/><stop offset="100%" stop-color="#2a7a44"/></radialGradient>
                        <radialGradient id="apgg2" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#8fc4ea"/><stop offset="45%" stop-color="#3b82c4"/><stop offset="100%" stop-color="#1f4f7e"/></radialGradient>
                        <radialGradient id="apgg3" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#aad8f2"/><stop offset="45%" stop-color="#4f9ed9"/><stop offset="100%" stop-color="#2b5f8e"/></radialGradient>
                        <radialGradient id="apgg4" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#eaf6fc"/><stop offset="45%" stop-color="#b8d8e8"/><stop offset="100%" stop-color="#6f9ab0"/></radialGradient>
                        <radialGradient id="apgg5" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#f4cf92"/><stop offset="45%" stop-color="#d99a4e"/><stop offset="100%" stop-color="#9c6428"/></radialGradient>
                        <radialGradient id="apgg6" cx="35%" cy="30%" r="80%"><stop offset="0%" stop-color="#cdd3dc"/><stop offset="45%" stop-color="#9aa0aa"/><stop offset="100%" stop-color="#5c626e"/></radialGradient>
                        <clipPath id="apgclip"><circle cx="12" cy="12" r="9"/></clipPath>
                </defs>
        </svg>
                {* nombre y coordenadas separados del label "Nombre [g:s:p]" *}
                {assign var="curLabel" value=$PlanetSelect[$current_pid]}
                {assign var="brk" value=$curLabel|strrpos:"["}
                {* paleta del planeta ACTUAL según su imagen (dibujo, no foto) *}
                {if $image|strstr:"trockenplanet" or $image|strstr:"wuestenplanet"}
                        {assign var="apal" value=0}
                {elseif $image|strstr:"dschjungelplanet"}
                        {assign var="apal" value=1}
                {elseif $image|strstr:"wasserplanet"}
                        {assign var="apal" value=2}
                {elseif $image|strstr:"normaltempplanet"}
                        {assign var="apal" value=3}
                {elseif $image|strstr:"eisplanet"}
                        {assign var="apal" value=4}
                {elseif $image|strstr:"gasplanet"}
                        {assign var="apal" value=5}
                {elseif $image|strstr:"mond"}
                        {assign var="apal" value=6}
                {else}
                        {assign var="apal" value=3}
                {/if}
                <button class="planet_pill" id="astroio_planet_btn" type="button" title="Cambiar planeta">
                        <svg class="apball" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="url(#apgg{$apal})"/><g clip-path="url(#apgclip)"><ellipse cx="9.5" cy="10" rx="4.2" ry="2.6" fill="rgba(255,255,255,.16)" transform="rotate(-18 9.5 10)"/><ellipse cx="14.5" cy="14.5" rx="3.4" ry="2" fill="rgba(8,14,28,.22)" transform="rotate(12 14.5 14.5)"/><ellipse cx="13" cy="7.5" rx="2.1" ry="1.2" fill="rgba(8,14,28,.16)" transform="rotate(-8 13 7.5)"/><circle cx="17" cy="12" r="9" fill="rgba(6,11,22,.35)"/></g><circle cx="12" cy="12" r="9.6" fill="none" stroke="rgba(126,233,255,.4)" stroke-width=".8"/></svg>
                        <span class="planet_pill_info">
                                <b>{if $brk !== false}{$curLabel|substr:0:$brk|trim}{else}{$curLabel}{/if}</b>
                                <small>{if $brk !== false}{$curLabel|substr:$brk}{/if}</small>
                        </span>
                        <span class="planet_pill_chev">&#9662;</span>
                </button>
                <div class="planet_menu hidden" id="astroio_planet_menu">
                        {foreach $PlanetSelect as $pid => $label}
                        {assign var="pbrk" value=$label|strrpos:"["}
                        {assign var="ppal" value=$pid%7}
                        <a href="{if $planetSwitchPage}game.php?page={$planetSwitchPage}{if $planetSwitchMode}&mode={$planetSwitchMode}{/if}&cp={$pid}{else}?cp={$pid}{/if}" class="{if $pid == $current_pid}current{/if}">
                                <svg class="apball mini" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="url(#apgg{$ppal})"/><g clip-path="url(#apgclip)"><ellipse cx="9.5" cy="10" rx="4.2" ry="2.6" fill="rgba(255,255,255,.16)" transform="rotate(-18 9.5 10)"/><ellipse cx="14.5" cy="14.5" rx="3.4" ry="2" fill="rgba(8,14,28,.22)" transform="rotate(12 14.5 14.5)"/><circle cx="17" cy="12" r="9" fill="rgba(6,11,22,.35)"/></g><circle cx="12" cy="12" r="9.6" fill="none" stroke="rgba(126,233,255,.35)" stroke-width=".8"/></svg>
                                <span class="pl_name">{if $pbrk !== false}{$label|substr:0:$pbrk|trim}{else}{$label}{/if}</span>
                                <small class="pl_coord">{if $pbrk !== false}{$label|substr:$pbrk}{/if}</small>
                        </a>
                        {/foreach}
                </div>
        </div>
        <div class="main_list_right">
                <ul>
                        {* ══ v7.5 (petición del propietario): la parte izquierda de la barra
                           superior queda SOLO con: contador de jugadores online, Reportar Bug,
                           campana de notificaciones y avatar (con su menú). Todos los demás
                           botones de la parte de arriba se retiran. CERO emojis. ══ *}
                        {* ══ v3.3 (petición del propietario): iconos de las comunidades.
                           Dibujados por código (SVG de marca), CERO emojis, abren en pestaña nueva. ══ *}
                        <li><a class="comm_link comm_whatsapp" href="https://chat.whatsapp.com/D50zNdaNu0n2JxqxtBmKiK" target="_blank" rel="noopener" title="&Uacute;nete al grupo de WhatsApp"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.49 0 1.47 1.07 2.89 1.22 3.09.15.2 2.1 3.2 5.1 4.49.71.31 1.27.49 1.7.63.72.23 1.37.2 1.88.12.58-.09 1.76-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.8h-.01a9.8 9.8 0 0 1-5-1.37l-.36-.21-3.72.97 1-3.62-.24-.37a9.8 9.8 0 0 1-1.5-5.23c0-5.42 4.42-9.83 9.85-9.83a9.77 9.77 0 0 1 6.95 2.88 9.8 9.8 0 0 1 2.88 6.96c-.01 5.42-4.43 9.82-9.85 9.82M20.52 3.49A11.8 11.8 0 0 0 12.05 0C5.5 0 .16 5.33.16 11.89c0 2.1.55 4.14 1.6 5.95L.05 24l6.3-1.65a11.9 11.9 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.33 11.89-11.89 0-3.18-1.24-6.16-3.41-8.42"/></svg></a></li>
                        <li><a class="comm_link comm_telegram" href="https://t.me/+FwdrSAJU5rA5Yzcx" target="_blank" rel="noopener" title="&Uacute;nete a la comunidad de Telegram"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.94 3.02a1.5 1.5 0 0 0-1.53-.26L3.4 9.79c-1.17.46-1.15 1.13-.2 1.42l4.55 1.42 1.06 3.24c.13.36.24.5.46.5.22 0 .31-.1.55-.31l2.17-2.1 4.53 3.35c.83.46 1.43.22 1.63-.77l2.96-13.97c.3-1.19-.46-1.73-1.17-1.55zM8.13 12.38l9.72-6.13c.44-.27.85-.13.52.17l-8.32 7.5-.32 3.53-1.6-5.07z"/></svg></a></li>
                        <li><a class="comm_link comm_discord" href="https://discord.gg/bDMjbKSw9j" target="_blank" rel="noopener" title="&Uacute;nete al servidor de Discord"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.32 4.37a19.8 19.8 0 0 0-4.89-1.52.07.07 0 0 0-.08.04c-.21.38-.44.87-.6 1.25a18.3 18.3 0 0 0-5.5 0 12.6 12.6 0 0 0-.61-1.25.08.08 0 0 0-.08-.04 19.7 19.7 0 0 0-4.88 1.52.07.07 0 0 0-.04.03C.53 9.05-.32 13.58.1 18.06a.08.08 0 0 0 .03.05 19.9 19.9 0 0 0 6 3.03.08.08 0 0 0 .08-.03c.46-.63.87-1.3 1.22-2a.08.08 0 0 0-.04-.11 13.1 13.1 0 0 1-1.87-.89.08.08 0 0 1-.01-.13c.13-.09.25-.19.37-.29a.07.07 0 0 1 .08-.01c3.93 1.8 8.18 1.8 12.06 0a.07.07 0 0 1 .08.01c.12.1.24.2.37.29a.08.08 0 0 1-.01.13 12.3 12.3 0 0 1-1.87.88.08.08 0 0 0-.04.12c.36.7.78 1.36 1.22 1.99a.08.08 0 0 0 .08.03 19.8 19.8 0 0 0 6.02-3.03.08.08 0 0 0 .03-.05c.5-5.18-.84-9.68-3.55-13.66a.06.06 0 0 0-.03-.03zM7.35 15.34c-1.18 0-2.16-1.08-2.16-2.42 0-1.33.95-2.42 2.16-2.42 1.21 0 2.18 1.1 2.16 2.42 0 1.34-.95 2.42-2.16 2.42zm7.68 0c-1.18 0-2.15-1.08-2.15-2.42 0-1.33.95-2.42 2.15-2.42 1.22 0 2.18 1.1 2.16 2.42 0 1.34-.94 2.42-2.16 2.42z"/></svg></a></li>
                        <li class="online_wrap" title="Jugadores conectados ahora">
                                <span class="astroio_online_pill"><span class="online_dot"></span><b>{$onlineNow}</b>&nbsp;Online</span>
                        </li>
                        {if isModuleAvailable($smarty.const.MODULE_BUGREPORT)}
                        <li><a class="bug_direct" href="game.php?page=soporte&tab=bugs&mode=bugNuevo" title="Reportar Bug"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="13" rx="5" ry="6.5"/><line x1="12" y1="6.5" x2="12" y2="4"/><path d="M7 9L4.5 7M17 9l2.5-2M6.5 13H3.5M20.5 13h-3M7 17l-2.5 2M17 17l2.5 2"/><path d="M9 6.5a3 3 0 0 1 6 0"/></svg></a></li>
                        {/if}
                        {* v7.5: la CAMPANA muda del lado derecho a la parte izquierda *}
                        <!-- ═══ v4.6 campanita / v2.4.31 panel de notificaciones ═══ -->
                        <li class="astroio_bell_wrap">
                                <a href="game.php?page=messages" title="Notificaciones" class="astroio_bell" id="astroio_bell_btn" data-noload>
                                        <svg class="mico" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
                                        {nocache}{if $new_message > 0}<span class="bell_badge">{if $new_message > 99}99+{else}{$new_message}{/if}</span>{/if}{/nocache}
                                </a>
                                <!-- Panel de notificaciones (recientes + enlace a todos) -->
                                <div id="astroio_bell_panel" class="astroio_bell_panel hidden">
                                        <div class="bell_panel_head">Notificaciones</div>
                                        <div class="bell_panel_list" id="bell_panel_list">
                                                <div class="bell_panel_empty">Cargando...</div>
                                        </div>
                                        <a class="bell_panel_all" href="game.php?page=messages">Ver todos los mensajes</a>
                                </div>
                        </li>
                        {* v7.5: el AVATAR muda del lado derecho a la parte izquierda *}

                        <!-- ═══ v4.6: avatar + submenú con los ajustes ═══ -->
                        <li class="avatar_wrap">
                                <button id="astroio_avatar_btn" type="button" title="Tu cuenta">
                                        <img class="avatar_img" src="{$userAvatar}" alt="">
                                        <span class="avatar_name">{$username}</span>
                                        <span class="avatar_chev"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span>
                                </button>
                                <div id="astroio_avatar_menu" class="hidden">
                                        <div class="avatar_menu_head">
                                                <img src="{$userAvatar}" alt="">
                                                <div><b>{$username}</b><small>{$userRankName|default:'Comandante'} &middot; {$userPoints|number} pts</small></div>
                                        </div>
                                        {* ═══ v3.2: datos del jugador (foto): billetera NTX-20 + Monedas de Guerra (tienda WAR), correo y posición del jugador en la tabla de estadísticas ═══ *}
                                        <div class="avatar_menu_info">
                                                                                <div class="avatar_info_row wallet" title="Tu saldo de NTX-20"><span><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="6" width="19" height="14" rx="2"/><line x1="16" y1="12" x2="21.5" y2="12"/><line x1="2.5" y1="9.5" x2="21.5" y2="9.5"/></svg> Billetera NTX-20</span><b>{$ntx20|number}</b></div>
                                                                                <div class="avatar_info_row wallet" title="Monedas de Guerra: se ganan en las guerras y se gastan en la tienda WAR"><span><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4l6 6M21 4l-6 6"/><path d="M3 4l2-1 5 7-2 2L3 6z"/><path d="M21 4l-2-1-5 7 2 2 5-6z"/><path d="M5 20l7-7M19 20l-7-7"/><circle cx="12" cy="15" r="2"/></svg> Monedas de Guerra</span><b>{$warMonedas|number}</b></div>
                                                                                <div class="avatar_info_row"><span><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M2.5 7l9.5 6 9.5-6"/></svg> Correo</span><b>{$userEmail}</b></div>
                                                                                <div class="avatar_info_row" title="Tu posici&oacute;n en la tabla de estad&iacute;sticas"><span><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v4a5 5 0 0 1-10 0z"/><path d="M7 5H4v2a3 3 0 0 0 3 3"/><path d="M17 5h3v2a3 3 0 0 1-3 3"/></svg> Posici&oacute;n</span><b>{if $userRank > 0}#{$userRank}{else}&mdash;{/if}</b></div>
                                                                                </div>
                                                                                <a href="game.php?page=imperium"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18"/><path d="M5 21V8l2-2V4h3v2h4V4h3v2l2 2v13"/><line x1="10" y1="21" x2="10" y2="15"/><line x1="14" y1="21" x2="14" y2="15"/></svg> Imperio</a>
                                                                                <a href="game.php?page=statistics"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/></svg> Estad&iacute;sticas</a>
                                                                                <a href="game.php?page=battleHall"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="21" x2="21" y2="21"/><rect x="4" y="13" width="4.5" height="8"/><rect x="9.75" y="8" width="4.5" height="13"/><rect x="15.5" y="10.5" width="4.5" height="10.5"/></svg> Top de Batallas</a>
                                                                                <a href="game.php?page=records"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 18h16"/><path d="M5 18L3.5 8l4.5 3L12 5l4 6 4.5-3L19 18"/></svg> R&eacute;cord</a>
                                                                                <a href="game.php?page=buddylist"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="3.5"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M15 3.13a4 4 0 0 1 0 7.75"/></svg> Lista de Compa&ntilde;eros</a>
                                                                                <a href="game.php?page=banList"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><line x1="5.6" y1="5.6" x2="18.4" y2="18.4"/></svg> Jugadores Baneados</a>
                                                                                <a href="javascript:OpenPopup('?page=notes', 'notes', 720, 300);"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg> Notas</a>
                                                                                {* ══ v7.18 (petición del propietario): botón de Descarga debajo de Notas, para que los jugadores puedan descargar la app (APK oficial y BETA) desde el menú de su perfil ══ *}
                                                                                <a href="game.php?page=descargas"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Descargar</a>
                                                                                <a href="game.php?page=settings"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Ajustes</a>
                                                                                <a href="game.php?page=logout" class="salir"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="12" height="18" rx="1"/><line x1="13" y1="12" x2="13.01" y2="12"/><path d="M16 21h4"/></svg> Cerrar sesi&oacute;n</a>
                                                                                
                                </div>
                        </li>
                </ul>
        </div>


        <div class="clear"></div>
</div>

<script>

/* Countdown PvP en header (sin cambios) */
(function() {
    var link  = document.getElementById('header_pvp_link');
    var badge = document.getElementById('header_pvp_badge');
    if (!link || !badge) return;

    var arenaActive      = parseInt(link.getAttribute('data-arena-active')      || '0', 10);
    var arenaWaiting     = parseInt(link.getAttribute('data-arena-waiting')     || '0', 10);
    var tournamentActive = parseInt(link.getAttribute('data-tournament-active') || '0', 10);
    var tournamentStatus = (link.getAttribute('data-tournament-status') || '').trim();
    var tournamentTime   = parseInt(link.getAttribute('data-tournament-time')   || '0', 10);

    function formatCountdown(s) {
        if (s <= 0) return '0s';
        var d = Math.floor(s/86400), h = Math.floor((s%86400)/3600),
            m = Math.floor((s%3600)/60), sc = s%60;
        if (d > 0) return d+'d '+h+'h';
        if (h > 0) return h+'h '+m+'m';
        if (m > 0) return m+'m '+sc+'s';
        return sc+'s';
    }
    function setBadge(t, c) { badge.textContent = t; badge.className = 'header_pvp_badge ' + c; }

    function upd() {
        var now = Math.floor(Date.now() / 1000);
        if (tournamentActive === 1 && tournamentStatus === 'running') { setBadge('EN CURSO','state-active'); return; }
        if (tournamentActive === 1 && tournamentStatus === 'registration') {
            setBadge(tournamentTime > now ? formatCountdown(tournamentTime-now) : 'INSCRIPCIÓN', 'state-soon'); return;
        }
        if (arenaActive > 0)  { setBadge(arenaActive+' activas', 'state-active'); return; }
        if (arenaWaiting > 0) { setBadge(arenaWaiting+' abiertas', 'state-far');    return; }
        setBadge('','state-off');
    }
    setInterval(upd, 1000); upd();
})();

/* ═══════════════════════════════════════════════════════════
   v7.9 — PANEL DE NOTIFICACIONES DE LA CAMPANA
   Muestra los ULTIMOS 5 mensajes recibidos (getRecent LIMIT 5).
   Al apretar una notificacion se va al sistema de mensajes con
   ESE mensaje ya abierto (&mid=ID): si el mensaje no esta en la
   primera pagina de la bandeja, message.js lo pide al servidor
   (mode=getOne) y lo abre igual. "Ver todos los mensajes" abre
   la bandeja completa para que el usuario elija cualquier
   mensaje. Iconos SVG (el juego no usa emojis en este módulo).
   Expuesto como window.AstroBell para que message.js repinte
   el badge al leer/borrar mensajes.
   ═══════════════════════════════════════════════════════════ */
(function() {
    var btn   = document.getElementById('astroio_bell_btn');
    var panel = document.getElementById('astroio_bell_panel');
    var list  = document.getElementById('bell_panel_list');
    if (!btn || !panel || !list) return;

    /* icono SVG por tipo de mensaje (mismo mapa que la página de mensajes) */
    var ICO = {
        50 : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/></svg>',
        1  : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
        2  : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
        3  : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>',
        4  : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 11-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 11-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 11-2.83-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 110-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 112.83-2.83l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 114 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 112.83 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 110 4h-.09a1.65 1.65 0 00-1.51 1z"/></svg>',
        0  : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>',
        15 : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88" fill="currentColor" stroke="none"/></svg>'
    };
    var ICO_DEF = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7l9 6 9-6M3 7v10a2 2 0 002 2h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2z"/></svg>';

    function esc(s) {
        var d = document.createElement('i');
        d.textContent = (s === null || typeof s === 'undefined') ? '' : String(s);
        return d.innerHTML;
    }

    function escapeAttr(s) { return esc(s).replace(/'/g, '&#39;').replace(/"/g, '&quot;'); }

    /* v7.24: las campanas del admin creadas ANTES del fix llegan de la BD
       con el HTML ya escapado (&lt;span class="admin"&gt;...). Si un mensaje
       de tipo 100 trae entidades, se decodifican UNA vez para pintarlo con
       su formato real (negrita/colores del administrador). */
    function unesc(s) {
        if (s === null || typeof s === 'undefined') return '';
        s = String(s);
        if (s.indexOf('&') === -1) return s;
        var t = document.createElement('textarea');
        t.innerHTML = s;
        return t.value;
    }

    /* v7.35 (petición del propietario): las campanas del admin (tipo 100)
       llegan de la BD con etiquetas <span class="admin">...</span> dentro del
       asunto y del remitente. Se muestran IGUAL que los demás mensajes:
       texto plano y limpio, sin etiquetas visibles ni formato especial.
       (unesc una vez → quitar etiquetas → escapar como cualquier mensaje) */
    function textoPlano(s) {
        var x = unesc(s);
        x = x.replace(/<[^>]*>/g, ' ');
        x = x.replace(/\s+/g, ' ').trim();
        return x;
    }

    function renderItems(rows) {
        if (!rows || !rows.length) {
            list.innerHTML = '<div class="bell_panel_empty">No tienes mensajes nuevos.</div>';
            return;
        }
        var html = '';
        for (var i = 0; i < rows.length; i++) {
            var r = rows[i];
            var ico = ICO[r.type] || ICO_DEF;
            /* v2.4.32 (peticion del propietario): cada notificacion abre el
               sistema de mensajes con ESE mensaje ya abierto (&mid=ID) */
            /* v7.23: las campanas del ADMIN (tipo 100) llevan HTML propio
               (<span class="admin">...) y se pintan tal cual; los mensajes
               entre jugadores siguen escapados (anti-XSS) */
            /* v7.37 — tipo 50 (envío del admin) o cualquier texto con
               <span guardado → texto plano igual que los demás mensajes */
            var ad = (parseInt(r.type, 10) === 100 || parseInt(r.type, 10) === 50 ||
                      unesc(r.subject).indexOf('<span') !== -1 || unesc(r.from).indexOf('<span') !== -1);
            if (ad) { r.subject = textoPlano(r.subject); r.from = textoPlano(r.from); }
            html += '<a class="bell_panel_item' + (r.unread ? ' unread' : '') + '" href="game.php?page=messages&mid=' + parseInt(r.id, 10) + '">' +
                        '<span class="bp_ico">' + ico + '</span>' +
                        '<span class="bp_txt"><b>' + esc(r.subject) + '</b><span>' + esc(r.from) + '</span></span>' +
                        '<span class="bp_time">' + esc(r.time) + '</span>' +
                    '</a>';
        }
        list.innerHTML = html;
    }

    function refreshBadge(total) {
        var badge = btn.querySelector('.bell_badge');
        if (total > 0) {
            if (!badge) {
                badge = document.createElement('span');
                badge.className = 'bell_badge';
                btn.appendChild(badge);
            }
            badge.textContent = (total > 99 ? '99+' : total);
        } else if (badge) {
            badge.remove();
        }
    }

    function loadJSON(url, cb) {
        try {
            var x = new XMLHttpRequest();
            x.open('GET', url, true);
            x.onreadystatechange = function() {
                if (x.readyState !== 4) return;
                var data = null;
                try { data = JSON.parse(x.responseText); } catch (e) {}
                cb(data);
            };
            x.send();
        } catch (e) { cb(null); }
    }

    function load() {
        list.innerHTML = '<div class="bell_panel_empty">Cargando...</div>';
        /* recientes: JSON con id/from/subject/type/unread/time */
        loadJSON('game.php?page=messages&mode=getRecent', function(rows) { renderItems(rows); });
        /* badge real en vivo */
        loadJSON('game.php?page=messages&mode=getUnreadCounts', function(c) {
            if (c) refreshBadge(parseInt(c[100], 10) || 0);
        });
    }

    function toggle(ev) {
        ev.preventDefault();
        ev.stopPropagation();
        if (panel.classList.contains('hidden')) {
            panel.classList.remove('hidden');
            load();
        } else {
            panel.classList.add('hidden');
        }
    }

    btn.addEventListener('click', toggle);
    document.addEventListener('click', function(ev) {
        if (panel.classList.contains('hidden')) return;
        if (panel.contains(ev.target) || btn.contains(ev.target)) return;
        panel.classList.add('hidden');
    });

    /* API pública: message.js repinta el badge llamando AstroBell.render(counts) */
    window.AstroBell = {
        render: function(counts) {
            if (counts && typeof counts === 'object') refreshBadge(parseInt(counts[100], 10) || 0);
        },
        reload: function() { if (!panel.classList.contains('hidden')) load(); }
    };
})();

/* ═══════════════════════════════════════════════════════════
   v7.7 — SECTOR DE PLANETAS: la cápsula de la izquierda abre el
   menú de planetas hacia abajo, anclado a la parte izquierda.
   ═══════════════════════════════════════════════════════════ */
(function() {
    var btn  = document.getElementById('astroio_planet_btn');
    var menu = document.getElementById('astroio_planet_menu');
    if (!btn || !menu) return;
    function closeMenu() {
        menu.classList.add('hidden');
        btn.classList.remove('open');
    }
    btn.addEventListener('click', function(e) {
        e.stopPropagation();
        menu.classList.toggle('hidden');
        btn.classList.toggle('open');
    });
    document.addEventListener('click', function(e) {
        if (menu.classList.contains('hidden')) return;
        if (menu.contains(e.target) || btn.contains(e.target)) return;
        closeMenu();
    });
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') closeMenu();
    });
})();
</script>
