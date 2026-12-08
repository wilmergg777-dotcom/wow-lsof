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
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m10 13-5-2.2L11 2l5 2.2z"/><path d="m11.8 6.5 3.4 1.5-2.3 4-3.4-1.5z"/><path d="m12.5 12.5-4 8"/><path d="m14.5 15.5 4 6"/></svg> EXPLORACIÓN DE POSICIÓN SIN COLONIZAR
                </div>

                <table style="width:100%">
                        <tr>
                                <th colspan="2">Planeta potencial [{$probe.galaxy}:{$probe.system}:{$probe.planet}]</th>
                        </tr>
                        <tr>
                                <td style="width:50%"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21 21 3v18z"/><path d="M8 16h4M8 16l4-4" opacity="0"/><path d="M8 16v-4"/></svg> {$LNG.gl_diameter}</td>
                                <td><b>{$probe.diameter|number}</b> {$LNG.ov_distance_unit}</td>
                        </tr>
                        <tr>
                                <td><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="8" rx="1"/><rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/></svg> Campos de construcción</td>
                                <td><b>{$probe.fields}</b></td>
                        </tr>
                        <tr>
                                <td><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 14.8V4a2 2 0 0 0-4 0v10.8a4 4 0 1 0 4 0z"/></svg> {$LNG.gl_temperature}</td>
                                <td><b>{$probe.temp_min}</b> &deg;C a <b>{$probe.temp_max}</b> &deg;C</td>
                        </tr>
                        <tr>
                                <td><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="6"/><ellipse cx="12" cy="12" rx="11" ry="4" transform="rotate(-20 12 12)"/></svg> Tipo de planeta</td>
                                <td><b>{$probe.typeName}</b></td>
                        </tr>
                </table>

                <div style="padding:6px 4px; color:#9fb6cc; font-size:11px; margin-top:6px;">
                        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 11v5"/><path d="M12 8h.01"/></svg> Sondeo de superficie: los valores son la estimación fija de esa posición.<br>
                        No se detectó actividad: la sonda regresa sin riesgo.
                </div>
        </div>
</div>
