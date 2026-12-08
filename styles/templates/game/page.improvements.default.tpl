{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{* ============================================================
   ASTROIO v2.4.26 - MEJORAS DE NAVES: REDESIGN COMPLETO
   - 10 ranuras de equipacion (antes 4)
   - Panel de unidad estilo nuevo (fuego rapido + estadisticas)
   - Fila de Slots + Stock de Mejoras con Desinstalar todo
   - Botones COMPRAR y VENDER
   - Desequipar conserva la durabilidad y permite re-equipar
   - Vender funciona aunque la mejora este equipada (mismo precio)
   ============================================================ *}
{literal}
<style>
:root {
    --imp-bg:        rgba(8, 13, 26, 0.62);
    --imp-bg-strong: rgba(11, 16, 30, 0.85);
    --imp-card:      rgba(13, 20, 36, 0.78);
    --imp-border:    #22334d;
    --imp-border-soft: #1d2b45;
    --imp-text:      #cdd6e4;
    --imp-muted:     #8fa3bd;
    --imp-white:     #e8eefc;
    --imp-cyan:      #3fa9f5;
    --imp-green:     #4ade80;
    --imp-gold:      #fbbf24;
    --imp-red:       #f87171;
}

.astroimp2_container {
    max-width: 1180px;
    margin: 0 auto;
    padding: 12px;
    color: var(--imp-text);
    font-size: 12px;
    text-align: left;
}

/* ── TITULO ── */
.astroimp2_title {
    display: block;
    text-transform: uppercase;
    color: var(--imp-gold);
    border-bottom: 1px solid rgba(251, 191, 36, 0.3);
    padding: 12px 18px;
    margin-bottom: 12px;
    font-size: 14px;
    letter-spacing: 1.2px;
    font-weight: 700;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(120, 53, 15, 0.55), rgba(180, 83, 9, 0.55));
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
}
.astroimp2_title .imp_back {
    float: right;
    color: var(--imp-gold);
    text-decoration: none;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
}
.astroimp2_title .imp_back:hover { color: #fff; text-shadow: 0 0 10px rgba(251, 191, 36, 0.9); }
.astroimp2_title .imp_info {
    display: inline-block;
    margin-left: 10px;
    padding: 3px 9px;
    background: rgba(0, 224, 255, 0.1);
    border: 1px solid rgba(0, 224, 255, 0.4);
    border-radius: 4px;
    color: #00e0ff;
    font-size: 10px;
    font-weight: 700;
    text-decoration: none;
}
.astroimp2_title .imp_info:hover { background: rgba(0, 224, 255, 0.28); color: #fff; box-shadow: 0 0 10px rgba(0, 224, 255, 0.5); }

/* ── MENSAJES ── */
.astroimp2_msg { padding: 9px 14px; border-radius: 8px; margin-bottom: 10px; font-weight: 600; }
.astroimp2_msg.ok  { background: rgba(74, 222, 128, 0.08); border: 1px solid rgba(74, 222, 128, 0.4);  color: #bbf7d0; }
.astroimp2_msg.err { background: rgba(239, 68, 68, 0.1);  border: 1px solid rgba(239, 68, 68, 0.45); color: #fecaca; }

/* ── PESTAÑAS ── */
.imp_tabs { display: flex; gap: 8px; margin: 4px 0 12px; flex-wrap: wrap; }
.imp_tabs a {
    padding: 7px 20px;
    border-radius: 7px;
    border: 1px solid var(--imp-border);
    background: var(--imp-card);
    color: var(--imp-muted);
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    text-decoration: none;
    transition: 0.15s ease;
}
.imp_tabs a:hover { color: #fff; border-color: var(--imp-cyan); }
.imp_tabs a.active {
    border-color: var(--imp-cyan);
    color: #fff;
    background: rgba(63, 169, 245, 0.14);
    box-shadow: 0 0 10px rgba(63, 169, 245, 0.28);
}

/* ══════════ PANEL DE UNIDAD (estilo nuevo) ══════════ */
.upanel {
    display: flex;
    gap: 18px;
    background: var(--imp-bg);
    border: 1px solid var(--imp-border-soft);
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 10px;
}
.upanel_left { width: 200px; min-width: 200px; text-align: center; }
.upanel_img img {
    width: 100%;
    max-width: 195px;
    border-radius: 8px;
    box-shadow: 0 0 24px rgba(0, 120, 220, 0.35);
}
.upanel_sel { margin-top: 10px; width: 100%; font-size: 11px; }
.upanel_right { flex: 1; min-width: 0; font-size: 12.5px; }
.upanel_cat { color: var(--imp-white); font-weight: 800; font-size: 13.5px; margin-bottom: 6px; letter-spacing: 0.4px; }
.upanel_cat .catbadge {
    display: inline-block;
    margin-left: 8px;
    font-size: 9.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 10px;
    letter-spacing: 0.6px;
    vertical-align: middle;
}
.catbadge.ship    { background: rgba(63, 169, 245, 0.15); border: 1px solid rgba(63, 169, 245, 0.5);  color: #7cc7ff; }
.catbadge.defense { background: rgba(74, 222, 128, 0.12); border: 1px solid rgba(74, 222, 128, 0.45); color: #86efac; }

.upanel_rf { margin-bottom: 8px; }
.rf_line { padding: 0.5px 0; color: var(--imp-text); }
.rf_n_to   { color: var(--imp-green); font-weight: 700; }
.rf_n_from { color: var(--imp-red);   font-weight: 700; }

.upanel_stats { margin-top: 6px; border-top: 1px solid var(--imp-border-soft); padding-top: 8px; }
.engine_label { color: var(--imp-white); font-weight: 700; text-align: right; padding: 1px 0 5px; font-size: 12.5px; }
.stat_row { display: flex; justify-content: space-between; padding: 2.5px 0; gap: 14px; }
.stat_l { color: var(--imp-muted); }
.stat_v { color: var(--imp-white); font-weight: 700; white-space: nowrap; }

/* ── BONIFICACIONES ── */
.bonchips { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 4px; }
.bonchip {
    border: 1px solid var(--imp-border);
    background: var(--imp-card);
    color: var(--imp-muted);
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 11px;
}
.bonchip b { color: var(--imp-green); }

/* ══════════ SLOTS (10 RANURAS) ══════════ */
.slots_label {
    text-align: center;
    color: var(--imp-muted);
    font-size: 11.5px;
    letter-spacing: 1px;
    margin: 16px 0 8px;
}
.slots_row { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
.slot2 {
    width: 54px;
    height: 54px;
    position: relative;
    background: #0c1424;
    border: 1px solid var(--imp-border);
    border-radius: 6px;
    cursor: pointer;
    transition: 0.15s ease;
    box-sizing: border-box;
}
.slot2.empty {
    background-image:
        linear-gradient(rgba(96, 140, 200, 0.16) 1px, transparent 1px),
        linear-gradient(90deg, rgba(96, 140, 200, 0.16) 1px, transparent 1px);
    background-size: 25% 25%;
}
.slot2.filled { background: #0e1830; }
.slot2:hover { border-color: var(--imp-cyan); box-shadow: 0 0 10px rgba(63, 169, 245, 0.4); }
.slot2 > img {
    position: absolute;
    left: 8px; top: 8px;
    width: 38px; height: 38px;
    object-fit: contain;
    filter: drop-shadow(0 0 5px rgba(0, 200, 255, 0.35));
    pointer-events: none;
}
.slot2_badge {
    position: absolute;
    right: 1px; bottom: 0;
    font-size: 10.5px;
    font-weight: 800;
    font-style: italic;
    color: #9fd6ff;
    text-shadow: 0 0 3px #000, 0 0 3px #000, 1px 1px 0 #000;
    pointer-events: none;
}
.slot2_num {
    position: absolute;
    left: 3px; top: 1px;
    font-size: 9px;
    color: #516179;
    pointer-events: none;
}
.slot2_qty {
    position: absolute;
    left: 2px; bottom: 0;
    font-size: 10px;
    color: var(--imp-gold);
    font-weight: 800;
    text-shadow: 0 0 3px #000, 1px 1px 0 #000;
    pointer-events: none;
}
.slot_hint {
    color: var(--imp-muted);
    font-size: 11px;
    margin-left: 8px;
    cursor: pointer;
    text-decoration: underline;
    letter-spacing: 0.4px;
}
.slot_hint:hover { color: #fff; }

/* ══════════ STOCK DE MEJORAS ══════════ */
.stockbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    background: #111b2e;
    border: 1px solid var(--imp-border);
    border-radius: 6px 6px 0 0;
    padding: 7px 14px;
    margin-top: 18px;
    flex-wrap: wrap;
}
.stockbar_title { color: var(--imp-white); font-weight: 700; font-size: 12.5px; letter-spacing: 0.4px; }
.stockbar_title .cnt { color: var(--imp-muted); font-weight: 500; }
.stockbar_actions { display: flex; gap: 8px; flex-wrap: wrap; }
.imp_bar_btn {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 5px;
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    text-decoration: none;
    cursor: pointer;
    transition: 0.15s ease;
}
.imp_bar_btn.buy { background: rgba(74, 222, 128, 0.08); border: 1px solid var(--imp-green); color: var(--imp-green); }
.imp_bar_btn.buy:hover { background: rgba(74, 222, 128, 0.22); box-shadow: 0 0 10px rgba(74, 222, 128, 0.4); color: #fff; }
.imp_bar_btn.sell { background: rgba(251, 191, 36, 0.08); border: 1px solid var(--imp-gold); color: var(--imp-gold); }
.imp_bar_btn.sell:hover { background: rgba(251, 191, 36, 0.22); box-shadow: 0 0 10px rgba(251, 191, 36, 0.4); color: #fff; }
.imp_bar_btn.uninstall { background: rgba(251, 191, 36, 0.08); border: 1px solid var(--imp-gold); color: var(--imp-gold); }
.imp_bar_btn.uninstall:hover { background: rgba(251, 191, 36, 0.22); box-shadow: 0 0 10px rgba(251, 191, 36, 0.4); color: #fff; }
.imp_inline_form { display: inline; margin: 0; padding: 0; }

.stockgrid {
    display: grid;
    grid-template-columns: repeat(10, 1fr);
    gap: 6px;
    background: var(--imp-bg);
    border: 1px solid var(--imp-border);
    border-top: none;
    border-radius: 0 0 6px 6px;
    padding: 8px;
}
.stockgrid .slot2 { width: auto; height: 52px; }

/* ══════════ TIENDA (COMPRAR) ══════════ */
.imp_filters { display: flex; gap: 8px; margin: 4px 0 12px; flex-wrap: wrap; }
.imp_filters a {
    padding: 5px 14px;
    border-radius: 16px;
    border: 1px solid var(--imp-border);
    background: var(--imp-card);
    color: var(--imp-muted);
    font-size: 10.5px;
    font-weight: 700;
    text-decoration: none;
    text-transform: uppercase;
}
.imp_filters a.active { border-color: var(--imp-gold); color: var(--imp-gold); background: rgba(251, 191, 36, 0.1); }
.shopgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(155px, 1fr)); gap: 10px; }
.shopcard {
    background: var(--imp-card);
    border: 1px solid var(--imp-border);
    border-radius: 8px;
    padding: 12px 10px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    transition: 0.15s ease;
}
.shopcard:hover { border-color: var(--imp-cyan); box-shadow: 0 0 12px rgba(63, 169, 245, 0.25); }
.shopcard img { width: 52px; height: 52px; object-fit: contain; filter: drop-shadow(0 0 6px rgba(0, 200, 255, 0.3)); }
.shopcard .imp_name { color: var(--imp-white); font-weight: 700; font-size: 11.5px; }
.shopcard .imp_lvl { color: var(--imp-gold); font-size: 10.5px; }
.shopcard .imp_spec { color: var(--imp-green); font-size: 10px; min-height: 24px; }
.shopcard .imp_price { color: var(--imp-gold); font-weight: 800; font-size: 12px; }
.imp_btn {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.4px;
    cursor: pointer;
    text-decoration: none;
    border: 1px solid;
    transition: 0.15s ease;
    background: transparent;
}
.imp_btn.buy { border-color: var(--imp-green); color: var(--imp-green); background: rgba(74, 222, 128, 0.08); }
.imp_btn.buy:hover { background: rgba(74, 222, 128, 0.25); color: #fff; box-shadow: 0 0 10px rgba(74, 222, 128, 0.4); }
.imp_btn.sell { border-color: var(--imp-gold); color: var(--imp-gold); background: rgba(251, 191, 36, 0.08); }
.imp_btn.sell:hover { background: rgba(251, 191, 36, 0.25); color: #fff; box-shadow: 0 0 10px rgba(251, 191, 36, 0.4); }
.imp_btn.fuse { border-color: #8b5cf6; color: #c4b5fd; background: rgba(139, 92, 246, 0.08); }
.imp_btn.fuse:hover { background: rgba(139, 92, 246, 0.25); color: #fff; box-shadow: 0 0 10px rgba(139, 92, 246, 0.4); }
.imp_btn.uneq { border-color: var(--imp-cyan); color: #7cc7ff; background: rgba(63, 169, 245, 0.08); }
.imp_btn.uneq:hover { background: rgba(63, 169, 245, 0.25); color: #fff; box-shadow: 0 0 10px rgba(63, 169, 245, 0.4); }

.imp_mo_bar {
    background: var(--imp-card);
    border: 1px solid var(--imp-border);
    border-radius: 8px;
    padding: 8px 14px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    color: var(--imp-muted);
}
.imp_mo_bar b { color: var(--imp-gold); }

/* ══════════ VENDER ══════════ */
.sellnote {
    background: rgba(63, 169, 245, 0.06);
    border: 1px solid rgba(63, 169, 245, 0.35);
    border-radius: 8px;
    padding: 9px 14px;
    margin-bottom: 12px;
    color: #bae0ff;
    font-size: 11.5px;
}
.sellgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; }
.sellcard {
    background: var(--imp-card);
    border: 1px solid var(--imp-border);
    border-radius: 8px;
    padding: 12px 10px;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
}
.sellcard img { width: 52px; height: 52px; object-fit: contain; filter: drop-shadow(0 0 6px rgba(0, 200, 255, 0.3)); }
.sellcard .imp_name { color: var(--imp-white); font-weight: 700; font-size: 11.5px; }
.sellcard .imp_spec { color: var(--imp-green); font-size: 10px; min-height: 24px; }
.imp_qty { width: 64px; padding: 5px 6px; border-radius: 5px; border: 1px solid var(--imp-border); background: rgba(0,0,0,0.5); color: #fff; font-size: 11px; }
.imp_row_form { display: flex; gap: 6px; align-items: center; justify-content: center; flex-wrap: wrap; margin-top: 4px; }

/* ══════════ MODALES ══════════ */
.imp_modal {
    display: none;
    position: fixed;
    z-index: 9999;
    left: 0; top: 0;
    width: 100%; height: 100%;
    background: rgba(0, 0, 0, 0.78);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
}
.imp_modal_box {
    width: min(460px, 94vw);
    max-height: 82vh;
    overflow-y: auto;
    background: #0e1728;
    border: 1px solid #2c4266;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 7% auto;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.65);
    color: var(--imp-text);
    font-size: 12px;
    position: relative;
}
.imp_modal_close {
    position: absolute;
    right: 10px; top: 6px;
    color: var(--imp-muted);
    font-size: 22px;
    cursor: pointer;
    line-height: 1;
}
.imp_modal_close:hover { color: #fff; }
.imp_m_head { display: flex; gap: 12px; align-items: center; margin-bottom: 8px; padding-right: 20px; }
.imp_m_head img { width: 54px; height: 54px; object-fit: contain; filter: drop-shadow(0 0 6px rgba(0, 200, 255, 0.35)); }
.imp_m_title { color: #fff; font-weight: 800; font-size: 13.5px; }
.imp_m_roman {
    display: inline-block;
    background: linear-gradient(180deg, #0066cc, #0099ff);
    border: 1px solid #00e0ff;
    color: #fff;
    font-size: 9px;
    font-weight: 800;
    padding: 1px 6px;
    border-radius: 7px;
    vertical-align: middle;
    margin-left: 4px;
}
.imp_m_sub { color: var(--imp-muted); font-size: 11px; margin-top: 2px; }
.imp_m_sub b { color: var(--imp-gold); }
.imp_tip {
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid var(--imp-border);
    border-radius: 6px;
    padding: 8px 10px;
    margin: 8px 0;
    color: var(--imp-green);
    font-size: 11.5px;
}
.imp_m_label {
    color: var(--imp-muted);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin: 12px 0 5px;
    border-bottom: 1px solid var(--imp-border-soft);
    padding-bottom: 3px;
}
.imp_slotbtns { display: flex; flex-wrap: wrap; gap: 5px; }
.imp_slotbtn {
    width: 36px; height: 36px;
    border-radius: 6px;
    border: 1px solid var(--imp-border);
    background: #0c1424;
    color: #9fd6ff;
    font-weight: 800;
    font-size: 12px;
    cursor: pointer;
    transition: 0.12s ease;
    padding: 0;
}
.imp_slotbtn.free { border-color: rgba(74, 222, 128, 0.5); color: var(--imp-green); }
.imp_slotbtn.free:hover { background: rgba(74, 222, 128, 0.2); box-shadow: 0 0 8px rgba(74, 222, 128, 0.4); }
.imp_slotbtn.up { border-color: rgba(251, 191, 36, 0.55); color: var(--imp-gold); font-size: 10px; }
.imp_slotbtn.up:hover { background: rgba(251, 191, 36, 0.2); box-shadow: 0 0 8px rgba(251, 191, 36, 0.4); }
.imp_slotbtn.off { opacity: 0.35; cursor: not-allowed; border-style: dashed; }
.imp_m_note { color: var(--imp-muted); font-size: 10.5px; margin-top: 10px; font-style: italic; }
.imp_pick_row {
    display: flex;
    gap: 10px;
    align-items: center;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid var(--imp-border-soft);
    border-radius: 7px;
    padding: 7px 10px;
    margin-bottom: 6px;
}
.imp_pick_row img { width: 40px; height: 40px; object-fit: contain; }
.imp_pick_info { flex: 1; min-width: 0; }
.imp_pick_name { color: #fff; font-weight: 700; font-size: 11.5px; }
.imp_m_sub2 { color: var(--imp-muted); font-size: 10px; }

/* ── MODAL DE INFORMACIÓN ── */
#infoModal { display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.78); }
.imp_info_content {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    margin: 7% auto;
    padding: 20px 25px;
    border: 1px solid var(--imp-gold);
    border-radius: 12px;
    width: min(560px, 92vw);
    max-height: 80vh;
    overflow-y: auto;
    color: var(--imp-text);
    position: relative;
}
.imp_info_content h2 { color: var(--imp-gold); font-size: 16px; margin: 0 0 12px; }
.imp_info_content ul { list-style: none; padding: 0; margin: 0; }
.imp_info_content li { padding: 7px 0; border-bottom: 1px solid rgba(30, 41, 59, 0.7); font-size: 11.5px; }
.imp_info_content li strong { display: block; color: #fff; margin-bottom: 2px; }

/* ── RESPONSIVE ── */
@media (max-width: 860px) {
    .stockgrid { grid-template-columns: repeat(5, 1fr); }
}
@media (max-width: 640px) {
    .upanel { flex-direction: column; }
    .upanel_left { width: 100%; min-width: 0; }
    .upanel_img img { max-width: 230px; }
    .stockgrid { grid-template-columns: repeat(5, 1fr); }
    .slot2 { width: 46px; height: 46px; }
    .slot2 > img { left: 6px; top: 6px; width: 34px; height: 34px; }
    .slots_row { justify-content: center; }
    .stockbar { justify-content: center; }
}
</style>
{/literal}

<div class="astroimp2_container">

    <div class="astroimp2_title">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/></svg> MEJORAS &mdash; {$unit_name}
        <a href="javascript:void(0);" onclick="document.getElementById('infoModal').style.display='block';" class="imp_info"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 11v5"/><path d="M12 8h.01"/></svg> INFO</a>
        <a href="game.php?page=hangar" class="imp_back"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> Volver al Hangar</a>
    </div>

    {* ── MENSAJES ── *}
    {if $msg_success}<div class="astroimp2_msg ok">{$msg_success}</div>{/if}
    {if $msg_error}<div class="astroimp2_msg err">{$msg_error}</div>{/if}

    {if $tab == 'equipar'}

        <!-- ════════ PANEL DE LA UNIDAD (estilo nuevo) ════════ -->
        <div class="upanel">
            <div class="upanel_left">
                <div class="upanel_img">
                    <img src="styles/theme/gow/gebaeude/{$unit_id}.gif" alt="{$unit_name}" onerror="this.style.display='none';">
                </div>
                <select class="upanel_sel" onchange="if(this.value) window.location.href='game.php?page=improvements&unit_id='+this.value;">
                    <option value="">-- Seleccionar unidad --</option>
                    <optgroup label="Naves">
                        {foreach $selector as $s}
                            {if $s.cat == 'ship'}
                                <option value="{$s.id}" {if $s.id == $unit_id}selected{/if}>{$s.name}</option>
                            {/if}
                        {/foreach}
                    </optgroup>
                    <optgroup label="Defensas">
                        {foreach $selector as $s}
                            {if $s.cat == 'defense'}
                                <option value="{$s.id}" {if $s.id == $unit_id}selected{/if}>{$s.name}</option>
                            {/if}
                        {/foreach}
                    </optgroup>
                </select>
            </div>
            <div class="upanel_right">
                <div class="upanel_cat">
                    {$unit_name}
                    <span class="catbadge {if $category == 'ship'}ship{else}defense{/if}">{if $category == 'ship'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> NAVE{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> DEFENSA{/if}</span>
                </div>

                {if $unit_info.rf_to || $unit_info.rf_from}
                <div class="upanel_rf">
                    {foreach $unit_info.rf_to as $rid => $shots}
                        <div class="rf_line">{$LNG.in_rf_again} <span class="rf_name">{$LNG.tech[$rid]}</span>: <span class="rf_n_to">{$shots}</span></div>
                    {/foreach}
                    {foreach $unit_info.rf_from as $rid => $shots}
                        <div class="rf_line">{$LNG.in_rf_from} <span class="rf_name">{$LNG.tech[$rid]}</span>: <span class="rf_n_from">{$shots}</span></div>
                    {/foreach}
                </div>
                {/if}

                <div class="upanel_stats">
                    {if $unit_info.engine_tech}
                        <div class="engine_label">{$LNG.tech[$unit_info.engine_tech]}</div>
                    {/if}
                    <div class="stat_row"><span class="stat_l"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/><path d="M5 12h14"/></svg> {$LNG.in_struct_pt}</span><span class="stat_v">{$unit_info.structure|number_format:0:",":"."}</span></div>
                    <div class="stat_row"><span class="stat_l"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> {$LNG.in_attack_pt}</span><span class="stat_v">{$unit_info.attack|number_format:0:",":"."}</span></div>
                    <div class="stat_row"><span class="stat_l"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#3b82f6"/></svg> {$LNG.in_shield_pt}</span><span class="stat_v">{$unit_info.shield|number_format:0:",":"."}</span></div>
                    {if $category == 'ship'}
                        <div class="stat_row"><span class="stat_l"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> {$LNG.in_capacity}</span><span class="stat_v">{$unit_info.capacity|number_format:0:",":"."}</span></div>
                        <div class="stat_row"><span class="stat_l"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> {$LNG.in_base_speed}</span><span class="stat_v">{$unit_info.speed|number_format:0:",":"."}</span></div>
                        <div class="stat_row"><span class="stat_l"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16"/><path d="M2 21h12"/><path d="M14 9h2a2 2 0 0 1 2 2v7a2 2 0 0 0 2 2 2 2 0 0 0 2-2v-9l-3-3"/><path d="M7 7h4"/></svg> {$LNG.in_consumption}</span><span class="stat_v">{$unit_info.consumption|number_format:0:",":"."}</span></div>
                    {/if}
                </div>
            </div>
        </div>

        <!-- Bonificaciones activas -->
        <div class="bonchips">
            <span class="bonchip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Ataque <b>x{$bonuses.ataque|number_format:2}</b></span>
            <span class="bonchip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa <b>x{$bonuses.defensa|number_format:2}</b></span>
            <span class="bonchip"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#3b82f6"/></svg> Escudo <b>x{$bonuses.escudo|number_format:2}</b></span>
            <span class="bonchip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/><path d="M17.5 8a2.5 2.5 0 1 1 2 4H2"/></svg> Motriz <b>x{$bonuses.motriz|number_format:2}</b></span>
            <span class="bonchip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Logística <b>x{$bonuses.logistica|number_format:2}</b></span>
            <span class="bonchip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.5 9a9 9 0 0 1 14.9-3.4L23 10"/><path d="M1 14l4.6 4.4A9 9 0 0 0 20.5 15"/></svg> Cadencia <b>x{$bonuses.cadencia|number_format:2}</b></span>
            <span class="bonchip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Precisión <b>x{$bonuses.precision|number_format:2}</b></span>
        </div>

        <!-- ════════ SLOTS: 10 RANURAS ════════ -->
        <div class="slots_label">Slots &mdash; {$unit_name} (máximo {$max_slots} mejoras equipadas)</div>
        <div class="slots_row">
            {for $slot=1 to $max_slots}
                {if $equipped[$slot]}
                    <div class="slot2 filled" onclick="impShowEq({$slot});" title="{$equipped[$slot].chain_name} Nv {$equipped[$slot].level} — {$equipped[$slot].spec} (clic para desequipar o vender)">
                        <span class="slot2_num">{$slot}</span>
                        <img src="{$equipped[$slot].img}" alt="">
                        <span class="slot2_badge">{$equipped[$slot].roman}</span>
                    </div>
                {else}
                    <div class="slot2 empty" onclick="impShowPicker({$slot});" title="Ranura {$slot} libre — clic para instalar una mejora del Stock"></div>
                {/if}
            {/for}
            <span class="slot_hint" onclick="impShowPicker(0);"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M12 8v8M8 12h8"/></svg> Instalar</span>
        </div>

        <!-- ════════ STOCK DE MEJORAS ════════ -->
        <div class="stockbar">
            <span class="stockbar_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Stock de Mejoras <span class="cnt">({$inv_slots}/30 espacios)</span></span>
            <span class="stockbar_actions">
                <a href="game.php?page=improvements&unit_id={$unit_id}&tab=comprar" class="imp_bar_btn buy"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> Comprar</a>
                <a href="game.php?page=improvements&unit_id={$unit_id}&tab=vender" class="imp_bar_btn sell"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Vender</a>
                <form method="post" action="game.php?page=improvements&mode=doUninstallAll" class="imp_inline_form">
                    <input type="hidden" name="unit_id" value="{$unit_id}">
                    <button type="submit" class="imp_bar_btn uninstall"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="7" width="20" height="13" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/><path d="M7 12h4M7 15h8"/></svg> Desinstalar todo</button>
                </form>
            </span>
        </div>
        <div class="stockgrid">
            {assign var="cellCount" value=0}
            {foreach $inventory as $inv}
                <div class="slot2 filled" onclick="impShowInv({$inv.item_id});" title="{$inv.chain_name} Nv {$inv.level} — {$inv.spec} — x{$inv.quantity} (clic para equipar o vender)">
                    <span class="slot2_qty">x{$inv.quantity}</span>
                    <img src="{$inv.img}" alt="">
                    <span class="slot2_badge">{$inv.roman}</span>
                </div>
                {assign var="cellCount" value=$cellCount+1}
            {/foreach}
            {for $i=$cellCount to 29}
                <div class="slot2 empty" title="Espacio libre del Stock"></div>
            {/for}
        </div>

    {/if}

    {if $tab == 'comprar'}
        <div class="imp_mo_bar">
            <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg> Materia Oscura: <b>{$mo|number_format:0:",":"."}</b></span>
            <span>Compras hoy: <b>{$compras_hoy}/7</b> · Disponibles: <b>{$compras_disponibles}</b></span>
        </div>

        <div class="imp_filters">
            <a href="game.php?page=improvements&unit_id={$unit_id}&tab=comprar&filter=all" class="{if $filter == 'all'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> Todas</a>
            <a href="game.php?page=improvements&unit_id={$unit_id}&tab=comprar&filter=ship" class="{if $filter == 'ship'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Naves</a>
            <a href="game.php?page=improvements&unit_id={$unit_id}&tab=comprar&filter=defense" class="{if $filter == 'defense'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensas</a>
        </div>

        {if $catalog|@count == 0}
            <div class="sellnote">No hay mejoras disponibles para comprar ahora mismo (temporadas inactivas).</div>
        {else}
        <div class="shopgrid">
            {foreach $catalog as $item}
                <div class="shopcard">
                    <img src="{$item.img}" alt="" title="{$item.chain_name} Nv {$item.level}">
                    <span class="imp_name">{$item.chain_name}</span>
                    <span class="imp_lvl">Nivel {$item.level} ({$item.roman}) · {if $item.category == 'ship'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Nave{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa{/if}</span>
                    <span class="imp_spec">{$item.spec}</span>
                    <span class="imp_price"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg> {$item.price|number_format:0:",":"."} MO</span>
                    <form method="post" action="game.php?page=improvements&mode=doBuy">
                        <input type="hidden" name="item_id" value="{$item.id}">
                        <button type="submit" class="imp_btn buy"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> Comprar</button>
                    </form>
                </div>
            {/foreach}
        </div>
        {/if}
        <div class="imp_m_note" style="text-align:center;margin-top:10px;">Las mejoras compradas llegan a tu <b>Stock de Mejoras</b> de la pestaña EQUIPAR, listas para instalar en las ranuras.</div>
    {/if}

    {if $tab == 'vender'}
        <div class="sellnote">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> El precio de venta es el <b>40% del precio de compra</b> y es el <b>mismo si la mejora esta equipada o desequipada</b> (ya no hay penalizacion).
            Si vendes una mejora equipada, se desequipa sola de su ranura.
        </div>

        <div class="imp_m_label" style="border:none;">STOCK DE MEJORAS</div>
        {if $inventory|@count == 0}
            <div class="sellnote">No tienes mejoras en el Stock para vender.</div>
        {else}
        <div class="sellgrid">
            {foreach $inventory as $inv}
                <div class="sellcard">
                    <img src="{$inv.img}" alt="" title="{$inv.chain_name} Nv {$inv.level}">
                    <span class="imp_name">{$inv.chain_name} <span class="imp_m_roman">{$inv.roman}</span></span>
                    <span style="color:#8fa3bd;">Nivel {$inv.level} · x{$inv.quantity} · {if $inv.category == 'ship'}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Nave{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa{/if}</span>
                    <span class="imp_spec">{$inv.spec}</span>
                    {if $inv.level < 7 && $inv.quantity >= 3}
                        <form method="post" action="game.php?page=improvements&mode=doFuse" class="imp_row_form">
                            <input type="hidden" name="item_id" value="{$inv.item_id}">
                            <button type="submit" class="imp_btn fuse"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.5 9a9 9 0 0 1 14.9-3.4L23 10"/><path d="M1 14l4.6 4.4A9 9 0 0 0 20.5 15"/></svg> Fusionar 3 <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg> 1 (Nv {$inv.level + 1})</button>
                        </form>
                    {/if}
                    <form method="post" action="game.php?page=improvements&mode=doSell" class="imp_row_form">
                        <input type="hidden" name="item_id" value="{$inv.item_id}">
                        <input type="number" name="quantity" value="1" min="1" max="{$inv.quantity}" class="imp_qty">
                        <button type="submit" class="imp_btn sell"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Vender · {$inv.sell_price|number_format:0:",":"."} MO c/u</button>
                    </form>
                </div>
            {/foreach}
        </div>
        {/if}

        <div class="imp_m_label" style="border:none;margin-top:16px;">EQUIPADAS EN {$unit_name|upper} (tambien se pueden vender directamente)</div>
        {assign var="eqCount" value=0}
        <div class="sellgrid">
            {for $slot=1 to $max_slots}
                {if $equipped[$slot]}
                    {assign var="eqCount" value=$eqCount+1}
                    <div class="sellcard">
                        <img src="{$equipped[$slot].img}" alt="">
                        <span class="imp_name">{$equipped[$slot].chain_name} <span class="imp_m_roman">{$equipped[$slot].roman}</span></span>
                        <span style="color:#8fa3bd;">Ranura {$slot} · Nivel {$equipped[$slot].level}</span>
                        <span class="imp_spec">{$equipped[$slot].spec}</span>
                        <form method="post" action="game.php?page=improvements&mode=doSell" class="imp_row_form">
                            <input type="hidden" name="item_id" value="{$equipped[$slot].item_id}">
                            <input type="hidden" name="prefer_eq" value="1">
                            <input type="hidden" name="quantity" value="1">
                            <button type="submit" class="imp_btn sell"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Vender · {$equipped[$slot].sell_price|number_format:0:",":"."} MO</button>
                        </form>
                    </div>
                {/if}
            {/for}
        </div>
        {if $eqCount == 0}
            <div class="sellnote">No tienes mejoras equipadas en esta unidad.</div>
        {/if}
    {/if}

</div>

<!-- ════════ DATOS PARA LOS POPUPS (JS) ════════ -->
<script>
var ASTRO_UNIT = {$unit_id};
var ASTRO_MAX  = {$max_slots};
var ASTRO_EQ = { };
{foreach $equipped as $eslot => $eitem}
    {if $eitem}
    ASTRO_EQ[{$eslot}] = { item_id: {$eitem.item_id}, level: {$eitem.level}, name: "{$eitem.chain_name|escape:'javascript'}", img: "{$eitem.img}", roman: "{$eitem.roman}", spec: "{$eitem.spec|escape:'javascript'}", sell_price: {$eitem.sell_price} };
    {/if}
{/foreach}
var ASTRO_INV = { };
{foreach $inventory as $inv}
    ASTRO_INV[{$inv.item_id}] = { item_id: {$inv.item_id}, level: {$inv.level}, qty: {$inv.quantity}, name: "{$inv.chain_name|escape:'javascript'}", img: "{$inv.img}", roman: "{$inv.roman}", spec: "{$inv.spec|escape:'javascript'}", sell_price: {$inv.sell_price}, can_fuse: {if $inv.level < 7 && $inv.quantity >= 3}1{else}0{/if} };
{/foreach}
</script>

{literal}
<script>
function impClose() { document.getElementById('impModal').style.display = 'none'; }
function impOpen()  { document.getElementById('impModal').style.display = 'block'; }

function impNum(n) {
    n = String(Math.round(n));
    return n.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

function impFirstFree() {
    for (var s = 1; s <= ASTRO_MAX; s++) {
        if (!ASTRO_EQ[s]) return s;
    }
    return 0;
}

function impEquipForm(it, s, label, cls, title) {
    return '<form method="post" action="game.php?page=improvements&mode=doEquip" class="imp_inline_form">'
        + '<input type="hidden" name="unit_id" value="' + ASTRO_UNIT + '">'
        + '<input type="hidden" name="item_id" value="' + it.item_id + '">'
        + '<input type="hidden" name="slot" value="' + s + '">'
        + '<button type="submit" class="imp_slotbtn ' + cls + '" title="' + title + '">' + label + '</button>'
        + '</form>';
}

/* Popup de una mejora del STOCK: equipar / vender / fusionar */
function impShowInv(id) {
    var it = ASTRO_INV[id];
    if (!it) return;
    var h = '<div class="imp_m_head"><img src="' + it.img + '"><div>'
        + '<div class="imp_m_title">' + it.name + ' <span class="imp_m_roman">' + it.roman + '</span></div>'
        + '<div class="imp_m_sub">Nivel ' + it.level + ' · Tienes <b>x' + it.qty + '</b> en el Stock</div>'
        + '</div></div>';
    h += '<div class="imp_tip">' + it.spec + '</div>';

    h += '<div class="imp_m_label">Equipar en ranura</div><div class="imp_slotbtns">';
    for (var s = 1; s <= ASTRO_MAX; s++) {
        var occ = ASTRO_EQ[s];
        if (!occ) {
            h += impEquipForm(it, s, s, 'free', 'Equipar en la ranura ' + s);
        } else if (occ.level == it.level - 1) {
            h += impEquipForm(it, s, '▲' + s, 'up', 'Subir la ranura ' + s + ' de Nv ' + occ.level + ' a Nv ' + it.level + ' (la mejora anterior vuelve al Stock)');
        } else {
            h += '<span class="imp_slotbtn off" title="Ranura ' + s + ' ocupada (Nv ' + occ.level + ')">' + s + '</span>';
        }
    }
    h += '</div>';
    h += '<div class="imp_m_note">Regla de progresion: maximo 1 nivel de diferencia entre ranuras.</div>';

    h += '<div class="imp_m_label">Vender</div>';
    h += '<form method="post" action="game.php?page=improvements&mode=doSell" class="imp_row_form">'
        + '<input type="hidden" name="item_id" value="' + it.item_id + '">'
        + '<input type="number" name="quantity" value="1" min="1" max="' + it.qty + '" class="imp_qty">'
        + '<button type="submit" class="imp_btn sell"> Vender · ' + impNum(it.sell_price) + ' MO c/u</button>'
        + '</form>';

    if (it.can_fuse) {
        h += '<form method="post" action="game.php?page=improvements&mode=doFuse" class="imp_row_form">'
            + '<input type="hidden" name="item_id" value="' + it.item_id + '">'
            + '<button type="submit" class="imp_btn fuse"> Fusionar 3 → 1 de Nv ' + (it.level + 1) + '</button>'
            + '</form>';
    }

    h += '<div class="imp_m_note">El precio de venta es el mismo si la mejora esta equipada o desequipada (40% del precio de compra).</div>';

    document.getElementById('impModalBody').innerHTML = h;
    impOpen();
}

/* Popup de una mejora EQUIPADA en una ranura: desequipar / vender */
function impShowEq(slot) {
    var it = ASTRO_EQ[slot];
    if (!it) return;
    var h = '<div class="imp_m_head"><img src="' + it.img + '"><div>'
        + '<div class="imp_m_title">' + it.name + ' <span class="imp_m_roman">' + it.roman + '</span></div>'
        + '<div class="imp_m_sub">Equipada en la ranura ' + slot + ' · Nivel ' + it.level + '</div>'
        + '</div></div>';
    h += '<div class="imp_tip">' + it.spec + '</div>';

    h += '<div class="imp_m_label">Acciones</div>';
    h += '<a class="imp_btn uneq" href="game.php?page=improvements&mode=doUnequip&unit_id=' + ASTRO_UNIT + '&slot=' + slot + '"> Desequipar (vuelve al Stock sin penalizacion)</a>';
    h += '<form method="post" action="game.php?page=improvements&mode=doSell" class="imp_row_form" style="margin-top:8px;">'
        + '<input type="hidden" name="item_id" value="' + it.item_id + '">'
        + '<input type="hidden" name="prefer_eq" value="1">'
        + '<input type="hidden" name="quantity" value="1">'
        + '<button type="submit" class="imp_btn sell"> Vender esta unidad · ' + impNum(it.sell_price) + ' MO</button>'
        + '</form>';
    h += '<div class="imp_m_note">Si la desequipas conservas la mejora con toda su durabilidad y puedes equiparla de nuevo cuando quieras. Al vender da igual si esta equipada o no: mismo precio.</div>';

    document.getElementById('impModalBody').innerHTML = h;
    impOpen();
}

/* Selector de mejora del Stock para instalar en una ranura */
function impShowPicker(slot) {
    if (!slot) slot = impFirstFree();
    if (!slot) {
        alert('Las 10 ranuras estan llenas. Desinstala alguna mejora primero.');
        return;
    }
    var h = '<div class="imp_m_title">Instalar en la ranura ' + slot + '</div>'
        + '<div class="imp_m_sub" style="margin-bottom:10px;">Elige una mejora de tu Stock</div>';
    var any = false;
    for (var id in ASTRO_INV) {
        var it = ASTRO_INV[id];
        any = true;
        h += '<div class="imp_pick_row">'
            + '<img src="' + it.img + '">'
            + '<div class="imp_pick_info"><div class="imp_pick_name">' + it.name + ' <span class="imp_m_roman">' + it.roman + '</span></div>'
            + '<div class="imp_m_sub2">' + it.spec + ' · x' + it.qty + '</div></div>'
            + impEquipForm(it, slot, 'INSTALAR', 'free', 'Instalar en la ranura ' + slot)
            + '</div>';
    }
    if (!any) {
        h += '<div class="imp_m_note">No tienes mejoras en el Stock. Compra alguna en la pestaña COMPRAR.</div>';
    }
    document.getElementById('impModalBody').innerHTML = h;
    impOpen();
}

document.addEventListener('keyup', function(e) {
    if (e.key === 'Escape') impClose();
});
</script>
{/literal}

<!-- ════════ MODAL DE ACCIONES ════════ -->
<div id="impModal" class="imp_modal" onclick="if(event.target === this) impClose();">
    <div class="imp_modal_box">
        <span class="imp_modal_close" onclick="impClose();">&times;</span>
        <div id="impModalBody"></div>
    </div>
</div>

<!-- ════════ MODAL DE INFORMACIÓN ════════ -->
<div id="infoModal" class="imp_modal">
    <div class="imp_info_content">
        <span class="imp_modal_close" onclick="document.getElementById('infoModal').style.display='none';">&times;</span>
        <h2><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 4h6a4 4 0 0 1 4 4v12a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v12a3 3 0 0 1 3-3h7z"/></svg> Guía de Mejoras (v2.4.26)</h2>
        <ul class="astroimp_modal_list">
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h4V4a1.5 1.5 0 0 1 3 0v3h4v4h3a1.5 1.5 0 0 1 0 3h-3v4h-4v-3a1.5 1.5 0 0 0-3 0v3H4z"/></svg> 10 Ranuras (Slots)</strong>
                Cada nave y defensa tiene ahora <b>10 ranuras</b> de mejora (antes 4). Instala mejoras desde el Stock con clic en una ranura vacía o con el botón <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M12 8v8M8 12h8"/></svg> Instalar.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 12V5.5a1.5 1.5 0 0 1 3 0V11"/><path d="M11 11V4.5a1.5 1.5 0 0 1 3 0V11"/><path d="M14 11V6a1.5 1.5 0 0 1 3 0v6a7 7 0 0 1-7 7c-3 0-4.5-1-6-3.5L2.5 13A1.6 1.6 0 0 1 5 11l3 2"/></svg> Desequipar conserva la durabilidad</strong>
                Si quitas una mejora de una ranura vuelve a tu Stock <b>sin ninguna penalización</b>, conservando su nivel y su durabilidad. Puedes equiparla de nuevo en la misma o en otra unidad cuando quieras.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg> Vender (mismo precio)</strong>
                El precio de venta es el <b>40% del precio de compra</b> y es el mismo aunque la mejora esté equipada o desequipada. Si vendes una mejora equipada se desequipa sola.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 17 6-6 4 4 8-8"/><path d="M14 7h7v7"/></svg> Progresión escalonada</strong>
                Entre las ranuras equipadas solo puede haber <b>1 nivel de diferencia</b> como máximo. En una ranura ocupada solo se puede colocar la mejora del siguiente nivel (la mejora anterior vuelve al Stock completa, no se destruye).
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> Comprar</strong>
                Máximo <b>7 compras por día</b> y <b>5 unidades</b> de cada mejora. El Stock admite hasta <b>30 espacios</b>.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.5 9a9 9 0 0 1 14.9-3.4L23 10"/><path d="M1 14l4.6 4.4A9 9 0 0 0 20.5 15"/></svg> Fusionar</strong>
                Une 3 mejoras iguales del Stock para obtener 1 mejora de nivel superior (hasta nivel 7).
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> Ataque</strong>
                Aumenta el daño base de las armas de tus naves y defensas en combate.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensa (Blindaje)</strong>
                Refuerza la estructura de tus unidades y reduce el daño recibido cuando el escudo ya ha sido superado.
            </li>
            <li>
                <strong><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#3b82f6"/></svg> Escudo</strong>
                Aumenta la capacidad de tus escudos: absorben el daño antes de que afecte al blindaje.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9.6 4.6A2 2 0 1 1 11 8H2"/><path d="M12.6 19.4A2 2 0 1 0 14 16H2"/><path d="M17.5 8a2.5 2.5 0 1 1 2 4H2"/></svg> Motriz (Velocidad)</strong>
                Mejora los motores y reduce el tiempo de vuelo de tus flotas.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Logística (Capacidad de Carga)</strong>
                Amplía la bodega de carga: transporta más recursos en cada viaje.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.5 9a9 9 0 0 1 14.9-3.4L23 10"/><path d="M1 14l4.6 4.4A9 9 0 0 0 20.5 15"/></svg> Cadencia</strong>
                Aumenta la velocidad de recarga y la probabilidad de disparos adicionales en la misma ronda.
            </li>
            <li>
                <strong><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg> Precisión</strong>
                Mejora la puntería de los artilleros y reduce el desperdicio de daño contra escudos enemigos.
            </li>
        </ul>
    </div>
</div>
</div>

{/block}
