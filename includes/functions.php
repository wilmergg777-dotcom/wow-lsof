<?php
/**
 * Funciones auxiliares de KlikCuba: formato, seguridad, fotos, avisos.
 */
require_once __DIR__ . '/db.php';
require_once __DIR__ . '/cuba.php';
require_once __DIR__ . '/mailer.php';

/* ---------- Sesión segura ---------- */
function vlt_session_start(): void {
    if (session_status() === PHP_SESSION_NONE) {
        session_set_cookie_params([
            'lifetime' => 60 * 60 * 24 * 30,
            'path' => '/',
            'httponly' => true,
            'samesite' => 'Lax',
            'secure' => (($_SERVER['HTTPS'] ?? '') === 'on'),
        ]);
        session_start();
    }
}

/* ---------- Escapar salida (anti XSS) ---------- */
function e(?string $s): string {
    return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
}

/* ---------- Dinero en CUP ---------- */
function money(int|float|null $n): string {
    return number_format((float)$n, 0, ',', ' ') . ' CUP';
}

/* Precio con la moneda del producto (CUP, USD o ZEL). Si no se pasa moneda, usa CUP. */
function price_label(int|float|null $n, string $currency = 'CUP'): string {
    $cur = in_array($currency, ['CUP', 'USD', 'ZEL'], true) ? ' ' . $currency : ' CUP';
    return number_format((float)$n, 0, ',', ' ') . $cur;
}

/* Nombre legible de la moneda (para avisos y paneles). */
function currency_label(string $currency): string {
    return ['CUP' => 'CUP (pesos cubanos)', 'USD' => 'USD (dólares)', 'ZEL' => 'ZEL (Zelle)'][$currency] ?? $currency;
}

/* Formatea una tarjeta de 16 dígitos en grupos de 4 (XXXX XXXX XXXX XXXX).
   Si no es una tarjeta de 16 dígitos, la devuelve tal cual. */
function card_format(?string $num): string {
    $clean = preg_replace('/[\s\-]/', '', (string)$num);
    if ($clean && ctype_digit($clean) && strlen($clean) === 16) {
        return trim(chunk_split($clean, 4, ' '));
    }
    return (string)$num;
}

/* Valida el número de tarjeta/cuenta bancaria de Cuba: 16 dígitos.
   Acepta espacios o guiones dentro; devuelve el número limpio o null si no es válido. */
function card16_normalize(string $num): ?string {
    $clean = preg_replace('/[\s\-]/', '', trim($num));
    return ($clean && ctype_digit($clean) && strlen($clean) === 16) ? $clean : null;
}

/* Texto corto del método de pago del producto. */
function payment_label(string $pm): string {
    return ['efectivo' => 'Efectivo', 'transferencia' => 'Transferencia', 'ambos' => 'Efectivo o transferencia'][$pm] ?? ucfirst($pm);
}

/* ---------- Fecha legible ---------- */
function fdate(?string $dt): string {
    if (!$dt) return '—';
    $meses = [1=>'enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
    $t = strtotime($dt);
    if (!$t) return '—';
    return date('j', $t) . ' de ' . $meses[(int)date('n', $t)] . ' de ' . date('Y', $t) . ', ' . date('H:i', $t);
}

/* ---------- Slug ---------- */
function slug(string $s): string {
    $s = strtolower(trim($s));
    $s = iconv('UTF-8', 'ASCII//TRANSLIT', $s) ?: $s;
    $s = preg_replace('/[^a-z0-9]+/', '-', $s);
    return trim($s, '-') ?: 'tienda';
}

/* ---------- Cabeceras de seguridad ---------- */
function security_headers(): void {
    if (headers_sent()) return;
    header('X-Frame-Options: SAMEORIGIN');
    header('X-Content-Type-Options: nosniff');
    header('Referrer-Policy: strict-origin-when-cross-origin');
    header('Permissions-Policy: camera=(), microphone=(), geolocation=(self)');
    if (($_SERVER['HTTPS'] ?? '') === 'on') header('Strict-Transport-Security: max-age=31536000');
}

/* ---------- CSRF ---------- */
function csrf_token(): string {
    vlt_session_start();
    if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(32));
    return $_SESSION['csrf'];
}
function csrf_field(): string {
    return '<input type="hidden" name="csrf" value="' . csrf_token() . '">';
}
function csrf_check(): void {
    vlt_session_start();
    $t = $_POST['csrf'] ?? '';
    if (!$t || !hash_equals($_SESSION['csrf'] ?? '', $t)) {
        http_response_code(419);
        die('Sesión caducada: vuelve atrás y prueba otra vez.');
    }
}

/* ---------- Mensajes flash ---------- */
function flash(string $msg, string $type = 'ok'): void {
    vlt_session_start();
    $_SESSION['flash'][] = ['msg' => $msg, 'type' => $type];
}
function flash_get(): array {
    vlt_session_start();
    $f = $_SESSION['flash'] ?? [];
    unset($_SESSION['flash']);
    return $f;
}

/* ---------- Redirección ---------- */
function redirect(string $url): void {
    header('Location: ' . $url);
    exit;
}

/* ---------- Registro de seguridad ---------- */
function sec_log(string $event, string $detail = '', ?int $userId = null): void {
    try {
        db()->prepare('INSERT INTO security_log (user_id, ip, event, detail, created_at) VALUES (?,?,?,?,?)')
            ->execute([$userId, $_SERVER['REMOTE_ADDR'] ?? '', $event, mb_substr($detail, 0, 500), date('Y-m-d H:i:s')]);
    } catch (Throwable $e) { /* el registro de seguridad nunca debe romper la web */ }
}

/* ---------- Límite de peticiones (rate limit) por IP ---------- */
function rate_limit(string $action, int $max, int $windowSeconds): bool {
    $ip = $_SERVER['REMOTE_ADDR'] ?? '0';
    $key = $ip . '|' . $action;
    $st = db()->prepare('SELECT count, window_start FROM rate_limits WHERE ip_action = ?');
    $st->execute([$key]);
    $row = $st->fetch();
    $now = time();
    if (!$row || (strtotime($row['window_start']) + $windowSeconds) < $now) {
        db()->prepare('REPLACE INTO rate_limits (ip_action, count, window_start) VALUES (?,?,?)')
            ->execute([$key, 1, date('Y-m-d H:i:s', $now)]);
        return true;
    }
    if ($row['count'] >= $max) return false;
    db()->prepare('UPDATE rate_limits SET count = count + 1 WHERE ip_action = ?')->execute([$key]);
    return true;
}

/* ---------- Notificaciones internas ---------- */
function notify(int $userId, string $title, string $body, string $link = ''): void {
    db()->prepare('INSERT INTO notifications (user_id, title, body, link, is_read, created_at) VALUES (?,?,?,?,0,?)')
        ->execute([$userId, $title, $body, $link, date('Y-m-d H:i:s')]);
    // Copia al correo del usuario (solo si el SMTP está activado en el panel;
    // si no hay correo configurado esto no hace nada y no rompe nada)
    mail_notify_user($userId, $title, $body, $link);
}
function unread_count(int $userId): int {
    $st = db()->prepare('SELECT COUNT(*) c FROM notifications WHERE user_id = ? AND is_read = 0');
    $st->execute([$userId]);
    return (int)($st->fetch()['c'] ?? 0);
}

/* ---------- Suscripciones a mini tiendas (estilo canal de YouTube) ----------
   Cada usuario decide a qué tiendas SUSCRIBIRSE. Cuando una tienda publica
   una oferta, la notificación va SOLO a sus suscriptores: quien no está
   suscrito a esa tienda no recibe nada, aunque haya cien tiendas publicando. */
function store_subscribed(int $storeId, int $userId): bool {
    if ($storeId <= 0 || $userId <= 0) return false;
    $st = db()->prepare('SELECT 1 FROM store_subscriptions WHERE store_id = ? AND user_id = ?');
    $st->execute([$storeId, $userId]);
    return (bool)$st->fetch();
}
function store_subscribers_count(int $storeId): int {
    $st = db()->prepare('SELECT COUNT(*) c FROM store_subscriptions WHERE store_id = ?');
    $st->execute([$storeId]);
    return (int)($st->fetch()['c'] ?? 0);
}
/* Devuelve false si la tienda no existe o es del propio usuario (no tiene
   sentido suscribirse a tu propia tienda: tus ventas ya te llegan a ti). */
function store_subscribe(int $storeId, int $userId): bool {
    if ($storeId <= 0 || $userId <= 0) return false;
    $st = db()->prepare('SELECT owner_id FROM stores WHERE id = ?');
    $st->execute([$storeId]);
    $s = $st->fetch();
    if (!$s || (int)$s['owner_id'] === $userId) return false;
    try {
        db()->prepare('INSERT INTO store_subscriptions (store_id, user_id, created_at) VALUES (?,?,?)')
            ->execute([$storeId, $userId, date('Y-m-d H:i:s')]);
    } catch (Throwable $e) { /* ya estaba suscrito */ }
    return true;
}
function store_unsubscribe(int $storeId, int $userId): void {
    if ($storeId <= 0 || $userId <= 0) return;
    db()->prepare('DELETE FROM store_subscriptions WHERE store_id = ? AND user_id = ?')
        ->execute([$storeId, $userId]);
}

