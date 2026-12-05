<?php
/**
 * ============================================================
 * SOPORTE DE KlikCuba — tickets, reportes de bug y sugerencias
 * ============================================================
 * Se abre con el botón "Soporte" de la barra superior (entre el
 * buscador y el saldo). Tres pestañas:
 *   - Soporte:    dudas con pedidos, pagos, la cuenta…
 *   - Bugs:       reportes de fallos de la web
 *   - Sugerencias: ideas para mejorar la tienda
 * Cada usuario tiene un máximo de tickets ABIERTOS por tipo
 * (soporte 5 · bugs 10 · sugerencias 5); cerrar uno libera el
 * cupo. Las respuestas del equipo avisan por notificaciones.
 * ============================================================
 */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('soporte.php');
$page_title = 'Soporte — ' . SITE_NAME;

$tipos = support_types();
$tipo = (string)($_GET['tipo'] ?? 'soporte');
if (!support_is_type($tipo)) $tipo = 'soporte';
$meta = $tipos[$tipo];
$limite = support_limits()[$tipo];
$abiertos = support_open_count((int)$u['id'], $tipo);
$alLimite = $abiertos >= $limite;

// Tickets del usuario del tipo elegido: abiertos primero, luego cerrados
$st = db()->prepare("SELECT t.*, (SELECT COUNT(*) FROM support_replies r WHERE r.ticket_id = t.id) respuestas
                     FROM support_tickets t
                     WHERE t.user_id = ? AND t.type = ?
                     ORDER BY CASE WHEN t.status IN ('abierto','en_revision') THEN 0 ELSE 1 END, t.id DESC
                     LIMIT 100");
$st->execute([(int)$u['id'], $tipo]);
$tickets = $st->fetchAll();

// Abiertos por tipo, para los contadores de las pestañas
$porTipo = [];
foreach ($tipos as $slug => $t) {
    $porTipo[$slug] = support_open_count((int)$u['id'], $slug);
}

$estados = support_statuses();
$allOpen = support_open_count((int)$u['id']);

include __DIR__ . '/includes/header.php';
?>
<div class="support-hero">
  <span class="ico"><?= icon('life-buoy', 30) ?></span>
  <div>
    <h1>Soporte de <?= e(SITE_NAME) ?></h1>
    <p class="tag">Contacta con el equipo · Informa de bugs · Envía sugerencias</p>
  </div>
  <div class="how">
    <b>¿Cómo funciona?</b> Abre un ticket con el botón amarillo y su respuesta volverá
    aquí y a tus notificaciones. Máximo <?= $limite ?> <?= e($meta['plural']) ?> abiertos a la vez.
  </div>
</div>

<!-- Pestañas de tipo -->
<div class="pill-tabs">
  <?php foreach ($tipos as $slug => $t): ?>
    <a href="soporte.php?tipo=<?= e($slug) ?>" class="<?= $slug === $tipo ? 'on' : '' ?>">
      <?= icon($t['icon'], 15) ?> <?= e($t['label']) ?>
      <span style="opacity:.75">(<?= (int)$porTipo[$slug] ?>/<?= (int)support_limits()[$slug] ?>)</span>
    </a>
  <?php endforeach; ?>
</div>

<div class="row-between mb">
  <div>
    <b style="color:var(--violet-dark)"><?= (int)$abiertos ?> de <?= (int)$limite ?> <?= e($meta['plural']) ?> abiertos</b>
    <div class="muted">Tienes <?= (int)$allOpen ?> ticket<?= $allOpen === 1 ? '' : 's' ?> abierto<?= $allOpen === 1 ? '' : 's' ?> en total en todas las pestañas.</div>
  </div>
  <?php if ($alLimite): ?>
    <button class="btn btn-yellow" disabled title="Llegaste al máximo de tickets abiertos"><?= icon('plus', 16) ?> Abrir un ticket</button>
  <?php else: ?>
    <a class="btn btn-yellow" href="soporte-nuevo.php?tipo=<?= e($tipo) ?>"><?= icon('plus', 16) ?> Abrir un ticket</a>
  <?php endif; ?>
</div>

<?php if ($alLimite): ?>
  <div class="limit-notice">
    Llegaste al máximo de <?= (int)$limite ?> <?= e($meta['plural']) ?> abiertos al mismo tiempo.
    Cierra uno (o espera la respuesta del equipo) para poder abrir otro.
  </div>
<?php endif; ?>

<?php if (!$tickets): ?>
  <div class="card empty">
    <span class="big" style="color:var(--violet)"><?= icon($meta['icon'], 46) ?></span>
    <b style="color:var(--text)">Ningún ticket aquí</b>
    <div>Cuando necesites al equipo, abre uno con el botón amarillo y su respuesta<br>volverá a esta pantalla.</div>
    <div class="muted mt"><?= e($meta['hint']) ?></div>
  </div>
<?php else: ?>
  <?php foreach ($tickets as $t): ?>
    <?php $estado = $estados[$t['status']] ?? ['label' => $t['status'], 'badge' => 'b-agotado']; ?>
    <a class="ticket <?= in_array($t['status'], support_open_statuses(), true) ? '' : 'closed' ?>" href="soporte-ticket.php?id=<?= (int)$t['id'] ?>">
      <div class="row-between">
        <span class="t"><?= e($t['subject']) ?></span>
        <span class="badge <?= e($estado['badge']) ?>"><?= e($estado['label']) ?></span>
      </div>
      <div class="snippet"><?= e(mb_substr($t['body'], 0, 140)) ?><?= mb_strlen($t['body']) > 140 ? '…' : '' ?></div>
      <div class="meta">
        <span><?= e(fdate($t['created_at'])) ?></span>
        <?php if ((int)$t['respuestas'] > 0): ?>
          <span style="color:var(--violet);font-weight:700"><?= icon('message-circle', 13) ?> <?= (int)$t['respuestas'] ?> respuesta<?= (int)$t['respuestas'] === 1 ? '' : 's' ?> del equipo</span>
        <?php else: ?>
          <span>Sin respuestas todavía</span>
        <?php endif; ?>
      </div>
    </a>
  <?php endforeach; ?>
<?php endif; ?>

<?php include __DIR__ . '/includes/footer.php'; ?>
