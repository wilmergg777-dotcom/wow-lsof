{block name="title" prepend}{$LNG.lm_resources}{/block}
{block name="content"}

{* ============================================================
   ASTROIO RESOURCES v4.0 — "Mi planeta" (rediseño según foto 2)
   Prefijo CSS: .astrores_   (aislado, no rompe otros módulos)
   Qué incluye esta versión:
     - Botones de sección "Edificio | Recursos" arriba (igual que
       en Edificios; aquí el activo es "Recursos").
     - Tabla "Producción por Instalación" (Instalación, Nv, %,
       Energía, Hora, Día, Semana) con botones rápidos 100%/0%/Reset.
     - Chips de totales por hora (Metal, Cristal, Deuterio, Energía).
     - Barra lateral: Balance Energético, Capacidad de Almacenes y
       Bonificaciones de Oficiales.
   FIX: los IDs, names, class y el form (mode=send) quedan intactos
        para que guardar porcentajes siga funcionando igual.
   ============================================================ *}

<style>
/* ====== Wrapper ====== */
.astrores_wrap {
    width: 100%;
    padding: 15px;
    box-sizing: border-box;
}
.astrores_wrap .aui_tab { text-decoration: none; }

/* ====== Layout principal + barra lateral ======
   v7.10: rejilla con areas con nombre. En el movil (<=1100px) el orden
   es el de la referencia: Balance -> Produccion -> Almacenes -> Oficiales. */
.astrores_layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 300px;
    grid-template-areas:
        "main balance"
        "main stores"
        "main officers";
    column-gap: 14px;
    row-gap: 14px;
    align-items: start;
    margin-top: 10px;
}
/* el padding de las cajas lo pone astroio-ui.css (16px 18px); en movil se compacta abajo */
.astrores_main, .astrores_balance, .astrores_stores, .astrores_officers { min-width: 0; }
.astrores_main     { grid-area: main; }
.astrores_balance  { grid-area: balance; }
.astrores_stores   { grid-area: stores; }
.astrores_officers { grid-area: officers; }

/* Subtitulo con el nombre y coordenadas del planeta (como la referencia) */
.astrores_planetsub { font-size: 9.5px; color: #64748b; margin-top: 3px; }

/* Icono chip de cada instalacion (tamano controlado por CSS, antes inline)
   v7.12: 18px SIEMPRE (antes 24px en PC) — igual que la referencia compacta */
.astrores_el_chip {
    width: 18px; height: 18px;
    vertical-align: middle; margin-right: 0;
    filter: drop-shadow(0 3px 6px rgba(0, 0, 0, 0.45));
    flex-shrink: 0;
}
.astrores_el .elname { min-width: 0; }

/* ====== Balance Energético: 3 tarjetas de datos (como la referencia) ====== */
.astrores_bal_grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    margin-top: 10px;
}
.astrores_bal_stat {
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 9px 4px 8px;
    text-align: center;
    min-width: 0;
}
.astrores_bal_stat .lbl {
    display: block;
    font-size: 8px;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 5px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.astrores_bal_stat .val {
    display: block;
    font-family: 'Courier New', monospace;
    font-weight: 800;
    font-size: 12px;
    white-space: nowrap;
}

/* ====== Almacenes: barras en fila (como la referencia) ====== */
.astrores_stores_grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(96px, 1fr));
    gap: 8px;
    margin-top: 10px;
}
.astrores_stores_grid .astrores_store { margin-bottom: 0; padding: 7px 8px 8px; min-width: 0; }