/* ---------- Estado de una mini tienda ---------- */
// 'activa' (suscripción pagada) | 'prueba' (dentro de los días gratis) | 'suspendida'
function store_status(array $store): string {
    // Los admins con tienda están exentos de pagar suscripción
    if (!empty($store['admin_exempt'])) return 'activa';
    $today = date('Y-m-d');
    if (!empty($store['subscription_until']) && $store['subscription_until'] >= $today) return 'activa';
    if (!empty($store['trial_until']) && $store['trial_until'] >= $today) return 'prueba';
    return 'suspendida';
}
function store_status_badge(array $store): string {
    $s = store_status($store);
    return $s === 'activa' ? '<span class="badge b-ok">Suscripción al día</span>'
         : ($s === 'prueba' ? '<span class="badge b-info">Prueba gratis</span>'
         : '<span class="badge b-warn">Suscripción pendiente</span>');
}

/* ---------- Foto principal de un producto ---------- */
function photos_of(?string $json): array {
    $a = json_decode((string)$json, true);
    return is_array($a) ? array_values(array_filter($a)) : [];
}
/* $up es el prefijo relativo (base_up() desde admin/) para que las imágenes
   se vean bien también dentro del panel de administración. */
function photo_of(?string $json, string $up = ''): string {
    $p = photos_of($json);
    return $up . ($p[0] ?? 'assets/img/no-foto.svg');
}

/* ---------- Prefijo relativo según la página actual ----------
   Devuelve '../' cuando la página vive dentro de admin/ (funciona tanto si la
   web está en la raíz del dominio como en un subdirectorio, ej: /klikcuba/). */
function base_up(): string {
    $d = trim(dirname($_SERVER['SCRIPT_NAME'] ?? ''), '/');
    return str_ends_with('/' . $d, '/admin') ? '../' : '';
}

/* Borra de forma segura un archivo subido dentro de uploads/ (nunca fuera). */
function delete_upload(?string $rel): void {
    if (!$rel) return;
    $rel = str_replace(['..', '\\'], '', (string)$rel);
    if (!str_starts_with($rel, 'uploads/')) return;
    $abs = __DIR__ . '/../' . $rel;
    if (is_file($abs)) @unlink($abs);
}

