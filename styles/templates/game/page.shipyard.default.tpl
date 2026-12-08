{block name="title" prepend}{if $mode == "defense"}{$LNG.lm_defenses}{else}{$LNG.lm_shipshard}{/if}{/block}
{block name="content"}

{* ============================================================
   ASTROIO SHIPYARD v5.9.2 — SHELL ESTILO BANCO (hero + tabs + cola)
   NOTA: las TARJETAS NEXUS de naves y defensas NO se tocan
   (petición del propietario: el diseño de tarjeta se queda igual).
   CAMBIOS v5.9.1 (sobre el archivo original del propietario):
     1. Botones MEJORAS y PLANETARIO en el hero (al lado derecho,
        como en Edificios), visibles en Hangar y en Defensas.
     2. Fix del filtro JS: los tabs Hangar/Defensas ya no
        ocultaban las tarjetas al hacer clic (solo filtran los
        tabs con data-filter).
     3. Categorización corregida: civiles son 202, 203, 208, 209,
        210 y 212. El Bombardero (211), Destructor (213), Estrella
        de la Muerte (214), Acorazado (215) y Luna Negra (216) pasan
        a Naves de Combate, que es lo que son.
   CAMBIOS v5.9.2 (organización definitiva de las naves):
     4. Naves Civiles (9): Carga pequeña (202), Carga grande (203),
        Colonizador (208), Reciclador (209), Satélite solar (212),
        Transporte Espacial (217), Mega-Reciclador (219),
        Recolector MO (220) y Súper Carguero (227).
     5. Naves de Combate (27): todas las demás, incluida la Sonda
        de espionaje (210), que sale de Civiles, el Avatar (218)
        y el Taladrador (234).
   Nada más fue modificado en v5.9.2. Estilo NEXUS intacto.
   ============================================================ *}

<style>
/* ====== Variables Nexus Legacy ====== */
:root {
    --nexus-bg:      #0d1117;
    --nexus-card:    #161b22;
    --nexus-border:  #30363d;
    --nexus-text:    #c9d1d9;
    --nexus-muted:   #8b949e;
    --nexus-title:   #ffffff;
    --nexus-blue:    #1f6feb;
    --nexus-blue-h:  #388bfd;
    --nexus-red:     #f85149;
    --nexus-orange:  #d29922;
}

.astrobd_panel_header { display: none; }

.nexus-wrap {
    width: 100%;
    padding: 15px;
    box-sizing: border-box;
    background-color: transparent;
}

/* ====== Shell de página (usa astroio-ui.css — estilo Banco v2.4.3) ====== */
.nexus-wrap .aui_tab { text-decoration: none; }
#progressbar {
    background: rgba(0, 0, 0, 0.55) !important;
    height: 8px !important;
    border-radius: 5px !important;
    margin-top: 6px !important;
    border: 1px solid rgba(255, 255, 255, 0.08);
    overflow: hidden;
}
#progressbar > div {
    background: linear-gradient(90deg, #0088cc, #00e0ff) !important;
    border-radius: 5px !important;
    box-shadow: 0 0 10px rgba(0, 224, 255, 0.55);
}
#timeleft { color: #00e0ff; font-weight: bold; font-family: monospace; }
select#auftr {
    width: 100%;
    min-height: 100px;
    background: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(0, 204, 255, 0.35);
    border-radius: 10px;
    color: #ffffff;
    padding: 8px;
    font-family: monospace;
    font-size: 12px;
    outline: none;
}
select#auftr option { background: #0b1424; }
.aui_btn_sm { padding: 5px 12px; font-size: 10px; border-radius: 8px; }

select#auftr:focus { border-color: #00e0ff; box-shadow: 0 0 12px rgba(0, 224, 255, 0.45); }

/* ====== Grid de Tarjetas ====== */
.nexus-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 15px;
    width: 100%;
}

/* ====== Tarjeta Individual ====== */
.nexus-card {
    background: var(--nexus-card);
    border: 1px solid var(--nexus-border);
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: border-color 0.2s;
}
.nexus-card:hover { border-color: var(--nexus-blue); }

.nexus-card-img {
    height: 180px;
    background-size: cover;
    background-position: center;
    background-color: #010409;
    position: relative;
    border-bottom: 1px solid var(--nexus-border);
    cursor: pointer;
}

.nexus-level {
    position: absolute;
    top: 10px;
    right: 10px;
    font-size: 12px;
    font-weight: 600;
    color: var(--nexus-title);
    background: rgba(0, 0, 0, 0.7);
    padding: 2px 6px;
    border-radius: 4px;
}

