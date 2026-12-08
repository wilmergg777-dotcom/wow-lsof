<style>
/* ===== MENÚ LATERAL MODERNO ASTROIO (SEMI-TRANSPARENTE) ===== */
#leftmenu {
        background: rgba(11, 16, 30, 0.72);
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);
        border-radius: 10px;
        padding: 0;
        margin: 6px;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.5);
        overflow: hidden;
        font-family: 'Segoe UI', Roboto, sans-serif;
        border: 1px solid rgba(0, 200, 255, 0.2);
}

#leftmenu .menu_header {
        background: linear-gradient(135deg, #0f1624 0%, #1a2332 100%);
        border-bottom: 2px solid #00ccff;
        color: #cbd5e1;
        padding: 10px 12px;
        font-size: 11px;
        font-weight: 600;
        border-radius: 10px 10px 0 0;
}

#leftmenu .menu_header .user_row {
        font-size: 12px;
        margin-bottom: 6px;
        font-weight: 600;
        color: #94a3b8;
}

#leftmenu .menu_header .user_row span {
        color: #00e0ff;
        font-weight: 700;
        text-shadow: 0 0 8px rgba(0, 224, 255, 0.4);
}

#leftmenu .menu_header .stats_row {
        display: flex;
        flex-direction: column;
        gap: 3px;
        font-size: 10px;
        font-weight: 500;
}

#leftmenu .menu_header .stat_item {
        color: #94a3b8;
        display: flex;
        align-items: center;
        justify-content: space-between;
}

#leftmenu .menu_header .stat_item.green {
        color: #4aff88;
}

#leftmenu .menu_header .stat_item .value {
        color: #00e0ff;
        font-family: 'Courier New', monospace;
        font-weight: 700;
}

#leftmenu .menu_header .stat_item.green .value {
        color: #4aff88;
}

#leftmenu .menu_header .copy_row {
        font-size: 9px;
        color: #475569;
        margin-top: 8px;
        padding-top: 6px;
        border-top: 1px solid rgba(255, 255, 255, 0.05);
        text-align: center;
}

#leftmenu .alerts_row {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 3px;
        padding: 5px 6px;
        background: rgba(0, 0, 0, 0.35);
        border-top: 1px solid rgba(255, 200, 50, 0.20);
        border-bottom: 1px solid rgba(255, 200, 50, 0.20);
}

#leftmenu .alert_btn {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 24px;
        border-radius: 5px;
        font-size: 12px;
        border: 1px solid;
        box-sizing: border-box;
        user-select: none;
        position: relative;
        transition: all 0.25s ease;
}

#leftmenu .alert_btn.off {
        background: rgba(60, 70, 90, 0.20);
        border-color: rgba(90, 110, 140, 0.30);
        opacity: 0.45;
        filter: grayscale(80%);
}

#leftmenu .alert_btn.attack.active {
        background: rgba(255, 0, 0, 0.25);
        border-color: #ff0000;
        animation: astroio_alert_red 1s infinite;
}

@keyframes astroio_alert_red {
        0%, 100% {
                background: rgba(255, 0, 0, 0.55);
                box-shadow: 0 0 10px rgba(255, 0, 0, 0.9);
        }
        50% {
                background: rgba(255, 0, 0, 0.05);
                box-shadow: none;
        }
}

#leftmenu .alert_btn.spy.active {
        background: rgba(255, 204, 0, 0.25);
        border-color: #ffcc00;
        animation: astroio_alert_yellow 1s infinite;
}

@keyframes astroio_alert_yellow {
        0%, 100% {
                background: rgba(255, 204, 0, 0.55);
                box-shadow: 0 0 10px rgba(255, 204, 0, 0.85);
        }
        50% {
                background: rgba(255, 204, 0, 0.05);
                box-shadow: none;
        }
}

#leftmenu .alert_btn.transport.active {
        background: rgba(0, 136, 255, 0.25);
        border-color: #0088ff;
        animation: astroio_alert_blue 1s infinite;
}

@keyframes astroio_alert_blue {
        0%, 100% {
                background: rgba(0, 136, 255, 0.55);
                box-shadow: 0 0 10px rgba(0, 136, 255, 0.85);
        }
        50% {
                background: rgba(0, 136, 255, 0.05);
                box-shadow: none;
        }
}

#leftmenu .menu_tabs {
        display: flex;
        gap: 3px;
        padding: 4px;
        background: rgba(0, 0, 0, 0.3);
        border-bottom: 1px solid rgba(0, 200, 255, 0.15);
}

#leftmenu .menu_tab_btn {
        flex: 1;
        padding: 4px 3px;
        text-align: center;
        border-radius: 6px;
        font-size: 9px;
        font-weight: 700;
        cursor: pointer;
        user-select: none;
        transition: all 0.25s ease;
        border: 1px solid transparent;
        letter-spacing: 0.4px;
}

#leftmenu .menu_tab_btn.nom {
        background: rgba(0, 150, 255, 0.15);
        color: #66ccff;
        border-color: rgba(0, 200, 255, 0.3);
}

#leftmenu .menu_tab_btn.nom.active,
#leftmenu .menu_tab_btn.nom:hover {
        background: linear-gradient(135deg, rgba(0, 102, 204, 0.9), rgba(0, 153, 255, 0.9));
        color: #fff;
        box-shadow: 0 3px 8px rgba(0, 150, 255, 0.4);
        border-color: #00ccff;
}

#leftmenu .menu_tab_btn.mop {
        background: rgba(150, 0, 255, 0.15);
        color: #cc88ff;
        border-color: rgba(180, 100, 255, 0.3);
}

#leftmenu .menu_tab_btn.mop.active,
#leftmenu .menu_tab_btn.mop:hover {
        background: linear-gradient(135deg, rgba(119, 0, 204, 0.9), rgba(170, 68, 255, 0.9));
        color: #fff;
        box-shadow: 0 3px 8px rgba(150, 0, 255, 0.4);
        border-color: #cc88ff;
}

#leftmenu .tab_content {
        padding: 4px;
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 3px;
}

#leftmenu .tab_content.hidden {
        display: none;
}

#leftmenu .tab_content a {
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 3px 2px;
        color: #66ccff !important;
        text-decoration: none;
        border-radius: 4px;
        font-weight: 600;
        font-size: 8px;
        background: rgba(0, 150, 255, 0.12);
        border: 1px solid rgba(0, 200, 255, 0.25);
        transition: all 0.25s ease;
        letter-spacing: 0.3px;
        min-height: 22px;
        line-height: 1.1;
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(4px);
        -webkit-backdrop-filter: blur(4px);
}

#leftmenu .tab_content a::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        height: 100%;
        width: 3px;
        background: #00ccff;
        transform: scaleY(0);
        transition: transform 0.25s ease;
}

#leftmenu .tab_content a:hover {
        background: rgba(0, 200, 255, 0.25);
        color: #00e0ff !important;
        transform: translateY(-2px);
        box-shadow: 0 3px 10px rgba(0, 200, 255, 0.35);
        border-color: #00ccff;
}

#leftmenu .tab_content a:hover::before {
        transform: scaleY(1);
}

#leftmenu .tab_content.mop a {
        color: #cc88ff !important;
        background: rgba(150, 0, 255, 0.12);
        border: 1px solid rgba(180, 100, 255, 0.25);
}

#leftmenu .tab_content.mop a::before {
        background: #cc88ff;
}

#leftmenu .tab_content.mop a:hover {
        background: rgba(150, 0, 255, 0.25);
        color: #dd99ff !important;
        box-shadow: 0 3px 10px rgba(150, 0, 255, 0.35);
        border-color: #cc88ff;
}

#leftmenu .tab_content.mop a.wallet_mop_btn {
        color: #66ffaa !important;
        background: rgba(0, 255, 130, 0.12);
        border: 1px solid rgba(0, 255, 130, 0.4);
        font-weight: 800;
        letter-spacing: 0.5px;
}

#leftmenu .tab_content.mop a.wallet_mop_btn::before {
        background: #00ff88;
}

#leftmenu .tab_content.mop a.wallet_mop_btn:hover {
        background: rgba(0, 255, 130, 0.28);
        color: #aaffcc !important;
        border-color: #00ff88;
        box-shadow: 0 3px 10px rgba(0, 255, 130, 0.55);
}

#leftmenu .tab_content.mop a.raffle_mop_btn {
        color: #66ffee !important;
        background: rgba(0, 255, 220, 0.12);
        border: 1px solid rgba(0, 255, 220, 0.4);
        font-weight: 800;
        letter-spacing: 0.5px;
}

#leftmenu .tab_content.mop a.raffle_mop_btn::before {
        background: #00ffdd;
}

#leftmenu .tab_content.mop a.raffle_mop_btn:hover {
        background: rgba(0, 255, 220, 0.28);
        color: #aaffee !important;
        border-color: #00ffdd;
        box-shadow: 0 3px 10px rgba(0, 255, 220, 0.6);
}

#leftmenu .tab_content.mop a.lottery_mop_btn {
        color: #ffdd88 !important;
        background: rgba(255, 200, 0, 0.12);
        border: 1px solid rgba(255, 200, 0, 0.4);
        font-weight: 800;
        letter-spacing: 0.5px;
}

#leftmenu .tab_content.mop a.lottery_mop_btn::before {
        background: #ffcc00;
}

#leftmenu .tab_content.mop a.lottery_mop_btn:hover {
        background: rgba(255, 200, 0, 0.28);
        color: #ffeeaa !important;
        border-color: #ffcc00;
        box-shadow: 0 3px 10px rgba(255, 200, 0, 0.6);
}

#leftmenu .tab_content.mop a.tasks_mop_btn {
        color: #88ccff !important;
        background: rgba(0, 150, 255, 0.12);
        border: 1px solid rgba(0, 180, 255, 0.4);
        font-weight: 800;
        letter-spacing: 0.5px;
}

#leftmenu .tab_content.mop a.tasks_mop_btn::before {
        background: #00aaff;
}

#leftmenu .tab_content.mop a.tasks_mop_btn:hover {
        background: rgba(0, 180, 255, 0.28);
        color: #aaddff !important;
        border-color: #00aaff;
        box-shadow: 0 3px 10px rgba(0, 170, 255, 0.6);
}

/* ============================================================
   ASTROIO — Mini Torneos (nuevo botón MOP)
   ============================================================ */
#leftmenu .tab_content.mop a.tourney_mop_btn {
        color: #ffcc66 !important;
        background: linear-gradient(135deg, rgba(255, 180, 0, 0.15), rgba(255, 120, 0, 0.15));
        border: 1px solid rgba(255, 200, 50, 0.55);
        font-weight: 800;
        letter-spacing: 0.5px;
        text-shadow: 0 0 6px rgba(255, 200, 50, 0.4);
}

#leftmenu .tab_content.mop a.tourney_mop_btn::before {
        background: linear-gradient(180deg, #ffdd88, #ff9900);
}

#leftmenu .tab_content.mop a.tourney_mop_btn:hover {
        background: linear-gradient(135deg, rgba(255, 200, 50, 0.35), rgba(255, 130, 0, 0.35));
        color: #fff5cc !important;
        border-color: #ffcc00;
        box-shadow: 0 3px 12px rgba(255, 200, 50, 0.7);
        text-shadow: 0 0 10px rgba(255, 220, 100, 0.9);
}
/* ============================================================ */

/* ============================================================
   ASTROIO — La Cueva Pirata (nuevo botón MOP)
   ============================================================ */
