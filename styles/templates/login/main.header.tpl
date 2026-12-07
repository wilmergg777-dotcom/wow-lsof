{* ============================================================
   ASTROIO v8.0 &mdash; LOGIN ULTIMATE (clon de los archivos reales de
   https://github.com/ultimateXnova/ultimateXnova, tema nextgen)
   styles/templates/login/main.header.tpl
   Bootstrap 5 + UIKit + fuentes Rajdhani/Space Mono + login.css
   + capas .login-background (misma imagen animada de la nave).
   Meta y scripts propios del juego conservados.
   ============================================================ *}
<!DOCTYPE html>
<!--[if lt IE 7 ]> <html lang="{$lang}" class="no-js ie6"> <![endif]-->
<!--[if IE 7 ]>    <html lang="{$lang}" class="no-js ie7"> <![endif]-->
<!--[if IE 8 ]>    <html lang="{$lang}" class="no-js ie8"> <![endif]-->
<!--[if IE 9 ]>    <html lang="{$lang}" class="no-js ie9"> <![endif]-->
<!--[if (gt IE 9)|!(IE)]><!--> <html lang="{$lang}" class="no-js"> <!--<![endif]-->
<head>
	<meta charset="UTF-8">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	{assign var="REV" value="1.0.0.8" nocache}

	<!-- Bootstrap 5 (igual que ultimateXnova) -->
	<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-EVSTQN3/azprG1Anm3QDgpJLIm9Nao0Yz1ztcQTwFspd3yD65VohhpuuCOmLASjC" crossorigin="anonymous">
	<script src="https://cdn.jsdelivr.net/npm/@popperjs/core@2.9.2/dist/umd/popper.min.js" integrity="sha384-IQsoLXl5PILFhosVNubq5LC7Qb9DXgDA9i+tQ8Zj3iwWAwPtgFTxbJ8NT4GN1R8p" crossorigin="anonymous"></script>
	<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.0.2/dist/js/bootstrap.min.js" integrity="sha384-cVKIPhGWiC2Al4u+LWgxfKTRIcfu0JTxR+EQDz/bgldoEyl4H0zUF0QKbrJ0EcQF" crossorigin="anonymous"></script>
	<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.3/font/bootstrap-icons.css">

	<!-- NG Fonts + Libraries + CSS (copiados de ultimateXnova, tema nextgen) -->
	<link rel="stylesheet" href="styles/theme/gow/ultimate/css/fonts.css">
	<link rel="stylesheet" href="styles/theme/gow/ultimate/css/uikit.min.css">
	<link rel="stylesheet" href="styles/theme/gow/ultimate/css/login.css">
	<link rel="stylesheet" href="styles/theme/gow/ultimate/css/style.css">

	<link rel="shortcut icon" href="./favicon.ico" type="image/x-icon">
	<title>{block name="title"} - {$gameName}{/block}</title>
	<meta name="generator" content="2Moons {$VERSION}">
	<meta name="keywords" content="AstroIO, XNova, 2Moons, Space, Browsergame, Estrategia espacial, Servidor privado">
	<meta name="description" content="AstroIO &mdash; Juego de estrategia espacial en tiempo real. Construye tu imperio, gestiona recursos, investiga tecnolog&iacute;as, forja alianzas y conquista la galaxia.">
	<meta name="theme-color" content="#000000">

	<!--[if lt IE 9]>
	<script src="scripts/base/html5.js"></script>
	<![endif]-->
	<script src="scripts/base/jquery.js"></script>
	<script src="scripts/base/jquery.cookie.js"></script>
	<script src="scripts/base/jquery.fancybox.js?v={$REV}"></script>
	<script src="scripts/login/main.js"></script>

	<!-- ✅ v2.4.14 — CAPTCHA configurable: el widget de Turnstile solo se carga si el tipo elegido NO es imagen propia -->
	{if $capaktiv == 1 && $captipo != 'imagen'}
	<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
	{/if}

	<script>{if isset($code)}var loginError = {$code|json};{/if}</script>

	<!-- ✅ v2.4.28 — función de refresco del CAPTCHA de imagen (compartida por login, registro y recuperación).
	     El código vive en la SESIÓN del juego: con pedir captcha.php?t=timestamp basta (anti-caché),
	     captcha.php genera un código NUEVO y lo guarda en la sesión. Ya no hay token en la URL. -->
	<script>{literal}
	function astroCaptchaRefresh() {
		var img = document.getElementById('astroCaptchaImg');
		if (img) { img.src = 'captcha.php?t=' + (new Date()).getTime(); }
		var inp = document.getElementById('astroCaptchaCode');
		if (inp) { inp.value = ''; }
	}
	{/literal}</script>
	{block name="script"}{/block}

	<style>
	/* El style.css de ultimate pide img/background/mars.webp que no usamos:
	   el fondo real del login son las capas .login-background */
	html { background-image: none !important; background: #000 !important; }
	</style>
</head>
<body id="{$smarty.get.page|default:'overview'|escape}" class="{$bodyclass} login">

{* ═══════════════════════════════════════════════════════════════
   ASTROIO v6.2 — PANTALLA DE CARGA GLOBAL (foto de referencia):
   logo brillante + texto de lo que está cargando + barra de
   progreso. Sale cuando el usuario da click en un enlace interno
   o envía un formulario y la web demora en responder (login →
   vista principal incluido). Al terminar de cargar, la barra
   llega al final y pasa a donde iba.
   ═══════════════════════════════════════════════════════════════ *}
<div id="astroio_load" style="display:none;" aria-hidden="true">
    <svg class="aload_logo" viewBox="0 0 100 100" width="86" height="86" aria-hidden="true">
        <defs>
            <linearGradient id="aloadgrad" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0" stop-color="#d9efff"/>
                <stop offset="0.5" stop-color="#7fd4ff"/>
                <stop offset="1" stop-color="#3b82f6"/>
            </linearGradient>
            <filter id="aloadglow" x="-60%" y="-60%" width="220%" height="220%">
                <feGaussianBlur stdDeviation="2.4" result="b"/>
                <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
        </defs>
        <g filter="url(#aloadglow)" transform="rotate(45 50 50)">
            <path d="M50 4 L58 42 L96 50 L58 58 L50 96 L42 58 L4 50 L42 42 Z" fill="url(#aloadgrad)"/>
        </g>
    </svg>
    <div class="aload_text" id="aload_text">Verificando conexi&oacute;n con el servidor...</div>
    <div class="aload_bar"><div class="aload_fill" id="aload_fill"></div></div>
</div>
<style>
#astroio_load {
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: #0d1526;
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 20px;
}
#astroio_load .aload_logo {
    animation: aload_pulse 1.6s ease-in-out infinite;
    filter: drop-shadow(0 0 22px rgba(80, 180, 255, .55));
}
@keyframes aload_pulse {
    0%, 100% { opacity: 1;    transform: scale(1); }
    50%      { opacity: .82;  transform: scale(1.05); }
}
#astroio_load .aload_text {
    color: #8fa3c8;
    font-size: 13px;
    letter-spacing: .02em;
    font-family: "Segoe UI", Arial, sans-serif;
}
#astroio_load .aload_bar {
    width: min(280px, 62vw);
    height: 4px;
    background: #16233d;
    border-radius: 999px;
    overflow: hidden;
}
#astroio_load .aload_fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #38bdf8, #22d3ee);
    border-radius: 999px;
    box-shadow: 0 0 12px rgba(34, 211, 238, .8);
    transition: width .25s ease;
}
</style>
<script>
(function () {
    var ov    = document.getElementById('astroio_load');
    var txt   = document.getElementById('aload_text');
    var fill  = document.getElementById('aload_fill');
    if (!ov || !txt || !fill) return;
    var KEY = 'astroio_load_state';
    var done = false;

    function show(label) {
        if (done) return;
        txt.innerHTML = label;
        ov.style.display = 'flex';
        creep();
    }
    function creep() {
        clearInterval(window.__aloadTimer);
        var p = 12;
        fill.style.width = p + '%';
        window.__aloadTimer = setInterval(function () {
            p = Math.min(85, p + (85 - p) * 0.06 + 0.35);
            fill.style.width = p + '%';
        }, 180);
    }
    function finish() {
        if (done || ov.style.display === 'none') return;
        done = true;
        clearInterval(window.__aloadTimer);
        fill.style.width = '100%';
        setTimeout(function () {
            ov.style.display = 'none';
            try { sessionStorage.removeItem(KEY); } catch (e) {}
        }, 280);
    }

    /* ¿Venimos de una navegación pendiente? Mostrar la pantalla ya */
    var st = null;
    try { st = JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (e) {}
    if (st && st.label && (Date.now() - st.t) < 30000) {
        show(st.label);
    }

    window.addEventListener('load', finish);
    setTimeout(finish, 20000); /* failsafe: no dejar la pantalla colgada */

    /* Etiqueta según la página destino */
    function labelFor(href) {
        var FALLBACK = 'Verificando conexi&oacute;n con el servidor...';
        try {
            var u = new URL(href, location.href);
            var page = u.searchParams.get('page') || '';
            var mode = u.searchParams.get('mode') || '';
            var map = {
                overview:        'Cargando vista principal...',
                buildings:       'Cargando edificios...',
                resources:       'Cargando producci&oacute;n y almacenes...',
                research:        'Cargando investigaciones...',
                techtree:        'Cargando &aacute;rbol tecnol&oacute;gico...',
                battleSimulator: 'Cargando simulador de batalla...',
                fleetTable:      'Cargando base de flotas...',
                galaxy:          'Cargando galaxia...',
                alliance:        'Cargando alianza...',
                officier:        'Cargando oficiales...',
                statistics:      'Cargando estad&iacute;sticas...',
                imperium:        'Cargando imperio...',
                buddylist:       'Cargando amigos...',
                records:         'Cargando records...',
                battleHall:      'Cargando sal&oacute;n de la fama...',
                settings:        'Cargando ajustes...',
                messages:        'Cargando mensajes...',
                market:          'Cargando mercado...',
                wallet:          'Cargando banco...',
                shop:            'Cargando tienda...',
                battlepass:      'Cargando pase de batalla...',
                tasks:           'Cargando tareas...',
                events:          'Cargando eventos...',
                improvements:    'Cargando mejoras...',
                planet:          'Cargando planetario...'
            };
            if (page === 'shipyard') {
                return mode === 'defense' ? 'Cargando defensas...' : 'Cargando naves del hangar...';
            }
            if (map[page]) return map[page];
            if (page) return 'Cargando ' + page + '...';
            return FALLBACK;
        } catch (e) {
            return FALLBACK;
        }
    }

    /* Click en enlaces internos: marcar el estado y mostrar la pantalla
       desde YA (cubre el tiempo de espera del servidor) */
    document.addEventListener('click', function (e) {
        if (e.button && e.button !== 0) return;
        var a = e.target.closest ? e.target.closest('a') : null;
        if (!a) return;
        var href = a.getAttribute('href') || '';
        if (!href || href.charAt(0) === '#' || /^(javascript:|mailto:|tel:)/i.test(href)) return;
        if (a.target === '_blank' || a.hasAttribute('data-noload')) return;
        var u;
        try { u = new URL(href, location.href); } catch (err) { return; }
        if (u.origin !== location.origin) return; /* solo navegación interna */
        var st = { label: labelFor(href), t: Date.now() };
        try { sessionStorage.setItem(KEY, JSON.stringify(st)); } catch (err) {}
        show(st.label);
    }, true);

    /* Envío de formularios (login incluido) */
    document.addEventListener('submit', function (e) {
        var f = e.target;
        if (!f || !f.tagName || f.tagName !== 'FORM') return;
        var label = 'Cargando datos...';
        var act = (f.getAttribute('action') || '') + ' ' + (f.id || '') + ' ' + (f.name || '');
        if (/login|index\.php/i.test(act)) label = 'Iniciando sesi&oacute;n...';
        var st = { label: label, t: Date.now() };
        try { sessionStorage.setItem(KEY, JSON.stringify(st)); } catch (err) {}
        show(st.label);
    }, true);
})();
</script>

	<div class="login-background">
		<div class="bg-1"></div>
		<div class="bg-2"></div>
		<div class="bg-3"></div>
	</div>
<div id="page">