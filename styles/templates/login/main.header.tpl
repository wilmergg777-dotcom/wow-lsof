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
	<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
	<meta name="theme-color" content="#0f1624">
	{* v3.6 (petición antigua): el celular veia el interfaz de PC escalado a 1024. *}
	{* v7.19: la APP (UA AstroIOMobile) ya NO se forzaba a 1024. *}
	{* v7.40 (petición del propietario): TODOS los navegadores móviles (Chrome del
	   celular incluido) abren la vista MOVIL: se elimina el forzado a width=1024
	   y el viewport queda en device-width, igual que ya hacia la APK. Los
	   media queries del tema (760px y war3d-adapt 390px) activan la vista móvil
	   y el ordenador NO cambia nada (su ventana sigue siendo device-width). *}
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

	<!-- v2.4.14 — CAPTCHA configurable: el widget de Turnstile solo se carga si el tipo elegido NO es imagen propia -->
	{if $capaktiv == 1 && $captipo != 'imagen'}
	<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
	{/if}

	<script>{if isset($code)}var loginError = {$code|json};{/if}</script>

	<!-- v2.4.28 — función de refresco del CAPTCHA de imagen (compartida por login, registro y recuperación).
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
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/movil-override.css?v={$REV}">
</head>
<body id="{$smarty.get.page|default:'overview'|escape}" class="{$bodyclass} login">

{* ═══════════════════════════════════════════════════════════════
   ASTROIO v2.4.35 — PANTALLA DE CARGA GLOBAL (petición del
   propietario): en vez de la abeja, una NAVE dibujada por código
   DESPEGANDO (inclinada hacia arriba, motor con llama que tiembla
   y HUMO debajo, sube-baja como si despegara), debajo el nombre
   del proyecto "AstroIO", debajo el texto de lo que está cargando
   y al final la barra de
   progreso. Sale cuando el usuario da click en un enlace interno
   o envía un formulario y la web demora en responder (login →
   vista principal incluido). Al terminar de cargar, la barra
   llega al final y pasa a donde iba. CERO emojis: todo SVG.
   ═══════════════════════════════════════════════════════════════ *}
<div id="astroio_load" style="display:none;" aria-hidden="true">
    <div class="aload_stage">
        <svg class="aload_ship" viewBox="0 0 140 130" width="128" height="119" aria-hidden="true">
            <defs>
                <linearGradient id="anave_hull" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0" stop-color="#f4faff"/>
                    <stop offset=".55" stop-color="#c3d6ec"/>
                    <stop offset="1" stop-color="#8fa9c9"/>
                </linearGradient>
                <linearGradient id="anave_fin" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0" stop-color="#7fd4ff"/>
                    <stop offset="1" stop-color="#2f7fb8"/>
                </linearGradient>
                <linearGradient id="anave_flame" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0" stop-color="#fff3d0"/>
                    <stop offset=".4" stop-color="#ffc766"/>
                    <stop offset="1" stop-color="#ff5533"/>
                </linearGradient>
                <filter id="anave_glow" x="-60%" y="-60%" width="220%" height="220%">
                    <feGaussianBlur stdDeviation="2.2" result="b"/>
                    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
                </filter>
            </defs>
            <g filter="url(#anave_glow)">
                {* humo que deja el motor al despegar *}
                <g fill="rgba(186,203,228,0.4)">
                    <circle class="aload_puff aload_p1" cx="54" cy="110" r="6"/>
                    <circle class="aload_puff aload_p2" cx="42" cy="117" r="4.5"/>
                    <circle class="aload_puff aload_p3" cx="66" cy="119" r="5"/>
                </g>
                {* la nave inclinada hacia arriba, despegando en diagonal *}
                <g class="aload_fly">
                    <g transform="rotate(14 70 62)">
                        {* llama del motor (tiembla) *}
                        <path class="aload_flame aload_flame_out" d="M63.5 96 q6.5 20 6.5 27 q0 -7 6.5 -27 z" fill="url(#anave_flame)"/>
                        <path class="aload_flame aload_flame_in" d="M66.5 96 q3.5 12 3.5 17 q0 -5 3.5 -17 z" fill="#ffe37a"/>
                        {* tobera *}
                        <path d="M62 88 h16 l3 8 h-22 z" fill="#5b7291"/>
                        {* aletas *}
                        <path d="M56 62 l-17 26 l12 -2 l9 -16 z" fill="url(#anave_fin)"/>
                        <path d="M84 62 l17 26 l-12 -2 l-9 -16 z" fill="url(#anave_fin)"/>
                        {* fuselaje *}
                        <path d="M70 10 q11 22 11 46 v26 q0 8 -11 8 q-11 0 -11 -8 v-26 q0 -24 11 -46 z" fill="url(#anave_hull)"/>
                        {* franjas técnicas *}
                        <path d="M62 52 h16 v3 h-16 z" fill="#38bdf8" opacity=".85"/>
                        <path d="M62 58 h16 v2 h-16 z" fill="#38bdf8" opacity=".55"/>
                        {* cabina *}
                        <ellipse cx="70" cy="38" rx="4.8" ry="7" fill="#0e2a4a"/>
                        <ellipse cx="70" cy="36.5" rx="3" ry="4.6" fill="#7fd4ff" opacity=".9"/>
                    </g>
                </g>
            </g>
        </svg>
        <div class="aload_title">AstroIO</div>
    </div>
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
    gap: 18px;
}
#astroio_load .aload_stage {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
}
#astroio_load .aload_ship {
    filter: drop-shadow(0 0 20px rgba(56, 189, 248, .35));
}
/* despegue: la abeja sube, se sostiene un momento y vuelve a subir-bajar */
#astroio_load .aload_fly {
    animation: aload_lift 2.1s ease-in-out infinite;
}
@keyframes aload_lift {
    0%   { transform: translateY(7px); }
    55%  { transform: translateY(-8px); }
    100% { transform: translateY(7px); }
}
/* llama del motor: tiembla como empuje real */
#astroio_load .aload_flame {
    transform-box: fill-box;
    transform-origin: 50% 0%;
    animation: aload_flame .42s ease-in-out infinite alternate;
}
#astroio_load .aload_flame_in { animation-duration: .3s; }
@keyframes aload_flame {
    from { transform: scaleY(.72) scaleX(.92); opacity: .85; }
    to   { transform: scaleY(1.1) scaleX(1.04); opacity: 1; }
}
/* humo que deja el motor debajo de la nave */
#astroio_load .aload_puff {
    opacity: 0;
    transform-box: fill-box;
    transform-origin: center;
    animation: aload_puff 1.2s ease-out infinite;
}
#astroio_load .aload_p2 { animation-delay: .35s; }
#astroio_load .aload_p3 { animation-delay: .7s; }
@keyframes aload_puff {
    0%   { opacity: 0;  transform: translateY(0) scale(.5); }
    30%  { opacity: .9; }
    100% { opacity: 0;  transform: translateY(16px) scale(1.5); }
}
/* nombre del proyecto */
#astroio_load .aload_title {
    font: 800 clamp(24px, 6vw, 32px)/1 "Segoe UI", Arial, sans-serif;
    letter-spacing: .14em;
    background: linear-gradient(90deg, #eaf7ff, #7fd4ff 55%, #38bdf8);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 0 12px rgba(56, 189, 248, .45));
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