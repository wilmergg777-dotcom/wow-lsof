<?php
/**
 * MC4 — Web pública · Perfil de la cuenta conectada
 */

require_once __DIR__ . '/../includes/funciones.php';
$cuenta = exigir_cuenta();
$db     = db();

// ¿tiene sesiones de API (tokens de la APK) activas?
$st = $db->prepare('SELECT COUNT(*) FROM sesiones_api WHERE cuenta_id = ? AND expira > NOW()');
$st->execute([$cuenta['id']]);
$tokens_activos = (int) $st->fetchColumn();

// últimas partidas en las que estuvo (por reporte del servidor)
$st = $db->prepare(
    "SELECT nombre, mapa, modo FROM partidas
     WHERE FIND_IN_SET(?, jugadores_lista) > 0 AND estado = 'en_curso'
     ORDER BY actualizada DESC LIMIT 5"
);
$st->execute([$cuenta['usuario']]);
$mis_partidas = $st->fetchAll();

$titulo = 'Perfil · ' . $cuenta['usuario'];
require __DIR__ . '/../includes/cabecera.php';
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">CUENTA DE JUGADOR</p>
    <h1><span class="jugador-chip grande"><?= limpiar($cuenta['usuario']) ?></span></h1>
    <p class="nota">Miembro desde <?= hace_cuanto($cuenta['creado']) ?> ·
      último acceso <?= hace_cuanto($cuenta['ultimo_acceso']) ?></p>
  </div>
  <a class="btn btn-mini btn-vacio" href="logout.php">SALIR</a>
</section>

<section class="tarjetas-estado">
  <div class="tarjeta-estado"><h3>PARTIDAS JUGADAS</h3><p class="dato-grande"><?= (int) $cuenta['partidas_jugadas'] ?></p></div>
  <div class="tarjeta-estado"><h3>BAJAS</h3><p class="dato-grande"><?= (int) $cuenta['bajas'] ?></p></div>
  <div class="tarjeta-estado"><h3>MUERTES</h3><p class="dato-grande"><?= (int) $cuenta['muertes'] ?></p></div>
  <div class="tarjeta-estado"><h3>K / D</h3><p class="dato-grande"><?= kd((float) $cuenta['bajas'], (float) $cuenta['muertes']) ?></p></div>
</section>

<?php if (($cuenta['rol'] ?? 'jugador') === 'admin'): ?>
<section class="bloque">
  <h2 class="titulo-seccion">ADMINISTRACIÓN DEL <span class="acento">SERVIDOR</span></h2>
  <p>Tu cuenta tiene rol de <strong>administrador</strong>: la parte admin vive aquí
     dentro, en esta misma web. Todo se guarda en la misma base de datos (SQL):</p>
  <div class="hero-botones">
    <a class="btn btn-grande" href="servidor.php">ABRIR WEB DEL SERVIDOR</a>
    <a class="btn btn-grande btn-vacio" href="admin.php">GESTIONAR CUENTAS</a>
  </div>
  <p class="nota">El rol se guarda en la tabla <code>cuentas</code> (columna <code>rol</code>).
     También puedes ponérselo a alguien con phpMyAdmin:
     <code>UPDATE cuentas SET rol='admin' WHERE usuario='TUUSUARIO';</code></p>
</section>
<?php endif; ?>

<section class="bloque dos-columnas">
  <div>
    <h2 class="titulo-seccion">ENTRAR EN EL <span class="acento">JUEGO</span></h2>
    <p>Usa en la APK exactamente estos datos cuando el juego pida sesión:</p>
    <div class="credenciales">
      <p><span class="nota">USUARIO</span><br><code><?= limpiar($cuenta['usuario']) ?></code></p>
      <p><span class="nota">CONTRASEÑA</span><br><code>•••••••••• (la de esta web)</code></p>
    </div>
    <p class="nota">Sesiones de juego activas con tu cuenta: <strong><?= $tokens_activos ?></strong>.
      Las cuentas se crean solo aquí en la web pública.</p>
  </div>
  <div>
    <h2 class="titulo-seccion">MIS PARTIDAS <span class="acento">ACTUALES</span></h2>
    <?php if (!$mis_partidas): ?>
      <div class="vacio">No estás dentro de ninguna partida en este momento.</div>
    <?php else: ?>
      <ul class="lista-simple">
        <?php foreach ($mis_partidas as $m): ?>
          <li><strong><?= limpiar($m['nombre']) ?></strong>
            <span class="nota"><?= limpiar($m['mapa']) ?> · <?= limpiar($m['modo']) ?></span></li>
        <?php endforeach; ?>
      </ul>
    <?php endif; ?>
  </div>
</section>

<?php require __DIR__ . '/../includes/pie.php';
