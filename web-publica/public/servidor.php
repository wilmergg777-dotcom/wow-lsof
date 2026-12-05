<?php
/**
 * MC4 · WEB UNIFICADA — Web del servidor (antes Node/MongoDB en :5000),
 * ahora DENTRO de la web pública y alimentada por la MISMA base de datos
 * MySQL (tablas estado_servidor, partidas, cuentas, sesiones_api).
 *
 * SOLO ADMINISTRADORES: rol='admin' en la tabla cuentas.
 */

require_once __DIR__ . '/boot.php';
$cuenta = exigir_admin();
$db     = db();

if (!hay_columna_rol($db)) {
    $titulo = 'Migración pendiente · MC4';
    require mc4_includes('cabecera.php');
    echo '<section class="bloque"><div class="aviso error">La tabla <code>cuentas</code> aún no tiene la columna <code>rol</code>: '
       . 'importa en phpMyAdmin <code>sql/migracion_unificar.sql</code> o ejecuta <code>sudo bash unificar-web.sh</code>.</div></section>';
    require mc4_includes('pie.php');
    exit;
}

mantenimiento_rapido();

$estado   = estado_servidor($db);
$partidas = partidas_en_curso($db, 100);

$jugadores_conectados = (int) ($estado['jugadores']['valor'] ?? 0);
$agente_ultimo        = $estado['jugadores']['actualizada'] ?? null;
$agente_vivo          = $agente_ultimo && (time() - strtotime($agente_ultimo)) < 90;
$salas = [];
if (!empty($estado['salas']['valor'])) {
    $salas = json_decode($estado['salas']['valor'], true) ?: [];
}

// Estadísticas de la base de datos (lo que antes estaba en MongoDB)
$st = $db->query('SELECT COUNT(*) FROM cuentas');
$total_cuentas = (int) $st->fetchColumn();
$st = $db->query("SELECT COUNT(*) FROM cuentas WHERE rol = 'admin'");
$total_admins = (int) $st->fetchColumn();
$st = $db->query("SELECT COUNT(*) FROM cuentas WHERE estado = 'baneado'");
$total_baneadas = (int) $st->fetchColumn();
$st = $db->query('SELECT COUNT(*) FROM sesiones_api WHERE expira > CURRENT_TIMESTAMP');
$sesiones_activas = (int) $st->fetchColumn();
$limite7 = date('Y-m-d H:i:s', time() - 7 * 86400);
$st = $db->prepare('SELECT COUNT(*) FROM cuentas WHERE creado > ?');
$st->execute([$limite7]);
$nuevos_7d = (int) $st->fetchColumn();
$limite1 = date('Y-m-d H:i:s', time() - 3600);
$st = $db->prepare('SELECT COUNT(*) FROM intentos_login WHERE ok = 0 AND momento > ?');
$st->execute([$limite1]);
$fallos_1h = (int) $st->fetchColumn();

// ── CONTROL DEL SERVIDOR (lo que antes hacía el panel viejo del :5000) ──
// El admin apunta la orden aquí; queda en la tabla `comandos` y el agente
// del VPS (agente_mc4.py) la ejecuta en ≤ 30 s si está en SU lista blanca.
$ORDENES = [
    'reiniciar_juego'     => 'REINICIAR SERVIDOR DE JUEGO',
    'arrancar_juego'      => 'ARRANCAR SERVIDOR DE JUEGO',
    'parar_juego'         => 'PARAR SERVIDOR DE JUEGO',
    'reiniciar_supernodo' => 'REINICIAR SUPERNODO (VPN)',
    'logs_juego'          => 'VER ÚLTIMOS LOGS DEL JUEGO',
];

$errores  = [];
$mensajes = [];
$comandosOk = true;
try {
    $db->query('SELECT id FROM comandos LIMIT 1');
} catch (PDOException $e) {
    $comandosOk = false; // falta migracion_panel_admin.sql
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!verificar_csrf($_POST['csrf'] ?? null)) {
        $errores[] = 'Sesión caducada: envía el formulario de nuevo.';
    } elseif (!$comandosOk) {
        $errores[] = 'Falta la tabla comandos: importa en phpMyAdmin sql/migracion_panel_admin.sql.';
    } else {
        $accion = $_POST['accion'] ?? '';
        if ($accion === 'comando') {
            $orden = $_POST['comando'] ?? '';
            if (!isset($ORDENES[$orden])) {
                $errores[] = 'Orden desconocida (solo se aceptan las del panel).';
            } else {
                $db->prepare('INSERT INTO comandos (comando, autor) VALUES (?, ?)')
                   ->execute([$orden, $cuenta['usuario']]);
                $mensajes[] = 'Orden apuntada: «' . $ORDENES[$orden] . '». El agente del VPS la ejecuta '
                            . 'en cuanto la recoja (≤ 30 s) y aquí verás su salida.';
            }
        } elseif ($accion === 'limpiar') {
            $n = $db->exec("DELETE FROM comandos WHERE estado IN ('ejecutado','error')");
            $mensajes[] = "Historial limpiado ({$n} órdenes terminadas).";
        } else {
            $errores[] = 'Acción desconocida.';
        }
    }
}

