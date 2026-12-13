{block name="title" prepend}{$LNG.lm_trader}{/block}
{block name="content"}
{* === ASTROIO v3.0 - estilo nuevo aplicado archivo por archivo: styles/templates/game/page.trader.default.tpl === *}
{literal}
<style>
/* === ASTROIO v3.0 === */
#content h1, #content h2, #content h3, #content h4 { color:#fff; letter-spacing:.5px; text-shadow:0 1px 3px rgba(0,0,0,.5) }
#content a { color:#00e0ff; text-decoration:none; transition:.2s ease }
#content a:hover { color:#fff; text-shadow:0 0 10px rgba(0,224,255,.7) }
#content table { background:rgba(15,23,42,.55); border:1px solid #1e293b; border-radius:10px; border-collapse:collapse; overflow:hidden }
#content table th { background:linear-gradient(135deg,rgba(0,68,136,.85),rgba(0,119,204,.85)); border-bottom:1px solid rgba(0,224,255,.5); color:#fff; padding:6px 9px; text-align:left; text-transform:uppercase; font-size:10px; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content table td { padding:6px 9px; border-bottom:1px solid rgba(30,41,59,.7); color:#cbd5e1 }
#content table tr:hover td { background:rgba(0,224,255,.04) }
#content input[type=text], #content input[type=password], #content input[type=email], #content input[type=number], #content input[type=date], #content select, #content textarea { background:rgba(0,0,0,.5); color:#fff; border:1px solid rgba(0,204,255,.35); border-radius:8px; padding:5px 9px; font-size:12px; font-family:inherit; box-sizing:border-box; max-width:100%; transition:.25s ease }
#content input[type=text]:focus, #content input[type=password]:focus, #content input[type=email]:focus, #content input[type=number]:focus, #content select:focus, #content textarea:focus { outline:none; border-color:#00e0ff; box-shadow:0 0 12px rgba(0,224,255,.5); background:rgba(0,0,0,.65) }
#content textarea { width:100%; resize:vertical; font-family:inherit }
#content button, #content input[type=submit], #content input[type=button] { background:linear-gradient(180deg,#0066cc,#0099ff); color:#fff; border:1px solid #00e0ff; border-radius:8px; padding:5px 16px; font-size:11.5px; font-weight:600; font-family:inherit; cursor:pointer; transition:.25s ease; text-transform:uppercase; letter-spacing:.5px; text-shadow:0 1px 2px rgba(0,0,0,.4) }
#content button:hover, #content input[type=submit]:hover, #content input[type=button]:hover { box-shadow:0 0 18px rgba(0,224,255,.5); transform:translateY(-2px) }
#content button:active, #content input[type=submit]:active, #content input[type=button]:active { transform:translateY(0) }
#content input[type=reset] { background:linear-gradient(180deg,#444,#666); border-color:#888 }
#content select option { background:#0f172a; color:#cbd5e1 }
#content .globalWarning { background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.45); color:#fecaca; border-radius:10px; padding:8px 14px; text-align:center }
@media (max-width:760px) { #content { padding:6px; overflow-x:auto } #content table { font-size:11px } #content table th, #content table td { padding:5px 7px } }
</style>
{/literal}

<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">
<div class="war3d-wrap">
<div class="war3d-bg"></div>

{literal}
<style>
/* ═══ WAR 3D: Comercio — mini tienda web 3D, mismo estilo que la Tienda NTX-20 ═══ */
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
/* paneles de vidrio para las tablas antiguas del comerciante */
.wstrad_panel{background:rgba(13,18,40,.78); border:1px solid rgba(143,163,200,.3); border-radius:18px;
	padding:16px; box-shadow:0 26px 50px rgba(0,0,0,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px)}
.wstrad_panel table{background:rgba(10,16,32,.6); border:1px solid rgba(143,163,200,.3)}
.wstrad_panel th{background:linear-gradient(180deg,#161b36,#0e1226); border-bottom:1px solid rgba(143,163,200,.35); color:#ffd166}
.wstrad_panel td{border-bottom:1px solid rgba(143,163,200,.16)}
.wstrad_pick{display:inline-flex; flex-direction:column; align-items:center; gap:5px; padding:10px 14px;
	background:rgba(10,16,32,.7); border:1px solid rgba(143,163,200,.3); border-radius:14px; cursor:pointer;
	transition:.2s; font-family:inherit; font-size:12px; font-weight:700; color:#cbd5e1;
	box-shadow:0 8px 18px rgba(0,0,0,.4)}
.wstrad_pick:hover{transform:translateY(-3px); border-color:rgba(0,240,255,.55); color:#fff;
	box-shadow:0 12px 24px rgba(0,240,255,.2)}
.wstrad_pick svg{filter:drop-shadow(0 4px 8px rgba(0,0,0,.5))}
@media (max-width:520px){ .commnav{padding:8px 9px} .wstrad_panel{padding:11px} }
</style>
{/literal}

    {* ===== CABEZAL (v2.7 — mini tienda web 3D, mismo estilo que la Tienda NTX-20) ===== *}
    <div class="ws-shophead">
        <span class="brand"><span class="dot"></span> Comercio <em class="brand-sub">Cambia tus recursos con los comerciantes</em></span>
        <span class="wallet"></span>
    </div>

    {* ===== NAVEGACIÓN COMPARTIDA (Comercio · Mercado de Flotas) ===== *}
    <div class="ws-cats commnav">
        <a href="game.php?page=trader" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/></svg> Comercio</a>
        {if isModuleAvailable($smarty.const.MODULE_FLEET_TRADER)}<a href="game.php?page=fleetDealer" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/></svg> Mercado de Flotas</a>{/if}
    </div>

<div class="wstrad_panel">
{if $requiredDarkMatter}
<table style="width:100%;max-width:519px;">
<tr>
	<th>{$LNG.fcm_info}</th>
</tr>
<tr>
	<td><span style="color:red;">{$requiredDarkMatter}</span></td>
</tr>
</table>
<br>
<br>
{/if}
<table style="width:100%;max-width:519px;">
<tr>
	<th>{$LNG.tr_call_trader}</th>
</tr>
<tr>
	<td>
		<div>{$LNG.tr_call_trader_who_buys}</div>
		<div id="traderContainer" class="centerContainer">
			<div class="outer">
				<div class="inner">
					{foreach $charge as $resourceID => $chageData}
					<div class="trader_col">
						{if !$requiredDarkMatter}<form action="game.php?page=trader" method="post">
						<input type="hidden" name="mode" value="trade">
						{* v2.7 — chip de recurso dibujado por código (sin imágenes) *}
						<button type="submit" name="resource" value="{$resourceID}" class="wstrad_pick" title="{$LNG.tech.$resourceID}">
							<svg viewBox="0 0 64 64" role="img" aria-label="{$LNG.tech.$resourceID}" style="width:56px;height:44px"><defs><linearGradient id="wstrc{$resourceID}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{if $resourceID==901}#a8b8d8{elseif $resourceID==902}#7fd6ff{else}#5ea0ff{/if}"/><stop offset="1" stop-color="#1e293b"/></linearGradient></defs><path d="M32 6 L54 16 V40 L32 58 L10 40 V16 Z" fill="url(#wstrc{$resourceID})" stroke="rgba(255,255,255,.5)" stroke-width="2"/>{if $resourceID==901}<rect x="21" y="26" width="22" height="12" rx="3" fill="rgba(255,255,255,.92)"/>{elseif $resourceID==902}<path d="M32 19 L43 32 L32 45 L21 32 Z" fill="rgba(255,255,255,.92)"/>{else}<path d="M32 18 C32 18 23 30 23 36 a9 9 0 0 0 18 0 C41 30 32 18 32 18 Z" fill="rgba(255,255,255,.92)"/>{/if}</svg>
							<span>{$LNG.tech.$resourceID}</span>
						</button>
						</form>
						{else}<svg viewBox="0 0 64 64" role="img" aria-label="{$LNG.tech.$resourceID}" style="width:56px;height:44px;margin:3px"><defs><linearGradient id="wstrc{$resourceID}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{if $resourceID==901}#a8b8d8{elseif $resourceID==902}#7fd6ff{else}#5ea0ff{/if}"/><stop offset="1" stop-color="#1e293b"/></linearGradient></defs><path d="M32 6 L54 16 V40 L32 58 L10 40 V16 Z" fill="url(#wstrc{$resourceID})" stroke="rgba(255,255,255,.5)" stroke-width="2"/>{if $resourceID==901}<rect x="21" y="26" width="22" height="12" rx="3" fill="rgba(255,255,255,.92)"/>{elseif $resourceID==902}<path d="M32 19 L43 32 L32 45 L21 32 Z" fill="rgba(255,255,255,.92)"/>{else}<path d="M32 18 C32 18 23 30 23 36 a9 9 0 0 0 18 0 C41 30 32 18 32 18 Z" fill="rgba(255,255,255,.92)"/>{/if}</svg><br>{$LNG.tech.$resourceID}{/if}
					</div>
					{/foreach}
				</div>
			</div>
			<div class="clear"></div>
		</div>
		<div>
			<p>{$tr_cost_dm_trader}</p>
			<p>{$LNG.tr_exchange_quota}: {$charge.901.903}/{$charge.902.903}/{$charge.903.903}</p>
		</div>
	</td>
</tr>
</table>
</div>
</div>
{/block}
