<?php
/**
 * ============================================================
 * SISTEMA DE SOPORTE DE KlikCuba (tickets, bugs y sugerencias)
 * ============================================================
 * Un solo sistema de tickets con tres tipos de asunto:
 *   - soporte:    dudas con pedidos, pagos, la cuenta…
 *   - bug:        reportes de fallos de la web
 *   - sugerencia: ideas para mejorar la tienda
 *
 * Máximo de tickets ABIERTOS por usuario y tipo (a la vez):
 *   soporte 5 · bugs 10 · sugerencias 5.
 * Los tickets cerrados o resueltos no cuentan: al cerrar uno
 * se libera el cupo. El límite se aplica en el SERVIDOR.
 *
 * El administrador gestiona todo desde admin/soporte.php y
 * responde dentro de la conversación del propio ticket; cada
 * respuesta o cambio de estado avisa al usuario por las
 * notificaciones internas (campanita de la barra superior).
 * ============================================================
 */

if (!defined('SITE_NAME')) { require_once __DIR__ . '/config.php'; }

/* ---------- Configuración de tipos y límites ---------- */

// Máximo de tickets ABIERTOS por usuario y tipo. Cambia los
// números aquí y todo el sistema se ajusta (formularios,
// contadores, aviso y panel del administrador).
function support_limits(): array {
    return ['soporte' => 5, 'bug' => 10, 'sugerencia' => 5];
}

// Datos de cada tipo: etiqueta, icono y colores de la tienda
function support_types(): array {
    return [
        'soporte' => [
            'label' => 'Soporte', 'plural' => 'tickets de soporte',
            'hint' => 'Dudas con tus pedidos, pagos, tu cuenta o cualquier gestión en la tienda.',
            'icon' => 'life-buoy', 'badge' => 'b-info',
        ],
        'bug' => [
            'label' => 'Bugs', 'plural' => 'reportes de bug',
            'hint' => 'Algo no funciona o se ve mal: cuéntanos qué pasó y dónde para poder arreglarlo.',
            'icon' => 'bug', 'badge' => 'b-off',
        ],
        'sugerencia' => [
            'label' => 'Sugerencias', 'plural' => 'sugerencias',
            'hint' => 'Ideas para mejorar KlikCuba: productos, entregas, diseño… todo cuenta.',
            'icon' => 'lightbulb', 'badge' => 'b-ok',
        ],
    ];
}

// Estados del ticket: etiqueta y clase de insignia (assets/style.css)
function support_statuses(): array {
    return [
        'abierto' => ['label' => 'Abierto', 'badge' => 'b-warn'],
        'en_revision' => ['label' => 'En revisión', 'badge' => 'b-info'],
        'resuelto' => ['label' => 'Resuelto', 'badge' => 'b-ok'],
        'cerrado' => ['label' => 'Cerrado', 'badge' => 'b-agotado'],
    ];
}

// Prioridades que fija el administrador
function support_priorities(): array {
    return [
        'baja' => ['label' => 'Baja', 'badge' => 'b-agotado'],
        'normal' => ['label' => 'Normal', 'badge' => 'b-info'],
        'alta' => ['label' => 'Alta', 'badge' => 'b-off'],
    ];
}

// Estados que cuentan para el límite de tickets abiertos
function support_open_statuses(): array {
    return ['abierto', 'en_revision'];
}

function support_is_type(string $t): bool {
    return array_key_exists($t, support_types());
}

/* ---------- Conteos ---------- */

// Tickets ABIERTOS del usuario (de un tipo o de todos).
// Se usa para la insignia del botón Soporte y los contadores.
function support_open_count(int $userId, ?string $type = null): int {
    try {
        $open = support_open_statuses();
        if ($type !== null) {
            $st = db()->prepare('SELECT COUNT(*) c FROM support_tickets WHERE user_id = ? AND type = ? AND status IN (?,?)');
            $st->execute([$userId, $type, $open[0], $open[1]]);
        } else {
            $st = db()->prepare('SELECT COUNT(*) c FROM support_tickets WHERE user_id = ? AND status IN (?,?)');
            $st->execute([$userId, $open[0], $open[1]]);
        }
        return (int)($st->fetch()['c'] ?? 0);
    } catch (Throwable $e) { return 0; } // sin tablas aún: 0
}

// Tickets abiertos de TODOS los usuarios (insignia del panel admin)
function support_admin_pending(): int {
    try {
        $open = support_open_statuses();
        $st = db()->prepare('SELECT COUNT(*) c FROM support_tickets WHERE status IN (?,?)');
        $st->execute([$open[0], $open[1]]);
        return (int)($st->fetch()['c'] ?? 0);
    } catch (Throwable $e) { return 0; }
}

// Cuántos cupos le quedan al usuario en un tipo
function support_limit_left(int $userId, string $type): int {
    $limits = support_limits();
    $max = (int)($limits[$type] ?? 0);
    return max(0, $max - support_open_count($userId, $type));
}

/* ---------- Migración: tablas del soporte ----------
   Igual que las demás migraciones de la tienda: idempotente,
   con flag en settings y nunca rompe la web si falla. */
function migrate_support(): void {
    if (DB_DRIVER === 'mysql') {
        db()->exec("CREATE TABLE IF NOT EXISTS support_tickets (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            user_id INT UNSIGNED NOT NULL,
            type VARCHAR(20) NOT NULL DEFAULT 'soporte',
            subject VARCHAR(120) NOT NULL,
            body VARCHAR(1500) NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'abierto',
            priority VARCHAR(10) NOT NULL DEFAULT 'normal',
            created_at DATETIME NOT NULL,
            updated_at DATETIME NULL,
            INDEX (user_id), INDEX (type), INDEX (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
        db()->exec("CREATE TABLE IF NOT EXISTS support_replies (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            ticket_id INT UNSIGNED NOT NULL,
            user_id INT UNSIGNED NOT NULL,
            author_name VARCHAR(100) NOT NULL,
            is_admin TINYINT(1) NOT NULL DEFAULT 0,
            body VARCHAR(1000) NOT NULL,
            created_at DATETIME NOT NULL,
            INDEX (ticket_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
    } else {
        db()->exec("CREATE TABLE IF NOT EXISTS support_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL DEFAULT 'soporte',
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'abierto',
            priority TEXT NOT NULL DEFAULT 'normal',
            created_at DATETIME NOT NULL,
            updated_at DATETIME
        )");
        db()->exec("CREATE INDEX IF NOT EXISTS idx_support_user ON support_tickets(user_id)");
        db()->exec("CREATE INDEX IF NOT EXISTS idx_support_status ON support_tickets(status)");
        db()->exec("CREATE TABLE IF NOT EXISTS support_replies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            author_name TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            body TEXT NOT NULL,
            created_at DATETIME NOT NULL
        )");
        db()->exec("CREATE INDEX IF NOT EXISTS idx_support_replies_ticket ON support_replies(ticket_id)");
    }
}

function auto_migrate_support(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('support_migrated') === '1') return;
    try {
        migrate_support();
        setting_set('support_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */ }
}
