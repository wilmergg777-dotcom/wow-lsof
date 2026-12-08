{block name="title" prepend}{$LNG.lm_records}{/block}
{block name="content"}

{* ============================================================
   ASTROIO RECORDS v3.0 — Estilo Xnova (glassmorphism)
   Prefijo CSS: .astrerc_   (aislado, no rompe otros módulos)
   Acento del módulo: Dorado (#ffaa33)
   FIX v3.0:
     - Patrón fleetDealer aplicado (panel glassmorphism, radius 12px)
     - Bloque headers con gradiente cyan + glassmorphism
     - Tabla con borde cyan sutil + hover
     - Wrapper padding 15px
     - CRÍTICO: 4 bloques (tech.0/100/200/400) intactos
     - CRÍTICO: {if !empty($elementRow)} + {foreach $elementRow} + {$user.userID} intactos
     - CRÍTICO: onclick Dialog.Playercard + {$elementRow[0].level|number} intactos
   ============================================================ *}

<style>
/* ====== Variables globales ====== */
:root {
    --bg-dark:       rgba(11, 16, 30, 0.55);
    --bg-card:       rgba(15, 23, 42, 0.75);
    --bg-card-solid: rgba(15, 23, 42, 0.85);
    --bg-inner:      rgba(0, 0, 0, 0.35);
    --border-color:  #1e293b;
    --text-main:     #cbd5e1;
    --text-muted:    #94a3b8;
    --text-title:    #ffffff;
    --accent-blue:   #3b82f6;
    --accent-cyan:   #00e0ff;
    --accent-purple: #8b5cf6;
    --accent-gold:   #fbbf24;
    --accent-green:  #4aff88;
    --accent-red:    #ef4444;
}

/* ====== Wrapper ====== */
.astrerc_wrap {
    width: 100%;
    padding: 15px;
    box-sizing: border-box;
}

/* ====== Panel principal (glassmorphism) ====== */
.astrerc_panel {
    background: var(--bg-card);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5);
    padding: 15px;
    color: var(--text-main);
    max-width: 900px;
    margin: 0 auto;
}

/* ====== Título de sección (acento dorado) ====== */
.astrerc_section_title {
    color: #ffaa33;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    border-bottom: 1px solid rgba(255, 170, 51, 0.25);
    padding-bottom: 4px;
    margin-bottom: 10px;
    display: block;
    text-shadow: 0 0 8px rgba(255, 170, 51, 0.3);
}

/* ====== Tabla ====== */
.astrerc_table_wrap {
    overflow-x: auto;
    border-radius: 10px;
    border: 1px solid rgba(0, 204, 255, 0.15);
    background: rgba(0, 0, 0, 0.3);
    transition: 0.2s ease;
}
.astrerc_table_wrap:hover {
    border-color: rgba(0, 204, 255, 0.3);
}
.astrerc_table {
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    font-size: 10.5px;
}

/* Cabecera de cada bloque (tech.0, tech.100, etc.) */
.astrerc_table tr.astrerc_block_header {
    background: linear-gradient(135deg, rgba(0, 68, 136, 0.85), rgba(0, 119, 204, 0.85));
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
}
.astrerc_table tr.astrerc_block_header th {
    padding: 6px 8px;
    font-weight: 700;
    font-size: 10px;
    letter-spacing: 0.3px;
    text-align: left;
    color: #ffffff;
    border-bottom: 1px solid var(--accent-cyan);
    border-top: 1px solid rgba(0, 204, 255, 0.2);
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.4);
    white-space: nowrap;
}
.astrerc_table tr.astrerc_block_header th:last-child {
    text-align: center;
}

/* Filas de datos */
.astrerc_table tbody tr {
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(0, 204, 255, 0.06);
    transition: 0.15s ease;
}
.astrerc_table tbody tr:hover {
    background: rgba(0, 204, 255, 0.07);
}
.astrerc_table tbody td {
    padding: 5px 8px;
    color: var(--text-main);
    vertical-align: top;
    line-height: 1.3;
    word-break: break-word;
}
.astrerc_table tbody td:first-child {
    color: var(--text-muted);
    font-weight: 600;
    width: 30%;
}
.astrerc_table tbody td:last-child {
    text-align: center;
    color: #66ff99;
    font-family: 'Courier New', monospace;
    font-weight: 700;
    width: 15%;
}

