{block name="title" prepend}{$LNG.siteTitleDisclamer}{/block}
{block name="content"}
{* === ASTROIO v3.1 - Página de Contacto (Estilo oscuro, borde naranja) === *}
{literal}
<style>
/* === ASTROIO v3.0 === */
h1, h2, h3, h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
a { color:#00e0ff; text-decoration:none; transition:.2s ease }
a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
table tr:hover td { background:rgba(0,224,255,.04) }
input[type=text], input[type=password], input[type=email], input[type=number], input[type=date], select, textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
input[type=text]:focus, input[type=password]:focus, input[type=email]:focus, input[type=number]:focus, select:focus, textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
textarea { width:100%; resize:vertical; font-family:inherit }
button, input[type=submit], input[type=button] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
button:hover, input[type=submit]:hover, input[type=button]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }
button:active, input[type=submit]:active, input[type=button]:active { transform:translateY(0) }
input[type=reset] { background:linear-gradient(180deg,#444,#666); border-color:#888 }
select option { background:#0f172a; color:#cbd5e1 }
.globalWarning { background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.45); color:#fecaca; border-radius:10px; padding:8px 14px; text-align:center }
/* FIX: Corregido el error de sintaxis del doble corchete */
@media (max-width:760px) { body { padding:6px; overflow-x:auto; } table { font-size:11px; } table th, table td { padding:5px 7px; } }
</style>
{/literal}


<style>
/* ═══════════════════════════════════════════════
   AstroIO v3.1 — Contacto Modernizado
   FIX: Eliminada la barra azul superior.
   FIX: Borde naranja y fondo oscuro igual al index.
   ═══════════════════════════════════════════════ */

:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(10, 15, 25, 0.9); /* Fondo oscuro igual al index */
    --bg-inner:      rgba(0, 0, 0, 0.35);
    --border-color:  #ff5e00; /* Borde naranja */
    --text-main:     #cbd5e1;
    --text-muted:    #94a3b8;
    --accent-cyan:   #00e0ff;
    --accent-green:  #4aff88;
}

.astrodisc_wrap {
    max-width: 1000px;
    margin: 40px auto 20px;
    padding: 0 15px;
    box-sizing: border-box;
    font-family: 'Segoe UI', Roboto, sans-serif;
}

.astrodisc_panel {
    background: var(--bg-card) !important;
    backdrop-filter: blur(15px);
    -webkit-backdrop-filter: blur(15px);
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    box-shadow: 0 10px 40px rgba(0, 0, 0, 0.9) !important;
    overflow: hidden;
}

/* FIX: Ocultar la barra azul de "CONTACTO" */
.astrodisc_heading {
    display: none !important;
}

.astrodisc_body {
    padding: 30px;
    color: #e2e8f0 !important;
}

.astrodisc_lead {
    color: var(--accent-cyan) !important;
    font-size: 16px;
    font-weight: 700;
    margin: 0 0 10px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    text-shadow: 0 0 10px rgba(0, 224, 255, 0.4);
}

.astrodisc_body p {
    color: #e2e8f0 !important;
    font-size: 14px;
    line-height: 1.6;
    margin: 0 0 15px;
}

.astrodisc_body hr {
    border: none;
    border-top: 1px solid rgba(255, 94, 0, 0.3) !important; /* Línea naranja tenue */
    margin: 25px 0;
}

/* ═══ Grid de Contactos ═══ */
.astrodisc_grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.astrodisc_card {
    background: rgba(0, 0, 0, 0.5) !important;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 12px;
    padding: 25px 20px;
    text-align: center;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    position: relative;
    overflow: hidden;
}

.astrodisc_card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, transparent, var(--accent-cyan), transparent);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.astrodisc_card:hover {
    transform: translateY(-5px);
    border-color: var(--border-color) !important; /* Borde naranja al pasar ratón */
    box-shadow: 0 8px 25px rgba(255, 94, 0, 0.2) !important;
}

.astrodisc_card:hover::before {
    opacity: 1;
    background: linear-gradient(90deg, transparent, var(--border-color), transparent) !important;
}

.astrodisc_role {
    display: block;
    color: var(--accent-cyan) !important;
    font-size: 15px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 15px;
    text-shadow: 0 0 8px rgba(0, 224, 255, 0.5);
}

.astrodisc_contact-item {
    margin-bottom: 12px;
    font-size: 14px;
    color: #e2e8f0 !important;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
}

.astrodisc_contact-item span {
    font-size: 18px;
}

.astrodisc_card a {
    display: inline-block;
    color: var(--accent-green) !important;
    text-decoration: none;
    font-weight: 500;
    padding: 6px 14px;
    background: rgba(102, 255, 153, 0.05) !important;
    border: 1px solid rgba(102, 255, 153, 0.2) !important;
    border-radius: 8px;
    transition: all 0.25s ease;
    word-break: break-all;
    font-size: 13px;
}

.astrodisc_card a:hover {
    background: rgba(102, 255, 153, 0.15) !important;
    border-color: var(--accent-green) !important;
    color: #ffffff !important;
    box-shadow: 0 0 12px rgba(102, 255, 153, 0.4) !important;
    transform: translateY(-2px);
}

@media (max-width: 768px) {
    .astrodisc_wrap {
        margin-top: 20px;
        padding: 0 10px;
    }
    .astrodisc_body {
        padding: 20px 15px;
    }
    .astrodisc_grid {
        grid-template-columns: 1fr;
    }
    .astrodisc_lead {
        font-size: 14px;
    }
}
</style>

<div class="container astrodisc_wrap">
    <div class="panel panel-default astrodisc_panel">
        <div class="panel-heading astrodisc_heading">{$LNG.siteTitleDisclamer}</div>
        <div class="panel-body astrodisc_body">

            <p class="lead astrodisc_lead">Información de Contacto</p>
            <p>Si tienes problemas para conectarte al juego o necesitas ayuda, puedes contactar a nuestro equipo usando la siguiente información:</p>

            <hr>

            <div class="astrodisc_grid">
                
                <!-- Contacto 1 -->
                <div class="astrodisc_card">
                    <strong class="astrodisc_role"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="11" rx="1"/><path d="M2 19h20"/><path d="M2 15h20" opacity="0"/><path d="M2 15h20"/></svg> Desarrollador</strong>
                    <div class="astrodisc_contact-item">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg></span>
                        <a href="mailto:wilmer777gg@gmail.com">wilmer777gg@gmail.com</a>
                    </div>
                    <div class="astrodisc_contact-item">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg></span>
                        <a href="https://wa.me/5358631855" target="_blank">WhatsApp: +53 58631855</a>
                    </div>
                </div>
                
                <!-- Contacto 2 -->
                <div class="astrodisc_card">
                    <strong class="astrodisc_role"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="11" rx="1"/><path d="M2 19h20"/><path d="M2 15h20" opacity="0"/><path d="M2 15h20"/></svg> Desarrollador</strong>
                    <div class="astrodisc_contact-item">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg></span>
                        <a href="mailto:danyer9712@gmail.com">danyer9712@gmail.com</a>
                    </div>
                    <div class="astrodisc_contact-item">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg></span>
                        <a href="https://wa.me/5355882116" target="_blank">WhatsApp: +53 55882116</a>
                    </div>
                </div>
                
                <!-- Contacto 3 -->
                <div class="astrodisc_card">
                    <strong class="astrodisc_role"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7l4.5 4L12 4l4.5 7L21 7v11H3z"/><path d="M3 21h18"/></svg> Administrador</strong>
                    <div class="astrodisc_contact-item">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg></span>
                        <a href="mailto:ernestodeltoro41@gmail.com">ernestodeltoro41@gmail.com</a>
                    </div>
                    <div class="astrodisc_contact-item">
                        <span><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.6 8.6 0 0 1-3.9-.9L3 21l1.9-5.7a8.4 8.4 0 1 1 16.1-3.8z"/></svg></span>
                        <a href="https://wa.me/5354923027" target="_blank">WhatsApp: +53 54923027</a>
                    </div>
                </div>

            </div>

        </div>
    </div>
</div>

{/block}