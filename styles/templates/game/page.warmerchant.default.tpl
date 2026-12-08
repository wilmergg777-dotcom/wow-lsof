{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <!-- ══════════ BARRA SUPERIOR ══════════ -->
  <div class="w3d-season">
    <h1><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/></svg> Comerciante de Cartas</h1>
    <span class="w3d-chip gold"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/></svg> Saldo: <b>{$merchant_saldo}</b> Monedas</span>
    <span class="w3d-chip cyan"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 22h14"/><path d="M5 2h14"/><path d="M17 22v-4.17a2 2 0 0 0-.59-1.42L12 12l-4.41 4.41A2 2 0 0 0 7 17.83V22"/><path d="M7 2v4.17a2 2 0 0 0 .59 1.42L12 12l4.41-4.41A2 2 0 0 0 17 6.17V2"/></svg> Canjes hoy: <b>{$merchant_restantes}</b> / {$merchant_daily}</span>
    <a class="w3d-btn small" href="game.php?page=warcards"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87L18.18 21 12 17.77 5.82 21 7 14.14 2 9.27l6.91-1.01L12 2z"/></svg> Cartas</a>
    <a class="w3d-btn small violet" href="game.php?page=war"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Guerra WAR</a>
  </div>

  {if $merchant_ok}<div class="w3d-msg ok"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg> {$merchant_ok}</div>{/if}
  {if $merchant_err}<div class="w3d-msg err"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg> {$merchant_err}</div>{/if}

  <!-- ══════════ REGLAS ══════════ -->
  <div class="w3d-panel">
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.88-3.88a3 3 0 0 0-4.24 0l-.88.88a1 1 0 1 1-3-3l2.81-2.81a5.79 5.79 0 0 1 7.06-.87l.47.28a2 2 0 0 0 1.42.25L20 4"/><path d="m21 3 1 1h-2.5"/><path d="m3 1 6 6"/></svg> Reglas del intercambio</h3>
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
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg> Canjes disponibles</h3>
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
            <td>{$merchant_copias} copias + {$merchant_fee} <svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/></svg></td>
            <td>1 copia rango {$c.rango + 1}</td>
            <td>
              {if $merchant_restantes > 0}
              <form method="post" action="game.php?page=warmerchant&amp;mode=canjear">
                <input type="hidden" name="carta_id" value="{$c.carta_id}">
                <button class="w3d-btn small gold"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/></svg> Canjear</button>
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
