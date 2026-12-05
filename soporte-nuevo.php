<?php
/**
 * Abrir un ticket de soporte (soporte, bug o sugerencia).
 * El límite de tickets abiertos por tipo se comprueba aquí y
 * OTRA VEZ al guardar (en el servidor, no se puede saltar).
 */
require_once __DIR__ . '/includes/auth.php';
$u = require_login('soporte-nuevo.php');
$page_title = 'Abrir un ticket — Soporte';

$tipos = support_types();
$tipo = (string)($_GET['tipo'] ?? 'soporte');
if (!support_is_type($tipo)) $tipo = 'soporte';
$meta = $tipos[$tipo];
$limite = support_limits()[$tipo];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    csrf_check();
    $tipoPost = (string)($_POST['tipo'] ?? $tipo);
    if (!support_is_type($tipoPost)) {
        flash('Elige un tipo de ticket válido: soporte, bug o sugerencia.', 'err');
        redirect('soporte.php');
    }
    $asunto = trim((string)($_POST['asunto'] ?? ''));
    $cuerpo = trim((string)($_POST['cuerpo'] ?? ''));
    if (mb_strlen($asunto) < 4) {
        flash('Escribe un asunto de al menos 4 letras.', 'err');
        redirect('soporte-nuevo.php?tipo=' . urlencode($tipoPost));
    }
    if (mb_strlen($cuerpo) < 10) {
        flash('Describe tu caso con al menos 10 letras para que el equipo pueda ayudarte.', 'err');
        redirect('soporte-nuevo.php?tipo=' . urlencode($tipoPost));
    }
    // Límite de frecuencia anti-ataque y límite de tickets abiertos (servidor)
    if (!rate_limit('soporte_crear', 8, 600)) {
        flash('Demasiados tickets seguidos. Espera unos minutos e inténtalo de nuevo.', 'err');
        redirect('soporte.php?tipo=' . urlencode($tipoPost));
    }
    if (support_limit_left((int)$u['id'], $tipoPost) <= 0) {
        $max = support_limits()[$tipoPost];
        flash('Llegaste al máximo de ' . $max . ' ' . support_types()[$tipoPost]['plural'] . ' abiertos. Cierra uno antes de abrir otro.', 'err');
        redirect('soporte.php?tipo=' . urlencode($tipoPost));
    }
    $ahora = date('Y-m-d H:i:s');
    db()->prepare('INSERT INTO support_tickets (user_id, type, subject, body, status, priority, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?)')
        ->execute([
            (int)$u['id'], $tipoPost,
            mb_substr($asunto, 0, 120), mb_substr($cuerpo, 0, 1500),
            'abierto', 'normal', $ahora, $ahora,
        ]);
    $tid = (int)db()->lastInsertId();
    sec_log('soporte_ticket', 'Ticket ' . $tipoPost . ' creado: ' . $asunto, (int)$u['id']);
    // Avisar a los administradores (si el autor no es el admin)
    if ($u['role'] !== 'admin') {
        $admins = db()->query("SELECT id FROM users WHERE role = 'admin'")->fetchAll();
        foreach ($admins as $a) {
            notify((int)$a['id'], 'Nuevo ticket de ' . support_types()[$tipoPost]['label'],
                $u['name'] . ' abrió el ticket "' . $asunto . '". Revísalo en Administración → Soporte.',
                'admin/soporte.php?id=' . $tid);
        }
    }
    flash('Ticket enviado. El equipo te responderá aquí y por notificaciones.', 'ok');
    redirect('soporte-ticket.php?id=' . $tid);
}

// Aviso si ya llegó al límite antes de escribir todo el formulario
if (support_limit_left((int)$u['id'], $tipo) <= 0) {
    flash('Llegaste al máximo de ' . $limite . ' ' . $meta['plural'] . ' abiertos. Cierra uno antes de abrir otro.', 'warn');
    redirect('soporte.php?tipo=' . urlencode($tipo));
}

include __DIR__ . '/includes/header.php';
?>
<div class="breadcrumb"><a href="soporte.php">Soporte</a> › Abrir un <?= e($meta['singular']) ?></div>
<div class="card" style="max-width:640px;margin:0 auto">
  <h1 style="color:var(--violet-dark);display:flex;align-items:center;gap:10px;font-size:21px">
    <span style="color:var(--violet)"><?= icon($meta['icon'], 26) ?></span> Nuevo <?= e($meta['singular']) ?>
  </h1>
  <p class="muted mb"><?= e($meta['hint']) ?></p>
  <form method="post" class="form form-wide">
    <?= csrf_field() ?>
    <input type="hidden" name="tipo" value="<?= e($tipo) ?>">
    <div>
      <label class="f" for="asunto">Asunto</label>
      <input class="input" id="asunto" name="asunto" maxlength="120" required
             placeholder="<?= $tipo === 'bug' ? 'Ej: El carrito se vacía al recargar la página' : ($tipo === 'sugerencia' ? 'Ej: Me gustaría pagar con QR por transferencia' : 'Ej: Mi pedido no llega y ya pasó el tiempo estimado') ?>">
      <div class="help">Máximo 120 letras. Sé claro y directo.</div>
    </div>
    <div>
      <label class="f" for="cuerpo">Describe tu caso</label>
      <textarea class="input" id="cuerpo" name="cuerpo" maxlength="1500" rows="6" required
                placeholder="<?= $tipo === 'bug' ? '¿Qué hiciste, qué esperabas y qué pasó? Si puedes, di en qué página ocurrió.' : 'Cuenta los detalles: números de pedido, fechas, nombres… lo que ayude al equipo a ayudarte.' ?>"></textarea>
      <div class="help">Máximo 1500 letras. Los detalles hacen las respuestas más rápidas.</div>
    </div>
    <div class="row-between">
      <span class="muted">Límite de <?= e($meta['plural']) ?> abiertos: <?= (int)support_open_count((int)$u['id'], $tipo) ?> de <?= (int)$limite ?> usados.</span>
      <button class="btn btn-yellow" type="submit"><?= icon('send', 16) ?> Enviar ticket</button>
    </div>
  </form>
</div>
<?php include __DIR__ . '/includes/footer.php'; ?>
