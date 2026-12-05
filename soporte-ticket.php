<?php
/**
 * Conversación de un ticket de soporte.
 * - El dueño ve el ticket, responde y puede cerrarlo o reabrirlo.
 * - El administrador además gestiona estado y prioridad (eso está
 *   en admin/soporte.php; aquí solo lee y responde como equipo).
 * Acceso: solo el dueño del ticket o un administrador.
 */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('soporte-ticket.php');
$page_title = 'Ticket de soporte — ' . SITE_NAME;

$id = (int)($_GET['id'] ?? 0);
$st = db()->prepare('SELECT * FROM support_tickets WHERE id = ?');
$st->execute([$id]);
$ticket = $st->fetch();

if (!$ticket) {
    flash('Ese ticket no existe o fue eliminado.', 'warn');
    redirect('soporte.php');
}
$esDueno = (int)$ticket['user_id'] === (int)$u['id'];
$esAdmin = $u['role'] === 'admin';
if (!$esDueno && !$esAdmin) {
    flash('Ese ticket no es tuyo.', 'err');
    redirect('soporte.php');
}

$tipos = support_types();
$estados = support_statuses();
$meta = $tipos[$ticket['type']] ?? ['label' => $ticket['type'], 'plural' => 'tickets', 'hint' => '', 'icon' => 'life-buoy', 'badge' => 'b-info'];
$estado = $estados[$ticket['status']] ?? ['label' => $ticket['status'], 'badge' => 'b-agotado'];

// Nombre del autor (para cuando el administrador mira el ticket de un usuario)
$st = db()->prepare('SELECT name FROM users WHERE id = ?');
$st->execute([(int)$ticket['user_id']]);
$autorNombre = $st->fetchColumn();
if (!$autorNombre) $autorNombre = 'Usuario #' . (int)$ticket['user_id'];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $accion = (string)($_POST['accion'] ?? '');

    /* ---------- Responder en la conversación ---------- */
    if ($accion === 'responder') {
        $texto = trim((string)($_POST['texto'] ?? ''));
        if (mb_strlen($texto) < 2) {
            flash('Escribe tu respuesta antes de enviar.', 'err');
            redirect('soporte-ticket.php?id=' . $id);
        }
        if (!rate_limit('soporte_responder', 20, 600)) {
            flash('Demasiadas respuestas seguidas. Espera unos minutos.', 'err');
            redirect('soporte-ticket.php?id=' . $id);
        }
        $esEquipo = $esAdmin && !$esDueno; // el administrador responde como el equipo
        $ahora = date('Y-m-d H:i:s');
        db()->prepare('INSERT INTO support_replies (ticket_id, user_id, author_name, is_admin, body, created_at) VALUES (?,?,?,?,?,?)')
            ->execute([$id, (int)$u['id'], $u['name'], $esEquipo ? 1 : 0, mb_substr($texto, 0, 1000), $ahora]);
        db()->prepare('UPDATE support_tickets SET updated_at = ? WHERE id = ?')->execute([$ahora, $id]);

        if ($esEquipo) {
            // Respuesta oficial del equipo: avisar al usuario (si no soy yo mismo)
            if (!$esDueno) {
                notify((int)$ticket['user_id'], 'El equipo respondió a tu ticket "' . $ticket['subject'] . '"',
                    'Abre el soporte para leer la respuesta y contestar si hace falta.',
                    'soporte-ticket.php?id=' . $id);
            }
            // Un ticket con respuesta del equipo pasa a "en revisión" si seguía abierto
            if ($ticket['status'] === 'abierto') {
                db()->prepare("UPDATE support_tickets SET status = 'en_revision' WHERE id = ?")->execute([$id]);
            }
        } else {
            // El usuario respondió: avisar a los administradores
            $admins = db()->query("SELECT id FROM users WHERE role = 'admin'")->fetchAll();
            foreach ($admins as $a) {
                notify((int)$a['id'], 'Nueva respuesta en el ticket de ' . $u['name'],
                    '"' . $ticket['subject'] . '": ' . mb_substr($texto, 0, 120) . (mb_strlen($texto) > 120 ? '…' : ''),
                    'admin/soporte.php?id=' . $id);
            }
            // Si el usuario responde en un ticket resuelto o cerrado, se reabre
            if (in_array($ticket['status'], ['resuelto', 'cerrado'], true)) {
                db()->prepare("UPDATE support_tickets SET status = 'abierto' WHERE id = ?")->execute([$id]);
                $ticket['status'] = 'abierto';
            }
        }
        sec_log('soporte_respuesta', ($esEquipo ? 'Equipo respondió al ticket #' : 'Usuario respondió a su ticket #') . $id, (int)$u['id']);
        flash('Respuesta enviada.', 'ok');
        redirect('soporte-ticket.php?id=' . $id);
    }

    /* ---------- Cerrar / reabrir ---------- */
    if ($accion === 'cerrar' && ($esDueno || $esAdmin)) {
        if ($ticket['status'] !== 'cerrado') {
            db()->prepare("UPDATE support_tickets SET status = 'cerrado', updated_at = ? WHERE id = ?")
                ->execute([date('Y-m-d H:i:s'), $id]);
            flash('Ticket cerrado. Si respondes o lo reabres, vuelve a la bandeja del equipo.', 'ok');
        }
        redirect('soporte-ticket.php?id=' . $id);
    }
    if ($accion === 'reabrir' && ($esDueno || $esAdmin)) {
        if ($ticket['status'] === 'cerrado') {
            db()->prepare("UPDATE support_tickets SET status = 'abierto', updated_at = ? WHERE id = ?")
                ->execute([date('Y-m-d H:i:s'), $id]);
            if (!$esAdmin) {
                $admins = db()->query("SELECT id FROM users WHERE role = 'admin'")->fetchAll();
                foreach ($admins as $a) {
                    notify((int)$a['id'], 'Ticket reabierto',
                        $u['name'] . ' reabrió el ticket "' . $ticket['subject'] . '".',
                        'admin/soporte.php?id=' . $id);
                }
            }
            flash('Ticket reabierto.', 'ok');
        }
        redirect('soporte-ticket.php?id=' . $id);
    }
    redirect('soporte-ticket.php?id=' . $id);
}

