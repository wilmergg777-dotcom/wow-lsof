{block name="title" prepend}Descargas - AstroIO{/block}
{block name="content"}
{literal}
<style>
/* Estilos de la página de descargas (adaptados al tema oscuro) */
.astro-dl-container {
    max-width: 1000px;
    margin: 20px auto;
    padding: 10px;
}

h1, h2, h3 {
    text-align: center;
    color: #ffffff;
    text-transform: uppercase;
    letter-spacing: 1px;
}

h1 { font-size: 2.2rem; margin-bottom: 10px; }

.astro-dl-subtitle {
    text-align: center;
    color: #94a3b8;
    margin-bottom: 30px;
    font-size: 1.1rem;
}

.astro-dl-web {
    text-align: center;
    margin-bottom: 40px;
}

.astro-dl-btn-web {
    display: inline-block;
    padding: 15px 40px;
    background: #10b981; 
    color: #ffffff;
    text-decoration: none;
    font-weight: bold;
    font-size: 1.2rem;
    border-radius: 5px;
    transition: all 0.3s ease;
    text-transform: uppercase;
    box-shadow: 0 0 15px rgba(16, 185, 129, 0.4);
}

.astro-dl-btn-web:hover {
    background: #059669;
    box-shadow: 0 0 25px rgba(16, 185, 129, 0.8);
    transform: translateY(-2px);
}

.astro-dl-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-bottom: 40px;
}

.astro-dl-card {
    background: rgba(10, 15, 25, 0.9);
    border: 1px solid #ff5e00; /* Borde naranja */
    padding: 20px;
    border-radius: 8px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: border 0.3s;
}

.astro-dl-card:hover {
    box-shadow: 0 0 20px rgba(255, 94, 0, 0.3);
}

.astro-dl-card h3 {
    margin-top: 0;
    font-size: 1.3rem;
    color: #00e0ff;
    margin-bottom: 15px;
}

.astro-dl-changelog {
    font-size: 0.85rem;
    color: #cbd5e1;
    line-height: 1.5;
    margin-bottom: 20px;
}

.astro-dl-changelog p { margin: 5px 0; }
.astro-dl-changelog ul { margin: 5px 0 10px 20px; padding: 0; }

.astro-dl-warning {
    color: #fbbf24;
    font-weight: bold;
    font-size: 0.8rem;
    margin-top: 10px;
    border-top: 1px dashed #475569;
    padding-top: 10px;
}

.astro-dl-btn {
    display: block;
    text-align: center;
    padding: 12px;
    background: #222c3c;
    border: 1px solid #444;
    color: #00e0ff;
    text-decoration: none;
    font-weight: bold;
    border-radius: 4px;
    transition: all 0.3s ease;
    margin-top: auto;
}

.astro-dl-btn:hover {
    background: #2e3a4e;
    border-color: #ff5e00;
    color: #fff;
    box-shadow: 0 0 15px rgba(255, 94, 0, 0.4);
}

/* ASTROIO v2.4.18 — estado NO disponible */
.astro-dl-btn.nodisp,
.astro-dl-btn.nodisp:hover {
    background: rgba(100, 116, 139, 0.15);
    border: 1px dashed #64748b;
    color: #94a3b8;
    cursor: not-allowed;
    box-shadow: none;
    font-weight: normal;
}

.astro-dl-qvapay {
    background: rgba(0, 224, 255, 0.05);
    border: 1px solid #00e0ff;
    padding: 25px;
    border-radius: 8px;
    margin-bottom: 40px;
    text-align: center;
}