#leftmenu .tab_content.mop a.cueva_mop_btn {
        color: #ffd700 !important; /* Dorado Pirata */
        background: linear-gradient(135deg, rgba(80, 20, 20, 0.4), rgba(30, 10, 10, 0.4));
        border: 1px solid rgba(255, 215, 0, 0.5);
        font-weight: 800;
        letter-spacing: 0.5px;
        text-shadow: 0 0 6px rgba(255, 215, 0, 0.6);
}

#leftmenu .tab_content.mop a.cueva_mop_btn::before {
        background: linear-gradient(180deg, #ffd700, #b8860b);
}

#leftmenu .tab_content.mop a.cueva_mop_btn:hover {
        background: linear-gradient(135deg, rgba(255, 215, 0, 0.3), rgba(80, 20, 20, 0.6));
        color: #ffffff !important;
        border-color: #ffd700;
        box-shadow: 0 3px 12px rgba(255, 215, 0, 0.6);
        text-shadow: 0 0 10px rgba(255, 255, 255, 0.8);
}
/* ============================================================ */

#leftmenu .tab_content.mop a.pve_mop_btn {
        color: #dd99ff !important;
        background: rgba(170, 50, 255, 0.15);
        border: 1px solid rgba(200, 100, 255, 0.5);
        font-weight: 800;
        letter-spacing: 0.5px;
        position: relative;
        overflow: visible;
}

#leftmenu .tab_content.mop a.pve_mop_btn::before {
        background: #bb44ff;
}

#leftmenu .tab_content.mop a.pve_mop_btn:hover {
        background: rgba(170, 50, 255, 0.32);
        color: #ffffff !important;
        border-color: #cc66ff;
        box-shadow: 0 3px 10px rgba(170, 50, 255, 0.65);
}

#leftmenu .pve_countdown_badge {
        display: inline-block;
        margin-left: 4px;
        padding: 1px 4px;
        border-radius: 6px;
        font-family: 'Courier New', monospace;
        font-size: 7px;
        font-weight: 700;
        letter-spacing: 0;
        vertical-align: middle;
        line-height: 1.2;
        transition: all 0.3s ease;
}

#leftmenu .pve_countdown_badge.state-far {
        background: rgba(0, 200, 100, 0.18);
        color: #88ffbb;
        border: 1px solid rgba(0, 255, 130, 0.4);
}

#leftmenu .pve_countdown_badge.state-soon {
        background: rgba(255, 200, 0, 0.20);
        color: #ffee88;
        border: 1px solid rgba(255, 220, 50, 0.55);
        animation: astroio_pve_pulse 1.5s infinite;
}

#leftmenu .pve_countdown_badge.state-active {
        background: rgba(255, 50, 50, 0.25);
        color: #ffbbbb;
        border: 1px solid rgba(255, 80, 80, 0.65);
        font-weight: 900;
        animation: astroio_pve_pulse 0.9s infinite;
}

#leftmenu .pve_countdown_badge.state-off {
        background: rgba(120, 120, 120, 0.15);
        color: #99aabb;
        border: 1px solid rgba(120, 120, 120, 0.35);
}

#leftmenu .pve_countdown_badge.state-boss {
        background: rgba(200, 50, 255, 0.28);
        color: #ffbbff;
        border: 1px solid rgba(255, 100, 255, 0.7);
        font-weight: 900;
        animation: astroio_pve_pulse 1.0s infinite;
}

#leftmenu .pve_countdown_badge.state-boss-soon {
        background: rgba(255, 150, 255, 0.22);
        color: #ffccff;
        border: 1px solid rgba(255, 150, 255, 0.6);
        animation: astroio_pve_pulse 1.2s infinite;
}

#leftmenu .pve_countdown_badge.state-boss-running {
        background: rgba(200, 50, 255, 0.35);
        color: #ffddff;
        border: 1px solid rgba(255, 100, 255, 0.85);
        font-weight: 900;
        animation: astroio_pve_pulse 0.8s infinite;
}

@keyframes astroio_pve_pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%      { opacity: 0.65; transform: scale(1.06); }
}

#leftmenu .tab_content.mop a.pvp_mop_btn {
        color: #ff8888 !important;
        background: rgba(255, 50, 50, 0.15);
        border: 1px solid rgba(255, 80, 80, 0.5);
        font-weight: 800;
        letter-spacing: 0.5px;
        position: relative;
        overflow: visible;
}

#leftmenu .tab_content.mop a.pvp_mop_btn::before {
        background: #ff4444;
}

#leftmenu .tab_content.mop a.pvp_mop_btn:hover {
        background: rgba(255, 50, 50, 0.32);
        color: #ffffff !important;
        border-color: #ff6666;
        box-shadow: 0 3px 10px rgba(255, 50, 50, 0.7);
}

#leftmenu .pvp_countdown_badge {
        display: inline-block;
        margin-left: 4px;
        padding: 1px 4px;
        border-radius: 6px;
        font-family: 'Courier New', monospace;
        font-size: 7px;
        font-weight: 700;
        letter-spacing: 0;
        vertical-align: middle;
        line-height: 1.2;
        transition: all 0.3s ease;
}

#leftmenu .pvp_countdown_badge.state-far {
        background: rgba(0, 200, 100, 0.18);
        color: #88ffbb;
        border: 1px solid rgba(0, 255, 130, 0.4);
}

#leftmenu .pvp_countdown_badge.state-soon {
        background: rgba(255, 200, 0, 0.20);
        color: #ffee88;
        border: 1px solid rgba(255, 220, 50, 0.55);
        animation: astroio_pvp_pulse 1.5s infinite;
}

#leftmenu .pvp_countdown_badge.state-active {
        background: rgba(255, 50, 50, 0.25);
        color: #ffbbbb;
        border: 1px solid rgba(255, 80, 80, 0.65);
        font-weight: 900;
        animation: astroio_pvp_pulse 0.9s infinite;
}

#leftmenu .pvp_countdown_badge.state-off {
        background: rgba(120, 120, 120, 0.15);
        color: #99aabb;
        border: 1px solid rgba(120, 120, 120, 0.35);
}

@keyframes astroio_pvp_pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%      { opacity: 0.65; transform: scale(1.06); }
}

#leftmenu .tab_content.mop a.war_mop_btn {
        color: #ff8888 !important;
        background: rgba(200, 0, 0, 0.15);
        border: 1px solid rgba(255, 68, 68, 0.5);
        font-weight: 800;
        letter-spacing: 0.5px;
}

#leftmenu .tab_content.mop a.war_mop_btn::before {
        background: #ff4444;
}

#leftmenu .tab_content.mop a.war_mop_btn:hover {
        background: rgba(220, 0, 0, 0.32);
        color: #ffcccc !important;
        border-color: #ff4444;
        box-shadow: 0 3px 10px rgba(255, 68, 68, 0.6);
}

#leftmenu .tab_content.mop a.minijuegotopo_mop_btn {
        color: #dde5ee !important;
        background: linear-gradient(135deg, rgba(180, 190, 205, 0.15), rgba(140, 150, 165, 0.15));
        border: 1px solid rgba(200, 210, 225, 0.55);
        font-weight: 800;
        letter-spacing: 0.5px;
        text-shadow: 0 0 6px rgba(200, 215, 235, 0.4);
}

#leftmenu .tab_content.mop a.minijuegotopo_mop_btn::before {
        background: linear-gradient(180deg, #e8eef6, #a8b5c5);
}

/* ============================================================
   ASTROIO — Minijuego Navidad (nuevo botón MOP)
   ============================================================ */
#leftmenu .tab_content.mop a.minijuegonavidad_mop_btn {
        color: #ffdd88 !important;
        background: linear-gradient(135deg, rgba(200, 30, 30, 0.2), rgba(150, 20, 20, 0.2));
        border: 1px solid rgba(255, 200, 50, 0.55);
        font-weight: 800;
        letter-spacing: 0.5px;
        text-shadow: 0 0 6px rgba(255, 200, 50, 0.4);
}

#leftmenu .tab_content.mop a.minijuegonavidad_mop_btn::before {
        background: linear-gradient(180deg, #ffdd88, #cc2222);
}

#leftmenu .tab_content.mop a.minijuegonavidad_mop_btn:hover {
        background: linear-gradient(135deg, rgba(255, 200, 50, 0.35), rgba(200, 30, 30, 0.35));
        color: #fff5cc !important;
        border-color: #ffcc00;
        box-shadow: 0 3px 12px rgba(255, 200, 50, 0.7);
        text-shadow: 0 0 10px rgba(255, 220, 100, 0.9);
}
/* ============================================================ */

#leftmenu .menu_content_full {
        padding: 6px;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        background: rgba(0, 0, 0, 0.15);
        
        /* Convertimos el contenedor en una cuadrícula de 2 columnas (1x2) */
        display: grid !important;
        grid-template-columns: 1fr 1fr !important;
        gap: 6px !important; 
        width: 100% !important;
        box-sizing: border-box !important;
}

#leftmenu .menu_content_full a {
        /* Centrado y estirado */
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        width: 100% !important;
        box-sizing: border-box !important;
        
        padding: 6px 4px !important;
        color: #66ff99 !important;
        text-decoration: none;
        border-radius: 6px;
        font-weight: 600;
        font-size: 9px !important;
        line-height: 1.2 !important;
        background: rgba(0, 255, 100, 0.10);
        border: 1px solid rgba(0, 255, 100, 0.25);
        transition: all 0.25s ease;
        letter-spacing: 0.4px;
        backdrop-filter: blur(4px);
        -webkit-backdrop-filter: blur(4px);
        
        /* Quitamos los márgenes que rompen la cuadrícula */
        margin-bottom: 0 !important; 
}

/* Hacemos que el botón de Administración ocupe las 2 columnas si está solo */
#leftmenu .menu_content_full a[href*="admin.php"] {
        grid-column: 1 / -1 !important;
}

#leftmenu .menu_content_full a {
        display: block;
        padding: 3px 5px;
        color: #66ff99 !important;
        text-decoration: none;
        border-radius: 4px;
        font-weight: 600;
        font-size: 8px;
        text-align: center;
        background: rgba(0, 255, 100, 0.10);
        border: 1px solid rgba(0, 255, 100, 0.25);
        transition: all 0.25s ease;
        letter-spacing: 0.4px;
        backdrop-filter: blur(4px);
        -webkit-backdrop-filter: blur(4px);
}

#leftmenu .menu_content_full a:hover {
        background: rgba(0, 255, 100, 0.25);
        box-shadow: 0 0 12px rgba(0, 255, 100, 0.45);
        border-color: rgba(0, 255, 100, 0.6);
}

#leftmenu .menu_content_full a.vip_btn {
        color: #ff99bb !important;
        background: rgba(255, 68, 136, 0.12);
        border: 1px solid rgba(255, 68, 136, 0.4);
        margin-bottom: 3px;
        font-weight: 800;
        letter-spacing: 0.5px;
}
#leftmenu .menu_content_full a.vip_btn:hover {
        color: #ffffff !important;
        background: linear-gradient(135deg, rgba(255, 68, 136, 0.9), rgba(255, 136, 170, 0.9));
        box-shadow: 0 0 14px rgba(255, 68, 136, 0.7);
        border-color: #ff88aa;
        transform: translateY(-1px);
}

#leftmenu .menu_content_full a.shop_btn {
        color: #ffdd88 !important;
        background: linear-gradient(135deg, rgba(0, 170, 255, 0.12), rgba(255, 200, 0, 0.12));
        border: 1px solid rgba(255, 200, 0, 0.5);
        margin-bottom: 3px;
        font-weight: 800;
        letter-spacing: 0.5px;
        position: relative;
}
#leftmenu .menu_content_full a.shop_btn:hover {
        color: #1a1000 !important;
        background: linear-gradient(135deg, rgba(0, 204, 255, 0.95), rgba(255, 204, 0, 0.95));
        box-shadow: 0 0 16px rgba(255, 200, 0, 0.8);
        border-color: #ffdd88;
        transform: translateY(-1px);
}