/* ---------- Subir una foto ---------- */
function upload_image(array $file, string $folder): ?string {
    if (($file['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_OK) return null;
    if (($file['size'] ?? 0) > MAX_UPLOAD_MB * 1024 * 1024) return null;
    $ext = strtolower(pathinfo($file['name'] ?? '', PATHINFO_EXTENSION));
    if (!in_array($ext, explode(',', ALLOWED_IMAGE_EXT), true)) return null;
    // Verifica que sea una imagen de verdad
    $info = @getimagesize($file['tmp_name']);
    if ($info === false) return null;
    $dir = __DIR__ . '/../uploads/' . $folder;
    if (!is_dir($dir)) mkdir($dir, 0775, true);
    $name = $folder . '-' . date('Ymd-His') . '-' . bin2hex(random_bytes(4)) . '.' . $ext;
    if (!move_uploaded_file($file['tmp_name'], $dir . '/' . $name)) return null;
    return 'uploads/' . $folder . '/' . $name;
}

/* ---------- Lista de fotos de la galería incluida ---------- */
function gallery_photos(): array {
    $dir = __DIR__ . '/../uploads/gallery';
    if (!is_dir($dir)) return [];
    $out = [];
    foreach (scandir($dir) ?: [] as $f) {
        if (preg_match('/\.(jpe?g|png|webp|gif)$/i', $f)) $out[] = 'uploads/gallery/' . $f;
    }
    sort($out, SORT_NATURAL | SORT_FLAG_CASE);
    return $out;
}

/* ---------- Ajustes clave/valor ---------- */
function setting_get(string $key, string $default = ''): string {
    $st = db()->prepare('SELECT value FROM settings WHERE k = ?');
    $st->execute([$key]);
    $v = $st->fetch();
    return $v ? $v['value'] : $default;
}
function setting_set(string $key, string $value): void {
    if (DB_DRIVER === 'mysql') {
        db()->prepare('INSERT INTO settings (k, value) VALUES (?,?) ON DUPLICATE KEY UPDATE value = VALUES(value)')->execute([$key, $value]);
    } else {
        db()->prepare('INSERT INTO settings (k, value) VALUES (?,?) ON CONFLICT(k) DO UPDATE SET value = excluded.value')->execute([$key, $value]);
    }
}

/* ---------- Datos de cobro del administrador (para transferencias) ---------- */
function payment_data(): array {
    $row = db()->query('SELECT * FROM payment_settings LIMIT 1')->fetch();
    return $row ?: [];
}
function payment_is_set(): bool {
    $p = payment_data();
    return !empty($p['card_number']);
}

/* ---------- Datos de cobro de los VENDEDORES (sus ventas son suyas) ----------
   El dinero de una venta por transferencia va DIRECTO a la cuenta del vendedor:
   la plataforma no intermedia el pago, solo cobra la suscripción mensual de la
   mini tienda. Cada vendedor configura sus cuentas en Mi Cuenta → Mis datos
   bancarios (tabla user_bank_accounts). */
function seller_pay_data(int $ownerId): ?array {
    $st = db()->prepare('SELECT * FROM user_bank_accounts WHERE user_id = ? AND is_active = 1 ORDER BY id DESC LIMIT 1');
    $st->execute([$ownerId]);
    $r = $st->fetch();
    return $r ?: null;
}
function store_pay_data(int $storeId): ?array {
    $st = db()->prepare('SELECT owner_id, name FROM stores WHERE id = ?');
    $st->execute([$storeId]);
    $s = $st->fetch();
    if (!$s) return null;
    $b = seller_pay_data((int)$s['owner_id']);
    return $b ? ['store_name' => $s['name'], 'bank' => $b] : null;
}

/* ---------- Auto-migración de columnas de ubicación ----------
   Idempotente: si ya está marcada como migrada en settings, no hace nada.
   Se llama desde auth.php al inicio de cada página. */
function migrate_location_columns(): void {
    $defs = [
        'users'  => ['default_province VARCHAR(60) NULL', 'default_municipality VARCHAR(80) NULL'],
        'stores' => ['province VARCHAR(60) NULL', 'municipality VARCHAR(80) NULL'],
        'orders' => ['province VARCHAR(60) NULL', 'municipality VARCHAR(80) NULL',
                     'delivery_lat DECIMAL(10,7) NULL', 'delivery_lng DECIMAL(10,7) NULL'],
    ];
    foreach ($defs as $table => $cols) {
        try {
            $existing = [];
            if (DB_DRIVER === 'mysql') {
                $rs = db()->query("SHOW COLUMNS FROM `$table`");
                while ($r = $rs->fetch()) $existing[] = strtolower($r['Field']);
            } else {
                $rs = db()->query("PRAGMA table_info($table)");
                while ($r = $rs->fetch()) $existing[] = strtolower($r['name']);
            }
        } catch (Throwable $e) { $existing = []; }
        foreach ($cols as $colDef) {
            $colName = strtolower(preg_split('/\s+/', trim($colDef))[0]);
            if (!in_array($colName, $existing, true)) {
                try { db()->exec("ALTER TABLE `$table` ADD COLUMN $colDef"); } catch (Throwable $e) { /* ya existe */ }
            }
        }
    }
    if (DB_DRIVER === 'mysql') {
        foreach (['stores' => ['province', 'municipality'], 'orders' => ['province', 'municipality']] as $t => $cols) {
            foreach ($cols as $c) {
                try { db()->exec("CREATE INDEX `idx_{$t}_{$c}` ON `$t` (`$c`)"); } catch (Throwable $e) {}
            }
        }
    }
}

function auto_migrate_location(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('location_migrated') === '1') return;
    try {
        migrate_location_columns();
        setting_set('location_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */ }
}

/* ---------- Migración de mensajeros KYC + inversiones + datos bancarios por admin ----------
   Crea las tablas nuevas con CREATE TABLE IF NOT EXISTS (idempotente).
   Se ejecuta una sola vez por instalación mediante el flag 'features_v2_migrated'. */
function migrate_features_v2(): void {
    $sql = [];
    if (DB_DRIVER === 'mysql') {
        $sql = [
            // Perfil KYC de mensajero (1 fila por usuario que se postula como mensajero)
            "CREATE TABLE IF NOT EXISTS messengers (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                full_name VARCHAR(120) NOT NULL,
                id_number VARCHAR(40) NULL,
                phone VARCHAR(40) NOT NULL,
                province VARCHAR(60) NOT NULL,
                municipality VARCHAR(80) NULL,
                address VARCHAR(240) NULL,
                vehicle VARCHAR(40) NULL DEFAULT 'bicicleta',
                id_front VARCHAR(300) NULL,
                id_back VARCHAR(300) NULL,
                face_photo VARCHAR(300) NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'pendiente',
                submitted_at DATETIME NOT NULL,
                reviewed_at DATETIME NULL,
                INDEX (user_id), INDEX (status), INDEX (province), INDEX (municipality)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Ofertas de mensajería publicadas por dueños de tienda
            "CREATE TABLE IF NOT EXISTS messenger_offers (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                store_id INT UNSIGNED NOT NULL,
                owner_id INT UNSIGNED NOT NULL,
                title VARCHAR(160) NOT NULL,
                description TEXT NULL,
                province VARCHAR(60) NULL,
                municipality VARCHAR(80) NULL,
                pay_cup INT NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'abierta',
                created_at DATETIME NOT NULL,
                INDEX (store_id), INDEX (owner_id), INDEX (status), INDEX (province), INDEX (municipality)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Postulaciones de mensajeros a ofertas
            "CREATE TABLE IF NOT EXISTS messenger_applications (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                offer_id INT UNSIGNED NOT NULL,
                messenger_id INT UNSIGNED NOT NULL,
                message VARCHAR(500) NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'pendiente',
                created_at DATETIME NOT NULL,
                reviewed_at DATETIME NULL,
                INDEX (offer_id), INDEX (messenger_id), INDEX (status)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Datos bancarios múltiples por admin (sustituye al payment_settings global para inversiones)
            "CREATE TABLE IF NOT EXISTS admin_bank_accounts (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                admin_id INT UNSIGNED NOT NULL,
                label VARCHAR(80) NOT NULL,
                bank_name VARCHAR(120) NOT NULL,
                account_number VARCHAR(60) NOT NULL,
                holder VARCHAR(120) NOT NULL,
                phone VARCHAR(40) NULL,
                is_active TINYINT NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL,
                INDEX (admin_id), INDEX (is_active)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Solicitudes de inversión
            "CREATE TABLE IF NOT EXISTS investments (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(20) NOT NULL,
                user_id INT UNSIGNED NOT NULL,
                amount_cup INT NOT NULL,
                target_admin_id INT UNSIGNED NULL,
                accepted_admin_id INT UNSIGNED NULL,
                transfer_id VARCHAR(80) NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'solicitada',
                admin_note VARCHAR(300) NULL,
                created_at DATETIME NOT NULL,
                accepted_at DATETIME NULL,
                processed_at DATETIME NULL,
                INDEX (user_id), INDEX (status), INDEX (code), INDEX (target_admin_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Datos bancarios personales de cualquier usuario (para cobrar sus ventas)
            "CREATE TABLE IF NOT EXISTS user_bank_accounts (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                label VARCHAR(80) NOT NULL,
                bank_name VARCHAR(120) NOT NULL,
                account_number VARCHAR(60) NOT NULL,
                holder VARCHAR(120) NOT NULL,
                phone VARCHAR(40) NULL,
                is_active TINYINT NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL,
                INDEX (user_id), INDEX (is_active)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
        ];
    } else {
        $sql = [
            "CREATE TABLE IF NOT EXISTS messengers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                full_name TEXT NOT NULL,
                id_number TEXT,
                phone TEXT NOT NULL,
                province TEXT NOT NULL,
                municipality TEXT,
                address TEXT,
                vehicle TEXT DEFAULT 'bicicleta',
                id_front TEXT, id_back TEXT, face_photo TEXT,
                status TEXT NOT NULL DEFAULT 'pendiente',
                submitted_at DATETIME NOT NULL,
                reviewed_at DATETIME
            )",
            "CREATE TABLE IF NOT EXISTS messenger_offers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id INTEGER NOT NULL,
                owner_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                province TEXT, municipality TEXT,
                pay_cup INTEGER,
                status TEXT NOT NULL DEFAULT 'abierta',
                created_at DATETIME NOT NULL
            )",
            "CREATE TABLE IF NOT EXISTS messenger_applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                offer_id INTEGER NOT NULL,
                messenger_id INTEGER NOT NULL,
                message TEXT,
                status TEXT NOT NULL DEFAULT 'pendiente',
                created_at DATETIME NOT NULL,
                reviewed_at DATETIME
            )",
            "CREATE TABLE IF NOT EXISTS admin_bank_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER NOT NULL,
                label TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                account_number TEXT NOT NULL,
                holder TEXT NOT NULL,
                phone TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL
            )",
            "CREATE TABLE IF NOT EXISTS investments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                amount_cup INTEGER NOT NULL,
                target_admin_id INTEGER,
                accepted_admin_id INTEGER,
                transfer_id TEXT,
                status TEXT NOT NULL DEFAULT 'solicitada',
                admin_note TEXT,
                created_at DATETIME NOT NULL,
                accepted_at DATETIME,
                processed_at DATETIME
            )",
            // Datos bancarios personales de cualquier usuario (para cobrar sus ventas)
            "CREATE TABLE IF NOT EXISTS user_bank_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                label TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                account_number TEXT NOT NULL,
                holder TEXT NOT NULL,
                phone TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL
            )",
        ];
    }
    foreach ($sql as $q) {
        try { db()->exec($q); } catch (Throwable $e) { /* ya existe */ }
    }
    // Eliminación del sistema de billetera (unificado con inversiones):
    // las recargas ya no existen; el saldo solo entra por inversiones aprobadas.
    try { db()->exec("DROP TABLE IF EXISTS topups"); } catch (Throwable $e) {}
    // Columna review_note en messengers (nota del admin al rechazar)
    try {
        $has = false;
        if (DB_DRIVER === 'mysql') {
            $rs = db()->query("SHOW COLUMNS FROM messengers LIKE 'review_note'");
            $has = $rs && $rs->fetch();
        } else {
            $rs = db()->query("PRAGMA table_info(messengers)");
            while ($r = $rs->fetch()) if (strtolower($r['name']) === 'review_note') $has = true;
        }
        if (!$has) db()->exec("ALTER TABLE messengers ADD COLUMN review_note VARCHAR(300) NULL");
    } catch (Throwable $e) {}
    // Columna para eximir a los admins del pago de suscripción de tienda
    try {
        $has = false;
        if (DB_DRIVER === 'mysql') {
            $rs = db()->query("SHOW COLUMNS FROM stores LIKE 'admin_exempt'");
            $has = $rs && $rs->fetch();
        } else {
            $rs = db()->query("PRAGMA table_info(stores)");
            while ($r = $rs->fetch()) if (strtolower($r['name']) === 'admin_exempt') $has = true;
        }
        if (!$has) db()->exec("ALTER TABLE stores ADD COLUMN admin_exempt TINYINT NOT NULL DEFAULT 0");
    } catch (Throwable $e) {}

    // --- Migración v3: ubicación de tienda + moneda y método de pago del producto ---
    // stores: address, lat, lng (+ UNIQUE owner para 1 tienda por usuario)
    foreach (['address' => "VARCHAR(240) NULL", 'lat' => "DECIMAL(10,7) NULL", 'lng' => "DECIMAL(10,7) NULL"] as $col => $def) {
        try {
            $has = false;
            if (DB_DRIVER === 'mysql') {
                $rs = db()->query("SHOW COLUMNS FROM stores LIKE " . db()->quote($col));
                $has = $rs && $rs->fetch();
            } else {
                $rs = db()->query("PRAGMA table_info(stores)");
                while ($r = $rs->fetch()) if (strtolower($r['name']) === $col) $has = true;
            }
            if (!$has) db()->exec("ALTER TABLE stores ADD COLUMN $col $def");
        } catch (Throwable $e) {}
    }
    // UNIQUE(owner_id) en stores (1 tienda por usuario) — solo si no existe ya
    try {
        if (DB_DRIVER === 'mysql') {
            $rs = db()->query("SHOW INDEX FROM stores WHERE Key_name = 'uq_owner'");
            if (!$rs || !$rs->fetch()) db()->exec("ALTER TABLE stores ADD UNIQUE KEY uq_owner (owner_id)");
        } else {
            $rs = db()->query("PRAGMA index_list(stores)");
            $has = false; while ($r = $rs->fetch()) if ($r['name'] === 'uq_stores_owner') $has = true;
            if (!$has) db()->exec("CREATE UNIQUE INDEX uq_stores_owner ON stores(owner_id)");
        }
    } catch (Throwable $e) { /* ya hay duplicados: el admin los resuelve a mano */ }
    // products: currency, payment_method
    foreach (['currency' => "VARCHAR(8) NOT NULL DEFAULT 'CUP'", 'payment_method' => "VARCHAR(20) NOT NULL DEFAULT 'efectivo'"] as $col => $def) {
        try {
            $has = false;
            if (DB_DRIVER === 'mysql') {
                $rs = db()->query("SHOW COLUMNS FROM products LIKE " . db()->quote($col));
                $has = $rs && $rs->fetch();
            } else {
                $rs = db()->query("PRAGMA table_info(products)");
                while ($r = $rs->fetch()) if (strtolower($r['name']) === $col) $has = true;
            }
            if (!$has) db()->exec("ALTER TABLE products ADD COLUMN $col $def");
        } catch (Throwable $e) {}
    }
}