/* Anchos por columna */
.astrerc_table th:nth-child(1), .astrerc_table td:nth-child(1) { width: 30%; }
.astrerc_table th:nth-child(2), .astrerc_table td:nth-child(2) { width: 55%; }
.astrerc_table th:nth-child(3), .astrerc_table td:nth-child(3) { width: 15%; }

/* Enlaces de jugadores */
.astrerc_table a {
    color: #00e0ff;
    text-decoration: none;
    font-weight: 600;
    transition: 0.15s ease;
    display: inline-block;
    padding: 0 2px;
}
.astrerc_table a:hover {
    color: #ffffff;
    text-shadow: 0 0 6px rgba(0, 224, 255, 0.9);
}

/* ====== Responsive ====== */
@media (max-width: 720px) {
    .astrerc_wrap { padding: 10px; }
    .astrerc_panel { padding: 12px; max-width: 100%; }
    .astrerc_table { font-size: 10px; }
    .astrerc_table tbody td { padding: 4px 5px; }
    .astrerc_table tr.astrerc_block_header th { padding: 5px 5px; font-size: 9.5px; }
}
</style>

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ Ranking 3D: cabezal y navegación compartida (Puntuación · Salón de la Fama · Récords · Top de Batalla) ═══ */
.ws-shophead{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	padding:12px 16px; background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
	border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45); margin-bottom:12px}