#leftmenu .menu_content_full a.market_btn {
        color: #ffdd88 !important;
        background: rgba(255, 170, 51, 0.12);
        border: 1px solid rgba(255, 170, 51, 0.4);
        margin-bottom: 3px;
        font-weight: 800;
        letter-spacing: 0.5px;
}
#leftmenu .menu_content_full a.market_btn:hover {
        color: #1a1000 !important;
        background: linear-gradient(135deg, rgba(255, 170, 51, 0.95), rgba(255, 204, 102, 0.95));
        box-shadow: 0 0 14px rgba(255, 170, 51, 0.7);
        border-color: #ffcc66;
        transform: translateY(-1px);
}

/* v3.9 — Admin Wallet con el MISMO estilo de item de menú (Edificios):
   fino, transparente, una fila; conserva su icono de alerta naranja. */
#leftmenu .menu_content_full a.adminwallet_btn,
#leftmenu .menu_bottom a.adminwallet_btn {
        color: #a8b3cf !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        margin-bottom: 2px !important;
        font-weight: 600 !important;
        letter-spacing: .2px !important;
        padding: 6px 10px !important;
        border-radius: 8px !important;
        position: relative;
}
#leftmenu .menu_content_full a.adminwallet_btn:hover,
#leftmenu .menu_bottom a.adminwallet_btn:hover {
        color: #e6f0ff !important;
        background: rgba(56, 132, 255, .10) !important;
        box-shadow: inset 3px 0 0 rgba(0, 240, 255, .55) !important;
        border-color: transparent !important;
        transform: none !important;
}

#leftmenu .menu_content_full a.adminwallet_btn .adminwallet_badge_icon,
#leftmenu .menu_bottom a.adminwallet_btn .adminwallet_badge_icon {
        display: none;
        margin-left: 4px;
        color: #ffaa33;
        font-weight: bold;
        animation: astroio_pulse_warn 2s infinite;
}
#leftmenu .menu_content_full a.adminwallet_btn.sin_datos .adminwallet_badge_icon,
#leftmenu .menu_bottom a.adminwallet_btn.sin_datos .adminwallet_badge_icon {
        display: inline;
}
@keyframes astroio_pulse_warn {
        0%, 100% { opacity: 1; }
        50%      { opacity: 0.35; }
}

#leftmenu .menu_content_full a.referral_btn,
#leftmenu .menu_bottom a.referral_btn {
        color: #cc88ff !important;
        background: rgba(150, 0, 255, 0.12);
        border: 1px solid rgba(180, 100, 255, 0.45);
        margin-bottom: 3px;
        font-weight: 800;
        letter-spacing: 0.5px;
}
#leftmenu .menu_content_full a.referral_btn:hover,
#leftmenu .menu_bottom a.referral_btn:hover {
        color: #ffffff !important;
        background: linear-gradient(135deg, rgba(119, 0, 204, 0.95), rgba(170, 68, 255, 0.95));
        box-shadow: 0 0 14px rgba(170, 68, 255, 0.8);
        border-color: #cc88ff;
        transform: translateY(-1px);
}

#leftmenu .menu_content_full a.battlepass_btn,
#leftmenu .msec_body a.battlepass_btn {
        color: #ffaa88 !important;
        background: rgba(255, 68, 34, 0.12);
        border: 1px solid rgba(255, 100, 50, 0.45);
        margin-bottom: 3px;
        font-weight: 800;
        letter-spacing: 0.5px;
        position: relative;
}
#leftmenu .menu_content_full a.battlepass_btn:hover,
#leftmenu .msec_body a.battlepass_btn:hover {
        color: #ffffff !important;
        background: linear-gradient(135deg, rgba(204, 34, 0, 0.95), rgba(255, 102, 51, 0.95));
        box-shadow: 0 0 14px rgba(255, 100, 50, 0.8);
        border-color: #ff8844;
        transform: translateY(-1px);
}
/* v7.2: el after del Pase de Batalla se eliminó (era un emoji); el botón
   ahora lleva su icono SVG dibujado por código como el resto del menú */

#leftmenu .tab_content.mop a.bugreport_mop_btn {
        color: #ffbb66 !important;
        background: rgba(255, 150, 0, 0.12);
        border: 1px solid rgba(255, 150, 0, 0.45);
        font-weight: 800;
        letter-spacing: 0.5px;
}

#leftmenu .tab_content.mop a.bugreport_mop_btn::before {
        background: #ffaa33;
}

#leftmenu .tab_content.mop a.bugreport_mop_btn:hover {
        background: rgba(255, 150, 0, 0.28);
        color: #ffdd99 !important;
        border-color: #ffaa33;
        box-shadow: 0 3px 10px rgba(255, 170, 51, 0.6);
}

#leftmenu .ally_section {
        border-top: 1px solid rgba(0, 200, 255, 0.15);
        padding: 5px 4px;
        background: rgba(0, 0, 0, 0.25);
}

#leftmenu .ally_title {
        background: linear-gradient(135deg, rgba(0, 68, 136, 0.9), rgba(0, 119, 204, 0.9));
        color: #fff;
        padding: 4px 6px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 9px;
        text-align: center;
        margin-bottom: 3px;
        border-left: 3px solid #00e0ff;
        letter-spacing: 0.4px;
}

#leftmenu .ally_member {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 3px 4px;
        margin: 1px 0;
        border-radius: 4px;
        font-size: 8px;
        transition: all 0.2s ease;
        cursor: pointer;
}

#leftmenu .ally_member.online {
        background: rgba(0, 255, 100, 0.10);
        border-left: 3px solid #00ff88;
}

#leftmenu .ally_member.offline {
        background: rgba(100, 100, 100, 0.10);
        border-left: 3px solid #556677;
}

#leftmenu .ally_member:hover {
        transform: translateX(3px);
}

#leftmenu .ally_member .name {
        color: #c8d6e5;
        font-weight: 500;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        max-width: 100px;
}

#leftmenu .ally_member.online .name {
        color: #ffffff;
        font-weight: 600;
}

#leftmenu .ally_member.offline .name {
        color: #8899aa;
}

#leftmenu .ally_member .status_dot {
        font-size: 7px;
        margin-right: 3px;
}

#leftmenu .ally_member .time {
        font-size: 7px;
        font-family: 'Courier New', monospace;
        color: #66ff99;
}

#leftmenu .ally_member .time.offline_time {
        color: #8899aa;
        font-style: italic;
}

.content_page #contentPlanet {
        height: 250px !important;
        min-height: 250px !important;
        max-height: 250px !important;
        overflow: hidden !important;
}

.content_page #contentPlanet #listDetailPlanet {
        position: absolute !important;
        right: 20px !important;
        top: 60px !important;
}

/* ============================================================
   ASTROIO — En móvil: ocultar alertas y panel de usuario
   dentro del #leftmenu (ya están en el topnav móvil)
   ============================================================ */
@media (max-width: 768px) {
    #leftmenu .menu_header,
    #leftmenu .alerts_row {
        display: none !important;
    }
}

</style>

