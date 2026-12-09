{* Eliminado {extends file="layout.normal.tpl"} para que use el layout del juego (menú y recursos) *}
{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<link rel="stylesheet" href="styles/theme/gow/war/war3d-adapt.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══════════════════════════════════════════════════════════
   ASTROIO v2.4.11 — PÁGINA DE DESCARGAS
   Estilo unificado (look Banco de Alianza: vidrio navy + cian)
   Usa los componentes .aui_* de astroio-ui.css

   Las versiones y URLs salen DIRECTO de apk/version.json
      (ShowDescargasPage las asigna, igual que la página del login)
   ═══════════════════════════════════════════════════════════ */
body#descargas #content { color:#cbd5e1; }

.dsc_wrap { max-width: 1050px; margin: 0 auto; padding: 4px 6px 24px; }

/* ── TARJETAS DE DESCARGA ── */
.dsc_grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 14px;
    margin-bottom: 20px;
}
.dsc-card {
    position: relative;
    background: linear-gradient(160deg, rgba(15,23,42,.75), rgba(9,14,26,.85));
    border: 1px solid rgba(30,41,59,.9);
    padding: 20px;
    border-radius: 13px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}
.dsc-card:hover {
    transform: translateY(-3px);
    border-color: rgba(0,224,255,.4);
    box-shadow: 0 8px 22px rgba(0,0,0,.4);
}
.dsc-card.dsc-reco {
    border: 2px solid rgba(102,255,153,.55);
    box-shadow: 0 0 18px rgba(102,255,153,.18);
}
.dsc-badge {
    position: absolute;
    top: -12px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(17,136,51,.95);
    border: 1px solid rgba(102,255,153,.5);
    color: #8affb4;
    font-weight: 700;
    font-size: 0.72rem;
    padding: 3px 12px;
    border-radius: 999px;
    white-space: nowrap;
}
.dsc-card h3 {
    margin-top: 0;
    font-size: 1.1rem;
    color: #fff;
    margin-bottom: 12px;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 1px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    text-shadow: 0 1px 3px rgba(0,0,0,.6);
}
.dsc-card h3 i { color: #00e0ff; font-size: 1.2rem; }
.dsc-info {
    font-size: 0.9rem;
    color: #cbd5e1;
    line-height: 1.6;
    margin-bottom: 18px;
}
.dsc-info p { margin: 4px 0; }
.dsc-info strong { color: #f8fafc; }
.dsc-info ul {
    margin: 6px 0;
    padding-left: 18px;
    color: #94a3b8;
}
.dsc-aviso {
    color: #ffcc44;
    font-size: 0.78rem;
    border-top: 1px dashed rgba(30,41,59,.9);
    padding-top: 10px;
    margin-top: 10px;
}

/* ── BOTONES DE DESCARGA (estilo Banco) ── */
.dsc-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    text-align: center;
    padding: 12px;
    background: linear-gradient(135deg, rgba(0,90,160,.95), rgba(0,140,220,.9));
    border: 1px solid rgba(0,224,255,.45);
    color: #fff;
    text-decoration: none;
    font-weight: 800;
    font-size: 0.95rem;
    letter-spacing: .6px;
    text-transform: uppercase;
    border-radius: 10px;
    transition: all .2s ease;
    margin-top: auto;
}
.dsc-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(0,140,220,.4);
    color: #fff;
}

/* Botón secundario: alternativa menos importante (launcher portable
   o instalar-linux.sh). Mismo lenguaje visual, más discreto. */
