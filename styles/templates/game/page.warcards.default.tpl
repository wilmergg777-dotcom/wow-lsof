{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <!-- ══════════ BARRA SUPERIOR ══════════ -->
  <div class="w3d-season">
    <h1><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87L18.18 21 12 17.77 5.82 21 7 14.14 2 9.27l6.91-1.01L12 2z"/></svg> Cartas de Héroe WAR</h1>
    <span class="w3d-chip cyan"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/></svg> Tope de bonos: <b>{$warcards_tope}%</b></span>
    <a class="w3d-btn small" href="game.php?page=war"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Guerra WAR</a>
    <a class="w3d-btn small violet" href="game.php?page=warmerchant"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/></svg> Comerciante</a>
    <a class="w3d-btn small gold" href="game.php?page=warshop"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/></svg> Tienda</a>
  </div>

  {if $warcards_ok}<div class="w3d-msg ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg> {$warcards_ok}</div>{/if}
  {if $warcards_err}<div class="w3d-msg err"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> {$warcards_err}</div>{/if}

  <!-- ══════════ CARTAS EQUIPADAS ══════════ -->
  <div class="w3d-panel violet">
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Cartas equipadas (1 por tipo, máximo 4)</h3>
    <div class="w3d-eq-strip">
      <span class="w3d-eq-chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 11V6a2 2 0 0 0-4 0v5"/><path d="M14 10V4a2 2 0 0 0-4 0v6"/><path d="M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 0 1 4 0v6a8 8 0 0 1-8 8h-2a8 8 0 0 1-8-8v-2a2 2 0 0 1 4 0"/></svg> Ataque: +{$warcards_bonos.ataque}%</span>
      <span class="w3d-eq-chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg> Defensa: +{$warcards_bonos.defensa}%</span>
      <span class="w3d-eq-chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 12-8.373 8.373a1 1 0 1 1-3-3L12 9"/><path d="m18 15 4-4"/><path d="m21.5 11.5-1.914-1.914A2 2 0 0 1 19 8.172V7l-2.26-2.26a6 6 0 0 0-4.202-1.756L9 2.96l-.92.53A2 2 0 0 0 8.66 6.6l.96.55a2 2 0 0 1 1 1.71v1.09l-1.36 1.36a1 1 0 1 0 3 3l1.36-1.36h1.09a2 2 0 0 1 1.71 1l.55.96a2 2 0 0 0 3.11.38L21.5 11.5Z"/></svg> Blindaje: +{$warcards_bonos.blindaje}%</span>
      <span class="w3d-eq-chip"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Doble ataque: {$warcards_bonos.doble_prob}%</span>
    </div>
    <p class="w3d-note">
      Las cartas equipadas suman su bono al bonus WAR de tu bando en la próxima batalla
      (junto a los potenciadores y el Cofre de Alianza), sin superar el tope de {$warcards_tope}%.
      La carta de doble ataque activa una probabilidad de golpe doble en la primera ronda (máximo 10%).
    </p>
  </div>

  <!-- ══════════ COLECCION ══════════ -->
  {if empty($warcards_cards)}
  <div class="w3d-panel">
    <p class="w3d-note">
      Todavía no tienes cartas. Se consiguen al terminar guerras WAR (con temporada activa),
      abriendo contenedores y reclamando recompensas del Pase de Batalla.
    </p>
  </div>
  {else}

  {foreach $warcards_tipos as $tipoActual}
    {capture assign=tituloTipo}{if $tipoActual == 'ataque'}Ataque{elseif $tipoActual == 'defensa'}Defensa{elseif $tipoActual == 'blindaje'}Blindaje{else}Doble ataque{/if}{/capture}
    <div class="w3d-panel">
      <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg> {$tituloTipo}</h3>
      <div class="w3d-cards-grid">
        {foreach $warcards_cards as $c}
        {if $c.tipo == $tipoActual}
        <div class="w3d-card{if !$c.desbloqueada} locked{/if}{if $c.equipada} equipped{/if}">
          <img src="{$c.imagen_url}" alt="{$c.nombre}">
          <div class="nm">{$c.nombre}</div>
          <div class="cp">Código: <b>{$c.codigo}</b> · Rango {$c.rango}</div>
          <div class="cp">Copias: <b>{$c.copias}</b> / {$c.copias_desbloqueo}</div>
          <div class="cp">Bono: <b>+{$c.bono_total}%</b> · Nivel {$c.nivel}</div>
          {if $c.desbloqueada}
            <div class="cp" style="color:#b6ffdb">{if $c.equipada}<svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="currentColor"/></svg> EQUIPADA{else}Desbloqueada{/if}</div>
          {elseif $c.falta > 0}
            <div class="cp">Faltan <b>{$c.falta}</b> copias para desbloquear</div>
          {/if}
          {if $c.puede_desbloquear}
          <form method="post" action="game.php?page=warcards&amp;mode=desbloquear">
            <input type="hidden" name="carta_id" value="{$c.carta_id}">
            <button class="w3d-btn small gold" style="width:100%"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 9.9-1"/></svg> Desbloquear</button>
          </form>
          {/if}
          {if $c.desbloqueada}
            {if $c.puede_subir}
            <form method="post" action="game.php?page=warcards&amp;mode=subir">
              <input type="hidden" name="carta_id" value="{$c.carta_id}">
              <button class="w3d-btn small" style="width:100%"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 7-7 7 7"/><path d="M12 19V5"/></svg> Subir nivel ({$c.coste_subir} copias)</button>
            </form>
            {/if}
            {if $c.equipada}
            <form method="post" action="game.php?page=warcards&amp;mode=desequipar">
              <input type="hidden" name="carta_id" value="{$c.carta_id}">
              <button class="w3d-btn small danger" style="width:100%"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg> Desequipar</button>
            </form>
            {else}
            <form method="post" action="game.php?page=warcards&amp;mode=equipar">
              <input type="hidden" name="carta_id" value="{$c.carta_id}">
              <button class="w3d-btn small violet" style="width:100%"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg> Equipar</button>
            </form>
            {/if}
          {/if}
        </div>
        {/if}
        {/foreach}
      </div>
    </div>
  {/foreach}
  {/if}
</div>
{/block}
