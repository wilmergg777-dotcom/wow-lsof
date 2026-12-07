{extends file="layout.full.tpl"}

{block name="content"}
{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.containers.default.tpl === *}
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

{* AstroIO - Página de Contenedores v5.0 *}

<style>
/* ═══════════════════════════════════════════════════════════
   CONTENEDORES — AstroIO v5.0
   v4.0 (2026-11-02):
     - Nuevo sistema de drops por producción/hora
     - Stat "Bonus Minas" → reemplazado por "Tope drop"
     - Probabilidades actualizadas (52.00 / 24.80 / 16.23 / 6.98)
     - Nota informativa del sistema de drops
     - .cn_info_box añadido para explicar el sistema
   v5.0 (2026-11-08):
     - BUFF CLIMÁTICO: banner "Buff Activo" con cuenta atrás en vivo (JS)
     - 3 cofres climáticos (Menor / Mayor / Dominio)
     - POST activate_climate_minor / _major / _dominion
     - Timer JS: se actualiza cada segundo, recarga al llegar a 0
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

.cn_wrap {
    max-width: 1100px;
    margin: 0 auto;
    padding: 20px;
    color: var(--text-main);
    font-family: 'Segoe UI', Tahoma, sans-serif;
}
.cn_title {
    font-size: 26px;
    color: var(--accent-gold);
    text-shadow: 0 0 12px rgba(251, 191, 36, 0.6);
    margin-bottom: 6px;
    letter-spacing: 1px;
}
.cn_subtitle {
    font-size: 13px;
    color: var(--text-muted);
    margin-bottom: 20px;
}

/* ===== BUFF ACTIVO (v5.0) ===== */
.cn_buff_banner {
    background: linear-gradient(135deg, rgba(20, 40, 60, 0.9), rgba(10, 25, 45, 0.9));
    border: 2px solid var(--accent-cyan);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 24px;
    box-shadow: 0 0 30px rgba(0, 224, 255, 0.35), 0 4px 20px rgba(0, 0, 0, 0.4);
    display: flex;
    align-items: center;
    gap: 18px;
    position: relative;
    overflow: hidden;
}
.cn_buff_banner::before {
    content: '';
    position: absolute;
    top: 0; left: -100%;
    width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(0, 224, 255, 0.08), transparent);
    animation: buffShine 4s ease-in-out infinite;
}
@keyframes buffShine {
    0%   { left: -100%; }
    50%  { left: 100%; }
    100% { left: 100%; }
}
.cn_buff_icon {
    font-size: 52px;
    line-height: 1;
    filter: drop-shadow(0 0 15px rgba(0, 224, 255, 0.7));
    flex-shrink: 0;
}
.cn_buff_info {
    flex: 1;
    text-align: left;
}
.cn_buff_title {
    font-size: 12px;
    color: var(--accent-cyan);
    text-transform: uppercase;
    letter-spacing: 2px;
    font-weight: 700;
    margin-bottom: 4px;
}
.cn_buff_name {
    font-size: 20px;
    color: var(--text-title);
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 4px;
}
.cn_buff_desc {
    font-size: 12px;
    color: var(--text-muted);
    line-height: 1.4;
}
.cn_buff_timer {
    text-align: right;
    min-width: 140px;
    flex-shrink: 0;
}
.cn_buff_timer_label {
    font-size: 10px;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 4px;
}
.cn_buff_timer_value {
    font-size: 24px;
    color: var(--accent-green);
    font-weight: 700;
    font-family: 'Courier New', monospace;
    letter-spacing: 1px;
    text-shadow: 0 0 12px rgba(74, 255, 136, 0.5);
}
.cn_buff_timer_value.urgent {
    color: var(--accent-red);
    text-shadow: 0 0 12px rgba(239, 68, 68, 0.6);
    animation: timerPulse 1s ease-in-out infinite;
}
@keyframes timerPulse {
    0%, 100% { opacity: 1; }
    50%      { opacity: 0.6; }
}

/* ===== ESTADÍSTICAS ===== */
.cn_stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-bottom: 24px;
}
.cn_stat {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    transition: all 0.25s ease;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.cn_stat:hover {
    border-color: var(--accent-cyan);
    box-shadow: 0 0 20px rgba(0, 224, 255, 0.35), 0 4px 20px rgba(0, 0, 0, 0.35);
    transform: translateY(-2px);
}
.cn_stat .stat_icon {
    font-size: 28px;
    margin-bottom: 6px;
    display: block;
    line-height: 1;
}
.cn_stat .stat_value {
    font-size: 26px;
    font-weight: 700;
    color: var(--accent-cyan);
    font-family: 'Courier New', monospace;
    letter-spacing: 1px;
    margin-bottom: 4px;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.35);
}
.cn_stat .stat_label {
    font-size: 11px;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1px;
}
.cn_stat.boxes .stat_value { color: var(--accent-gold); text-shadow: 0 0 10px rgba(251, 191, 36, 0.4); }
.cn_stat.opened .stat_value { color: var(--accent-green); text-shadow: 0 0 10px rgba(74, 255, 136, 0.4); }
.cn_stat.ntx .stat_value { color: var(--accent-green); text-shadow: 0 0 10px rgba(74, 255, 136, 0.4); }
.cn_stat.drop .stat_value { color: var(--accent-purple); text-shadow: 0 0 10px rgba(139, 92, 246, 0.4); }

