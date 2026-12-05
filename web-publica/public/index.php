<?php
/**
 * MC4 — Web pública · Inicio
 * Estado del servidor + resumen de partidas en vivo + cómo conectarse.
 */

require_once __DIR__ . '/boot.php';
$db     = db();
mantenimiento_rapido();
$estado = estado_servidor($db);
$partidas = partidas_en_curso($db, 4);

$jugadores_conectados = (int) ($estado['jugadores']['valor'] ?? 0);
$agente_ultimo        = $estado['jugadores']['actualizada'] ?? null;
$agente_vivo          = $agente_ultimo && (time() - strtotime($agente_ultimo)) < 90;
$salas = [];
if (!empty($estado['salas']['valor'])) {
    $salas = json_decode($estado['salas']['valor'], true) ?: [];
}

$titulo = 'MC4 · Servidor privado — Inicio';
$activa = '';
require mc4_includes('cabecera.php');
?>

<section class="hero">
  <p class="hero-antetitulo">MODERN COMBAT 4: ZERO HOUR · MULTIJUGADOR</p>
  <h1>Servidor privado <span class="acento">MC4</span></h1>
  <p class="hero-texto">
    Partidas en línea con jugadores de la comunidad, sin servidores oficiales de Gameloft.
    Crea tu cuenta aquí mismo, entra con ella desde la APK del juego y juega.
  </p>
  <div class="hero-botones">
    <?php if ($cuenta): ?>
      <a class="btn btn-grande" href="partidas.php">VER PARTIDAS EN VIVO</a>
      <a class="btn btn-grande btn-vacio" href="perfil.php">MI PERFIL</a>
      <?php if (($cuenta['rol'] ?? '') === 'admin'): ?>
        <a class="btn btn-grande btn-admin" href="servidor.php">PANEL ADMIN</a>
      <?php endif; ?>
    <?php else: ?>
      <a class="btn btn-grande" href="registro.php">CREAR CUENTA GRATIS</a>
      <a class="btn btn-grande btn-vacio" href="login.php">YA TENGO CUENTA</a>
    <?php endif; ?>
  </div>
</section>

<section class="tarjetas-estado">
  <div class="tarjeta-estado">
    <h3>SERVIDOR <span class="punto <?= $agente_vivo ? 'verde' : 'rojo' ?>"></span></h3>
    <p class="dato-grande"><?= $agente_vivo ? 'EN LÍNEA' : 'SIN DATOS' ?></p>
    <p class="nota">Agente del servidor: <?= hace_cuanto($agente_ultimo) ?></p>
  </div>
  <div class="tarjeta-estado">
    <h3>JUGADORES CONECTADOS</h3>
    <p class="dato-grande"><?= $jugadores_conectados ?></p>
    <p class="nota">detectados en la red del servidor</p>
  </div>
  <div class="tarjeta-estado">
    <h3>PARTIDAS EN CURSO</h3>
    <p class="dato-grande"><?= count($partidas) ?></p>
    <p class="nota"><a href="partidas.php">ver todas →</a></p>
  </div>
  <div class="tarjeta-estado">
    <h3>SALAS ACTIVAS</h3>
    <p class="dato-grande"><?= count($salas) ?></p>
    <p class="nota"><?= $salas ? limpiar(implode(' · ', array_column($salas, 'nombre'))) : 'ninguna ahora mismo' ?></p>
  </div>
</section>

<section class="bloque">
  <h2 class="titulo-seccion">PARTIDAS <span class="acento">EN CURSO</span>
    <span class="live"><span class="punto verde"></span>EN DIRECTO</span></h2>

  <?php if (!$partidas): ?>
    <div class="vacio">
      No hay partidas en curso ahora mismo.<br>
      Cuando alguien empiece una, aparecerá aquí al instante.
    </div>
  <?php else: ?>
    <div id="lista-partidas" class="lista-partidas">
      <?php foreach ($partidas as $p) echo tarjeta_partida($p); ?>
    </div>
  <?php endif; ?>
</section>

<section class="bloque dos-columnas">
  <div>
    <h2 class="titulo-seccion">CÓMO <span class="acento">ENTRAR</span></h2>
    <ol class="pasos">
      <li><strong>Crea tu cuenta</strong> aquí en la web (usuario y contraseña).</li>
      <li><strong>Descarga la APK</strong> del servidor (27,5 MB) y las dos OBB del juego
        (main.1100 y patch.12222, ~2 GB) que están en la misma carpeta
        <a href="<?= limpiar($cfg['url_apk']) ?>" class="enlace">astroio.duckdns.org/de/</a> —
        desinstala antes el MC4 original si lo tienes.</li>
      <li><strong>Abre el juego</strong> e inicia sesión con tu usuario y contraseña
        de esta web cuando la APK lo pida.</li>
      <li><strong>Juega en red:</strong> tu partida aparecerá en la lista de
        <a class="enlace" href="partidas.php">partidas en vivo</a>.</li>
    </ol>
    <p class="nota">El acceso con la cuenta de esta web es <strong>obligatorio</strong>:
      la APK no deja entrar si los credenciales no coinciden. Si tu cuenta da
      problemas, escríbelo en el <a class="enlace" href="chat.php">chat</a>.
      Las OBB se copian en <code>Android/obb/com.gameloft.android.ANMP.GloftM4HM/</code>.</p>
  </div>
  <div>
    <h2 class="titulo-seccion">ÚLTIMAS <span class="acento">CUENTAS</span></h2>
    <?php
    $st = $db->prepare('SELECT usuario, creado FROM cuentas WHERE estado = "activo" ORDER BY creado DESC LIMIT 6');
    $st->execute();
    $recientes = $st->fetchAll();
    ?>
    <?php if (!$recientes): ?>
      <div class="vacio">Aún no hay jugadores registrados. ¡Sé el primero!</div>
    <?php else: ?>
      <ul class="lista-simple">
        <?php foreach ($recientes as $r): ?>
          <li><span class="jugador-chip"><?= limpiar($r['usuario']) ?></span>
              <span class="nota">se unió <?= hace_cuanto($r['creado']) ?></span></li>
        <?php endforeach; ?>
      </ul>
    <?php endif; ?>
  </div>
</section>

<?php

function tarjeta_partida(array $p): string
{
    $max      = max(1, (int) $p['max_jugadores']);
    $ocup     = min(100, (int) round(100 * (int) $p['jugadores'] / $max));
    $actualizada = hace_cuanto($p['actualizada']);
    ob_start(); ?>
    <article class="partida">
      <div class="partida-mapa"><?= limpiar($p['mapa'] ?: 'MAPA') ?></div>
      <div class="partida-info">
        <h3><?= limpiar($p['nombre'] ?: 'Partida sin nombre') ?></h3>
        <p class="nota"><?= limpiar($p['modo'] ?: 'modo libre') ?> · <?= $actualizada ?></p>
        <div class="barra-jugadores"><span style="width:<?= $ocup ?>%"></span></div>
      </div>
      <div class="partida-jugadores">
        <p class="cifra"><?= (int) $p['jugadores'] ?><span class="dim">/<?= $max ?></span></p>
        <p class="nota">JUGADORES</p>
      </div>
    </article>
    <?php return ob_get_clean();
}
require mc4_includes('pie.php');
