<?php
/**
 * ============================================================
 * ADMIN: GESTIÓN DEL SISTEMA DE SOPORTE
 * ============================================================
 * Aquí el equipo gestiona los tickets que abren los usuarios
 * (soporte, bugs y sugerencias):
 *   - Resumen por tipo (abiertos de soporte, bugs y sugerencias)
 *   - Filtros por tipo, solo abiertos y búsqueda por asunto/usuario
 *   - Lee la conversación completa de cada ticket
 *   - Responde como el equipo (avisa al usuario por notificaciones)
 *   - Cambia el estado (abierto, en revisión, resuelto, cerrado)
 *   - Fija la prioridad (baja, normal, alta)
 *   - Elimina tickets (spam o duplicados)
 * Los límites de tickets abiertos por usuario (soporte 5 ·
 * bugs 10 · sugerencias 5) los aplica includes/support.php.
 * ============================================================
 */
require_once __DIR__ . '/../includes/auth.php';
$admin = require_admin();
$page_title = 'Soporte — Administración';

$tipos = support_types();
$estados = support_statuses();
$prioridades = support_priorities();
$abiertosEstados = support_open_statuses();

/* ---------- Acciones ---------- */
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $tid = (int)($_POST['ticket_id'] ?? 0);
    $accion = (string)($_POST['accion'] ?? '');
    $st = db()->prepare('SELECT * FROM support_tickets WHERE id = ?');
    $st->execute([$tid]);
    $t = $st->fetch();

    if (!$t) {
        flash('Ese ticket no existe o fue eliminado.', 'warn');
        redirect('soporte.php');
    }

    // Responder como el equipo
    if ($accion === 'responder') {
        $texto = trim((string)($_POST['texto'] ?? ''));
        if (mb_strlen($texto) < 2) {
            flash('Escribe la respuesta antes de enviar.', 'err');
            redirect('soporte.php?id=' . $tid);
        }
        if (!rate_limit('soporte_admin', 40, 600)) {
            flash('Demasiadas acciones seguidas. Espera unos minutos.', 'err');
            redirect('soporte.php?id=' . $tid);
        }
        $ahora = date('Y-m-d H:i:s');
        db()->prepare('INSERT INTO support_replies (ticket_id, user_id, author_name, is_admin, body, created_at) VALUES (?,?,?,?,?,?)')
            ->execute([$tid, (int)$admin['id'], $admin['name'], 1, mb_substr($texto, 0, 1000), $ahora]);
        db()->prepare('UPDATE support_tickets SET updated_at = ? WHERE id = ?')->execute([$ahora, $tid]);
        // Avisar al usuario (si el admin no es el autor del ticket)
        if ((int)$t['user_id'] !== (int)$admin['id']) {
            notify((int)$t['user_id'], 'El equipo respondió a tu ticket "' . $t['subject'] . '"',
                'Abre el soporte para leer la respuesta y contestar si hace falta.',
                'soporte-ticket.php?id=' . $tid);
        }
        // Un ticket con respuesta del equipo pasa a "en revisión" si seguía abierto
        if ($t['status'] === 'abierto') {
            db()->prepare("UPDATE support_tickets SET status = 'en_revision' WHERE id = ?")->execute([$tid]);
        }
        sec_log('admin_soporte', 'Respuesta del equipo al ticket #' . $tid, (int)$admin['id']);
        flash('Respuesta enviada: el usuario recibe un aviso en sus notificaciones.', 'ok');
        redirect('soporte.php?id=' . $tid);
    }

    // Cambiar el estado del ticket
    if ($accion === 'estado') {
        $nuevo = (string)($_POST['estado'] ?? '');
        if (array_key_exists($nuevo, $estados) && $nuevo !== $t['status']) {
            db()->prepare('UPDATE support_tickets SET status = ?, updated_at = ? WHERE id = ?')
                ->execute([$nuevo, date('Y-m-d H:i:s'), $tid]);
            if ((int)$t['user_id'] !== (int)$admin['id']) {
                notify((int)$t['user_id'],
                    'Tu ticket "' . $t['subject'] . '" está ' . $estados[$nuevo]['label'],
                    'El equipo actualizó el estado de tu ticket a "' . $estados[$nuevo]['label'] . '". Ábrelo para ver la conversación.',
                    'soporte-ticket.php?id=' . $tid);
            }
            sec_log('admin_soporte', 'Ticket #' . $tid . ' estado => ' . $nuevo, (int)$admin['id']);
            flash('Estado cambiado a "' . $estados[$nuevo]['label'] . '". El usuario recibe un aviso.', 'ok');
        }
        redirect('soporte.php?id=' . $tid);
    }

    // Cambiar la prioridad
    if ($accion === 'prioridad') {
        $nueva = (string)($_POST['prioridad'] ?? '');
        if (array_key_exists($nueva, $prioridades) && $nueva !== $t['priority']) {
            db()->prepare('UPDATE support_tickets SET priority = ?, updated_at = ? WHERE id = ?')
                ->execute([$nueva, date('Y-m-d H:i:s'), $tid]);
            sec_log('admin_soporte', 'Ticket #' . $tid . ' prioridad => ' . $nueva, (int)$admin['id']);
            flash('Prioridad fijada como ' . $prioridades[$nueva]['label'] . '.', 'ok');
        }
        redirect('soporte.php?id=' . $tid);
    }

    // Eliminar el ticket y su conversación
    if ($accion === 'eliminar') {
        db()->prepare('DELETE FROM support_replies WHERE ticket_id = ?')->execute([$tid]);
        db()->prepare('DELETE FROM support_tickets WHERE id = ?')->execute([$tid]);
        sec_log('admin_soporte', 'Ticket #' . $tid . ' eliminado (' . $t['subject'] . ')', (int)$admin['id']);
        flash('Ticket eliminado junto con su conversación.', 'ok');
        redirect('soporte.php');
    }
    redirect('soporte.php');
}

