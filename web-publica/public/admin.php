<?php
/**
 * MC4 · WEB UNIFICADA — Gestión de cuentas (SOLO administradores).
 *
 * Aquí se crean cuentas admin, se cambia el rol, se banea y se resetea la
 * contraseña. Todo escribe en la MISMA base de datos SQL que usan la web,
 * la APK y el servidor de juego (tabla `cuentas`) — también se puede hacer
 * lo mismo desde phpMyAdmin.
 */

require_once __DIR__ . '/../includes/funciones.php';
$cuenta  = exigir_admin();
$db      = db();

if (!hay_columna_rol($db)) {
    $titulo = 'Migración pendiente · MC4';
    require __DIR__ . '/../includes/cabecera.php';
    echo '<section class="bloque"><div class="aviso error">La tabla <code>cuentas</code> aún no tiene la columna <code>rol</code>: '
       . 'importa en phpMyAdmin <code>sql/migracion_unificar.sql</code> o ejecuta <code>sudo bash unificar-web.sh</code>.</div></section>';
    require __DIR__ . '/../includes/pie.php';
    exit;
}

$errores = [];
$mensajes = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (verificar_csrf($_POST['csrf'] ?? null)) {
        $accion  = $_POST['accion'] ?? '';
        $destino = trim($_POST['usuario'] ?? '');

        if ($accion === 'crear') {
            $nuevo    = trim($_POST['nuevo_usuario'] ?? '');
            $clave    = $_POST['nueva_clave'] ?? '';
            $rolNuevo = ($_POST['nuevo_rol'] ?? 'jugador') === 'admin' ? 'admin' : 'jugador';
            if (!usuario_valido($nuevo)) {
                $errores[] = 'Usuario inválido: 3-20 caracteres (letras, números o _).';
            } elseif (!clave_valida($clave)) {
                $errores[] = 'La contraseña debe tener entre 6 y 72 caracteres.';
            } else {
                try {
                    $st = $db->prepare('INSERT INTO cuentas (usuario, contrasena, rol) VALUES (?, ?, ?)');
                    $st->execute([$nuevo, password_hash($clave, PASSWORD_DEFAULT), $rolNuevo]);
                    $mensajes[] = "Cuenta «{$nuevo}» creada como {$rolNuevo}. Ya puede entrar en la web, la APK y el juego.";
                } catch (PDOException $e) {
                    $errores[] = 'No se pudo crear (¿usuario repetido?) — también existe en phpMyAdmin.';
                }
            }
        } elseif ($destino !== '') {
            $st = $db->prepare('SELECT id, rol FROM cuentas WHERE usuario = ? LIMIT 1');
            $st->execute([$destino]);
            $dest = $st->fetch();

            if (!$dest) {
                $errores[] = "La cuenta «{$destino}» no existe.";
            } elseif ($destino === $cuenta['usuario'] && in_array($accion, ['rol', 'estado'], true)) {
                $errores[] = 'No puedes cambiarte el rol ni banearte a ti mismo.';
            } else {
                $st = $db->query("SELECT COUNT(*) FROM cuentas WHERE rol = 'admin'");
                $numAdmins = (int) $st->fetchColumn();

                if ($accion === 'rol') {
                    $rolNuevo = ($_POST['rol'] ?? '') === 'admin' ? 'admin' : 'jugador';
                    if ($dest['rol'] === 'admin' && $rolNuevo === 'jugador' && $numAdmins <= 1) {
                        $errores[] = 'No puedes quitar el rol al ÚNICO administrador.';
                    } else {
                        $db->prepare('UPDATE cuentas SET rol = ? WHERE id = ?')->execute([$rolNuevo, (int) $dest['id']]);
                        $mensajes[] = "«{$destino}» ahora es {$rolNuevo}.";
                    }
                } elseif ($accion === 'estado') {
                    $estadoNuevo = ($_POST['estado'] ?? '') === 'baneado' ? 'baneado' : 'activo';
                    $db->prepare('UPDATE cuentas SET estado = ? WHERE id = ?')->execute([$estadoNuevo, (int) $dest['id']]);
                    if ($estadoNuevo === 'baneado') {
                        // corta también las sesiones de la APK de esa cuenta
                        $db->prepare('DELETE FROM sesiones_api WHERE cuenta_id = ?')->execute([(int) $dest['id']]);
                    }
                    $mensajes[] = "«{$destino}» está ahora {$estadoNuevo}" .
                        ($estadoNuevo === 'baneado' ? ' (sesiones de juego cerradas).' : '.');
                } elseif ($accion === 'clave') {
                    $claveNueva = $_POST['clave'] ?? '';
                    if (!clave_valida($claveNueva)) {
                        $errores[] = 'La nueva contraseña debe tener entre 6 y 72 caracteres.';
                    } else {
                        $db->prepare('UPDATE cuentas SET contrasena = ? WHERE id = ?')
                           ->execute([password_hash($claveNueva, PASSWORD_DEFAULT), (int) $dest['id']]);
                        $db->prepare('DELETE FROM sesiones_api WHERE cuenta_id = ?')->execute([(int) $dest['id']]);
                        $mensajes[] = "Contraseña de «{$destino}» cambiada (sesiones de juego cerradas).";
                    }
                } else {
                    $errores[] = 'Acción desconocida.';
                }
            }
        } else {
            $errores[] = 'Falta el usuario de destino.';
        }
    } else {
        $errores[] = 'Sesión caducada: envía el formulario de nuevo.';
    }
}

