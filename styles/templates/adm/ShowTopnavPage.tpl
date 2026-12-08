{include file="overall_header.tpl"}

{* ══════════════════════════════════════════════════════════════
   ASTROIO ADMIN TOPNAV v4.0 — Topbar blanca estilo SB Admin 2
   (idéntica a XG-Proyect 3.5.0: fondo blanco, sombra suave,
    botones azules #4e73df, texto gris #5a5c69, fuente Nunito)
   Se conservan TODOS los href/target/IDs y la lógica JS:
     - selector de universos y recarga de frames
     - botón REINICIAR UNIVERSO con doble confirmación
     - logout
   ══════════════════════════════════════════════════════════════ *}

<style>
:root {
	--topn-bg:        #ffffff;
	--topn-border:    #e3e6f0;
	--topn-text:      #5a5c69;
	--topn-primary:   #4e73df;
	--topn-primary-h: #2e59d9;
	--topn-danger:    #e74a3b;
	--topn-danger-h:  #d52a1a;
}

/* ====== Contenedor general de la barra ====== */
.astroadmtn_wrap {
	width: 100%;
	padding: 8px 14px 10px 14px;
	box-sizing: border-box;
	background: var(--topn-bg);
	border-bottom: 1px solid var(--topn-border);
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
	color: var(--topn-text);
	font-family: 'Nunito', -apple-system, 'Segoe UI', Tahoma, Verdana, sans-serif;
	text-align: center;
}

/* ====== Título principal ====== */
.astroadmtn_title {
	font-size: 20px;
	font-weight: 800;
	font-variant: small-caps;
	text-align: center;
	width: 100%;
	color: #4a4d56;
	letter-spacing: 1.5px;
	text-shadow: none;
	padding: 4px 0 8px 0;
	margin: 0;
}

/* Fila de controles (select + botones) — centrada */
.astroadmtn_row {
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 8px;
	flex-wrap: wrap;
	margin: 0 auto;
	max-width: 100%;
}

/* ====== Select de universo ====== */
#universe {
	background: #ffffff !important;
	border: 1px solid #d1d3e2 !important;
	border-radius: 0.35rem !important;
	color: #6e707e !important;
	padding: 6px 30px 6px 12px !important;
	font-weight: 600 !important;
	font-size: 12px !important;
	font-family: inherit !important;
	cursor: pointer !important;
	outline: none !important;
	transition: 0.2s ease !important;
	appearance: none;
	background-image:
		linear-gradient(45deg, transparent 50%, #6e707e 50%),
		linear-gradient(135deg, #6e707e 50%, transparent 50%) !important;
	background-position:
		calc(100% - 16px) center,
		calc(100% - 11px) center !important;
	background-size: 5px 5px, 5px 5px !important;
	background-repeat: no-repeat !important;
}
#universe:hover,
#universe:focus {
	border-color: #bac8f3 !important;
	box-shadow: 0 0 0 0.2rem rgba(78, 115, 223, 0.25) !important;
	transform: none;
}
#universe option {
	background: #ffffff;
	color: #6e707e;
	padding: 6px;
}

/* ====== Botones de navegación (.topn) — btn-primary EXACTO de SB Admin 2 ======
   Bootstrap 4 / SB Admin 2: .btn { font-weight:400; font-size:1rem;
   padding:.375rem .75rem; line-height:1.5; border-radius:.35rem }
   .btn-primary { #4e73df } hover { #2e59d9 / border #2653d4 }
   focus { ring 0 0 0 .2rem rgba(105,136,228,.5) } */
.topn {
	display: inline-block;
	background: var(--topn-primary) !important;
	border: 1px solid var(--topn-primary) !important;
	border-radius: 0.35rem !important;
	color: #ffffff !important;
	padding: 0.375rem 0.75rem !important;
	font-weight: 400 !important;
	font-size: 0.875rem !important;
	line-height: 1.5 !important;
	text-decoration: none !important;
	text-transform: none !important;
	letter-spacing: 0 !important;
	text-shadow: none;
	transition: color .15s ease-in-out, background-color .15s ease-in-out, border-color .15s ease-in-out, box-shadow .15s ease-in-out !important;
	white-space: nowrap;
}
.topn:hover {
	background: #2e59d9 !important;
	border-color: #2653d4 !important;
	color: #ffffff !important;
	transform: none;
	box-shadow: none !important;
}
.topn:focus {
	box-shadow: 0 0 0 0.2rem rgba(105, 136, 228, 0.5) !important;
	color: #ffffff !important;
}