/* ---------- Filtros y listado ---------- */
$ftipo = (string)($_GET['tipo'] ?? 'todos');
if ($ftipo !== 'todos' && !support_is_type($ftipo)) $ftipo = 'todos';
$soloAbiertos = isset($_GET['abiertos']);
$q = trim((string)($_GET['q'] ?? ''));
$selId = (int)($_GET['id'] ?? 0);

$sql = 'SELECT t.*, u.name autor, (SELECT COUNT(*) FROM support_replies r WHERE r.ticket_id = t.id) respuestas
        FROM support_tickets t LEFT JOIN users u ON u.id = t.user_id WHERE 1=1';
$params = [];
if ($ftipo !== 'todos') { $sql .= ' AND t.type = ?'; $params[] = $ftipo; }
if ($soloAbiertos) { $sql .= " AND t.status IN ('abierto','en_revision')"; }
if ($q !== '') { $sql .= ' AND (t.subject LIKE ? OR u.name LIKE ? OR t.body LIKE ?)'; $params[] = '%' . $q . '%'; $params[] = '%' . $q . '%'; $params[] = '%' . $q . '%'; }
$sql .= " ORDER BY CASE WHEN t.status IN ('abierto','en_revision') THEN 0 ELSE 1 END, t.updated_at DESC LIMIT 200";
$st = db()->prepare($sql);
$st->execute($params);
$tickets = $st->fetchAll();

// Ticket seleccionado con su conversación
$sel = null;
if ($selId) {
    $st = db()->prepare('SELECT t.*, u.name autor FROM support_tickets t LEFT JOIN users u ON u.id = t.user_id WHERE t.id = ?');
    $st->execute([$selId]);
    $sel = $st->fetch() ?: null;
    if ($sel) {
        $st = db()->prepare('SELECT * FROM support_replies WHERE ticket_id = ? ORDER BY id ASC');
        $st->execute([$selId]);
        $sel['replies'] = $st->fetchAll();
    }
}

// Resumen por tipo: abiertos y total
$resumen = [];
foreach ($tipos as $slug => $t) {
    $st = db()->prepare("SELECT COUNT(*) total, SUM(CASE WHEN status IN ('abierto','en_revision') THEN 1 ELSE 0 END) abiertos FROM support_tickets WHERE type = ?");
    $st->execute([$slug]);
    $resumen[$slug] = $st->fetch() ?: ['total' => 0, 'abiertos' => 0];
}
$pendientes = support_admin_pending();

include __DIR__ . '/admin-header.php';
?>
<h1 style="color:var(--violet-dark)"><?= icon('life-buoy', 26) ?> Soporte</h1>
<p class="muted mb">Gestiona los tickets, reportes de bug y sugerencias que abren los usuarios. Máximo por usuario: soporte 5 · bugs 10 · sugerencias 5 abiertos a la vez (lo aplica el servidor).</p>

<!-- Resumen por tipo -->
<div class="stat-grid mb">
  <?php foreach ($tipos as $slug => $t): ?>
    <a class="stat" href="soporte.php?tipo=<?= e($slug) ?><?= $soloAbiertos ? '&abiertos=1' : '' ?>" style="text-decoration:none">
      <div class="n"><?= icon($t['icon'], 22) ?> <?= (int)$resumen[$slug]['abiertos'] ?></div>
      <div class="l"><?= e($t['label']) ?> abiertos</div>
      <div class="sub"><?= (int)$resumen[$slug]['total'] ?> en total · límite por usuario: <?= (int)support_limits()[$slug] ?></div>
    </a>
  <?php endforeach; ?>