/* ===== MENSAJES ===== */
.cn_msg {
    padding: 14px 18px;
    border-radius: 10px;
    margin-bottom: 20px;
    font-size: 14px;
    border-left: 4px solid;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.cn_msg.success { background: rgba(74, 255, 136, 0.12); border-color: var(--accent-green); color: var(--accent-green); }
.cn_msg.error   { background: rgba(239, 68, 68, 0.12); border-color: var(--accent-red); color: var(--accent-red); }
.cn_msg.info    { background: rgba(0, 224, 255, 0.10); border-color: var(--accent-cyan); color: var(--accent-cyan); }

/* ===== INFO BOX — Explica el sistema ===== */
.cn_info_box {
    background: rgba(0, 224, 255, 0.06);
    border: 1px solid rgba(0, 224, 255, 0.25);
    border-left: 4px solid var(--accent-cyan);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 20px;
    font-size: 12px;
    color: var(--text-main);
    line-height: 1.6;
}
.cn_info_box strong { color: var(--accent-cyan); }
.cn_info_box .info_title {
    font-size: 13px;
    color: var(--accent-cyan);
    font-weight: 700;
    letter-spacing: 0.5px;
    margin-bottom: 6px;
    display: block;
}

/* ===== REWARD MOSTRADA ===== */
.cn_reward {
    background: linear-gradient(135deg, rgba(26, 10, 46, 0.85), rgba(42, 16, 80, 0.85));
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 2px solid var(--accent-purple);
    border-radius: 14px;
    padding: 24px;
    text-align: center;
    margin-bottom: 24px;
    box-shadow: 0 0 40px rgba(139, 92, 246, 0.5), 0 4px 20px rgba(0, 0, 0, 0.4);
    animation: rewardPop 0.6s ease;
}
@keyframes rewardPop {
    0%   { transform: scale(0.7); opacity: 0; }
    60%  { transform: scale(1.05); opacity: 1; }
    100% { transform: scale(1); opacity: 1; }
}
.cn_reward .rw_title {
    font-size: 14px;
    color: var(--accent-purple);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 8px;
    font-weight: 700;
}
.cn_reward .rw_icon {
    font-size: 64px;
    margin: 10px 0;
    display: block;
    filter: drop-shadow(0 0 20px rgba(0, 224, 255, 0.7));
    line-height: 1;
}
.cn_reward .rw_name {
    font-size: 22px;
    color: var(--text-title);
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 4px;
    text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}
.cn_reward .rw_value {
    font-size: 18px;
    color: var(--accent-green);
    font-family: 'Courier New', monospace;
    font-weight: 700;
    letter-spacing: 1px;
    text-shadow: 0 0 10px rgba(74, 255, 136, 0.4);
}
.cn_reward .rw_rarity {
    display: inline-block;
    margin-top: 10px;
    padding: 3px 12px;
    border-radius: 6px;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    font-weight: 700;
}
.rw_rarity.common    { background: rgba(150, 150, 150, 0.2); color: #cccccc; border: 1px solid #999; }
.rw_rarity.rare      { background: rgba(59, 130, 246, 0.15); color: #66bbff; border: 1px solid var(--accent-blue); }
.rw_rarity.epic      { background: rgba(139, 92, 246, 0.15); color: #cc88ff; border: 1px solid var(--accent-purple); }
.rw_rarity.mythic    { background: rgba(255, 102, 0, 0.15);  color: #ffaa66; border: 1px solid #ff6600; }

/* ===== GRID DE 4 CAJAS ===== */
.cn_boxes_grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}
.cn_box_container {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 2px solid rgba(251, 191, 36, 0.3);
    border-radius: 16px;
    padding: 24px 20px;
    text-align: center;
    transition: all 0.3s ease;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    display: flex;
    flex-direction: column;
    align-items: center;
}
.cn_box_container:hover {
    border-color: var(--accent-gold);
    box-shadow: 0 0 30px rgba(251, 191, 36, 0.35), 0 4px 20px rgba(0, 0, 0, 0.4);
}
.cn_box_container.type-generic { border-color: rgba(0, 224, 255, 0.35); }
.cn_box_container.type-generic:hover { border-color: var(--accent-cyan); box-shadow: 0 0 30px rgba(0, 224, 255, 0.4), 0 4px 20px rgba(0, 0, 0, 0.4); }
.cn_box_container.type-generic .cn_box_title { color: var(--accent-cyan); }
.cn_box_container.type-common { border-color: rgba(0, 224, 255, 0.35); }
.cn_box_container.type-common:hover { border-color: var(--accent-cyan); box-shadow: 0 0 30px rgba(0, 224, 255, 0.4), 0 4px 20px rgba(0, 0, 0, 0.4); }
.cn_box_container.type-common .cn_box_title { color: var(--accent-cyan); }
.cn_box_container.type-rare { border-color: rgba(139, 92, 246, 0.35); }
.cn_box_container.type-rare:hover { border-color: var(--accent-purple); box-shadow: 0 0 30px rgba(139, 92, 246, 0.5), 0 4px 20px rgba(0, 0, 0, 0.4); }
.cn_box_container.type-rare .cn_box_title { color: #cc88ff; }
.cn_box_container.type-legendary { border-color: rgba(251, 191, 36, 0.5); }
.cn_box_container.type-legendary:hover { border-color: var(--accent-gold); box-shadow: 0 0 30px rgba(251, 191, 36, 0.6), 0 4px 20px rgba(0, 0, 0, 0.4); }
.cn_box_container.type-legendary .cn_box_title { color: var(--accent-gold); }

/* ===== v5.0 — 3 CAJAS CLIMÁTICAS ===== */
.cn_climate_section_title {
    font-size: 16px;
    color: var(--accent-cyan);
    text-transform: uppercase;
    letter-spacing: 2px;
    margin: 8px 0 14px 0;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.4);
    display: flex;
    align-items: center;
    gap: 10px;
}
.cn_climate_section_title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, var(--accent-cyan), transparent);
}
.cn_climate_grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-bottom: 24px;
}
.cn_climate_container {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 2px solid rgba(148, 163, 184, 0.3);
    border-radius: 14px;
    padding: 20px 14px;
    text-align: center;
    transition: all 0.3s ease;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    display: flex;
    flex-direction: column;
    align-items: center;
}
.cn_climate_container.type-minor {
    border-color: rgba(74, 255, 136, 0.35);
}
.cn_climate_container.type-minor:hover {
    border-color: var(--accent-green);
    box-shadow: 0 0 30px rgba(74, 255, 136, 0.35), 0 4px 20px rgba(0, 0, 0, 0.4);
}
.cn_climate_container.type-minor .cn_box_title { color: var(--accent-green); }
.cn_climate_container.type-minor .cn_climate_btn {
    background: linear-gradient(135deg, #1a6633 0%, #4aff88 100%);
    color: #001a08;
    border-color: var(--accent-green);
}
.cn_climate_container.type-minor .cn_climate_btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #4aff88 0%, #88ffbb 100%);
    box-shadow: 0 0 25px rgba(74, 255, 136, 0.7);
}
.cn_climate_container.type-major {
    border-color: rgba(0, 224, 255, 0.35);
}
.cn_climate_container.type-major:hover {
    border-color: var(--accent-cyan);
    box-shadow: 0 0 30px rgba(0, 224, 255, 0.4), 0 4px 20px rgba(0, 0, 0, 0.4);
}
.cn_climate_container.type-major .cn_box_title { color: var(--accent-cyan); }
.cn_climate_container.type-major .cn_climate_btn {
    background: linear-gradient(135deg, #0066cc 0%, #00e0ff 100%);
    color: #001a22;
    border-color: var(--accent-cyan);
}
.cn_climate_container.type-major .cn_climate_btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #00e0ff 0%, #66ffff 100%);
    box-shadow: 0 0 25px rgba(0, 224, 255, 0.7);
}
.cn_climate_container.type-dominion {
    border-color: rgba(139, 92, 246, 0.4);
}
.cn_climate_container.type-dominion:hover {
    border-color: var(--accent-purple);
    box-shadow: 0 0 30px rgba(139, 92, 246, 0.5), 0 4px 20px rgba(0, 0, 0, 0.4);
}
.cn_climate_container.type-dominion .cn_box_title { color: #cc88ff; }
.cn_climate_container.type-dominion .cn_climate_btn {
    background: linear-gradient(135deg, #7700cc 0%, #cc88ff 100%);
    color: #ffffff;
    border-color: var(--accent-purple);
}
.cn_climate_container.type-dominion .cn_climate_btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #cc88ff 0%, #e0b3ff 100%);
    box-shadow: 0 0 25px rgba(139, 92, 246, 0.7);
}

.cn_climate_icon {
    font-size: 52px;
    display: block;
    margin-bottom: 10px;
    line-height: 1;
    animation: boxFloat 3s ease-in-out infinite;
    filter: drop-shadow(0 0 18px rgba(0, 224, 255, 0.5));
}
.cn_climate_icon.disabled {
    filter: grayscale(100%) opacity(0.35);
    animation: none;
}
.cn_climate_effect {
    font-size: 11px;
    color: var(--text-muted);
    margin: 6px 0 10px 0;
    line-height: 1.4;
    min-height: 34px;
}
.cn_climate_effect strong { color: var(--text-main); }
.cn_climate_count {
    font-size: 22px;
    color: var(--text-title);
    font-weight: 700;
    font-family: 'Courier New', monospace;
    margin-bottom: 10px;
    text-shadow: 0 0 10px rgba(255, 255, 255, 0.3);
}
.cn_climate_btn {
    padding: 10px 14px;
    border: 1px solid;
    border-radius: 8px;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 1px;
    cursor: pointer;
    transition: all 0.25s ease;
    text-transform: uppercase;
    font-family: inherit;
    width: 100%;
}
.cn_climate_btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
    background: rgba(30, 41, 59, 0.85) !important;
    border-color: var(--border-color) !important;
    color: var(--text-muted) !important;
    box-shadow: none !important;
    transform: none !important;
}
.cn_climate_note {
    font-size: 10px;
    color: var(--text-muted);
    margin-top: 8px;
    line-height: 1.4;
    font-style: italic;
}

/* ===== Rates ===== */
.cn_rates {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 24px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.cn_rates h3 {
    font-size: 14px;
    color: var(--accent-cyan);
    margin: 0 0 12px 0;
    letter-spacing: 1px;
    text-transform: uppercase;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.3);
}
.cn_rates_grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
}
.cn_rate_card {
    text-align: center;
    padding: 10px;
    border-radius: 8px;
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.cn_rate_card .rate_label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 4px;
}
.cn_rate_card .rate_pct {
    font-size: 18px;
    font-weight: 700;
    font-family: 'Courier New', monospace;
}
.cn_rate_card .rate_sub {
    font-size: 9px;
    color: var(--text-muted);
    margin-top: 3px;
    letter-spacing: 0.5px;
}
.cn_rate_card.common { border: 1px solid rgba(150, 150, 150, 0.4); }
.cn_rate_card.common .rate_label, .cn_rate_card.common .rate_pct { color: #cccccc; }
.cn_rate_card.rare   { border: 1px solid rgba(59, 130, 246, 0.4); }
.cn_rate_card.rare   .rate_label, .cn_rate_card.rare .rate_pct   { color: #66bbff; }
.cn_rate_card.epic   { border: 1px solid rgba(139, 92, 246, 0.4); }
.cn_rate_card.epic   .rate_label, .cn_rate_card.epic .rate_pct   { color: #cc88ff; }
.cn_rate_card.mythic { border: 1px solid rgba(255, 102, 0, 0.4); }
.cn_rate_card.mythic .rate_label, .cn_rate_card.mythic .rate_pct { color: #ffaa66; }

.cn_history {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
.cn_history h3 {
    font-size: 14px;
    color: var(--accent-cyan);
    margin: 0 0 12px 0;
    letter-spacing: 1px;
    text-transform: uppercase;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.3);
}
.cn_hist_row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px;
    margin-bottom: 6px;
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border-radius: 6px;
    border-left: 3px solid var(--accent-cyan);
    font-size: 12px;
    transition: all 0.2s ease;
}
.cn_hist_row:hover {
    background: rgba(0, 224, 255, 0.08);
    transform: translateX(3px);
}
.cn_hist_row.rarity-common    { border-left-color: #999; }
.cn_hist_row.rarity-rare      { border-left-color: var(--accent-blue); }
.cn_hist_row.rarity-epic      { border-left-color: var(--accent-purple); }
.cn_hist_row.rarity-mythic    { border-left-color: #ff6600; }

.cn_hist_row .hist_icon { font-size: 16px; margin-right: 8px; }
.cn_hist_row .hist_name { flex: 1; color: var(--text-main); }
.cn_hist_row .hist_value { color: var(--accent-green); font-weight: 700; font-family: 'Courier New', monospace; margin-right: 10px; }
.cn_hist_row .hist_date { color: var(--text-muted); font-size: 10px; }

.cn_empty {
    text-align: center;
    padding: 30px;
    color: var(--text-muted);
    font-style: italic;
    font-size: 13px;
}

@media (max-width: 700px) {
    .cn_wrap { padding: 8px !important; }
    .cn_title { font-size: 20px !important; }
    .cn_subtitle { font-size: 11px !important; margin-bottom: 15px !important; }
    .cn_stats { grid-template-columns: repeat(4, 1fr) !important; gap: 4px !important; margin-bottom: 15px !important; }
    .cn_stat { padding: 6px 2px !important; border-radius: 8px !important; }
    .cn_stat .stat_icon { font-size: 16px !important; margin-bottom: 2px !important; }
    .cn_stat .stat_value { font-size: 13px !important; margin-bottom: 2px !important; }
    .cn_stat .stat_label { font-size: 8px !important; letter-spacing: 0 !important; line-height: 1.1 !important; }
    .cn_boxes_grid { grid-template-columns: repeat(2, 1fr) !important; gap: 8px !important; margin-bottom: 15px !important; }
    .cn_box_container { padding: 12px 6px !important; border-radius: 10px !important; }
    .cn_box_icon { font-size: 40px !important; margin-bottom: 6px !important; }
    .cn_box_title { font-size: 11px !important; line-height: 1.1 !important; }
    .cn_box_mult { font-size: 8px !important; padding: 1px 6px !important; margin-bottom: 4px !important; }
    .cn_box_count { font-size: 20px !important; margin-bottom: 8px !important; }
    .cn_open_btn { font-size: 9px !important; padding: 8px 2px !important; letter-spacing: 0 !important; white-space: normal !important; line-height: 1.2 !important; }
    /* v5.0 — Cofres climáticos en móvil */
    .cn_climate_grid { grid-template-columns: 1fr !important; gap: 8px !important; }
    .cn_climate_container { padding: 14px 10px !important; }
    .cn_climate_icon { font-size: 40px !important; }
    .cn_climate_effect { font-size: 10px !important; min-height: auto !important; }
    .cn_climate_count { font-size: 18px !important; }
    .cn_climate_btn { font-size: 10px !important; padding: 8px 6px !important; }
    .cn_climate_section_title { font-size: 13px !important; }
    /* Buff banner en móvil */
    .cn_buff_banner { flex-direction: column !important; text-align: center !important; padding: 14px !important; gap: 10px !important; }
    .cn_buff_icon { font-size: 42px !important; }
    .cn_buff_info { text-align: center !important; }
    .cn_buff_name { font-size: 16px !important; }
    .cn_buff_timer { text-align: center !important; min-width: auto !important; }
    .cn_buff_timer_value { font-size: 20px !important; }
    /* Rates */
    .cn_rates_grid { grid-template-columns: repeat(2, 1fr) !important; gap: 5px !important; }
    .cn_rate_card { padding: 6px !important; }
    .cn_rate_card .rate_label { font-size: 9px !important; }
    .cn_rate_card .rate_pct { font-size: 14px !important; }
    .cn_rate_card .rate_sub { font-size: 8px !important; }
    .cn_hist_row { flex-wrap: wrap !important; gap: 4px !important; padding: 6px !important; }
    .cn_hist_row .hist_name { font-size: 10px !important; flex: 1 1 100% !important; margin-top: 2px; }
    .cn_hist_row .hist_value { font-size: 11px !important; }
    .cn_info_box { font-size: 11px !important; padding: 10px 12px !important; }
}
</style>

<div class="cn_wrap">

    <div class="aui_hero">
    <div class="aui_hero_row">
        <div class="aui_hero_icon"><i class="fas fa-archive"></i></div>
        <div class="aui_hero_title">
            <h2>Contenedores</h2>
            <div class="sub">Abre tus cajas para obtener recompensas aleatorias. &iexcl;Cada apertura es gratis!</div>
        </div>
    </div>
</div>


    {* ============ v5.0 — BANNER BUFF ACTIVO ============ *}
    {if $activeBuff && $buffSegundosRestantes > 0}
        <div class="cn_buff_banner" id="cnBuffBanner">
            <div class="cn_buff_icon">
                {if $activeBuff.buff_type == 'estabilizador_menor'}🌤️
                {elseif $activeBuff.buff_type == 'estabilizador_mayor'}🌈
                {elseif $activeBuff.buff_type == 'dominio'}⚡
                {else}✨{/if}
            </div>
            <div class="cn_buff_info">
                <div class="cn_buff_title">⚡ Buff Climático Activo</div>
                <div class="cn_buff_name">{$buffNombreLegible}</div>
                <div class="cn_buff_desc">
                    {if $activeBuff.buff_type == 'estabilizador_menor'}
                        Reduce a la mitad los factores negativos del clima.
                    {elseif $activeBuff.buff_type == 'estabilizador_mayor'}
                        Neutraliza todos los factores negativos del clima.
                    {elseif $activeBuff.buff_type == 'dominio'}
                        Convierte los factores negativos en positivos.
                    {else}
                        Efecto climático activo.
                    {/if}
                </div>
            </div>
            <div class="cn_buff_timer">
                <div class="cn_buff_timer_label">Tiempo restante</div>
                <div class="cn_buff_timer_value" id="cnBuffTimer"
                     data-expires="{$activeBuff.expires_at}"
                     data-now="{"now"|date_format:"%s"}">
                    --h --m --s
                </div>
            </div>
        </div>
    {/if}

    {* ============ ESTADÍSTICAS ============ *}
    <div class="cn_stats">
        <div class="cn_stat boxes">
            <span class="stat_icon">📦</span>
            <div class="stat_value">{$containersCount}</div>
            <div class="stat_label">Contenedores</div>
        </div>
        <div class="cn_stat opened">
            <span class="stat_icon">✅</span>
            <div class="stat_value">{$containersOpened}</div>
            <div class="stat_label">Abiertos</div>
        </div>

        {* v4.0 — Moneda DINÁMICA (NTX-20 o UNTX-20 según riel) *}
        <div class="cn_stat ntx">
            <span class="stat_icon">💲</span>
            <div class="stat_value">{$saldo_actual|number_format:0:',,':'.'}</div>
            <div class="stat_label">{$moneda}</div>
        </div>

        {* v4.0 — Reemplaza "Bonus Minas" por "Tope drop/hora" *}
        <div class="cn_stat drop">
            <span class="stat_icon">⏱️</span>
            <div class="stat_value">1h</div>
            <div class="stat_label">Tope Drop</div>
        </div>
    </div>

    {* ============ INFO DEL SISTEMA ============ *}
    <div class="cn_info_box">
        <span class="info_title">ℹ️ Sistema de recompensas (v2.0)</span>
        Los recursos (metal, cristal, deuterio) se calculan según tu <strong>producción por hora</strong> del planeta actual:
        <strong>20–40%</strong> en comunes, <strong>40–60%</strong> en raros, <strong>60–80%</strong> en épicos y <strong>80–100%</strong> en míticos.
        El multiplicador del cofre (x1 / x2 / x5 / x7) se aplica después.
        La materia oscura se entrega entre 250 y 2.500 por cofre.
        Las naves, defensas y potenciadores tienen valores fijos.
    </div>

    {* ============ MENSAJE ============ *}
    {if $message}
        <div class="cn_msg {$msgType}">{$message}</div>
    {/if}

    {* ============ RECOMPENSA ============ *}
    {if $reward}
        <div class="cn_reward">
            <div class="rw_title">🎉 ¡Has obtenido!</div>
            <span class="rw_icon">{$reward.icon}</span>
            <div class="rw_name">{$reward.name}</div>
            <div class="rw_value">+ {$reward.value}</div>
            <span class="rw_rarity {$reward.rarity}">{$reward.rarity}</span>
        </div>
    {/if}

    {* ═══════════════════════════════════════════════════════════════
       WAR 3D v4.2 — CAJAS EN 3D (mockup WAR estilo 3D v4)
       El arte isométrico ES el botón: dale click al contenedor para
       abrirlo. Ya no hay botones de texto "Abrir".
       ═══════════════════════════════════════════════════════════════ *}
    <h3 class="iso_sec_title">📦 Contenedores del juego</h3>
    <div class="iso_grid">

        {* ─────── CONTENEDOR GENÉRICO ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-com">
            <input type="hidden" name="action" value="open">
            <button type="submit" class="iso_art" {if $containersCount <= 0}disabled{/if} title="Abrir Contenedor">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#155e8a"/><stop offset="1" stop-color="#081a2c"/></linearGradient>
                        <linearGradient id="cbAt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22a7d8"/><stop offset="1" stop-color="#155e8a"/></linearGradient>
                        <radialGradient id="cbAg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(125,211,252,.5)"/><stop offset="1" stop-color="rgba(125,211,252,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#06101d"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbAg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbA)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbAt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0a2033"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#0e2a40"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(125,211,252,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#7dd3fc"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#06101d"/>
                </svg>
                <span class="iso_code">CG-00</span>
                <span class="iso_cnt">x{$containersCount}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Contenedor</span>
                <span class="nm">Multiplicador x1</span>
                <span class="fg">Recursos según tu producción por hora</span>
            </div>
        </form>

        {* ─────── COFRE COMÚN ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-com">
            <input type="hidden" name="action" value="open_common">
            <button type="submit" class="iso_art" {if $boxCommon <= 0}disabled{/if} title="Abrir Cofre Común">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f3a5c"/><stop offset="1" stop-color="#081a2c"/></linearGradient>
                        <linearGradient id="cbBt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#38b6ff"/><stop offset="1" stop-color="#0f3a5c"/></linearGradient>
                        <radialGradient id="cbBg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(56,182,255,.5)"/><stop offset="1" stop-color="rgba(56,182,255,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#08101d"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbBg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbB)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbBt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0d2537"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#12314a"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(125,211,252,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#7dd3fc"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#08101d"/>
                </svg>
                <span class="iso_code">CG-01</span>
                <span class="iso_cnt">x{$boxCommon}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Cofre común</span>
                <span class="nm">Multiplicador x2</span>
                <span class="fg">20–40% de tu producción por hora</span>
            </div>
        </form>

        {* ─────── COFRE RARO ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-rar">
            <input type="hidden" name="action" value="open_rare">
            <button type="submit" class="iso_art" {if $boxRare <= 0}disabled{/if} title="Abrir Cofre Raro">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c2a6e"/><stop offset="1" stop-color="#0a0f2e"/></linearGradient>
                        <linearGradient id="cbCt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8f9dff"/><stop offset="1" stop-color="#1c2a6e"/></linearGradient>
                        <radialGradient id="cbCg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(143,157,255,.5)"/><stop offset="1" stop-color="rgba(143,157,255,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#0a0d24"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbCg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbC)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbCt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#131c44"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#1a2456"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(143,157,255,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#8f9dff"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0a0d24"/>
                </svg>
                <span class="iso_code">CG-02</span>
                <span class="iso_cnt">x{$boxRare}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Cofre raro</span>
                <span class="nm">Multiplicador x5</span>
                <span class="fg">40–60% de tu producción por hora</span>
            </div>
        </form>

        {* ─────── COFRE LEGENDARIO ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-leg">
            <input type="hidden" name="action" value="open_legendary">
            <button type="submit" class="iso_art" {if $boxLegendary <= 0}disabled{/if} title="Abrir Cofre Legendario">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3406"/><stop offset="1" stop-color="#1c1202"/></linearGradient>
                        <linearGradient id="cbDt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd166"/><stop offset="1" stop-color="#8a5c10"/></linearGradient>
                        <radialGradient id="cbDg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(255,209,102,.5)"/><stop offset="1" stop-color="rgba(255,209,102,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#120c03"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbDg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbD)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbDt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#241703"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#3a2608"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(255,209,102,.65)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#ffd166"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#120c03"/>
                </svg>
                <span class="iso_code">CG-03</span>
                <span class="iso_cnt">x{$boxLegendary}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Cofre legendario</span>
                <span class="nm">Multiplicador x7</span>
                <span class="fg">80–100% de tu producción por hora</span>
            </div>
        </form>

    </div>

    <h3 class="iso_sec_title">⚔️ Contenedores de Guerra WAR</h3>
    <div class="iso_grid">

        {* ─────── WAR: CONTENEDOR ESTÁNDAR ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-com">
            <input type="hidden" name="action" value="open_war_estandar">
            <button type="submit" class="iso_art" {if $boxWarEstandar <= 0}disabled{/if} title="Abrir Contenedor Estándar">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbE" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f3a5c"/><stop offset="1" stop-color="#081a2c"/></linearGradient>
                        <linearGradient id="cbEt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#0f3a5c"/></linearGradient>
                        <radialGradient id="cbEg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(125,211,252,.5)"/><stop offset="1" stop-color="rgba(125,211,252,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#08101d"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbEg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbE)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbEt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0d2537"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#12314a"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(125,211,252,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#7dd3fc"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#08101d"/>
                </svg>
                <span class="iso_code">CT-01</span>
                <span class="iso_cnt">x{$boxWarEstandar}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Contenedor estándar</span>
                <span class="nm">Caja de suministros</span>
                <span class="fg">Monedas de Guerra · cofres WAR · cartas</span>
            </div>
        </form>

        {* ─────── WAR: CONTENEDOR REFORZADO ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-epi">
            <input type="hidden" name="action" value="open_war_reforzado">
            <button type="submit" class="iso_art" {if $boxWarReforzado <= 0}disabled{/if} title="Abrir Contenedor Reforzado">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2470"/><stop offset="1" stop-color="#150a2e"/></linearGradient>
                        <linearGradient id="cbFt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#3b2470"/></linearGradient>
                        <radialGradient id="cbFg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(192,132,252,.5)"/><stop offset="1" stop-color="rgba(192,132,252,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#0c0720"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbFg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbF)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbFt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#1a0f3a"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#241452"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(192,132,252,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#c084fc"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0c0720"/>
                </svg>
                <span class="iso_code">CT-02</span>
                <span class="iso_cnt">x{$boxWarReforzado}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Contenedor reforzado</span>
                <span class="nm">Caja sellada</span>
                <span class="fg">Premios de guerra mejorados</span>
            </div>
        </form>

        {* ─────── WAR: CONTENEDOR DE TEMPORADA (solo con temporada activa) ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-leg">
            <input type="hidden" name="action" value="open_war_temporada">
            <button type="submit" class="iso_art" {if $boxWarTemporada <= 0 || !$warTemporadaActiva}disabled{/if} title="Abrir Contenedor de Temporada">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3406"/><stop offset="1" stop-color="#1c1202"/></linearGradient>
                        <linearGradient id="cbGt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd166"/><stop offset="1" stop-color="#8a5c10"/></linearGradient>
                        <radialGradient id="cbGg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(255,209,102,.5)"/><stop offset="1" stop-color="rgba(255,209,102,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#120c03"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbGg)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbG)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbGt)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#241703"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#3a2608"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(255,209,102,.65)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#ffd166"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#120c03"/>
                </svg>
                <span class="iso_code">CT-03</span>
                <span class="iso_cnt">x{$boxWarTemporada}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Contenedor de temporada</span>
                <span class="nm">Caja de guerra</span>
                <span class="fg">{if $warTemporadaActiva}Temporada activa: premios mejorados{else}Se abre solo con temporada WAR activa{/if}</span>
            </div>
        </form>

    </div>

    {* ═══════════════════════════════════════════════════════════════
       WAR 3D v4.2 — COFRES DE GUERRA (I-VII)
       Antes vivían en el espacio de batalla (tab cofres de la WAR);
       ahora SOLO se abren aquí, con el mismo estilo 3D y click.
       ═══════════════════════════════════════════════════════════════ *}
    <h3 class="iso_sec_title">🎁 Cofres de Guerra <small class="iso_sec_sub">(ganados en las guerras · click para abrir)</small></h3>
    <div class="iso_grid">
        {foreach $warChests as $c}
        <form method="post" action="game.php?page=containers" class="iso_card {if $c.tipo == 'VII'}k-leg{elseif $c.tipo == 'VI'}k-mit{elseif $c.tipo == 'V'}k-epi{elseif $c.tipo == 'IV'}k-rar{else}k-com{/if}">
            <input type="hidden" name="action" value="open_chest_{$c.tipo}">
            <button type="submit" class="iso_art" {if $c.total <= 0}disabled{/if} title="Abrir Cofre de Guerra {$c.tipo}">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbH{$c@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{if $c.tipo == 'VII'}#4a3406{elseif $c.tipo == 'VI'}#5c1a24{elseif $c.tipo == 'V'}#3b2470{elseif $c.tipo == 'IV'}#1c2a6e{else}#0f3a5c{/if}"/><stop offset="1" stop-color="{if $c.tipo == 'VII'}#1c1202{elseif $c.tipo == 'VI'}#1c060c{elseif $c.tipo == 'V'}#150a2e{elseif $c.tipo == 'IV'}#0a0f2e{else}#081a2c{/if}"/></linearGradient>
                        <linearGradient id="cbHt{$c@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{if $c.tipo == 'VII'}#ffd166{elseif $c.tipo == 'VI'}#fb7185{elseif $c.tipo == 'V'}#c084fc{elseif $c.tipo == 'IV'}#8f9dff{else}#7dd3fc{/if}"/><stop offset="1" stop-color="{if $c.tipo == 'VII'}#8a5c10{elseif $c.tipo == 'VI'}#5c1a24{elseif $c.tipo == 'V'}#3b2470{elseif $c.tipo == 'IV'}#1c2a6e{else}#0f3a5c{/if}"/></linearGradient>
                        <radialGradient id="cbHg{$c@index}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba({if $c.tipo == 'VII'}255,209,102{elseif $c.tipo == 'VI'}251,113,133{elseif $c.tipo == 'V'}192,132,252{elseif $c.tipo == 'IV'}143,157,255{else}125,211,252{/if},.5)"/><stop offset="1" stop-color="rgba({if $c.tipo == 'VII'}255,209,102{elseif $c.tipo == 'VI'}251,113,133{elseif $c.tipo == 'V'}192,132,252{elseif $c.tipo == 'IV'}143,157,255{else}125,211,252{/if},0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#0a0e1c"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbHg{$c@index})"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbH{$c@index})"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbHt{$c@index})"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0a1426"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#0f1b31"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba({if $c.tipo == 'VII'}255,209,102{elseif $c.tipo == 'VI'}251,113,133{elseif $c.tipo == 'V'}192,132,252{elseif $c.tipo == 'IV'}143,157,255{else}125,211,252{/if},.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="{if $c.tipo == 'VII'}#ffd166{elseif $c.tipo == 'VI'}#fb7185{elseif $c.tipo == 'V'}#c084fc{elseif $c.tipo == 'IV'}#8f9dff{else}#7dd3fc{/if}"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0a0e1c"/>
                </svg>
                <span class="iso_code">WAR-{$c.tipo}{if $c.rarro} ⭐{/if}</span>
                <span class="iso_cnt">x{$c.total}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Cofre {$c.tipo}</span>
                <span class="nm">{if $c.tipo == 'VII'}Legendario{elseif $c.tipo == 'VI'}Épico{elseif $c.tipo == 'V'}Raro{elseif $c.tipo == 'IV'}Poco común{else}Común{/if}</span>
                <span class="fg">Metal · cristal · deuterio según su tier</span>
            </div>
        </form>
        {/foreach}
    </div>

    <div class="cn_info_box" style="margin-top:10px;">
        <span class="info_title">📋 Contenido estimado por tier (metal / cristal / deuterio)</span>
        Cofre I: 10K / 5K / 1K · Cofre II: 50K / 25K / 5K · Cofre III: 200K / 100K / 20K ·
        Cofre IV: 1M / 500K / 100K · Cofre V: 5M / 2.5M / 500K · Cofre VI: 25M / 12M / 2.5M ·
        Cofre VII: 100M / 50M / 10M.
    </div>

    {* ============ v5.0 — COFRES CLIMÁTICOS ============ *}
    <div class="cn_climate_section_title">🌦️ Cofres Climáticos</div>

    <div class="cn_info_box" style="margin-bottom:14px;">
        <span class="info_title">⚡ ¿Qué hacen estos cofres?</span>
        Activan un <strong>buff de 24 horas</strong> que modifica los factores del clima en tus combates PvP.
        Solo <strong>1 buff activo por jugador</strong>: si activas otro, reemplaza al anterior.
        <strong>El buff se fija al lanzar la flota</strong> (si expira en vuelo, se sigue aplicando).
    </div>

    <div class="iso_grid iso_grid_clima">

        {* ─────── COFRE CLIMÁTICO MENOR ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-ver">
            <input type="hidden" name="action" value="activate_climate_minor">
            <button type="submit" class="iso_art" {if $boxClimateMinor <= 0}disabled{/if} title="Activar Estabilizador Menor">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbK1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d3a26"/><stop offset="1" stop-color="#06160f"/></linearGradient>
                        <linearGradient id="cbK1t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#0d3a26"/></linearGradient>
                        <radialGradient id="cbK1g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(74,255,136,.5)"/><stop offset="1" stop-color="rgba(74,255,136,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#071510"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbK1g)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbK1)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbK1t)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0a2a1c"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#0e3325"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(74,255,136,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#4aff88"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#071510"/>
                </svg>
                <span class="iso_code">CL-01</span>
                <span class="iso_cnt">x{$boxClimateMinor}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Estabilizador menor</span>
                <span class="nm">Reduce factores negativos a la mitad</span>
                <span class="fg">Buff de 24 h · click para activar</span>
            </div>
        </form>

        {* ─────── COFRE CLIMÁTICO MAYOR ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-cya">
            <input type="hidden" name="action" value="activate_climate_major">
            <button type="submit" class="iso_art" {if $boxClimateMajor <= 0}disabled{/if} title="Activar Estabilizador Mayor">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbK2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e7490"/><stop offset="1" stop-color="#061620"/></linearGradient>
                        <linearGradient id="cbK2t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#0e7490"/></linearGradient>
                        <radialGradient id="cbK2g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(34,211,238,.5)"/><stop offset="1" stop-color="rgba(34,211,238,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#061620"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbK2g)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbK2)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbK2t)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0a2430"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#0e2f3f"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(34,211,238,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#22d3ee"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#061620"/>
                </svg>
                <span class="iso_code">CL-02</span>
                <span class="iso_cnt">x{$boxClimateMajor}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Estabilizador mayor</span>
                <span class="nm">Neutraliza TODOS los factores negativos</span>
                <span class="fg">Buff de 24 h · click para activar</span>
            </div>
        </form>

        {* ─────── COFRE CLIMÁTICO DOMINIO ─────── *}
        <form method="post" action="game.php?page=containers" class="iso_card k-vio">
            <input type="hidden" name="action" value="activate_climate_dominion">
            <button type="submit" class="iso_art" {if $boxClimateDominion <= 0}disabled{/if} title="Activar Dominio Climático">
                <svg viewBox="0 0 100 78" aria-hidden="true">
                    <defs>
                        <linearGradient id="cbK3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a2a8a"/><stop offset="1" stop-color="#12081f"/></linearGradient>
                        <linearGradient id="cbK3t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a78bfa"/><stop offset="1" stop-color="#4a2a8a"/></linearGradient>
                        <radialGradient id="cbK3g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="rgba(167,139,250,.5)"/><stop offset="1" stop-color="rgba(167,139,250,0)"/></radialGradient>
                    </defs>
                    <rect width="100" height="78" fill="#0e0722"/>
                    <ellipse cx="50" cy="66" rx="34" ry="8" fill="url(#cbK3g)"/>
                    <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#cbK3)"/>
                    <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#cbK3t)"/>
                    <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#1c1035"/>
                    <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#26154a"/>
                    <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(167,139,250,.6)" stroke-width="1.6" fill="none"/>
                    <rect x="43" y="38" width="14" height="10" rx="2" fill="#a78bfa"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0e0722"/>
                </svg>
                <span class="iso_code">CL-03</span>
                <span class="iso_cnt">x{$boxClimateDominion}</span>
            </button>
            <div class="iso_body">
                <span class="lv">Dominio climático</span>
                <span class="nm">Convierte los negativos en positivos (+15%)</span>
                <span class="fg">Buff de 24 h · click para activar</span>
            </div>
        </form>

    </div>

    {* ============ PROBABILIDADES (ACTUALIZADAS) ============ *}
    <div class="cn_rates">
        <h3>🎲 Probabilidades por rareza</h3>
        <div class="cn_rates_grid">
            <div class="cn_rate_card common">
                <div class="rate_label">Común</div>
                <div class="rate_pct">52.00%</div>
                <div class="rate_sub">20–40% prod/h</div>
            </div>
            <div class="cn_rate_card rare">
                <div class="rate_label">Raro</div>
                <div class="rate_pct">24.80%</div>
                <div class="rate_sub">40–60% prod/h</div>
            </div>
            <div class="cn_rate_card epic">
                <div class="rate_label">Épico</div>
                <div class="rate_pct">16.23%</div>
                <div class="rate_sub">60–80% prod/h</div>
            </div>
            <div class="cn_rate_card mythic">
                <div class="rate_label">Mítico</div>
                <div class="rate_pct">6.98%</div>
                <div class="rate_sub">80–100% prod/h</div>
            </div>
        </div>
    </div>

    {* ============ HISTORIAL ============ *}
    <div class="cn_history">
        <h3>📜 Últimas aperturas</h3>

        {if $history}
            {foreach $history as $h}
                <div class="cn_hist_row rarity-{$h.loot_rarity}">
                    <span class="hist_icon">{$h.loot_icon}</span>
                    <span class="hist_name">{$h.loot_name}</span>
                    <span class="hist_value">+{$h.loot_value}</span>
                    <span class="hist_date">{$h.opened_at|date_format:"%d/%m %H:%M"}</span>
                </div>
            {/foreach}
        {else}
            <div class="cn_empty">Aún no has abierto ningún contenedor.</div>
        {/if}
    </div>

</div>

{* ============ v5.0 — TIMER JS DEL BUFF ============ *}
<script>
(function() {
    var timerEl = document.getElementById('cnBuffTimer');
    if (!timerEl) return;

    var expiresAt = parseInt(timerEl.getAttribute('data-expires'), 10);
    if (isNaN(expiresAt) || expiresAt <= 0) return;

    // El "now" del servidor llega como timestamp Unix.
    // Calculamos el desfase para que la cuenta atrás sea consistente
    // aunque el reloj del navegador no esté sincronizado.
    var serverNow = parseInt(timerEl.getAttribute('data-now'), 10);
    if (isNaN(serverNow) || serverNow <= 0) {
        serverNow = Math.floor(Date.now() / 1000);
    }
    var clientNow = Math.floor(Date.now() / 1000);
    var clockOffset = serverNow - clientNow; // segundos que hay que sumar al reloj del cliente

    function pad(n) {
        return n < 10 ? '0' + n : '' + n;
    }

    function updateTimer() {
        var now = Math.floor(Date.now() / 1000) + clockOffset;
        var diff = expiresAt - now;

        if (diff <= 0) {
            timerEl.textContent = '❌ Expirado';
            timerEl.classList.add('urgent');
            // Recargar para que PHP actualice el estado (quitar el banner)
            setTimeout(function() { window.location.reload(); }, 1500);
            return;
        }

        var h = Math.floor(diff / 3600);
        var m = Math.floor((diff % 3600) / 60);
        var s = diff % 60;

        timerEl.textContent = pad(h) + 'h ' + pad(m) + 'm ' + pad(s) + 's';

        // Últimos 5 minutos → urgente (parpadea en rojo)
        if (diff <= 300) {
            timerEl.classList.add('urgent');
        } else {
            timerEl.classList.remove('urgent');
        }
    }

    updateTimer();
    setInterval(updateTimer, 1000);
})();
</script>

{* ===== WAR 3D: capa visual 3D del sistema de contenedores ===== *}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
{literal}
<style>
/* Contenedores con acabado 3D (paneles de cristal + neon) */
#content .cn_box_container {
    border: 1px solid rgba(94,180,255,.3) !important;
    border-radius: 16px !important;
    background: linear-gradient(180deg, rgba(22,40,70,.85), rgba(12,22,42,.92)) !important;
    box-shadow: 0 10px 26px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.08) !important;
    transition: transform .15s ease, box-shadow .15s ease;
}
#content .cn_box_container:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 34px rgba(0,0,0,.6), 0 0 18px rgba(80,180,255,.35), inset 0 1px 0 rgba(255,255,255,.1) !important;
}
#content .cn_box_container .cn_box_icon {
    filter: drop-shadow(0 6px 10px rgba(0,0,0,.55));
    font-size: 40px;
}
/* Contenedores nuevos WAR: acento dorado */
#content .cn_box_container.cn_war_box {
    border-color: rgba(255,215,110,.55) !important;
    background: linear-gradient(180deg, rgba(70,55,15,.55), rgba(30,22,8,.85)) !important;
}
#content .cn_box_container.cn_war_box .cn_open_btn {
    border-color: rgba(255,215,110,.7);
    background: linear-gradient(180deg, rgba(190,140,30,.6), rgba(120,80,15,.7));
    box-shadow: 0 0 12px rgba(255,190,60,.4);
}
#content .cn_box_container.cn_war_box .cn_open_btn:disabled {
    filter: grayscale(.6);
    opacity: .5;
}
@media (max-width: 768px) {
    #content .cn_box_container .cn_box_icon { font-size: 32px; }
    #content .cn_box_container { border-radius: 12px !important; }
}
</style>
{/literal}