.dsc-btn-sec {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    text-align: center;
    padding: 10px;
    margin-top: 8px;
    background: transparent;
    border: 1px dashed rgba(0,224,255,.45);
    color: #8fd8ff;
    text-decoration: none;
    font-size: 0.85rem;
    border-radius: 10px;
    transition: all .2s ease;
}
.dsc-btn-nodisp { display: inline-flex; align-items: center; gap: 7px; background: rgba(120,130,150,.12); border: 1px dashed rgba(148,163,184,.4); color: #94a3b8; cursor: not-allowed; opacity: .85; }
.dsc-btn-sec:hover {
    border-color: rgba(0,224,255,.9);
    color: #fff;
}

/* ── PASOS NUMERADOS (instalación Linux) ── */
.dsc-pasos {
    counter-reset: paso;
    list-style: none;
    padding-left: 0;
    margin: 8px 0;
}
.dsc-pasos li {
    counter-increment: paso;
    margin: 7px 0;
    padding-left: 34px;
    position: relative;
    color: #cbd5e1;
    font-size: 0.88rem;
    line-height: 1.5;
}
.dsc-pasos li::before {
    content: counter(paso);
    position: absolute;
    left: 0;
    top: 0;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: rgba(0,224,255,.9);
    color: #04121f;
    font-weight: 700;
    font-size: 0.8rem;
    text-align: center;
    line-height: 22px;
}
.dsc-pasos code {
    background: rgba(0,224,255,.08);
    border: 1px solid rgba(0,224,255,.3);
    border-radius: 4px;
    padding: 1px 6px;
    color: #00e0ff;
    font-size: 0.82rem;
    word-break: break-all;
}

/* ── BOTÓN JUGAR EN NAVEGADOR ── */
.dsc-btn-web { text-align: center; margin-bottom: 24px; }
.dsc-btn-web a {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    padding: 12px 32px;
    background: linear-gradient(135deg, rgba(17,136,51,.95), rgba(34,204,102,.9));
    border: 1px solid rgba(102,255,153,.5);
    color: #fff;
    text-decoration: none;
    font-weight: 800;
    font-size: 0.95rem;
    letter-spacing: .6px;
    text-transform: uppercase;
    border-radius: 10px;
    transition: all .2s ease;
    box-shadow: 0 4px 14px rgba(34,204,102,.3);
}
.dsc-btn-web a:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(34,204,102,.45);
    color: #fff;
}
.dsc-btn-web p {
    color: #64748b;
    font-size: 0.85rem;
    margin-top: 10px;
}

/* ── REQUISITOS ── */
.dsc_req_box {
    background: linear-gradient(170deg, rgba(11,20,36,.8), rgba(7,13,25,.88));
    border: 1px solid rgba(30,41,59,.95);
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 6px 20px rgba(0,0,0,.35);
}
.dsc_req_title {
    font-size: 13px;
    font-weight: 800;
    color: #fff;
    letter-spacing: .5px;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    border-bottom: 1px solid rgba(0,224,255,.22);
    padding-bottom: 10px;
}
.dsc_req_title i { color: #00e0ff; }
.dsc-req-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 24px;
    font-size: 0.88rem;
    color: #94a3b8;
}
.dsc-req-grid strong {
    color: #00e0ff;
    display: flex;
    align-items: center;
    gap: 7px;
    margin-bottom: 8px;
    font-size: 0.95rem;
}
.dsc-req-grid ul {
    margin: 0;
    padding-left: 18px;
    line-height: 1.7;
}

/* ── NOTA FINAL ── */
.dsc-nota-final {
    margin-top: 18px;
    padding: 11px 15px;
    border-radius: 11px;
    font-size: 11.5px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 9px;
    background: rgba(0,68,136,.16);
    border: 1px solid rgba(0,224,255,.4);
    color: #a8e6ff;
}

@media (max-width: 760px) {
    .dsc_grid { grid-template-columns: 1fr; }
    .dsc-req-grid { grid-template-columns: 1fr; gap: 14px; }
}

/* ══ ASTROIO v7.18 — SECCIÓN BETA (APK de pruebas, ProyectX) ══
   Sección NUEVA y separada: no toca las tarjetas oficiales de arriba.
   Acento ambar para distinguirla del cian/verde oficial. ══ */