<div id="leftmenu">
	{* v4.7: área con scroll PROPIO — así el menú siempre se puede
	   correr aunque haya muchos botones abiertos *}
	<div class="menu_scroll">

	<div class="menu_header">
		{* ════════════════════════════════════════════════════════════
		   ASTROIO v4.8 — estilo a.png (XNOVA): arriba el LOGO del juego
		   (icono + nombre) y debajo la TARJETA DE PLANETA clásica con
		   imagen, nombre y coordenadas; al presionar despliega la lista
		   de planetas del jugador. Bloque Apodo/24h/Hora/Copyright
		   eliminado.
		   ════════════════════════════════════════════════════════════ *}
		<div class="game_logo">
			<span class="logo_emblem">X</span>
			<span class="logo_text">
				{* v4.8: nombre visible como en el banner del juego (la config
				   global trae el "2Moons" de fábrica) *}
				<b>XNOVA AstroIO</b>
				<small>ECOSYSTEM</small>
			</span>
		</div>

				{* ══ ASTROIO v7.7 (petición del propietario): la tarjeta de planeta
		   SALIÓ del panel izquierdo — el sector de planetas es ahora la
		   cápsula "Nombre [g:s:p]" arriba a la IZQUIERDA de la barra superior
		   (ver main.navigation_header.tpl), con planetas DIBUJADOS por código
		   (bolas SVG) en vez de fotos. ══ *}
	</div>

	{* ══ ASTROIO v7.5 (petición del propietario): la pill "Online" y el botón
	   "Reportar Bug" SALen del panel izquierdo y viven ahora en la parte izquierda
	   de la barra superior (ver main.navigation_header.tpl). El logo, la tarjeta
	   de planeta, el acordeón v7.4 y la barra inferior no cambian. ═ *}


	{* ══════════════════════════════════════════════════════════════
	   ASTROIO v7.4 (petición del propietario): el ACORDEÓN vuelve al
	   panel izquierdo con esta organización:
	   • NUEVO submenú "Misión" con Tareas + Eventos.
	   • "MOP y eventos" sin Eventos, Tareas ni Reportes de batalla
	     (Guerra WAR; los informes de combate llegan por Mensajes).
	   • "Mercado" insertado DEBAJO de "Oficiales" (salía de la barra
	     inferior). Iconos SVG por código — CERO emojis.
	   ════════════════════════════════════════════════════════════ *}
		{* 1) Centro de Mando — acceso directo a la vista principal del juego *}
		<a class="msec_direct" href="game.php?page=overview" data-navpage="overview"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="1.5"/><line x1="9" y1="20" x2="15" y2="20"/><line x1="12" y1="16" x2="12" y2="20"/></svg> Centro de Mando</a>
		{* 2) Mi planeta — al abrirlo muestra Edificios y Producción *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><line x1="3" y1="12" x2="21" y2="12"/><path d="M12 3a14 14 0 0 1 3.5 9A14 14 0 0 1 12 21a14 14 0 0 1-3.5-9A14 14 0 0 1 12 3z"/></svg> Mi planeta<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_BUILDING)}<a href="game.php?page=buildings" data-navpage="buildings"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="1"/><line x1="9" y1="8" x2="10" y2="8"/><line x1="14" y1="8" x2="15" y2="8"/><line x1="9" y1="13" x2="10" y2="13"/><line x1="14" y1="13" x2="15" y2="13"/><path d="M9 21v-4h6v4"/></svg> {$LNG.lm_buildings}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_RESSOURCE_LIST)}<a href="game.php?page=resources" data-navpage="resources"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="20" x2="20" y2="20"/><rect x="6" y="12" width="3.5" height="8"/><rect x="10.5" y="8" width="3.5" height="12"/><rect x="15" y="4" width="3.5" height="16"/></svg> Producción y almacenes</a>{/if}
			</div>
		</div>

		{* 3) Tecnología — al abrirlo muestra Investigación y Árbol tecnológico *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2v6L4.5 18a3 3 0 0 0 2.7 4.5h9.6a3 3 0 0 0 2.7-4.5L14 8V2"/><line x1="8.5" y1="2" x2="15.5" y2="2"/><line x1="7" y1="14" x2="17" y2="14"/></svg> Tecnolog&iacute;a<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_RESEARCH)}<a href="game.php?page=research" data-navpage="research"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2v6L4.5 18a3 3 0 0 0 2.7 4.5h9.6a3 3 0 0 0 2.7-4.5L14 8V2"/><line x1="8.5" y1="2" x2="15.5" y2="2"/><line x1="7" y1="14" x2="17" y2="14"/></svg> {$LNG.lm_research}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_TECHTREE)}<a href="game.php?page=techtree" data-navpage="techtree"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M18 8.5a8.5 8.5 0 0 1-8 8.4"/></svg> Árbol tecnológico</a>{/if}
			</div>
		</div>

		{* 4) Flotas y defensa — al abrirlo muestra Hangar, Defensas,
		      Base de flotas y Simulador de batalla *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.5c4 2 6 6 6 10.5l-3 2h-6l-3-2c0-4.5 2-8.5 6-10.5z"/><circle cx="12" cy="9.5" r="1.8"/><path d="M8.5 15.5L7 21l3.2-1.8M15.5 15.5L17 21l-3.2-1.8"/></svg> Flotas y defensa<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_SHIPYARD_FLEET)}<a href="game.php?page=shipyard&amp;mode=fleet" data-navpage="shipyard" data-navmode="fleet"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg> {$LNG.lm_shipshard}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_SHIPYARD_DEFENSIVE)}<a href="game.php?page=shipyard&amp;mode=defense" data-navpage="shipyard" data-navmode="defense"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg> {$LNG.lm_defenses}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_FLEET_TABLE)}<a href="game.php?page=fleetTable" data-navpage="fleetTable"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="2.5"/><line x1="12" y1="22" x2="12" y2="7.5"/><path d="M5.5 12H2.5a9.5 9.5 0 0 0 19 0h-3"/></svg> {$LNG.lm_fleet}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_SIMULATOR)}<a href="game.php?page=battleSimulator" data-navpage="battleSimulator"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="2"/></svg> Simulador de batalla</a>{/if}
			</div>
		</div>

		{* 5) Galaxia — grupo plegable con Mapa, PvE y PvP (v7.0: antes era enlace
		   directo y el PvE/PvP vivía dentro de 'MOP y eventos') *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="10" ry="4.5" transform="rotate(-25 12 12)"/><circle cx="19.5" cy="7.5" r="1"/><circle cx="4.5" cy="16.5" r="1"/></svg> Galaxia<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_GALAXY)}<a href="game.php?page=galaxy" data-navpage="galaxy"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><line x1="9" y1="4" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="20"/></svg> Mapa</a>{/if}

				{if isModuleAvailable($smarty.const.MODULE_PVE)}
					{assign var="pveCrisisTime"    value=0}
					{assign var="pveCrisisActive"  value=0}
					{assign var="pveEmpireTime"    value=0}
					{assign var="pveEmpireActive"  value=0}
					{assign var="pveBossTime"      value=0}
					{assign var="pveBossEndTime"   value=0}
					{assign var="pveBossActive"    value=0}
					{assign var="pveBossStatus"    value='idle'}
					{assign var="pveAnyActive"     value=0}
					{if isset($pve) && is_array($pve)}
						{if isset($pve.crisis_next_time)}{assign var="pveCrisisTime"    value=$pve.crisis_next_time}{/if}
						{if isset($pve.crisis_active)}{assign var="pveCrisisActive"  value=$pve.crisis_active}{/if}
						{if isset($pve.empire_next_time)}{assign var="pveEmpireTime"    value=$pve.empire_next_time}{/if}
						{if isset($pve.empire_active)}{assign var="pveEmpireActive"  value=$pve.empire_active}{/if}
						{if isset($pve.boss_next_time)}{assign var="pveBossTime"      value=$pve.boss_next_time}{/if}
						{if isset($pve.boss_end_time)}{assign var="pveBossEndTime"   value=$pve.boss_end_time}{/if}
						{if isset($pve.boss_active)}{assign var="pveBossActive"    value=$pve.boss_active}{/if}
						{if isset($pve.boss_status)}{assign var="pveBossStatus"    value=$pve.boss_status}{/if}
						{if isset($pve.any_active)}{assign var="pveAnyActive"     value=$pve.any_active}{/if}
					{/if}
					<a href="game.php?page=pve"
					   class="pve_mop_btn"
					   id="pve_mop_link"
					   data-crisis-time="{$pveCrisisTime}"
					   data-crisis-active="{$pveCrisisActive}"
					   data-empire-time="{$pveEmpireTime}"
					   data-empire-active="{$pveEmpireActive}"
					   data-boss-time="{$pveBossTime}"
					   data-boss-end-time="{$pveBossEndTime}"
					   data-boss-active="{$pveBossActive}"
					   data-boss-status="{$pveBossStatus}"
					   data-any-active="{$pveAnyActive}">
						<svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="4" x2="20" y2="20"/><line x1="20" y1="4" x2="4" y2="20"/><path d="M8 3H3v5"/><path d="M16 21h5v-5"/><path d="M16 3h5v5"/><path d="M8 21H3v-5"/></svg> Eventos PvE
						<span class="pve_countdown_badge state-off" id="pve_mop_badge">--</span>
					</a>
				{/if}

				{if isModuleAvailable($smarty.const.MODULE_PVP)}
					{assign var="pvpArenaActive"      value=0}
					{assign var="pvpArenaWaiting"     value=0}
					{assign var="pvpTournamentActive" value=0}
					{assign var="pvpTournamentStatus" value=''}
					{assign var="pvpTournamentTime"   value=0}
					{if isset($pvp) && is_array($pvp)}
						{if isset($pvp.arenas_active)}{assign var="pvpArenaActive"  value=$pvp.arenas_active}{/if}
						{if isset($pvp.arenas_waiting)}{assign var="pvpArenaWaiting" value=$pvp.arenas_waiting}{/if}
						{if isset($pvp.tournament_active)}{assign var="pvpTournamentActive" value=$pvp.tournament_active}{/if}
						{if isset($pvp.tournament_status)}{assign var="pvpTournamentStatus" value=$pvp.tournament_status}{/if}
						{if isset($pvp.tournament_time)}{assign var="pvpTournamentTime"   value=$pvp.tournament_time}{/if}
					{/if}
					<a href="game.php?page=pvp"
					   class="pvp_mop_btn"
					   id="pvp_mop_link"
					   data-arena-active="{$pvpArenaActive}"
					   data-arena-waiting="{$pvpArenaWaiting}"
					   data-tournament-active="{$pvpTournamentActive}"
					   data-tournament-status="{$pvpTournamentStatus}"
					   data-tournament-time="{$pvpTournamentTime}">
						<svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="4" x2="20" y2="20"/><line x1="20" y1="4" x2="4" y2="20"/><path d="M8 3H3v5"/><path d="M16 21h5v-5"/><path d="M16 3h5v5"/><path d="M8 21H3v-5"/></svg> PvP
						<span class="pvp_countdown_badge state-off" id="pvp_mop_badge">--</span>
					</a>
				{/if}

				{* v3.5 (petición del propietario): botón de GUERRAS DE CLANES (módulo WAR) *}
				{if isModuleAvailable($smarty.const.MODULE_WAR)}<a href="game.php?page=war" data-navpage="war"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4l6 6M21 4l-6 6"/><path d="M3 4l2-1 5 7-2 2L3 6z"/><path d="M21 4l-2-1-5 7 2 2 5-6z"/><path d="M5 20l7-7M19 20l-7-7"/><circle cx="12" cy="15" r="2"/></svg> Guerras de clanes</a>{/if}
			</div>
		</div>

		{* 6) Alianza — acceso directo *}
				{* 6) Alianza — grupo plegable (v7.2, indicación del propietario): el botón
		   vivía suelto y TODO debe ir dentro de un submenú; el submenú se llama
		   "Alianza", igual que el botón que guarda dentro *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="3.5"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M15 3.13a4 4 0 0 1 0 7.75"/></svg> Alianza<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_ALLIANCE)}<a href="game.php?page=alliance" data-navpage="alliance"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="3.5"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M15 3.13a4 4 0 0 1 0 7.75"/></svg> {$LNG.lm_alliance}</a>{/if}
			</div>
		</div>

				{* 7) Oficiales — v7.2: ya NO es acceso directo; el botón vive DENTRO del
		   submenú "Oficiales" junto a Raza y Facción (indicación del propietario) *}

		{* 7) Comercio (cerrado por defecto) — los comerciantes de siempre *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg> Comercio<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_FLEET_TRADER)}<a href="game.php?page=fleetDealer"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg> {$LNG.lm_fleettrader}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_RESOURCE_TRADER)}<a href="game.php?page=resourceTrader"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg> Comerciante</a>{/if}
			</div>
		</div>

		{* 8) Competencia — rankings (v7.0: sustituye al grupo 'Soporte y reglas') *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12v6a6 6 0 0 1-12 0V3z"/><path d="M6 5H3.5v1A3.5 3.5 0 0 0 7 9.5M18 5h2.5v1A3.5 3.5 0 0 1 17 9.5"/><line x1="12" y1="15" x2="12" y2="19"/><line x1="8" y1="21" x2="16" y2="21"/></svg> Competencia<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_STATISTICS)}<a href="game.php?page=statistics" data-navpage="statistics"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/></svg> Puntuación</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_BATTLEHALL)}<a href="game.php?page=battleHall" data-navpage="battleHall"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="21" x2="21" y2="21"/><rect x="4" y="13" width="4.5" height="8"/><rect x="9.75" y="8" width="4.5" height="13"/><rect x="15.5" y="10.5" width="4.5" height="10.5"/></svg> Salón de la Fama</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_RECORDS)}<a href="game.php?page=records" data-navpage="records"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 18h16"/><path d="M5 18L3.5 8l4.5 3L12 5l4 6 4.5-3L19 18"/></svg> Récords</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_BATTLEHALL)}<a href="game.php?page=battleHall&amp;order=units&amp;sort=DESC"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="4" x2="20" y2="20"/><line x1="20" y1="4" x2="4" y2="20"/><path d="M8 3H3v5"/><path d="M16 21h5v-5"/><path d="M16 3h5v5"/><path d="M8 21H3v-5"/></svg> Top de Batalla</a>{/if}
			</div>
		</div>

		{* ════════════════════════════════════════════════════════════
		   ASTROIO v4.7 — contenido MOP integrado como secciones
		   (las pestañas se eliminaron; IDs y clases intactos para el JS
		   de contadores PvE/PvP/Tareas y los colores especiales).
		   ════════════════════════════════════════════════════════════ *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="5.5"/><path d="M15 12.7L16.5 22 12 19l-4.5 3L9 12.7"/></svg> Oficiales<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_OFFICIER) && isModuleAvailable($smarty.const.MODULE_DMEXTRAS)}<a href="game.php?page=officier" data-navpage="officier"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="5.5"/><path d="M15 12.7L16.5 22 12 19l-4.5 3L9 12.7"/></svg> {$LNG.lm_officiers}</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_RACES)}<a href="game.php?page=race"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 3c0 5.5 14 7.5 14 18M19 3c0 5.5-14 7.5-14 18"/><line x1="8.3" y1="6.3" x2="15.7" y2="6.3"/><line x1="7.5" y1="12" x2="16.5" y2="12"/><line x1="9" y1="17.7" x2="15" y2="17.7"/></svg> Raza</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_FACTIONS)}<a href="game.php?page=faction"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V4s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg> Facción</a>{/if}
			</div>
		</div>
		{* v7.4 — el submenú MERCADO se traslada aquí, DEBAJO de 'Oficiales' (antes vivía en la barra inferior). Botones intactos. *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.6"/><circle cx="17" cy="20" r="1.6"/><path d="M3 3h2.5l2.6 12.5h9.9L21 7H6"/></svg> Mercado<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			{* v3.4: sin menu_content_full ni clases de botón — mismo estilo limpio que Oficiales (petición del propietario) *}
				<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_MARKET)}<a href="game.php?page=market"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.6"/><circle cx="17" cy="20" r="1.6"/><path d="M3 3h2.5l2.6 12.5h9.9L21 7H6"/></svg> Mercado</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_SHOP)}<a href="game.php?page=shop"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 7h12l1.5 13.5a1.5 1.5 0 0 1-1.5 1.5H6a1.5 1.5 0 0 1-1.5-1.5z"/><path d="M9 10V6a3 3 0 0 1 6 0v4"/></svg> Tienda NTX-20</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_WALLET)}<a href="game.php?page=wallet" data-navpage="wallet"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9.5L12 3l9 6.5"/><line x1="4.5" y1="10" x2="4.5" y2="19"/><line x1="9.5" y1="10" x2="9.5" y2="19"/><line x1="14.5" y1="10" x2="14.5" y2="19"/><line x1="19.5" y1="10" x2="19.5" y2="19"/><line x1="3" y1="21" x2="21" y2="21"/></svg> Banco</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_VIP)}<a href="game.php?page=vip"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l2.7 5.8 6.3.8-4.6 4.3 1.2 6.1L12 17.2 6.4 20l1.2-6.1L3 9.6l6.3-.8z"/></svg> VIP Prime</a>{/if}
			</div>
		</div>
		{* v7.4 — NUEVO submenú MISIÓN: reúne Tareas y Eventos (salen de 'MOP y eventos' por petición del propietario). *}
		<div class="msec">
			<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4"/><line x1="12" y1="1.5" x2="12" y2="4.5"/><line x1="12" y1="19.5" x2="12" y2="22.5"/><line x1="1.5" y1="12" x2="4.5" y2="12"/><line x1="19.5" y1="12" x2="22.5" y2="12"/></svg> Misión<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
			<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_TASKS)}<a href="game.php?page=tasks" class="tasks_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg> Tareas</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_EVENTS)}<a href="game.php?page=events"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2.5 15 8.3 21.5 9.3 16.7 13.7 18 20.5 12 17.3 6 20.5 7.3 13.7 2.5 9.3 9 8.3 12 2.5"/></svg> Eventos</a>{/if}
			</div>
		</div>
				<div class="msec">
						<button class="msec_head" type="button" onclick="astroio_toggleMsec(this)"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="17" rx="2"/><line x1="16" y1="2.5" x2="16" y2="6.5"/><line x1="8" y1="2.5" x2="8" y2="6.5"/><line x1="3" y1="10.5" x2="21" y2="10.5"/></svg> MOP<span class="msec_arrow"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m7 7 5 9 5-9z"/></svg></span></button>
						<div class="msec_body">
				{if isModuleAvailable($smarty.const.MODULE_BATTLEPASS)}<a href="game.php?page=battlepass" class="battlepass_btn" data-navpage="battlepass"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M12 8l1.2 2.4 2.6.4-1.9 1.8.4 2.6L12 14l-2.3 1.2.4-2.6L8.2 10.8l2.6-.4z"/></svg> Pase de Batalla</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_TOURNEY)}<a href="game.php?page=tourney" class="tourney_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12v6a6 6 0 0 1-12 0V3z"/><path d="M6 5H3.5v1A3.5 3.5 0 0 0 7 9.5M18 5h2.5v1A3.5 3.5 0 0 1 17 9.5"/><line x1="12" y1="15" x2="12" y2="19"/><line x1="8" y1="21" x2="16" y2="21"/></svg> Mini Torneos</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_CUEVA)}<a href="game.php?page=cueva" class="cueva_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="10" r="7"/><circle cx="9.5" cy="9.5" r="1.1"/><circle cx="14.5" cy="9.5" r="1.1"/><line x1="12" y1="12.5" x2="12" y2="14"/><path d="M9 17.2v2.6M15 17.2v2.6M12 18v2.6"/></svg> La Cueva Pirata</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_RAFFLES)}<a href="game.php?page=raffles" class="raffle_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="9" cy="9" r="1"/><circle cx="15" cy="9" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="9" cy="15" r="1"/><circle cx="15" cy="15" r="1"/></svg> Rifas</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_LOTTERY)}<a href="game.php?page=lottery" class="lottery_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9V7a1 1 0 0 1 1-1h16a1 1 0 0 1 1 1v2a3 3 0 0 0 0 6v2a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-2a3 3 0 0 0 0-6z"/><line x1="13.5" y1="6" x2="13.5" y2="18" stroke-dasharray="2 2"/></svg> Lotería</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_MINIJUEGOTOPO)}<a href="game.php?page=minijuegotopo" class="minijuegotopo_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5.5" y1="19.5" x2="11.5" y2="13.5"/><path d="M10.5 12.5l7-7 3.5 3.5-7 7z"/><line x1="13.5" y1="4.5" x2="17" y2="8"/></svg> Golpea al Topo</a>{/if}
				{if isModuleAvailable($smarty.const.MODULE_MINIJUEGONAVIDAD)}<a href="game.php?page=minijuegonavidad" class="minijuegonavidad_mop_btn"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg> Memoria Navideña</a>{/if}
				{* v3.4: el Reportar Bug de este submenú se retiró por petición del propietario (queda solo el de la barra superior). *}
			</div>
		</div>

	</div>{* /menu_scroll — cierra el área con scroll *}

	{* v4.7: barra inferior FIJA al fondo del panel. v7.4: el grupo 'Mercado' sale de aquí y sube a quedar debajo de 'Oficiales'. *}
	<div class="menu_bottom">
	{* v7.0 — Barra inferior: el grupo 'Servicios' pasa a llamarse 'Mercado';
	   Contenedores y Referidos son botones propios entre Administración y
	   Ayuda (FAQ). El Banco viene de 'MOP y eventos' y el Pase de Batalla
	   vive ahora dentro de 'MOP y eventos'. *}
	{if $authlevel >= 2}
		<a href="game.php?page=walletadmin" class="adminwallet_btn msec_direct" id="adminwallet_btn_link"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><line x1="3" y1="12.5" x2="21" y2="12.5"/></svg> Admin Wallet<span class="adminwallet_badge_icon" id="adminwallet_badge"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4L2.5 20h19z"/><line x1="12" y1="10" x2="12" y2="14.5"/><line x1="12" y1="16.8" x2="12.01" y2="16.8"/></svg></span></a>
	{/if}
	{if $authlevel > 0}<a class="msec_direct" href="./admin.php"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> {$LNG.lm_administration}</a>{/if}
	{if isModuleAvailable($smarty.const.MODULE_CONTAINERS)}<a class="msec_direct" href="game.php?page=containers" data-navpage="containers"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.3 7 12 12 20.7 7"/><line x1="12" y1="22" x2="12" y2="12"/></svg> Contenedores</a>{/if}
	{if isModuleAvailable($smarty.const.MODULE_REFERRAL)}<a class="msec_direct referral_btn" href="game.php?page=referral" data-navpage="referral"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg> Referidos</a>{/if}
	<a class="msec_direct" href="game.php?page=questions" data-navpage="questions"><svg class="mico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg> Ayuda</a>
	</div>{* /menu_bottom *}

