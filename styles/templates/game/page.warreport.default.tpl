{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <!-- ══════════ BARRA SUPERIOR ══════════ -->
  <div class="w3d-season">
    <h1><i class="fas fa-film"></i> Reporte de Batalla 3D</h1>
    {if $wrep_battle.resultado_final == 'victoria_atacante'}
      <span class="w3d-chip on">VICTORIA {$wrep_battle.atacante_nombre}</span>
    {elseif $wrep_battle.resultado_final == 'victoria_defensor'}
      <span class="w3d-chip on">VICTORIA {$wrep_battle.defensor_nombre}</span>
    {else}
      <span class="w3d-chip paused">EMPATE</span>
    {/if}
    <a class="w3d-btn small" href="game.php?page=war&amp;tab=historial"><i class="fas fa-history"></i> Historial</a>
    <a class="w3d-btn small violet" href="game.php?page=war"><i class="fas fa-crosshairs"></i> Guerra WAR</a>
  </div>

  <!-- ══════════ ARENA 3D ══════════ -->
  <div class="w3d-arena">
    <div class="w3d-arena-side">
      <img class="w3d-emblem" src="{$wrep_emb_atk}" alt="{$wrep_battle.atacante_nombre}">
      <div class="w3d-name">{$wrep_battle.atacante_nombre}</div>
      <div class="w3d-chip gold">{$wrep_totA.puntos} Puntos War</div>
      <div class="w3d-bar"><i style="width:{$wrep_pctA}%"></i></div>
    </div>
    <div class="w3d-vs">VS</div>
    <div class="w3d-arena-side">
      <img class="w3d-emblem" src="{$wrep_emb_def}" alt="{$wrep_battle.defensor_nombre}">
      <div class="w3d-name">{$wrep_battle.defensor_nombre}</div>
      <div class="w3d-chip gold">{$wrep_totD.puntos} Puntos War</div>
      <div class="w3d-bar d"><i style="width:{$wrep_pctD}%"></i></div>
    </div>
  </div>

  {if $wrep_clima}
  <div class="w3d-panel">
    <h3><i class="fas fa-cloud-sun"></i> Clima de la batalla</h3>
    <p class="w3d-note">{$wrep_clima.nombre}{if $wrep_clima.descripcion} — {$wrep_clima.descripcion}{/if}</p>
  </div>
  {/if}

  <!-- ══════════ BONOS WAR ══════════ -->
  <div class="w3d-panel">
    <h3><i class="fas fa-bolt"></i> Bonos WAR aplicados (tope {$wrep_warA.tope}%)</h3>
    <div class="w3d-eq-strip">
      <span class="w3d-eq-chip">Atacante — Cartas+Pots: +{$wrep_warA.ataque}% ataque / +{$wrep_warA.defensa}% defensa / Doble: {$wrep_warA.doble_prob}%</span>
      <span class="w3d-eq-chip">Defensor — Cartas+Pots: +{$wrep_warD.ataque}% ataque / +{$wrep_warD.defensa}% defensa / Doble: {$wrep_warD.doble_prob}%</span>
    </div>
    <p class="w3d-note">Incluye las cartas equipadas de cada participante, los potenciadores de ataque y el Cofre de Alianza de cada bando. El doble ataque solo puede activarse en la primera ronda.</p>
  </div>

  <!-- ══════════ TABLA GENERAL ATACANTE ══════════ -->
  <div class="w3d-panel">
    <h3><i class="fas fa-users"></i> Tabla general — {$wrep_battle.atacante_nombre}</h3>
    <div class="w3d-scroll">
      <table class="w3d-table">
        <thead><tr><th>Jugador</th><th>Peso aporte</th><th>Puntos War</th><th>Monedas</th><th>Cofres</th><th>Carta</th></tr></thead>
        <tbody>
          {foreach $wrep_rowsA as $r}
          <tr>
            <td>{$r.username}</td>
            <td>{$r.peso}</td>
            <td><b>{$r.puntos}</b></td>
            <td>{$r.monedas}</td>
            <td>{$r.cofres}</td>
            <td>{if $r.carta}{$r.carta}{else}&mdash;{/if}</td>
          </tr>
          {/foreach}
          {if empty($wrep_rowsA)}
          <tr><td colspan="6">Sin participantes registrados.</td></tr>
          {/if}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ══════════ TABLA GENERAL DEFENSOR ══════════ -->
  <div class="w3d-panel violet">
    <h3><i class="fas fa-users"></i> Tabla general — {$wrep_battle.defensor_nombre}</h3>
    <div class="w3d-scroll">
      <table class="w3d-table">
        <thead><tr><th>Jugador</th><th>Peso aporte</th><th>Puntos War</th><th>Monedas</th><th>Cofres</th><th>Carta</th></tr></thead>
        <tbody>
          {foreach $wrep_rowsD as $r}
          <tr>
            <td>{$r.username}</td>
            <td>{$r.peso}</td>
            <td><b>{$r.puntos}</b></td>
            <td>{$r.monedas}</td>
            <td>{$r.cofres}</td>
            <td>{if $r.carta}{$r.carta}{else}&mdash;{/if}</td>
          </tr>
          {/foreach}
          {if empty($wrep_rowsD)}
          <tr><td colspan="6">Sin participantes registrados.</td></tr>
          {/if}
        </tbody>
      </table>
    </div>
  </div>

  <!-- ══════════ RONDAS ══════════ -->
  {if !empty($wrep_rondas)}
  <div class="w3d-panel">
    <h3><i class="fas fa-crosshairs"></i> Desarrollo de la batalla</h3>
    <div class="w3d-scroll">
      <table class="w3d-table">
        <thead><tr><th>Ronda</th><th>Poder atacante</th><th>Poder defensor</th><th>Doble ataque</th></tr></thead>
        <tbody>
          {foreach $wrep_rondas as $r}
          <tr>
            <td>{$r.ronda}</td>
            <td>{$r.poderA}</td>
            <td>{$r.poderD}</td>
            <td>
              {if !empty($r.dobleA)}<span class="w3d-chip gold">Atacante</span>{/if}
              {if !empty($r.dobleD)}<span class="w3d-chip violet">Defensor</span>{/if}
              {if empty($r.dobleA) && empty($r.dobleD)}&mdash;{/if}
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