// Cola/historial de órdenes (las últimas, la pendiente primero)
$cola = [];
if ($comandosOk) {
    $cola = $db->query(
        "SELECT id, comando, autor, estado, resultado, creada, ejecutada
         FROM comandos
         ORDER BY (estado = 'pendiente') DESC, (estado = 'enviado') DESC, id DESC
         LIMIT 15"
    )->fetchAll();
}

$titulo = 'Web del servidor · MC4 (ADMIN)';
$activa = 'servidor';
require mc4_includes('cabecera.php');
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">PANEL DE ADMINISTRACIÓN · WEB DEL SERVIDOR</p>
    <h1>ESTADO DEL <span class="acento">SERVIDOR</span></h1>
    <p class="nota">Todo vive en esta misma web y en la misma base de datos MySQL
      (mc4_web) que la web pública y el registro de cuentas.</p>
  </div>
  <a class="btn btn-mini btn-vacio" href="admin.php">GESTIONAR CUENTAS</a>
</section>

<?php if ($errores): ?>
  <div class="aviso error"><ul><?php foreach ($errores as $e) echo '<li>' . limpiar($e) . '</li>'; ?></ul></div>
<?php endif; ?>
<?php if ($mensajes): ?>
  <div class="aviso"><ul><?php foreach ($mensajes as $m) echo '<li>' . limpiar($m) . '</li>'; ?></ul></div>
<?php endif; ?>

<?php if (!$comandosOk): ?>
  <section class="bloque">
    <div class="aviso error">El CONTROL DEL SERVIDOR necesita la tabla <code>comandos</code>:
      importa en phpMyAdmin <code>sql/migracion_panel_admin.sql</code> (una vez, no toca datos).</div>
  </section>
<?php else: ?>

<section class="bloque">
  <h2 class="titulo-seccion">CONTROL DEL <span class="acento">SERVIDOR</span></h2>
  <p class="nota">Las mismas órdenes que tenía el panel antiguo, ahora desde aquí: la orden se guarda en la
    base de datos y el <strong>agente del VPS</strong> (mc4-agente.service) la ejecuta en ≤ 30 s.
    La salida del comando vuelve al panel y queda en el historial de abajo.</p>
  <div class="acciones-tabla">
    <?php foreach ($ORDENES as $claveOrden => $texto): ?>
      <form method="post" action="servidor.php">
        <?= campo_csrf() ?>
        <input type="hidden" name="accion" value="comando">
        <input type="hidden" name="comando" value="<?= limpiar($claveOrden) ?>">
        <button class="btn" type="submit"><?= $texto ?></button>
      </form>
    <?php endforeach; ?>
  </div>
  <p class="nota">REINICIAR/ARRANCAR/PARAR actúan sobre el servicio del servidor de juego;
    REINICIAR SUPERNODO levanta de nuevo la red virtual (VPN) que usa el juego;
    VER LOGS devuelve las últimas líneas del servicio (útil para diagnosticar caídas).</p>
</section>

<section class="bloque">
  <h2 class="titulo-seccion">ÓRDENES <span class="acento">RECIENTES</span></h2>
  <?php if (!$cola): ?>
    <div class="vacio">Todavía no hay órdenes. Usa los botones de arriba.</div>
  <?php else: ?>
    <div class="contenedor-tabla">
      <table class="tabla">
        <tr><th>#</th><th>ORDEN</th><th>PEDIDA POR</th><th>PEDIDA</th><th>ESTADO</th><th>RESULTADO</th></tr>
        <?php foreach ($cola as $c): ?>
          <tr>
            <td><?= (int) $c['id'] ?></td>
            <td><strong><?= limpiar($ORDENES[$c['comando']] ?? $c['comando']) ?></strong></td>
            <td><?= limpiar($c['autor']) ?></td>
            <td><?= hace_cuanto($c['creada']) ?></td>
            <td><?php
              $e = $c['estado'];
              echo $e === 'pendiente' ? '⏳ pendiente' : ($e === 'enviado' ? '→ en el VPS…'
                 : ($e === 'ejecutado' ? '✓ ejecutada' : '✕ error'));
            ?></td>
            <td><?php if ($c['resultado'] !== null): ?>
              <details><summary class="enlace">ver salida</summary>
                <pre class="salida-comando"><?= limpiar(mb_substr((string) $c['resultado'], 0, 2000)) ?></pre>
              </details>
            <?php else: ?>—<?php endif; ?></td>
          </tr>
        <?php endforeach; ?>
      </table>
    </div>
    <form method="post" action="servidor.php">
      <?= campo_csrf() ?>
      <input type="hidden" name="accion" value="limpiar">
      <button class="btn btn-mini btn-vacio" type="submit">LIMPIAR HISTORIAL</button>
    </form>
  <?php endif; ?>