// Conversación completa
$st = db()->prepare('SELECT * FROM support_replies WHERE ticket_id = ? ORDER BY id ASC');
$st->execute([$id]);
$replies = $st->fetchAll();

include __DIR__ . '/includes/header.php';
?>
<div class="breadcrumb"><a href="soporte.php">Soporte</a> › Ticket #<?= (int)$id ?></div>

<div class="card mb" style="border-left:4px solid var(--violet)">
  <div class="row-between">
    <div>
      <h1 style="color:var(--violet-dark);font-size:20px"><?= e($ticket['subject']) ?></h1>
      <div class="row mt" style="gap:8px">
        <span class="badge <?= e($meta['badge']) ?>"><?= icon($meta['icon'], 13) ?> <?= e($meta['label']) ?></span>
        <span class="badge <?= e($estado['badge']) ?>"><?= e($estado['label']) ?></span>
        <?php $prio = support_priorities()[$ticket['priority']] ?? null; if ($prio): ?>
          <span class="badge <?= e($prio['badge']) ?>">Prioridad <?= e($prio['label']) ?></span>
        <?php endif; ?>
      </div>
      <div class="muted mt">Abierto el <?= e(fdate($ticket['created_at'])) ?><?= $esDueno ? '' : ' por ' . e($autorNombre) ?></div>
    </div>
    <div class="row">
      <?php if ($ticket['status'] !== 'cerrado'): ?>
        <form method="post"><?= csrf_field() ?>
          <button class="btn btn-outline btn-sm" name="accion" value="cerrar">Cerrar ticket</button>
        </form>
      <?php else: ?>
        <form method="post"><?= csrf_field() ?>
          <button class="btn btn-outline btn-sm" name="accion" value="reabrir">Reabrir ticket</button>
        </form>
      <?php endif; ?>
    </div>
  </div>
</div>

<!-- Conversación -->
<div class="card mb">
  <h2 style="color:var(--violet-dark);font-size:17px;margin-bottom:12px"><?= icon('message-circle', 20) ?> Conversación</h2>
  <div class="chat">
    <!-- Primer mensaje: la descripción original -->
    <div class="chat-msg">
      <div class="who"><?= e($esDueno ? 'Ti' : $autorNombre) ?> <span class="when">· <?= e(fdate($ticket['created_at'])) ?></span></div>
      <div class="body"><?= e($ticket['body']) ?></div>
    </div>
    <?php foreach ($replies as $r): ?>
      <div class="chat-msg <?= (int)$r['is_admin'] === 1 ? 'admin' : '' ?>">
        <div class="who"><?= (int)$r['is_admin'] === 1 ? 'Equipo de ' . e(SITE_NAME) : e($r['author_name']) ?> <span class="when">· <?= e(fdate($r['created_at'])) ?></span></div>
        <div class="body"><?= e($r['body']) ?></div>
      </div>
    <?php endforeach; ?>
    <?php if ($ticket['status'] === 'cerrado'): ?>
      <div class="muted">Este ticket está cerrado. Si respondes o lo reabres, vuelve a la bandeja del equipo.</div>
    <?php endif; ?>
  </div>

  <!-- Responder -->
  <div class="sep"></div>
  <form method="post">
    <?= csrf_field() ?>
    <input type="hidden" name="accion" value="responder">
    <label class="f" for="texto"><?= $esAdmin && !$esDueno ? 'Responder como el equipo de ' . e(SITE_NAME) : 'Responder al equipo' ?></label>
    <textarea class="input" id="texto" name="texto" maxlength="1000" rows="3" placeholder="Escribe tu respuesta…"></textarea>
    <div class="row-between mt">
      <span class="help">Máximo 1000 letras.</span>
      <button class="btn btn-yellow" type="submit"><?= icon('send', 16) ?> Enviar</button>
    </div>
  </form>
</div>

<a class="btn btn-outline btn-sm" href="soporte.php"><?= icon('chevron-left', 16) ?> Volver a mis tickets</a>
<?php include __DIR__ . '/includes/footer.php'; ?>
