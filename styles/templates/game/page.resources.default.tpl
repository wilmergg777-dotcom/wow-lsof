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

/* ====== Layout principal + barra lateral ====== */
.astrores_layout {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 300px;
    gap: 14px;
    align-items: start;
    margin-top: 10px;
}
.astrores_main, .astrores_side { min-width: 0; }
.astrores_side {
    display: flex;
    flex-direction: column;
    gap: 14px;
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
    font-size: 11px;
    min-width: 560px;
}
.astrores_table thead tr {
    background: linear-gradient(135deg, #004488, #0077cc);
}
.astrores_table thead th {
    padding: 6px 8px;
    font-weight: 700;
    font-size: 10px;
    letter-spacing: 0.3px;
    text-align: center;
    color: #ffffff;
    border-bottom: 1px solid #00ccff;
    white-space: nowrap;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
}
.astrores_table thead th:first-child { text-align: left; padding-left: 10px; }
.astrores_table tbody tr {
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(0, 204, 255, 0.06);
    transition: 0.15s ease;
}
.astrores_table tbody tr:hover { background: rgba(0, 204, 255, 0.07); }
.astrores_table tbody td {
    padding: 6px 8px;
    text-align: center;
    color: #cbd5e1;
    vertical-align: middle;
    line-height: 1.2;
    white-space: nowrap;
}
.astrores_table tbody td:first-child { text-align: left; padding-left: 10px; }

/* Nombre de instalación con icono */
.astrores_el {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-weight: 600;
    color: #e2e8f0;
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
    padding: 3px 5px;
    background: rgba(0, 0, 0, 0.5);
    border: 1px solid rgba(0, 204, 255, 0.35);
    border-radius: 6px;
    color: #ffffff;
    font-weight: 700;
    font-size: 10px;
    font-family: inherit;
    cursor: pointer;
    outline: none;
    transition: 0.25s ease;
    width: 100%;
    max-width: 70px;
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
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin-top: 12px;
}
.astrores_total_chip {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 8px 10px;
}
.astrores_total_chip .ico { font-size: 15px; }
.astrores_total_chip .lbl { font-size: 9px; color: #8b949e; text-transform: uppercase; letter-spacing: 0.5px; }
.astrores_total_chip .val { font-size: 12px; font-weight: 800; color: #ffffff; font-family: 'Courier New', monospace; }

.astrores_save_row { text-align: right; margin-top: 12px; }

/* ====== Barra lateral: Balance Energético ====== */
.astrores_balance_row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 7px 0;
    border-bottom: 1px solid rgba(30, 41, 59, 0.7);
    font-size: 11px;
}
.astrores_balance_row:last-child { border-bottom: none; }
.astrores_balance_row .lbl { color: #8b949e; font-weight: 600; }
.astrores_balance_row .val { font-family: 'Courier New', monospace; font-weight: 800; font-size: 12px; }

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

/* ====== Responsive ====== */
@media (max-width: 1100px) {
    .astrores_layout { grid-template-columns: 1fr; }
    .astrores_side { flex-direction: row; flex-wrap: wrap; }
    .astrores_side > .aui_box { flex: 1 1 260px; }
}
@media (max-width: 640px) {
    .astrores_wrap { padding: 10px; }
    .astrores_totals { grid-template-columns: repeat(2, 1fr); }
    .astrores_side { flex-direction: column; }
    .astrores_side > .aui_box { flex: 0 0 auto; }
    .astrores_table { min-width: 520px; }
}
</style>

<div class="astrores_wrap">

    {* ================== CABECERA (como la foto 2: "Mi planeta") ================== *}
    <div class="aui_hero">
        <div class="aui_hero_row">
            <div class="aui_hero_icon"><i class="fas fa-globe"></i></div>
            <div class="aui_hero_title">
                <h2>Mi planeta</h2>
                <div class="sub">Edificios, producción y almacenamiento.</div>
                <div class="aui_chips">
                    <span class="aui_chip {if $energyAvailable >= 0}green{else}red{/if}"><i class="fas fa-bolt"></i> Energía disponible: <b>{if $energyAvailable > 0}+{/if}{$energyAvailable|number}</b></span>
                </div>
            </div>
        </div>
    </div>

    {* ================== CAMBIO DE SECCIÓN: EDIFICIO / RECURSOS ==================
       Igual que en Edificios: aquí el activo es "Recursos" y
       "Edificio" manda directo a la página de edificios. *}
    <div class="aui_tabs" style="margin-bottom:4px;">
        <a class="aui_tab" href="game.php?page=buildings"><i class="fas fa-cubes"></i> Edificio</a>
        <a class="aui_tab active" href="game.php?page=resources"><i class="fas fa-bolt"></i> Recursos</a>
    </div>

    <div class="astrores_layout">

        {* ================== COLUMNA PRINCIPAL ================== *}
        <div class="astrores_main">
            <div class="aui_box">
                <div class="astrores_headrow">
                    <span class="aui_title"><i class="fas fa-bolt"></i> Producción por Instalación</span>
                    <div class="astrores_quickbtns">
                        <button type="button" class="astrores_quickbtn green" data-setpercent="10">✓ 100%</button>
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
                                    <th>⚡ Energía</th>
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
                                            <img src="{$dpath}gebaeude/{$productionID}.gif" alt="" onerror="this.style.display='none'">
                                            {$LNG.tech.$productionID}
                                        </span>
                                    </td>
                                    <td>{$productionRow.elementLevel}</td>
                                    <td>
                                        {html_options name="prod[`$productionID`]" options=$prodSelector selected=$productionRow.prodLevel class="astrores_select"}
                                    </td>
                                    <td>
                                        <span class="{if $productionRow.production.911 > 0}astrores_val_pos{elseif $productionRow.production.911 < 0}astrores_val_neg{else}astrores_val_neu{/if}">
                                            {$productionRow.production.911|number}
                                        </span>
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
                            <span class="ico">🔩</span>
                            <span>
                                <span class="lbl">Metal</span><br>
                                <span class="val">{shortly_number($totalProduction.901)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico">💎</span>
                            <span>
                                <span class="lbl">Cristal</span><br>
                                <span class="val">{shortly_number($totalProduction.902)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico">⚗️</span>
                            <span>
                                <span class="lbl">Deuterio</span><br>
                                <span class="val">{shortly_number($totalProduction.903)}</span>
                            </span>
                        </div>
                        <div class="astrores_total_chip">
                            <span class="ico">⚡</span>
                            <span>
                                <span class="lbl">Energía</span><br>
                                <span class="val">{shortly_number($totalProduction.911)}</span>
                            </span>
                        </div>
                    </div>

                    <div class="astrores_save_row">
                        <input value="Guardar cambios" type="submit" class="aui_btn">
                    </div>
                </form>
            </div>
        </div>

        {* ================== BARRA LATERAL ================== *}
        <div class="astrores_side">

            {* Balance Energético *}
            <div class="aui_box">
                <div class="aui_title"><i class="fas fa-bolt"></i> Balance Energético</div>
                <div class="astrores_balance_row">
                    <span class="lbl">Producción</span>
                    <span class="val astrores_val_pos">{$energyProduction|number}</span>
                </div>
                <div class="astrores_balance_row">
                    <span class="lbl">Consumo</span>
                    <span class="val astrores_val_neg">-{$energyConsumption|number}</span>
                </div>
                <div class="astrores_balance_row">
                    <span class="lbl">Disponible</span>
                    <span class="val {if $energyAvailable >= 0}astrores_val_pos{else}astrores_val_neg{/if}">{if $energyAvailable > 0}+{/if}{$energyAvailable|number}</span>
                </div>
            </div>

            {* Capacidad de Almacenes *}
            <div class="aui_box">
                <div class="aui_title"><i class="fas fa-archive"></i> Capacidad de Almacenes</div>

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
            </div>

            {* Bonificaciones de Oficiales *}
            <div class="aui_box">
                <div class="aui_title"><i class="fas fa-star"></i> Bonificaciones de Oficiales</div>
                {if !empty($officerList)}
                {foreach $officerList as $Officer}
                <div class="astrores_officer">
                    <span class="ico">{if $Officer.id == 601}⛏️{elseif $Officer.id == 602}🚀{elseif $Officer.id == 603}⚡{elseif $Officer.id == 604}🔬{else}👤{/if}</span>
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
                {else}
                <div class="aui_subtitle">Sin oficiales disponibles en este universo.</div>
                {/if}
            </div>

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

{/block}