function auto_migrate_features_v2(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('features_v2_migrated') === '1') return;
    try {
        migrate_features_v2();
        setting_set('features_v2_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */ }
}

/* ---------- Migración v4: avatar de usuario + tiendas de admins exentas ----------
   - users.avatar: foto de perfil que el usuario sube desde Mi Cuenta.
   - Reparación: toda tienda cuyo dueño sea administrador queda exenta de pagar
     la suscripción mensual (los admins no pagan por su mini tienda). */
function migrate_v4(): void {
    try {
        $has = false;
        if (DB_DRIVER === 'mysql') {
            $rs = db()->query("SHOW COLUMNS FROM users LIKE 'avatar'");
            $has = $rs && $rs->fetch();
        } else {
            $rs = db()->query("PRAGMA table_info(users)");
            while ($r = $rs->fetch()) if (strtolower($r['name']) === 'avatar') $has = true;
        }
        if (!$has) db()->exec("ALTER TABLE users ADD COLUMN avatar VARCHAR(300) NULL");
    } catch (Throwable $e) { /* ya existe */ }
    try {
        db()->exec("UPDATE stores SET admin_exempt = 1 WHERE owner_id IN (SELECT id FROM users WHERE role = 'admin')");
    } catch (Throwable $e) { /* nunca romper la web */ }
}

function auto_migrate_v4(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('v4_migrated') === '1') return;
    try {
        migrate_v4();
        setting_set('v4_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */ }
}

/* Añade una columna a una tabla si todavía no existe (MySQL y SQLite). */
function db_add_column(string $table, string $col, string $mysqlDef, ?string $sqliteDef = null): void {
    try {
        $has = false;
        if (DB_DRIVER === 'mysql') {
            $rs = db()->query("SHOW COLUMNS FROM $table LIKE " . db()->quote($col));
            $has = $rs && $rs->fetch();
        } else {
            $rs = db()->query("PRAGMA table_info($table)");
            while ($r = $rs->fetch()) if (strtolower($r['name']) === strtolower($col)) $has = true;
        }
        if (!$has) db()->exec("ALTER TABLE $table ADD COLUMN $col " . ($sqliteDef ?? $mysqlDef));
    } catch (Throwable $e) { /* ya existe */ }
}

/* ---------- Migración v5: estrellas de las mini tiendas + entregas con mensajero ----------
   - store_reviews: valoración de 1 a 5 estrellas + comentario, una por tienda y pedido.
   - orders: mensajero asignado (messenger_id), estado de la entrega (delivery_state),
     confirmación del comprador (buyer_confirmed, confirmed_at).
   - stores: rating_sum y rating_count para ordenar los productos por estrellas. */
function migrate_v5(): void {
    if (DB_DRIVER === 'mysql') {
        db()->exec("CREATE TABLE IF NOT EXISTS store_reviews (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            store_id INT UNSIGNED NOT NULL,
            order_id INT UNSIGNED NOT NULL,
            user_id INT UNSIGNED NOT NULL,
            rating TINYINT NOT NULL DEFAULT 5,
            comment VARCHAR(600) NULL,
            created_at DATETIME NOT NULL,
            UNIQUE KEY uq_review (store_id, order_id),
            INDEX (store_id), INDEX (order_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
    } else {
        db()->exec("CREATE TABLE IF NOT EXISTS store_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store_id INTEGER NOT NULL,
            order_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL DEFAULT 5,
            comment TEXT,
            created_at DATETIME NOT NULL,
            UNIQUE (store_id, order_id)
        )");
    }
    db_add_column('orders', 'messenger_id', 'INT UNSIGNED NULL', 'INTEGER');
    db_add_column('orders', 'delivery_state', "VARCHAR(20) NOT NULL DEFAULT 'pendiente'", "TEXT NOT NULL DEFAULT 'pendiente'");
    db_add_column('orders', 'buyer_confirmed', 'TINYINT NOT NULL DEFAULT 0', 'INTEGER NOT NULL DEFAULT 0');
    db_add_column('orders', 'confirmed_at', 'DATETIME NULL', 'DATETIME');
    db_add_column('stores', 'rating_sum', 'INT NOT NULL DEFAULT 0', 'INTEGER NOT NULL DEFAULT 0');
    db_add_column('stores', 'rating_count', 'INT NOT NULL DEFAULT 0', 'INTEGER NOT NULL DEFAULT 0');
    // Los pedidos ya entregados antes de esta migración quedan como entrega completada
    try { db()->exec("UPDATE orders SET delivery_state = 'entregada' WHERE status = 'entregado' AND delivery_state = 'pendiente'"); } catch (Throwable $e) {}
}

function auto_migrate_v5(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('v5_migrated') === '1') return;
    try {
        migrate_v5();
        setting_set('v5_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */ }
}

/* ---------- Migración v6: cuentas bancarias de los vendedores ----------
   user_bank_accounts: datos donde los clientes transfieren DIRECTO el dinero
   de sus compras a cada vendedor (las ventas son del vendedor; la plataforma
   solo cobra la suscripción mensual de la mini tienda). */
function migrate_v6(): void {
    if (DB_DRIVER === 'mysql') {
        db()->exec("CREATE TABLE IF NOT EXISTS user_bank_accounts (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            user_id INT UNSIGNED NOT NULL,
            label VARCHAR(80) NOT NULL,
            bank_name VARCHAR(120) NOT NULL,
            account_number VARCHAR(60) NOT NULL,
            holder VARCHAR(120) NOT NULL,
            phone VARCHAR(40) NULL,
            is_active TINYINT NOT NULL DEFAULT 1,
            created_at DATETIME NOT NULL,
            INDEX (user_id), INDEX (is_active)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
    } else {
        db()->exec("CREATE TABLE IF NOT EXISTS user_bank_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            label TEXT NOT NULL,
            bank_name TEXT NOT NULL,
            account_number TEXT NOT NULL,
            holder TEXT NOT NULL,
            phone TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        )");
    }
}

function auto_migrate_v6(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('v6_migrated') === '1') return;
    try {
        migrate_v6();
        setting_set('v6_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */ }
}

/* ---------- Estrellas y valoraciones de las mini tiendas ---------- */
/* Media de estrellas de una tienda (fila de stores con rating_sum y rating_count). */
function store_rating_avg(?array $store): float {
    if (!$store || (int)($store['rating_count'] ?? 0) <= 0) return 0.0;
    return round((int)$store['rating_sum'] / (int)$store['rating_count'], 1);
}

/* HTML de 5 estrellas: llenas según la media, con contador opcional. */
function stars_html(float $avg, ?int $count = null): string {
    $avg = max(0.0, min(5.0, $avg));
    $out = '<span class="stars" title="' . $avg . ' de 5 estrellas">';
    for ($i = 1; $i <= 5; $i++) {
        $out .= '<span class="' . ($avg >= $i - 0.25 ? 'st-on' : 'st-off') . '">★</span>';
    }
    $out .= '</span>';
    if ($count !== null && $count > 0) $out .= ' <span class="stars-n">(' . (int)$count . ')</span>';
    return $out;
}

/* Guarda (o actualiza) la valoración de un pedido sobre una tienda y recalcula la media. */
function save_store_review(int $storeId, int $orderId, int $userId, int $rating, string $comment): void {
    $rating = max(1, min(5, $rating));
    $st = db()->prepare('SELECT * FROM store_reviews WHERE store_id = ? AND order_id = ?');
    $st->execute([$storeId, $orderId]);
    $old = $st->fetch();
    if ($old) {
        db()->prepare('UPDATE store_reviews SET rating = ?, comment = ?, created_at = ? WHERE id = ?')
            ->execute([$rating, $comment, date('Y-m-d H:i:s'), (int)$old['id']]);
        db()->prepare('UPDATE stores SET rating_sum = MAX(0, rating_sum + ?) WHERE id = ?')
            ->execute([$rating - (int)$old['rating'], $storeId]);
    } else {
        db()->prepare('INSERT INTO store_reviews (store_id, order_id, user_id, rating, comment, created_at) VALUES (?,?,?,?,?,?)')
            ->execute([$storeId, $orderId, $userId, $rating, $comment, date('Y-m-d H:i:s')]);
        db()->prepare('UPDATE stores SET rating_sum = rating_sum + ?, rating_count = rating_count + 1 WHERE id = ?')
            ->execute([$rating, $storeId]);
    }
}

/* Perfil de mensajero aprobado de un usuario (o null si no lo tiene). */
function approved_messenger(int $userId): ?array {
    $st = db()->prepare("SELECT * FROM messengers WHERE user_id = ? AND status = 'aprobado' LIMIT 1");
    $st->execute([$userId]);
    return $st->fetch() ?: null;
}

/* ---------- Helpers de ubicación ---------- */

/* Determina la ubicación de búsqueda del visitante actual (sesión + cuenta).
   Devuelve ['province'=>slug|null, 'municipality'=>slug|null, 'source'=>texto]. */
function user_location(): array {
    $u = current_user();
    if ($u && !empty($u['default_province'])) {
        return ['province' => $u['default_province'], 'municipality' => $u['default_municipality'] ?? null, 'source' => 'cuenta'];
    }
    if (!empty($_SESSION['loc_province'])) {
        return ['province' => $_SESSION['loc_province'], 'municipality' => $_SESSION['loc_municipality'] ?? null, 'source' => 'sesion'];
    }
    return ['province' => null, 'municipality' => null, 'source' => 'ninguna'];
}

/* Construye la cláusula SQL de filtrado por ubicación para productos con store.
   Prioridad: municipio → provincia → provincias cercanas → todas.
   Devuelve ['sql' => string, 'params' => array, 'label' => string]. */
function location_filter_products(string $locProv, ?string $locMuni): array {
    if (!$locProv) return ['sql' => '', 'params' => [], 'label' => 'Todo el país'];
    if ($locMuni) {
        // mismo municipio primero, luego resto de la provincia
        return [
            'sql' => ' AND s.municipality = ?',
            'params' => [$locMuni],
            'label' => municipality_name($locProv, $locMuni) . ' (' . province_name($locProv) . ')',
        ];
    }
    return [
        'sql' => ' AND s.province = ?',
        'params' => [$locProv],
        'label' => province_name($locProv),
    ];
}

/* Genera enlace a Google Maps con coordenadas o dirección. */
function maps_link(?string $lat, ?string $lng, ?string $address = null, ?string $province = null, ?string $municipality = null): string {
    if ($lat !== null && $lat !== '' && $lng !== null && $lng !== '') {
        return 'https://www.google.com/maps/search/?api=1&query=' . urlencode($lat . ',' . $lng);
    }
    $q = trim(($address ?? '') . ', ' . municipality_name($province, $municipality) . ', ' . province_name($province) . ', Cuba', ', ');
    if ($q === '—') $q = 'Cuba';
    return 'https://www.google.com/maps/search/?api=1&query=' . urlencode($q);
}

/* Mapa de Google incrustado (iframe, sin API key) para que el mensajero vea
   dónde entregar. Usa las coordenadas si existen; si no, la dirección completa. */
function google_maps_embed(?string $lat, ?string $lng, ?string $address = null, ?string $province = null, ?string $municipality = null, int $h = 280): string {
    if ($lat !== null && $lat !== '' && $lng !== null && $lng !== '') {
        $q = $lat . ',' . $lng;
    } else {
        $parts = array_values(array_filter(
            [$address ?? '', municipality_name($province, $municipality), province_name($province), 'Cuba'],
            fn($x) => $x && $x !== '—'
        ));
        $q = implode(', ', $parts) ?: 'Cuba';
    }
    $src = 'https://maps.google.com/maps?q=' . urlencode($q) . '&z=15&output=embed';
    return '<iframe class="gmap" src="' . e($src) . '" loading="lazy" allowfullscreen '
        . 'title="Mapa de la entrega" referrerpolicy="no-referrer-when-downgrade" '
        . 'style="width:100%;height:' . (int)$h . 'px;border:1px solid var(--violet-border);border-radius:10px"></iframe>';
}

/* ---------- URL relativa para enlaces ---------- */
function url(string $path = ''): string {
    return $path;
}

/* ---------- Categorías ---------- */
function top_categories(int $limit = 6): array {
    return db()->query('SELECT * FROM categories ORDER BY id LIMIT ' . (int)$limit)->fetchAll();
}
function category_by_slug(string $slug): ?array {
    $st = db()->prepare('SELECT * FROM categories WHERE slug = ?');
    $st->execute([$slug]);
    return $st->fetch() ?: null;
}

/* ============================================================
   ICONOS SVG (estilo Lucide / Feather — limpio y profesional,
   como el que usan Amazon, Shopify y tiendas modernas).
   Sustituyen a los emojis Unicode para una imagen más realista.
   ============================================================ */
function icon(string $name, int $size = 20, ?string $class = null): string {
    static $paths = [
        'shopping-cart' => '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
        'wallet' => '<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M16 12h.01"/><path d="M3 9h18"/>',
        'store' => '<path d="M2 7l1-4h18l1 4"/><path d="M4 7v13a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1V7"/><path d="M2 7a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0"/>',
        'flame' => '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
        'sparkles' => '<path d="M9.94 14.06A2 2 0 0 0 8.5 12.62l-5.13-1.32a.5.5 0 0 1 0-.96L8.5 8.94A2 2 0 0 0 9.94 7.5l1.32-5.13a.5.5 0 0 1 .96 0L13.5 7.5a2 2 0 0 0 1.44 1.44l5.13 1.32a.5.5 0 0 1 0 .96l-5.13 1.32a2 2 0 0 0-1.44 1.44l-1.32 5.13a.5.5 0 0 1-.96 0z"/>',
        'sprout' => '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/>',
        'leaf' => '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6"/>',
        'receipt' => '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M8 7h8"/><path d="M8 11h8"/><path d="M8 15h5"/>',
        'banknote' => '<rect width="20" height="12" x="2" y="6" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>',
        'landmark' => '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
        'user' => '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        'users' => '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
        'phone' => '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
        'map-pin' => '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
        'message-circle' => '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
        'package' => '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
        'bar-chart' => '<line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/>',
        'shield' => '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
        'key' => '<path d="m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4"/><path d="m21 2-9.6 9.6"/><circle cx="7.5" cy="15.5" r="5.5"/>',
        'check' => '<polyline points="20 6 9 17 4 12"/>',
        'x' => '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
        'laptop' => '<path d="M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9m16 0H4m16 0 1.28 2.55a1 1 0 0 1-.9 1.45H3.62a1 1 0 0 1-.9-1.45L4 16"/>',
        'home' => '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
        'shirt' => '<path d="M20.38 3.46 16 2a4 4 0 0 1-8 0L3.62 3.46a2 2 0 0 0-1.34 2.23l.58 3.47a1 1 0 0 0 .99.84H6v10c0 1.1.9 2 2 2h8a2 2 0 0 0 2-2V10h2.15a1 1 0 0 0 .99-.84l.58-3.47a2 2 0 0 0-1.34-2.23z"/>',
        'footprints' => '<path d="M4 16v-2.38C4 11.5 2.97 10.5 3 8c.03-2.72 1.49-6 4.5-6C9.37 2 10 3.8 10 5.5c0 3.11-2 5.66-2 7.68V16a2 2 0 1 1-4 0Z"/><path d="M20 20v-2.38c0-2.12 2-4.57 2-7.68 0-1.7-.63-3.5-2.5-3.5-3.03 0-4.47 3.28-4.5 6-.03 2.5 1 4.5 1 6.38a2 2 0 1 0 4 0Z"/><path d="M16 17h4"/><path d="M4 13h4"/>',
        'wrench' => '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
        'music' => '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
        'tv' => '<rect x="2" y="7" width="20" height="15" rx="2" ry="2"/><polyline points="17 2 12 7 7 2"/>',
        'gamepad' => '<line x1="6" x2="10" y1="11" y2="11"/><line x1="8" x2="8" y1="9" y2="13"/><line x1="15" x2="15.01" y1="12" y2="12"/><line x1="18" x2="18.01" y1="10" y2="10"/><path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59c-.01.05-.01.1-.02.15C2.6 9.42 2 14.46 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.42.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.55-.6-6.58-.68-7.26-.01-.05-.01-.1-.02-.15A4 4 0 0 0 17.32 5z"/>',
        'palette' => '<circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/><circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.93 0 1.65-.75 1.65-1.69 0-.44-.18-.83-.44-1.13-.29-.29-.44-.65-.44-1.12a1.64 1.64 0 0 1 1.67-1.67h1.99c3.05 0 5.55-2.5 5.55-5.55C21.97 6.01 17.46 2 12 2z"/>',
        'dribbble' => '<circle cx="12" cy="12" r="10"/><path d="M19.13 5.09C15.22 9.14 10 10.44 2.25 10.94"/><path d="M21.75 12.84c-6.62-1.41-12.14 1-16.38 6.32"/><path d="M8.56 2.75c4.37 6 6 9.42 8 17.72"/>',
        'tag' => '<path d="M12.59 2.59A2 2 0 0 0 11.17 2H4a2 2 0 0 0-2 2v7.17a2 2 0 0 0 .59 1.42l8.7 8.7a2.43 2.43 0 0 0 3.42 0l6.58-6.58a2.43 2.43 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
        'save' => '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/>',
        'refresh' => '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M3 21v-5h5"/>',
        'search' => '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
        'bell' => '<path d="M18 8a6 6 0 1 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
        'alert' => '<path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" x2="12" y1="9" y2="13"/><line x1="12" x2="12.01" y1="17" y2="17"/>',
        'trending-up' => '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
        'bike' => '<circle cx="5.5" cy="17.5" r="3.5"/><circle cx="18.5" cy="17.5" r="3.5"/><path d="M15 6a1 1 0 1 0 0-2 1 1 0 0 0 0 2zm-3 11.5V14l-3-3 4-3 2 3h2"/>',
        'megaphone' => '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
        'credit-card' => '<rect width="20" height="14" x="2" y="5" rx="2"/><line x1="2" x2="22" y1="10" y2="10"/>',
        'camera' => '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
        'mail' => '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
        'history' => '<path d="M3 3v5h5"/><path d="M3.05 13A9 9 0 1 0 6 5.3L3 8"/><path d="M12 7v5l4 2"/>',
        'info' => '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
        'edit' => '<path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.12 2.12 0 0 1 3 3L12 15l-4 1 1-4Z"/>',
        'trash' => '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
        'arrow-left' => '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
        'lock' => '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
        'send' => '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
        'eye' => '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
        'life-buoy' => '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="4.93" y1="4.93" x2="9.17" y2="9.17"/><line x1="14.83" y1="14.83" x2="19.07" y2="19.07"/><line x1="14.83" y1="9.17" x2="19.07" y2="4.93"/><line x1="4.93" y1="19.07" x2="9.17" y2="14.83"/>',
        'plus' => '<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>',
        'bug' => '<path d="m8 2 1.88 1.88"/><path d="M14.12 3.88 16 2"/><path d="M9 7.13v-1a3.003 3.003 0 1 1 6 0v1"/><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"/><path d="M12 20v-9"/><path d="M6.53 9C4.6 8.8 3 7.1 3 5"/><path d="M6 13.12H3"/><path d="M21 12h-3"/><path d="M21 19h-3"/><path d="M3 21h3"/><path d="M17.47 5C19.4 5.2 21 6.9 21 9"/>',
        'lightbulb' => '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/>',
        'chevron-left' => '<polyline points="15 18 9 12 15 6"/>',
    ];
    $body = $paths[$name] ?? $paths['tag'];
    $cls = $class !== null ? ' class="' . htmlspecialchars($class, ENT_QUOTES) . '"' : '';
    return '<svg width="' . $size . '" height="' . $size . '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"' . $cls . '>' . $body . '</svg>';
}

/* Mapeo de categorías (por slug) a icono SVG; si no hay, usa el emoji de la BD. */
function category_icon(?string $slug, ?string $emoji = null, int $size = 26): string {
    $map = [
        'electronica' => 'tv', 'computadoras' => 'laptop', 'hogar-y-cocina' => 'home',
        'ropa' => 'shirt', 'calzado' => 'footprints', 'belleza' => 'palette',
        'deportes' => 'dribbble', 'juguetes' => 'gamepad', 'herramientas' => 'wrench',
        'musica' => 'music',
    ];
    if ($slug && isset($map[$slug])) {
        return '<span class="cat-ic">' . icon($map[$slug], $size) . '</span>';
    }
    return '<span class="cat-ic">' . icon('tag', $size) . '</span>';
}

/* ============================================================
 * ensure_core_tables() — crea tablas críticas si faltan.
 * Defensivo: no depende del flag 'features_v2_migrated'. Si por
 * cualquier motivo una migración se marcó como hecha pero una tabla
 * no se creó (bug histórico), esto la crea ahora mismo.
 * Se ejecuta en cada petición (es barato: IF NOT EXISTS + caché en
 * static). Así se arreglan errores tipo "no deja crear mini tienda"
 * cuando falta user_bank_accounts.
 * ============================================================ */
function ensure_core_tables(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;

    // Lista de tablas críticas con su CREATE. IF NOT EXISTS => idempotente.
    if (DB_DRIVER === 'mysql') {
        $ddl = [
            "CREATE TABLE IF NOT EXISTS user_bank_accounts (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                label VARCHAR(80) NOT NULL,
                bank_name VARCHAR(120) NOT NULL,
                account_number VARCHAR(60) NOT NULL,
                holder VARCHAR(120) NOT NULL,
                phone VARCHAR(40) NULL,
                is_active TINYINT NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL,
                INDEX (user_id), INDEX (is_active)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS email_verifications (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                code VARCHAR(10) NOT NULL,
                expires_at DATETIME NOT NULL,
                verified TINYINT NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL,
                INDEX (user_id), INDEX (code)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS security_log (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NULL,
                ip VARCHAR(45) NULL,
                event VARCHAR(60) NOT NULL,
                detail VARCHAR(300) NULL,
                created_at DATETIME NOT NULL,
                INDEX (user_id), INDEX (event), INDEX (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS rate_limits (
                ip_action VARCHAR(120) PRIMARY KEY,
                count INT NOT NULL DEFAULT 0,
                window_start DATETIME NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS password_resets (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                code VARCHAR(10) NOT NULL,
                expires_at DATETIME NOT NULL,
                used TINYINT NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL,
                INDEX (user_id), INDEX (code)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS user_sessions (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                token VARCHAR(128) NOT NULL,
                ip VARCHAR(45) NULL,
                user_agent VARCHAR(250) NULL,
                created_at DATETIME NOT NULL,
                last_seen DATETIME NULL,
                INDEX (user_id), INDEX (token)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS notifications (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                user_id INT UNSIGNED NOT NULL,
                title VARCHAR(160) NOT NULL,
                body TEXT NULL,
                link VARCHAR(200) NULL,
                is_read TINYINT NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL,
                INDEX (user_id), INDEX (is_read)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS support_tickets (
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
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            "CREATE TABLE IF NOT EXISTS support_replies (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                ticket_id INT UNSIGNED NOT NULL,
                user_id INT UNSIGNED NOT NULL,
                author_name VARCHAR(100) NOT NULL,
                is_admin TINYINT(1) NOT NULL DEFAULT 0,
                body VARCHAR(1000) NOT NULL,
                created_at DATETIME NOT NULL,
                INDEX (ticket_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Suscripciones a mini tiendas (estilo canal de YouTube): el usuario
            // elige a qué tiendas quiere seguir y SOLO esas le notifican cuando
            // publican una oferta. Única por (tienda, usuario).
            "CREATE TABLE IF NOT EXISTS store_subscriptions (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                store_id INT UNSIGNED NOT NULL,
                user_id INT UNSIGNED NOT NULL,
                created_at DATETIME NOT NULL,
                UNIQUE KEY uq_sub (store_id, user_id),
                INDEX (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
            // Noticias/anuncios del panel (Admin → Noticias). Sin esta tabla la
            // página caía con HTTP 500 al abrirla o al publicar un anuncio
            // (era la única tabla crítica que no estaba en esta lista).
            "CREATE TABLE IF NOT EXISTS news (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                admin_id INT UNSIGNED NOT NULL,
                title VARCHAR(200) NOT NULL,
                body TEXT NULL,
                recipients INT NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL,
                INDEX (admin_id), INDEX (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4",
        ];
    } else {
        // SQLite
        $ddl = [
            "CREATE TABLE IF NOT EXISTS user_bank_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                label TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                account_number TEXT NOT NULL,
                holder TEXT NOT NULL,
                phone TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL
            )",
            "CREATE TABLE IF NOT EXISTS email_verifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                code TEXT NOT NULL,
                expires_at DATETIME NOT NULL,
                verified INTEGER NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL
            )",
            "CREATE TABLE IF NOT EXISTS support_tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                type TEXT NOT NULL DEFAULT 'soporte',
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'abierto',
                priority TEXT NOT NULL DEFAULT 'normal',
                created_at DATETIME NOT NULL,
                updated_at DATETIME
            )",
            "CREATE INDEX IF NOT EXISTS idx_support_user ON support_tickets(user_id)",
            "CREATE INDEX IF NOT EXISTS idx_support_status ON support_tickets(status)",
            "CREATE TABLE IF NOT EXISTS support_replies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                author_name TEXT NOT NULL,
                is_admin INTEGER NOT NULL DEFAULT 0,
                body TEXT NOT NULL,
                created_at DATETIME NOT NULL
            )",
            "CREATE INDEX IF NOT EXISTS idx_support_replies_ticket ON support_replies(ticket_id)",
            // Suscripciones a mini tiendas (versión SQLite)
            "CREATE TABLE IF NOT EXISTS store_subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                created_at DATETIME NOT NULL
            )",
            "CREATE UNIQUE INDEX IF NOT EXISTS uq_sub_store_user ON store_subscriptions(store_id, user_id)",
            "CREATE INDEX IF NOT EXISTS idx_sub_user ON store_subscriptions(user_id)",
            "CREATE TABLE IF NOT EXISTS news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                body TEXT,
                recipients INTEGER NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL
            )",
        ];
    }
    foreach ($ddl as $q) {
        try { db()->exec($q); } catch (Throwable $e) { /* ya existe o sin permiso */ }
    }

    // Columna email_verified en users (para el flujo de verificación de correo
    // al registrarse). Si no existe, se añade con valor por defecto 1 (=verificado)
    // para no bloquear a las cuentas existentes que se crearon antes de este cambio.
    try {
        $has = false;
        if (DB_DRIVER === 'mysql') {
            $rs = db()->query("SHOW COLUMNS FROM users LIKE 'email_verified'");
            $has = $rs && $rs->fetch();
        } else {
            $rs = db()->query("PRAGMA table_info(users)");
            while ($r = $rs->fetch()) if (strtolower($r['name']) === 'email_verified') $has = true;
        }
        if (!$has) {
            if (DB_DRIVER === 'mysql') {
                db()->exec("ALTER TABLE users ADD COLUMN email_verified TINYINT NOT NULL DEFAULT 1");
            } else {
                db()->exec("ALTER TABLE users ADD COLUMN email_verified INTEGER NOT NULL DEFAULT 1");
            }
        }
    } catch (Throwable $e) {}

    // Teléfono de contacto PÚBLICO de la tienda: el dueño lo pone en Mi Tienda
    // y los compradores lo ven en la ficha de la tienda para llamarlo directo.
    db_add_column('stores', 'contact_phone', 'VARCHAR(40) NULL');

    // Tablas/columnas de la migración v2 (mensajeros KYC, inversiones, bancos
    // por admin) re-ejecutadas SIEMPRE: esa migración corre una sola vez por
    // flag ('features_v2_migrated') y si el flag quedó marcado sin las tablas
    // creadas, esas páginas caían con 500 para siempre. Es idempotente
    // (CREATE IF NOT EXISTS + SHOW COLUMNS), así que no cuesta nada repetirla.
    try { migrate_features_v2(); } catch (Throwable $e) { /* nunca romper la web */ }

    // Por si existiera ya una tabla news antigua sin la columna recipients.
    db_add_column('news', 'recipients', 'INT NOT NULL DEFAULT 0', 'INTEGER NOT NULL DEFAULT 0');

    // Anuncios largos: MySQL estricto rechaza con error 1406 (Data too long)
    // cualquier texto más largo que un VARCHAR. El body de las notificaciones
    // y de las noticias debe ser TEXT (65 mil caracteres) porque el panel
    // admite anuncios sin límite. En SQLite no aplica (TEXT no mide longitud).
    if (DB_DRIVER === 'mysql') {
        foreach ([['notifications', 'body'], ['news', 'body']] as [$t, $c]) {
            try {
                $rs = db()->query("SHOW COLUMNS FROM $t LIKE " . db()->quote($c));
                $r = $rs ? $rs->fetch() : null;
                if ($r && stripos((string)$r['Type'], 'text') === false) {
                    // No es TEXT (p.ej. VARCHAR(500)): se ensancha una vez.
                    db()->exec("ALTER TABLE $t MODIFY $c TEXT NULL");
                }
            } catch (Throwable $e) { /* nunca romper la web */ }
        }
    }
}

/* ============================================================
 * Helpers de verificación de correo (registro de cuenta)
 * ============================================================ */
function create_email_verification_code(int $userId): string {
    $code = (string)random_int(100000, 999999);
    // Limpiamos códigos viejos del usuario y creamos uno nuevo
    try { db()->prepare('DELETE FROM email_verifications WHERE user_id = ?')->execute([$userId]); } catch (Throwable $e) {}
    db()->prepare('INSERT INTO email_verifications (user_id, code, expires_at, verified, created_at) VALUES (?,?,?,0,?)')
        ->execute([$userId, $code, date('Y-m-d H:i:s', time() + 24 * 3600), date('Y-m-d H:i:s')]);
    return $code;
}

function verify_email_code(int $userId, string $code): bool {
    $st = db()->prepare('SELECT * FROM email_verifications WHERE user_id = ? AND code = ? AND verified = 0 AND expires_at > ?');
    $st->execute([$userId, $code, date('Y-m-d H:i:s')]);
    $row = $st->fetch();
    if (!$row) return false;
    db()->prepare('UPDATE email_verifications SET verified = 1 WHERE id = ?')->execute([(int)$row['id']]);
    return true;
}

function email_is_verified(int $userId): bool {
    $st = db()->prepare('SELECT verified FROM email_verifications WHERE user_id = ? ORDER BY id DESC LIMIT 1');
    $st->execute([$userId]);
    $v = $st->fetchColumn();
    return $v !== false && (int)$v === 1;
}

/* ¿La verificación de correo al registrarse está activada? (setting) */
function email_verification_enabled(): bool {
    return setting_get('email_verify_on_register', '1') === '1';
}

/* ============================================================
 * Biblioteca de fotos de cada tienda (reutilizar + cuota)
 * ============================================================
 * Cada foto que un vendedor sube para sus productos queda
 * registrada en la tabla `media` con su tamaño real. Puede
 * reutilizarla en cualquier producto sin volver a subirla y sin
 * gastar espacio de nuevo (la deduplicación es por contenido,
 * sha1). La cuota por tienda es `photo_quota_mb` en ajustes
 * (500 MB por defecto); si se llena, el vendedor borra fotos él
 * mismo desde Mi Tienda → Biblioteca de fotos.
 * ============================================================ */

function media_quota_bytes(): int {
    return max(1, (int)setting_get('photo_quota_mb', '500')) * 1024 * 1024;
}

function media_used_bytes(int $sellerId): int {
    try {
        $st = db()->prepare('SELECT COALESCE(SUM(bytes), 0) FROM media WHERE seller_id = ?');
        $st->execute([$sellerId]);
        return (int)$st->fetchColumn();
    } catch (Throwable $e) { return 0; }
}

/* Crea la tabla si falta y guarda en la biblioteca las fotos que
 * ya tenían los productos de todas las tiendas (idempotente). */
function media_ensure(): void {
    try {
        if (DB_DRIVER === 'mysql') {
            db()->exec("CREATE TABLE IF NOT EXISTS media (
                id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
                seller_id INT UNSIGNED NOT NULL,
                path VARCHAR(255) NOT NULL,
                bytes BIGINT UNSIGNED NOT NULL DEFAULT 0,
                mime VARCHAR(60) NOT NULL DEFAULT '',
                sha1 CHAR(40) NULL,
                created_at VARCHAR(20) NOT NULL DEFAULT '',
                UNIQUE KEY uq_media (seller_id, path(191)),
                KEY idx_media_seller (seller_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
        } else {
            db()->exec("CREATE TABLE IF NOT EXISTS media (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER NOT NULL,
                path TEXT NOT NULL,
                bytes INTEGER NOT NULL DEFAULT 0,
                mime VARCHAR(60) NOT NULL DEFAULT '',
                sha1 CHAR(40) NULL,
                created_at VARCHAR(20) NOT NULL DEFAULT '',
                UNIQUE(seller_id, path)
            )");
            db()->exec("CREATE INDEX IF NOT EXISTS idx_media_seller ON media(seller_id)");
        }
    } catch (Throwable $e) { return; }
    if (setting_get('media_backfill', '') === '1') return;
    // Fotos ya subidas por los productos existentes → a la biblioteca
    try {
        $rows = db()->query('SELECT p.photos, s.owner_id FROM products p JOIN stores s ON s.id = p.store_id')->fetchAll();
        foreach ($rows as $r) {
            foreach (photos_of($r['photos']) as $ph) media_register((int)$r['owner_id'], $ph, false);
        }
    } catch (Throwable $e) { /* sin productos aún */ }
    setting_set('media_backfill', '1');
}

/* ---------- Prueba gratis: SOLO UNA VEZ por usuario ----------
 * El dueño que ELIMINA su mini tienda y luego crea otra nueva ya NO recibe
 * otros 5 días gratis: al borrar la tienda perdió también la prueba (y la
 * suscripción que tuviera pagada). La nueva tienda abre SUSPENDIDA y hay que
 * pagar la suscripción desde el primer día.
 * Se guarda en una tabla propia (store_trials) que se crea sola la primera
 * vez que se usa, igual que la biblioteca de fotos: NO hay que tocar la base
 * de datos a mano. La marca queda aunque la tienda se borre por completo
 * (la tienda no deja rastro, pero la marca del usuario sí queda). */
function store_trials_ensure(): void {
    try {
        if (DB_DRIVER === 'mysql') {
            db()->exec("CREATE TABLE IF NOT EXISTS store_trials (
                user_id INT UNSIGNED PRIMARY KEY,
                used_at DATETIME NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
        } else {
            db()->exec("CREATE TABLE IF NOT EXISTS store_trials (
                user_id INTEGER PRIMARY KEY,
                used_at TEXT NOT NULL
            )");
        }
    } catch (Throwable $e) { /* nunca rompe la web */ }
}
/* ¿Ya consumió este usuario su prueba gratis de 5 días? */
function user_trial_used(int $userId): bool {
    try {
        store_trials_ensure();
        $st = db()->prepare('SELECT 1 FROM store_trials WHERE user_id = ?');
        $st->execute([$userId]);
        return (bool)$st->fetch();
    } catch (Throwable $e) { return false; }
}
/* Anota que el usuario ya usó su prueba (se llama al crear su primera tienda). */
function mark_trial_used(int $userId): void {
    try {
        store_trials_ensure();
        if (DB_DRIVER === 'mysql') {
            db()->prepare('INSERT INTO store_trials (user_id, used_at) VALUES (?,?)
                           ON DUPLICATE KEY UPDATE used_at = VALUES(used_at)')
                ->execute([$userId, date('Y-m-d H:i:s')]);
        } else {
            db()->prepare('INSERT OR REPLACE INTO store_trials (user_id, used_at) VALUES (?,?)')
                ->execute([$userId, date('Y-m-d H:i:s')]);
        }
    } catch (Throwable $e) { /* nunca rompe la web */ }
}

/* Registra una foto subida. Si ya estaba en la biblioteca del
 * vendedor no la duplica. $file es la ruta absoluta para medir. */
function media_register(int $sellerId, string $path, bool $measure = true): bool {
    if (!str_starts_with($path, 'uploads/')) return false;
    $bytes = 0; $mime = ''; $hash = null;
    if ($measure) {
        $abs = __DIR__ . '/../' . $path;
        if (!is_file($abs)) return false;
        $bytes = (int)filesize($abs);
        $hash = sha1_file($abs);
        if (function_exists('mime_content_type')) {
            $m = @mime_content_type($abs);
            if (is_string($m)) $mime = substr($m, 0, 60);
        }
    }
    if (DB_DRIVER === 'mysql') {
        $st = db()->prepare('SELECT id FROM media WHERE seller_id = ? AND path = ?');
        $st->execute([$sellerId, $path]);
        if ($st->fetch()) return true;
        db()->prepare('INSERT INTO media (seller_id, path, bytes, mime, sha1, created_at) VALUES (?,?,?,?,?,?)')
            ->execute([$sellerId, $path, $bytes, $mime, $hash, date('Y-m-d H:i:s')]);
        return true;
    }
    db()->prepare('INSERT INTO media (seller_id, path, bytes, mime, sha1, created_at) VALUES (?,?,?,?,?,?)
                   ON CONFLICT(seller_id, path) DO UPDATE SET bytes = excluded.bytes, sha1 = excluded.sha1')
        ->execute([$sellerId, $path, $bytes, $mime, $hash, date('Y-m-d H:i:s')]);
    return true;
}

/* ¿El vendedor ya tiene guardada una foto idéntica (mismo sha1)?
 * Devuelve su ruta para reutilizarla sin gastar cuota. */
function media_find_dup(int $sellerId, string $tmpFile): ?string {
    if (!is_file($tmpFile)) return null;
    $hash = sha1_file($tmpFile);
    if (!$hash) return null;
    $st = db()->prepare('SELECT path FROM media WHERE seller_id = ? AND sha1 = ? ORDER BY id DESC LIMIT 1');
    $st->execute([$sellerId, $hash]);
    $p = $st->fetchColumn();
    return $p !== false && is_file(__DIR__ . '/../' . $p) ? (string)$p : null;
}

/* Cuántos productos de la tienda están usando una foto ahora mismo
 * (se buscan fotos que empiecen igual para cubrir el JSON). */
function media_product_uses(int $sellerId, string $path): int {
    $st = db()->prepare('SELECT p.photos FROM products p JOIN stores s ON s.id = p.store_id WHERE s.owner_id = ?');
    $st->execute([$sellerId]);
    $n = 0;
    foreach ($st->fetchAll() as $r) {
        if (in_array($path, photos_of($r['photos']), true)) $n++;
    }
    return $n;
}

/* Lista de la biblioteca de un vendedor (más nuevas primero). */
function media_list(int $sellerId): array {
    $st = db()->prepare('SELECT * FROM media WHERE seller_id = ? ORDER BY id DESC');
    $st->execute([$sellerId]);
    return $st->fetchAll();
}

/* Formatea bytes en algo legible (KB / MB / GB). */
function fmt_bytes(int $b): string {
    if ($b >= 1048576) return round($b / 1048576, 1) . ' MB';
    if ($b >= 1024) return round($b / 1024) . ' KB';
    return $b . ' B';
}

/* ============================================================
   CARRITO CON RESERVA DE STOCK (expira a las 24 horas)
   ============================================================
   Al agregar un producto al carrito se DESCUENTA del stock en el
   acto (queda reservado para quien lo puso en el carrito). Si en
   24 horas no se completa la compra, la reserva caduca: el stock
   vuelve a la tienda y el producto se quita del carrito sin dejar
   rastro (como si la compra se hubiera cancelado sola).

   Reglas que aplican en producto.php, carrito.php y checkout.php:
   - products.stock es el stock DISPONIBLE (ya sin las reservas).
   - Al aumentar cantidad se descuenta la diferencia; al bajar o
     quitar se devuelve la diferencia.
   - Al crear el pedido NO se vuelve a descontar (ya está reservado).
   - Al cancelar un pedido sí se devuelve el stock completo. */

/* Cuántas horas dura una reserva de carrito antes de caducar. */
function cart_reserve_hours(): int {
    return 24;
}

/* Caduca las reservas viejas: devuelve el stock y limpia el carrito.
   Se llama al cargar cualquier página (una consulta ligera cuando no
   hay nada caducado). Los items LEGADOS (created_at NULL, de la versión
   anterior que descontaba al comprar) se borran sin devolver stock,
   porque su stock nunca se descontó. Devuelve cuántos items quitó. */
function cart_expire_old(): int {
    try {
        $cutoff = date('Y-m-d H:i:s', time() - cart_reserve_hours() * 3600);
        $st = db()->prepare('SELECT id, product_id, qty, created_at FROM cart_items WHERE created_at IS NULL OR created_at < ? LIMIT 500');
        $st->execute([$cutoff]);
        $rows = $st->fetchAll();
        if (!$rows) return 0;
        $quitados = 0;
        foreach ($rows as $r) {
            // Los legados (created_at NULL) no devuelven stock: nunca se descontó
            if (!empty($r['created_at']) && !empty($r['product_id'])) {
                db()->prepare('UPDATE products SET stock = stock + ? WHERE id = ?')
                    ->execute([(int)$r['qty'], (int)$r['product_id']]);
            }
            db()->prepare('DELETE FROM cart_items WHERE id = ?')->execute([(int)$r['id']]);
            $quitados++;
        }
        return $quitados;
    } catch (Throwable $e) { return 0; } // nunca debe romper la web
}

/* ---------- Migración v7: anuncios (news), cuerpo de notificaciones
   sin límite y carrito con reserva de stock (cart_items.created_at). ---------- */
function migrate_v7(): void {
    // Tabla news: historial de anuncios del panel (sin límite de caracteres)
    if (DB_DRIVER === 'mysql') {
        db()->exec("CREATE TABLE IF NOT EXISTS news (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            admin_id INT UNSIGNED NOT NULL,
            title VARCHAR(200) NOT NULL,
            body TEXT NULL,
            recipients INT NOT NULL DEFAULT 0,
            created_at DATETIME NOT NULL,
            INDEX (admin_id), INDEX (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4");
        // notifications.body: de VARCHAR(600) a TEXT (anuncios sin límite)
        try { db()->exec("ALTER TABLE notifications MODIFY body TEXT NULL"); } catch (Throwable $e) {}
        try { db()->exec("ALTER TABLE news MODIFY body TEXT NULL"); } catch (Throwable $e) {}
    } else {
        db()->exec("CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            body TEXT,
            recipients INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME NOT NULL
        )");
    }
    // cart_items.created_at: marca la hora de la reserva (expira en 24 h).
    // Los items legados quedan con created_at NULL y cart_expire_old() los
    // borra sin devolver stock (su stock nunca llegó a descontarse).
    db_add_column('cart_items', 'created_at', 'DATETIME NULL', 'DATETIME');
    if (DB_DRIVER === 'mysql') {
        try { db()->exec("CREATE INDEX idx_cart_created ON cart_items (created_at)"); } catch (Throwable $e) {}
    }
    // orders.currency / order_items.currency: moneda del pedido (CUP, USD, ZEL o MIX)
    db_add_column('orders', 'currency', "VARCHAR(8) NOT NULL DEFAULT 'CUP'", "TEXT NOT NULL DEFAULT 'CUP'");
    db_add_column('order_items', 'currency', "VARCHAR(8) NOT NULL DEFAULT 'CUP'", "TEXT NOT NULL DEFAULT 'CUP'");
}

function auto_migrate_v7(): void {
    static $done = false;
    if ($done) return;
    $done = true;
    if (!db_installed()) return;
    if (setting_get('v7_migrated') === '1') return;
    try {
        migrate_v7();
        setting_set('v7_migrated', '1');
    } catch (Throwable $e) { /* la migración nunca debe romper la web */
    }
}
