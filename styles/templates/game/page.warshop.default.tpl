{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

{* ═══════════════════════════════════════════════════════════════
   WAR 3D v4.3 — Tienda de Guerra IDENTICA al mockup WAR v4
   (mini tienda web: shophead, categorías chips, banners promo y
    estantería con arte SVG por producto: escudos metálicos,
    cofre con brillo interior, naves con motor encendido)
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
	padding:6px 12px; border-radius:999px; font-size:clamp(11.5px,2.6vw,12.5px); font-variant-numeric:tabular-nums}
.ws-chip{font-size:clamp(11px,2.4vw,12.5px); font-weight:700; padding:5px 12px; border-radius:999px; white-space:nowrap;
	color:#8fa3c8; border:1px solid rgba(143,163,200,.35); background:rgba(10,16,32,.6)}
.ws-chip.on{color:#031018; background:linear-gradient(90deg,#00f0ff,#57e6ff); border-color:transparent; box-shadow:0 0 14px rgba(0,240,255,.5)}
.ws-chip.off{color:#fb7185; border-color:rgba(251,113,133,.45)}
.ws-chip.cyan{color:#7ee9ff; border-color:rgba(0,240,255,.4)}
.ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center; padding:12px 16px; border-bottom:1px solid rgba(143,163,200,.2); background:#0d1124}
.ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
	border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
.ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
.ws-cat.right{margin-left:auto}
.ws-promo{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	margin:14px 16px 4px; padding:12px 16px; border-radius:14px;
	background:linear-gradient(100deg, rgba(139,92,246,.35), rgba(0,240,255,.18));
	border:1px solid rgba(0,240,255,.35); transform:perspective(800px) rotateX(1.5deg)}
.ws-promo b{font-size:clamp(13px,3vw,15px); color:#eaf2ff}
.ws-promo span{color:#8fa3c8; font-size:clamp(11px,2.5vw,12px)}
.ws-promobtn{display:inline-block;text-align:center;font-weight:900;font-size:clamp(12px,2.6vw,13px);color:#2c1c00;border-radius:10px;padding:9px 14px;text-decoration:none;
	background:linear-gradient(180deg,#ffe9a8,#ffd166 55%,#d9a013);box-shadow:inset 0 1px 0 rgba(255,255,255,.6),0 5px 0 #8a6a0a; cursor:pointer; border:0; font-family:inherit}
.ws-promobtn.o{color:#fff;
	background:linear-gradient(180deg,#ffb26b,#ff7a18 55%,#d95f0a);box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 5px 0 #8a3c07}
.ws-shelf{display:grid; grid-template-columns:repeat(auto-fill,minmax(min(165px,100%),1fr)); gap:14px; padding:16px}
.ws-prod{display:flex; flex-direction:column; border-radius:14px; overflow:hidden; background:#121733;
	border:1px solid rgba(143,163,200,.3); transition:transform .25s; transform-style:preserve-3d;
	box-shadow:0 12px 24px rgba(0,0,0,.45)}
.ws-prod:hover{transform:translateY(-4px) rotateX(-4deg) rotateY(4deg)}
.ws-pimg{height:104px; display:grid; place-items:center; position:relative;
	background:radial-gradient(130px 70px at 50% 118%, rgba(0,240,255,.20), transparent 70%),
		radial-gradient(90px 40px at 50% 0%, rgba(139,92,246,.15), transparent 70%), #0e1330}
.ws-pimg svg{width:clamp(56px,12vw,66px); height:auto; filter:drop-shadow(0 8px 10px rgba(0,0,0,.55))}
.ws-glowfloor{position:absolute; bottom:8px; left:50%; transform:translateX(-50%); width:56%; height:9px;
	border-radius:50%; background:radial-gradient(closest-side, rgba(0,240,255,.30), transparent)}
.ws-ptag{position:absolute; top:8px; right:8px; transform:rotate(-4deg); font-weight:900; color:#2c1c00;
	background:linear-gradient(90deg,#ffd166,#ffb347); padding:3px 9px; border-radius:6px;
	font-size:clamp(11px,2.5vw,12.5px); box-shadow:0 3px 8px rgba(0,0,0,.5); font-variant-numeric:tabular-nums}
.ws-pbody{display:flex; flex-direction:column; gap:5px; padding:12px 14px 14px; flex:1}
.ws-pbody .nm{font-weight:800; font-size:clamp(13px,3vw,14.5px); color:#eaf2ff}
.ws-pbody .ds{font-size:clamp(11px,2.4vw,12px); color:#8fa3c8; flex:1}
.ws-pbody .st{font-size:clamp(10.5px,2.4vw,11.5px); color:#7ee9ff}
.ws-pbody .btn{display:inline-block; text-align:center; font-weight:900; font-size:clamp(12px,2.6vw,13px);
	color:#031018; border-radius:10px; padding:9px 10px; text-decoration:none; border:0; cursor:pointer; font-family:inherit; width:100%;
	background:linear-gradient(180deg,#8ff0ff,#00f0ff 55%,#00b6d8);
	box-shadow:inset 0 1px 0 rgba(255,255,255,.65), 0 5px 0 #0b7290, 0 9px 20px rgba(0,240,255,.35)}
.ws-pbody .btn.o{color:#fff; background:linear-gradient(180deg,#ffb26b,#ff7a18 55%,#d95f0a);
	box-shadow:inset 0 1px 0 rgba(255,255,255,.5), 0 5px 0 #8a3c07, 0 9px 20px rgba(255,122,24,.35)}
.ws-lock{font-size:10.5px; color:#8fa3c8; background:rgba(10,16,32,.6); border:1px dashed rgba(143,163,200,.4);
	border-radius:8px; padding:5px 8px}
@media (max-width:520px){ .ws-cat.right{margin-left:0} }
</style>
{/literal}

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <div class="ws-shop">
    <!-- ══════════ SHOPHEAD (marca + cartera) ══════════ -->
    <div class="ws-shophead">
      <span class="brand"><span class="dot"></span> Tienda de Guerra</span>
      <span class="wallet">
        {if $warshop_temporada}<span class="ws-chip on">TEMPORADA ACTIVA</span>{else}<span class="ws-chip off">SIN TEMPORADA</span>{/if}
        {if $warshop_escudo_left > 0}<span class="ws-chip cyan"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg> Escudo: {$warshop_escudo_fmt}</span>{/if}
        <a class="ws-chip" href="game.php?page=war"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Guerra WAR</a>
        <a class="ws-chip" href="game.php?page=containers"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.91 3.56c.08-.24.27-.4.44-.54L9.5 8.5H14l5.15-5.48c.17.14.36.3.44.54l1.86 5.2c.14.4.07.84-.2 1.17L14 18.5H9.5L2.25 9.93c-.27-.33-.34-.77-.2-1.17Z"/><path d="M9.5 18.5v4c0 .6.4 1 1 1h3c.6 0 1-.4 1-1v-4"/><path d="m2.25 9.93 3.75 4.57"/><path d="m14 18.5 4-4.57"/></svg> Contenedores</a>
        <span class="ws-coins"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/></svg> {$warshop_saldo} Monedas</span>
        <span class="ws-chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/></svg></span>
      </span>
    </div>

    {if $warshop_ok}<div class="w3d-msg ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg> {$warshop_ok}</div>{/if}
    {if $warshop_err}<div class="w3d-msg err"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> {$warshop_err}</div>{/if}

    <!-- ══════════ CATEGORÍAS (chips) ══════════ -->
    <div class="ws-cats" id="wshopCats">
      <span class="ws-cat here" data-cat="all">Todo</span>
      <span class="ws-cat" data-cat="escudo">Escudos</span>
      <span class="ws-cat" data-cat="potenciador">Potenciadores</span>
      <span class="ws-cat" data-cat="cofre_alianza">Cofre de Alianza</span>
      <span class="ws-cat" data-cat="lote_naves">Lotes de naves</span>
      <span class="ws-cat" data-cat="contenedor">Contenedores</span>
      <span class="ws-cat" data-cat="cofre">Cofres</span>
    </div>

    <!-- ══════════ BANNERS PROMO (como el mockup) ══════════ -->
    <div class="ws-promo">
      <div><b>Cofre de Alianza · potencia para todos</b><br>
      <span>Activa potenciadores de ATAQUE para TODOS los miembros durante la siguiente batalla</span></div>
      <button type="button" class="ws-promobtn" data-goto="cofre_alianza">Ver cofre</button>
    </div>
    <div class="ws-promo">
      <div><b>Pack Defensor · temporada I</b><br>
      <span>Escudo 3 h + cofre genérico con 15% de descuento en Monedas de Guerra</span></div>
      <button type="button" class="ws-promobtn o" data-goto="escudo">Ver oferta</button>
    </div>

    <!-- ══════════ ESTANTERÍA DE PRODUCTOS ══════════ -->
    <div class="ws-shelf" id="wshopGrid">
      {foreach $warshop_items as $it}
      <div class="ws-prod" data-cat="{$it.tipo}">
        <div class="ws-pimg">
          {if $it.codigo == 'escudo_1h'}
          <svg viewBox="0 0 56 66">
            <defs><linearGradient id="wsm1_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d6f7ff"/><stop offset=".5" stop-color="#38bdf8"/><stop offset="1" stop-color="#0b5f86"/></linearGradient></defs>
            <path d="M28 3 L51 12 V30 C51 46 39 54 28 62 C17 54 5 46 5 30 V12 Z" fill="url(#wsm1_{$it@index})" stroke="rgba(255,255,255,.55)" stroke-width="1.6"/>
            <path d="M28 9 L45 16 V29 C45 41 36 47 28 53 C20 47 11 41 11 29 V16 Z" fill="rgba(4,16,30,.3)"/>
            <circle cx="28" cy="31" r="6.5" fill="#eafcff"/><circle cx="28" cy="31" r="3" fill="#05344c"/>
            <ellipse cx="21" cy="16" rx="8" ry="4.6" fill="rgba(255,255,255,.4)" transform="rotate(-18 21 16)"/>
          </svg>
          {elseif $it.codigo == 'escudo_3h' || $it.codigo == 'escudo_5h'}
          <svg viewBox="0 0 56 66">
            <defs><linearGradient id="wsm2_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#dffbff"/><stop offset=".5" stop-color="#22d3ee"/><stop offset="1" stop-color="#084f6e"/></linearGradient></defs>
            <path d="M28 3 L51 12 V30 C51 46 39 54 28 62 C17 54 5 46 5 30 V12 Z" fill="url(#wsm2_{$it@index})" stroke="rgba(255,255,255,.55)" stroke-width="1.6"/>
            <path d="M28 9 L45 16 V29 C45 41 36 47 28 53 C20 47 11 41 11 29 V16 Z" fill="rgba(4,16,30,.3)"/>
            <path d="M28 18 L40 40 H16 Z" fill="#eafcff"/><path d="M28 26 L34 36 H22 Z" fill="#084f6e"/>
            <ellipse cx="21" cy="16" rx="8" ry="4.6" fill="rgba(255,255,255,.4)" transform="rotate(-18 21 16)"/>
          </svg>
          {elseif $it.codigo == 'escudo_7h'}
          <svg viewBox="0 0 56 66">
            <defs><linearGradient id="wsm3_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#efe6ff"/><stop offset=".45" stop-color="#8b5cf6"/><stop offset="1" stop-color="#2a1157"/></linearGradient>
            <linearGradient id="wsm3b_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3cf"/><stop offset="1" stop-color="#b8860b"/></linearGradient></defs>
            <path d="M28 3 L51 12 V30 C51 46 39 54 28 62 C17 54 5 46 5 30 V12 Z" fill="url(#wsm3_{$it@index})" stroke="url(#wsm3b_{$it@index})" stroke-width="2.4"/>
            <path d="M28 9 L45 16 V29 C45 41 36 47 28 53 C20 47 11 41 11 29 V16 Z" fill="rgba(8,4,24,.36)"/>
            <path d="M28 16 v26 M14 24 v16 M42 24 v16" stroke="#e9d5ff" stroke-width="2.6" fill="none"/>
            <ellipse cx="21" cy="16" rx="8" ry="4.6" fill="rgba(255,255,255,.4)" transform="rotate(-18 21 16)"/>
          </svg>
          {elseif $it.codigo == 'cofre_gen'}
          <svg viewBox="0 0 64 56">
            <defs><linearGradient id="wsch1_{$it@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a06a2c"/><stop offset="1" stop-color="#5a3512"/></linearGradient>
            <linearGradient id="wsch2_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset="1" stop-color="#d9a013"/></linearGradient>
            <radialGradient id="wsgl1_{$it@index}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff3b0"/><stop offset="1" stop-color="rgba(255,243,176,0)"/></radialGradient></defs>
            <ellipse cx="32" cy="18" rx="16" ry="9" fill="url(#wsgl1_{$it@index})"/>
            <path d="M12 20 L32 12 L52 20 L52 22 L32 15 L12 22 Z" fill="#3a2210"/>
            <path d="M14 24 L50 24 L48 44 L16 44 Z" fill="url(#wsch1_{$it@index})"/>
            <rect x="26" y="24" width="12" height="20" rx="1.5" fill="url(#wsch2_{$it@index})"/>
            <rect x="14" y="24" width="5" height="20" rx="1.5" fill="url(#wsch2_{$it@index})"/>
            <rect x="45" y="24" width="5" height="20" rx="1.5" fill="url(#wsch2_{$it@index})"/>
            <circle cx="32" cy="33" r="3.6" fill="#2c1c00"/><circle cx="32" cy="33" r="1.8" fill="#ffe9a8"/>
            <path d="M14 24 L50 24" stroke="rgba(255,255,255,.35)" stroke-width="1.4"/>
          </svg>
          {elseif $it.codigo == 'lote_cazas'}
          <svg viewBox="0 0 68 52">
            <defs><linearGradient id="wssh1_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6fbff"/><stop offset=".5" stop-color="#57d2f2"/><stop offset="1" stop-color="#0a4a68"/></linearGradient>
            <radialGradient id="wsen1_{$it@index}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#b6f6ff"/><stop offset="1" stop-color="rgba(182,246,255,0)"/></radialGradient></defs>
            <circle cx="56" cy="30" r="9" fill="url(#wsen1_{$it@index})"/>
            <path d="M6 34 L24 14 h12 L44 24 L58 20 L52 38 L20 40 Z" fill="url(#wssh1_{$it@index})"/>
            <path d="M24 14 h12 L44 24 L34 26 Z" fill="#0a4a68"/>
            <ellipse cx="32" cy="22" rx="5" ry="3" fill="#eafcff" transform="rotate(-8 32 22)"/>
            <path d="M10 35 L48 37" stroke="rgba(255,255,255,.4)" stroke-width="1.6"/>
            <circle cx="55" cy="30" r="3" fill="#fff"/>
          </svg>
          {elseif $it.codigo == 'lote_crush'}
          <svg viewBox="0 0 68 56">
            <defs><linearGradient id="wscr1_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f1e8ff"/><stop offset=".45" stop-color="#a78bfa"/><stop offset="1" stop-color="#31227a"/></linearGradient>
            <radialGradient id="wsen2_{$it@index}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#e9d5ff"/><stop offset="1" stop-color="rgba(233,213,255,0)"/></radialGradient></defs>
            <circle cx="10" cy="34" r="9" fill="url(#wsen2_{$it@index})"/>
            <path d="M60 18 L64 36 L52 38 L12 40 L6 32 L14 20 Z" fill="url(#wscr1_{$it@index})"/>
            <path d="M30 18 L34 10 L44 12 L48 20 Z" fill="#31227a"/>
            <rect x="36" y="22" width="16" height="4" rx="2" fill="#c4b5fd"/>
            <ellipse cx="26" cy="28" rx="5" ry="3" fill="#f5f3ff" transform="rotate(-6 26 28)"/>
            <path d="M10 33 L56 30" stroke="rgba(255,255,255,.35)" stroke-width="1.6"/>
            <circle cx="12" cy="34" r="3" fill="#fff"/>
          </svg>
          {elseif $it.codigo == 'lote_battle'}
          <svg viewBox="0 0 68 56">
            <defs><linearGradient id="wsb1_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe4e6"/><stop offset=".45" stop-color="#fb7185"/><stop offset="1" stop-color="#7a0c22"/></linearGradient>
            <radialGradient id="wsen3_{$it@index}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fecdd3"/><stop offset="1" stop-color="rgba(254,205,211,0)"/></radialGradient></defs>
            <circle cx="10" cy="36" r="9" fill="url(#wsen3_{$it@index})"/>
            <path d="M62 16 L66 34 L54 38 L14 40 L6 32 L16 18 Z" fill="url(#wsb1_{$it@index})"/>
            <path d="M32 16 L38 8 L46 10 L50 18 Z" fill="#7a0c22"/>
            <rect x="34" y="22" width="18" height="5" rx="2.5" fill="#fecdd3"/>
            <ellipse cx="24" cy="28" rx="5" ry="3" fill="#fff1f2" transform="rotate(-6 24 28)"/>
            <path d="M10 35 L58 32" stroke="rgba(255,255,255,.35)" stroke-width="1.6"/>
            <circle cx="12" cy="36" r="3" fill="#fff"/>
          </svg>
          {elseif $it.codigo == 'pot_atk'}
          <svg viewBox="0 0 56 66">
            <defs><linearGradient id="wsbt2_{$it@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0f2fe"/><stop offset=".5" stop-color="#38bdf8"/><stop offset="1" stop-color="#1d4ed8"/></linearGradient></defs>
            <path d="M28 6 C36 16 38 28 34 40 L22 40 C18 28 20 16 28 6 Z" fill="url(#wsbt2_{$it@index})" stroke="rgba(255,255,255,.5)" stroke-width="1.4"/>
            <circle cx="28" cy="24" r="4.5" fill="#0c2a4d"/>
            <path d="M22 36 L14 48 L22 44 Z" fill="#f97316"/><path d="M34 36 L42 48 L34 44 Z" fill="#f97316"/>
            <path d="M25 42 L28 56 L31 42 Z" fill="#fbbf24"/>
          </svg>
          {elseif $it.codigo == 'cofre_ally'}
          <svg viewBox="0 0 68 56">
            <defs><linearGradient id="wsal1_{$it@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset=".55" stop-color="#f2b41f"/><stop offset="1" stop-color="#8a5c10"/></linearGradient></defs>
            <rect x="10" y="24" width="48" height="24" rx="5" fill="url(#wsal1_{$it@index})" stroke="rgba(255,255,255,.55)" stroke-width="1.4"/>
            <path d="M10 30 C10 16 24 10 34 10 C44 10 58 16 58 30 Z" fill="url(#wsal1_{$it@index})" stroke="rgba(255,255,255,.55)" stroke-width="1.4"/>
            <rect x="30" y="26" width="8" height="10" rx="2" fill="#2c1c00"/>
            <circle cx="34" cy="31" r="1.8" fill="#ffd166"/>
            <path d="M14 34 h10 M44 34 h10" stroke="rgba(124,58,0,.6)" stroke-width="2"/>
          </svg>
          {elseif $it.codigo == 'cont_est'}
          <svg viewBox="0 0 100 78">
            <defs><linearGradient id="wsce_{$it@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#155e8a"/><stop offset="1" stop-color="#081a2c"/></linearGradient>
            <linearGradient id="wscet_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22a7d8"/><stop offset="1" stop-color="#155e8a"/></linearGradient></defs>
            <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#wsce_{$it@index})"/>
            <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#wscet_{$it@index})"/>
            <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#0a2033"/>
            <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#0e2a40"/>
            <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(125,211,252,.6)" stroke-width="1.6" fill="none"/>
            <rect x="43" y="38" width="14" height="10" rx="2" fill="#7dd3fc"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0e1330"/>
          </svg>
          {elseif $it.codigo == 'cont_ref'}
          <svg viewBox="0 0 100 78">
            <defs><linearGradient id="wscf_{$it@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2470"/><stop offset="1" stop-color="#150a2e"/></linearGradient>
            <linearGradient id="wscft_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#3b2470"/></linearGradient></defs>
            <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#wscf_{$it@index})"/>
            <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#wscft_{$it@index})"/>
            <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#1a0f3a"/>
            <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#241452"/>
            <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(192,132,252,.6)" stroke-width="1.6" fill="none"/>
            <rect x="43" y="38" width="14" height="10" rx="2" fill="#c084fc"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0e1330"/>
          </svg>
          {elseif $it.codigo == 'cont_temp'}
          <svg viewBox="0 0 100 78">
            <defs><linearGradient id="wsct_{$it@index}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3406"/><stop offset="1" stop-color="#1c1202"/></linearGradient>
            <linearGradient id="wsctt_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd166"/><stop offset="1" stop-color="#8a5c10"/></linearGradient></defs>
            <path d="M50 22 L78 34 L78 58 L50 70 L22 58 L22 34 Z" fill="url(#wsct_{$it@index})"/>
            <path d="M50 22 L78 34 L50 46 L22 34 Z" fill="url(#wsctt_{$it@index})"/>
            <path d="M22 34 L50 46 L50 70 L22 58 Z" fill="#241703"/>
            <path d="M50 46 L78 34 L78 58 L50 70 Z" fill="#3a2608"/>
            <path d="M50 46 L50 70 M22 34 L50 46 L78 34" stroke="rgba(255,209,102,.65)" stroke-width="1.6" fill="none"/>
            <rect x="43" y="38" width="14" height="10" rx="2" fill="#ffd166"/><rect x="46" y="41" width="8" height="4" rx="1" fill="#0e1330"/>
          </svg>
          {else}
          <svg viewBox="0 0 56 66">
            <defs><linearGradient id="wsbx_{$it@index}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#0b5f86"/></linearGradient></defs>
            <rect x="12" y="20" width="32" height="30" rx="3" fill="url(#wsbx_{$it@index})" stroke="rgba(255,255,255,.55)" stroke-width="1.5"/>
            <path d="M10 20 L28 12 L46 20 L28 26 Z" fill="#eafcff"/>
            <rect x="24" y="30" width="8" height="9" rx="1.5" fill="#0b5f86"/>
          </svg>
          {/if}
          <span class="ws-glowfloor"></span>
          <span class="ws-ptag">{$it.precio}</span>
        </div>
        <div class="ws-pbody">
          <span class="nm">{$it.nombre}</span>
          <span class="ds">{$it.descripcion}</span>
          <span class="st">{if $it.tipo == 'potenciador'}Consumible · dura 1 batalla
          {elseif $it.tipo == 'cofre_alianza'}Se compra desde la alianza
          {elseif $it.tipo == 'lote_naves'}Entrega en el planeta principal
          {elseif $it.tipo == 'contenedor'}Se abre en Contenedores
          {elseif $it.codigo == 'escudo_7h'}Cubre una guerra completa
          {elseif $it.tipo == 'cofre'}Se abre al instante
          {else}Stock: ilimitado{/if}</span>
          {if $it.tipo == 'contenedor' && $it.item_id == 'temporada' && !$warshop_temporada}
            <span class="ws-lock"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg> Se abre solo con temporada activa</span>
          {/if}
          <form method="post" action="game.php?page=warshop&amp;mode=buy">
            <input type="hidden" name="item_id" value="{$it.id}">
            <button type="submit" class="btn{if $it.tipo == 'cofre' || $it.tipo == 'cofre_alianza'} o{/if}">
              {if $it.tipo == 'cofre'}Abrir · {$it.precio}
              {elseif $it.tipo == 'cofre_alianza'}Activar · {$it.precio}
              {else}Comprar · {$it.precio}{/if}
            </button>
          </form>
        </div>
      </div>
      {/foreach}
    </div>

    {if empty($warshop_items)}
    <div style="padding:20px;color:#8fa3c8;">La tienda no tiene productos activos ahora mismo.</div>
    {/if}
  </div>
</div>

{literal}
<script>
// Filtro de categorias + banners promo de la Tienda de Guerra
(function () {
  var cats = document.getElementById('wshopCats');
  var grid = document.getElementById('wshopGrid');
  if (!cats || !grid) return;

  function filtrar(cat) {
    var items = cats.querySelectorAll('.ws-cat');
    for (var i = 0; i < items.length; i++) items[i].classList.remove('here');
    for (var k = 0; k < items.length; k++) {
      if (items[k].getAttribute('data-cat') === cat) items[k].classList.add('here');
    }
    var cards = grid.querySelectorAll('.ws-prod');
    for (var j = 0; j < cards.length; j++) {
      var c = cards[j];
      c.style.display = (cat === 'all' || c.getAttribute('data-cat') === cat) ? '' : 'none';
    }
  }

  cats.addEventListener('click', function (e) {
    var el = e.target;
    if (!el.classList || !el.classList.contains('ws-cat')) return;
    filtrar(el.getAttribute('data-cat'));
  });

  // Los banners promo filtran y hacen scroll a la estantería
  var promos = document.querySelectorAll('.ws-promobtn');
  for (var p = 0; p < promos.length; p++) {
    promos[p].addEventListener('click', function () {
      filtrar(this.getAttribute('data-goto'));
      grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }
})();
</script>
{/literal}
{/block}
