<!DOCTYPE html>
<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Menú de Administración</title>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@300;400;600;700;800;900&display=swap" rel="stylesheet">
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" rel="stylesheet">
</head>
<body id="menu">
<style>
/* ============================================================== */
/* === ASTROIO ADMIN MENU v4.1 — Sidebar SB Admin 2 EXACTO ====== */
/* ============================================================== */
/* Réplica fiel del sidebar de XG-Proyect 3.5.0 (SB Admin 2 en su
   variante colapsada de 6.5rem = 104px):
     · Marca centrada (icono 2rem, rotado -15°) a 4.375rem de alto.
     · Separadores rgba(255,255,255,.15) con margen 0 1rem 1rem.
     · Encabezados de sección centrados, .65rem, weight 800.
     · Enlaces: icono centrado, texto oculto, tooltip nativo (title).
     · Icono rgba(255,255,255,.3) → blanco al hover; texto .8 → #fff.
   Todos los href, target y allowedTo quedan intactos.
   ============================================================== */

:root {
	--sb-primary:      #4e73df;
	--sb-primary-dark: #224abe;
	--sb-link:         rgba(255, 255, 255, 0.8);
	--sb-link-hover:   #ffffff;
	--sb-heading:      rgba(255, 255, 255, 0.4);
	--sb-divider:      rgba(255, 255, 255, 0.15);
	--sb-icon:         rgba(255, 255, 255, 0.3);
}

/* ============ Fondo del body (frame del menú) ============ */
body#menu {
	background: var(--sb-primary-dark) !important;
	margin: 0 !important;
	padding: 0 !important;
	min-height: 100vh !important;
	color: var(--sb-link) !important;
	font-family: 'Nunito', -apple-system, 'Segoe UI', Tahoma, Verdana, sans-serif !important;
}

/* ============ Sidebar con degradado SB Admin 2 ============ */
#leftmenu {
	background-color: var(--sb-primary) !important;
	background-image: linear-gradient(180deg, var(--sb-primary) 10%, var(--sb-primary-dark) 100%) !important;
	background-size: cover !important;
	padding: 0 !important;
	margin: 0 !important;
	min-height: 100vh !important;
	width: 104px !important;
	border-right: none !important;
	box-shadow: 0 0.15rem 1.75rem 0 rgba(58, 59, 69, 0.15);
}

/* ============ Lista del menú ============ */
#leftmenu ul#menu {
	list-style: none !important;
	margin: 0 !important;
	padding: 0 0 10px 0 !important;
	background: transparent !important;
	display: block !important;
}

#leftmenu ul#menu li {
	margin: 0 !important;
	padding: 0 !important;
	background: transparent !important;
	border: none !important;
	list-style: none !important;
	background-image: none !important;
	display: block !important;
	width: 100% !important;
}

/* ============ Marca (sidebar-brand, 4.375rem) ============ */
#leftmenu ul#menu li[style*="menu-top"] {
	background-image: none !important;
	height: 4.375rem !important;
	min-height: 4.375rem !important;
	display: flex !important;
	align-items: center !important;
	justify-content: center !important;
	font-size: 1rem !important;
	font-weight: 800 !important;
	color: #ffffff !important;
	text-transform: uppercase !important;
	letter-spacing: .05rem !important;
}
#leftmenu ul#menu li[style*="menu-top"]::before {
	content: '\f135';   /* fa-rocket */
	font-family: 'Font Awesome 6 Free';
	font-weight: 900;
	font-size: 2rem;
	color: #ffffff;
	transform: rotate(-15deg);
	display: inline-block;
}

/* ============ Separadores (hr.sidebar-divider) ============ */
#leftmenu ul#menu li[style*="menu-foot"] {
	background-image: none !important;
	height: 0 !important;
	min-height: 0 !important;
	border-top: 1px solid var(--sb-divider) !important;
	margin: 1rem 1rem 1rem 1rem !important;
	display: block !important;
}

