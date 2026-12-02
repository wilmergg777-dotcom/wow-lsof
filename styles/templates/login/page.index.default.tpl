{block name="title" prepend}{$LNG.siteTitleIndex}{/block}
{block name="content"}
{* ============================================================
   ASTROIO v10.0 — LOGIN COSMOS (Glassmorphism)
   ============================================================ *}
{literal}
<style>
/* 1. DESTRUCCIÓN DE FONDOS BLANCOS */
body, html, #content, .content, .uk-container, section, .astrolay_box_out, .astrolay_box_inner, .box-out-content-center, .box-inner-content-center {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    background-image: none !important;
}

/* 2. BARRA DE ESTADO */
.uxn_statusbar {
    background: rgba(10, 15, 25, 0.85) !important;
    backdrop-filter: blur(10px);
    border: 1px solid #ff5e00 !important;
    border-radius: 12px;
    padding: 12px 20px;
    margin: 0 auto 50px auto;
    max-width: 800px;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 30px;
    flex-wrap: wrap;
    font-family: "Space Mono", monospace;
    color: #fff;
    box-shadow: 0 4px 15px rgba(0,0,0,0.5) !important;
}
.uxn_uni { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; justify-content: center; }
.uxn_stat { display: flex; flex-direction: column; align-items: center; gap: 3px; min-width: 60px; }
.uxn_lab { font-size: 9px; color: #9a9a9a; font-weight: 700; text-transform: uppercase; letter-spacing: 1.5px; }
.uxn_val { font-size: 14px; font-weight: 700; display: flex; align-items: center; gap: 6px; }
.uxn_green { color: #35ff8f; }
.uxn_red { color: #ff5252; }
.uxn_cyan { color: #59d6ff; }
.uxn_purple { color: #d946ef; }
.uxn_dot { width: 8px; height: 8px; border-radius: 50%; }
.uxn_dot_green { background: #35ff8f; box-shadow: 0 0 8px #35ff8f; animation: uxn_pulse 1.5s infinite; }
.uxn_dot_red { background: #ff5252; box-shadow: 0 0 8px #ff5252; }
@keyframes uxn_pulse { 0% { transform: scale(0.95); } 70% { transform: scale(1.1); box-shadow: 0 0 0 6px rgba(53,255,143,0); } 100% { transform: scale(0.95); } }
.uxn_age { display: flex; align-items: baseline; gap: 5px; }
.uxn_age b { font-size: 20px; color: #fff; line-height: 1; }
.uxn_age small { font-size: 9px; color: #9a9a9a; letter-spacing: 1.5px; font-weight: 700; }

/* 2b. TARJETA DE PRESENTACIÓN DEBAJO DEL PANEL DE ESTADO (v2.4.14) */
.uxn_intro_strip {
    background: rgba(10, 15, 25, 0.85) !important;
    backdrop-filter: blur(15px);
    -webkit-backdrop-filter: blur(15px);
    border: 1px solid #ff5e00 !important;
    border-radius: 12px !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.9) !important;
    max-width: 800px;
    margin: 0 auto 50px auto;
    padding: 25px 35px !important;
    text-align: center;
}
.uxn_intro_strip p {
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: #e0e0e0 !important;
    margin: 0 0 18px 0 !important;
    text-align: center;
}
.uxn_intro_btns {
    display: flex;
    justify-content: center;
    gap: 15px;
    flex-wrap: wrap;
}
.uxn_intro_btns .btn {
    margin: 0;
    min-width: 230px;
}

/* 2c. TARJETA ÚLTIMA NOTICIA (v2.4.14) */
.uxn_noticia_meta {
    font-size: 11px !important;
    color: #9a9a9a !important;
    margin-bottom: 10px !important;
    text-transform: uppercase;
    letter-spacing: 1px;
}
.uxn_noticia_titulo {
    font-size: 17px !important;
    font-weight: 700;
    color: #59d6ff !important;
    margin-bottom: 12px !important;
}
.uxn_noticia_texto {
    font-size: 14px !important;
    line-height: 1.6 !important;
    color: #e0e0e0 !important;
    max-height: 180px;
    overflow-y: auto;
    padding-right: 6px;
    margin-bottom: 10px !important;
    text-align: left;
}
.uxn_noticia_texto img { max-width: 100%; }

/* ✅ FIX v2.4.31 — LA TARJETA DE ÚLTIMA NOTICIA YA NO SE ESTIRA SIEMPRE:
   antes el contenedor forzaba align-items:stretch y la tarjeta de noticia
   crecía hasta igualar la tarjeta de Iniciar Sesión aunque la noticia fue-
   ra corta, quedando un hueco enorme entre el texto y "Ver todas las
   noticias". Ahora, en pantallas grandes, cada tarjeta mide lo que pide
   su contenido: la de noticia SOLO se estira cuando el mensaje es largo
   (el texto crece hasta 420px y de ahí en adelante hace scroll).
   El align-items:flex-start va en un bloque DESPUÉS de la regla base del
   contenedor (más abajo): si se declara antes, la regla base posterior lo
   pisa y no aplica. El stretch base se conserva para el modo columna de
   móvil (<1001px), donde las tarjetas deben ocupar el ancho completo. */
@media (min-width: 1001px) {
    .uxn_flex_container .box-border .uxn_noticia_texto {
        flex: 0 0 auto;
        min-height: 0;
        max-height: 420px;
    }
    .uxn_flex_container .box-border {
        justify-content: flex-start;
    }
}

/* 3. CONTENEDOR DE LAS 2 CAJAS */
.uxn_flex_container {
    display: flex;
    justify-content: space-between;
    align-items: stretch; /* Solo importa en móvil (columna, tarjetas a ancho completo); en PC el FIX v2.4.31 de abajo lo cambia a flex-start */
    flex-wrap: nowrap;
    width: 100%;
    max-width: 1350px;
    margin: 0 auto;
    padding: 0 20px;
    box-sizing: border-box;
}

/* ✅ FIX v2.4.31 (parte 2) — va DESPUÉS de la regla base a propósito para
   ganarle: en PC cada tarjeta del login mide lo que pide su contenido, así
   la tarjeta de ÚLTIMA NOTICIA no se estira hasta igualar a la de Iniciar
   Sesión cuando la noticia es corta. */
@media (min-width: 1001px) {
    .uxn_flex_container {
        align-items: flex-start;
    }
}

/* 4. CAJAS GLASSMORPHISM */
.uxn_flex_container .box-border {
    background: rgba(10, 15, 25, 0.85) !important;
    backdrop-filter: blur(15px);
    -webkit-backdrop-filter: blur(15px);
    border: 1px solid #ff5e00 !important;
    border-radius: 12px !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.9) !important;
    padding: 35px 40px !important;
    width: 100%;
    max-width: 400px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.uxn_flex_container p {
    font-size: 15px !important;
    line-height: 1.6 !important;
    color: #e0e0e0 !important;
    margin-bottom: 25px !important;
    text-align: center;
}

.uxn_flex_container h1 {
    font-size: 22px !important;
    margin-bottom: 25px !important;
    text-align: center;
    color: #fff !important;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* 5. INPUTS OSCUROS (Fuerza Bruta para que no se vean blancos) */
.uxn_flex_container #login input[type="text"],
.uxn_flex_container #login input[type="password"],
.uxn_flex_container #login select {
    font-size: 15px !important;
    padding: 14px 16px !important;
    border-radius: 8px !important;
    background-color: rgba(0, 0, 0, 0.6) !important; /* Fondo negro transparente */
    color: #ffffff !important; /* Texto blanco */
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    transition: 0.3s ease !important;
    width: 100% !important;
    box-sizing: border-box !important;
    margin-bottom: 15px !important;
}

.uxn_flex_container #login input[type="text"]:focus,
.uxn_flex_container #login input[type="password"]:focus,
.uxn_flex_container #login select:focus {
    border-color: #00e0ff !important;
    box-shadow: 0 0 12px rgba(0, 224, 255, 0.5) !important;
    outline: none !important;
    background-color: rgba(0, 0, 0, 0.8) !important;
}

.uxn_flex_container #login input::placeholder {
    color: #64748b !important;
}

.uxn_flex_container #login select option {
    background: #0f1624 !important;
    color: #ffffff !important;
}

/* 6. BOTONES */
.uxn_flex_container .btn {
    font-size: 15px !important;
    padding: 14px !important;
    border-radius: 8px !important;
    background: #222c3c !important;
    border: 1px solid #444 !important;
    color: #ffffff !important;
    text-transform: uppercase;
    letter-spacing: 1px;
    font-weight: 700;
    transition: 0.3s ease !important;
    display: block;
    width: 100%;
    text-align: center;
    text-decoration: none;
    box-sizing: border-box;
}

.uxn_flex_container .btn:hover {
    background: #2e3a4e !important;
    border-color: #ff5e00 !important;
    box-shadow: 0 0 15px rgba(255, 94, 0, 0.4) !important;
    transform: translateY(-2px);
}

/* Botón de Iniciar Sesión (Cyan) */
.uxn_flex_container #loginButton {
    background: rgba(0, 224, 255, 0.15) !important;
    border-color: #00e0ff !important;
    color: #00e0ff !important;
}
.uxn_flex_container #loginButton:hover {
    background: rgba(0, 224, 255, 0.3) !important;
    color: #ffffff !important;
    box-shadow: 0 0 18px rgba(0, 224, 255, 0.5) !important;
    border-color: #00e0ff !important;
}

/* Etiquetas y Errores */
.uxn_uni_label { 
    color: #94a3b8 !important; 
    font-size: 12px; 
    letter-spacing: 1px; 
    text-transform: uppercase; 
    margin-bottom: 8px; 
    display: block; 
    text-align: left; 
    font-weight: 600; 
}
.alert-astrio { 
    background: rgba(239, 68, 68, 0.2); 
    border: 1px solid #ef4444; 
    color: #fff; 
    border-radius: 8px; 
    padding: 10px; 
    font-size: 13px; 
    margin: 0 0 15px; 
    text-align: center;
}

/* Móviles */
@media (max-width: 1000px) {
    .uxn_flex_container {
        flex-direction: column;
        justify-content: center;
        gap: 30px;
        margin-top: 20px;
    }
    .uxn_flex_container .box-border {
        max-width: 100%;
    }
}
</style>

<script>
// 7. SCRIPT FRANCOTIRADOR (Elimina cualquier blanco que se escape)
document.addEventListener("DOMContentLoaded", function() {
    var elements = document.querySelectorAll('div, section, table, td, input');
    elements.forEach(function(el) {
        var bgColor = window.getComputedStyle(el).backgroundColor;
        if (bgColor === 'rgb(255, 255, 255)' || bgColor === 'rgba(255, 255, 255, 1)' || bgColor === 'rgb(240, 240, 240)') {
            el.style.setProperty('background', 'transparent', 'important');
            el.style.setProperty('background-color', 'transparent', 'important');
            el.style.setProperty('border', 'none', 'important');
            el.style.setProperty('box-shadow', 'none', 'important');
        }
    });
});
</script>
{/literal}

<!-- Contenedor principal -->
<div class="uk-container uk-clearfix" style="padding-top:20px; background: transparent !important; border: none !important; box-shadow: none !important;">

<!-- ═══ BARRA DE ESTADO DE UNIVERSOS ═══ -->
<div class="uxn_statusbar">
    {foreach $allUniversesStats as $uniStats}
    <div class="uxn_uni">
        <div class="uxn_stat">
            <span class="uxn_lab">ESTADO</span>
            {if isset($uniStats.isOnline) && $uniStats.isOnline === false}
                <span class="uxn_val uxn_red"><span class="uxn_dot uxn_dot_red"></span> OFFLINE</span>
            {else}
                <span class="uxn_val uxn_green"><span class="uxn_dot uxn_dot_green"></span> EN LÍNEA</span>
            {/if}
        </div>
        <div class="uxn_stat">
            <span class="uxn_lab">UNIVERSO</span>
            <span class="uxn_val uxn_purple">{$uniStats.name|default:'Andrómeda'}</span>
        </div>
        <div class="uxn_stat">
            <span class="uxn_lab">ONLINE</span>
            <span class="uxn_val uxn_cyan">{$uniStats.usersOnline|default:0}</span>
        </div>
        <div class="uxn_stat">
            <span class="uxn_lab">ÚLTIMAS 24H</span>
            <span class="uxn_val uxn_cyan">{$uniStats.users24h|default:0}</span>
        </div>
        <div class="uxn_stat">
            <span class="uxn_lab">EDAD DEL UNIVERSO</span>
            <div class="uxn_age"><b>{$uniStats.age|default:1}</b><small>DÍAS</small></div>
        </div>
    </div>
    {/foreach}
</div>

<!-- ═══ TARJETA DE PRESENTACIÓN (debajo del panel de estado) ═══ -->
<div class="uxn_intro_strip">
    {if !empty($descText)}
        <p>{$descText}</p>
    {else}
        <p>AstroIO es un juego de estrategia espacial en tiempo real donde cada decisión cuenta. Construye tu imperio, gestiona recursos, investiga tecnologías, forja alianzas y conquista la galaxia. Aquí la estrategia lo es todo. Solo necesitas un navegador para jugar.</p>
    {/if}
    <div class="uxn_intro_btns">
        <a class="btn" href="index.php?page=register">{$LNG.buttonRegister}</a>
        <a class="btn" href="index.php?page=screens">{$LNG.buttonScreenshot|default:'Imágenes del juego'}</a>
    </div>
</div>

<!-- ═══ CONTENEDOR DE LAS DOS CAJAS ═══ -->
<div class="uxn_flex_container">

    <!-- TARJETA IZQUIERDA: Última noticia publicada en el juego (v2.4.14) -->
    <div class="box-border">
        <h1>Última Noticia</h1>
        {if !empty($ultimaNoticia)}
            <p class="uxn_noticia_meta">{$ultimaNoticia.from}</p>
            <p class="uxn_noticia_titulo">{$ultimaNoticia.title}</p>
            <div class="uxn_noticia_texto">{$ultimaNoticia.text}</div>
            <a class="btn" href="index.php?page=news">Ver todas las noticias</a>
        {else}
            <p>No hay noticias publicadas todavía. En cuanto el equipo publique una noticia, aparecerá aquí.</p>
        {/if}
    </div>

    <!-- TARJETA DERECHA: Iniciar Sesión -->
    <div class="box-border">
        <h1>{$LNG.loginHeader}</h1>

        {if !empty($code)}
        <div class="alert-astrio">{$code}</div>
        {/if}

        <form id="login" name="login" action="index.php?page=login" data-action="index.php?page=login" method="post">
            <div class="d-flex flex-column form-group">

                {if $isMultiUniverse}
                <label class="uxn_uni_label" for="universe">Selecciona tu universo</label>
                <select class="form-select w-100 changeAction" name="uni" id="universe">
                    {if !empty($universeSelect)}
                        {foreach $universeSelect as $uniID => $uniName}
                            <option value="{$uniID}" {if isset($UNI) && $uniID == $UNI}selected{/if}>{$uniName}</option>
                        {/foreach}
                    {else}
                        <option value="1" selected>Universo 1</option>
                    {/if}
                </select>
                {/if}

                <input class="form-control w-100" id="username" type="text" name="username" placeholder="{$LNG.loginUsername}">
                <input class="form-control w-100" id="password" type="password" name="password" placeholder="{$LNG.loginPassword}">

                <!-- ✅ CAPTCHA v2.4.28: imagen propia (por sesión) o Cloudflare Turnstile, según el panel admin.
                     ✅ v2.4.30: flex-wrap en la fila — en pantallas angostas (APK) el botón Refrescar baja
                     DEBAJO de la imagen en vez de cortarse a la derecha; en PC la fila completa cabe y no
                     cambia nada (padding del botón algo menor para asegurar que siga en una sola línea). -->
                {if $capaktiv == 1 && $captipo == 'imagen'}
                <label class="uxn_uni_label" for="astroCaptchaCode">Código de seguridad</label>
                <div style="display:flex; align-items:center; flex-wrap:wrap; gap:10px; margin:5px 0 12px;">
                    <img id="astroCaptchaImg" src="captcha.php?t={$smarty.now}" alt="Código de seguridad" width="180" height="56" style="flex:0 0 auto; border-radius:8px; border:1px solid rgba(255,255,255,0.25); background:#0d1526; cursor:pointer;" title="Haz clic para ver otro código" onclick="astroCaptchaRefresh();">
                    <button type="button" class="btn" onclick="astroCaptchaRefresh();" style="width:auto; padding:10px 12px; margin:0; white-space:nowrap;">Refrescar</button>
                </div>
                <input class="form-control w-100" id="astroCaptchaCode" type="text" name="captcha_code" maxlength="8" autocomplete="off" style="text-transform:uppercase;" placeholder="Escribe el código de la imagen">
                {elseif $capaktiv == 1}
                <!-- Cloudflare Turnstile: widget de seguridad en el login -->
                <div class="cf-turnstile" data-sitekey="{$cappublic}" data-theme="dark" data-language="es" data-retry="auto" data-refresh-expired="auto" data-error-callback="astroTurnstileError" data-expired-callback="astroTurnstileExpired" style="margin: 5px 0 15px; display: flex; justify-content: center;"></div>
                {literal}
                <script>
                // ✅ FIX v2.4.21 — CAPTCHA SILENCIOSO CON AUTO-RECUPERACIÓN:
                // · Ya NO se muestra NINGÚN mensaje de error en pantalla (el
                //   aviso naranja con el código de Cloudflare desaparece).
                // · Si el widget falla o la verificación caduca, se reinicia solo
                //   y en silencio (reintentos con espera creciente y tope para
                //   no entrar en bucle).
                // · Cuando el navegador restaura la página desde su caché (botón
                //   atrás, volver tras salir del juego), la página se recarga
                //   sola para que el captcha nazca fresco: desaparecen los
                //   errores de caché en cadena que bloqueaban el acceso.
                function astroTurnstileError(errorCode) {
                    if (window.console) { console.log('[AstroIO][Turnstile] Error del widget: ' + errorCode + ' — reinicio automático en silencio'); }
                    astroTurnstileReintentar();
                }
                function astroTurnstileExpired() {
                    if (window.console) { console.log('[AstroIO][Turnstile] Verificación caducada — renovando en silencio'); }
                    astroTurnstileReintentar();
                }
                var astroTurnstileIntentos = 0;
                function astroTurnstileReintentar() {
                    if (astroTurnstileIntentos >= 3) { return; }
                    astroTurnstileIntentos++;
                    setTimeout(function () {
                        try {
                            if (window.turnstile) { turnstile.reset(); }
                        } catch (e) {
                            if (window.console) { console.log('[AstroIO][Turnstile] El widget aún no está listo para reiniciar'); }
                        }
                    }, astroTurnstileIntentos === 1 ? 1500 : (astroTurnstileIntentos === 2 ? 4000 : 8000));
                }
                // Si el navegador restaura esta página desde la caché (botón
                // atrás, volver después de salir del juego), el widget queda en
                // estado muerto y dispara errores en cadena. Una recarga
                // automática lo evita por completo.
                window.addEventListener('pageshow', function (ev) {
                    if (ev && ev.persisted) { window.location.reload(); }
                });
                </script>
                {/literal}
                {/if}

                <button id="loginButton" class="btn" type="submit">{$LNG.loginButton}</button>

            </div>
        </form>

        {if $mailEnable}
            <a class="btn" style="margin-top: 15px; font-size: 13px !important; background: transparent !important; border: none !important; box-shadow: none !important; color: #94a3b8 !important;" href="index.php?page=lostPassword">{$LNG.buttonLostPassword}</a>
        {/if}

        {if $discordEnable}
            <a href="index.php?page=ExternalAuth&method=discord" class="btn" style="display:flex; align-items:center; justify-content:center; gap:8px; margin-top: 15px; background: rgba(88, 101, 242, 0.2) !important; border-color: #5865F2 !important; color: #fff !important;">
                <img src="styles/theme/gow/ultimate/img/social/discord-mark-white.svg" width="20px" alt=""> Entrar con Discord
            </a>
        {/if}

        {if $facebookEnable}
            <a href="#" data-href="index.php?page=externalAuth&method=facebook" class="fb_login" style="display:block; margin-top:15px; text-align:center;">
                <img src="styles/resource/images/facebook/fb-connect-large.png" alt="Facebook" style="max-width:100%;">
            </a>
        {/if}

        <p class="info" style="text-align:center; margin:15px 0 0; font-size:13px; color:#64748b;">{$loginInfo}</p>
    </div>

</div>

<div class="uk-clearfix"></div>
</div>

{/block}