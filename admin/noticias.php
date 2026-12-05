<?php
/**
 * Panel de administración — Noticias.
 *
 * El administrador publica una noticia con su NOMBRE (título) y su
 * DESCRIPCIÓN. Al publicar, la noticia llega como notificación a TODOS los
 * usuarios registrados: les sube el contador de la campanita y aparece en la
 * página «Notificaciones» (notificaciones.php), en la parte de avisos.
 *
 * No se envía correo masivo: solo la notificación interna (una sola consulta
 * SQL, rápida y sin riesgo de bloquear la web o el SMTP con cientos de correos).
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
$page_title = 'Noticias — ' . SITE_NAME;
$tab = 'noticias';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = $_POST['accion'] ?? '';

    /* ---------- Publicar noticia (llega a todos los usuarios registrados) ---------- */
    if ($accion === 'publicar') {
        $titulo = trim($_POST['titulo'] ?? '');
        $descr  = trim($_POST['descripcion'] ?? '');
        if ($titulo === '' || mb_strlen($titulo) > 160) {
            flash('Escribe el nombre de la noticia (máximo 160 caracteres).', 'err');
        } elseif ($descr === '' || mb_strlen($descr) > 500) {
            flash('Escribe la descripción de la noticia (máximo 500 caracteres).', 'err');
        } else {
            $fecha = date('Y-m-d H:i:s');
            // Guarda la noticia en el historial del panel.
            db()->prepare('INSERT INTO news (admin_id, title, body, recipients, created_at) VALUES (?,?,?,?,?)')
                ->execute([(int)$admin['id'], $titulo, $descr, 0, $fecha]);
            $newsId = (int)db()->lastInsertId();
            // La notificación llega a TODOS los usuarios registrados (una sola consulta).
            db()->prepare('INSERT INTO notifications (user_id, title, body, link, is_read, created_at)
                           SELECT id, ?, ?, \'\', 0, ? FROM users')
                ->execute([mb_substr('📢 ' . $titulo, 0, 160), $descr, $fecha]);
            $total = (int)(db()->query('SELECT COUNT(*) c FROM users')->fetch()['c'] ?? 0);
            db()->prepare('UPDATE news SET recipients = ? WHERE id = ?')->execute([$total, $newsId]);
            sec_log('noticia_publicada', 'Noticia #' . $newsId . ' «' . $titulo . '» enviada a ' . $total . ' usuarios', (int)$admin['id']);
            flash('Noticia publicada: le llegó a ' . $total . ' usuario(s) registrado(s).', 'ok');
        }
        redirect('noticias.php');
    }

    /* ---------- Eliminar noticia del historial ---------- */
    if ($accion === 'eliminar') {
        $id = (int)($_POST['id'] ?? 0);
        db()->prepare('DELETE FROM news WHERE id = ?')->execute([$id]);
        sec_log('noticia_eliminada', 'Noticia #' . $id . ' eliminada del historial', (int)$admin['id']);
        flash('Noticia eliminada del historial. Las notificaciones ya entregadas no se retiran.', 'ok');
        redirect('noticias.php');
    }
}

$noticias = db()->query('SELECT n.*, u.name AS admin_name FROM news n LEFT JOIN users u ON u.id = n.admin_id ORDER BY n.id DESC LIMIT 100')->fetchAll();
$totalUsuarios = (int)(db()->query('SELECT COUNT(*) c FROM users')->fetch()['c'] ?? 0);

include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('megaphone', 26) ?> Noticias</h1>
<p class="muted mb">Publica un aviso y le llega a <b>todos los usuarios registrados</b> (<?= $totalUsuarios ?> ahora mismo)
   en la parte de <b>Notificaciones</b> de la web.</p>

<div class="card mb">
  <h2 style="margin-top:0"><?= icon('bell', 18) ?> Nueva noticia</h2>
  <form method="post">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="publicar">
    <div class="mb">
      <label class="help" for="titulo">Nombre de la noticia</label>
      <input class="input" id="titulo" name="titulo" maxlength="160" required
             placeholder="Ejemplo: ¡Nueva zona de entrega en La Habana!" value="<?= e($_POST['titulo'] ?? '') ?>">
    </div>
    <div class="mb">
      <label class="help" for="descripcion">Descripción de la noticia</label>
      <textarea class="input" id="descripcion" name="descripcion" maxlength="500" rows="5" required
                placeholder="Cuenta los detalles de la noticia para los usuarios…"><?= e($_POST['descripcion'] ?? '') ?></textarea>
      <div class="help" style="margin-top:4px">Máximo 500 caracteres.</div>
    </div>
    <button class="btn btn-violet" type="submit" onclick="return confirmDel('¿Publicar la noticia? Le llegará a todos los usuarios registrados.')">
      <?= icon('megaphone', 16) ?> Publicar noticia
    </button>
  </form>
</div>

<h2 style="color:var(--violet-dark)">Noticias publicadas</h2>
<?php if (!$noticias): ?>
  <div class="card empty">Todavía no has publicado ninguna noticia.</div>
<?php else: ?>
  <div class="table-wrap"><table class="tbl">
    <tr><th>Noticia</th><th>Publicada</th><th>Destinatarios</th><th>Publicado por</th><th></th></tr>
    <?php foreach ($noticias as $n): ?>
      <tr>
        <td>
          <b><?= e($n['title']) ?></b>
          <div class="help"><?= e($n['body']) ?></div>
        </td>
        <td class="muted" style="white-space:nowrap"><?= e(fdate($n['created_at'])) ?></td>
        <td><span class="badge b-info"><?= (int)$n['recipients'] ?> usuario(s)</span></td>
        <td class="muted"><?= e($n['admin_name'] ?: 'Administrador') ?></td>
        <td>
          <form method="post"><?= csrf_field() ?>
            <input type="hidden" name="accion" value="eliminar">
            <input type="hidden" name="id" value="<?= (int)$n['id'] ?>">
            <button class="btn btn-red btn-sm" type="submit" onclick="return confirmDel('¿Eliminar esta noticia del historial?')"><?= icon('x', 14) ?> Eliminar</button>
          </form>
        </td>
      </tr>
    <?php endforeach; ?>
  </table></div>
<?php endif; ?>

<?php include __DIR__ . '/admin-footer.php'; ?>