.dsc_beta_box {
    margin: 4px 0 22px;
    border: 1px dashed rgba(255,187,68,.55);
    background: linear-gradient(165deg, rgba(38,26,6,.55), rgba(12,10,4,.72));
    border-radius: 14px;
    padding: 16px 18px 18px;
}
.dsc_beta_head {
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 13.5px;
    font-weight: 800;
    color: #ffd88a;
    letter-spacing: .5px;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.dsc_beta_head .mico { color: #ffbb44; }
.dsc_beta_badge {
    background: rgba(255,187,68,.92);
    color: #241600;
    font-size: 0.7rem;
    font-weight: 800;
    padding: 2px 10px;
    border-radius: 999px;
    letter-spacing: 1px;
}
.dsc_beta_sub { color: #a89a80; font-size: 0.82rem; margin-bottom: 12px; }
.dsc-beta-card {
    background: linear-gradient(160deg, rgba(15,23,42,.72), rgba(9,14,26,.85));
    border: 1px solid rgba(255,187,68,.4);
    padding: 18px 20px;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
}
.dsc-beta-card h3 {
    margin: 0 0 10px;
    font-size: 1.02rem;
    color: #fff;
    text-align: center;
    text-transform: uppercase;
    letter-spacing: 1px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
}
.dsc-beta-card h3 .mico { color: #ffbb44; }
.dsc-beta-card .dsc-info p { margin: 4px 0; }
.dsc-btn-beta {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    text-align: center;
    padding: 12px;
    background: linear-gradient(135deg, rgba(160,100,10,.95), rgba(230,160,40,.92));
    border: 1px solid rgba(255,187,68,.55);
    color: #fff;
    text-decoration: none;
    font-weight: 800;
    font-size: 0.92rem;
    letter-spacing: .6px;
    text-transform: uppercase;
    border-radius: 10px;
    transition: all .2s ease;
    margin-top: auto;
}
.dsc-btn-beta:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(230,160,40,.35); color: #fff; }
</style>
{/literal}

<div class="dsc_wrap">

    {* ══════════ HERO (estilo unificado Banco) ══════════ *}
    <div class="aui_hero">
        <div class="aui_hero_row">
            <div class="aui_hero_icon"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg></div>
            <div class="aui_hero_title">
                <h2>DESCARGA ASTROIO</h2>
                <div class="sub">Versi&oacute;n del juego: <b>v{$apkVersion}</b> &mdash; elige tu plataforma</div>
                <div class="aui_chips">
                    {if $device == 'android'}
                        <span class="aui_chip green"><i class="fab fa-android"></i> Detectado: <b>m&oacute;vil Android</b></span>
                    {elseif $device == 'windows'}
                        <span class="aui_chip green"><i class="fab fa-windows"></i> Detectado: <b>PC Windows</b></span>
                    {elseif $device == 'linux'}
                        <span class="aui_chip green"><i class="fab fa-linux"></i> Detectado: <b>PC Linux</b></span>
                    {else}
                        <span class="aui_chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg> Dispositivo: <b>otro</b></span>
                    {/if}
                    <span class="aui_chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.64-6.36L21 8"/><path d="M21 3v5h-5"/></svg> <b>Auto-actualizable</b></span>
                </div>
            </div>
        </div>
    </div>

    <div class="dsc_grid">
        <!-- ══════════ APK ANDROID ══════════ -->
        <div class="dsc-card {if $device == 'android'}dsc-reco{/if}">
            {if $device == 'android'}<span class="dsc-badge"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg> Recomendado para tu m&oacute;vil</span>{/if}
            <h3><i class="fab fa-android"></i> APK (Android)</h3>
            <div class="dsc-info">
                <p><strong>Juego completo en tu tel&eacute;fono o tablet.</strong></p>
                <p>Versi&oacute;n: <strong>v{$apkVersion}</strong>{if $apkSize} &middot; Tama&ntilde;o: {$apkSize}{/if}</p>
                <p>Compatible: Android 7.0 o superior</p>
                <p>Se actualiza sola: al abrirse comprueba si hay versi&oacute;n
                   nueva y la instala sin que hagas nada.</p>
                <p class="dsc-aviso">
                    Al instalarla, el tel&eacute;fono puede pedirte activar
                    "instalar apps de or&iacute;genes desconocidos". Act&iacute;valo solo
                    para esta app e instala con confianza.
                </p>
            </div>
            {if $dl_ok_apk}<a href="{$apkUrl}" class="dsc-btn" download>{else}<span class="dsc-btn dsc-btn-nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> En estos momentos no hay versi&oacute;n disponible</span>{/if}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Descargar APK</a>
        </div>

        <!-- ══════════ WINDOWS: SETUP RECOMENDADO + PORTABLE ══════════
             El Setup es la forma completa de instalar en Windows: copia el
             juego, instala el componente de ventana (WebView2) si falta,
             crea los accesos directos y a&ntilde;ade "Borrar datos" y
             "Desinstalar". Lleva las im&aacute;genes del juego dentro.
             El launcher portable es la alternativa sin instalar nada. -->
        <div class="dsc-card {if $device == 'windows'}dsc-reco{/if}">
            {if $device == 'windows'}<span class="dsc-badge"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg> Recomendado para tu PC</span>{/if}
            <h3><i class="fab fa-windows"></i> Windows — Instalador</h3>
            <div class="dsc-info">
                <p><strong>Instalador completo del juego</strong> (Setup).</p>
                <p>Versi&oacute;n: <strong>v{$winVersion}</strong>{if $setupSize} &middot; Tama&ntilde;o: {$setupSize}{/if}</p>
                <p>Compatible: Windows 10 y 11 (64 bits)</p>
                <p>Qu&eacute; hace al instalarlo:</p>
                <ul>
                    <li>Abre el juego en <strong>ventana propia</strong> (sin navegador).</li>
                    <li>Lleva las <strong>im&aacute;genes del juego dentro</strong>: no gastan datos.</li>
                    <li>Crea accesos directos en Escritorio y men&uacute; Inicio.</li>
                    <li>A&ntilde;ade <strong>"AstroIO - Borrar datos"</strong> (sesi&oacute;n, cach&eacute; y ajustes) y <strong>"Desinstalar AstroIO"</strong>.</li>
                </ul>
                <p class="dsc-aviso">
                    <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s2.8-5 7-5 7 5 7 5-2.8 5-7 5-7-5-7-5z"/><circle cx="9" cy="12" r="2"/><path d="M15 9s2-2 5 0"/><path d="M15 12s2 4 6.5 3" opacity="0"/><path d="M15 12s.5 5 5 5" opacity="0"/><circle cx="17.5" cy="12" r="0" opacity="0"/></svg> La primera vez puede salir el aviso azul de SmartScreen
                    ("Windows protegi&oacute; tu PC"): pulsa <strong>M&aacute;s informaci&oacute;n
                    &rarr; Ejecutar de todas formas</strong>. Es normal porque el
                    instalador no est&aacute; firmado con certificado de pago.
                </p>
            </div>
            {if $dl_ok_setup}<a href="{$setupUrl}" class="dsc-btn" download>{else}<span class="dsc-btn dsc-btn-nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> En estos momentos no hay versi&oacute;n disponible</span>{/if}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Descargar instalador (Setup)</a>
            {if $dl_ok_win}<a href="{$winUrl}" class="dsc-btn-sec" download>{else}<span class="dsc-btn-sec dsc-btn-nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> En estos momentos no hay versi&oacute;n disponible</span>{/if}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22h16a2 2 0 0 0 2-2V7l-5-5H6a2 2 0 0 0-2 2v18a2 2 0 0 0 2 2Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M9 13h6"/><path d="M9 17h6"/></svg> Alternativa: launcher portable sin instalar{if $winSize} ({$winSize}){/if}</a>
        </div>

        <!-- ══════════ LINUX: BINARIO + INSTALADOR ══════════
             En Linux se descargan DOS archivos a la MISMA carpeta y se
             ejecuta instalar-linux.sh: &eacute;l solo copia el juego a
             ~/.local/bin, instala el icono y crea las entradas del men&uacute;
             de aplicaciones. Sin permisos de administrador. -->
        <div class="dsc-card {if $device == 'linux'}dsc-reco{/if}">
            {if $device == 'linux'}<span class="dsc-badge"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg> Recomendado para tu PC</span>{/if}
            <h3><i class="fab fa-linux"></i> Linux (64 bits)</h3>
            <div class="dsc-info">
                <p><strong>Launcher oficial de AstroIO</strong>.</p>
                <p>Versi&oacute;n: <strong>v{$linuxVersion}</strong>{if $linuxSize} &middot; Tama&ntilde;o: {$linuxSize}{/if}</p>
                <p>Instalaci&oacute;n en 3 pasos:</p>
                <ol class="dsc-pasos">
                    <li>Descarga <strong>los 2 archivos</strong> a la misma carpeta (ej. Descargas).</li>
                    <li>Abre una terminal en esa carpeta.</li>
                    <li>Ejecuta <code>bash instalar-linux.sh</code></li>
                </ol>
                <p>Despu&eacute;s abre <strong>"AstroIO"</strong> en el men&uacute; de aplicaciones (categor&iacute;a Juegos), con ventana propia, im&aacute;genes dentro y su entrada <strong>"Borrar datos"</strong>.</p>
                <p class="dsc-aviso">
                    No hace falta dar permisos de administrador: se instala
                    por usuario. El launcher se auto-actualiza al abrirse.
                </p>
            </div>
            {if $dl_ok_linux}<a href="{$linuxUrl}" class="dsc-btn" download>{else}<span class="dsc-btn dsc-btn-nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> En estos momentos no hay versi&oacute;n disponible</span>{/if}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> 1) Descargar el juego (Linux)</a>
            {if $dl_ok_linuxSh}<a href="{$linuxShUrl}" class="dsc-btn-sec" download>{else}<span class="dsc-btn-sec dsc-btn-nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> En estos momentos no hay versi&oacute;n disponible</span>{/if}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg> 2) Descargar instalar-linux.sh{if $linuxShSize} ({$linuxShSize}){/if}</a>
        </div>
    </div>

    {* ══════════ APK BETA — SECCIÓN NUEVA (v7.18, petición del propietario) ══════════
       Sección SEPARADA de la APK oficial: la oficial de arriba no cambia ni una
       coma. La beta vive en ProyectX/ y se auto-actualiza desde SU PROPIO
       version.json (ProyectX/apk/version.json), así no se pisan entre ellas. ══ *}
    <div class="dsc_beta_box" id="apk_beta">
        <div class="dsc_beta_head">
            <svg class="mico" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg>
            Versión BETA — pruebas del juego nuevo
            <span class="dsc_beta_badge">BETA</span>
        </div>
        <div class="dsc_beta_sub">Zona para probar lo nuevo ANTES de que salga en la app oficial. La descarga oficial de arriba sigue siendo la buena para jugar normal.</div>
        <div class="dsc-beta-card">
            <h3><svg class="mico" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.1 2.1 9 2a10 10 0 0 0-1.6.4L6 3.6l1.9 3.3-1 1.7-3.8-.9L2 9.8a10 10 0 0 0 0 4.4l1.1 2.1 3.8-.9 1 1.7-1.9 3.3 1.4 1.2c.5.3 1 .5 1.6.4l1.1.1a10 10 0 0 0 4.3-1.2l1.2-.7-1.9-3.3 1-1.7 3.8.9 1.1-2.1a10 10 0 0 0 0-4.4L18.9 7l-3.8.9-1-1.7 1.9-3.3-1.2-.7A10 10 0 0 0 10.1 2.1z"/><circle cx="12" cy="12" r="2.6"/></svg> APK Beta (Android) — v{$betaVersion}</h3>
            <div class="dsc-info">
                <p><strong>La beta usa LAS MISMAS BASES DE DATOS que la versi&oacute;n oficial: si decides usar la beta NO perder&aacute;s tu progreso en la versi&oacute;n oficial.</strong> Con ella puedes ir probando los cambios antes de nadie.</p>
                <p>Versi&oacute;n: <strong>v{$betaVersion}</strong> (versionCode {$betaCode}){if $betaSize} &middot; Tama&ntilde;o: {$betaSize}{/if}</p>
                <p>Compatible: Android 7.0 o superior</p>
                <p>Se instala <strong>ENCIMA</strong> de la app que ya tienes (misma firma oficial, no hay que desinstalar nada) y se actualiza sola desde su propio canal de pruebas, sin tocar la app oficial.</p>
                <p class="dsc-aviso">
                    Es una versi&oacute;n de PRUEBAS: puede cambiar de un d&iacute;a para otro.
                    Si encuentras algo raro, d&iacute;selo al administrador. Para jugar
                    normal, usa la APK oficial de arriba.
                </p>
            </div>
            {if $dl_ok_beta}<a href="{$betaUrl}" class="dsc-btn-beta" download>{else}<span class="dsc-btn-beta dsc-btn-nodisp"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M8 12h8"/></svg> En estos momentos no hay versi&oacute;n disponible</span>{/if}<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg> Descargar APK BETA</a>
        </div>
    </div>

    <div class="dsc-btn-web">
        <a href="game.php?page=overview"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polygon points="10 8 16 12 10 16 10 8"/></svg> Jugar directo en el navegador</a>
        <p>Sin descargar nada: entra y juega al instante desde cualquier dispositivo.</p>
    </div>

    <div class="dsc_req_box">
        <div class="dsc_req_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg> Requisitos m&iacute;nimos</div>
        <div class="dsc-req-grid">
            <div>
                <strong><i class="fab fa-android"></i> Android (APK)</strong>
                <ul>
                    <li>Android 7.0 o superior</li>
                    <li>2 GB de RAM recomendados</li>
                    <li>Espacio libre: 500 MB</li>
                    <li>Conexi&oacute;n a internet estable</li>
                </ul>
            </div>
            <div>
                <strong><i class="fab fa-windows"></i> Windows (instalador / launcher)</strong>
                <ul>
                    <li>Windows 10 u 11 (64 bits)</li>
                    <li>Procesador Intel/AMD de doble n&uacute;cleo</li>
                    <li>2 GB de RAM recomendados</li>
                    <li>~400 MB de espacio libre</li>
                    <li>Conexi&oacute;n a internet estable</li>
                </ul>
            </div>
            <div>
                <strong><i class="fab fa-linux"></i> Linux (launcher)</strong>
                <ul>
                    <li>Distribuci&oacute;n 64 bits con glibc moderna</li>
                    <li>Chromium, Chrome, Edge o Brave instalado</li>
                    <li>2 GB de RAM recomendados</li>
                    <li>~400 MB de espacio libre</li>
                    <li>Conexi&oacute;n a internet estable</li>
                </ul>
            </div>
        </div>
    </div>

    <div class="dsc-nota-final">
        <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.64-6.36L21 8"/><path d="M21 3v5h-5"/></svg>
        <span>La APK y los launchers se actualizan autom&aacute;ticamente: cuando sale una
        versi&oacute;n nueva, la app te avisa (Continuar / Actualizar con barra de progreso)
        y se actualiza sola al abrirla. Los instaladores de PC ya traen las
        im&aacute;genes del juego dentro, as&iacute; que jugar no gasta datos de im&aacute;genes.
        Descarga SIEMPRE desde esta p&aacute;gina oficial del juego.</span>
    </div>
</div>
</div>

{/block}