/* ============ Encabezados de sección (sidebar-heading) ============ */
#leftmenu ul#menu li > a[href="javascript:void(0);"] {
	display: block !important;
	background: transparent !important;
	border-radius: 0 !important;
	padding: 1.5rem 1rem .375rem 1rem !important;
	margin: 0 !important;
	border: none !important;
	text-align: center !important;
	font-weight: 800 !important;
	font-size: .65rem !important;
	text-transform: uppercase !important;
	letter-spacing: .05em !important;
	text-decoration: none !important;
	color: var(--sb-heading) !important;
	box-shadow: none !important;
	line-height: 1.4 !important;
	box-sizing: border-box !important;
	width: 104px !important;
	max-width: 104px !important;
	overflow: hidden !important;
}
#leftmenu ul#menu li > a[href="javascript:void(0);"] span {
	color: var(--sb-heading) !important;
	font-weight: 800 !important;
	font-size: .65rem !important;
	letter-spacing: .05em !important;
	text-transform: uppercase !important;
	text-shadow: none !important;
}

/* ============ Enlaces (nav-link colapsado: solo icono) ============ */
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]) {
	display: flex !important;
	flex-direction: column !important;
	align-items: center !important;
	justify-content: center !important;
	background: transparent !important;
	color: var(--sb-link) !important;
	border: none !important;
	border-radius: 0 !important;
	padding: .75rem 1rem !important;
	margin: 0 !important;
	font-size: 11px !important;
	font-weight: 600 !important;
	text-decoration: none !important;
	text-align: center !important;
	letter-spacing: .1px !important;
	transition: color 0.2s ease !important;
	line-height: 1.2 !important;
	word-wrap: break-word !important;
	overflow-wrap: break-word !important;
	word-break: break-word !important;
	box-sizing: border-box !important;
	width: 104px !important;
	max-width: 104px !important;
	height: auto !important;
	min-height: 0 !important;
	gap: 3px !important;
}
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]) i.sb_icon {
	color: var(--sb-icon) !important;
	font-size: 1rem !important;
	transition: color 0.2s ease !important;
}
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]) span.sb_text {
	display: none !important;
}

#leftmenu ul#menu li > a:not([href="javascript:void(0);"]):hover,
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]):focus {
	background: transparent !important;
	color: var(--sb-link-hover) !important;
	border-color: transparent !important;
	box-shadow: none !important;
	z-index: 10 !important;
	transform: none !important;
	text-shadow: none !important;
}
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]):hover i.sb_icon,
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]):focus i.sb_icon {
	color: var(--sb-link-hover) !important;
}

/* ============ Scrollbar ============ */
#leftmenu::-webkit-scrollbar { width: 6px; }
#leftmenu::-webkit-scrollbar-track { background: rgba(0, 0, 0, 0.15); }
#leftmenu::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.3); border-radius: 3px; }
#leftmenu::-webkit-scrollbar-thumb:hover { background: rgba(255, 255, 255, 0.5); }

/* ═══════════════════════════════════════════════════════════════
   ASTROIO MOBILE FIX v4.2 — el cajón móvil muestra icono + texto.
   IMPORTANTE: las media queries de este iframe se evalúan con el
   ancho del PROPIO iframe (104px), así que el modo móvil se activa
   por CLASE body.astroadms-mobile que sincroniza el shell padre.
   ═══════════════════════════════════════════════════════════════ */
body.astroadms-mobile #leftmenu { width: min(82vw, 300px) !important; }
body.astroadms-mobile #leftmenu ul#menu li > a[href="javascript:void(0);"] { width: 300px !important; max-width: 300px !important; }
body.astroadms-mobile #leftmenu ul#menu li > a:not([href="javascript:void(0);"]) {
	width: 300px !important;
	max-width: 300px !important;
	flex-direction: row !important;
	justify-content: flex-start !important;
	gap: 10px !important;
	font-size: 13px !important;
	padding: 12px 14px !important;
	min-height: 42px !important;
	line-height: 1.35 !important;
}
body.astroadms-mobile #leftmenu ul#menu li > a:not([href="javascript:void(0);"]) i.sb_icon { font-size: 15px !important; }
body.astroadms-mobile #leftmenu ul#menu li > a:not([href="javascript:void(0);"]) span.sb_text { display: inline !important; }
body.astroadms-mobile #leftmenu ul#menu { padding-bottom: 24px !important; }
body.astroadms-mobile #leftmenu ul#menu li[style*="menu-top"] { width: 300px !important; }

