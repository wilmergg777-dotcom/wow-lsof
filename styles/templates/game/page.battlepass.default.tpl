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

  <!-- ══════════ CABECERA ══════════ -->
  <div class="w3d-season">
    <h1><i class="fas fa-road"></i> Pase de Batalla — {$seasonName}</h1>
    <span class="w3d-chip cyan"><i class="fas fa-hourglass-half"></i> {$tiempoRestante}</span>
    <span class="w3d-chip gold"><i class="fas fa-coins"></i> {$monedasActuales} monedas</span>
    {if $vipActivo}
      <span class="w3d-chip on"><i class="fas fa-star"></i> VIP ACTIVO</span>
    {else}
      <span class="w3d-chip off">SIN VIP</span>
    {/if}
    {if $warActivo}
      <span class="w3d-chip gold"><i class="fas fa-crosshairs"></i> RIEL WAR ACTIVO</span>
    {/if}
  </div>

  {if $msgSuccess}<div class="w3d-msg ok"><i class="fas fa-check-circle"></i> {$msgSuccess}</div>{/if}
  {if $msgError}<div class="w3d-msg err"><i class="fas fa-exclamation-circle"></i> {$msgError}</div>{/if}

  <div class="w3d-panel">
    <div class="bp3d_head">
      <div class="bp3d_prog">
        <div class="w3d-note">Nivel <b>{$nivelActual}</b> de {$totalNiveles} — para el nivel {$nivelActual + 1} faltan <b>{$costeSiguiente}</b> monedas</div>
        <div class="w3d-bar"><i style="width:{$porcentaje}%"></i></div>
      </div>
    </div>

    <div class="bp3d_actions">
      <form method="post" action="game.php?page=battlepass&amp;mode=reclamarTodo" style="margin:0;">
        <button class="w3d-btn small" type="submit"><i class="fas fa-boxes"></i> Reclamar todo ({$reclamablesNormal} normal{if $vipActivo} · {$reclamablesVip} VIP{/if}{if $warActivo} · {$reclamablesWar} WAR{/if})</button>
      </form>
      <a class="w3d-btn small violet" href="game.php?page=war"><i class="fas fa-crosshairs"></i> Guerra WAR</a>
      <a class="w3d-btn small gold" href="game.php?page=warshop"><i class="fas fa-shopping-cart"></i> Tienda de Guerra</a>
    </div>

    <div class="bp3d_hint">
      <span class="w3d-chip">🟦 Carril Normal (todos)</span>
      {if $warActivo}
      <span class="w3d-chip gold">🟨 Carril WAR (solo con temporada de guerra activa)</span>
      {/if}
      {if $vipActivo}
      <span class="w3d-chip cyan">🟪 Carril VIP (VIP activo)</span>
      {else}
      <span class="w3d-chip off">🟪 Carril VIP (requiere VIP)</span>
      {/if}
      <span>← el pase corre en horizontal →</span>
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
            <div class="bp3d_locked">✔ Reclamado</div>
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
            <div class="bp3d_locked">✔ Reclamado</div>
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
            <div class="bp3d_locked">✔ Reclamado</div>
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
