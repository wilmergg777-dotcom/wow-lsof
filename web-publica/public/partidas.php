<?php
/**
 * MC4 — Web pública · Partidas en vivo
 * Lista completa con auto-refresco cada 10 s (estilo Battlelog / servidor browser).
 */

require_once __DIR__ . '/../includes/funciones.php';
$db  = db();
mantenimiento_rapido();

$titulo = 'Partidas en vivo · MC4';
$activa = 'partidas';
require __DIR__ . '/../includes/cabecera.php';
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">SERVIDOR PRIVADO MC4</p>
    <h1>PARTIDAS <span class="acento">EN VIVO</span></h1>
    <p class="nota">La lista se actualiza sola cada 10 segundos.</p>
  </div>
  <div class="live"><span class="punto verde"></span>EN DIRECTO</div>
</section>

<div class="filtros">
  <input id="filtro" type="text" placeholder="Filtrar por mapa, modo o nombre…" autocomplete="off">
  <span class="nota" id="contador-partidas"></span>
</div>

<section class="bloque">
  <?php $partidas = partidas_en_curso($db, 100); ?>
  <div id="lista-partidas" class="lista-partidas" data-total="<?= count($partidas) ?>">
    <?php if (!$partidas): ?>
      <div class="vacio">
        No hay partidas en curso ahora mismo.<br>
        Entra al juego y empieza una: aparecerá aquí al momento.
      </div>
    <?php else: ?>
      <?php foreach ($partidas as $p) echo tarjeta_partida($p); ?>
    <?php endif; ?>
  </div>
</section>

<section class="bloque">
  <h2 class="titulo-seccion">HISTORIAL <span class="acento">RECIENTE</span></h2>
  <?php
  $st = $db->prepare(
      "SELECT nombre, mapa, modo, jugadores, max_jugadores, iniciada, actualizada
       FROM partidas WHERE estado = 'finalizada'
       ORDER BY actualizada DESC LIMIT 10"
  );
  $st->execute();
  $historial = $st->fetchAll();
  ?>
  <?php if (!$historial): ?>
    <div class="vacio">Todavía no hay partidas terminadas en el historial.</div>
  <?php else: ?>
    <table class="tabla">
      <thead><tr><th>Partida</th><th>Mapa</th><th>Modo</th><th>Jugadores</th><th>Empezó</th><th>Terminó</th></tr></thead>
      <tbody>
      <?php foreach ($historial as $h): ?>
        <tr>
          <td><?= limpiar($h['nombre'] ?: 'Partida sin nombre') ?></td>
          <td><?= limpiar($h['mapa']) ?></td>
          <td><?= limpiar($h['modo']) ?></td>
          <td><?= (int) $h['jugadores'] ?>/<?= (int) $h['max_jugadores'] ?></td>
          <td><?= hace_cuanto($h['iniciada']) ?></td>
          <td><?= hace_cuanto($h['actualizada']) ?></td>
        </tr>
      <?php endforeach; ?>
      </tbody>
    </table>
  <?php endif; ?>
</section>

<?php

function tarjeta_partida(array $p): string
{
    $max  = max(1, (int) $p['max_jugadores']);
    $ocup = min(100, (int) round(100 * (int) $p['jugadores'] / $max));
    ob_start(); ?>
    <article class="partida" data-buscar="<?= limpiar(strtolower(($p['nombre'] ?: '') . ' ' . $p['mapa'] . ' ' . $p['modo'])) ?>">
      <div class="partida-mapa"><?= limpiar($p['mapa'] ?: 'MAPA') ?></div>
      <div class="partida-info">
        <h3><?= limpiar($p['nombre'] ?: 'Partida sin nombre') ?></h3>
        <p class="nota"><?= limpiar($p['modo'] ?: 'modo libre') ?> · empezó <?= hace_cuanto($p['iniciada']) ?> · actividad <?= hace_cuanto($p['actualizada']) ?></p>
        <div class="barra-jugadores"><span style="width:<?= $ocup ?>%"></span></div>
      </div>
      <div class="partida-jugadores">
        <p class="cifra"><?= (int) $p['jugadores'] ?><span class="dim">/<?= $max ?></span></p>
        <p class="nota">JUGADORES</p>
      </div>
    </article>
    <?php return ob_get_clean();
}
require __DIR__ . '/../includes/pie.php';
