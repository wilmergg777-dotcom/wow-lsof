<?php
/**
 * MC4 — Web pública · Jugadores
 * Listado de cuentas registradas con sus estadísticas (ranking por bajas).
 */

require_once __DIR__ . '/boot.php';
$db = db();
$jugadores = cuentas_ranking($db, 200);

$titulo = 'Jugadores · MC4';
$activa = 'jugadores';
require mc4_includes('cabecera.php');
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">COMUNIDAD DEL SERVIDOR</p>
    <h1>JUGADORES <span class="acento">REGISTRADOS</span></h1>
    <p class="nota"><?= count($jugadores) ?> cuentas · ordenadas por bajas</p>
  </div>
</section>

<section class="bloque">
  <?php if (!$jugadores): ?>
    <div class="vacio">
      Aún no hay jugadores registrados.<br>
      Crea la primera cuenta en <a class="enlace" href="registro.php">registro.php</a>.
    </div>
  <?php else: ?>
    <div class="contenedor-tabla">
      <table class="tabla">
        <thead>
          <tr><th>#</th><th>Jugador</th><th>Bajas</th><th>Muertes</th><th>K/D</th>
              <th>Partidas</th><th>Último acceso</th><th>Se unió</th></tr>
        </thead>
        <tbody>
        <?php foreach ($jugadores as $i => $j): ?>
          <tr>
            <td class="dim"><?= $i + 1 ?></td>
            <td><span class="jugador-chip con-avatar"><?= avatar_img($j['avatar'] ?? null, (string) $j['usuario']) ?><?= limpiar($j['usuario']) ?></span></td>
            <td><?= (int) $j['bajas'] ?></td>
            <td><?= (int) $j['muertes'] ?></td>
            <td><?= kd((float) $j['bajas'], (float) $j['muertes']) ?></td>
            <td><?= (int) $j['partidas_jugadas'] ?></td>
            <td><?= hace_cuanto($j['ultimo_acceso']) ?></td>
            <td><?= hace_cuanto($j['creado']) ?></td>
          </tr>
        <?php endforeach; ?>
        </tbody>
      </table>
    </div>
  <?php endif; ?>
</section>

<?php require mc4_includes('pie.php');