</div>

<script>
/* v4.7: astroio_switchTab eliminado junto con las pestañas MC1/MOP.
   El aviso de Admin sin datos bancarios se conserva. */

/* ═══════════════════════════════════════════════════════════
 * ASTROIO — Aviso visual: Admin sin datos bancarios
 * ═══════════════════════════════════════════════════════════ */
(function() {
        var badge = document.getElementById('adminwallet_badge');
        var link  = document.getElementById('adminwallet_btn_link');
        if (!badge || !link) return;

        var xhr = new XMLHttpRequest();
        xhr.open('GET', 'game.php?page=walletadmin&mode=checkBankData', true);
        xhr.onreadystatechange = function() {
                if (xhr.readyState === 4 && xhr.status === 200) {
                        try {
                                var data = JSON.parse(xhr.responseText);
                                if (data && data.has_data === false) {
                                        link.classList.add('sin_datos');
                                        badge.style.display = 'inline';
                                } else {
                                        link.classList.remove('sin_datos');
                                        badge.style.display = 'none';
                                }
                        } catch (e) {}
                }
        };
        xhr.send();
})();

/* ═══════════════════════════════════════════════════════════
 * ASTROIO v1.5 — Cuenta regresiva de Eventos PvE en el MOP
 * ═══════════════════════════════════════════════════════════ */
(function() {
        var link  = document.getElementById('pve_mop_link');
        var badge = document.getElementById('pve_mop_badge');
        if (!link || !badge) return;

        var crisisTime    = parseInt(link.getAttribute('data-crisis-time')    || '0', 10);
        var crisisActive  = parseInt(link.getAttribute('data-crisis-active')  || '0', 10);
        var empireTime    = parseInt(link.getAttribute('data-empire-time')    || '0', 10);
        var empireActive  = parseInt(link.getAttribute('data-empire-active')  || '0', 10);
        var bossTime      = parseInt(link.getAttribute('data-boss-time')      || '0', 10);
        var bossEndTime   = parseInt(link.getAttribute('data-boss-end-time')  || '0', 10);
        var bossActive    = parseInt(link.getAttribute('data-boss-active')    || '0', 10);
        var bossStatus    = (link.getAttribute('data-boss-status') || 'idle').trim();
        var anyActive     = parseInt(link.getAttribute('data-any-active')     || '0', 10);

        function formatCountdown(seconds) {
                if (seconds <= 0) return '0s';
                var d = Math.floor(seconds / 86400);
                var h = Math.floor((seconds % 86400) / 3600);
                var m = Math.floor((seconds % 3600) / 60);
                var s = seconds % 60;
                if (d > 0)  return d + 'd ' + h + 'h';
                if (h > 0)  return h + 'h ' + m + 'm';
                if (m > 0)  return m + 'm ' + s + 's';
                return s + 's';
        }

        function setBadge(text, stateClass) {
                badge.textContent = text;
                badge.className = 'pve_countdown_badge ' + stateClass;
        }

        function updatePVEBadge() {
                var now = Math.floor(Date.now() / 1000);

                if (crisisActive === 1) { setBadge('ACTIVA', 'state-active'); return; }
                if (crisisTime > now) {
                        var diff = crisisTime - now;
                        if (diff < 86400) setBadge(formatCountdown(diff), 'state-soon');
                        else setBadge(formatCountdown(diff), 'state-far');
                        return;
                }
                if (bossActive === 1) {
                        if (bossEndTime > now) {
                                var diffEnd = bossEndTime - now;
                                if (diffEnd < 86400) setBadge(formatCountdown(diffEnd), 'state-boss-running');
                                else setBadge(formatCountdown(diffEnd), 'state-boss');
                        } else setBadge('Finalizando', 'state-boss');
                        return;
                }
                if (bossStatus === 'registration') {
                        if (bossTime > now) setBadge(formatCountdown(bossTime - now), 'state-boss-soon');
                        else setBadge('Registro', 'state-boss-soon');
                        return;
                }
                if (bossStatus === 'scheduled' && bossTime > now) {
                        var diffSch = bossTime - now;
                        if (diffSch < 86400) setBadge(formatCountdown(diffSch), 'state-boss-soon');
                        else setBadge(formatCountdown(diffSch), 'state-far');
                        return;
                }
                if (empireActive === 1) { setBadge('ACTIVO', 'state-active'); return; }
                if (empireTime > now) { setBadge(formatCountdown(empireTime - now), 'state-far'); return; }
                setBadge('Sin activar', 'state-off');
        }

        setInterval(updatePVEBadge, 1000);
        updatePVEBadge();
})();

