<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{$adm_cp_title} &bull; {$game_name}</title>
<link rel="shortcut icon" href="./favicon.ico" type="image/x-icon">
<!-- SB Admin 2 (estilo XG-Proyect 3.5.0): Nunito + Font Awesome -->
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@300;400;600;700;800;900&display=swap" rel="stylesheet">
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" rel="stylesheet">
<script type="text/javascript">
if (top.location != self.location) top.location = self.location;
</script>
<style>
/* ══════════════════════════════════════════════════════════════════
   ASTROIO ADMIN SHELL v4.0 — Estilo SB Admin 2 (idéntico a XG-Proyect 3.5.0)
   ================================================================
   · Sidebar azul degradado (#4e73df → #224abe) — el degradado lo pinta
     la plantilla del menú dentro de su iframe.
   · Topbar blanca con sombra (navbar.bg-white.topbar.shadow de SB Admin 2).
   · Contenido sobre fondo #f8f9fc (body de SB Admin 2).
   · Fuente Nunito.
   COMPATIBILIDAD 100% PRESERVADA:
     - iframe name="Hauptframe"  → target de TODOS los enlaces del menú
     - iframe name="rightFrame"  → recargado por el selector de universos
     - iframe name="topFrame"    → recargado por ?reload=t (overall_footer)
     - astroioCloseMenu()        → llamada por ShowMenuPage al pulsar enlace
   NUEVO v4.0 (móvil):
     - Cajón lateral abrible con GESTOS DE DEDOS: desliza el dedo desde el
       borde izquierdo hacia la derecha para abrir, desliza a la izquierda
       para cerrar. El botón hamburguesa sigue funcionando.
     - Botón circular colapsar/expandir sidebar en escritorio (SB Admin 2).
   ══════════════════════════════════════════════════════════════════ */
:root {
	/* v4.3: 260px — el menú muestra icono + TEXTO (antes 104px, solo iconos) */
	--astroadms-menu-w:   260px;
	--astroadms-topnav-h: 64px;
	--astroadms-border:   #e3e6f0;
	--astroadms-bg:       #f8f9fc;
	--astroadms-primary:  #4e73df;
	--astroadms-primary-dark: #224abe;
}

html, body {
	margin: 0;
	padding: 0;
	height: 100%;
	width: 100%;
	overflow: hidden;
	background: var(--astroadms-bg);
	font-family: 'Nunito', -apple-system, 'Segoe UI', Tahoma, Verdana, sans-serif;
}

/* ====== Barra superior (topFrame) — blanca con sombra, como SB Admin 2 ====== */
#astroadms_topbar {
	position: fixed;
	top: 0;
	left: 0;
	right: 0;
	min-height: var(--astroadms-topnav-h);
	display: flex;
	align-items: stretch;
	background: #ffffff;
	border-bottom: 1px solid var(--astroadms-border);
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
	z-index: 50;
	box-sizing: border-box;
}

/* Botón hamburguesa (solo móvil) — como sidebarToggleTop de SB Admin 2 */
#astroadms_burger {
	display: none;
	width: 42px;
	height: 42px;
	border: none;
	background: #ffffff;
	color: #4e73df;
	font-size: 18px;
	cursor: pointer;
	border-radius: 50%;
	margin: 8px 0 8px 8px;
	flex: 0 0 42px;
	line-height: 1;
	align-self: center;
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
	transition: background 0.2s ease;
}
#astroadms_burger:hover  { background: #dddfeb; }
#astroadms_burger:active { background: #cdd0e2; }

#topFrame {
	flex: 1 1 auto;
	border: 0;
	width: 100%;
	height: 100%;
	background: transparent;
}

/* ====== Menú lateral (rightFrame) — sobre fondo del degradado SB ====== */
#rightFrame {
	position: fixed;
	top: var(--astroadms-topnav-h);
	left: 0;
	width: var(--astroadms-menu-w);
	height: calc(100% - var(--astroadms-topnav-h));
	border: 0;
	background: var(--astroadms-primary-dark);
	z-index: 40;
	transition: transform 0.25s ease, left 0.25s ease;
}