</div>

<!-- Filtros -->
<form method="get" class="row mb">
  <input type="hidden" name="abiertos" value="<?= $soloAbiertos ? '1' : '' ?>">
  <select class="input" name="tipo" style="max-width:190px">
    <option value="todos" <?= $ftipo === 'todos' ? 'selected' : '' ?>>Todos los tipos</option>
    <?php foreach ($tipos as $slug => $t): ?>
      <option value="<?= e($slug) ?>" <?= $ftipo === $slug ? 'selected' : '' ?>><?= e($t['label']) ?></option>
    <?php endforeach; ?>
  </select>
  <input class="input" style="max-width:280px" name="q" placeholder="Buscar por asunto, usuario o texto…" value="<?= e($q) ?>">
  <label class="row" style="gap:6px;font-weight:600;font-size:14px"><input type="checkbox" name="abiertos" value="1" <?= $soloAbiertos ? 'checked' : 'disabled' ?> onchange="this.form.submit()"> Solo abiertos</label>
  <button class="btn btn-violet btn-sm" type="submit">Filtrar</button>
  <a class="btn btn-outline btn-sm" href="soporte.php">Limpiar</a>
</form>

<!-- Ticket seleccionado: conversación completa -->
<?php if ($sel): ?>
  <?php $selMeta = $tipos[$sel['type']] ?? ['label' => $sel['type'], 'icon' => 'life-buoy', 'badge' => 'b-info']; ?>
  <?php $selEstado = $estados[$sel['status']] ?? ['label' => $sel['status'], 'badge' => 'b-agotado']; ?>
  <?php $selPrio = $prioridades[$sel['priority']] ?? ['label' => $sel['priority'], 'badge' => 'b-agotado']; ?>
  <div class="card mb" style="border:2px solid var(--violet)">
    <div class="row-between">
      <div>
        <h2 style="color:var(--violet-dark);font-size:19px;display:inline"><?= e($sel['subject']) ?></h2>
        <span class="badge <?= e($selMeta['badge']) ?>"><?= icon($selMeta['icon'], 13) ?> <?= e($selMeta['label']) ?></span>
        <span class="badge <?= e($selEstado['badge']) ?>"><?= e($selEstado['label']) ?></span>
        <span class="badge <?= e($selPrio['badge']) ?>">Prioridad <?= e($selPrio['label']) ?></span>
      </div>
      <a class="btn btn-outline btn-sm" href="soporte.php">Cerrar detalle</a>
    </div>
    <div class="muted mt">De <b><?= e($sel['autor'] ?: ('Usuario #' . (int)$sel['user_id'])) ?></b> · abierto el <?= e(fdate($sel['created_at'])) ?> · actualizado el <?= e(fdate($sel['updated_at'])) ?></div>

    <div class="sep"></div>

    <!-- Controles: estado, prioridad, eliminar -->
    <div class="row mb" style="gap:8px">
      <b style="font-size:13px;color:var(--violet-dark)">Estado:</b>
      <?php foreach ($estados as $slug => $ee): ?>
        <form method="post" style="display:inline"><?= csrf_field() ?>
          <input type="hidden" name="ticket_id" value="<?= (int)$sel['id'] ?>">
          <input type="hidden" name="estado" value="<?= e($slug) ?>">
          <button class="btn btn-sm <?= $sel['status'] === $slug ? 'btn-violet' : 'btn-outline' ?>" name="accion" value="estado"><?= e($ee['label']) ?></button>
        </form>
      <?php endforeach; ?>
    </div>
    <div class="row mb" style="gap:8px">
      <b style="font-size:13px;color:var(--violet-dark)">Prioridad:</b>
      <?php foreach ($prioridades as $slug => $p): ?>
        <form method="post" style="display:inline"><?= csrf_field() ?>
          <input type="hidden" name="ticket_id" value="<?= (int)$sel['id'] ?>">
          <input type="hidden" name="prioridad" value="<?= e($slug) ?>">
          <button class="btn btn-sm <?= $sel['priority'] === $slug ? 'btn-violet' : 'btn-outline' ?>" name="accion" value="prioridad"><?= e($p['label']) ?></button>
        </form>
      <?php endforeach; ?>
      <span style="flex:1"></span>
      <form method="post" style="display:inline"><?= csrf_field() ?>
        <input type="hidden" name="ticket_id" value="<?= (int)$sel['id'] ?>">
        <button class="btn btn-red btn-sm" name="accion" value="eliminar" onclick="return confirmDel('¿Eliminar este ticket y toda su conversación? Esta acción no se puede deshacer.')"><?= icon('trash', 15) ?> Eliminar</button>
      </form>
    </div>

    <!-- Conversación -->
    <div class="chat mb">
      <div class="chat-msg">
        <div class="who"><?= e($sel['autor'] ?: ('Usuario #' . (int)$sel['user_id'])) ?> <span class="when">· <?= e(fdate($sel['created_at'])) ?></span></div>
        <div class="body"><?= e($sel['body']) ?></div>
      </div>
      <?php foreach ($sel['replies'] as $r): ?>
        <div class="chat-msg <?= (int)$r['is_admin'] === 1 ? 'admin' : '' ?>">
          <div class="who"><?= (int)$r['is_admin'] === 1 ? 'Equipo de ' . e(SITE_NAME) : e($r['author_name']) ?> <span class="when">· <?= e(fdate($r['created_at'])) ?></span></div>
          <div class="body"><?= e($r['body']) ?></div>
        </div>
      <?php endforeach; ?>
    </div>

    <!-- Responder como el equipo -->
    <form method="post">
      <?= csrf_field() ?>
      <input type="hidden" name="ticket_id" value="<?= (int)$sel['id'] ?>">
      <input type="hidden" name="accion" value="responder">
      <label class="f" for="texto">Responder como el equipo de <?= e(SITE_NAME) ?></label>
      <textarea class="input" id="texto" name="texto" maxlength="1000" rows="3" placeholder="Escribe la respuesta que verá el usuario en su ticket…"></textarea>
      <div class="row-between mt">
        <span class="help">Máximo 1000 letras. El usuario recibe un aviso con el enlace al ticket.</span>
        <button class="btn btn-yellow" type="submit"><?= icon('send', 16) ?> Enviar respuesta</button>
      </div>
    </form>
  </div>