/* ═══════════════════════════════════════════════════════════
 * ASTROIO — Cuenta regresiva del Sistema PvP en el MOP
 * ═══════════════════════════════════════════════════════════ */
(function() {
        var link  = document.getElementById('pvp_mop_link');
        var badge = document.getElementById('pvp_mop_badge');
        if (!link || !badge) return;

        var arenaActive      = parseInt(link.getAttribute('data-arena-active')      || '0', 10);
        var arenaWaiting     = parseInt(link.getAttribute('data-arena-waiting')     || '0', 10);
        var tournamentActive = parseInt(link.getAttribute('data-tournament-active') || '0', 10);
        var tournamentStatus = (link.getAttribute('data-tournament-status') || '').trim();
        var tournamentTime   = parseInt(link.getAttribute('data-tournament-time')   || '0', 10);

        function formatCountdown(seconds) {
                if (seconds <= 0) return '0s';
                var d = Math.floor(seconds / 86400);
                var h = Math.floor((seconds % 86400) / 3600);
                var m = Math.floor((seconds % 3600) / 60);
                var s = seconds % 60;
                if (d > 0)  return d + 'd ' + h + 'h';
                if (h > 0)  return h + 'h ' + m + 'm';
                if (m > 0)  return m + 'm ' + s + 's';
                return s + 's';
        }

        function setBadge(text, stateClass) {
                badge.textContent = text;
                badge.className = 'pvp_countdown_badge ' + stateClass;
        }

        function updatePVPBadge() {
                var now = Math.floor(Date.now() / 1000);
                if (tournamentActive === 1 && tournamentStatus === 'running') {
                        setBadge('EN CURSO', 'state-active'); return;
                }
                if (tournamentActive === 1 && tournamentStatus === 'registration') {
                        if (tournamentTime > now) setBadge(formatCountdown(tournamentTime - now), 'state-soon');
                        else setBadge('Inscripción', 'state-soon');
                        return;
                }
                if (arenaActive > 0) { setBadge(arenaActive + ' activas', 'state-active'); return; }
                if (arenaWaiting > 0) { setBadge(arenaWaiting + ' abiertas', 'state-far'); return; }
                setBadge('Sin actividad', 'state-off');
        }

        setInterval(updatePVPBadge, 1000);
        updatePVPBadge();
})();

/* ═══════════════════════════════════════════════════════════
 * ASTROIO — RADAR GLOBAL LA CUEVA PIRATA
 * Redirige al jugador al tablero si tiene una partida activa
 * ═══════════════════════════════════════════════════════════ */
(function() {
    // Solo preguntar si NO estamos ya en la página de la partida
    if (window.location.href.indexOf('page=cuevaPartida') === -1) {
        setInterval(function() {
            $.post('game.php?page=cuevaAjax', { accion: 'check_estado_global' }, function(res) {
                if (res.status === 'jugando' && res.sala_id) {
                    // Redirigir automáticamente al tablero
                    window.location.href = 'game.php?page=cuevaPartida&sala=' + res.sala_id;
                }
            });
        }, 5000); // Consulta cada 5 segundos
    }
})();
/* ═══════════════════════════════════════════════════════════ */
</script>
{literal}
<style>
/* ═══════════════════════════════════════════════════════════════
   ASTROIO v4.3 — MENÚ "NEXUS LEGACY" (dasdasd.png)
   Plano, oscuro, filas de una columna con icono + texto, acentos
   cian sobrios. Append-only: gana por cascada, no rompe el JS.
   ═══════════════════════════════════════════════════════════════ */
#leftmenu {
	background: #0a0f1e !important;
	backdrop-filter: none !important;
	-webkit-backdrop-filter: none !important;
	border: 1px solid #1e2a44 !important;
	border-radius: 12px !important;
	margin: 8px !important;
	box-shadow: 0 10px 30px rgba(0,0,0,.45) !important;
}

/* ---- Cabecera: marca discreta, sin borde cian ---- */
#leftmenu .menu_header {
	background: #0d1426 !important;
	border-bottom: 1px solid #1e2a44 !important;
	border-radius: 12px 12px 0 0 !important;
	color: #8fa3c8 !important;
}
#leftmenu .menu_header .user_row { color: #e6f0ff !important; font-weight: 700; }
#leftmenu .menu_header .user_row span { color: #7ee9ff !important; }
#leftmenu .menu_header .stats_row .stat_item { color: #8fa3c8 !important; }
#leftmenu .menu_header .stats_row .stat_item.green { color: #34d399 !important; }
#leftmenu .menu_header .copy_row { color: #556677 !important; font-size: 10px !important; }

/* ---- Alertas ---- */
#leftmenu .alerts_row .alert_btn { background: #101a30 !important; border: 1px solid #1e2a44 !important; border-radius: 8px !important; }
#leftmenu .alerts_row .alert_btn.active { border-color: rgba(255,122,24,.6) !important; box-shadow: 0 0 10px rgba(255,122,24,.25) !important; }

/* ---- Tabs MC1 / MOP: segmentos sobrios ---- */
#leftmenu .menu_tabs { background: transparent !important; border: none !important; gap: 6px; padding: 8px 10px 2px !important; }
#leftmenu .menu_tab_btn {
	background: #101a30 !important;
	border: 1px solid #1e2a44 !important;
	color: #8fa3c8 !important;
	border-radius: 10px !important;
	box-shadow: none !important;
	text-shadow: none !important;
	font-weight: 700 !important;
}
#leftmenu .menu_tab_btn.active {
	background: #16233d !important;
	color: #7ee9ff !important;
	border-color: rgba(0,240,255,.4) !important;
}

/* ---- Listas: UNA COLUMNA, filas Nexus (icono + texto) ---- */
#leftmenu .tab_content {
	display: flex !important;
	flex-direction: column !important;
	gap: 3px !important;
	padding: 8px 10px !important;
}
#leftmenu .tab_content a {
	display: flex !important;
	align-items: center !important;
	justify-content: flex-start !important;
	text-align: left !important;
	width: 100% !important;
	gap: 9px;
	padding: 8px 12px !important;
	border-radius: 8px !important;
	border: 1px solid transparent !important;
	background: transparent !important;
	color: #a8b3cf !important;
	font-size: 12.5px !important;
	font-weight: 600 !important;
	box-shadow: none !important;
	text-shadow: none !important;
	transition: background .15s ease, color .15s ease !important;
}
#leftmenu .tab_content a:hover {
	background: rgba(56,132,255,.10) !important;
	color: #e6f0ff !important;
	border-color: #1e2a44 !important;
	box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important;
	text-shadow: none !important;
}
#leftmenu .tab_content a::before { content: none !important; }

/* Badges y contadores dentro del menú (PvE, tareas, soporte...) */
#leftmenu .tab_content a span, #leftmenu .menu_content_full a span {
	background: transparent !important;
	text-shadow: none !important;
}

/* ---- Botones inferiores (Mercado/VIP/Tienda/Pase/Referidos) ---- */
#leftmenu .menu_content_full {
	display: flex !important;
	flex-direction: column !important;
	gap: 5px !important;
	padding: 8px 10px 12px !important;
}
#leftmenu .menu_content_full a {
	display: flex !important;
	align-items: center !important;
	justify-content: flex-start !important;
	width: 100% !important;
	gap: 9px;
	padding: 9px 12px !important;
	border-radius: 8px !important;
	border: 1px solid #1e2a44 !important;
	background: #101a30 !important;
	color: #e6f0ff !important;
	font-size: 12.5px !important;
	font-weight: 700 !important;
	text-align: left !important;
	box-shadow: none !important;
	text-shadow: none !important;
}
#leftmenu .menu_content_full a:hover { border-color: rgba(0,240,255,.4) !important; background: #16233d !important; }
#leftmenu .menu_content_full a[href="./admin.php"] { color: #ffb347 !important; border-color: rgba(255,179,71,.35) !important; }
#leftmenu .menu_content_full::before {
	content: "MERCADO";
	display: block !important;
	padding: 6px 12px 2px !important;
	font-size: 10px !important;
	font-weight: 800 !important;
	letter-spacing: .14em !important;
	color: #556677 !important;
}

/* ---- Sección alianza: sobria ---- */
#leftmenu .ally_section { background: #0d1426 !important; border: 1px solid #1e2a44 !important; border-radius: 10px !important; margin: 0 10px 12px !important; }
#leftmenu .ally_section .ally_title { color: #e6f0ff !important; background: transparent !important; border-bottom: 1px solid #1e2a44 !important; }
#leftmenu .ally_section .ally_member { color: #a8b3cf !important; }
</style>

<style>
/* ═══════════════════════════════════════════════════════════════
   ASTROIO v4.5 — SHELL "NEXUS LEGACY" (referencias install/*.png)
   · El menú izquierdo arranca DESDE EL BORDE SUPERIOR y llega hasta
     el borde inferior (columna fija de 260px, como la referencia).
   · Las barras de arriba (navegación + recursos) y las alertas se
     pegan al borde IZQUIERDO del área de contenido, sin huecos.
   · La barra de SERVICIOS deja de quedar colgada abajo del todo:
     el tab MOP oculto ocupaba ~850px fantasma; con display:none la
     barra sube y se estira sola al añadir/quitar botones.
   · Las barras de aviso (globalWarning / infobox) pierden el fondo
     claro y pasan a vidrio oscuro ámbar (cero fondos blancos).
   · NO toca el sistema WAR 3D (war3d.css / war3d-bg intactos).
   Esta capa va ÚLTIMA en el <body>: gana la cascada sobre v4.3.
   ═══════════════════════════════════════════════════════════════ */

/* ---- El tab MOP oculto NO debe ocupar sitio (hueco fantasma) ---- */
#leftmenu .tab_content.hidden,
#leftmenu .hidden.tab_content { display: none !important; }

/* ---- Avisos sin fondos claros (el juego NO tiene blanco) ---- */
.globalWarning {
	background: rgba(66, 45, 8, 0.72) !important;
	border: 1px solid rgba(255, 179, 71, 0.45) !important;
	color: #ffd9a0 !important;
	border-radius: 10px !important;
	padding: 8px 14px !important;
	margin: 8px 10px !important;
	text-align: center !important;
	text-shadow: none !important;
}
.globalWarning a { color: #ffcf7d !important; text-decoration: underline; }
.infobox {
	background: rgba(10, 15, 30, 0.88) !important;
	border: 1px solid #1e2a44 !important;
	color: #a8b3cf !important;
	border-radius: 10px !important;
	padding: 8px 14px !important;
	margin: 8px 10px !important;
	text-align: center !important;
}
.infobox, .infobox td, .infobox th { background: transparent !important; border: none !important; }

/* ---- Escritorio: columna de menú fija + barras pegadas ---- */
@media (min-width: 769px) {
	#leftmenu {
		position: fixed !important;
		top: 0 !important;
		left: 0 !important;
		bottom: 0 !important;
		width: 260px !important;
		height: 100vh !important;
		margin: 0 !important;
		border-radius: 0 !important;
		border: none !important;
		border-right: 1px solid #1e2a44 !important;
		background: #0a0f1e !important;
		box-shadow: none !important;
		overflow-y: auto !important;
		overflow-x: hidden !important;
		z-index: 30 !important;
	}

	/* Barras superiores y contenido corren a la derecha del menú */
	#main_header {
		margin-left: 260px !important;
		border-radius: 0 !important;
		border-left: none !important;
	}
	#header {
		margin-left: 260px !important;
		margin-top: 0 !important;
		background: #0a0f1e !important;
		border: none !important;
		border-bottom: 1px solid #1e2a44 !important;
		border-radius: 0 !important;
		box-shadow: none !important;
	}
	#page { margin-left: 0 !important; }
	#content {
		margin-left: 260px !important;
		padding: 8px 10px 20px !important;
	}
	.infobox, .globalWarning {
		margin-left: 270px !important;
		margin-right: 10px !important;
	}