/* ====== Contenido (Hauptframe) ====== */
#mainFrame {
	position: fixed;
	top: var(--astroadms-topnav-h);
	left: var(--astroadms-menu-w);
	width: calc(100% - var(--astroadms-menu-w));
	height: calc(100% - var(--astroadms-topnav-h));
	border: 0;
	background: var(--astroadms-bg);
	z-index: 1;
}

/* ====== Colapsar sidebar en escritorio (botón circular del menú) ====== */
body.astroadms-collapsed #rightFrame { left: -260px; }
body.astroadms-collapsed #mainFrame  { left: 0; width: 100%; }

/* Overlay del drawer móvil */
#astroadms_overlay {
	display: none;
	position: fixed;
	inset: 0;
	background: rgba(0, 0, 0, 0.35);
	z-index: 90;
}

/* Pista sutil del gesto en móvil (borde izquierdo) */
#astroadms_edge {
	display: none;
	position: fixed;
	top: var(--astroadms-topnav-h);
	left: 0;
	width: 8px;
	height: calc(100% - var(--astroadms-topnav-h));
	background: linear-gradient(90deg, rgba(78, 115, 223, 0.25), transparent);
	z-index: 35;
}

/* ══════════════ MÓVIL (≤ 768px) ══════════════ */
@media screen and (max-width: 768px) {
	#astroadms_burger { display: block; }
	#astroadms_edge   { display: block; }

	/* La barra superior toma el alto REAL medido por JS */
	#astroadms_topbar { height: var(--astroadms-topnav-h, 118px); }

	/* Menú → cajón deslizante sobre el contenido */
	#rightFrame {
		top: 0;
		left: 0;
		width: min(82vw, 300px);
		height: 100vh;
		transform: translateX(-105%);
		transition: transform 0.28s ease;
		box-shadow: 0 0.5rem 2rem rgba(0, 0, 0, 0.4);
		z-index: 100;
	}
	body.astroadms-open #rightFrame { transform: translateX(0); }
	body.astroadms-collapsed #rightFrame { left: 0; transform: translateX(-105%); }
	body.astroadms-open.astroadms-collapsed #rightFrame { transform: translateX(0); }

	#astroadms_overlay[style], body.astroadms-open #astroadms_overlay { display: block; }

	/* Contenido ocupa TODO el ancho, debajo de la barra */
	#mainFrame {
		left: 0;
		top: var(--astroadms-topnav-h, 118px);
		width: 100%;
		height: calc(100% - var(--astroadms-topnav-h, 118px));
	}
}
</style>
</head>
<body>

	<div id="astroadms_topbar">
		<button id="astroadms_burger" type="button" aria-label="Abrir menú de administración"><i class="fas fa-bars"></i></button>
		<iframe src="admin.php?page=topnav" name="topFrame" id="topFrame" title="Barra de administración"
			scrolling="no" onload="astroioFitTopnav(this)"></iframe>
	</div>

	<iframe src="admin.php?page=menu" name="rightFrame" id="rightFrame" title="Menú de administración" onload="astroioSyncMenuMode()"></iframe>

	<div id="astroadms_overlay"></div>
	<div id="astroadms_edge"></div>

	<iframe src="admin.php?page=overview" name="Hauptframe" id="mainFrame" title="Panel"></iframe>

	<script type="text/javascript">
	/* ══════════════════════════════════════════════════════════════
	   ASTROIO ADMIN SHELL v4.0 — JS del layout (estilo SB Admin 2)
	   - astroioFitTopnav: ajusta el alto de la barra al contenido real.
	   - astroioMenuOpen / astroioCloseMenu: cajón móvil (las llama el menú).
	   - astroioToggleSidebar: colapsa/expande el sidebar en escritorio
	     (botón circular de la plantilla del menú, como SB Admin 2).
	   - NUEVO: gestos de dedos — desliza desde el borde izquierdo para
	     abrir el cajón; desliza a la izquierda para cerrarlo.
	   ══════════════════════════════════════════════════════════════ */
	function astroioFitTopnav(f) {
		try {
			/* Medir el contenedor real de la barra (.astroadmtn_wrap);
			   body.scrollHeight puede incluir elementos ocultos y dejar
			   un hueco grande bajo la barra. */
			var el = f.contentDocument.querySelector('.astroadmtn_wrap');
			var h = el ? el.offsetHeight : f.contentDocument.body.scrollHeight;
			if (h && h > 40) {
				f.style.height = h + 'px';
				document.documentElement.style.setProperty('--astroadms-topnav-h', h + 'px');
			}
		} catch (e) { /* silencioso */ }
	}

	function astroioMenuOpen()  { document.body.classList.add('astroadms-open'); }
	function astroioCloseMenu() { document.body.classList.remove('astroadms-open'); }
	function astroioToggleSidebar() { document.body.classList.toggle('astroadms-collapsed'); }

	/* Sincroniza el modo móvil del iframe del menú: las media queries
	   del iframe se evalúan con el ancho del PROPIO iframe (104px),
	   así que el modo móvil se marca por clase en su <body>. */
	function astroioSyncMenuMode() {
		try {
			var rf = document.getElementById('rightFrame');
			var body = rf && rf.contentDocument && rf.contentDocument.body;
			if (!body) return;
			if (window.innerWidth <= 768) body.classList.add('astroadms-mobile');
			else body.classList.remove('astroadms-mobile');
		} catch (e) { /* silencioso */ }
	}
	window.addEventListener('resize', astroioSyncMenuMode);

	(function () {
		var burger  = document.getElementById('astroadms_burger');
		var overlay = document.getElementById('astroadms_overlay');

		burger.addEventListener('click', function () {
			document.body.classList.toggle('astroadms-open');
		});
		overlay.addEventListener('click', astroioCloseMenu);

		/* ═══ GESTOS DE DEDOS (touch) para el cajón lateral ═══ */
		var startX = 0, startY = 0, tracking = false, edgeTouch = false;

		document.addEventListener('touchstart', function (e) {
			if (!e.touches || e.touches.length !== 1) return;
			startX = e.touches[0].clientX;
			startY = e.touches[0].clientY;
			edgeTouch = (startX <= 30);            /* empieza en el borde izquierdo */
			tracking  = true;
		}, { passive: true });

		document.addEventListener('touchmove', function (e) {
			if (!tracking || !e.touches || e.touches.length !== 1) return;
			var dx = e.touches[0].clientX - startX;
			var dy = e.touches[0].clientY - startY;
			/* si el gesto es claramente vertical, no lo tratamos como swipe */
			if (Math.abs(dy) > 70 && Math.abs(dx) < 40) { tracking = false; }
		}, { passive: true });

		document.addEventListener('touchend', function (e) {
			if (!tracking) return;
			tracking = false;
			var t = e.changedTouches && e.changedTouches[0];
			if (!t) return;
			var dx = t.clientX - startX;
			var open = document.body.classList.contains('astroadms-open');

			/* abrir: deslizar a la derecha desde el borde izquierdo */
			if (!open && edgeTouch && dx > 55) {
				astroioMenuOpen();
				return;
			}
			/* cerrar: deslizar a la izquierda con el cajón abierto */
			if (open && dx < -55) {
				astroioCloseMenu();
				return;
			}
			/* también se cierra deslizando a la derecha desde el borde si está abierto */
			if (open && edgeTouch && dx > 120) {
				astroioCloseMenu();
			}
		}, { passive: true });
	})();
	</script>

</body>
</html>
