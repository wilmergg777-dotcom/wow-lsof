{* ============================================================
 * ASTROIO v2.4.15 — shared.mission.spyReportEmpty.tpl
 * Informe de exploración de una POSICIÓN SIN COLONIZAR.
 * Muestra: campos, diámetro, temperatura y tipo de planeta
 * potencial de esa posición (misma fórmula que al colonizar).
 * ============================================================ *}

<div class="spyRaport">
        <div class="spyRaportHead">
                <a href="game.php?page=galaxy&amp;galaxy={$targetPlanet.galaxy}&amp;system={$targetPlanet.system}">{$title}</a>
        </div>

        <div class="spyRaportContainer" style="margin-top:10px; border:1px solid #4a9eff; background-color:#1a2332; padding:10px; border-radius:4px;">
                <div class="spyRaportContainerHead" style="background-color:#2a3a52; color:#4a9eff; padding:5px; font-weight:bold; border-radius:3px; margin-bottom:8px;">
                        🔭 EXPLORACIÓN DE POSICIÓN SIN COLONIZAR
                </div>

                <table style="width:100%">
                        <tr>
                                <th colspan="2">Planeta potencial [{$probe.galaxy}:{$probe.system}:{$probe.planet}]</th>
                        </tr>
                        <tr>
                                <td style="width:50%">📐 {$LNG.gl_diameter}</td>
                                <td><b>{$probe.diameter|number}</b> {$LNG.ov_distance_unit}</td>
                        </tr>
                        <tr>
                                <td>🧱 Campos de construcción</td>
                                <td><b>{$probe.fields}</b></td>
                        </tr>
                        <tr>
                                <td>🌡️ {$LNG.gl_temperature}</td>
                                <td><b>{$probe.temp_min}</b> &deg;C a <b>{$probe.temp_max}</b> &deg;C</td>
                        </tr>
                        <tr>
                                <td>🪐 Tipo de planeta</td>
                                <td><b>{$probe.typeName}</b></td>
                        </tr>
                </table>

                <div style="padding:6px 4px; color:#9fb6cc; font-size:11px; margin-top:6px;">
                        ℹ️ Sondeo de superficie: los valores son la estimación fija de esa posición.<br>
                        No se detectó actividad: la sonda regresa sin riesgo.
                </div>
        </div>
</div>