// Listado (las admin primero, máx. 200)
$lista = $db->query(
    "SELECT c.id, c.usuario, c.correo, c.rol, c.estado, c.bajas, c.muertes,
            c.creado, c.ultimo_acceso,
            (SELECT COUNT(*) FROM sesiones_api s
              WHERE s.cuenta_id = c.id AND s.expira > NOW()) AS sesiones
     FROM cuentas c
     ORDER BY (c.rol = 'admin') DESC, c.usuario ASC
     LIMIT 200"
)->fetchAll();

$titulo = 'Gestión de cuentas · MC4 (ADMIN)';
$activa = 'admin';
require __DIR__ . '/../includes/cabecera.php';
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">PANEL DE ADMINISTRACIÓN · CUENTAS</p>
    <h1>GESTIÓN DE <span class="acento">CUENTAS</span></h1>
    <p class="nota">Misma base de datos para web, APK y juego (MySQL, tabla <code>cuentas</code>).
      Los admin también pueden crearse por phpMyAdmin con <code>rol='admin'</code>.</p>
  </div>
  <a class="btn btn-mini btn-vacio" href="servidor.php">VER SERVIDOR</a>
</section>

<?php if ($errores): ?>
  <div class="aviso error"><ul><?php foreach ($errores as $e) echo '<li>' . limpiar($e) . '</li>'; ?></ul></div>
<?php endif; ?>
<?php if ($mensajes): ?>
  <div class="aviso"><ul><?php foreach ($mensajes as $m) echo '<li>' . limpiar($m) . '</li>'; ?></ul></div>
<?php endif; ?>

<section class="bloque">
  <h2 class="titulo-seccion">CUENTAS <span class="acento">REGISTRADAS</span></h2>
  <div class="contenedor-tabla">
    <table class="tabla">
      <tr>
        <th>USUARIO</th><th>ROL</th><th>ESTADO</th><th>K / D</th>
        <th>CREADA</th><th>ÚLTIMO ACCESO</th><th>SESIONES</th><th>ACCIONES</th>
      </tr>
      <?php foreach ($lista as $l): ?>
        <tr>
          <td><strong><?= limpiar($l['usuario']) ?></strong></td>
          <td><?= ($l['rol'] ?? '') === 'admin' ? '★ ADMIN' : 'jugador' ?></td>
          <td><?= $l['estado'] === 'baneado' ? '⛔ baneada' : '✓ activa' ?></td>
          <td><?= kd((float) $l['bajas'], (float) $l['muertes']) ?></td>
          <td><?= hace_cuanto($l['creado']) ?></td>
          <td><?= hace_cuanto($l['ultimo_acceso']) ?></td>
          <td><?= (int) $l['sesiones'] ?></td>
          <td>
            <div class="acciones-tabla">
              <form method="post" action="admin.php">
                <?= campo_csrf() ?>
                <input type="hidden" name="accion" value="rol">
                <input type="hidden" name="usuario" value="<?= limpiar($l['usuario']) ?>">
                <input type="hidden" name="rol" value="<?= ($l['rol'] ?? '') === 'admin' ? 'jugador' : 'admin' ?>">
                <button class="btn btn-mini" type="submit"
                  <?= ($l['usuario'] === $cuenta['usuario']) ? 'title="No puedes cambiar tu propio rol" disabled' : '' ?>>
                  <?= ($l['rol'] ?? '') === 'admin' ? 'QUITAR ADMIN' : 'HACER ADMIN' ?>
                </button>
              </form>
              <form method="post" action="admin.php">
                <?= campo_csrf() ?>
                <input type="hidden" name="accion" value="estado">
                <input type="hidden" name="usuario" value="<?= limpiar($l['usuario']) ?>">
                <input type="hidden" name="estado" value="<?= $l['estado'] === 'baneado' ? 'activo' : 'baneado' ?>">
                <button class="btn btn-mini btn-vacio" type="submit"
                  <?= ($l['usuario'] === $cuenta['usuario']) ? 'title="No puedes banearte a ti mismo" disabled' : '' ?>>
                  <?= $l['estado'] === 'baneado' ? 'ACTIVAR' : 'BANEAR' ?>
                </button>
              </form>
            </div>
          </td>
        </tr>
      <?php endforeach; ?>
    </table>
  </div>
</section>

<section class="bloque dos-columnas">
  <div>
    <h2 class="titulo-seccion">CREAR <span class="acento">CUENTA</span></h2>
    <form method="post" action="admin.php" class="formulario">
      <?= campo_csrf() ?>
      <input type="hidden" name="accion" value="crear">
      <label>USUARIO<br>
        <input type="text" name="nuevo_usuario" required maxlength="20" autocomplete="off">
      </label>
      <label>CONTRASEÑA<br>
        <input type="text" name="nueva_clave" required maxlength="72" autocomplete="off">
      </label>
      <label>ROL<br>
        <select name="nuevo_rol">
          <option value="jugador">jugador</option>
          <option value="admin">★ admin (ve el PANEL ADMIN)</option>
        </select>
      </label>
      <button class="btn" type="submit">CREAR CUENTA</button>
    </form>
  </div>
  <div>
    <h2 class="titulo-seccion">CAMBIAR <span class="acento">CONTRASEÑA</span></h2>
    <form method="post" action="admin.php" class="formulario">
      <?= campo_csrf() ?>
      <input type="hidden" name="accion" value="clave">
      <label>USUARIO<br>
        <input type="text" name="usuario" required maxlength="20" autocomplete="off">
      </label>
      <label>NUEVA CONTRASEÑA<br>
        <input type="text" name="clave" required maxlength="72" autocomplete="off">
      </label>
      <button class="btn" type="submit">GUARDAR CLAVE</button>
      <p class="nota">Se guarda hasheada (bcrypt) y se cierran sus sesiones de juego.</p>
    </form>
  </div>
</section>

<?php require __DIR__ . '/../includes/pie.php';
