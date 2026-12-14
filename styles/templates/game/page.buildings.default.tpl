{block name="title" prepend}{$LNG.lm_buildings}{/block}
{block name="content"}

{* ============================================================
   ASTROIO BUILDINGS v5.9 — SHELL ESTILO BANCO (hero + tabs + cola)
   NOTA: las TARJETAS NEXUS de cada construcción NO se tocan
   (petición del propietario: el diseño de tarjeta se queda igual).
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
#time { color: #00e0ff !important; font-weight: bold; }
.aui_btn_sm { padding: 5px 12px; font-size: 10px; border-radius: 8px; }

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

.nexus-tag {
    display: inline-block;
    font-size: 10px;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    text-transform: uppercase;
    width: fit-content;
    border: 1px solid;
}
.tag-resource { background: rgba(210, 153, 34, 0.1); color: var(--nexus-orange); border-color: rgba(210, 153, 34, 0.3); }
.tag-utility  { background: rgba(139, 148, 158, 0.1); color: var(--nexus-muted); border-color: rgba(139, 148, 158, 0.3); }
.tag-military { background: rgba(248, 81, 73, 0.1); color: var(--nexus-red); border-color: rgba(248, 81, 73, 0.3); }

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

.nexus-btn-demolish {
    display: block;
    width: 100%;
    padding: 8px;
    background: #21262d;
    color: var(--nexus-red);
    text-align: center;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    border: 1px solid #30363d;
    cursor: pointer;
    transition: background 0.2s;
}
.nexus-btn-demolish:hover { background: #30363d; }
.nexus-btn-demolish.disabled { opacity: 0.5; cursor: not-allowed; }


/* ====== v6.0 — Re-encolar desde la cola (un click sobre el item) ====== */
.queue-item-name { cursor: pointer; }
.queue-item-name:hover { color: var(--nexus-blue-h); text-decoration: underline; }
.queue-requeue { margin-top: 6px; display: flex; align-items: center; gap: 6px; }
.queue-requeue-form { display: none; }
.queue-requeue-link {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    color: #00e0ff;
    cursor: pointer;
    background: rgba(0, 224, 255, 0.08);
    border: 1px solid rgba(0, 224, 255, 0.3);
    border-radius: 6px;
    padding: 3px 10px;
    transition: background 0.2s, color 0.2s;
}
.queue-requeue-link:hover { background: rgba(0, 224, 255, 0.18); color: #ffffff; }

/* ====== MÓVIL: 2 COLUMNAS EXACTAS ====== */
@media (max-width: 768px) {
    .nexus-grid {
        grid-template-columns: repeat(2, 1fr);
        gap: 10px;
    }
    .nexus-card-img { height: 120px; }
    .nexus-content { padding: 8px; }
    .nexus-card-title { font-size: 13px; }
    .nexus-desc { display: none; } /* Ocultar descripción en móvil para ahorrar espacio */
    .nexus-costs { gap: 4px; }
    .nexus-cost-item { font-size: 10px; }
}
</style>

<div class="nexus-wrap">

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: adaptación de Edificios (estilo Cartas de Héroe) — las fotos de los edificios se mantienen ═══ */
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
.nexus-card{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.nexus-card:hover{border-color:rgba(0,240,255,.45)}
</style>
{/literal}

    {* ================== CABECERA SUPERIOR (estilo Banco v2.4.3) ================== *}
    <div class="aui_hero">
        <div class="aui_hero_row">
            <div class="aui_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg></div>
            <div class="aui_hero_title">
                <h2>Edificios</h2>
                <div class="sub">Construye y mejora las estructuras de tu planeta</div>
                <div class="aui_chips">
                    <span class="aui_chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.17a2 2 0 0 0-.59-1.42L12 12l-4.41 4.41A2 2 0 0 0 7 17.83V22"/><path d="M7 2v4.17a2 2 0 0 0 .59 1.42L12 12l4.41-4.41A2 2 0 0 0 17 6.17V2"/></svg> En cola: <b>{count($Queue)}</b></span>
                </div>
            </div>
            <a href="game.php?page=planet" class="aui_btn aui_btn_ghost"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg> Planetario</a>
        </div>
    </div>
        
    {* ================== CAMBIO DE SECCIÓN: EDIFICIO / RECURSOS (v6.0) ==================
       Par de botones pedido por el propietario: "Edificio" y "Recursos".
       - En EDIFICIOS el activo es "Edificio".
       - "Recursos" manda directo a la página de recursos,
         donde salen estos mismos dos botones con "Recursos" activo. *}
    <div class="aui_tabs" style="margin-bottom:4px;">
        <a class="aui_tab active" href="game.php?page=buildings"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg> Edificio</a>
        <a class="aui_tab" href="game.php?page=resources"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Recursos</a>
    </div>

    {* ================== BARRA DE FILTROS (estilo Banco v2.4.3) ================== *}
    <div class="aui_tabs" id="building-tabs">
        <div class="aui_tab active" data-filter="resource"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Resource</div>
        <div class="aui_tab" data-filter="utility"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg> Utility</div>
        <div class="aui_tab" data-filter="military"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg> Military</div>
    </div>

    {* ================== COLA DE PRODUCCIÓN (estilo Banco v2.4.3) ================== *}
    {if !empty($Queue)}
    <div class="aui_box" style="margin-bottom:20px;">
        <div class="aui_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.17a2 2 0 0 0-.59-1.42L12 12l-4.41 4.41A2 2 0 0 0 7 17.83V22"/><path d="M7 2v4.17a2 2 0 0 0 .59 1.42L12 12l4.41-4.41A2 2 0 0 0 17 6.17V2"/></svg> Cola de Construcción</div>
        <table class="aui_table" style="margin-top:6px;">
            {foreach $Queue as $List}
            {$ID = $List.element}
            <tr>
                <td style="width:70%;">
                    <b class="queue-item-name" {if $CanBuildElement && $RoomIsOk}data-requeue="requeue-{$List@iteration}"{/if} title="Click para encolar otro nivel de {$LNG.tech.{$ID}} sin buscarlo en la lista">{$List@iteration}. {$LNG.tech.{$ID}} {$List.level}</b>
                    {if $List@first}
                    <div id="progressbar" data-time="{$List.resttime}"></div>
                    {/if}
                    {* v6.0 — Re-encolar: un click en la cola pone OTRO nivel del mismo
                       edificio en cola, sin buscar la tarjeta ni darle a Mejorar *}
                    {if $CanBuildElement && $RoomIsOk}
                    <div class="queue-requeue">
                        <form action="game.php?page=buildings" method="post" id="requeue-{$List@iteration}" class="queue-requeue-form">
                            <input type="hidden" name="cmd" value="insert">
                            <input type="hidden" name="building" value="{$ID}">
                        </form>
                        <span class="queue-requeue-link" data-requeue="requeue-{$List@iteration}">
                            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 8v8"/><path d="M8 12h8"/></svg> Encolar otro {$LNG.tech.{$ID}}
                        </span>
                    </div>
                    {/if}
                </td>
                <td style="text-align:right;">
                    {if $List@first}
                    <span id="time" data-time="{$List.time}"></span>
                    <form action="game.php?page=buildings" method="post" style="display:inline; margin-left:10px;">
                        <input type="hidden" name="cmd" value="cancel">
                        <button type="submit" class="aui_btn aui_btn_danger aui_btn_sm">{$LNG.bd_cancel}</button>
                    </form>
                    {else}
                    <form action="game.php?page=buildings" method="post" style="display:inline;">
                        <input type="hidden" name="cmd" value="remove">
                        <input type="hidden" name="listid" value="{$List@iteration}">
                        <button type="submit" class="aui_btn aui_btn_danger aui_btn_sm">{$LNG.bd_cancel}</button>
                    </form>
                    {/if}
                </td>
            </tr>
            {/foreach}
        </table>
    </div>
    {/if}

    {* ================== GRID DE TARJETAS ================== *}
    <div class="nexus-grid" id="building-grid">
        {foreach $BuildInfoList as $ID => $Element}
        
        {* === LÓGICA DE CATEGORIZACIÓN === *}
        {assign var="cat" value="utility"} {* Por defecto Utility *}
        {assign var="tagClass" value="tag-utility"}
        {assign var="tagText" value="UTILITY"}

        {* 1. RESOURCE (Metal 1, Cristal 2, Deuterio 3, Solar 4, Fusión 12, Norio 7, Germanio 17) *}
        {if $ID == 1 || $ID == 2 || $ID == 3 || $ID == 4 || $ID == 12 || $ID == 7 || $ID == 17}
            {assign var="cat" value="resource"}
            {assign var="tagClass" value="tag-resource"}
            {assign var="tagText" value="RESOURCE"}

        {* 2. MILITARY (Hangar 21, Silo 44) *}
        {elseif $ID == 21 || $ID == 44}
            {assign var="cat" value="military"}
            {assign var="tagClass" value="tag-military"}
            {assign var="tagText" value="MILITARY"}

        {* 3. UTILITY (Robots 14, Almacenes 22,23,24,25,26, Lab 31, Alianza 33, Terraformer 34) *}
        {elseif $ID == 14 || $ID == 22 || $ID == 23 || $ID == 24 || $ID == 25 || $ID == 26 || $ID == 31 || $ID == 33 || $ID == 34}
            {assign var="cat" value="utility"}
            {assign var="tagClass" value="tag-utility"}
            {assign var="tagText" value="UTILITY"}
        {/if}

        <div class="nexus-card" data-category="{$cat}" style="display: none;"> {* Oculto por defecto hasta que JS filtre *}
            {* Imagen *}
            <div class="nexus-card-img" style="background-image:url('{$dpath}gebaeude/{$ID}.gif');" onclick="return Dialog.info({$ID})">
                {if $Element.level > 0}
                <div class="nexus-level">Lv. {$Element.level}{if $Element.maxLevel != 255} &rarr; {$Element.maxLevel}{/if}</div>
                {else}
                <div class="nexus-level">Lv. 0 &rarr; 1</div>
                {/if}
            </div>

            {* Contenido *}
            <div class="nexus-content">
                <h3 class="nexus-card-title" onclick="return Dialog.info({$ID})">{$LNG.tech.{$ID}}</h3>
                <span class="nexus-tag {$tagClass}">{$tagText}</span>
                
                {* Descripción corta *}
                <p class="nexus-desc">{$LNG.shortDescription.{$ID}|replace:'&quot;':''}</p>

                {* Producción (Energía) *}
                {if !empty($Element.infoEnergy)}
                <div style="font-size:12px; color:var(--nexus-muted); margin-top:5px;">
                    {$Element.infoEnergy}
                </div>
                {/if}

                {* Costos *}
                <div class="nexus-costs">
                    {foreach $Element.costResources as $RessID => $RessAmount}
                    <div class="nexus-cost-item {if $Element.costOverflow[$RessID] > 0}no{/if}" title="{$LNG.tech.{$RessID}}">
                        <span>{if $RessID == 901}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l8.7 5v10L12 22l-8.7-5V7z"/><circle cx="12" cy="12" r="3.5"/></svg>{elseif $RessID == 902}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18"/><path d="M12 21 8.5 9 12 3l3.5 6z"/></svg>{elseif $RessID == 903}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3v6L4.5 19a2 2 0 0 0 1.8 2.9h11.4a2 2 0 0 0 1.8-2.9L14 9V3"/><line x1="8.5" y1="3" x2="15.5" y2="3"/><line x1="7.5" y1="14" x2="16.5" y2="14"/></svg>{elseif $RessID == 911}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg>{elseif $RessID == 921}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg>{elseif $RessID == 922}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg>{else}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/></svg>{/if}</span>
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

                {* Botones de Acción *}
                <div class="nexus-actions">
                    {if $Element.maxLevel == $Element.levelToBuild}
                        <button class="nexus-btn-upgrade disabled">Max Level</button>
                    {elseif ($isBusy.research && ($ID == 6 || $ID == 31)) || ($isBusy.shipyard && ($ID == 15 || $ID == 21))}
                        <button class="nexus-btn-upgrade disabled">Working...</button>
                    {elseif !$RoomIsOk}
                        <button class="nexus-btn-upgrade disabled">No Fields</button>
                    {elseif $CanBuildElement && $Element.buyable}
                        <form action="game.php?page=buildings" method="post" style="margin:0;">
                            <input type="hidden" name="cmd" value="insert">
                            <input type="hidden" name="building" value="{$ID}">
                            <button type="submit" class="nexus-btn-upgrade">
                                &uarr; {if $Element.level == 0}Upgrade to Lv. 1{else}Upgrade to Lv. {$Element.levelToBuild + 1}{/if}
                            </button>
                        </form>
                    {else}
                        <button class="nexus-btn-upgrade disabled">
                            &uarr; {if $Element.level == 0}Upgrade to Lv. 1{else}Upgrade to Lv. {$Element.levelToBuild + 1}{/if}
                        </button>
                    {/if}

                    {if $Element.level > 0 && $ID != 43 && ($ID != 44 || $HaveMissiles)}
                        {* v7.56 FIX: antes el boton llamaba a Dialog.info(ID, true)
                           que SOLO abre el popup de informacion (el 2do argumento
                           se ignora) y la demolicion nunca se enviaba. Ahora manda
                           el POST real que el controlador espera: cmd=destroy. *}
                        <form action="game.php?page=buildings" method="post" style="margin:0;display:inline-flex;" onsubmit="return confirm('¿Demoler 1 nivel de este edificio?\n\nCuesta la mitad de los recursos del nivel actual (se pagan ahora).\nAl terminar, el nivel baja en 1 y se libera 1 campo del planeta.');">
                            <input type="hidden" name="cmd" value="destroy">
                            <input type="hidden" name="building" value="{$ID}">
                            <button type="submit" class="nexus-btn-demolish">
                                &darr; Demolish Lv. {$Element.level}
                            </button>
                        </form>
                    {/if}
                </div>
            </div>
        </div>
        {/foreach}
    </div>
</div>

{* ================== JAVASCRIPT DE FILTRADO (v6.0) ==================
   v6.0:
   - La pestaña activa (Resource/Utility/Military) se guarda en
     localStorage. Al encolar el juego recarga la página y el usuario
     se QUEDA en la pestaña donde estaba (ej: Military), sin que salte
     automáticamente a Recursos.
   - Click en cualquier item de la cola = encolar otro nivel del mismo
     edificio (atajo para no buscar la tarjeta y darle a Mejorar).
=*}
<script>
document.addEventListener('DOMContentLoaded', function() {
    var TAB_KEY = 'astroio_tab_buildings';
    var filterBtns = document.querySelectorAll('#building-tabs .aui_tab');
    var cards = document.querySelectorAll('.nexus-card');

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

    // Restaurar la última pestaña usada (evita el salto a "Resource" tras encolar)
    let savedTab = null;
    try { savedTab = localStorage.getItem(TAB_KEY); } catch (e) {}
    const validTab = Array.from(filterBtns).some(t => t.getAttribute('data-filter') === savedTab);
    activateTab(validTab ? savedTab : 'resource');

    // Guardar la pestaña activa antes de enviar CUALQUIER formulario
    // (insert / cancel / remove / demoler) para conservarla tras el reload
    document.querySelectorAll('form').forEach(f => {
        f.addEventListener('submit', function() {
            const active = document.querySelector('#building-tabs .aui_tab.active');
            if (active) {
                try { localStorage.setItem(TAB_KEY, active.getAttribute('data-filter')); } catch (e) {}
            }
        });
    });

    // v6.0 — Re-encolar con un click sobre el item de la cola
    document.querySelectorAll('[data-requeue]').forEach(el => {
        el.addEventListener('click', function() {
            const form = document.getElementById(this.getAttribute('data-requeue'));
            if (form) form.submit();
        });
    });
});
</script>
</div>

{/block}