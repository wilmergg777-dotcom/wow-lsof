<!DOCTYPE html>

<!--[if lt IE 7 ]> <html lang="{$lang}" class="no-js ie6"> <![endif]-->
<!--[if IE 7 ]>    <html lang="{$lang}" class="no-js ie7"> <![endif]-->
<!--[if IE 8 ]>    <html lang="{$lang}" class="no-js ie8"> <![endif]-->
<!--[if IE 9 ]>    <html lang="{$lang}" class="no-js ie9"> <![endif]-->
<!--[if (gt IE 9)|!(IE)]><!--> <html lang="{$lang}" class="no-js"> <!--<![endif]-->
<head>
	<title>{$title}</title>
	<meta name="generator" content="2Moons {$VERSION}">
	<!-- 
		This website is powered by 2Moons {$VERSION}
		2Moons is a free Space Browsergame initially created by Jan Kröpke and licensed under GNU/GPL.
		2Moons is copyright 2009-2013 of Jan Kröpke. Extensions are copyright of their respective owners.
		Information and contribution at http://2moons.cc/
	-->
	{if !empty($goto)}
	<meta http-equiv="refresh" content="{$gotoinsec};URL={$goto}">
	{/if}
	<meta http-equiv="content-type" content="text/html; charset=UTF-8">
	<meta name="viewport" content="width=device-width, initial-scale=1.0">

	<!-- ASTROIO v4.0 - responsive móvil (tema claro SB Admin 2) -->
<style>
@media screen and (max-width: 1024px) {
	html, body {
		background-color: #f8f9fc !important;
		background-image: none !important;
		min-height: 100vh !important;
		height: auto !important;
	}
	#content, .content, #page, .page, #wrapper, .wrapper, #container, .container {
		background: transparent !important;
		background-color: transparent !important;
	}
	#menu, .menu, #left, .left, #left_menu, .left_menu, .sidebar {
		height: fit-content !important;
		min-height: 0 !important;
		background: transparent !important;
		background-color: transparent !important;
		padding-bottom: 0 !important;
		margin-bottom: 0 !important;
	}
}
</style>
<!-- FIN FIX ASTROIO -->

	<!-- CSS individuales (optimización de CSS combinado eliminada) -->
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/boilerplate.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/main.css?v={$REV}">
	{if $smarty.const.MODE == 'ADMIN'}
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/admin/main.css?v={$REV}">
	{/if}
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/jquery.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/jquery.fancybox.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/base/validationEngine.jquery.css?v={$REV}">
	<link rel="stylesheet" type="text/css" href="./styles/theme/gow/ingame.css?v={$REV}">
	<!-- SB Admin 2 (estilo XG-Proyect 3.5.0): Nunito + Font Awesome -->
	<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@300;400;600;700;800;900&display=swap" rel="stylesheet">
	<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" rel="stylesheet">
	<link rel="shortcut icon" href="./favicon.ico" type="image/x-icon">

	<!-- ════════════════════════════════════════════════════════════════
     ASTROIO ADMIN v4.0 — Tema SB Admin 2 (estilo XG-Proyect 3.5.0)
     ================================================================
     · Fondo #f8f9fc, tarjetas blancas, sombra suave y bordes #e3e6f0
     · Botones/primario #4e73df (btn-primary de SB Admin 2)
     · Tipografía Nunito; títulos #5a5c69
     · Preserva 100% los IDs, clases y JS originales
     ════════════════════════════════════════════════════════════════ -->
<style>
/* ====== Variables SB Admin 2 ====== */
:root {
	--ast-bg:        #f8f9fc;
	--ast-card:      #ffffff;
	--ast-border:    #e3e6f0;
	--ast-heading:   #5a5c69;
	--ast-text:      #3d4350;
	--ast-muted:     #858796;
	--ast-primary:   #4e73df;
	--ast-primary-h: #2e59d9;
	--ast-danger:    #e74a3b;
	--ast-success:   #1cc88a;
	--ast-warning:   #f6c23e;
}

/* ====== Fondo general del admin (claro) ====== */
html, body {
	background-color: var(--ast-bg) !important;
	background-image: none !important;
	min-height: 100vh;
	color: var(--ast-text);
	font-family: 'Nunito', -apple-system, 'Segoe UI', Tahoma, Verdana, sans-serif;
}