/* ====== Oficiales: rejilla de 2 columnas (como la referencia) ====== */
.astrores_officers_grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 8px;
}
.astrores_officers_grid .astrores_officer { margin-bottom: 0; min-width: 0; }
.astrores_officer .desc {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

/* ====== Fila de título + botones rápidos ====== */
.astrores_headrow {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}
.astrores_headrow .aui_title { margin-bottom: 0; }
.astrores_quickbtns { display: flex; gap: 6px; flex-wrap: wrap; }
.astrores_quickbtn {
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.4px;
    cursor: pointer;
    font-family: inherit;
    color: var(--aui-txt-dim, #8b949e);
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid #1e293b;
    transition: all 0.2s ease;
}
.astrores_quickbtn:hover { color: #fff; border-color: rgba(0, 224, 255, 0.45); }
.astrores_quickbtn.green { color: #66ff99; border-color: rgba(102, 255, 153, 0.4); }
.astrores_quickbtn.red { color: #ff6666; border-color: rgba(255, 102, 102, 0.4); }

/* ====== Tabla de producción ====== */
.astrores_table_wrap {
    overflow-x: auto;
    border-radius: 10px;
    border: 1px solid rgba(0, 204, 255, 0.15);
    background: rgba(0, 0, 0, 0.3);
    transition: 0.2s ease;
    margin-top: 10px;
}
.astrores_table_wrap:hover { border-color: rgba(0, 204, 255, 0.3); }
.astrores_table {
    width: 100%;
    border-collapse: collapse;
    table-layout: auto;
    /* v7.12: YA NO hay min-width 560px. La tabla compacta de la referencia
       (7 columnas visibles, sin scroll horizontal) vale tambien en el PC. */
    min-width: 0;
    font-size: 10px;
}
.astrores_table thead tr {
    background: linear-gradient(135deg, #004488, #0077cc);
}
.astrores_table thead th {
    /* v7.12: compacto SIEMPRE (antes solo en movil) — igual que la referencia */
    padding: 5px 4px;
    font-weight: 700;
    font-size: 8.5px;
    letter-spacing: 0;
    text-align: center;
    color: #ffffff;
    border-bottom: 1px solid #00ccff;
    white-space: nowrap;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astrores_table thead th svg { width: 10px; height: 10px; vertical-align: middle; }
.astrores_table thead th:first-child { text-align: left; padding-left: 6px; }
.astrores_table tbody tr {
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(0, 204, 255, 0.06);
    transition: 0.15s ease;
}
.astrores_table tbody tr:hover { background: rgba(0, 204, 255, 0.07); }
.astrores_table tbody td {
    padding: 6px 4px;
    text-align: center;
    color: #cbd5e1;
    vertical-align: middle;
    line-height: 1.2;
    white-space: nowrap;
}
.astrores_table tbody td:first-child { text-align: left; padding-left: 6px; }

/* Nombre de instalación con icono */
.astrores_el {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-weight: 600;
    color: #e2e8f0;
}
/* v7.12: nombre recortado con suspensivos en TODAS las pantallas (en movil
   el bloque <=640px lo deja en 96px; en PC hasta 150px). Ninguna columna se pierde. */
.astrores_el .elname {
    display: inline-block;
    max-width: 150px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    vertical-align: middle;
}
.astrores_el img {
    width: 22px;
    height: 22px;
    border-radius: 5px;
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid #1e293b;
    object-fit: cover;
    flex-shrink: 0;
}

/* Valores coloreados */
.astrores_val_pos { color: #66ff99 !important; font-family: 'Courier New', monospace; font-weight: 700; }
.astrores_val_neg { color: #ff4488 !important; font-family: 'Courier New', monospace; font-weight: 700; }
.astrores_val_neu { color: #cbd5e1 !important; font-family: 'Courier New', monospace; font-weight: 700; }
.astrores_val_main { color: #00e0ff !important; font-family: 'Courier New', monospace; font-weight: 700; }

/* Select del nivel (mismo name=prod[...] de siempre) */
.astrores_select {
    padding: 2px 3px;
    background: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(0, 204, 255, 0.35);
    border-radius: 6px;
    color: #ffffff;
    font-weight: 700;
    font-size: 9px;
    font-family: inherit;
    cursor: pointer;
    outline: none;
    transition: 0.25s ease;
    width: 100%;
    max-width: 56px;
}
.astrores_select:hover,
.astrores_select:focus {
    border-color: #00ccff;
    box-shadow: 0 0 10px rgba(0, 204, 255, 0.5);
    background: rgba(0, 0, 0, 0.65);
}
.astrores_select option { background: #0f1624; color: #ffffff; }

/* ====== Chips de totales por hora ====== */
.astrores_totals {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 6px;
    margin-top: 12px;
}
.astrores_total_chip {
    display: flex;
    align-items: center;
    gap: 5px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 6px 7px;
}
.astrores_total_chip .ico { font-size: 14px; }
.astrores_total_chip .lbl { font-size: 7.5px; color: #8b949e; text-transform: uppercase; letter-spacing: 0.2px; }
.astrores_total_chip .val { font-size: 10.5px; font-weight: 800; color: #ffffff; font-family: 'Courier New', monospace; }

.astrores_save_row { text-align: right; margin-top: 12px; }

/* ====== Barra lateral: Almacenes ====== */
.astrores_store { margin-bottom: 12px; }
.astrores_store:last-child { margin-bottom: 0; }
.astrores_store_lbl {
    display: flex;
    justify-content: space-between;
    font-size: 10px;
    color: #8b949e;
    margin-bottom: 5px;
}
.astrores_store_lbl b { color: #fff; }
.astrores_track {
    height: 9px;
    border-radius: 6px;
    background: rgba(0, 0, 0, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.08);
    overflow: hidden;
}
.astrores_fill {
    height: 100%;
    border-radius: 6px;
    background: linear-gradient(90deg, #0088cc, #00e0ff);
    box-shadow: 0 0 10px rgba(0, 224, 255, 0.55);
    transition: width 0.4s ease;
}
.astrores_fill.warn { background: linear-gradient(90deg, #d29922, #fbbf24); box-shadow: 0 0 10px rgba(251, 191, 36, 0.5); }
.astrores_fill.hot  { background: linear-gradient(90deg, #cc3322, #ff5544); box-shadow: 0 0 10px rgba(255, 85, 68, 0.5); }
.astrores_store_cap { font-size: 9px; color: #64748b; margin-top: 4px; font-family: 'Courier New', monospace; }

/* ====== Barra lateral: Oficiales ====== */
.astrores_officer {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 9px 10px;
    margin-bottom: 8px;
}
.astrores_officer:last-child { margin-bottom: 0; }
.astrores_officer .ico { font-size: 18px; line-height: 1.2; }
.astrores_officer .body { flex: 1; min-width: 0; }
.astrores_officer .name {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    font-size: 11.5px;
    font-weight: 700;
    color: #fff;
}
.astrores_officer .badge {
    font-size: 9px;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 999px;
    white-space: nowrap;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}
.astrores_officer .badge.on  { background: rgba(17, 68, 34, 0.8); color: #66ff99; border: 1px solid rgba(102, 255, 153, 0.4); }
.astrores_officer .badge.off { background: rgba(30, 41, 59, 0.8); color: #8b949e; border: 1px solid #1e293b; }
.astrores_officer .desc { font-size: 9.5px; color: #8b949e; line-height: 1.4; margin-top: 3px; }

/* Botones 100% / 0% / Reset: compactos SIEMPRE.
   La regla global de movil (ingame.css <=768px: min-height 40px) y
   otros estilos genericos de boton los agrandaban; esta regla con
   especificidad alta y !important los deja como los disena esta page. */
.astrores_wrap button.astrores_quickbtn,
#content .war3d-wrap button.astrores_quickbtn {
    padding: 4px 10px !important;
    min-height: 0 !important;
    font-size: 10px !important;
    line-height: 1.3 !important;
    background: rgba(15, 23, 42, 0.6) !important;
    color: var(--aui-txt-dim, #8b949e) !important;
    border: 1px solid #1e293b !important;
    border-radius: 999px !important;
    box-shadow: none !important;
}
#content .war3d-wrap button.astrores_quickbtn:hover { color: #fff !important; border-color: rgba(0, 224, 255, 0.45) !important; }
#content .war3d-wrap button.astrores_quickbtn.green { color: #66ff99 !important; border-color: rgba(102, 255, 153, 0.4) !important; }
#content .war3d-wrap button.astrores_quickbtn.red   { color: #ff6666 !important; border-color: rgba(255, 102, 102, 0.4) !important; }

/* ====== Responsive ====== */
@media (max-width: 1100px) {
    .astrores_layout {
        grid-template-columns: 1fr;
        grid-template-areas: "balance" "main" "stores" "officers";
    }
}
@media (max-width: 768px) {
    /* refuerzo contra la regla global de boton táctil (min-height 40px) */
    .astrores_wrap button.astrores_quickbtn,
    #content .war3d-wrap button.astrores_quickbtn {
        min-height: 0 !important;
        padding: 4px 8px !important;
    }
}
@media (max-width: 640px) {
    .astrores_wrap { padding: 10px; }
    .astrores_layout .aui_box { padding: 10px; }
    .astrores_headrow { flex-wrap: nowrap; gap: 8px; }
    .astrores_headtxt { min-width: 0; }
    .astrores_quickbtns { flex: 0 0 auto; }
    .astrores_headrow .aui_title { font-size: 12px; }
    .astrores_planetsub { font-size: 8.5px; }

    /* Tabla compacta: TODAS las columnas visibles sin scroll ni corte */
    .astrores_table { min-width: 0; font-size: 9px; }
    .astrores_table thead th { padding: 5px 3px; font-size: 7.5px; letter-spacing: 0; }
    .astrores_table thead th svg { display: none; }
    .astrores_table thead th:first-child { padding-left: 6px; }
    .astrores_table tbody td { padding: 6px 3px; }
    .astrores_table tbody td:first-child { padding-left: 6px; }
    .astrores_el { gap: 5px; }
    .astrores_el_chip { width: 18px !important; height: 18px !important; margin-right: 0 !important; }
    .astrores_el .elname {
        display: inline-block;
        max-width: 96px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        vertical-align: middle;
    }
    .astrores_select { max-width: 48px; font-size: 9px; padding: 2px 2px; }

    /* Chips de totales: 4 en una fila */
    .astrores_totals { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; }
    .astrores_total_chip { padding: 6px 5px; gap: 5px; }
    .astrores_total_chip .lbl { font-size: 7px; letter-spacing: 0.2px; }
    .astrores_total_chip .val { font-size: 9.5px; }

    /* Balance, almacenes y oficiales compactos */
    .astrores_bal_stat .lbl { font-size: 7px; }
    .astrores_bal_stat .val { font-size: 10.5px; }
    .astrores_store_lbl { font-size: 8.5px; }
    .astrores_store_cap { font-size: 8px; }
    .astrores_track { height: 7px; }
    .astrores_officer { padding: 7px 8px; }
    .astrores_officer .name { font-size: 10px; }
    .astrores_officer .desc { font-size: 8px; }
    .astrores_officer .badge { font-size: 7.5px; padding: 1px 5px; }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: adaptación de Recursos (estilo Cartas de Héroe) ═══ */
.astrores_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
        padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.aui_hero{background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
        border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45)}
.aui_hero_icon{background:radial-gradient(circle at 30% 25%, #ffd166, #b8860b); color:#2c1c00; border-radius:12px;
        box-shadow:0 6px 14px rgba(255,209,102,.35)}
.aui_title{color:#ffd166; font-weight:800}
.aui_chip{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:999px}
.aui_tab{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:999px; font-weight:700; transition:.2s}
.aui_tab:hover{transform:translateY(-2px); border-color:rgba(0,240,255,.5)}
.aui_tab.active{background:rgba(255,122,24,.18); border-color:#ff7a18; color:#fff; box-shadow:0 0 12px rgba(255,122,24,.3)}
.aui_btn{background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8); color:#031018; font-weight:800;
        border-radius:10px; box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 3px 0 #0b7290, 0 6px 14px rgba(0,240,255,.3); transition:.2s}
.aui_btn:hover{transform:translateY(-2px)}
.aui_btn_ghost{background:rgba(10,16,32,.7); color:#8fa3c8; box-shadow:inset 0 1px 0 rgba(255,255,255,.1), 0 3px 0 rgba(143,163,200,.2)}
.aui_box{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.astrores_table_wrap{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:12px}
.astrores_table th{color:#ffd166; font-weight:800; border-bottom:1px solid rgba(143,163,200,.35)}
.astrores_table td{border-bottom:1px solid rgba(143,163,200,.16)}
.astrores_el{color:#eaf2ff}
.astrores_store{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.25); border-radius:10px}
.astrores_store_lbl{color:#cbd5e1}
.astrores_track{background:#0a0f20; border:1px solid rgba(143,163,200,.25); border-radius:999px}
.astrores_fill{background:linear-gradient(90deg,#00f0ff,#38bdf8); box-shadow:0 0 10px rgba(0,240,255,.5)}
.astrores_officer .ico{color:#ffd166}
@media (max-width:520px){ .astrores_wrap{padding:11px} }
</style>
{/literal}

<div class="astrores_wrap">

    {* ================== CABECERA (como la foto 2: "Mi planeta") ================== *}
    <div class="aui_hero">
        <div class="aui_hero_row">
            <div class="aui_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg></div>
            <div class="aui_hero_title">
                <h2>Mi planeta</h2>
                <div class="sub">Edificios, producción y almacenamiento.</div>
                <div class="aui_chips">
                    <span class="aui_chip {if $energyAvailable >= 0}green{else}red{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Energía disponible: <b>{if $energyAvailable > 0}+{/if}{$energyAvailable|number}</b></span>
                </div>
            </div>
        </div>
    </div>

    {* ================== CAMBIO DE SECCIÓN: EDIFICIO / RECURSOS ==================
       Igual que en Edificios: aquí el activo es "Recursos" y
       "Edificio" manda directo a la página de edificios. *}
    <div class="aui_tabs" style="margin-bottom:4px;">
        <a class="aui_tab" href="game.php?page=buildings"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg> Edificio</a>
        <a class="aui_tab active" href="game.php?page=resources"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Recursos</a>
    </div>

    <div class="astrores_layout">

        {* ================== COLUMNA PRINCIPAL ================== *}
        <div class="astrores_main">
            <div class="aui_box">
                <div class="astrores_headrow">
                    <div class="astrores_headtxt">
                        <span class="aui_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Producción por Instalación</span>
                        <div class="astrores_planetsub">{$planetInfo}</div>
                    </div>
                    <div class="astrores_quickbtns">
                        <button type="button" class="astrores_quickbtn green" data-setpercent="10"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> 100%</button>
                        <button type="button" class="astrores_quickbtn red" data-setpercent="0">0%</button>
                        <button type="button" class="astrores_quickbtn" id="astroresResetBtn">Reset</button>
                    </div>
                </div>

                <form action="?page=resources" method="post" id="astroresForm">
                    <input type="hidden" name="mode" value="send">

                    <div class="astrores_table_wrap">
                        <table class="astrores_table">
                            <thead>
                                <tr>
                                    <th>Instalación</th>
                                    <th>Nv</th>
                                    <th>%</th>
                                    <th><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg> Energía</th>
                                    <th>Hora</th>
                                    <th>Día</th>
                                    <th>Semana</th>
                                </tr>
                            </thead>
                            <tbody>
                                {foreach $productionList as $productionID => $productionRow}
                                {$main = $elementMainProduction[$productionID]}
                                <tr>
                                    <td>
                                        <span class="astrores_el">
                                            <svg class="astrores_el_chip" viewBox="0 0 64 64" role="img" aria-hidden="true"><defs><linearGradient id="resc{$productionID}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd166"/><stop offset="1" stop-color="#8a5c10"/></linearGradient></defs><circle cx="32" cy="32" r="24" fill="url(#resc{$productionID})" stroke="rgba(255,255,255,.5)" stroke-width="2"/><path d="m32 16-11 6.5v11L32 40l11-6.5v-11Z" fill="none" stroke="rgba(255,255,255,.95)" stroke-width="2.5"/><path d="M21 30.5 32 37l11-6.5" fill="none" stroke="rgba(255,255,255,.95)" stroke-width="2.5"/><path d="M21 35.5 32 42 43 35.5" fill="none" stroke="rgba(255,255,255,.7)" stroke-width="2.5"/></svg>
                                            <span class="elname">{$LNG.tech.$productionID}</span>
                                        </span>
                                    </td>
                                    <td>{if $productionID == 212}x{/if}{$productionRow.elementLevel}</td>
                                    <td>
                                        {html_options name="prod[`$productionID`]" options=$prodSelector selected=$productionRow.prodLevel class="astrores_select"}
                                    </td>
                                    <td>
                                        {* v7.12: con produccion de energia 0 se muestra "-" (igual que la referencia:
                                           la Planta de fusion a nivel 0 sale con guion, no con un cero) *}
                                        {if $productionRow.production.911 != 0}
                                            <span class="{if $productionRow.production.911 > 0}astrores_val_pos{elseif $productionRow.production.911 < 0}astrores_val_neg{else}astrores_val_neu{/if}">
                                                {$productionRow.production.911|number}
                                            </span>
                                        {else}-{/if}
                                    </td>
                                    <td>
                                        {if $main.res > 0}<span class="astrores_val_main">{shortly_number($main.hour)}</span>{else}-{/if}
                                    </td>
                                    <td>
                                        {if $main.res > 0}{shortly_number($main.day)}{else}-{/if}
                                    </td>
                                    <td>
                                        {if $main.res > 0}{shortly_number($main.week)}{else}-{/if}
                                    </td>
                                </tr>
                                {/foreach}
                            </tbody>
                        </table>
                    </div>

                    {* Totales por hora, como los chips de la foto 2 *}
                    <div class="astrores_totals">
                        <div class="astrores_total_chip">
                            <span class="ico"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l8.7 5v10L12 22l-8.7-5V7z"/><circle cx="12" cy="12" r="3.5"/></svg></span>
                            <span>
                                <span class="lbl">Metal/Hora</span><br>
                                <span class="val">{shortly_number($totalProduction.901)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg></span>
                            <span>
                                <span class="lbl">Cristal/Hora</span><br>
                                <span class="val">{shortly_number($totalProduction.902)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v6L4.5 19a2 2 0 0 0 1.8 2.9h11.4a2 2 0 0 0 1.8-2.9L14 9V3"/><line x1="8.5" y1="3" x2="15.5" y2="3"/><line x1="7.5" y1="14" x2="16.5" y2="14"/></svg></span>
                            <span>
                                <span class="lbl">Deuterio/Hora</span><br>
                                <span class="val">{shortly_number($totalProduction.903)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg></span>
                            <span>
                                <span class="lbl">Energía</span><br>
                                <span class="val">{shortly_number($totalProduction.911)}</span>
                            </span>
                        </div>
                        {* v7.21 — NORIO y GERMANIO: produccion por hora en el hueco
                           que el propietario marco en amarillo (la referencia no tiene
                           estos recursos, pero sus minas producen igual) *}
                        <div class="astrores_total_chip">
                            <span class="ico"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/><path d="M5 12h14"/></svg></span>
                            <span>
                                <span class="lbl">Norio/Hora</span><br>
                                <span class="val">{shortly_number($totalProduction.932)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7.5 4.4v9.2L12 21l-7.5-4.4V7.4z"/><circle cx="12" cy="12" r="3"/></svg></span>
                            <span>
                                <span class="lbl">Germanio/Hora</span><br>
                                <span class="val">{shortly_number($totalProduction.933)}</span>
                            </span>
                        </div>
                    </div>

                    <div class="astrores_save_row">
                        <input value="Guardar cambios" type="submit" class="aui_btn">
                    </div>
                </form>
            </div>
        </div>

        {* ================== CAPACIDAD DE ALMACENES (v7.10: caja directa de la rejilla) ================== *}
        <div class="aui_box astrores_stores">
                <div class="aui_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="5" rx="2"/><path d="M4 9v9a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9"/><path d="M10 13h4"/></svg> Capacidad de Almacenes</div>

                <div class="astrores_stores_grid">
                <div class="astrores_store">
                    <div class="astrores_store_lbl"><b>Metal</b><span>{$storagePercent.901}%</span></div>
                    <div class="astrores_track">
                        <div class="astrores_fill {if $storagePercent.901 >= 95}hot{elseif $storagePercent.901 >= 80}warn{/if}" style="width:{$storagePercent.901}%;"></div>
                    </div>
                    <div class="astrores_store_cap">{shortly_number($currentStorage.901)} / {shortly_number($storageMax.901)}</div>
                </div>

                <div class="astrores_store">
                    <div class="astrores_store_lbl"><b>Cristal</b><span>{$storagePercent.902}%</span></div>
                    <div class="astrores_track">
                        <div class="astrores_fill {if $storagePercent.902 >= 95}hot{elseif $storagePercent.902 >= 80}warn{/if}" style="width:{$storagePercent.902}%;"></div>
                    </div>
                    <div class="astrores_store_cap">{shortly_number($currentStorage.902)} / {shortly_number($storageMax.902)}</div>
                </div>

                <div class="astrores_store">
                    <div class="astrores_store_lbl"><b>Deuterio</b><span>{$storagePercent.903}%</span></div>
                    <div class="astrores_track">
                        <div class="astrores_fill {if $storagePercent.903 >= 95}hot{elseif $storagePercent.903 >= 80}warn{/if}" style="width:{$storagePercent.903}%;"></div>
                    </div>
                    <div class="astrores_store_cap">{shortly_number($currentStorage.903)} / {shortly_number($storageMax.903)}</div>
                </div>

                {* v2.7 — Recursos nuevos: Norio y Germanio en la capacidad de almacenes *}
                <div class="astrores_store">
                    <div class="astrores_store_lbl"><b>Norio</b><span>{$storagePercent.932}%</span></div>
                    <div class="astrores_track">
                        <div class="astrores_fill {if $storagePercent.932 >= 95}hot{elseif $storagePercent.932 >= 80}warn{/if}" style="width:{$storagePercent.932}%;background:linear-gradient(90deg,#66ff99,#22c55e);box-shadow:0 0 10px rgba(102,255,153,.45);"></div>
                    </div>
                    <div class="astrores_store_cap">{shortly_number($currentStorage.932)} / {shortly_number($storageMax.932)}</div>
                </div>

                <div class="astrores_store">
                    <div class="astrores_store_lbl"><b>Germanio</b><span>{$storagePercent.933}%</span></div>
                    <div class="astrores_track">
                        <div class="astrores_fill {if $storagePercent.933 >= 95}hot{elseif $storagePercent.933 >= 80}warn{/if}" style="width:{$storagePercent.933}%;background:linear-gradient(90deg,#c084fc,#8b5cf6);box-shadow:0 0 10px rgba(192,132,252,.45);"></div>
                    </div>
                    <div class="astrores_store_cap">{shortly_number($currentStorage.933)} / {shortly_number($storageMax.933)}</div>
                </div>
                </div>

            </div>

            {* Bonificaciones de Oficiales *}
            <div class="aui_box astrores_officers">
                <div class="aui_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87L18.18 21 12 17.77 5.82 21 7 14.14 2 9.27l6.91-1.01L12 2z"/></svg> Bonificaciones de Oficiales</div>
                {if !empty($officerList)}
                <div class="astrores_officers_grid">
                {foreach $officerList as $Officer}
                <div class="astrores_officer">
                    <span class="ico">{if $Officer.id == 601}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m2 20 8.5-8.5"/><path d="M12.5 8.5 14 10"/><path d="M10 7c3.5-2.5 8-2 10.5 1.5-2.5-1-5.5-.5-7.5 1"/><path d="m14 4.5-4 4"/></svg>{elseif $Officer.id == 602}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg>{elseif $Officer.id == 603}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg>{elseif $Officer.id == 604}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg>{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>{/if}</span>
                    <span class="body">
                        <span class="name">
                            {$Officer.name}
                            {if $Officer.level > 0}
                            <span class="badge on">Nv. {$Officer.level}</span>
                            {else}
                            <span class="badge off">Sin oficial</span>
                            {/if}
                        </span>
                        {if $Officer.desc != ''}
                        <span class="desc">{$Officer.desc}</span>
                        {/if}
                    </span>
                </div>
                {/foreach}
                </div>
                {else}
                <div class="aui_subtitle">Sin oficiales disponibles en este universo.</div>
                {/if}
            </div>

    </div>
</div>

{* ================== BOTONES RÁPIDOS DE PORCENTAJE ================== *}
<script>
document.addEventListener('DOMContentLoaded', function() {
    var selects = document.querySelectorAll('.astrores_select');

    // Guardar el valor original de cada select para el botón Reset
    selects.forEach(function(sel) {
        sel.setAttribute('data-original', sel.value);
    });

    function setAllPercent(value) {
        selects.forEach(function(sel) {
            for (var i = 0; i < sel.options.length; i++) {
                if (sel.options[i].value == value) {
                    sel.value = value;
                    break;
                }
            }
        });
    }

    document.querySelectorAll('[data-setpercent]').forEach(function(btn) {
        btn.addEventListener('click', function() {
            setAllPercent(this.getAttribute('data-setpercent'));
        });
    });

    var resetBtn = document.getElementById('astroresResetBtn');
    if (resetBtn) {
        resetBtn.addEventListener('click', function() {
            selects.forEach(function(sel) {
                sel.value = sel.getAttribute('data-original');
            });
        });
    }
});
</script>
</div>

{/block}