/* ═══════════════════════════════════════════════════════════════
   ASTROIO v4.3 — ESCRITORIO: icono + TEXTO siempre visibles.
   Antes el menú era una barra de 104px solo con iconos y tooltips;
   el propietario no podía identificar cada opción. Ahora el menú
   muestra cada entrada con su rótulo (como el cajón móvil).
   El shell padre usa --astroadms-menu-w: 260px para el iframe.
   ═══════════════════════════════════════════════════════════════ */
#leftmenu { width: 260px !important; }
#leftmenu ul#menu li[style*="menu-top"] { width: 260px !important; }
#leftmenu ul#menu li > a[href="javascript:void(0);"] {
	width: 260px !important;
	max-width: 260px !important;
	text-align: left !important;
	padding-left: 16px !important;
	font-size: .7rem !important;
}
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]) {
	width: 260px !important;
	max-width: 260px !important;
	flex-direction: row !important;
	align-items: center !important;
	justify-content: flex-start !important;
	gap: 12px !important;
	font-size: 12.5px !important;
	padding: 9px 16px !important;
	text-align: left !important;
}
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]) i.sb_icon { font-size: 1.05rem !important; flex: 0 0 auto !important; }
#leftmenu ul#menu li > a:not([href="javascript:void(0);"]) span.sb_text { display: inline !important; }
body.astroadms-mobile #leftmenu ul#menu li[style*="menu-foot"] { width: 268px !important; }
</style>