/* ---- Menú compacto: todo el menú + SERVICIOS caben en pantalla ---- */
	#leftmenu .menu_header { padding: 10px 10px 6px !important; }
	#leftmenu .alerts_row { padding: 4px 8px !important; }
	#leftmenu .menu_tabs { padding: 6px 8px 2px !important; }
	#leftmenu .tab_content { gap: 2px !important; padding: 6px 8px !important; }
	#leftmenu .tab_content a { padding: 6px 10px !important; font-size: 12px !important; }
	#leftmenu .menu_content_full { gap: 3px !important; padding: 6px 8px 10px !important; }
	#leftmenu .menu_content_full a { padding: 7px 10px !important; font-size: 12px !important; }
	#leftmenu .ally_section { margin: 0 8px 8px !important; }

	/* ═══════════════════════════════════════════════════════════════
	   ASTROIO v4.7 — PANEL estilo XNOVA (a.png): el menú se puede
	   CORRER siempre (área superior con scroll propio) y los botones
	   de abajo quedan FIJOS al fondo del panel, como JACKPOT /
	   Personalización / Ayuda en la foto. La barra inferior se estira
	   o acorta según el número de botones.
	   ═══════════════════════════════════════════════════════════════ */
	#leftmenu {
		display: flex !important;
		flex-direction: column !important;
	}
	#leftmenu .menu_scroll {
		flex: 1 1 auto !important;
		min-height: 0 !important;
		overflow-y: auto !important;
		overflow-x: hidden !important;
		padding-bottom: 6px !important;
	}
	#leftmenu .menu_scroll::-webkit-scrollbar { width: 6px; }
	#leftmenu .menu_scroll::-webkit-scrollbar-thumb { background: #1e2a44; border-radius: 3px; }
	#leftmenu .menu_bottom {
		flex: 0 0 auto !important;
		border-top: 1px solid #1e2a44 !important;
		background: #0d1426 !important;
		padding: 6px 8px 8px !important;
	}
	/* Servicios: filas compactas tipo Personalización/Ayuda de la foto */
	#leftmenu .menu_bottom .msec { margin: 0 !important; }
	#leftmenu .menu_bottom .msec_head {
		background: transparent !important;
		border: none !important;
		padding: 4px 6px !important;
		font-size: 11px !important;
		letter-spacing: .1em !important;
		text-transform: uppercase !important;
		color: #556677 !important;
	}
	#leftmenu .menu_bottom .msec_head .msec_arrow { color: #556677 !important; }
	#leftmenu .menu_bottom .msec_body.menu_content_full { gap: 2px !important; padding: 2px 2px 4px 8px !important; }
	#leftmenu .menu_bottom .msec_body.menu_content_full a {
		background: transparent !important;
		border: none !important;
		padding: 6px 8px !important;
		font-size: 12px !important;
		font-weight: 600 !important;
		color: #cfe0ff !important;
	}
	#leftmenu .menu_bottom .msec_body.menu_content_full a:hover {
		background: rgba(56,132,255,.10) !important;
		box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important;
	}
	#leftmenu .menu_bottom .msec_body.menu_content_full a.vip_btn { color: #ffd166 !important; }
	#leftmenu .menu_bottom .msec_body.menu_content_full a[href="./admin.php"] { color: #ffb347 !important; border-color: transparent !important; }

	/* ═══════════════════════════════════════════════════════════════
	   ASTROIO v4.8 / v7.7 — CABECERA del menú: logo del juego
	   (icono + nombre). La tarjeta de planeta SALIÓ del panel en
	   v7.7: el sector de planetas vive arriba a la izquierda de la
	   barra superior (main.navigation_header.tpl).
	   ═══════════════════════════════════════════════════════════════ */
	#leftmenu .game_logo {
		display: flex !important;
		align-items: center !important;
		gap: 10px !important;
		padding: 2px 4px 12px !important;
	}
	#leftmenu .logo_emblem {
		flex: 0 0 auto !important;
		width: 38px !important;
		height: 38px !important;
		border-radius: 10px !important;
		display: flex !important;
		align-items: center !important;
		justify-content: center !important;
		font-weight: 900 !important;
		font-size: 21px !important;
		color: #ffffff !important;
		background: linear-gradient(135deg, #00f0ff, #3884ff) !important;
		box-shadow: 0 0 14px rgba(0, 240, 255, .35) !important;
	}
	#leftmenu .logo_text b {
		display: block !important;
		color: #e6f0ff !important;
		font-size: 14px !important;
		font-weight: 800 !important;
		letter-spacing: .04em !important;
	}
	#leftmenu .logo_text small {
		color: #8fa3c8 !important;
		font-size: 9.5px !important;
		font-weight: 700 !important;
		letter-spacing: .22em !important;
		text-transform: uppercase !important;
	}

	/* ═══════════════════════════════════════════════════════════════
	   ASTROIO v4.6 — ACORDEÓN estilo XNOVA (foto de referencia):
	   secciones plegables con sub-botones dentro. Chevron gira al abrir.
	   ═══════════════════════════════════════════════════════════════ */
	#leftmenu .msec { margin: 0 0 2px !important; border-radius: 10px !important; overflow: hidden; }
	#leftmenu .msec_head {
		display: flex !important;
		align-items: center !important;
		justify-content: space-between !important;
		width: 100% !important;
		background: #0d1426 !important;
		border: 1px solid #1e2a44 !important;
		border-radius: 10px !important;
		color: #cfe0ff !important;
		font-size: 12px !important;
		font-weight: 800 !important;
		letter-spacing: .2px !important;
		padding: 9px 12px !important;
		cursor: pointer !important;
		text-align: left !important;
		box-shadow: none !important;
		text-shadow: none !important;
		transition: background .15s ease !important;
	}
	#leftmenu .msec_head:hover { background: #14203a !important; }
	#leftmenu .msec_head .msec_arrow {
		font-size: 11px !important;
		color: #7ee9ff !important;
		transition: transform .2s ease !important;
	}
	#leftmenu .msec.open .msec_arrow { transform: rotate(180deg) !important; }
	#leftmenu .msec_body {
		display: none !important;
		flex-direction: column !important;
		gap: 2px !important;
		padding: 4px 6px 6px 14px !important;
	}
	#leftmenu .msec.open .msec_body { display: flex !important; }
	#leftmenu .msec_body a {
		display: flex !important;
		align-items: center !important;
		width: 100% !important;
		padding: 6px 10px !important;
		border-radius: 8px !important;
		border: 1px solid transparent !important;
		background: transparent !important;
		color: #a8b3cf !important;
		font-size: 12px !important;
		font-weight: 600 !important;
		text-align: left !important;
		box-shadow: none !important;
		text-shadow: none !important;
	}
	#leftmenu .msec_body a:hover {
		background: rgba(56,132,255,.10) !important;
		color: #e6f0ff !important;
		box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important;
	}
	/* Los botones especiales (VIP/Tienda/Mercado...) conservan su color */
	#leftmenu .msec_body.menu_content_full { padding-left: 14px !important; }
	#leftmenu .msec_body.menu_content_full::before { content: none !important; }
	#leftmenu .msec_body.menu_content_full a { border: 1px solid #1e2a44 !important; background: #101a30 !important; color: #e6f0ff !important; font-weight: 700 !important; }
	#leftmenu .msec_body.menu_content_full a:hover { border-color: rgba(0,240,255,.4) !important; background: #16233d !important; }
	#leftmenu .msec_body.menu_content_full a[href="./admin.php"] { color: #ffb347 !important; border-color: rgba(255,179,71,.35) !important; }
}


	/* ═══════════════════════════════════════════════════════════════
	   ASTROIO v5.0 — ACCESOS DIRECTOS del menú (Vista principal,
	   Galaxia, Alianza, Oficiales) con el MISMO estilo que las
	   cabezas de grupo, y ESTADO ACTIVO (.nav_active) para saber
	   en qué sección estás aunque los grupos sigan cerrados.
	   ═══════════════════════════════════════════════════════════════ */
	/* ═══════════════════════════════════════════════════════════════
	   ASTROIO v3.9 — ACCESOS DIRECTOS (Centro de Mando, Admin Wallet,
	   Administración, Contenedores, Referidos, Ayuda) con el MISMO
	   estilo y el MISMO tamaño que los items del menú (Edificios/
	   Producción): fondo transparente, borde invisible, padding 6px
	   10px y hover con fondo suave + barra cian a la izquierda. Cada
	   uno en su propia fila. El CSS es GLOBAL: la vista móvil y el PC
	   se ven IGUAL (petición del propietario).
	   ═══════════════════════════════════════════════════════════════ */
	#leftmenu a.msec_direct {
		display: flex !important;
		align-items: center !important;
		width: 100% !important;
		background: transparent !important;
		border: 1px solid transparent !important;
		border-radius: 8px !important;
		color: #a8b3cf !important;
		font-size: 12px !important;
		font-weight: 600 !important;
		letter-spacing: .2px !important;
		padding: 6px 10px !important;
		margin: 0 0 2px !important;
		text-decoration: none !important;
		box-shadow: none !important;
		text-shadow: none !important;
		transition: background .15s ease !important;
	}
	#leftmenu a.msec_direct:hover { background: rgba(56,132,255,.10) !important; color: #e6f0ff !important; box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important; }
	#leftmenu a.msec_direct.nav_active { color: #7ee9ff !important; border-color: transparent !important; background: rgba(56,132,255,.10) !important; box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important; }
	#leftmenu .msec_head.nav_active { color: #7ee9ff !important; border-color: rgba(0,240,255,.4) !important; background: #12203d !important; }
	#leftmenu .msec_body a.nav_active {
		background: linear-gradient(135deg, rgba(0,90,160,.9), rgba(0,140,220,.85)) !important;
		color: #ffffff !important;
		border-color: rgba(0,240,255,.5) !important;
		box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important;
	}

/* ═════════════════════════════════════════════════════════════
   ASTROIO v7.3 — TOPBAR de recursos COMPACTA (petición del dueño:
   "la barra de recursos se ve muy grande"). El chip fino y en fila
   vive ahora en main.topnav.tpl; el override vertical que inflaba
   las tarjetas se eliminó de aquí.
   ═════════════════════════════════════════════════════════════ */

/* v7.5: la pill Online y Reportar Bug se mudaron a la barra superior;
   sus clases base (.astroio_online_pill / .online_dot) siguen definidas
   más abajo y las usa el header. */

/* Pill de conectados (punto verde pulsante + N Online) */
.astroio_online_pill {
	display: inline-flex !important;
	align-items: center !important;
	gap: 7px !important;
	background: #101a30 !important;
	border: 1px solid rgba(52, 211, 153, 0.45) !important;
	border-radius: 999px !important;
	padding: 5px 12px !important;
	font-size: 11.5px !important;
	font-weight: 800 !important;
	color: #34d399 !important;
}
.astroio_online_pill .online_dot {
	width: 8px;
	height: 8px;
	border-radius: 50%;
	background: #34d399;
	box-shadow: 0 0 8px rgba(52, 211, 153, .8);
	animation: astroio_pulse_dot 1.6s infinite;
}
@keyframes astroio_pulse_dot { 0%,100% { opacity: 1 } 50% { opacity: .45 } }
.astroio_bell { position: relative !important; }
.astroio_bell .bell_badge {
	position: absolute !important;
	top: -4px;
	right: -6px;
	background: #dc3545 !important;
	color: #fff !important;
	font-size: 9px !important;
	font-weight: 800 !important;
	border-radius: 999px !important;
	padding: 1px 5px !important;
}

