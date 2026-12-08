{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

{* ═══════════════════════════════════════════════════════════════
   TIENDA NTX-20 v2.0 — estilo 3D idéntico a la Tienda de Guerra
   (mini tienda web: shophead con marca y cartera, chips de filtro,
    banners promo con perspectiva y estantería con arte SVG por
    producto con volumen: cofres con brillo interior, naves con
    motor encendido, misiles y potenciadores)
   La lógica de compra NO cambia: POST action=buy + item_id.
   ═══════════════════════════════════════════════════════════════ *}

{literal}
<style>
/* ═══ TIENDA realista (copiado del mockup WAR estilo 3D v4) ═══ */
.ws-shop{background:#0b0e1e; border:1px solid rgba(143,163,200,.35); border-radius:18px; overflow:hidden;
	box-shadow:0 26px 50px rgba(0,0,0,.6); max-width:1080px; margin:0 auto}
.ws-shophead{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	padding:12px 16px; background:linear-gradient(180deg,#161b36,#0e1226); border-bottom:1px solid rgba(143,163,200,.3)}
.ws-shophead .brand{font-weight:900; font-size:clamp(14px,3.4vw,17px); display:flex; align-items:center; gap:8px; color:#eaf2ff}
.ws-shophead .brand .dot{width:10px; height:10px; border-radius:50%; background:#ff7a18; box-shadow:0 0 10px #ff7a18}
.ws-shophead .wallet{display:flex; gap:8px; align-items:center; flex-wrap:wrap}
.ws-coins{color:#2c1c00; background:linear-gradient(90deg,#ffd166,#ffb347); font-weight:900;
	padding:6px 12px; border-radius:999px; font-size:clamp(11.5px,2.6vw,12.5px); font-variant-numeric:tabular-nums;
	display:inline-flex; align-items:center; gap:6px}
.ws-chip{font-size:clamp(11px,2.4vw,12.5px); font-weight:700; padding:5px 12px; border-radius:999px; white-space:nowrap;
	color:#8fa3c8; border:1px solid rgba(143,163,200,.35); background:rgba(10,16,32,.6);
	display:inline-flex; align-items:center; gap:6px; text-decoration:none}
.ws-chip.on{color:#031018; background:linear-gradient(90deg,#00f0ff,#57e6ff); border-color:transparent; box-shadow:0 0 14px rgba(0,240,255,.5)}
.ws-chip.off{color:#fb7185; border-color:rgba(251,113,133,.45)}
.ws-chip.cyan{color:#7ee9ff; border-color:rgba(0,240,255,.4)}
.ws-chip.gold{color:#2c1c00; background:linear-gradient(90deg,#ffd166,#ffb347); border-color:transparent; box-shadow:0 0 12px rgba(255,209,102,.45)}
.ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center; padding:12px 16px; border-bottom:1px solid rgba(143,163,200,.2); background:#0d1124}
.ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
	border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
.ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.ws-cats.commnav .ws-cat{display:inline-flex; align-items:center; gap:6px; text-decoration:none}
.ws-promo{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	margin:14px 16px 4px; padding:12px 16px; border-radius:14px;
	background:linear-gradient(100deg, rgba(139,92,246,.35), rgba(0,240,255,.18));
	border:1px solid rgba(0,240,255,.35); transform:perspective(800px) rotateX(1.5deg)}
.ws-promo b{font-size:clamp(13px,3vw,15px); color:#eaf2ff}
.ws-promo span{color:#8fa3c8; font-size:clamp(11px,2.5vw,12px)}
.ws-promo.gold{background:linear-gradient(100deg, rgba(255,209,102,.30), rgba(255,122,24,.16)); border-color:rgba(255,209,102,.45)}
.ws-promobtn{display:inline-block;text-align:center;font-weight:900;font-size:clamp(12px,2.6vw,13px);color:#2c1c00;border-radius:10px;padding:9px 14px;text-decoration:none;
	background:linear-gradient(180deg,#ffe9a8,#ffd166 55%,#d9a013);box-shadow:inset 0 1px 0 rgba(255,255,255,.6),0 5px 0 #8a6a0a; cursor:pointer; border:0; font-family:inherit}
.ws-promobtn.o{color:#fff;
	background:linear-gradient(180deg,#ffb26b,#ff7a18 55%,#d95f0a);box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 5px 0 #8a3c07}
.ws-shelf{display:grid; grid-template-columns:repeat(auto-fill,minmax(min(165px,100%),1fr)); gap:14px; padding:16px}
.ws-prod{display:flex; flex-direction:column; border-radius:14px; overflow:hidden; background:#121733;
	border:1px solid rgba(143,163,200,.3); transition:transform .25s; transform-style:preserve-3d;
	box-shadow:0 12px 24px rgba(0,0,0,.45)}
.ws-prod:hover{transform:translateY(-4px) rotateX(-4deg) rotateY(4deg)}
.ws-prod.popular{border-color:rgba(255,209,102,.65);
	box-shadow:0 12px 24px rgba(0,0,0,.45), 0 0 14px rgba(255,209,102,.3)}
.ws-pimg{height:104px; display:grid; place-items:center; position:relative;
	background:radial-gradient(130px 70px at 50% 118%, rgba(0,240,255,.20), transparent 70%),
		radial-gradient(90px 40px at 50% 0%, rgba(139,92,246,.15), transparent 70%), #0e1330}
.ws-pimg svg{width:clamp(56px,12vw,66px); height:auto; filter:drop-shadow(0 8px 10px rgba(0,0,0,.55))}
.ws-pimg img{max-width:66px; max-height:66px; object-fit:contain; display:block;
	filter:drop-shadow(0 8px 10px rgba(0,0,0,.55))}
.ws-glowfloor{position:absolute; bottom:8px; left:50%; transform:translateX(-50%); width:56%; height:9px;
	border-radius:50%; background:radial-gradient(closest-side, rgba(0,240,255,.30), transparent)}
.ws-ptag{position:absolute; top:8px; right:8px; transform:rotate(-4deg); font-weight:900; color:#2c1c00;
	background:linear-gradient(90deg,#ffd166,#ffb347); padding:3px 9px; border-radius:6px;
	font-size:clamp(11px,2.5vw,12.5px); box-shadow:0 3px 8px rgba(0,0,0,.5); font-variant-numeric:tabular-nums}
.ws-top{position:absolute; top:8px; left:8px; transform:rotate(-4deg); font-weight:900; color:#031018;
	background:linear-gradient(90deg,#00f0ff,#57e6ff); padding:2px 8px; border-radius:6px;
	font-size:9.5px; letter-spacing:.08em; text-transform:uppercase; box-shadow:0 3px 8px rgba(0,0,0,.5)}
.ws-temp{position:absolute; bottom:5px; left:8px; display:inline-flex; align-items:center; gap:5px;
	padding:2px 8px; border-radius:8px; font-size:10px; font-weight:900; font-family:'Courier New',monospace;
	font-variant-numeric:tabular-nums; box-shadow:0 3px 8px rgba(0,0,0,.5)}
.ws-temp.urgency-far{background:rgba(6,40,60,.88); color:#7ee9ff; border:1px solid rgba(0,240,255,.45)}
.ws-temp.urgency-soon{background:rgba(60,40,4,.88); color:#ffd166; border:1px solid rgba(255,209,102,.5); animation:ns_soon 2s infinite}
.ws-temp.urgency-urgent{background:rgba(70,8,14,.88); color:#ffb3c0; border:1px solid rgba(251,113,133,.55); animation:ns_urgent 1s infinite}
.ws-temp.urgency-expired{background:rgba(40,40,40,.88); color:#999; border:1px dashed #666}
@keyframes ns_soon{0%,100%{box-shadow:0 3px 8px rgba(0,0,0,.5)}50%{box-shadow:0 0 12px rgba(255,209,102,.45)}}
@keyframes ns_urgent{0%,100%{box-shadow:0 3px 8px rgba(0,0,0,.5)}50%{box-shadow:0 0 14px rgba(251,113,133,.6)}}
.ws-pbody{display:flex; flex-direction:column; gap:5px; padding:12px 14px 14px; flex:1}
.ws-pbody .nm{font-weight:800; font-size:clamp(13px,3vw,14.5px); color:#eaf2ff; line-height:1.25; word-wrap:break-word; overflow-wrap:break-word}
.ws-pbody .ds{font-size:clamp(11px,2.4vw,12px); color:#8fa3c8; flex:1}
.ws-pbody .st{font-size:clamp(10.5px,2.4vw,11.5px); color:#7ee9ff}
.ws-pricerow{display:flex; align-items:baseline; gap:6px; flex-wrap:wrap; font-family:'Courier New',monospace; margin-top:2px}
.ws-pricerow s{color:#ff9db0; font-size:11.5px; opacity:.85}
.ws-pricerow b{color:#ffd166; font-size:17px; font-weight:900; text-shadow:0 0 10px rgba(255,209,102,.45); font-variant-numeric:tabular-nums}
.ws-pricerow small{color:#8fa3c8; font-size:10px}
.ws-pricerow .vipb{color:#fff; background:linear-gradient(135deg,#ef4444,#ff88aa); border-radius:6px;
	padding:1px 6px; font-size:9.5px; font-weight:900; font-family:'Segoe UI',Roboto,sans-serif}
.ws-pbody .btn{display:inline-block; text-align:center; font-weight:900; font-size:clamp(12px,2.6vw,13px);
	color:#031018; border-radius:10px; padding:9px 10px; text-decoration:none; border:0; cursor:pointer; font-family:inherit; width:100%;
	background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8);
	box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 5px 0 #0b7290, 0 9px 20px rgba(0,240,255,.35)}
.ws-pbody .btn.o{color:#fff; background:linear-gradient(180deg,#ffb26b,#ff7a18 55%,#d95f0a);
	box-shadow:inset 0 1px 0 rgba(255,255,255,.5), 0 5px 0 #8a3c07, 0 9px 20px rgba(255,122,24,.35)}
.ws-pbody .btn[disabled]{background:linear-gradient(180deg,#2a3352,#1a2142); color:#8fa3c8; box-shadow:none; cursor:not-allowed}
.ws-empty{padding:44px 20px; text-align:center; color:#8fa3c8; font-size:13px; line-height:1.6}
.ws-empty svg{width:60px; height:auto; opacity:.6; margin-bottom:6px; filter:grayscale(30%)}
.ws-empty b{display:block; color:#ffd166; font-size:18px; margin:8px 0 6px}
.w3d-msg.info{border-color:rgba(0,240,255,.4); background:rgba(10,60,90,.25); color:#bfe9ff}
@media (max-width:520px){
	.ws-pbody{padding:10px 11px 11px}
	.ws-pbody .btn{padding:8px 8px}
	.ws-promo{margin:10px 10px 4px}
}
</style>
{/literal}

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <div class="ws-shop">
    <!-- ══════════ SHOPHEAD (marca + cartera) ══════════ -->
    <div class="ws-shophead">
      <span class="brand"><span class="dot"></span> Tienda {$moneda}</span>
      <span class="wallet">
        {if $is_vip}<span class="ws-chip gold"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg> VIP · -{$vip_discount_pct}%</span>
        {else}<span class="ws-chip off">SIN VIP · -{$vip_discount_pct}% posible</span>{/if}
        <span class="ws-chip cyan">Pago: {$metodo_retiro}{if $es_internacional} · precio ×2{/if}</span>
        <span class="ws-coins"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v10"/><path d="M14.5 9.3a3.6 3.6 0 0 0-5 0c-1.4 1.5.7 2.7 2.5 2.7s3.9 1.2 2.5 2.7a3.6 3.6 0 0 1-5 0"/></svg> {$saldo} {$moneda}</span>
        <span class="ws-chip"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> {$offers_count}</span>
      </span>
    </div>

    <!-- ══════════ NAVEGACIÓN DEL SISTEMA DE COMERCIO (Tienda · Mercado · Banco · VIP) ══════════ -->
    <div class="ws-cats commnav">
      <a href="game.php?page=shop" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> Tienda NTX-20</a>
      {if isModuleAvailable($smarty.const.MODULE_MARKET)}<a href="game.php?page=market" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/><path d="m2 16 3-8 3 8c-.9.7-2 1-3 1s-2.1-.3-3-1Z"/><path d="m16 16 3-8 3 8c-.9.7-2 1-3 1s-2.1-.3-3-1Z"/><path d="M7 21h10"/></svg> Mercado</a>{/if}
      {if isModuleAvailable($smarty.const.MODULE_WALLET)}<a href="game.php?page=wallet" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="22" x2="21" y2="22"/><line x1="6" y1="18" x2="6" y2="11"/><line x1="10" y1="18" x2="10" y2="11"/><line x1="14" y1="18" x2="14" y2="11"/><line x1="18" y1="18" x2="18" y2="11"/><polygon points="12 2 20 7 4 7"/></svg> Banco</a>{/if}
      {if isModuleAvailable($smarty.const.MODULE_VIP)}<a href="game.php?page=vip" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg> VIP Prime</a>{/if}
    </div>

    {if $message}
    <div class="w3d-msg {if $msgType == 'success'}ok{elseif $msgType == 'error'}err{else}info{/if}" style="margin:14px 16px 4px">{$message}</div>
    {/if}

    {if !$has_offer}
    <!-- ══════════ SIN OFERTAS ══════════ -->
    <div class="ws-empty">
      <svg viewBox="0 0 56 66" aria-hidden="true">
        <defs><linearGradient id="nse0" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#0b5f86"/></linearGradient></defs>
        <rect x="12" y="20" width="32" height="30" rx="3" fill="url(#nse0)" stroke="rgba(255,255,255,.55)" stroke-width="1.5"/>
        <path d="M10 20 L28 12 L46 20 L28 26 Z" fill="#eafcff"/>
        <rect x="24" y="30" width="8" height="9" rx="1.5" fill="#0b5f86"/>
      </svg>
      <b>No hay ofertas activas</b>
      El administrador todavía no ha publicado ninguna oferta en la tienda.<br>
      Vuelve más tarde para ver las novedades.
    </div>
    {else}

    <!-- ══════════ CATEGORÍAS (chips) ══════════ -->
    <div class="ws-cats" id="nshopCats">
      <span class="ws-cat here" data-cat="all">Todo</span>
      {foreach $cats as $c}
      <span class="ws-cat" data-cat="{$c.key}">{$c.label}</span>
      {/foreach}
    </div>

    <!-- ══════════ BANNERS PROMO (como el mockup WAR) ══════════ -->
    {if $has_temporales}
    <div class="ws-promo">
      <div><b>Ofertas temporales · {$temporales_count} activa{if $temporales_count > 1}s{/if}</b><br>
      <span>Estas ofertas desaparecen cuando la cuenta atrás llega a cero</span></div>
      <button type="button" class="ws-promobtn o" data-goto="temporales">Ver ofertas</button>
    </div>
    {/if}
    {if $is_vip}
    <div class="ws-promo gold">
      <div><b>Tu VIP Prime está activo</b><br>
      <span>Los precios de esta tienda ya llevan tu -{$vip_discount_pct}% aplicado en cada compra</span></div>
      <a class="ws-promobtn" href="game.php?page=vip">Ver VIP</a>
    </div>
    {else}
    <div class="ws-promo">
      <div><b>VIP Prime · -{$vip_discount_pct}% en TODAS las compras</b><br>
      <span>Activa tu membresía y paga menos en cada oferta de esta tienda</span></div>
      <a class="ws-promobtn" href="game.php?page=vip">Hacerme VIP</a>
    </div>
    {/if}
    {if $has_cofres}
    <div class="ws-promo">
      <div><b>Cofres del Mercado · multiplicadores x2 / x5 / x7</b><br>
      <span>Contenido aleatorio garantizado: recursos, items y sorpresas según la rareza</span></div>
      <button type="button" class="ws-promobtn" data-goto="cofres">Ver cofres</button>
    </div>
    {/if}

    <!-- ══════════ ESTANTERÍA DE PRODUCTOS ══════════ -->
    <div class="ws-shelf" id="nshopGrid">
      {foreach $offers as $o}
      <div class="ws-prod {if $o.popular}popular{/if}" data-cat="{$o.cat}" {if $o.es_temporal}data-temp="1"{/if}>
        <div class="ws-pimg">
          {$o.arte3d nofilter}
          <span class="ws-glowfloor"></span>
          {if $o.popular}<span class="ws-top">Top</span>{/if}
          <span class="ws-ptag">{$o.precio_final}</span>
          {if $o.es_temporal}
          <span class="ws-temp urgency-{$o.urgencia}" data-expira="{$o.expira_en}">
            <svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/></svg>
            <b data-role="ncountdown">{$o.tiempo_texto}</b>
          </span>
          {/if}
        </div>
        <div class="ws-pbody">
          <span class="nm">{$o.nombre}</span>
          {if $o.nombre_real && $o.nombre_real != '—'}<span class="st">Entrega: {$o.nombre_real}</span>{/if}
          <span class="ds">{if $o.tiene_desc}{$o.descripcion}{else}{$o.tipo_label}{if $o.info_extra} · {$o.info_extra}{/if}{/if}</span>
          <span class="st">{if $o.info_extra}{$o.info_extra} · {/if}{if $o.cantidad > 1}{$o.cantidad_txt}{else}Stock: ilimitado{/if}</span>
          <div class="ws-pricerow">
            {if $o.muestra_desc}<s>{$o.precio_base}</s>{/if}
            <b>{$o.precio_final}</b>
            <small>{$moneda}</small>
            {if $o.muestra_desc}<span class="vipb">-{$vip_discount_pct}% VIP</span>{/if}
          </div>
          <form method="post" action="{$shop_url}" style="margin:0">
            <input type="hidden" name="action" value="buy">
            <input type="hidden" name="item_id" value="{$o.id}">
            {if $saldo >= $o.precio_final}
              <button type="submit" class="btn{if $o.es_cofre} o{/if}"
                      onclick="return confirm('¿Comprar «{$o.nombre}» por {$o.precio_final} {$moneda}?');">
                {if $o.es_cofre}Abrir · {$o.precio_final}{else}Comprar · {$o.precio_final}{/if}
              </button>
            {else}
              <button type="button" class="btn" disabled
                      title="No tienes suficiente {$moneda}">
                Sin saldo · {$o.precio_final} {$moneda}
              </button>
            {/if}
          </form>
        </div>
      </div>
      {/foreach}
    </div>

    {/if}
  </div>
</div>

{literal}
<script>
// Filtro de categorías, banners promo y countdown de la Tienda NTX-20 (estilo WAR 3D)
(function () {
  var cats = document.getElementById('nshopCats');
  var grid = document.getElementById('nshopGrid');
  if (cats && grid) {
    function filtrar(cat) {
      var chips = cats.querySelectorAll('.ws-cat');
      for (var i = 0; i < chips.length; i++) chips[i].classList.remove('here');
      for (var k = 0; k < chips.length; k++) {
        if (chips[k].getAttribute('data-cat') === cat) chips[k].classList.add('here');
      }
      var cards = grid.querySelectorAll('.ws-prod');
      for (var j = 0; j < cards.length; j++) {
        var c = cards[j];
        var show;
        if (cat === 'all') show = true;
        else if (cat === 'temporales') show = (c.getAttribute('data-temp') === '1');
        else show = (c.getAttribute('data-cat') === cat);
        c.style.display = show ? '' : 'none';
      }
    }
    cats.addEventListener('click', function (e) {
      var el = e.target;
      if (!el.classList || !el.classList.contains('ws-cat')) return;
      filtrar(el.getAttribute('data-cat'));
    });
    var promos = document.querySelectorAll('.ws-promobtn[data-goto]');
    for (var p = 0; p < promos.length; p++) {
      promos[p].addEventListener('click', function () {
        filtrar(this.getAttribute('data-goto'));
        grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    }
  }

  // Countdown de ofertas temporales (igual que antes: urgencia + desactivar al expirar)
  function formatCountdown(seconds) {
    if (seconds <= 0) return '0s';
    var d = Math.floor(seconds / 86400);
    var h = Math.floor((seconds % 86400) / 3600);
    var m = Math.floor((seconds % 3600) / 60);
    var s = seconds % 60;
    var parts = [];
    if (d > 0) parts.push(d + 'd');
    if (h > 0) parts.push(h + 'h');
    if (m > 0) parts.push(m + 'm');
    if (s > 0 || parts.length === 0) parts.push(s + 's');
    return parts.join(' ');
  }
  function getUrgency(seconds) {
    if (seconds <= 0) return 'expired';
    if (seconds < 86400) return 'urgent';
    if (seconds < 3 * 86400) return 'soon';
    return 'far';
  }
  function tick() {
    var now = Math.floor(Date.now() / 1000);
    var badges = document.querySelectorAll('.ws-temp');
    for (var i = 0; i < badges.length; i++) {
      var el = badges[i];
      var expira = parseInt(el.getAttribute('data-expira') || '0', 10);
      if (expira <= 0) continue;
      var remaining = expira - now;
      var timeEl = el.querySelector('[data-role="ncountdown"]');
      if (timeEl) timeEl.textContent = formatCountdown(Math.max(0, remaining));
      el.className = 'ws-temp urgency-' + getUrgency(remaining);
      if (remaining <= 0) {
        var card = el.closest ? el.closest('.ws-prod') : null;
        if (card) {
          var btn = card.querySelector('button[type="submit"]');
          if (btn && !btn.disabled) {
            btn.disabled = true;
            btn.textContent = ' Expirada';
          }
        }
      }
    }
  }
  tick();
  setInterval(tick, 1000);
})();
</script>
{/literal}

{/block}