{* ═══════════════════════════════════════════════════════════════
   WAR 3D v4.2 — CSS de las tarjetas isométricas (mockup WAR v4)
   El ARTE es el botón: click en el contenedor = abrir. Sin botones.
   ═══════════════════════════════════════════════════════════════ *}
{literal}
<style>
.iso_sec_title {
    color: #eaf2ff; text-transform: uppercase; letter-spacing: .18em;
    font-weight: 900; font-size: 14px; margin: 26px 0 12px 0;
    display: flex; align-items: center; gap: 12px;
    background: linear-gradient(90deg, #00f0ff, #8b5cf6);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.iso_sec_title::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(0,240,255,.35), transparent); }
.iso_sec_sub { font-size: 10.5px; letter-spacing: .05em; text-transform: none; color: #8fa3c8; -webkit-text-fill-color: #8fa3c8; }

.iso_grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(168px, 1fr));
    gap: 14px;
}
.iso_grid_clima { grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); }

.iso_card {
    border-radius: 16px; padding: 10px;
    background: linear-gradient(160deg, #161b3a, #0c1026);
    border: 2px solid; display: flex; flex-direction: column;
    transition: transform .25s ease, box-shadow .25s ease;
    transform-style: preserve-3d;
    box-shadow: 0 16px 30px rgba(0, 0, 0, .55);
}
.iso_card:hover { transform: rotateX(-5deg) rotateY(6deg) translateY(-3px); box-shadow: 0 22px 40px rgba(0,0,0,.6); }

/* El ARTE es el botón de apertura */
button.iso_art {
    position: relative; border-radius: 10px; overflow: hidden;
    height: 118px; padding: 0 !important; border: 0 !important;
    background: none !important; cursor: pointer; display: block; width: 100%;
    transition: transform .2s ease, filter .2s ease;
}
button.iso_art svg { width: 100%; height: 100%; display: block; }
button.iso_art:after {
    content: ""; position: absolute; inset: 0; border-radius: 10px;
    background: radial-gradient(120% 100% at 50% 38%, transparent 52%, rgba(0,0,0,.55) 100%);
}
button.iso_art:hover:not(:disabled) { transform: scale(1.03); }
button.iso_art:focus-visible { outline: 2px solid #00f0ff; outline-offset: 2px; }
button.iso_art:disabled { cursor: not-allowed; filter: grayscale(.65); opacity: .55; transform: none !important; }
.iso_card.k-leg button.iso_art:not(:disabled):before {
    content: ""; position: absolute; inset: 0; z-index: 1; pointer-events: none;
    background: linear-gradient(115deg, transparent 30%, rgba(255,235,180,.22) 45%, transparent 60%);
}

.iso_code {
    position: absolute; top: 6px; left: 6px; z-index: 2;
    font-size: 10px; font-weight: 900; letter-spacing: .08em;
    background: rgba(5,8,20,.8); color: #bfe9ff;
    padding: 2px 7px; border-radius: 6px; font-variant-numeric: tabular-nums;
}
.iso_cnt {
    position: absolute; top: 6px; right: 6px; z-index: 2;
    font-size: 11px; font-weight: 900; font-variant-numeric: tabular-nums;
    background: linear-gradient(90deg, #00f0ff, #57e6ff); color: #031018;
    padding: 2px 8px; border-radius: 999px;
}
.iso_card button.iso_art:disabled ~ .iso_body .iso_none,
.iso_card .iso_body .fg { color: #8fa3c8; }

.iso_body { padding: 8px 4px 2px; display: flex; flex-direction: column; gap: 3px; }
.iso_body .lv { font-size: 10.5px; font-weight: 900; letter-spacing: .1em; text-transform: uppercase; color: inherit; }
.iso_body .nm { font-weight: 800; font-size: clamp(12.5px, 2.9vw, 14px); color: #eaf2ff; }
.iso_body .fg { font-size: clamp(10.5px, 2.4vw, 11.5px); color: #8fa3c8; }

/* Colores por rareza (mockup WAR v4) */
.iso_card.k-com { border-color: #7dd3fc; } .iso_card.k-com .lv { color: #7dd3fc; }
.iso_card.k-rar { border-color: #8f9dff; } .iso_card.k-rar .lv { color: #8f9dff; }
.iso_card.k-epi { border-color: #c084fc; } .iso_card.k-epi .lv { color: #c084fc; text-shadow: 0 0 12px rgba(192,132,252,.5); }
.iso_card.k-leg { border-color: #ffd166; } .iso_card.k-leg .lv { color: #ffd166; text-shadow: 0 0 12px rgba(255,209,102,.5); }
.iso_card.k-mit { border-color: #fb7185; } .iso_card.k-mit .lv { color: #fb7185; text-shadow: 0 0 12px rgba(251,113,133,.5); }
.iso_card.k-ver { border-color: #4aff88; } .iso_card.k-ver .lv { color: #4aff88; }
.iso_card.k-cya { border-color: #22d3ee; } .iso_card.k-cya .lv { color: #22d3ee; }
.iso_card.k-vio { border-color: #a78bfa; } .iso_card.k-vio .lv { color: #a78bfa; }

@media (max-width: 520px) {
    .iso_grid { grid-template-columns: repeat(2, 1fr); gap: 10px; }
    button.iso_art { height: 96px; }
}
@media (prefers-reduced-motion: reduce) {
    .iso_card:hover { transform: none; }
}
</style>
{/literal}

{/block}