/* ====== Wrapper principal del contenido (transparente sobre fondo claro) ====== */
body > div:not(#tooltip),
body > form,
body > table,
#content,
.content,
#page,
.page,
#wrapper,
.wrapper,
#container,
.container {
	background: transparent;
	backdrop-filter: none;
	-webkit-backdrop-filter: none;
}

/* ====== Tablas admin (tarjetas blancas SB) ====== */
table.table,
table.tablebg,
table.admin_table,
table.list,
table.tablesorter {
	background: var(--ast-card);
	backdrop-filter: none;
	-webkit-backdrop-filter: none;
	border: 1px solid var(--ast-border);
	border-radius: 0.35rem;
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
	overflow: hidden;
}

table.table tr th,
table.tablebg tr th,
table.admin_table tr th,
table.list tr th,
table.tablesorter thead tr th {
	background: var(--ast-bg) !important;
	backdrop-filter: none;
	-webkit-backdrop-filter: none;
	color: var(--ast-heading) !important;
	font-weight: 700;
	text-transform: uppercase;
	letter-spacing: 0.5px;
	border-bottom: 1px solid var(--ast-border);
	text-shadow: none;
}

table.table tr td,
table.tablebg tr td,
table.admin_table tr td,
table.list tr td {
	border-bottom: 1px solid var(--ast-border);
	color: var(--ast-text);
}

table.table tr:hover td,
table.tablebg tr:hover td,
table.admin_table tr:hover td,
table.list tr:hover td,
table.tablesorter tbody tr:hover td {
	background: var(--ast-bg) !important;
}

/* ====== Inputs, textarea y select admin (GLOBAL, estilo SB) ====== */
input[type="text"],
input[type="number"],
input[type="password"],
input[type="email"],
textarea,
select {
	background: #ffffff !important;
	border: 1px solid #d1d3e2 !important;
	border-radius: 0.35rem !important;
	color: #6e707e !important;
	padding: 6px 10px !important;
	font-family: inherit !important;
	outline: none !important;
	transition: 0.2s ease !important;
}

input[type="text"]:focus,
input[type="number"]:focus,
input[type="password"]:focus,
input[type="email"]:focus,
textarea:focus,
select:focus {
	border-color: #bac8f3 !important;
	box-shadow: 0 0 0 0.2rem rgba(78, 115, 223, 0.25) !important;
	background: #ffffff !important;
}

/* ====== Botones admin (GLOBAL, btn-primary SB) ====== */
/* .btn EXACTO de SB Admin 2 (Bootstrap 4): weight 400, 1rem,
   padding .375rem .75rem, line-height 1.5, radius .35rem */
input[type="submit"],
input[type="button"],
button {
	background: var(--ast-primary) !important;
	border: 1px solid var(--ast-primary) !important;
	border-radius: 0.35rem !important;
	color: #ffffff !important;
	padding: 0.375rem 0.75rem !important;
	font-weight: 400 !important;
	font-size: 0.875rem !important;
	line-height: 1.5 !important;
	text-transform: none !important;
	letter-spacing: 0 !important;
	cursor: pointer !important;
	transition: color .15s ease-in-out, background-color .15s ease-in-out, border-color .15s ease-in-out, box-shadow .15s ease-in-out !important;
	text-shadow: none;
}

input[type="submit"]:hover,
input[type="button"]:hover,
button:hover {
	background: #2e59d9 !important;
	border-color: #2653d4 !important;
	color: #ffffff !important;
	transform: none;
	box-shadow: none !important;
}

input[type="submit"]:focus,
input[type="button"]:focus,
button:focus {
	box-shadow: 0 0 0 0.2rem rgba(105, 136, 228, 0.5) !important;
}

input[type="submit"]:active,
input[type="button"]:active,
button:active { transform: none; }

/* ====== Enlaces admin ====== */
#content a,
.content a,
#page a,
.page a {
	color: var(--ast-primary);
	text-decoration: none;
	transition: 0.2s ease;
}

#content a:hover,
.content a:hover,
#page a:hover,
.page a:hover {
	color: var(--ast-primary-h);
	text-shadow: none;
}

/* ====== Títulos admin (SB heading) ====== */
h1, h2, h3 {
	color: var(--ast-heading);
	text-shadow: none;
	letter-spacing: 0.3px;
}

/* ====== Texto general admin (sin sombras) ====== */
body, p, span, div, td, th, label, b, strong, i, em {
	text-shadow: none;
}

/* ====== Cajas de info/error/éxito ====== */
.alert,
.message,
.info,
.error,
.success {
	background: var(--ast-card) !important;
	backdrop-filter: none;
	-webkit-backdrop-filter: none;
	border: 1px solid var(--ast-border);
	border-radius: 0.35rem;
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
	color: var(--ast-text);
}

/* ====== jQuery UI dialogs admin ====== */
.ui-dialog {
	background: var(--ast-card) !important;
	backdrop-filter: none;
	-webkit-backdrop-filter: none;
	border: 1px solid var(--ast-border) !important;
	border-radius: 0.35rem !important;
	box-shadow: 0 0.5rem 2rem rgba(58, 59, 69, 0.3) !important;
}
.ui-dialog .ui-dialog-titlebar {
	background: var(--ast-bg) !important;
	border: none !important;
	border-bottom: 1px solid var(--ast-border) !important;
	border-radius: 0.35rem 0.35rem 0 0 !important;
	color: var(--ast-heading) !important;
}
.ui-dialog .ui-dialog-content {
	color: var(--ast-text) !important;
	background: transparent !important;
}
.ui-dialog .ui-dialog-buttonpane {
	background: var(--ast-bg) !important;
	border-top: 1px solid var(--ast-border) !important;
}

/* ====== Tooltip ====== */
#tooltip.tip,
.tip {
	background: var(--ast-card) !important;
	backdrop-filter: none;
	-webkit-backdrop-filter: none;
	border: 1px solid var(--ast-border) !important;
	border-radius: 0.35rem !important;
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.25) !important;
	color: var(--ast-text) !important;
}

