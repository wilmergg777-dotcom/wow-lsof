{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <!-- ══════════ BARRA SUPERIOR ══════════ -->
  <div class="w3d-season">
    <h1><i class="fas fa-exchange-alt"></i> Comerciante de Cartas</h1>
    <span class="w3d-chip gold"><i class="fas fa-coins"></i> Saldo: <b>{$merchant_saldo}</b> Monedas</span>
    <span class="w3d-chip cyan"><i class="fas fa-hourglass-half"></i> Canjes hoy: <b>{$merchant_restantes}</b> / {$merchant_daily}</span>
    <a class="w3d-btn small" href="game.php?page=warcards"><i class="fas fa-star"></i> Cartas</a>
    <a class="w3d-btn small violet" href="game.php?page=war"><i class="fas fa-crosshairs"></i> Guerra WAR</a>
  </div>

  {if $merchant_ok}<div class="w3d-msg ok"><i class="fas fa-check-circle"></i> {$merchant_ok}</div>{/if}
  {if $merchant_err}<div class="w3d-msg err"><i class="fas fa-exclamation-circle"></i> {$merchant_err}</div>{/if}

  <!-- ══════════ REGLAS ══════════ -->
  <div class="w3d-panel">
    <h3><i class="fas fa-handshake"></i> Reglas del intercambio</h3>
    <p class="w3d-note">
      Entrega <b>{$merchant_copias} copias del mismo rango</b> + <b>{$merchant_fee} Monedas de Guerra</b>
      y recibe <b>1 copia del rango superior</b> de la misma carta (mismo tipo). El rango 5 (Mítico)
      es el máximo y no se puede mejorar. Límite diario: {$merchant_daily} canjes por jugador.
    </p>
  </div>

  <!-- ══════════ CARTAS CANJEABLES ══════════ -->
  {if empty($merchant_cards)}
  <div class="w3d-panel">
    <p class="w3d-note">
      No tienes cartas con {$merchant_copias} o más copias ahora mismo. Consigue copias en las
      guerras WAR, en los contenedores y en el Pase de Batalla.
    </p>
  </div>
  {else}
  <div class="w3d-panel violet">
    <h3><i class="fas fa-layer-group"></i> Canjes disponibles</h3>
    <div class="w3d-scroll">
      <table class="w3d-table">
        <thead>
          <tr>
            <th>Carta</th><th>Código</th><th>Rango</th><th>Copias</th><th>Coste</th><th>Recibes</th><th></th>
          </tr>
        </thead>
        <tbody>
          {foreach $merchant_cards as $c}
          <tr>
            <td><img src="{$c.imagen_url}" alt="{$c.nombre}" style="width:38px;vertical-align:middle"> {$c.nombre}</td>
            <td>{$c.codigo}</td>
            <td>{$c.rango}</td>
            <td><b>{$c.copias}</b></td>
            <td>{$merchant_copias} copias + {$merchant_fee} <i class="fas fa-coins"></i></td>
            <td>1 copia rango {$c.rango + 1}</td>
            <td>
              {if $merchant_restantes > 0}
              <form method="post" action="game.php?page=warmerchant&amp;mode=canjear">
                <input type="hidden" name="carta_id" value="{$c.carta_id}">
                <button class="w3d-btn small gold"><i class="fas fa-exchange-alt"></i> Canjear</button>
              </form>
              {else}
              <span class="w3d-chip off">Límite diario</span>
              {/if}
            </td>
          </tr>
          {/foreach}
        </tbody>
      </table>
    </div>
  </div>
  {/if}
</div>
{/block}
