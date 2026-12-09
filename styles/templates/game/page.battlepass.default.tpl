{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<style>
/* ==== Pase de Batalla WAR 3D — riel HORIZONTAL ==== */
.bp3d_head { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 14px; }
.bp3d_prog { flex: 1; min-width: 220px; }
.bp3d_prog .w3d-bar { height: 14px; margin-top: 6px; }
.bp3d_actions { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
.bp3d_level_head { text-align: center; border-bottom: 1px solid rgba(94,180,255,.2); padding-bottom: 6px; margin-bottom: 6px; }
.bp3d_level_head .lv { font-weight: 900; color: #bfe4ff; font-size: 16px; text-shadow: 0 0 8px rgba(80,170,255,.6); }
.bp3d_level_head .cs { font-size: 11px; color: #8fa6c2; }
.bp3d_rew { min-height: 74px; }
.bp3d_rew .t { font-size: 12px; font-weight: 700; line-height: 1.3; }
.bp3d_claimbtn { width: 100%; text-align: center; margin: 0; }
.bp3d_locked { font-size: 11px; color: #8fa6c2; text-align: center; }
.bp3d_hint { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; font-size: 12.5px; color: #a9c2dd; margin-bottom: 10px; }
@media (max-width: 768px) {
  .bp3d_level { min-width: 138px !important; }
  .bp3d_head { gap: 6px; }
  .bp3d_prog { min-width: 100%; }
}
</style>

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  {literal}
  <style>
  /* ═══ Cabezal y navegación compartida (Tareas · Eventos · Pase de Batalla) ═══ */
  .ws-shophead{display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between;
	padding:12px 16px; background:linear-gradient(180deg,#161b36,#0e1226); border:1px solid rgba(143,163,200,.3);
	border-radius:14px; box-shadow:0 14px 30px rgba(0,0,0,.45); margin-bottom:12px}
  .ws-shophead .brand{font-weight:900; font-size:clamp(14px,3.4vw,17px); display:flex; align-items:center; gap:8px; color:#eaf2ff; flex-wrap:wrap}
  .ws-shophead .brand .dot{width:10px; height:10px; border-radius:50%; background:#ff7a18; box-shadow:0 0 10px #ff7a18}
  .ws-shophead .brand .brand-sub{font-style:normal; font-weight:600; font-size:clamp(10px,2.2vw,11.5px); color:#8fa3c8}
  .ws-shophead .wallet{display:flex; gap:8px; align-items:center; flex-wrap:wrap}
  .ws-coins{color:#2c1c00; background:linear-gradient(90deg,#ffd166,#ffb347); font-weight:900;
	padding:6px 12px; border-radius:999px; font-size:clamp(11.5px,2.6vw,12.5px); font-variant-numeric:tabular-nums;
	display:inline-flex; align-items:center; gap:6px}
  .ws-chip{font-size:clamp(11px,2.4vw,12.5px); font-weight:700; padding:5px 12px; border-radius:999px; white-space:nowrap;
	color:#8fa3c8; border:1px solid rgba(143,163,200,.35); background:rgba(10,16,32,.6);
	display:inline-flex; align-items:center; gap:6px; text-decoration:none}
  .ws-chip.gold{color:#2c1c00; background:linear-gradient(90deg,#ffd166,#ffb347); border-color:transparent; box-shadow:0 0 12px rgba(255,209,102,.45)}
  .ws-chip.cyan{color:#7ee9ff; border-color:rgba(0,240,255,.4)}
  .ws-chip.off{color:#fb7185; border-color:rgba(251,113,133,.45)}
  .ws-cats{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
  .commnav{margin:0 0 14px; padding:12px 16px; border:1px solid rgba(143,163,200,.2); border-radius:14px;
	background:#0d1124; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px)}
  .ws-cat{font-size:clamp(11px,2.5vw,12.5px); font-weight:700; color:#8fa3c8; padding:6px 13px; border-radius:999px;
	border:1px solid rgba(143,163,200,.3); cursor:pointer; user-select:none; transition:.2s}
  .ws-cat.here{color:#fff; border-color:#ff7a18; background:rgba(255,122,24,.15); box-shadow:0 0 12px rgba(255,122,24,.25)}
  .commnav .ws-cat{display:inline-flex; align-items:center; gap:6px; text-decoration:none}
  </style>
  {/literal}

  <!-- ══════════ CABECERA (v2.5 — mini tienda web 3D, mismo estilo que la Tienda NTX-20) ══════════ -->
  <div class="ws-shophead">
    <span class="brand"><span class="dot"></span> Pase de Batalla <em class="brand-sub">{$seasonName}</em></span>
    <span class="wallet">
      <span class="ws-chip cyan"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2"/><path d="M10 2h4"/></svg> {$tiempoRestante}</span>
      <span class="ws-coins"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v10"/><path d="M14.5 9.3a3.6 3.6 0 0 0-5 0c-1.4 1.5.7 2.7 2.5 2.7s3.9 1.2 2.5 2.7a3.6 3.6 0 0 1-5 0"/></svg> {$monedasActuales} monedas</span>
      {if $vipActivo}
        <span class="ws-chip gold"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg> VIP ACTIVO</span>
      {else}
        <span class="ws-chip off">SIN VIP</span>
      {/if}
      {if $warActivo}
        <span class="ws-chip gold"><svg class="mico" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="m20 4-3.5 3.5M4 4l3.5 3.5"/></svg> RIEL WAR ACTIVO</span>
      {/if}
    </span>
  </div>

  <!-- ══════════ NAVEGACIÓN COMPARTIDA (Tareas · Eventos · Pase de Batalla) ══════════ -->
  <div class="ws-cats commnav">
    {if isModuleAvailable($smarty.const.MODULE_TASKS)}<a href="game.php?page=tasks" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M9 12h6M9 16h6"/></svg> Tareas</a>{/if}
    {if isModuleAvailable($smarty.const.MODULE_EVENTS)}<a href="game.php?page=events" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg> Eventos</a>{/if}
    <a href="game.php?page=battlepass" class="ws-cat here"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg> Pase de Batalla</a>
    {if isModuleAvailable($smarty.const.MODULE_WAR)}
    <a href="game.php?page=war" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="m20 4-3.5 3.5M4 4l3.5 3.5"/></svg> Guerra WAR</a>
    <a href="game.php?page=warshop" class="ws-cat"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1.6"/><circle cx="19" cy="21" r="1.6"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L23 7H6"/></svg> Tienda de Guerra</a>
    {/if}
  </div>

  {if $msgSuccess}<div class="w3d-msg ok"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><path d="m22 4-10 10-3-3"/></svg> {$msgSuccess}</div>{/if}
  {if $msgError}<div class="w3d-msg err"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg> {$msgError}</div>{/if}

  <div class="w3d-panel">
    <div class="bp3d_head">
      <div class="bp3d_prog">
        <div class="w3d-note">Nivel <b>{$nivelActual}</b> de {$totalNiveles} — para el nivel {$nivelActual + 1} faltan <b>{$costeSiguiente}</b> monedas</div>
        <div class="w3d-bar"><i style="width:{$porcentaje}%"></i></div>
      </div>
    </div>

    <div class="bp3d_actions">
      <form method="post" action="game.php?page=battlepass&amp;mode=reclamarTodo" style="margin:0;">
        <button class="w3d-btn small" type="submit"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Reclamar todo ({$reclamablesNormal} normal{if $vipActivo} · {$reclamablesVip} VIP{/if}{if $warActivo} · {$reclamablesWar} WAR{/if})</button>
      </form>
    </div>

    <div class="bp3d_hint">
      <span class="w3d-chip"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4" fill="#3b82f6"/></svg> Carril Normal (todos)</span>
      {if $warActivo}
      <span class="w3d-chip gold"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4" fill="#eab308"/></svg> Carril WAR (solo con temporada de guerra activa)</span>
      {/if}
      {if $vipActivo}
      <span class="w3d-chip cyan"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4" fill="#a855f7"/></svg> Carril VIP (VIP activo)</span>
      {else}
      <span class="w3d-chip off"><svg class="mico" width="10" height="10" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4" fill="#a855f7"/></svg> Carril VIP (requiere VIP)</span>
      {/if}
      <span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5"/><path d="m12 5-7 7 7 7"/></svg> el pase corre en horizontal <svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg></span>
    </div>

    <!-- ══════════ RIEL HORIZONTAL DE 60 NIVELES ══════════ -->
    <div class="w3d-pass-scroll">
      <div class="w3d-pass-track">

        {foreach $niveles as $lv}
        <div class="w3d-pass-level bp3d_level">
          <div class="bp3d_level_head">
            <div class="lv">NIVEL {$lv.nivel}</div>
            <div class="cs">{$lv.coste} monedas</div>
          </div>

          {* --- Carril NORMAL --- *}
          <div class="w3d-pass-rew bp3d_rew {if $lv.estado_normal == 'reclamado'}claimed{/if}">
            <div class="ico">{$lv.recompensa_normal.icono}</div>
            <div class="t">{$lv.recompensa_normal.texto}</div>
            {if $lv.estado_normal == 'disponible'}
            <form method="post" action="game.php?page=battlepass&amp;mode=reclamar" style="margin:4px 0 0;">
              <input type="hidden" name="nivel" value="{$lv.nivel}">
              <input type="hidden" name="carril" value="normal">
              <button class="w3d-btn small bp3d_claimbtn" type="submit">Reclamar</button>
            </form>
            {elseif $lv.estado_normal == 'reclamado'}
            <div class="bp3d_locked"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Reclamado</div>
            {else}
            <div class="bp3d_locked">Nivel {$lv.nivel} requerido</div>
            {/if}
          </div>

          {* --- Carril WAR (solo con temporada activa) --- *}
          {if $warActivo}
          <div class="w3d-pass-rew war bp3d_rew {if $lv.estado_war == 'reclamado'}claimed{/if}{if $lv.estado_war == 'disponible'} ready{/if}">
            <div class="ico">{$lv.recompensa_war.icono}</div>
            <div class="t">{$lv.recompensa_war.texto}</div>
            {if $lv.estado_war == 'disponible'}
            <form method="post" action="game.php?page=battlepass&amp;mode=reclamar" style="margin:4px 0 0;">
              <input type="hidden" name="nivel" value="{$lv.nivel}">
              <input type="hidden" name="carril" value="war">
              <button class="w3d-btn small gold bp3d_claimbtn" type="submit">Reclamar WAR</button>
            </form>
            {elseif $lv.estado_war == 'reclamado'}
            <div class="bp3d_locked"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Reclamado</div>
            {else}
            <div class="bp3d_locked">Nivel {$lv.nivel} requerido</div>
            {/if}
          </div>
          {/if}

          {* --- Carril VIP --- *}
          <div class="w3d-pass-rew vip bp3d_rew {if $lv.estado_vip == 'reclamado'}claimed{/if}{if $lv.estado_vip == 'disponible'} ready{/if}">
            <div class="ico">{$lv.recompensa_vip.icono}</div>
            <div class="t">{$lv.recompensa_vip.texto}</div>
            {if $lv.estado_vip == 'disponible'}
            <form method="post" action="game.php?page=battlepass&amp;mode=reclamar" style="margin:4px 0 0;">
              <input type="hidden" name="nivel" value="{$lv.nivel}">
              <input type="hidden" name="carril" value="vip">
              <button class="w3d-btn small violet bp3d_claimbtn" type="submit">Reclamar VIP</button>
            </form>
            {elseif $lv.estado_vip == 'reclamado'}
            <div class="bp3d_locked"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg> Reclamado</div>
            {elseif $lv.estado_vip == 'sin_vip'}
            <div class="bp3d_locked">Requiere VIP</div>
            {else}
            <div class="bp3d_locked">Nivel {$lv.nivel} requerido</div>
            {/if}
          </div>
        </div>
        {/foreach}

      </div>
    </div>
  </div>

  {if !$warActivo}
  <div class="w3d-panel violet">
    <p class="w3d-note">
      <b>Riel WAR:</b> cuando empiece una <b>temporada de guerra WAR activa</b>, cada nivel mostrará una
      recompensa de guerra extra (Monedas de Guerra, cofres WAR, contenedores nuevos y copias de
      Cartas de Héroe). Sin temporada activa, el pase se comporta como siempre.
    </p>
  </div>
  {/if}
</div>
{/block}