/* ====== Botón de logout (.out) — btn-secondary EXACTO de SB Admin 2 ====== */
.out {
	display: inline-block;
	background: #858796 !important;
	border: 1px solid #858796 !important;
	border-radius: 0.35rem !important;
	color: #ffffff !important;
	padding: 0.375rem 0.75rem !important;
	font-weight: 400 !important;
	font-size: 0.875rem !important;
	line-height: 1.5 !important;
	text-decoration: none !important;
	text-transform: none !important;
	letter-spacing: 0 !important;
	text-shadow: none;
	transition: color .15s ease-in-out, background-color .15s ease-in-out, border-color .15s ease-in-out, box-shadow .15s ease-in-out !important;
	white-space: nowrap;
}
.out:hover {
	background: #717384 !important;
	border-color: #6b6d7d !important;
	color: #ffffff !important;
	transform: none;
	box-shadow: none !important;
}
.out:focus {
	box-shadow: 0 0 0 0.2rem rgba(151, 153, 166, 0.5) !important;
	color: #ffffff !important;
}

/* ====== Botón "REINICIAR UNIVERSO" rojo pulsante — btn-danger EXACTO ====== */
.reset-universe-btn {
	display: inline-block;
	background: #e74a3b !important;
	backdrop-filter: none;
	border: 1px solid #e74a3b !important;
	border-radius: 0.35rem !important;
	color: #ffffff !important;
	padding: 0.375rem 0.75rem !important;
	font-weight: 400 !important;
	font-size: 0.875rem !important;
	line-height: 1.5 !important;
	text-decoration: none !important;
	text-transform: none !important;
	letter-spacing: 0 !important;
	text-shadow: none;
	transition: color .15s ease-in-out, background-color .15s ease-in-out, border-color .15s ease-in-out, box-shadow .15s ease-in-out !important;
	white-space: nowrap;
	cursor: pointer;
	position: relative;
	animation: reset-pulse 2s infinite;
}

.reset-universe-btn:hover {
	background: #e02d1b !important;
	border-color: #d52a1a !important;
	color: #ffffff !important;
	transform: none;
	box-shadow: 0 0 0 0.2rem rgba(235, 101, 88, 0.5) !important;
}

.reset-universe-btn:active {
	transform: none;
}

/* Animación pulsante roja */
@keyframes reset-pulse {
	0%, 100% {
		box-shadow:
			0 0 8px rgba(231, 74, 59, 0.5),
			0 0 16px rgba(231, 74, 59, 0.25);
	}
	50% {
		box-shadow:
			0 0 16px rgba(231, 74, 59, 0.9),
			0 0 28px rgba(231, 74, 59, 0.5);
	}
}

/* ====== Responsive ======
   La barra vive en un iframe con alto automático (ShowIndexPage),
   así que puede envolver sin cortarse. Botones táctiles ≥38px. */
@media (max-width: 900px) {
	.astroadmtn_wrap { padding: 8px 10px 10px 10px; }
	.astroadmtn_title { font-size: 16px; letter-spacing: 1px; padding-bottom: 8px; }
	.astroadmtn_row { justify-content: center; gap: 6px; }
	.topn, .out, .reset-universe-btn {
		padding: 9px 12px !important;
		font-size: 13px !important;
		min-height: 38px !important;
		display: inline-flex !important;
		align-items: center !important;
		white-space: normal !important;
		text-align: center !important;
	}
	#universe {
		font-size: 13px !important;
		min-height: 38px !important;
	}
}
</style>