<div id="leftmenu">
	<ul id="menu">
		<li style="background-image: url('./styles/theme/gow/img/menu-top.webp');height:100px;"></li>
		<li><a href="javascript:void(0);"><span>{$LNG.mu_general}</span></a></li>
		{if allowedTo('ShowInformationPage')}<li><a href="?page=infos" target="Hauptframe" title="{$LNG.mu_game_info}"><i class="fa-solid fa-circle-info sb_icon"></i><span class="sb_text">{$LNG.mu_game_info}</span></a></li>{/if}
		{if allowedTo('ShowConfigBasicPage')}<li><a href="?page=config" target="Hauptframe" title="{$LNG.mu_settings}"><i class="fa-solid fa-cogs sb_icon"></i><span class="sb_text">{$LNG.mu_settings}</span></a></li>{/if}
		{if allowedTo('ShowConfigUniPage')}<li><a href="?page=configuni" target="Hauptframe" title="{$LNG.mu_unisettings}"><i class="fa-solid fa-earth-americas sb_icon"></i><span class="sb_text">{$LNG.mu_unisettings}</span></a></li>{/if}
		<li><a href="?page=weekendboost" target="Hauptframe" title="Boost Fin de Semana"><i class="fa-solid fa-bolt sb_icon"></i><span class="sb_text">Boost Fin de Semana</span></a></li>
		{* ASTROIO v2.4.15 — Panel de los Eventos de Asteroide *}
		<li><a href="?page=asteroideeventos" target="Hauptframe" title="Eventos de Asteroide"><i class="fa-solid fa-meteor sb_icon"></i><span class="sb_text">Eventos de Asteroide</span></a></li>
		{if allowedTo('ShowConfigModsPage')}<li><a href="?page=configmods" target="Hauptframe" title="{$LNG.mu_mods_settings}"><i class="fa-solid fa-puzzle-piece sb_icon"></i><span class="sb_text">{$LNG.mu_mods_settings}</span></a></li>{/if}
		{if allowedTo('ShowChatConfigPage')}<li><a href="?page=chat" target="Hauptframe" title="{$LNG.mu_chat}"><i class="fa-solid fa-comments sb_icon"></i><span class="sb_text">{$LNG.mu_chat}</span></a></li>{/if}
		{if allowedTo('ShowTeamspeakPage')}<li><a href="?page=teamspeak" target="Hauptframe" title="{$LNG.mu_ts_options}"><i class="fa-solid fa-headset sb_icon"></i><span class="sb_text">{$LNG.mu_ts_options}</span></a></li>{/if}
		{if allowedTo('ShowFacebookPage')}<li><a href="?page=facebook" target="Hauptframe" title="{$LNG.mu_fb_options}"><i class="fa-brands fa-facebook sb_icon"></i><span class="sb_text">{$LNG.mu_fb_options}</span></a></li>{/if}
		{if allowedTo('ShowModulePage')}<li><a href="?page=module" target="Hauptframe" title="{$LNG.mu_module}"><i class="fa-solid fa-toggle-on sb_icon"></i><span class="sb_text">{$LNG.mu_module}</span></a></li>{/if}
		{if allowedTo('ShowDisclamerPage')}<li><a href="?page=disclamer" target="Hauptframe" title="{$LNG.mu_disclaimer}"><i class="fa-solid fa-scale-balanced sb_icon"></i><span class="sb_text">{$LNG.mu_disclaimer}</span></a></li>{/if}
		{if allowedTo('ShowStatsPage')}<li><a href="?page=statsconf" target="Hauptframe" title="{$LNG.mu_stats_options}"><i class="fa-solid fa-chart-column sb_icon"></i><span class="sb_text">{$LNG.mu_stats_options}</span></a></li>{/if}
		{if allowedTo('ShowCronjobPage')}<li><a href="?page=cronjob" target="Hauptframe" title="{$LNG.mu_cronjob}"><i class="fa-solid fa-clock sb_icon"></i><span class="sb_text">{$LNG.mu_cronjob}</span></a></li>{/if}
		{if allowedTo('ShowDumpPage')}<li><a href="?page=dump" target="Hauptframe" title="{$LNG.mu_dump}"><i class="fa-solid fa-database sb_icon"></i><span class="sb_text">{$LNG.mu_dump}</span></a></li>{/if}
		<li><a href="javascript:void(0);"><span>{$LNG.mu_users_settings}</span></a></li>
		{if allowedTo('ShowCreatorPage')}<li><a href="?page=create" target="Hauptframe" title="{$LNG.new_creator_title}"><i class="fa-solid fa-user-plus sb_icon"></i><span class="sb_text">{$LNG.new_creator_title}</span></a></li>{/if}
		{if allowedTo('ShowAccountEditorPage')}<li><a href="?page=accounteditor" target="Hauptframe" title="{$LNG.mu_add_delete_resources}"><i class="fa-solid fa-pen-to-square sb_icon"></i><span class="sb_text">{$LNG.mu_add_delete_resources}</span></a></li>{/if}
		{if allowedTo('ShowBanPage')}<li><a href="?page=bans" target="Hauptframe" title="{$LNG.mu_ban_options}"><i class="fa-solid fa-ban sb_icon"></i><span class="sb_text">{$LNG.mu_ban_options}</span></a></li>{/if}
		{if allowedTo('ShowGiveawayPage')}<li><a href="?page=giveaway" target="Hauptframe" title="{$LNG.mu_giveaway}"><i class="fa-solid fa-gift sb_icon"></i><span class="sb_text">{$LNG.mu_giveaway}</span></a></li>{/if}
		{if allowedTo('ShowBoostersAdminPage')}<li><a href="?page=boosters" target="Hauptframe" title="Potenciadores"><i class="fa-solid fa-gauge-high sb_icon"></i><span class="sb_text">Potenciadores</span></a></li>{/if}
		{if allowedTo('ShowEventsAdminPage')}<li><a href="?page=events" target="Hauptframe" title="Eventos"><i class="fa-solid fa-star sb_icon"></i><span class="sb_text">Eventos</span></a></li>{/if}
		{if allowedTo('ShowMarketAdminPage')}<li><a href="?page=market" target="Hauptframe" title="Mercado"><i class="fa-solid fa-cart-shopping sb_icon"></i><span class="sb_text">Mercado</span></a></li>{/if}
		{if allowedTo('ShowGamesAdminPage')}<li><a href="?page=gamesadmin" target="Hauptframe" title="Sorteos y Rifas"><i class="fa-solid fa-dice sb_icon"></i><span class="sb_text">Sorteos y Rifas</span></a></li>{/if}
		{if allowedTo('ShowSupportPage')}<li><a href="?page=support" target="Hauptframe" title="Centro de Soporte{if $soportePendientes != 0} ({$soportePendientes}){/if}"><i class="fa-solid fa-life-ring sb_icon"></i><span class="sb_text">Centro de Soporte{if $soportePendientes != 0} ({$soportePendientes}){/if}</span></a></li>{/if}
		<li><a href="?page=improvementsadmin" target="Hauptframe" title="Temporadas de Mejoras"><i class="fa-solid fa-trophy sb_icon"></i><span class="sb_text">Temporadas de Mejoras</span></a></li>
		<li><a href="?page=pveadmin" target="Hauptframe" title="Sistema PvE"><i class="fa-solid fa-skull sb_icon"></i><span class="sb_text">Sistema PvE</span></a></li>
		{* ASTROIO v2.4.18 — acceso a los Eventos de Asteroide desde la zona PvE *}
		<li><a href="?page=asteroideeventos" target="Hauptframe" title="Eventos de Asteroide (PVE)"><i class="fa-solid fa-meteor sb_icon"></i><span class="sb_text">Eventos de Asteroide (PVE)</span></a></li>
		<li><a href="?page=pvpadmin" target="Hauptframe" title="Sistema PvP"><i class="fa-solid fa-crosshairs sb_icon"></i><span class="sb_text">Sistema PvP</span></a></li>
		<li><a href="?page=shopadmin" target="Hauptframe" title="Tienda NTX-20"><i class="fa-solid fa-store sb_icon"></i><span class="sb_text">Tienda NTX-20</span></a></li>
		<li><a href="?page=ntx20admin" target="Hauptframe" title="Auditoría NTX-20"><i class="fa-solid fa-clipboard-check sb_icon"></i><span class="sb_text">Auditoría NTX-20</span></a></li>
		<li><a href="?page=tourneyadmin" target="Hauptframe" title="Mini Torneos"><i class="fa-solid fa-medal sb_icon"></i><span class="sb_text">Mini Torneos</span></a></li>
		<li><a href="?page=climas" target="Hauptframe" title="Sistema de Clima"><i class="fa-solid fa-cloud-sun sb_icon"></i><span class="sb_text">Sistema de Clima</span></a></li>
		<li><a href="?page=referral_rewards" target="Hauptframe" title="Recompensas de Referidos"><i class="fa-solid fa-hand-holding-heart sb_icon"></i><span class="sb_text">Recompensas de Referidos</span></a></li>
		<li><a href="?page=cloneuniverse" target="Hauptframe" title="Clonar Universo"><i class="fa-solid fa-clone sb_icon"></i><span class="sb_text">Clonar Universo</span></a></li>
		<li><a href="?page=warconfig" target="Hauptframe" title="Sistema WAR"><i class="fa-solid fa-shield-halved sb_icon"></i><span class="sb_text">Sistema WAR</span></a></li>
		<li><a href="javascript:void(0);"><span>{$LNG.mu_observation}</span></a></li>
		{if allowedTo('ShowSearchPage')}<li><a href="?page=search&amp;search=online&amp;minimize=on" target="Hauptframe" title="{$LNG.mu_connected}"><i class="fa-solid fa-signal sb_icon"></i><span class="sb_text">{$LNG.mu_connected}</span></a></li>{/if}
		{if allowedTo('ShowActivePage')}<li><a href="?page=active" target="Hauptframe" title="{$LNG.mu_vaild_users}"><i class="fa-solid fa-user-check sb_icon"></i><span class="sb_text">{$LNG.mu_vaild_users}</span></a></li>{/if}
		{if allowedTo('ShowSearchPage')}<li><a href="?page=search&amp;search=p_connect&amp;minimize=on" target="Hauptframe" title="{$LNG.mu_active_planets}"><i class="fa-solid fa-globe sb_icon"></i><span class="sb_text">{$LNG.mu_active_planets}</span></a></li>{/if}
		{if allowedTo('ShowFlyingFleetPage')}<li><a href="?page=fleets" target="Hauptframe" title="{$LNG.mu_flying_fleets}"><i class="fa-solid fa-paper-plane sb_icon"></i><span class="sb_text">{$LNG.mu_flying_fleets}</span></a></li>{/if}
		{if allowedTo('ShowNewsPage')}<li><a href="?page=news" target="Hauptframe" title="{$LNG.mu_news}"><i class="fa-solid fa-newspaper sb_icon"></i><span class="sb_text">{$LNG.mu_news}</span></a></li>{/if}
		{if allowedTo('ShowSearchPage')}<li><a href="?page=search&amp;search=users&amp;minimize=on" target="Hauptframe" title="{$LNG.mu_user_list}"><i class="fa-solid fa-users sb_icon"></i><span class="sb_text">{$LNG.mu_user_list}</span></a></li>{/if}
		{if allowedTo('ShowSearchPage')}<li><a href="?page=search&amp;search=planet&amp;minimize=on" target="Hauptframe" title="{$LNG.mu_planet_list}"><i class="fa-solid fa-circle-nodes sb_icon"></i><span class="sb_text">{$LNG.mu_planet_list}</span></a></li>{/if}
		{if allowedTo('ShowSearchPage')}<li><a href="?page=search&amp;search=moon&amp;minimize=on" target="Hauptframe" title="{$LNG.mu_moon_list}"><i class="fa-solid fa-moon sb_icon"></i><span class="sb_text">{$LNG.mu_moon_list}</span></a></li>{/if}
		{if allowedTo('ShowMessageListPage')}<li><a href="?page=messagelist" target="Hauptframe" title="{$LNG.mu_mess_list}"><i class="fa-solid fa-envelope sb_icon"></i><span class="sb_text">{$LNG.mu_mess_list}</span></a></li>{/if}
		{if allowedTo('ShowAccountDataPage')}<li><a href="?page=accountdata" target="Hauptframe" title="{$LNG.mu_info_account_page}"><i class="fa-solid fa-id-card sb_icon"></i><span class="sb_text">{$LNG.mu_info_account_page}</span></a></li>{/if}
		{if allowedTo('ShowSearchPage')}<li><a href="?page=search" target="Hauptframe" title="{$LNG.mu_search_page}"><i class="fa-solid fa-magnifying-glass sb_icon"></i><span class="sb_text">{$LNG.mu_search_page}</span></a></li>{/if}
		{if allowedTo('ShowMultiIPPage')}<li><a href="?page=multiips" target="Hauptframe" title="{$LNG.mu_multiip_page}"><i class="fa-solid fa-network-wired sb_icon"></i><span class="sb_text">{$LNG.mu_multiip_page}</span></a></li>{/if}
		<li><a href="javascript:void(0);"><span>{$LNG.mu_tools}</span></a></li>
		{if allowedTo('ShowLogPage')}<li><a href="?page=log" target="Hauptframe" title="{$LNG.mu_logs}"><i class="fa-solid fa-file-lines sb_icon"></i><span class="sb_text">{$LNG.mu_logs}</span></a></li>{/if}
		{if allowedTo('ShowSendMessagesPage')}<li><a href="?page=globalmessage" target="Hauptframe" title="{$LNG.mu_global_message}"><i class="fa-solid fa-bullhorn sb_icon"></i><span class="sb_text">{$LNG.mu_global_message}</span></a></li>{/if}
		{if allowedTo('ShowPassEncripterPage')}<li><a href="?page=password" target="Hauptframe" title="{$LNG.mu_md5_encripter}"><i class="fa-solid fa-lock sb_icon"></i><span class="sb_text">{$LNG.mu_md5_encripter}</span></a></li>{/if}
		{if allowedTo('ShowStatUpdatePage')}<li><a href="?page=statsupdate" target="Hauptframe" onClick=" return confirm('{$LNG.mu_mpu_confirmation}');" title="{$LNG.mu_manual_points_update}"><i class="fa-solid fa-arrows-rotate sb_icon"></i><span class="sb_text">{$LNG.mu_manual_points_update}</span></a></li>{/if}
		{if allowedTo('ShowClearCachePage')}<li><a href="?page=clearcache" target="Hauptframe" title="{$LNG.mu_clear_cache}"><i class="fa-solid fa-broom sb_icon"></i><span class="sb_text">{$LNG.mu_clear_cache}</span></a></li>{/if}
		<li style="background-image: url('./styles/theme/gow/img/menu-foot.webp');height:30px;"></li>
	</ul>
</div>

<script type="text/javascript">
/* ═══════════════════════════════════════════════════════════════
   ASTROIO ADMIN SHELL v4.1 — Cierre automático del cajón móvil
   Al pulsar un enlace real (no categoría), avisamos al shell padre
   para que cierre el cajón y se vea el contenido cargado.
   No modifica ningún href, target ni allowedTo.
   ═══════════════════════════════════════════════════════════════ */
document.addEventListener('click', function (e) {
	var a = e.target.closest ? e.target.closest('a') : null;
	if (a && a.getAttribute('href') && a.getAttribute('href') !== 'javascript:void(0);') {
		if (window.parent && typeof window.parent.astroioCloseMenu === 'function') {
			window.parent.astroioCloseMenu();
		}
	}
});
</script>
</body>
</html>
