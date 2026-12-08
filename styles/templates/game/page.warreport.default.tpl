{block name="content"}
<link rel="stylesheet" href="styles/theme/gow/war/war3d.css">

<div class="war3d-wrap">
  <div class="war3d-bg"></div>

  <!-- ══════════ BARRA SUPERIOR ══════════ -->
  <div class="w3d-season">
    <h1><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="M7 4v16"/><path d="M17 4v16"/><path d="M2 9h5"/><path d="M2 15h5"/><path d="M17 9h5"/><path d="M17 15h5"/></svg> Reporte de Batalla 3D</h1>
    {if $wrep_battle.resultado_final == 'victoria_atacante'}
      <span class="w3d-chip on">VICTORIA {$wrep_battle.atacante_nombre}</span>
    {elseif $wrep_battle.resultado_final == 'victoria_defensor'}
      <span class="w3d-chip on">VICTORIA {$wrep_battle.defensor_nombre}</span>
    {else}
      <span class="w3d-chip paused">EMPATE</span>
    {/if}
    <a class="w3d-btn small" href="game.php?page=war&amp;tab=historial"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg> Historial</a>
    <a class="w3d-btn small violet" href="game.php?page=war"><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Guerra WAR</a>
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
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="M20 12h2"/><path d="m19.07 4.93-1.41 1.41"/><path d="M15.947 12.65a4 4 0 0 0-5.925-4.293"/><path d="M13 22a7 7 0 0 0-7-7"/><path d="M5 16a7 7 0 0 0 7 7"/></svg> Clima de la batalla</h3>
    <p class="w3d-note">{$wrep_clima.nombre}{if $wrep_clima.descripcion} — {$wrep_clima.descripcion}{/if}</p>
  </div>
  {/if}

  <!-- ══════════ BONOS WAR ══════════ -->
  <div class="w3d-panel">
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 L3 14 h9 l-1 8 10-12 h-9 z"/></svg> Bonos WAR aplicados (tope {$wrep_warA.tope}%)</h3>
    <div class="w3d-eq-strip">
      <span class="w3d-eq-chip">Atacante — Cartas+Pots: +{$wrep_warA.ataque}% ataque / +{$wrep_warA.defensa}% defensa / Doble: {$wrep_warA.doble_prob}%</span>
      <span class="w3d-eq-chip">Defensor — Cartas+Pots: +{$wrep_warD.ataque}% ataque / +{$wrep_warD.defensa}% defensa / Doble: {$wrep_warD.doble_prob}%</span>
    </div>
    <p class="w3d-note">Incluye las cartas equipadas de cada participante, los potenciadores de ataque y el Cofre de Alianza de cada bando. El doble ataque solo puede activarse en la primera ronda.</p>
  </div>

  <!-- ══════════ TABLA GENERAL ATACANTE ══════════ -->
  <div class="w3d-panel">
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg> Tabla general — {$wrep_battle.atacante_nombre}</h3>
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
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg> Tabla general — {$wrep_battle.defensor_nombre}</h3>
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
    <h3><svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><line x1="22" y1="12" x2="18" y2="12"/><line x1="6" y1="12" x2="2" y2="12"/><line x1="12" y1="6" x2="12" y2="2"/><line x1="12" y1="22" x2="12" y2="18"/></svg> Desarrollo de la batalla</h3>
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
