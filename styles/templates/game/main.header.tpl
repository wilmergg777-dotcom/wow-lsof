<!DOCTYPE html>

<!--[if lt IE 7 ]> <html lang="{$lang}" class="no-js ie6"> <![endif]-->
<!--[if IE 7 ]>    <html lang="{$lang}" class="no-js ie7"> <![endif]-->
<!--[if IE 8 ]>    <html lang="{$lang}" class="no-js ie8"> <![endif]-->
<!--[if IE 9 ]>    <html lang="{$lang}" class="no-js ie9"> <![endif]-->
<!--[if (gt IE 9)|!(IE)]><!--> <html lang="{$lang}" class="no-js"> <!--<![endif]-->
<head>
	<title>{block name="title"} - {$uni_name} - {$game_name}{/block}</title>
	<meta name="generator" content="2Moons {$VERSION}">
	<!-- 
		This website is powered by 2Moons {$VERSION}
		2Moons is a free Space Browsergame initially created by Jan Kröpke and licensed under GNU/GPL.
		2Moons is copyright 2009-2018 of Jan Kröpke. Extensions are copyright of their respective owners.
		Information and contribution at http://2moons.de/
	-->
	{if !empty($goto)}
	<meta http-equiv="refresh" content="{$gotoinsec};URL={$goto}">
	{/if}
	<meta http-equiv="content-type" content="text/html; charset=UTF-8">
	{* v3.5 (petición del propietario): la vista del celular debe ser IDÉNTICA a la de PC.
	   Ancho fijo 1024 en vez de device-width: el teléfono carga el interfaz completo
	   de PC escalado a la pantalla (zoom con los dedos para acercar). *}
	<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
	{* v3.6 (petición antigua): el celular veia el interfaz de PC escalado a 1024. *}
	{* v7.19: la APP (UA AstroIOMobile) ya NO se forzaba a 1024. *}
	{* v7.40 (petición del propietario): TODOS los navegadores móviles (Chrome del
	   celular incluido) abren la vista MOVIL: se elimina el forzado a width=1024
	   y el viewport queda en device-width, igual que ya hacia la APK. Los
	   media queries del tema (760px y war3d-adapt 390px) activan la vista móvil
	   y el ordenador NO cambia nada (su ventana sigue siendo device-width). *}
	<meta name="theme-color" content="#0f1624">

	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/boilerplate.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/main.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/all.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/jquery.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/jquery.fancybox.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/validationEngine.jquery.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="{$dpath}ingame.css?v={$REV}">
	<!-- ═══════════════════════════════════════════
	     AstroIO v2.4.3 — Estilo unificado (look Banco de Alianza)
	     + Font Awesome (iconos de todo el sistema unificado)
	     Debe ir DESPUES de ingame.css para ganar el orden de cascada
	     ═══════════════════════════════════════════ -->
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/fontawesome-free-5.0.6/fontawesome-free-5.0.6/web-fonts-with-css/css/fontawesome-all.min.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/astroio-ui.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/movil-override.css?v={$REV}">
	<!-- v7.55: override movil/tablet SIEMPRE el ultimo de la cadena -->
	<link rel="shortcut icon" href="./favicon.ico" type="image/x-icon">

	<!-- ═══════════════════════════════════════════════
	     AstroIO v3.0 — Variables globales del tema
	     Disponibles en TODOS los templates del juego
	     Uso: var(--bg-card), var(--accent-cyan), etc.
	     Compatibilidad v2.2 (--astroio-*) preservada
	     ═══════════════════════════════════════════════ -->
	<style>
	:root {
		/* ═══════════════════════════════════════════
		   v2.2 — Sistema antiguo (PRESERVADO)
		   No tocar: templates v2.2 pueden usarlas
		   ═══════════════════════════════════════════ */
		/* Fondo */
		--astroio-bg-dark:   #0f1624;
		--astroio-bg-mid:    #1a2332;
		--astroio-bg-light:  #1e3a5f;

		/* Acento principal */
		--astroio-cyan:      #00ccff;
		--astroio-cyan-hi:   #00e0ff;

		/* Textos */
		--astroio-text:      #c8d6e5;
		--astroio-text-dim:  #a8b8c8;
		--astroio-text-mute: #7a8ba0;

		/* Estados */
		--astroio-success:   #66ff99;
		--astroio-danger:    #ff4488;
		--astroio-warning:   #ffaa33;
		--astroio-info:      #00e0ff;
		--astroio-purple:    #aa44ff;

		/* Botones */
		--astroio-btn-blue:  linear-gradient(180deg, #0066cc 0%, #0099ff 100%);
		--astroio-btn-green: linear-gradient(180deg, #228833 0%, #66ff99 100%);
		--astroio-btn-red:   linear-gradient(180deg, #cc2244 0%, #ff4488 100%);
		--astroio-btn-orange:linear-gradient(180deg, #aa6600 0%, #ffaa33 100%);
		--astroio-btn-purple:linear-gradient(180deg, #7700cc 0%, #aa44ff 100%);

		/* Sombras */
		--astroio-shadow:    0 4px 14px rgba(0,0,0,0.4);
		--astroio-shadow-lg: 0 8px 24px rgba(0,0,0,0.5);
		--astroio-glow-cyan: 0 0 14px rgba(0,224,255,0.35);
		--astroio-glow-green:0 0 14px rgba(102,255,153,0.5);
		--astroio-glow-red:  0 0 14px rgba(255,68,136,0.5);

		/* Bordes */
		--astroio-radius-sm: 6px;
		--astroio-radius-md: 8px;
		--astroio-radius-lg: 10px;
		--astroio-radius-xl: 12px;

		/* ═══════════════════════════════════════════
		   v3.0 — Sistema nuevo (AÑADIDO)
		   Usar en templates migrados a v3.0
		   ═══════════════════════════════════════════ */
		/* Fondos glassmorphism */
		--bg-dark:       rgba(11, 16, 30, 0.55);
		--bg-card:       rgba(15, 23, 42, 0.75);
		--bg-card-solid: rgba(15, 23, 42, 0.85);
		--bg-inner:      rgba(0, 0, 0, 0.35);

		/* Bordes */
		--border-color:  #1e293b;

		/* Textos */
		--text-main:     #cbd5e1;
		--text-muted:    #94a3b8;
		--text-title:    #ffffff;

		/* Acentos por módulo */
		--accent-blue:   #3b82f6;
		--accent-cyan:   #00e0ff;
		--accent-purple: #8b5cf6;
		--accent-gold:   #fbbf24;
		--accent-green:  #4aff88;
		--accent-red:    #ef4444;
	}

	/* ═══════════════════════════════════════════════
	   AstroIO v3.0 — Override de jQuery UI Dialog
	   Aplica a TODOS los popups del sistema:
	   - INFORMACIÓN / SYS_FORWARD
	   - Confirmaciones (sí/no)
	   - Alertas de error / éxito
	   - Cualquier .ui-dialog generado por JS
	   ═══════════════════════════════════════════════ */

	/* ─── Contenedor del diálogo ─── */
	.ui-dialog {
		background: var(--bg-card) !important;
		backdrop-filter: blur(8px) !important;
		-webkit-backdrop-filter: blur(8px) !important;
		border: 2px solid rgba(0, 224, 255, 0.4) !important;
		border-radius: 14px !important;
		box-shadow:
			0 8px 30px rgba(0, 0, 0, 0.6),
			0 0 40px rgba(0, 224, 255, 0.1) !important;
		padding: 0 !important;
		overflow: hidden !important;
		color: #cbd5e1 !important;
		font-family: 'Segoe UI', Roboto, sans-serif !important;
	}

	/* ─── Barra de título (INFORMACIÓN) ─── */
	.ui-dialog .ui-dialog-titlebar {
		background: linear-gradient(135deg, #0a5a8c, #00a8e0) !important;
		border: none !important;
		border-radius: 12px 12px 0 0 !important;
		padding: 10px 16px !important;
		color: #ffffff !important;
		font-weight: 700 !important;
		font-size: 13px !important;
		letter-spacing: 1px !important;
		text-transform: uppercase !important;
		text-shadow: 0 1px 3px rgba(0, 0, 0, 0.5), 0 0 10px rgba(0, 224, 255, 0.4) !important;
		position: relative !important;
	}

	.ui-dialog .ui-dialog-title {
		color: #ffffff !important;
		font-weight: 700 !important;
		font-size: 12px !important;
	}

	/* Botón de cerrar (X) */
	.ui-dialog .ui-dialog-titlebar-close {
		background: rgba(0, 0, 0, 0.3) !important;
		border: 1px solid rgba(255, 255, 255, 0.3) !important;
		border-radius: 4px !important;
		width: 20px !important;
		height: 20px !important;
		top: 50% !important;
		margin-top: -10px !important;
		right: 10px !important;
		opacity: 0.8 !important;
	}
	.ui-dialog .ui-dialog-titlebar-close:hover {
		background: rgba(239, 68, 68, 0.5) !important;
		border-color: #ef4444 !important;
		opacity: 1 !important;
	}

	/* ─── Contenido del diálogo ─── */
	.ui-dialog .ui-dialog-content {
		background: transparent !important;
		color: #cbd5e1 !important;
		padding: 18px 22px !important;
		font-size: 12.5px !important;
		line-height: 1.6 !important;
		border: none !important;
	}

	.ui-dialog .ui-dialog-content p {
		color: #cbd5e1 !important;
		margin: 0 0 10px !important;
		line-height: 1.6 !important;
	}

	.ui-dialog .ui-dialog-content a {
		color: #00e0ff !important;
		text-decoration: none !important;
	}
	.ui-dialog .ui-dialog-content a:hover {
		color: #ffffff !important;
		text-shadow: 0 0 10px rgba(0, 224, 255, 0.7) !important;
	}

	/* ─── Área de botones (SYS_FORWARD) ─── */
	.ui-dialog .ui-dialog-buttonpane {
		background: rgba(0, 0, 0, 0.3) !important;
		border-top: 1px solid rgba(0, 224, 255, 0.15) !important;
		padding: 12px 18px !important;
		margin: 0 !important;
		border-radius: 0 0 12px 12px !important;
	}

	.ui-dialog .ui-dialog-buttonpane button,
	.ui-dialog .ui-button,
	.ui-dialog .ui-dialog-buttonpane .ui-button {
		background: linear-gradient(135deg, #0066cc 0%, #00a8e0 100%) !important;
		color: #ffffff !important;
		border: 1px solid #00e0ff !important;
		border-radius: 8px !important;
		padding: 7px 20px !important;
		font-size: 11.5px !important;
		font-weight: 700 !important;
		font-family: inherit !important;
		letter-spacing: 0.5px !important;
		text-transform: uppercase !important;
		text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4) !important;
		cursor: pointer !important;
		transition: 0.25s ease !important;
		box-shadow: 0 4px 12px rgba(0, 224, 255, 0.25) !important;
		margin: 0 4px !important;
	}

	.ui-dialog .ui-dialog-buttonpane button:hover,
	.ui-dialog .ui-button:hover,
	.ui-dialog .ui-dialog-buttonpane .ui-button:hover {
		background: linear-gradient(135deg, #00a8e0 0%, #00e0ff 100%) !important;
		box-shadow: 0 0 22px rgba(0, 224, 255, 0.6), 0 4px 12px rgba(0, 224, 255, 0.3) !important;
		transform: translateY(-2px) !important;
	}

	.ui-dialog .ui-dialog-buttonpane button:active {
		transform: translateY(0) !important;
	}

	/* ─── Overlay (fondo oscuro detrás del popup) ─── */
	.ui-widget-overlay {
		background: rgba(0, 0, 0, 0.65) !important;
		backdrop-filter: blur(4px) !important;
		-webkit-backdrop-filter: blur(4px) !important;
	}

	/* ─── Responsive ─── */
	@media (max-width: 720px) {
		.ui-dialog {
			max-width: 95vw !important;
			margin: 0 auto !important;
		}
		.ui-dialog .ui-dialog-titlebar {
			font-size: 12px !important;
			padding: 8px 12px !important;
		}
		.ui-dialog .ui-dialog-content {
			padding: 12px 14px !important;
			font-size: 12px !important;
		}
		.ui-dialog .ui-dialog-buttonpane {
			padding: 10px 12px !important;
		}
		/* Reducir padding interno del popup al mínimo */
		.ui-dialog .ui-dialog-content {
			padding: 4px !important;
		}
		/* Quitar padding lateral del contenedor de la tabla */
		.ui-dialog .ui-dialog-content > * {
			margin: 0 !important;
		}
	}
	</style>

	<script type="text/javascript">
	var ServerTimezoneOffset = {$Offset};
	var serverTime 	= new Date({$date.0}, {$date.1 - 1}, {$date.2}, {$date.3}, {$date.4}, {$date.5});
	var startTime	= serverTime.getTime();
	var localTime 	= serverTime;
	var localTS 	= startTime;
	var Gamename	= document.title;
	var Ready		= "{$LNG.ready}";
	var Skin		= "{$dpath}";
	var Lang		= "{$lang}";
	var head_info	= "{$LNG.fcm_info}";
	var auth		= {$authlevel|default:'0'};
	var days 		= {$LNG.week_day|json|default:'[]'} 
	var months 		= {$LNG.months|json|default:'[]'} ;
	var tdformat	= "{$LNG.js_tdformat}";
	var queryString	= "{$queryString|escape:'javascript'}";
	var isPlayerCardActive	= "{$isPlayerCardActive|json}";

	setInterval(function() {
		serverTime.setSeconds(serverTime.getSeconds()+1);
	}, 1000);
	</script>
	<script type="text/javascript" src="./scripts/base/jquery.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.ui.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.cookie.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.fancybox.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.validationEngine.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/l18n/validationEngine/jquery.validationEngine-{$lang}.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/tooltip.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/game/base.js?v=20260924a"></script>
	{foreach item=scriptname from=$scripts}
	<script type="text/javascript" src="./scripts/game/{$scriptname}.js?v={$REV}"></script>
	{/foreach}
	{block name="script"}{/block}
	<script type="text/javascript">
	$(function() {
		{$execscript}
	});
	</script>
	<script type="text/javascript">
	document.addEventListener('DOMContentLoaded', function() {
		var toggleBtn  = document.getElementById('astroio-mobile-toggle');
		var toggleWrap = document.getElementById('astroio-menu-toggle-wrap');
		var leftmenu   = document.getElementById('leftmenu');
		var header     = document.getElementById('header');

		if (!toggleBtn || !leftmenu) return;

		function isMobile() {
			return window.matchMedia('(max-width: 768px)').matches;
		}

		function setMenu(open) {
			document.body.classList.toggle('astroio-menu-open', open);
			if (isMobile()) {
				leftmenu.style.setProperty('display', open ? 'block' : 'none', 'important');
			} else {
				leftmenu.style.removeProperty('display');
			}
			if (toggleWrap && header) {
				if (open && isMobile()) {
					// Mover el botón debajo del menú
					leftmenu.parentNode.insertBefore(toggleWrap, leftmenu.nextSibling);
				} else {
					// Devolver el botón DESPUÉS de las alertas (no entre header y alertas)
					var alertsRow = document.getElementById('astroio-mobile-alerts');
					if (alertsRow && alertsRow.parentNode) {
						alertsRow.parentNode.insertBefore(toggleWrap, alertsRow.nextSibling);
					} else {
						header.parentNode.insertBefore(toggleWrap, header.nextSibling);
					}
				}
			}
		}

		// Estado inicial: cerrado en móvil
		if (isMobile()) {
			leftmenu.style.setProperty('display', 'none', 'important');
		}

		toggleBtn.addEventListener('click', function(e) {
			e.preventDefault();
			setMenu(!document.body.classList.contains('astroio-menu-open'));
		});

		// Cerrar al pulsar un enlace del menú
		leftmenu.addEventListener('click', function(e) {
			var a = e.target.closest('a');
			if (a && !String(a.href).startsWith('javascript:')) {
				setMenu(false);
			}
		});

		// Reajustar al cambiar de tamaño
		window.addEventListener('resize', function() {
			if (!isMobile()) {
				leftmenu.style.removeProperty('display');
				document.body.classList.remove('astroio-menu-open');
			} else {
				leftmenu.style.setProperty('display',
					document.body.classList.contains('astroio-menu-open') ? 'block' : 'none',
					'important');
			}
		});
	});
	</script>
</head>

<body id="{$smarty.get.page|default:'overview'|escape}" class="{$bodyclass}">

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
    /* v7.30 — si el navegador vuelve con ATRÁS desde su caché (bfcache),
       la página restaurada no recibe 'load': ocultar la pantalla al
       instante para que no quede pegada encima de la pestaña en la
       que el jugador estaba */
    window.addEventListener('pageshow', function (e) {
        if (e.persisted) {
            clearInterval(window.__aloadTimer);
            ov.style.display = 'none';
            try { sessionStorage.removeItem(KEY); } catch (err) {}
        }
    });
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
        /* v7.30 — los formularios con data-noload (contenedores, talentos)
           NO muestran la pantalla de carga: la acción es instantánea */
        if (f.hasAttribute('data-noload')) return;
        var label = 'Cargando datos...';
        var act = (f.getAttribute('action') || '') + ' ' + (f.id || '') + ' ' + (f.name || '');
        if (/login|index\.php/i.test(act)) label = 'Iniciando sesi&oacute;n...';
        var st = { label: label, t: Date.now() };
        try { sessionStorage.setItem(KEY, JSON.stringify(st)); } catch (err) {}
        show(st.label);
    }, true);
})();
</script>

	<div id="tooltip" class="tip"></div>