/* Dropdown del avatar (ajustes y esas cosas) */
/* El header tiene backdrop-filter -> crea contexto de apilamiento; para que
   el panel no quede debajo de #header/.infobox (posteriores en el DOM),
   el header necesita capa propia encima de ellos. */
#main_header { position: relative !important; z-index: 50 !important; }
.avatar_wrap { position: relative !important; }
#astroio_avatar_btn {
	display: inline-flex !important;
	align-items: center !important;
	gap: 8px !important;
	background: #101a30 !important;
	border: 1px solid #1e2a44 !important;
	border-radius: 999px !important;
	padding: 4px 12px 4px 5px !important;
	cursor: pointer !important;
	color: #e6f0ff !important;
}
#astroio_avatar_btn .avatar_img {
	width: 26px !important;
	height: 26px !important;
	border-radius: 50% !important;
	object-fit: cover !important;
	border: 1px solid #2a3a5c !important;
}
#astroio_avatar_btn .avatar_name { font-size: 12px !important; font-weight: 800 !important; }
#astroio_avatar_btn .avatar_chev { color: #7ee9ff !important; font-size: 11px !important; }
#astroio_avatar_menu {
	position: absolute !important;
	top: calc(100% + 8px) !important;
	right: 0 !important;
	min-width: 200px !important;
	background: #0d1426 !important;
	border: 1px solid #1e2a44 !important;
	border-radius: 12px !important;
	box-shadow: 0 14px 34px rgba(0,0,0,.6) !important;
	padding: 6px !important;
	z-index: 1000 !important;
	display: flex !important;
	flex-direction: column !important;
	gap: 2px !important;
}
#astroio_avatar_menu.hidden { display: none !important; }
#astroio_avatar_menu .avatar_menu_head {
	display: flex !important;
	align-items: center !important;
	gap: 9px !important;
	padding: 8px 10px !important;
	border-bottom: 1px solid #1e2a44 !important;
	margin-bottom: 4px !important;
}
#astroio_avatar_menu .avatar_menu_head img {
	width: 34px !important;
	height: 34px !important;
	border-radius: 50% !important;
	object-fit: cover !important;
	border: 1px solid #2a3a5c !important;
}
#astroio_avatar_menu .avatar_menu_head b { color: #e6f0ff !important; font-size: 12.5px !important; display: block !important; }
#astroio_avatar_menu .avatar_menu_head small { color: #8fa3c8 !important; font-size: 10px !important; }
#astroio_avatar_menu a {
	display: flex !important;
	align-items: center !important;
	gap: 8px !important;
	padding: 8px 10px !important;
	border-radius: 8px !important;
	color: #cfe0ff !important;
	font-size: 12px !important;
	font-weight: 600 !important;
	text-decoration: none !important;
}
#astroio_avatar_menu a:hover { background: rgba(56,132,255,.12) !important; color: #fff !important; }
#astroio_avatar_menu a.salir { color: #ff8a8a !important; }
#astroio_avatar_menu a.salir:hover { background: rgba(239,68,68,.12) !important; }

/* v7.3: iconos SVG del menú del avatar a tamaño real — antes, sin
   width/height, se pintaban GIGANTES (captura del propietario) */
#astroio_avatar_menu .mico {
	width: 14px !important;
	height: 14px !important;
	flex: 0 0 auto !important;
}
#astroio_avatar_menu .avatar_info_row span {
	display: inline-flex !important;
	align-items: center !important;
	gap: 6px !important;
	min-width: 0 !important;
}

/* v6.2 — Datos del jugador dentro del menú del avatar:
   billetera NTX-20 disponible, correo y posición actual */
#astroio_avatar_menu .avatar_menu_info {
	display: flex !important;
	flex-direction: column !important;
	gap: 2px !important;
	padding: 4px 4px 8px !important;
	border-bottom: 1px solid #1e2a44 !important;
	margin-bottom: 4px !important;
}
#astroio_avatar_menu .avatar_info_row {
	display: flex !important;
	align-items: center !important;
	justify-content: space-between !important;
	gap: 10px !important;
	padding: 5px 8px !important;
	border-radius: 8px !important;
	background: rgba(16, 26, 48, 0.7) !important;
	border: 1px solid #1e2a44 !important;
	color: #a8b3cf !important;
	font-size: 11.5px !important;
	font-weight: 600 !important;
}
#astroio_avatar_menu .avatar_info_row b {
	color: #e6f0ff !important;
	font-weight: 800 !important;
	font-size: 11.5px !important;
	white-space: nowrap !important;
	overflow: hidden !important;
	text-overflow: ellipsis !important;
	max-width: 150px !important;
}
#astroio_avatar_menu .avatar_info_row.wallet { border-color: rgba(0, 240, 255, .35) !important; }
#astroio_avatar_menu .avatar_info_row.wallet b { color: #7ee9ff !important; }

/* ---- Móvil: el cajón del menú sigue igual (no se rompe el toggle) ---- */
@media (max-width: 768px) {
	#leftmenu {
		background: #0a0f1e !important;
		border: 1px solid #1e2a44 !important;
		border-radius: 12px !important;
	}
}

        /* ═══════════════════════════════════════════════════════════════
           ASTROIO v7.2 — ICONOS SVG DEL PANEL (indicación del propietario:
           CERO EMOJIS, los iconos se dibujan por código). La clase .mico da
           tamaño y alineación a TODOS los <svg> del menú lateral.
           ═══════════════════════════════════════════════════════════════ */
        #leftmenu .mico {
                width: 14px !important;
                height: 14px !important;
                flex: 0 0 auto !important;
                margin-right: 8px !important;
                opacity: .85 !important;
        }
        #leftmenu .msec_head .mico { width: 15px !important; height: 15px !important; }
        #leftmenu .alerts_row .alert_btn .mico { width: 13px !important; height: 13px !important; margin-right: 0 !important; }
        #leftmenu .adminwallet_badge_icon .mico { width: 11px !important; height: 11px !important; margin-right: 0 !important; vertical-align: -1px !important; }

        /* Punto de estado de los miembros de alianza: CSS puro (antes eran emojis) */
        #leftmenu .ally_member .status_dot {
                width: 7px !important;
                height: 7px !important;
                border-radius: 50% !important;
                display: inline-block !important;
                margin-right: 4px !important;
        }
        #leftmenu .ally_member.online .status_dot {
                background: #00ff88 !important;
                box-shadow: 0 0 6px rgba(0, 255, 136, .8) !important;
        }
        #leftmenu .ally_member.offline .status_dot {
                background: #556677 !important;
        }
</style>

{/literal}

{literal}
<script>
/* ═══════════════════════════════════════════════════════════════
   ASTROIO v4.6 — Acordeón del menú + dropdown del avatar (topbar).
   ═══════════════════════════════════════════════════════════════ */
function astroio_toggleMsec(head) {
	var sec = head.parentNode;
	var isOpen = sec.classList.contains('open');
	sec.classList.toggle('open', !isOpen);
}

/* v5.0 — Marcar la sección activa del menú (página actual).
   Los grupos nacen CERRADOS por defecto (regla del propietario);
   aquí solo se pinta el resaltado, no se abren automáticamente. */
(function() {
	var params = new URLSearchParams(window.location.search);
	var page = params.get('page') || 'overview';
	var mode = params.get('mode') || '';
	document.querySelectorAll('#leftmenu [data-navpage]').forEach(function(el) {
		var match = (el.getAttribute('data-navpage') === page);
		if (match && el.hasAttribute('data-navmode')) {
			match = (mode === el.getAttribute('data-navmode'));
		}
		if (!match) return;
		el.classList.add('nav_active');
		var group = el.closest('.msec');
		if (group) {
			var head = group.querySelector('.msec_head');
			if (head) head.classList.add('nav_active');
		}
	});
})();

(function() {
	var btn = document.getElementById('astroio_avatar_btn');
	var menu = document.getElementById('astroio_avatar_menu');
	if (!btn || !menu) return;
	btn.addEventListener('click', function(e) {
		e.stopPropagation();
		menu.classList.toggle('hidden');
	});
	document.addEventListener('click', function(e) {
		if (!menu.classList.contains('hidden') && !menu.contains(e.target) && e.target !== btn) {
			menu.classList.add('hidden');
		}
	});
})();

</script>
{/literal}

{literal}
<style>
/* ═══════════════════════════════════════════════════════════════
   ASTROIO v3.4 — MÓVIL: submenús con tarjetas en columna (petición
   del propietario). Las reglas de tarjeta vivían solo en desktop
   (min-width:769) y en móvil los enlaces quedaban sueltos en filas
   horizontales amontonadas. Mismo estilo de tarjeta que el PC. ═════
   ═══════════════════════════════════════════════════════════════ */
@media (max-width: 768px) {
#leftmenu { overflow-x: hidden !important; box-sizing: border-box !important; }
#leftmenu .menu_scroll { overflow-x: hidden !important; }
#leftmenu .msec { margin: 4px 8px !important; width: auto !important; }
#leftmenu .msec_head { width: 100% !important; box-sizing: border-box !important; }
#leftmenu .msec_body {
	display: none !important;
	flex-direction: column !important;
	flex-wrap: nowrap !important;
	gap: 3px !important;
	padding: 5px 8px 8px 12px !important;
	box-sizing: border-box !important;
	width: 100% !important;
	max-width: 100% !important;
}
#leftmenu .msec.open .msec_body { display: flex !important; }
/* v3.9 — en móvil el item de menú (Edificios, Producción, ...) se ve
   IGUAL que en el PC: fondo transparente, fino, padding 6px 10px. */
#leftmenu .msec_body a {
	display: flex !important;
	align-items: center !important;
	width: 100% !important;
	max-width: 100% !important;
	box-sizing: border-box !important;
	padding: 6px 10px !important;
	margin: 0 !important;
	border-radius: 8px !important;
	border: 1px solid transparent !important;
	background: transparent !important;
	color: #a8b3cf !important;
	font-size: 12px !important;
	font-weight: 600 !important;
	text-align: left !important;
	line-height: 1.35 !important;
	box-shadow: none !important;
	text-shadow: none !important;
	text-decoration: none !important;
}
#leftmenu .msec_body a .mico { width: 15px !important; height: 15px !important; flex: 0 0 auto !important; }
#leftmenu .msec_body a span { flex: 0 1 auto !important; }
#leftmenu .msec_body a:hover {
	background: rgba(56,132,255,.10) !important;
	border-color: transparent !important;
	color: #e6f0ff !important;
	box-shadow: inset 3px 0 0 rgba(0,240,255,.55) !important;
}
/* los especiales conservan su color de acento */
#leftmenu .msec_body a.battlepass_btn,
#leftmenu .msec_body a.cueva_mop_btn,
#leftmenu .msec_body a.raffle_mop_btn,
#leftmenu .msec_body a.lottery_mop_btn,
#leftmenu .msec_body a.minijuegotopo_mop_btn,
#leftmenu .msec_body a.minijuegonavidad_mop_btn { color: #ffd166 !important; }
/* badges de cuenta regresiva (PvE/PvP) alineados a la derecha */
#leftmenu .msec_body a .pve_countdown_badge,
#leftmenu .msec_body a .pvp_countdown_badge { margin-left: auto !important; font-size: 9.5px !important; }
}
</style>
{/literal}
