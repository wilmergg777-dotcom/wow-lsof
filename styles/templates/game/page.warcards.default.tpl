{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <!-- ══════════ BARRA SUPERIOR ══════════ -->
  <div class="w3d-season">
    <h1><i class="fas fa-star"></i> Cartas de Héroe WAR</h1>
    <span class="w3d-chip cyan"><i class="fas fa-chart-line"></i> Tope de bonos: <b>{$warcards_tope}%</b></span>
    <a class="w3d-btn small" href="game.php?page=war"><i class="fas fa-crosshairs"></i> Guerra WAR</a>
    <a class="w3d-btn small violet" href="game.php?page=warmerchant"><i class="fas fa-exchange-alt"></i> Comerciante</a>
    <a class="w3d-btn small gold" href="game.php?page=warshop"><i class="fas fa-shopping-cart"></i> Tienda</a>
  </div>

  {if $warcards_ok}<div class="w3d-msg ok"><i class="fas fa-check-circle"></i> {$warcards_ok}</div>{/if}
  {if $warcards_err}<div class="w3d-msg err"><i class="fas fa-exclamation-circle"></i> {$warcards_err}</div>{/if}

  <!-- ══════════ CARTAS EQUIPADAS ══════════ -->
  <div class="w3d-panel violet">
    <h3><i class="fas fa-bolt"></i> Cartas equipadas (1 por tipo, máximo 4)</h3>
    <div class="w3d-eq-strip">
      <span class="w3d-eq-chip"><i class="fas fa-fist-raised"></i> Ataque: +{$warcards_bonos.ataque}%</span>
      <span class="w3d-eq-chip"><i class="fas fa-shield-alt"></i> Defensa: +{$warcards_bonos.defensa}%</span>
      <span class="w3d-eq-chip"><i class="fas fa-hammer"></i> Blindaje: +{$warcards_bonos.blindaje}%</span>
      <span class="w3d-eq-chip"><i class="fas fa-bolt"></i> Doble ataque: {$warcards_bonos.doble_prob}%</span>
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
      <h3><i class="fas fa-layer-group"></i> {$tituloTipo}</h3>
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
            <div class="cp" style="color:#b6ffdb">{if $c.equipada}● EQUIPADA{else}Desbloqueada{/if}</div>
          {elseif $c.falta > 0}
            <div class="cp">Faltan <b>{$c.falta}</b> copias para desbloquear</div>
          {/if}
          {if $c.puede_desbloquear}
          <form method="post" action="game.php?page=warcards&amp;mode=desbloquear">
            <input type="hidden" name="carta_id" value="{$c.carta_id}">
            <button class="w3d-btn small gold" style="width:100%"><i class="fas fa-unlock"></i> Desbloquear</button>
          </form>
          {/if}
          {if $c.desbloqueada}
            {if $c.puede_subir}
            <form method="post" action="game.php?page=warcards&amp;mode=subir">
              <input type="hidden" name="carta_id" value="{$c.carta_id}">
              <button class="w3d-btn small" style="width:100%"><i class="fas fa-arrow-up"></i> Subir nivel ({$c.coste_subir} copias)</button>
            </form>
            {/if}
            {if $c.equipada}
            <form method="post" action="game.php?page=warcards&amp;mode=desequipar">
              <input type="hidden" name="carta_id" value="{$c.carta_id}">
              <button class="w3d-btn small danger" style="width:100%"><i class="fas fa-times"></i> Desequipar</button>
            </form>
            {else}
            <form method="post" action="game.php?page=warcards&amp;mode=equipar">
              <input type="hidden" name="carta_id" value="{$c.carta_id}">
              <button class="w3d-btn small violet" style="width:100%"><i class="fas fa-check"></i> Equipar</button>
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