/* ====== Scrollbar admin (claro) ====== */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: #eef0f6; }
::-webkit-scrollbar-thumb { background: #c5cadb; border-radius: 6px; border: 2px solid #eef0f6; }
::-webkit-scrollbar-thumb:hover { background: #4e73df; }

/* ====== Preservar TinyMCE intacto ====== */
.mce-tinymce,
.mce-panel,
.mce-toolbar-grp,
.mce-edit-area {
	background: inherit !important;
}

/* ====== Preservar tablesorter ====== */
.tablesorter thead tr th { cursor: pointer; }
.tablesorter thead tr th:hover { background: #eef0f6 !important; }

/* ====== Responsive admin (v4.0) ======
   Tablas desplazables, inputs a 16px (evita el zoom de iOS),
   botones táctiles de 40px y diálogos que caben en pantalla. */
@media (max-width: 768px) {
	table.table, table.tablebg, table.admin_table, table.list {
		border-radius: 0.35rem;
	}
	#content, .content, #page, .page {
		width: 100% !important;
		padding: 6px !important;
		box-sizing: border-box !important;
	}
	table.table, table.tablebg, table.admin_table, table.list {
		display: block !important;
		width: 100% !important;
		overflow-x: auto !important;
		-webkit-overflow-scrolling: touch !important;
	}
	input[type="text"], input[type="password"], input[type="number"],
	input[type="email"], input[type="date"], input[type="time"], input[type="url"] {
		width: 100% !important;
		max-width: 100% !important;
		box-sizing: border-box !important;
		font-size: 16px !important;
		min-height: 38px !important;
	}
	select, textarea {
		max-width: 100% !important;
		font-size: 16px !important;
	}
	input[type="submit"], input[type="button"], button {
		padding: 9px 14px !important;
		font-size: 13px !important;
		min-height: 40px !important;
	}
	.ui-dialog { max-width: 94vw !important; }
	.astroadmtn_title { font-size: 15px !important; letter-spacing: 1px !important; }
}
</style>
<!-- FIN ASTROIO ADMIN v4.0 -->

	<script type="text/javascript">
	var ServerTimezoneOffset = {$Offset};
	var serverTime 	= new Date({$date.0}, {$date.1 - 1}, {$date.2}, {$date.3}, {$date.4}, {$date.5});
	var xsize 	= screen.width;
	var ysize 	= screen.height;
	var breite	= 720;
	var hoehe	= 300;
	var xpos	= (xsize-breite) / 2;
	var ypos	= (ysize-hoehe) / 2;
	var Ready		= "{$LNG.ready}";
	var Skin		= "{$dpath}";
	var Lang		= "{$lang}";
	var head_info	= "{$LNG.fcm_info}";
	var days 		= {$LNG.week_day|json|default:'[]'} 
	var months 		= {$LNG.months|json|default:'[]'} ;
	var tdformat	= "{$LNG.js_tdformat}";
	function openEdit(id, type) {
		var editlist = window.open("?page=qeditor&edit="+type+"&id="+id, "edit", "scrollbars=yes,statusbar=no,toolbar=no,location=no,directories=no,resizable=no,menubar=no,width=850,height=600,screenX="+((xsize-600)/2)+",screenY="+((ysize-850)/2)+",top="+((ysize-600)/2)+",left="+((xsize-850)/2));
		editlist.focus();
	}
	</script> 
	<script type="text/javascript" src="./scripts/base/jquery.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.ui.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.cookie.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.fancybox.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/jquery.validationEngine.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/l18n/validationEngine/jquery.validationEngine-{$lang}.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/base/tooltip.js?v={$REV}"></script>
	<script type="text/javascript" src="./scripts/game/base.js?v={$REV}"></script>
	{foreach item=scriptname from=$scripts}
	<script type="text/javascript" src="./scripts/game/{$scriptname}.js?v={$REV}"></script>
	{/foreach}
	<script type="text/javascript">
	$(function() {
		{$execscript}
	});
	</script>
	<link rel="stylesheet" type="text/css" href="./styles/resource/css/ingame/movil-override.css?v={$REV}">
</head>
<body id="{$smarty.get.page|default:'overview'|escape}" class="{$bodyclass}">
	<div id="tooltip" class="tip"></div>

	<!-- RADAR GLOBAL LA CUEVA PIRATA -->
	<script type="text/javascript">
	$(document).ready(function() {
		// Solo preguntar si NO estamos ya en la página de la partida
		if (window.location.href.indexOf('page=cuevaPartida') === -1) {
			setInterval(function() {
				$.post('game.php?page=cuevaAjax', { accion: 'check_estado_global' }, function(res) {
					if (res.status === 'jugando' && res.sala_id) {
						// Redirigir automáticamente al tablero
						window.location.href = 'game.php?page=cuevaPartida&sala=' + res.sala_id;
					}
				});
			}, 5000); // Consulta cada 5 segundos
		}
	});
	</script>
	<!-- FIN RADAR GLOBAL -->