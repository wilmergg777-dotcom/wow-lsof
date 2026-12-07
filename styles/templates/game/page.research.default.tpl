{block name="title" prepend}{$LNG.lm_research}{/block}
{block name="content"}

{* ============================================================
   ASTROIO RESEARCH v5.9 — SHELL ESTILO BANCO (hero + tabs + cola)
   NOTA: las TARJETAS NEXUS de cada investigación NO se tocan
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

/* ====== Contenedor principal ====== */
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
.tag-basic { background: rgba(31, 111, 235, 0.1); color: var(--nexus-blue); border-color: rgba(31, 111, 235, 0.3); }
.tag-propulsion { background: rgba(0, 224, 255, 0.1); color: #00e0ff; border-color: rgba(0, 224, 255, 0.3); }
.tag-combat { background: rgba(248, 81, 73, 0.1); color: var(--nexus-red); border-color: rgba(248, 81, 73, 0.3); }
.tag-advanced { background: rgba(163, 113, 247, 0.1); color: #a371f7; border-color: rgba(163, 113, 247, 0.3); }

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

/* ====== Botones ====== */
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
    .nexus-desc { display: none; }
    .nexus-costs { gap: 4px; }
    .nexus-cost-item { font-size: 10px; }

    .nexus-wrap .aui_table td { font-size: 11px; padding: 4px; }
}
</style>

<div class="nexus-wrap">

    {* ================== CABECERA SUPERIOR (estilo Banco v2.4.3) ================== *}
    <div class="aui_hero">
        <div class="aui_hero_row">
            <div class="aui_hero_icon"><i class="fas fa-flask"></i></div>
            <div class="aui_hero_title">
                <h2>Investigaciones</h2>
                <div class="sub">Desbloquea nuevas tecnologías para tu imperio</div>
                <div class="aui_chips">
                    <span class="aui_chip"><i class="fas fa-hourglass-half"></i> En cola: <b>{count($Queue)}</b></span>
                </div>
            </div>
            <a href="game.php?page=planet" class="aui_btn aui_btn_ghost"><i class="fas fa-globe"></i> Planetario</a>
        </div>
    </div>

    {* ================== CAMBIO DE SECCIÓN: INVESTIGACIÓN / ÁRBOL (v6.0) ==================
       Botones con el estilo de píldoras de la foto 4 (aui_tab).
       - En INVESTIGACIÓN el activo es "Investigación".
       - "Árbol tecnológico" manda directo al árbol, donde salen estos
         mismos botones con "Árbol tecnológico" activo. *}
    <div class="aui_tabs" style="margin-bottom:4px;">
        <a class="aui_tab active" href="game.php?page=research"><i class="fas fa-flask"></i> Investigación</a>
        <a class="aui_tab" href="game.php?page=techtree"><i class="fas fa-sitemap"></i> Árbol tecnológico</a>
    </div>

    {* ================== BARRA DE FILTROS (estilo Banco v2.4.3) ================== *}
    <div class="aui_tabs" id="research-tabs">
        <div class="aui_tab active" data-filter="basic"><i class="fas fa-bolt"></i> Básica</div>
        <div class="aui_tab" data-filter="propulsion"><i class="fas fa-rocket"></i> Propulsión</div>
        <div class="aui_tab" data-filter="combat"><i class="fas fa-fighter-jet"></i> Combate</div>
        <div class="aui_tab" data-filter="advanced"><i class="fas fa-space-shuttle"></i> Avanzada</div>
    </div>

    {* ================== COLA DE INVESTIGACIÓN ================== *}
    {if !empty($Queue)}
    <div class="aui_box" style="margin-bottom:20px;">
        <div class="aui_title"><i class="fas fa-hourglass-half"></i> Cola de Investigación</div>
        <table class="aui_table" style="margin-top:6px;">
            {foreach $Queue as $List}
            {$ID = $List.element}
            <tr>
                <td style="width:70%;">
                    <b class="queue-item-name" {if !$IsFullQueue && !$IsLabinBuild}data-requeue="requeue-{$List@iteration}"{/if} title="Click para encolar otra investigación de {$LNG.tech.{$ID}} sin buscarla en la lista">{$List@iteration}. {$LNG.tech.{$ID}} {$List.level}</b>
                    {if $List@first}
                    <div id="progressbar" data-time="{$List.resttime}"></div>
                    {/if}
                    {* v6.0 — Re-encolar: un click en la cola pone OTRO nivel de la misma
                       investigación en cola, sin buscar la tarjeta ni darle a Mejorar *}
                    {if !$IsFullQueue && !$IsLabinBuild}
                    <div class="queue-requeue">
                        <form action="game.php?page=research" method="post" id="requeue-{$List@iteration}" class="queue-requeue-form">
                            <input type="hidden" name="cmd" value="insert">
                            <input type="hidden" name="tech" value="{$ID}">
                        </form>
                        <span class="queue-requeue-link" data-requeue="requeue-{$List@iteration}">
                            <i class="fas fa-plus-circle"></i> Encolar otra de {$LNG.tech.{$ID}}
                        </span>
                    </div>
                    {/if}
                </td>
                <td style="text-align:right;">
                    {if $List@first}
                    <span id="time" data-time="{$List.time}"></span>
                    <form action="game.php?page=research" method="post" style="display:inline; margin-left:10px;">
                        <input type="hidden" name="cmd" value="cancel">
                        <button type="submit" class="aui_btn aui_btn_danger aui_btn_sm">{$LNG.bd_cancel}</button>
                    </form>
                    {else}
                    <form action="game.php?page=research" method="post" style="display:inline;">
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

    {* Aviso: laboratorio en construcción *}
    {if $IsLabinBuild}
    <div class="aui_msg_err" style="margin-bottom:20px;"><i class="fas fa-exclamation-triangle"></i> {$LNG.bd_building_lab}</div>
    {/if}

    {* ================== GRID DE TARJETAS ================== *}
    <div class="nexus-grid" id="research-grid">
        {foreach $ResearchList as $ID => $Element}
        
        {* === LÓGICA DE CATEGORIZACIÓN === *}
        {assign var="cat" value="basic"}
        {assign var="tagClass" value="tag-basic"}
        {assign var="tagText" value="BÁSICA"}

        {* 1. PROPULSIÓN *}
        {if $ID == 115 || $ID == 117 || $ID == 118}
            {assign var="cat" value="propulsion"}
            {assign var="tagClass" value="tag-propulsion"}
            {assign var="tagText" value="PROPULSIÓN"}

        {* 2. COMBATE *}
        {elseif $ID == 109 || $ID == 110 || $ID == 111}
            {assign var="cat" value="combat"}
            {assign var="tagClass" value="tag-combat"}
            {assign var="tagText" value="COMBATE"}

        {* 3. AVANZADA *}
        {elseif $ID == 106 || $ID == 108 || $ID == 124 || $ID == 199 || $ID == 123 || $ID == 125}
            {assign var="cat" value="advanced"}
            {assign var="tagClass" value="tag-advanced"}
            {assign var="tagText" value="AVANZADA"}
        {/if}

        <div class="nexus-card" data-category="{$cat}" style="display: none;">
            <div class="nexus-card-img" style="background-image:url('{$dpath}gebaeude/{$ID}.gif');" onclick="return Dialog.info({$ID})">
                {if $Element.level > 0}
                <div class="nexus-level">Lv. {$Element.level}{if $Element.maxLevel != 255} &rarr; {$Element.maxLevel}{/if}</div>
                {else}
                <div class="nexus-level">Lv. 0 &rarr; 1</div>
                {/if}
            </div>

            <div class="nexus-content">
                <h3 class="nexus-card-title" onclick="return Dialog.info({$ID})">{$LNG.tech.{$ID}}</h3>
                <span class="nexus-tag {$tagClass}">{$tagText}</span>
                
                <p class="nexus-desc">{$LNG.shortDescription.{$ID}|replace:'&quot;':''}</p>

                <div class="nexus-costs">
                    {foreach $Element.costResources as $RessID => $RessAmount}
                    <div class="nexus-cost-item {if $Element.costOverflow[$RessID] > 0}no{/if}" title="{$LNG.tech.{$RessID}}">
                        <span>{if $RessID == 901}🔩{elseif $RessID == 902}💎{elseif $RessID == 903}⚗️{elseif $RessID == 911}⚡{elseif $RessID == 921}🌌{elseif $RessID == 922}💰{else}🧱{/if}</span>
                        <span>{shortly_number($RessAmount)}</span>
                    </div>
                    {/foreach}
                </div>

                <div class="nexus-time">
                    <span>⏱ {$LNG.fgf_time}:</span>
                    <span>
                        {assign var="totalSecs" value=$Element.elementTime}
                        {math equation="floor(s/86400)" s=$totalSecs assign="tDays"}
                        {math equation="floor((s%86400)/3600)" s=$totalSecs assign="tHours"}
                        {math equation="floor((s%3600)/60)" s=$totalSecs assign="tMinutes"}
                        {math equation="floor(s%60)" s=$totalSecs assign="tSecs"}
                        {if $tDays > 0}{$tDays}d {/if}{$tHours|string_format:"%02d"}h {$tMinutes|string_format:"%02d"}m {$tSecs|string_format:"%02d"}s
                    </span>
                </div>

                <div class="nexus-actions">
                    {if $Element.maxLevel == $Element.levelToBuild}
                        <button class="nexus-btn-upgrade disabled">Max Level</button>
                    {elseif $IsLabinBuild || $IsFullQueue || !$Element.buyable}
                        <button class="nexus-btn-upgrade disabled">Working...</button>
                    {else}
                        <form action="game.php?page=research" method="post" style="margin:0;">
                            <input type="hidden" name="cmd" value="insert">
                            <input type="hidden" name="tech" value="{$ID}">
                            <button type="submit" class="nexus-btn-upgrade">
                                &uarr; {if $Element.level == 0}Investigar{else}Mejorar a Nv. {$Element.levelToBuild + 1}{/if}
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
   - La pestaña activa (Básica/Propulsión/Combate/Avanzada) se guarda en
     localStorage. Al encolar una investigación la página recarga y el
     usuario se QUEDA en la pestaña donde estaba (ej: Combate), sin que
     salte automáticamente a Básica.
   - Click en cualquier item de la cola = encolar otra investigación
     del mismo tipo (atajo para no buscar la tarjeta).
=*}
<script>
document.addEventListener('DOMContentLoaded', function() {
    var TAB_KEY = 'astroio_tab_research';
    var filterBtns = document.querySelectorAll('#research-tabs .aui_tab');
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

    // Restaurar la última pestaña usada (evita el salto a "Básica" tras encolar)
    let savedTab = null;
    try { savedTab = localStorage.getItem(TAB_KEY); } catch (e) {}
    const validTab = Array.from(filterBtns).some(t => t.getAttribute('data-filter') === savedTab);
    activateTab(validTab ? savedTab : 'basic');

    // Guardar la pestaña activa antes de enviar CUALQUIER formulario
    document.querySelectorAll('form').forEach(f => {
        f.addEventListener('submit', function() {
            const active = document.querySelector('#research-tabs .aui_tab.active');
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

{/block}

{block name="script" append}
    {if !empty($Queue)}
        <script src="scripts/game/research.js"></script>
    {/if}
{/block}