.nexus-content {
    padding: 12px;
    display: flex;
    flex-direction: column;
    flex-grow: 1;
    gap: 8px;
}

.nexus-card-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--nexus-title);
    margin: 0;
    cursor: pointer;
}
.nexus-card-title:hover { text-decoration: underline; }

.nexus-desc {
    font-size: 12px;
    color: var(--nexus-muted);
    line-height: 1.4;
    margin: 0;
    flex-grow: 1;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.nexus-costs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 5px;
}
.nexus-cost-item {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    color: var(--nexus-text);
    font-family: monospace;
}
.nexus-cost-item.no { color: var(--nexus-red); }

.nexus-time {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: var(--nexus-muted);
    margin-top: 5px;
}

.nexus-max-build {
    font-size: 11px;
    color: var(--nexus-text);
    background: rgba(0, 0, 0, 0.2);
    padding: 6px 8px;
    border-left: 3px solid var(--nexus-blue);
    border-radius: 4px;
    margin-top: 4px;
}

/* ====== Formulario e Inputs ====== */
.nexus-input-row {
    display: flex;
    gap: 6px;
    margin-top: 8px;
    margin-bottom: 6px;
}
.nexus-input {
    flex-grow: 1;
    padding: 6px 8px;
    background: rgba(0, 0, 0, 0.4);
    border: 1px solid var(--nexus-border);
    border-radius: 6px;
    color: #ffffff;
    font-family: monospace;
    font-size: 13px;
    font-weight: 700;
    text-align: center;
    outline: none;
    width: 100%;
    min-width: 0;
}
.nexus-input:focus { border-color: var(--nexus-blue); }
.nexus-max-btn {
    padding: 6px 10px;
    background: #21262d;
    border: 1px solid var(--nexus-border);
    border-radius: 6px;
    color: var(--nexus-blue);
    font-weight: 700;
    font-size: 11px;
    cursor: pointer;
    white-space: nowrap;
}
.nexus-max-btn:hover { background: #30363d; color: var(--nexus-blue-h); }

/* ====== Botones de Acción ====== */
.nexus-actions {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 10px;
}
.nexus-btn-upgrade {
    display: block;
    width: 100%;
    padding: 8px;
    background: var(--nexus-blue);
    color: #ffffff;
    text-align: center;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    border: none;
    cursor: pointer;
    transition: background 0.2s;
}
.nexus-btn-upgrade:hover { background: var(--nexus-blue-h); }
.nexus-btn-upgrade.disabled { background: var(--nexus-border); color: var(--nexus-muted); cursor: not-allowed; }

.nexus-btn-improve {
    display: block;
    width: 100%;
    padding: 8px;
    background: #21262d;
    color: var(--nexus-muted);
    text-align: center;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    border: 1px solid var(--nexus-border);
    cursor: pointer;
    transition: background 0.2s;
}
.nexus-btn-improve:hover { background: #30363d; color: var(--nexus-title); }

/* ====== v5.9.1: Botones del HERO (Mejoras + Planetario) ====== */
.nexus-wrap .aui_hero_row {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
}
.aui_hero_actions {
    margin-left: auto;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}
.aui_hbtn {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    text-decoration: none;
    white-space: nowrap;
    transition: all .22s ease;
    text-shadow: 0 1px 2px rgba(0, 0, 0, .4);
}
.aui_hbtn i { font-size: 13px; line-height: 1; }
.aui_hbtn_planetario {
    background: rgba(28, 36, 56, .9);
    border: 1px solid rgba(0, 224, 255, .35);
    color: #eaf6ff;
}
.aui_hbtn_planetario:hover {
    background: rgba(0, 102, 204, .85);
    border-color: rgba(0, 224, 255, .7);
    box-shadow: 0 0 16px rgba(0, 224, 255, .45);
    color: #ffffff;
}
.aui_hbtn_mejoras {
    background: rgba(120, 53, 15, .55);
    border: 1px solid rgba(251, 191, 36, .45);
    color: #fbbf24;
}
.aui_hbtn_mejoras:hover {
    background: rgba(180, 83, 9, .8);
    border-color: rgba(251, 191, 36, .8);
    box-shadow: 0 0 16px rgba(251, 191, 36, .4);
    color: #ffffff;
}

/* ====== MÓVIL: 2 COLUMNAS EXACTAS ====== */
@media (max-width: 768px) {
    .aui_hero_actions { width: 100%; margin-left: 0; justify-content: flex-start; }
    .aui_hbtn { padding: 6px 12px; font-size: 10px; }
    .nexus-grid {
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
    }
    .nexus-card-img { height: 110px; }
    .nexus-content { padding: 8px; }
    .nexus-card-title { font-size: 13px; }
    .nexus-desc { display: none; }
    .nexus-costs { gap: 4px; }
    .nexus-cost-item { font-size: 10px; }

    .nexus-wrap .aui_table td { font-size: 11px; padding: 4px; }
    .nexus-input { font-size: 11px; padding: 4px; }
    .nexus-max-btn { font-size: 9px; padding: 4px 6px; }
    .nexus-btn-upgrade, .nexus-btn-improve { padding: 6px; font-size: 10px; }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: adaptación de Hangar / Defensas (estilo Cartas de Héroe) — las fotos de naves y defensas se mantienen ═══ */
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
.aui_hbtn{background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:10px}
.nexus-wrap .aui_box{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.nexus-card{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.nexus-card:hover{border-color:rgba(0,240,255,.45)}
</style>
{/literal}

<div class="nexus-wrap">

    {* ================== HERO (estilo Banco v2.4.3) ================== *}
    <div class="aui_hero">
        <div class="aui_hero_row">
            <div class="aui_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{if $mode == 'defense'}<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>{else}<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>{/if}</svg></div>
            <div class="aui_hero_title">
                <h2>{if $mode == 'defense'}Defensas{else}Hangar{/if}</h2>
                <div class="sub">{if $mode == 'defense'}Construye las defensas de tu planeta{else}Construye las naves de tu flota{/if}</div>
            </div>
            {* ==== v5.9.1: MEJORAS al lado de PLANETARIO (Hangar y Defensas) ==== *}
            <div class="aui_hero_actions">
                <a href="game.php?page=improvements" class="aui_hbtn aui_hbtn_mejoras" title="Abrir el sistema de Mejoras"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg> Mejoras</a>
                <a href="game.php?page=planet" class="aui_hbtn aui_hbtn_planetario" title="Abrir Planetario"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg> Planetario</a>
            </div>
        </div>
    </div>

    {* ================== BOTONES SUPERIORES (estilo Banco v2.4.3) ==================
       v6.1 — Barra de navegación entre las 4 secciones de flota:
       desde cualquiera (Hangar, Defensas, Base de flotas, Simulador)
       se puede navegar entre todas, igual que Edificio/Recursos. *}
    <div class="aui_tabs">
        <a href="game.php?page=shipyard" class="aui_tab {if $mode != 'defense'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg> Hangar</a>
        <a href="game.php?page=shipyard&amp;mode=defense" class="aui_tab {if $mode == 'defense'}active{/if}"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg> Defensas</a>
        <a href="game.php?page=fleetTable" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="5" r="3"/><line x1="12" y1="22" x2="12" y2="8"/><path d="M5 12H2a10 10 0 0 0 20 0h-3"/></svg> Base de flotas</a>
        <a href="game.php?page=battleSimulator" class="aui_tab"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Simulador</a>
    </div>

    {* ================== SUB-BOTONES (SOLO EN HANGAR) ================== *}
    {if $mode != 'defense'}
    <div class="aui_tabs" id="shipyard-tabs">
        <div class="aui_tab active" data-filter="civil"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg> Naves Civiles</div>
        <div class="aui_tab" data-filter="combat"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg> Naves de Combate</div>
    </div>
    {/if}

    {* ============ Aviso: hangar en construcción ============ *}
    {if !$NotBuilding}
    <div class="aui_msg_warn" style="margin-bottom:20px;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg> {$LNG.bd_building_shipyard}</div>
    {/if}

    {* ================== COLA DE CONSTRUCCIÓN ================== *}
    {if !empty($BuildList)}
    <div class="aui_box" style="margin-bottom:20px;">
        <div class="aui_title" style="display:flex; justify-content:space-between; align-items:center;">
            <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.17a2 2 0 0 0-.59-1.42L12 12l-4.41 4.41A2 2 0 0 0 7 17.83V22"/><path d="M7 2v4.17a2 2 0 0 0 .59 1.42L12 12l4.41-4.41A2 2 0 0 0 17 6.17V2"/></svg> {$LNG.bd_operating}</span>
            <span id="timeleft"></span>
        </div>

        <form action="game.php?page=shipyard&amp;mode={$mode}" method="post">
            <input type="hidden" name="action" value="delete">
            <div style="font-size:11px; color:var(--nexus-orange); margin-bottom:8px;">{$LNG.bd_cancel_warning}</div>

            <select name="auftr[]" id="auftr" size="10" multiple>
                <option>&nbsp;</option>
            </select>
            <br>
            <button type="submit" class="aui_btn aui_btn_danger aui_btn_sm" style="margin-top:8px;">{$LNG.bd_cancel_send}</button>
        </form>
    </div>
    {/if}

    {* ================== FORMULARIO PRINCIPAL ================== *}
    <form action="game.php?page=shipyard&amp;mode={$mode}" method="post">

        {* ================== GRID DE TARJETAS ================== *}
        <div class="nexus-grid" id="shipyard-grid">
            {foreach $elementList as $ID => $Element}

            {* === LÓGICA DE CATEGORIZACIÓN (v5.9.2 — definitiva) === *}
            {assign var="cat" value="combat"}

            {* Naves Civiles (9): Carga pequeña (202), Carga grande (203), Colonizador
               (208), Reciclador (209), Satélite solar (212), Transporte Espacial (217),
               Mega-Reciclador (219), Recolector MO (220) y Súper Carguero (227).
               La Sonda de espionaje (210) es de COMBATE (decisión del propietario).
               Todo lo demás cae por defecto en Naves de Combate. *}
            {if $ID == 202 || $ID == 203 || $ID == 208 || $ID == 209 || $ID == 212 || $ID == 217 || $ID == 219 || $ID == 220 || $ID == 227}
                {assign var="cat" value="civil"}
            {/if}

            {if $mode == 'defense'}
                {assign var="cat" value="defense"}
            {/if}

            <div class="nexus-card" data-category="{$cat}" style="{if $mode != 'defense' && $cat != 'civil'}display: none;{/if}">

                {* Imagen *}
                <div class="nexus-card-img" style="background-image:url('{$dpath}gebaeude/{$ID}.gif');" onclick="return Dialog.info({$ID})">
                    {if $Element.available != 0}
                    <div class="nexus-level">Tienes: {$Element.available|number}</div>
                    {/if}
                </div>

                {* Contenido *}
                <div class="nexus-content">
                    <h3 class="nexus-card-title tooltip"
                        data-tooltip-content="<div style='max-width:220px;'>{$LNG.shortDescription.{$ID}|replace:'&quot;':'&#39;'}<br><br>{$LNG.bd_remaining}<br>{foreach $Element.costOverflow as $ResType => $ResCount}{$LNG.tech.{$ResType}}: <b>{$ResCount|number}</b><br>{/foreach}</div>"
                        onclick="return Dialog.info({$ID})">
                        {$LNG.tech.{$ID}}
                    </h3>

                    <p class="nexus-desc">{$LNG.shortDescription.{$ID}|replace:'&quot;':''}</p>

                    {* Costos CON ICONOS ACTUALIZADOS *}
                    <div class="nexus-costs">
                        {foreach $Element.costResources as $RessID => $RessAmount}
                        <div class="nexus-cost-item {if $Element.costOverflow[$RessID] > 0}no{/if}" title="{$LNG.tech.{$RessID}}: {$RessAmount|number}">
                            {* ACTUALIZACIÓN DE ICONOS: Norio (ID 932) y Germanio (ID 933) *}
                            <span>{if $RessID == 901}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l8.7 5v10L12 22l-8.7-5V7z"/><circle cx="12" cy="12" r="3.5"/></svg>{elseif $RessID == 902}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg>{elseif $RessID == 903}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v6L4.5 19a2 2 0 0 0 1.8 2.9h11.4a2 2 0 0 0 1.8-2.9L14 9V3"/><line x1="8.5" y1="3" x2="15.5" y2="3"/><line x1="7.5" y1="14" x2="16.5" y2="14"/></svg>{elseif $RessID == 911}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg>{elseif $RessID == 921}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg>{elseif $RessID == 922}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg>{elseif $RessID == 932}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/><path d="M5 12h14"/></svg>{elseif $RessID == 933}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/></svg>{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/><path d="M5 12h14"/></svg>{/if}</span>
                            <span>{shortly_number($RessAmount)}</span>
                        </div>
                        {/foreach}
                    </div>

                    {* Tiempo *}
                    <div class="nexus-time">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> {$LNG.fgf_time}:</span>
                        <span>
                            {assign var="totalSecs" value=$Element.elementTime}
                            {math equation="floor(s/86400)" s=$totalSecs assign="tDays"}
                            {math equation="floor((s%86400)/3600)" s=$totalSecs assign="tHours"}
                            {math equation="floor((s%3600)/60)" s=$totalSecs assign="tMinutes"}
                            {math equation="floor(s%60)" s=$totalSecs assign="tSecs"}
                            {if $tDays > 0}{$tDays}d {/if}{$tHours|string_format:"%02d"}h {$tMinutes|string_format:"%02d"}m {$tSecs|string_format:"%02d"}s
                        </span>
                    </div>

                    <div class="nexus-max-build">
                        {$LNG.bd_max_ships_long}: <b>{$Element.maxBuildable|number}</b>
                    </div>

                    {* Footer: input + botón Max + CONSTRUIR + mejoras *}
                    <div class="nexus-actions">
                        {if $Element.AlreadyBuild}
                            <button class="nexus-btn-improve disabled" style="color:var(--nexus-red); border-color:var(--nexus-red);">{$LNG.bd_protection_shield_only_one}</button>
                        {elseif $NotBuilding && $Element.buyable}
                            <div class="nexus-input-row">
                                <input type="text" class="nexus-input" name="fmenge[{$ID}]" id="input_{$ID}" value="0" tabindex="{$Element@iteration}">
                                <button type="button" class="nexus-max-btn" onclick="document.getElementById('input_{$ID}').value = '{$Element.maxBuildable}';">{$LNG.bd_max_ships}</button>
                            </div>
                            {* Botón de construir individual *}
                            <button type="submit" class="nexus-btn-upgrade">{$LNG.bd_build_ships}</button>
                        {else}
                            <button class="nexus-btn-upgrade disabled">{$LNG.bd_build_ships}</button>
                        {/if}

                        {* Botón de mejoras *}
                        <a href="game.php?page=improvements&amp;unit_id={$ID}" class="nexus-btn-improve">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 7.9L5.7 20.2a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-8z"/></svg> {$LNG.improvements_btn|default:'MEJORA'}
                        </a>
                    </div>
                </div>
            </div>
            {/foreach}
        </div>

    </form>

</div>

{* ================== JAVASCRIPT DE FILTRADO (v6.1) ==================
   v6.1 — La pestaña activa (Naves Civiles / Naves de Combate) se
   guarda en localStorage al hacer click y antes de enviar cualquier
   formulario. Al encolar naves la página recarga y el usuario se
   QUEDA en la pestaña donde estaba: si marcó "Naves de Combate" y
   crea una nave de combate, NO vuelve a "Naves Civiles". *}
{if $mode != 'defense'}
<script>
document.addEventListener('DOMContentLoaded', function() {
    var TAB_KEY = 'astroio_tab_shipyard_fleet';
    const filterBtns = document.querySelectorAll('#shipyard-tabs .aui_tab[data-filter]');
    const cards = document.querySelectorAll('.nexus-card');

    function filterCards(filter) {
        cards.forEach(card => {
            if (card.getAttribute('data-category') === filter) {
                card.style.display = 'flex';
            } else {
                card.style.display = 'none';
            }
        });
    }

    function activateTab(filter) {
        filterBtns.forEach(b => b.classList.toggle('active', b.getAttribute('data-filter') === filter));
        filterCards(filter);
    }

    filterBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const filter = this.getAttribute('data-filter');
            try { localStorage.setItem(TAB_KEY, filter); } catch (e) {}
            activateTab(filter);
        });
    });

    // Restaurar la última pestaña usada (evita el salto a "Naves Civiles" tras encolar)
    let savedTab = null;
    try { savedTab = localStorage.getItem(TAB_KEY); } catch (e) {}
    const validTab = Array.from(filterBtns).some(t => t.getAttribute('data-filter') === savedTab);
    activateTab(validTab ? savedTab : 'civil');

    // Guardar la pestaña activa antes de enviar CUALQUIER formulario
    // (construir naves / cancelar cola) para conservarla tras el reload
    document.querySelectorAll('form').forEach(f => {
        f.addEventListener('submit', function() {
            const active = document.querySelector('#shipyard-tabs .aui_tab.active');
            if (active) {
                try { localStorage.setItem(TAB_KEY, active.getAttribute('data-filter')); } catch (e) {}
            }
        });
    });
});
</script>
{/if}

{/block}

{block name="script" append}
<script type="text/javascript">
data            = {$BuildList|json};
bd_operating    = '{$LNG.bd_operating}';
bd_available    = '{$LNG.bd_available}';
</script>
{if !empty($BuildList)}
<script src="scripts/base/bcmath.js"></script>
<script src="scripts/game/shipyard.js"></script>
<script type="text/javascript">
 $(function() {
    ShipyardInit();
});
</script>
{/if}
</div>

{/block}