.ws-shophead .brand{font-weight:900; font-size:clamp(14px,3.4vw,17px); display:flex; align-items:center; gap:8px; color:#eaf2ff; flex-wrap:wrap}
.ws-shophead .brand .dot{width:10px; height:10px; border-radius:50%; background:#ff7a18; box-shadow:0 0 10px #ff7a18}
.ws-shophead .brand .brand-sub{font-style:normal; font-weight:600; font-size:clamp(10px,2.2vw,11.5px); color:#8fa3c8}
.ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.commnav{margin:0 0 12px; padding:12px 16px; border:1px solid rgba(143,163,200,.2); border-radius:14px;
	background:#0d1124; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px)}
.ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
	border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
.ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.commnav .ws-cat{display:inline-flex; align-items:center; gap:6px; text-decoration:none}

/* ═══ Adaptación WAR 3D de Récords (estilo Cartas de Héroe) ═══ */
.astrerc_wrap{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.astrerc_panel{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:14px}
.astrerc_block_header{color:#eaf2ff}
.astrerc_section_title{color:#ffd166}
.astrerc_table_wrap{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3); border-radius:12px}
.astrerc_table{border-collapse:separate; border-spacing:0 4px; width:100%}
.astrerc_table th{color:#ffd166; font-weight:800; letter-spacing:.5px; border-bottom:1px solid rgba(143,163,200,.35)}
.astrerc_table td{background:rgba(18,23,51,.85); border-top:1px solid rgba(143,163,200,.16); border-bottom:1px solid rgba(143,163,200,.16)}
.astrerc_table td:first-child{border-left:1px solid rgba(143,163,200,.16); border-radius:10px 0 0 10px}
.astrerc_table td:last-child{border-right:1px solid rgba(143,163,200,.16); border-radius:0 10px 10px 0}
.astrerc_table tr:hover td{background:rgba(0,240,255,.06)}
@media (max-width:520px){ .commnav{padding:8px 9px} .astrerc_wrap{padding:11px} }
</style>
{/literal}

<div class="astrerc_wrap">

    {* ===== CABEZAL (v2.7 — mini tienda web 3D, mismo estilo que la Tienda NTX-20) ===== *}
    <div class="ws-shophead">
        <span class="brand"><span class="dot"></span> Récords <em class="brand-sub">Las marcas históricas del universo</em></span>
        <span class="wallet"></span>
    </div>

    {* ===== NAVEGACIÓN COMPARTIDA (Puntuación · Salón de la Fama · Récords · Top de Batalla) ===== *}
    <div class="ws-cats commnav">
        {if isModuleAvailable($smarty.const.MODULE_STATISTICS)}<a href="game.php?page=statistics" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/></svg> Puntuación</a>{/if}
        {if isModuleAvailable($smarty.const.MODULE_BATTLEHALL)}<a href="game.php?page=battleHall" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Salón de la Fama</a>{/if}
        <a href="game.php?page=records" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg> Récords</a>
        {if isModuleAvailable($smarty.const.MODULE_BATTLEHALL)}<a href="game.php?page=battleHall&amp;order=units&amp;sort=DESC" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 17.5 3 6V3h3l11.5 11.5"/><path d="M13 19l6-6"/><path d="M16 16l4 4"/><path d="M19 21l2-2"/></svg> Top de Batalla</a>{/if}
    </div>

	<div class="astrerc_panel">

		<span class="astrerc_section_title"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 21h8"/><path d="M12 17v4"/><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3a1 1 0 0 1 1 1c0 2.5-2 4.5-4.5 4.5"/><path d="M7 5H4a1 1 0 0 0-1 1c0 2.5 2 4.5 4.5 4.5"/></svg> {$LNG.rec_last_update_on}: {$update}</span>

		<div class="astrerc_table_wrap">
		<table class="astrerc_table">
			<tbody>

				{* ============ BLOQUE 1: EDIFICIOS (tech.0) ============ *}
				<tr class="astrerc_block_header">
					<th>{$LNG.tech.0}</th>
					<th>{$LNG.rec_players}</th>
					<th>{$LNG.rec_level}</th>
				</tr>
				{foreach $buildList as $elementID => $elementRow}
				<tr>
					<td>{$LNG.tech.{$elementID}}</td>
					{if !empty($elementRow)}
					<td>{foreach $elementRow as $user}<a href='#' onclick='return Dialog.Playercard({$user.userID});'>{$user.username}</a>{if !$user@last}<br>{/if}{/foreach}</td>
					<td>{$elementRow[0].level|number}</td>
					{else}
					<td>-</td>
					<td>-</td>
					{/if}
				</tr>
				{/foreach}

				{* ============ BLOQUE 2: INVESTIGACIONES (tech.100) ============ *}
				<tr class="astrerc_block_header">
					<th>{$LNG.tech.100}</th>
					<th>{$LNG.rec_players}</th>
					<th>{$LNG.rec_level}</th>
				</tr>
				{foreach $researchList as $elementID => $elementRow}
				<tr>
					<td>{$LNG.tech.{$elementID}}</td>
					{if !empty($elementRow)}
					<td>{foreach $elementRow as $user}<a href='#' onclick='return Dialog.Playercard({$user.userID});'>{$user.username}</a>{if !$user@last}<br>{/if}{/foreach}</td>
					<td>{$elementRow[0].level|number}</td>
					{else}
					<td>-</td>
					<td>-</td>
					{/if}
				</tr>
				{/foreach}

				{* ============ BLOQUE 3: NAVES (tech.200) ============ *}
				<tr class="astrerc_block_header">
					<th>{$LNG.tech.200}</th>
					<th>{$LNG.rec_players}</th>
					<th>{$LNG.rec_count}</th>
				</tr>
				{foreach $fleetList as $elementID => $elementRow}
				<tr>
					<td>{$LNG.tech.{$elementID}}</td>
					{if !empty($elementRow)}
					<td>{foreach $elementRow as $user}<a href='#' onclick='return Dialog.Playercard({$user.userID});'>{$user.username}</a>{if !$user@last}<br>{/if}{/foreach}</td>
					<td>{$elementRow[0].level|number}</td>
					{else}
					<td>-</td>
					<td>-</td>
					{/if}
				</tr>
				{/foreach}

				{* ============ BLOQUE 4: DEFENSAS (tech.400) ============ *}
				<tr class="astrerc_block_header">
					<th>{$LNG.tech.400}</th>
					<th>{$LNG.rec_players}</th>
					<th>{$LNG.rec_count}</th>
				</tr>
				{foreach $defenseList as $elementID => $elementRow}
				<tr>
					<td>{$LNG.tech.{$elementID}}</td>
					{if !empty($elementRow)}
					<td>{foreach $elementRow as $user}<a href='#' onclick='return Dialog.Playercard({$user.userID});'>{$user.username}</a>{if !$user@last}<br>{/if}{/foreach}</td>
					<td>{$elementRow[0].level|number}</td>
					{else}
					<td>-</td>
					<td>-</td>
					{/if}
				</tr>
				{/foreach}

			</tbody>
		</table>
		</div>

	</div>

</div>
</div>

{/block}