<?php endif; ?>

<!-- Lista de tickets -->
<?php if (!$tickets): ?>
  <div class="card empty">
    <span class="big" style="color:var(--violet)"><?= icon('life-buoy', 44) ?></span>
    <b style="color:var(--text)">Todavía no hay tickets de soporte</b>
    <div>Cuando los usuarios abran tickets desde el botón Soporte de la barra superior,<br>aparecerán aquí para que los gestiones.</div>
  </div>
<?php else: ?>
  <div class="card">
    <div class="table-wrap"><table class="tbl">
      <tr><th>Ticket</th><th>Tipo</th><th>Usuario</th><th>Estado</th><th>Prioridad</th><th>Actualizado</th><th></th></tr>
      <?php foreach ($tickets as $t): ?>
        <?php $e = $estados[$t['status']] ?? ['label' => $t['status'], 'badge' => 'b-agotado']; ?>
        <?php $p = $prioridades[$t['priority']] ?? ['label' => $t['priority'], 'badge' => 'b-agotado']; ?>
        <?php $tm = $tipos[$t['type']] ?? ['label' => $t['type'], 'icon' => 'life-buoy', 'badge' => 'b-info']; ?>
        <tr>
          <td class="t-title">
            <a href="soporte.php?id=<?= (int)$t['id'] ?>" style="font-weight:700;color:var(--violet-dark)"><?= e($t['subject']) ?></a>
            <div class="muted" style="max-width:340px"><?= e(mb_substr($t['body'], 0, 80)) ?><?= mb_strlen($t['body']) > 80 ? '…' : '' ?></div>
          </td>
          <td><span class="badge <?= e($tm['badge']) ?>"><?= icon($tm['icon'], 13) ?> <?= e($tm['label']) ?></span></td>
          <td><?= e($t['autor'] ?: ('#' . (int)$t['user_id'])) ?></td>
          <td><span class="badge <?= e($e['badge']) ?>"><?= e($e['label']) ?></span></td>
          <td><span class="badge <?= e($p['badge']) ?>"><?= e($p['label']) ?></span></td>
          <td style="white-space:nowrap"><?= e(fdate($t['updated_at'])) ?><div class="muted"><?= (int)$t['respuestas'] ?> resp.</div></td>
          <td><a class="btn btn-outline btn-sm" href="soporte.php?id=<?= (int)$t['id'] ?>">Gestionar</a></td>
        </tr>
      <?php endforeach; ?>
    </table></div>
    <p class="muted mt"><?= count($tickets) ?> ticket<?= count($tickets) === 1 ? '' : 's' ?><?= $pendientes > 0 ? ' · ' . $pendientes . ' abiertos en total' : '' ?></p>
  </div>
<?php endif; ?>

<?php include __DIR__ . '/admin-footer.php'; ?>