.astro-dl-qvapay h3 { color: #00e0ff; }

.astro-dl-qvapay-btn {
    display: inline-block;
    padding: 12px 30px;
    background: #00e0ff;
    color: #0b1120;
    text-decoration: none;
    font-weight: bold;
    border-radius: 4px;
    margin: 15px 0;
    transition: background 0.3s;
}

.astro-dl-qvapay-btn:hover { background: #7dd3fc; }

.astro-dl-ref {
    color: #fbbf24; 
    font-weight: bold;
    word-break: break-all;
}

.astro-dl-req-title {
    text-align: left;
    border-bottom: 1px solid #ff5e00;
    padding-bottom: 10px;
    margin-bottom: 20px;
    font-size: 1.5rem;
    color: #00e0ff;
}

.astro-dl-req-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 40px;
    font-size: 0.9rem;
    color: #94a3b8;
}

.astro-dl-req-grid strong {
    color: #f8fafc;
    display: block;
    margin-top: 15px;
    margin-bottom: 5px;
    font-size: 1.1rem;
}

.astro-dl-req-grid ul {
    margin: 0;
    padding-left: 20px;
    line-height: 1.6;
}

@media (max-width: 900px) {
    .astro-dl-grid, .astro-dl-req-grid {
        grid-template-columns: 1fr;
    }
}
</style>
{/literal}

<div class="astro-dl-container">
    <h1>Descarga AstroIO</h1>
    <p class="astro-dl-subtitle">Elige cómo quieres conquistar la galaxia</p>

    <div class="astro-dl-web">
        <a href="index.php" class="astro-dl-btn-web"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg> Jugar Directo en el Navegador</a>
        <p style="color: #64748b; font-size: 0.85rem; margin-top: 10px;">No necesitas descargar nada, juega al instante.</p>
    </div>

    <div class="astro-dl-grid">
        <!-- Opción Windows — ASTROIO v2.4.20: cada descarga en su propio texto (ruta fija en /launcher) -->
        <div class="astro-dl-card">
            <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="11" rx="1"/><path d="M2 19h20"/><path d="M2 15h20" opacity="0"/><path d="M2 15h20"/></svg> Launcher Windows (PC)</h3>

            <div class="astro-dl-changelog">
                {* ASTROIO v2.4.19 — versión real leída de apk/version.json (asignada en ShowDownloadsPage) *}
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> <strong>¡NUEVA ACTUALIZACIÓN! — AstroIO Launcher v{$dl_version_launcher}</strong></p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Versión: v{$dl_version_launcher}</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="8" width="14" height="10" rx="2"/><circle cx="9.5" cy="13" r="1"/><circle cx="14.5" cy="13" r="1"/><path d="M12 8V4"/><path d="M9 4h6"/></svg> Sistema: Windows</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M12 18h.01"/></svg> Compatible: W7, W8, W8.1, W10 y W11</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="10" r="2"/><path d="M6 16c.6-1.5 1.5-2 2.5-2s1.9.5 2.5 2"/><path d="M14 9h4M14 13h4"/></svg> Desarrollo: @Holows</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 7h6M9 11h6M9 15h4"/></svg> Nota: Modo BETA, todavía en desarrollo.</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> <strong>Errores corregidos:</strong></p>
                <ul>
                    <li>Reanudación de la interfaz.</li>
                    <li>Correcciones mínimas.</li>
                </ul>
                <p class="astro-dl-warning"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s2.8-5 7-5 7 5 7 5-2.8 5-7 5-7-5-7-5z"/><circle cx="9" cy="12" r="2"/><path d="M15 9s2-2 5 0"/><path d="M15 12s2 4 6.5 3" opacity="0"/><path d="M15 12s.5 5 5 5" opacity="0"/><circle cx="17.5" cy="12" r="0" opacity="0"/></svg> Aviso importante: Por favor, eviten compartir este contenido. Este trabajo se hace exclusivamente para nuestra comunidad.</p>
            </div>

            {* ASTROIO v2.4.20 — ruta fija /launcher + disponibilidad *}
            {if $dl_ok_win}
            <a href="launcher/AstroIO-Launcher-windows" class="astro-dl-btn" download>Descargar para Windows</a>
            {else}
            <span class="astro-dl-btn nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> No disponible por el momento</span>
            {/if}
        </div>

        <!-- Opción Linux — ASTROIO v2.4.20: cada descarga en su propio texto (ruta fija en /launcher) -->
        <div class="astro-dl-card">
            <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="12" rx="6" ry="9"/><circle cx="10" cy="9" r="0.8"/><circle cx="14" cy="9" r="0.8"/><path d="M10 15c1 1 3 1 4 0"/></svg> Launcher Linux (PC)</h3>

            <div class="astro-dl-changelog">
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> <strong>¡NUEVA ACTUALIZACIÓN! — AstroIO Launcher v{$dl_version_launcher}</strong></p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Versión: v{$dl_version_launcher}</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="8" width="14" height="10" rx="2"/><circle cx="9.5" cy="13" r="1"/><circle cx="14.5" cy="13" r="1"/><path d="M12 8V4"/><path d="M9 4h6"/></svg> Sistema: Linux</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M12 18h.01"/></svg> Compatible: Distribuciones de 64 bits</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="10" r="2"/><path d="M6 16c.6-1.5 1.5-2 2.5-2s1.9.5 2.5 2"/><path d="M14 9h4M14 13h4"/></svg> Desarrollo: @Holows</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 7h6M9 11h6M9 15h4"/></svg> Nota: Modo BETA, todavía en desarrollo.</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> <strong>Errores corregidos:</strong></p>
                <ul>
                    <li>Reanudación de la interfaz.</li>
                    <li>Correcciones mínimas.</li>
                </ul>
                <p class="astro-dl-warning"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s2.8-5 7-5 7 5 7 5-2.8 5-7 5-7-5-7-5z"/><circle cx="9" cy="12" r="2"/><path d="M15 9s2-2 5 0"/><path d="M15 12s2 4 6.5 3" opacity="0"/><path d="M15 12s.5 5 5 5" opacity="0"/><circle cx="17.5" cy="12" r="0" opacity="0"/></svg> Aviso importante: Por favor, eviten compartir este contenido. Este trabajo se hace exclusivamente para nuestra comunidad.</p>
            </div>

            {* ASTROIO v2.4.20 — ruta fija /launcher + disponibilidad *}
            {if $dl_ok_linux}
            <a href="launcher/AstroIO-Launcher-linux" class="astro-dl-btn" download>Descargar para Linux</a>
            {else}
            <span class="astro-dl-btn nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> No disponible por el momento</span>
            {/if}
        </div>

        <!-- Opción Android APK — ASTROIO v2.4.20: cada descarga en su propio texto (ruta fija /apk) -->
        <div class="astro-dl-card">
            <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M12 18h.01"/></svg> APK (Android)</h3>

            <div class="astro-dl-changelog">
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> <strong>¡NUEVA ACTUALIZACIÓN! — AstroIO v{$dl_version_apk}</strong></p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Versión: v{$dl_version_apk}</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="8" width="14" height="10" rx="2"/><circle cx="9.5" cy="13" r="1"/><circle cx="14.5" cy="13" r="1"/><path d="M12 8V4"/><path d="M9 4h6"/></svg> Sistema: Android</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M12 18h.01"/></svg> Compatible: Android 5.0+</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="10" r="2"/><path d="M6 16c.6-1.5 1.5-2 2.5-2s1.9.5 2.5 2"/><path d="M14 9h4M14 13h4"/></svg> Desarrollo: @Holows</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 7h6M9 11h6M9 15h4"/></svg> Nota: Modo BETA, todavía en desarrollo.</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> <strong>Errores corregidos:</strong></p>
                <ul>
                    <li>Reanudación de la interfaz móvil.</li>
                    <li>Correcciones mínimas.</li>
                </ul>
                <p class="astro-dl-warning"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s2.8-5 7-5 7 5 7 5-2.8 5-7 5-7-5-7-5z"/><circle cx="9" cy="12" r="2"/><path d="M15 9s2-2 5 0"/><path d="M15 12s2 4 6.5 3" opacity="0"/><path d="M15 12s.5 5 5 5" opacity="0"/><circle cx="17.5" cy="12" r="0" opacity="0"/></svg> Aviso importante: Por favor, eviten compartir este contenido. Este trabajo se hace exclusivamente para nuestra comunidad.</p>
            </div>

            {* ASTROIO v2.4.20 — ruta fija /apk + disponibilidad *}
            {if $dl_ok_apk}
            <a href="apk/AstroIO.apk" class="astro-dl-btn" download>Descargar APK</a>
            {else}
            <span class="astro-dl-btn nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> No disponible por el momento</span>
            {/if}
        </div>

        <!-- ASTROIO v7.20 — APK BETA (juego nuevo): misma base de datos que la oficial -->
        <div class="astro-dl-card" style="border-color: rgba(255,179,71,.45);">
            <h3 style="color:#ffbb44;"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.1 2.1 9 2a10 10 0 0 0-1.6.4L6 3.6l1.9 3.3-1 1.7-3.8-.9L2 9.8a10 10 0 0 0 0 4.4l1.1 2.1 3.8-.9 1 1.7-1.9 3.3 1.4 1.2c.5.3 1 .5 1.6.4l1.1.1a10 10 0 0 0 4.3-1.2l1.2-.7-1.9-3.3 1-1.7 3.8.9 1.1-2.1a10 10 0 0 0 0-4.4L18.9 7l-3.8.9-1-1.7 1.9-3.3-1.2-.7A10 10 0 0 0 10.1 2.1z"/><circle cx="12" cy="12" r="2.6"/></svg> APK BETA (Android) — v{$dl_version_beta} <span style="background:rgba(255,179,71,.15);border:1px solid rgba(255,179,71,.45);color:#ffbb44;border-radius:999px;font-size:.68rem;padding:2px 9px;margin-left:6px;">BETA</span></h3>
            <div class="astro-dl-changelog">
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><line x1="3" y1="12.5" x2="21" y2="12.5"/></svg> <strong>La beta usa LAS MISMAS BASES DE DATOS que la versi&oacute;n oficial: si decides utilizar la beta NO perder&aacute;s tu progreso en la versi&oacute;n oficial.</strong></p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 0-2.83l.06-.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg> Versi&oacute;n: v{$dl_version_beta} (versionCode {$dl_code_beta})</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M12 18h.01"/></svg> Compatible: Android 7.0 o superior</p>
                <p><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Se instala ENCIMA de la app oficial (misma firma, sin desinstalar nada) y se actualiza sola.</p>
                <p class="astro-dl-warning"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg> Es una versi&oacute;n de PRUEBAS del juego nuevo: puede cambiar de un d&iacute;a para otro. Para jugar normal, usa la APK oficial de arriba.</p>
            </div>
            {if $dl_ok_beta}
            <a href="{$dl_url_beta}" class="astro-dl-btn" download>Descargar APK BETA</a>
            {else}
            <span class="astro-dl-btn nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> Beta no disponible por el momento</span>
            {/if}
        </div>
    </div>

    <div class="astro-dl-qvapay">
        <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/><path d="M6 15h4"/></svg> Recargas y Pagos con QvaPay</h3>
        <p>Descarga la aplicación oficial de QvaPay para gestionar tus fondos, comprar recursos o adquirir mejoras en AstroIO de forma segura.</p>
        
        <a href="https://www.qvapay.com/app" target="_blank" class="astro-dl-qvapay-btn">Descargar App de QvaPay</a>
        
        <p style="font-size: 0.9rem; margin-top: 15px; color: #cbd5e1;">
            <strong>¡Importante!</strong> Regístrate usando nuestro enlace oficial para apoyar a AstroIO y recibir beneficios exclusivos:<br>
            <a href="https://www.qvapay.com/register/AstroIO" target="_blank" class="astro-dl-ref">https://www.qvapay.com/register/AstroIO</a>
        </p>
    </div>

    <h2 class="astro-dl-req-title">Requisitos Mínimos del Sistema</h2>

    <div class="astro-dl-req-grid">
        <div>
            <strong>Windows (Launcher)</strong>
            <ul>
                <li>Windows XP o superior</li>
                <li>Procesador Intel/AMD de doble núcleo</li>
                <li>500 MB RAM (1 GB recomendado)</li>
                <li>Conexión a internet estable</li>
            </ul>
        </div>

        <div>
            <strong>Linux (Launcher)</strong>
            <ul>
                <li>Distribución Linux de 64 bits</li>
                <li>Procesador Intel/AMD de doble núcleo</li>
                <li>500 MB RAM (1 GB recomendado)</li>
                <li>Conexión a internet estable</li>
            </ul>
        </div>

        <div>
            <strong>Android (APK)</strong>
            <ul>
                <li>Android 5.0 o superior</li>
                <li>Procesador ARM de 64 bits</li>
                <li>200 MB RAM (1 GB recomendado)</li>
                <li>Espacio libre de 500 MB</li>
                <li>No requiere tarjeta SD</li>
            </ul>
        </div>
    </div>
</div>
{/block}