<div class="astroadmtn_wrap">

	<div class="astroadmtn_title">{$adm_cp_title}</div>

	<div class="astroadmtn_row">

		{if $authlevel == $smarty.const.AUTH_ADM}
		<select id="universe">
		{html_options options=$AvailableUnis selected=$UNI}
		</select>
		{/if}

		<a href="admin.php?page=overview" target="Hauptframe" class="topn"><i class="fas fa-tachometer-alt fa-fw"></i> {$adm_cp_index}</a>

		{if $authlevel == $smarty.const.AUTH_ADM}
		<a href="?page=universe&amp;sid={$sid}" target="Hauptframe" class="topn">{$mu_universe}</a>
		<a href="?page=rights&amp;mode=rights&amp;sid={$sid}" target="Hauptframe" class="topn">{$mu_moderation_page}</a>
		<a href="?page=rights&amp;mode=users&amp;sid={$sid}" target="Hauptframe" class="topn">{$ad_authlevel_title}</a>
		{/if}

		{if $id == 1}
		<a href="?page=reset&amp;sid={$sid}" target="Hauptframe" class="topn">{$re_reset_universe}</a>
		{/if}

		{* ═══════════════════════════════════════════════════════════
		   BOTÓN "REINICIAR UNIVERSO" rojo pulsante
		   Solo visible para admin nivel 3 (AUTH_ADM)
		   ═══════════════════════════════════════════════════════════ *}
		{if $authlevel == $smarty.const.AUTH_ADM}
		<a href="javascript:void(0);"
		   onclick="astroioResetUniverse();"
		   class="reset-universe-btn"
		   title="REINICIAR UNIVERSO — Borra TODOS los datos de juego. Esta acción NO se puede deshacer.">
			<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg> REINICIAR UNIVERSO
		</a>
		{/if}

		<a href="javascript:top.location.href='game.php';" target="_top" class="out"><i class="fas fa-sign-out-alt fa-fw"></i> {$adm_cp_logout}</a>

	</div>

</div>

<script>
/* ═══════════════════════════════════════════════════════════════
   ASTROIO ADMIN v3.2 — Doble confirmación para REINICIAR UNIVERSO
   (sin cambios funcionales)
   ═══════════════════════════════════════════════════════════════ */
function astroioResetUniverse() {

	// ─── Paso 1: Primera advertencia ───
	var paso1 = confirm(
		' ATENCIÓN \n\n' +
		'Vas a REINICIAR EL UNIVERSO.\n\n' +
		'Esto BORRARÁ TODOS los datos de juego:\n' +
		'  • Usuarios (excepto admins)\n' +
		'  • Planetas y lunas\n' +
		'  • Flotas en vuelo\n' +
		'  • Alianzas\n' +
		'  • Investigaciones y edificios\n' +
		'  • Mensajes y reportes\n' +
		'  • Puntuaciones y rankings\n\n' +
		' ESTA ACCIÓN NO SE PUEDE DESHACER \n\n' +
		'¿Quieres continuar?'
	);

	if (!paso1) {
		return false;
	}

	// ─── Paso 2: Escribir la palabra REINICIAR ───
	var paso2 = prompt(
		' CONFIRMACIÓN FINAL \n\n' +
		'Para confirmar que quieres BORRAR TODO, escribe la palabra:\n\n' +
		'        REINICIAR\n\n' +
		'(en mayúsculas, sin espacios)'
	);

	if (paso2 === null) {
		return false;
	}

	if (paso2.trim().toUpperCase() !== 'REINICIAR') {
		alert(' Palabra incorrecta. La acción ha sido CANCELADA.\n\nEscribiste: "' + paso2 + '"\nEsperado: "REINICIAR"');
		return false;
	}

	// ─── Paso 3: Última advertencia ───
	var paso3 = confirm(
		' ÚLTIMA OPORTUNIDAD \n\n' +
		'Has escrito "REINICIAR" correctamente.\n\n' +
		'Si pulsas ACEPTAR, el universo será BORRADO AHORA MISMO.\n\n' +
		'¿Estás 100% SEGURO?'
	);

	if (!paso3) {
		alert(' Acción cancelada. El universo está a salvo.');
		return false;
	}

	// ─── Ejecutar: redirigir al endpoint de reset ───
	var url = '?page=reset&sid={$sid}&confirm=1&t=' + Date.now();

	if (window.parent && window.parent.frames && window.parent.frames['Hauptframe']) {
		window.parent.frames['Hauptframe'].location.href = url;
	} else {
		window.location.href = url;
	}

	alert(' Ejecutando reinicio del universo...\n\nSe te redirigirá a la página de reset. Sigue las instrucciones de ahí para completarlo.');
}

$(function() {
	$('#universe').on('change', function(e) {
		parent.frames['Hauptframe'].location.href = parent.frames['Hauptframe'].location.href+'&uni='+$(this).val();
		parent.frames['rightFrame'].location.reload();
	});
});
</script>
{include file="overall_footer.tpl"}