</section>
<?php endif; ?>

<section class="tarjetas-estado">
  <div class="tarjeta-estado">
    <h3>SERVIDOR <span class="punto <?= $agente_vivo ? 'verde' : 'rojo' ?>"></span></h3>
    <p class="dato-grande"><?= $agente_vivo ? 'EN LÍNEA' : 'SIN DATOS' ?></p>
    <p class="nota">Agente: <?= hace_cuanto($agente_ultimo) ?></p>
  </div>
  <div class="tarjeta-estado">
    <h3>JUGADORES CONECTADOS</h3>
    <p class="dato-grande"><?= $jugadores_conectados ?></p>
    <p class="nota">detectados en la red (n2n)</p>
  </div>
  <div class="tarjeta-estado">
    <h3>PARTIDAS EN CURSO</h3>
    <p class="dato-grande"><?= count($partidas) ?></p>
    <p class="nota">reportadas por el servidor</p>
  </div>
  <div class="tarjeta-estado">
    <h3>CUENTAS (SQL)</h3>
    <p class="dato-grande"><?= $total_cuentas ?></p>
    <p class="nota"><?= $total_admins ?> admin<?= $total_admins === 1 ? '' : 's' ?> ·
      <?= $total_baneadas ?> baneada<?= $total_baneadas === 1 ? '' : 's' ?></p>
  </div>
</section>

<section class="bloque">
  <h2 class="titulo-seccion">PARTIDAS <span class="acento">EN VIVO</span></h2>
  <?php if (!$partidas): ?>
    <div class="vacio">No hay partidas en curso ahora mismo. Aparecen solas cuando
      el servidor de juego las reporta (misma BD, tabla <code>partidas</code>).</div>
  <?php else: ?>
    <div class="contenedor-tabla">
      <table class="tabla">
        <tr><th>NOMBRE</th><th>MAPA</th><th>MODO</th><th>JUGADORES</th><th>IP RED</th><th>INICIADA</th><th>ACTUALIZADA</th></tr>
        <?php foreach ($partidas as $p): ?>
          <tr>
            <td><strong><?= limpiar($p['nombre'] ?: $p['clave']) ?></strong></td>
            <td><?= limpiar($p['mapa']) ?></td>
            <td><?= limpiar($p['modo']) ?></td>
            <td><?= (int) $p['jugadores'] ?> / <?= (int) $p['max_jugadores'] ?></td>
            <td><code><?= limpiar($p['ip_red'] ?: '—') ?></code></td>
            <td><?= hace_cuanto($p['iniciada']) ?></td>
            <td><?= hace_cuanto($p['actualizada']) ?></td>
          </tr>
        <?php endforeach; ?>
      </table>
    </div>
  <?php endif; ?>
</section>

<section class="bloque dos-columnas">
  <div>
    <h2 class="titulo-seccion">SALAS <span class="acento">ACTIVAS</span></h2>
    <?php if (!$salas): ?>
      <div class="vacio">El agente no ha reportado salas todavía.</div>
    <?php else: ?>
      <ul class="lista-simple">
        <?php foreach ($salas as $sala): ?>
          <?php
            $nombre = is_array($sala) ? ($sala['nombre'] ?? ($sala['comunidad'] ?? null)) : $sala;
            $n = is_array($sala) ? (int) ($sala['jugadores'] ?? ($sala['n'] ?? 0)) : null;
          ?>
          <li><strong><?= limpiar((string) $nombre) ?></strong>
            <?php if ($n !== null): ?><span class="nota"><?= $n ?> jugador<?= $n === 1 ? '' : 'es' ?></span><?php endif; ?></li>
        <?php endforeach; ?>
      </ul>
    <?php endif; ?>
  </div>
  <div>
    <h2 class="titulo-seccion">BASE DE DATOS <span class="acento">(SQL)</span></h2>
    <ul class="lista-simple">
      <li>Sesiones de juego (APK) activas: <strong><?= $sesiones_activas ?></strong></li>
      <li>Cuentas nuevas (7 días): <strong><?= $nuevos_7d ?></strong></li>
      <li>Intentos de login fallidos (1 h): <strong><?= $fallos_1h ?></strong></li>
      <li>Servicio de sincronización cuentas ↔ juego: <strong>mc4-cuentas.service</strong>
        <span class="nota">(cada 5 min; mismas cuentas en web, phpMyAdmin y juego)</span></li>
    </ul>
    <p class="nota">Las cuentas admin se crean aquí en <a class="enlace" href="admin.php">ADMIN</a>
      o con phpMyAdmin (<code>UPDATE cuentas SET rol='admin' ...</code>).</p>
  </div>
</section>

<?php require mc4_includes('pie.php');
