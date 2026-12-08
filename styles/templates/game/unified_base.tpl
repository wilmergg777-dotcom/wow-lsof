{block name="content"}
{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/unified_base.tpl === *}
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

<link rel="stylesheet" type="text/css" href="styles/resource/css/ingame/unified.css">
<script src="styles/resource/js/unified.js"></script>

<div id="unified-module-wrapper">
    
    <!-- Encabezado del módulo -->
    <div class="ub-header">
        <h1>Centro de Mando</h1>
        <p>Gestiona tu imperio desde un solo lugar</p>
    </div>

    <!-- Menú de Pestañas (Tabs) -->
    <div class="ub-tabs-header">
        <button class="ub-tab-btn active buildings" onclick="openUbTab('ub-tab-buildings', 'buildings')">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Edificios
        </button>
        <button class="ub-tab-btn research" onclick="openUbTab('ub-tab-research', 'research')">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg> Investigaciones
        </button>
        <button class="ub-tab-btn shipyard" onclick="openUbTab('ub-tab-shipyard', 'shipyard')">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Hangar
        </button>
        <button class="ub-tab-btn defense" onclick="openUbTab('ub-tab-defense', 'defense')">
            <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg> Defensas
        </button>
    </div>

    <!-- ========================================== -->
    <!-- 1. PESTAÑA EDIFICIOS (AHORA ES UN MAPA)    -->
    <!-- ========================================== -->
    <div class="ub-tab-content active" id="ub-tab-buildings">
        
        <!-- Este es el "Mapa" donde irán los edificios -->
        <div class="ub-map-container">
            
            <!-- Edificio 1 (Mina de Metal) -->
            <!-- Usamos style="top: X%; left: Y%;" para ubicarlo en el mapa -->
            <div class="ub-map-node" style="top: 20%; left: 15%;" onclick="alert('¡Has hecho clic en la Mina de Metal!')">
                <div class="ub-map-timer"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> 125d 10h</div>
                <div class="ub-map-icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 20V9l6 4V9l6 4V4h6l1 16z"/><path d="M6 16h2M11 16h2M16 16h2"/></svg></div>
                <div class="ub-map-label">
                    <span class="ub-map-name">Mina de metal</span>
                    <span class="ub-map-level">Nv. 19</span>
                </div>
            </div>

            <!-- Edificio 2 (Planta de Energía) -->
            <div class="ub-map-node" style="top: 55%; left: 40%;" onclick="alert('¡Planta de Energía!')">
                <div class="ub-map-icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg></div>
                <div class="ub-map-label">
                    <span class="ub-map-name">Planta de energía</span>
                    <span class="ub-map-level">Nv. 18</span>
                </div>
            </div>

            <!-- Edificio 3 (Almacén) -->
            <div class="ub-map-node" style="top: 25%; left: 70%;" onclick="alert('¡Almacén!')">
                <div class="ub-map-icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg></div>
                <div class="ub-map-label">
                    <span class="ub-map-name">Almacén de metal</span>
                    <span class="ub-map-level">Nv. 15</span>
                </div>
            </div>

            <!-- Edificio 4 (Laboratorio) -->
            <div class="ub-map-node" style="top: 75%; left: 20%;" onclick="alert('¡Laboratorio!')">
                <div class="ub-map-icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3v7.5l4.8 8.2a2 2 0 0 1-1.7 3H6.9a2 2 0 0 1-1.7-3L10 10.5V3"/><path d="M8.5 3h7"/><path d="M7.5 15h9"/></svg></div>
                <div class="ub-map-label">
                    <span class="ub-map-name">Laboratorio</span>
                    <span class="ub-map-level">Nv. 10</span>
                </div>
            </div>

        </div>
    </div>

    <!-- 2. PESTAÑA INVESTIGACIONES -->
    <div class="ub-tab-content" id="ub-tab-research">
        <h2 class="ub-section-title">Laboratorio de Investigación</h2>
        <div class="ub-grid">
            <div class="ub-card purple">
                <div class="ub-card-image"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 0 0 0-14h-1"/><path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2z"/><path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/></svg></div>
                <div class="ub-level-badge">Nv. 4</div>
                <div class="ub-card-content">
                    <div class="ub-card-title">Tecnología de espionaje</div>
                    <div class="ub-card-time"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/><path d="M18 6l1.5-1.5"/></svg> Tiempo: 02h 46m</div>
                    <button class="ub-btn purple-btn">Investigar Nv. 5</button>
                </div>
            </div>
        </div>
    </div>

    <!-- 3. PESTAÑA HANGAR -->
    <div class="ub-tab-content" id="ub-tab-shipyard">
        <h2 class="ub-section-title">Hangar de Construcción</h2>
        <div class="ub-grid">
            <div class="ub-card green">
                <div class="ub-card-image"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg></div>
                <div class="ub-level-badge">Disp: 0</div>
                <div class="ub-card-content">
                    <div class="ub-card-title">Crucero</div>
                    <button class="ub-btn green-btn">Construir 1</button>
                </div>
            </div>
        </div>
    </div>

    <!-- 4. PESTAÑA DEFENSAS -->
    <div class="ub-tab-content" id="ub-tab-defense">
        <h2 class="ub-section-title">Sistemas Defensivos</h2>
        <div class="ub-grid">
            <div class="ub-card red">
                <div class="ub-card-image"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/></svg></div>
                <div class="ub-level-badge">Disp: 15</div>
                <div class="ub-card-content">
                    <div class="ub-card-title">Láser pequeño</div>
                    <button class="ub-btn red-btn">Construir 1</button>
                </div>
            </div>
        </div>
    </div>

</div>
{/block}