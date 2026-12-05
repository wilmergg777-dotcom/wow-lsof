<?php
/**
 * Autenticación y seguridad de KlikCuba:
 * login con bloqueo tras N intentos, sesiones por dispositivo,
 * recuperación de contraseña por código y registro de seguridad.
 */
require_once __DIR__ . '/functions.php';
require_once __DIR__ . '/turnstile.php';
require_once __DIR__ . '/captcha.php';
require_once __DIR__ . '/support.php';

vlt_session_start();
security_headers();

// Si la base de datos no está instalada, manda al instalador (excepto en install.php y logout.php)
$__entry = basename($_SERVER['SCRIPT_NAME'] ?? '');
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && !db_installed()) {
    header('Location: install.php');
    exit;
}
// Auto-migración de columnas de ubicación (provincia/municipio/lat/lng).
// Idempotente: solo ejecuta una vez por instalación.
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_location')) {
    auto_migrate_location();
}
// Auto-migración de mensajeros KYC, inversiones y datos bancarios por admin.
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_features_v2')) {
    auto_migrate_features_v2();
}
// Auto-migración v4: avatar de usuario + tiendas de administradores exentas de suscripción.
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_v4')) {
    auto_migrate_v4();
}
// Auto-migración v5: estrellas de tiendas (reseñas) + entregas con mensajero y mapa.
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_v5')) {
    auto_migrate_v5();
}
// Auto-migración v6: cuentas bancarias de los vendedores (transferencias directas).
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_v6')) {
    auto_migrate_v6();
}
// Auto-migración v7: tabla news (anuncios), notificaciones sin límite de
// caracteres, moneda en los pedidos y carrito con reserva de stock (24 h).
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_v7')) {
    auto_migrate_v7();
}
// Caduca las reservas de carrito de más de 24 h: el stock vuelve a la tienda
// y el producto se quita del carrito (sin rastro, como una compra cancelada).
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('cart_expire_old')) {
    cart_expire_old();
}
// Auto-migración del sistema de soporte (tickets, bugs y sugerencias).
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('auto_migrate_support')) {
    auto_migrate_support();
}
// Auto-creación de tablas que faltan (defensivo: aunque el flag de migración
// diga que ya se hizo, si una tabla no existe la creamos ahora). Esto arregla
// el bug de "no deja crear mini tienda" cuando user_bank_accounts faltaba.
if ($__entry !== 'install.php' && $__entry !== 'logout.php' && function_exists('ensure_core_tables')) {
    ensure_core_tables();
}

/* ---------- Usuario actual ---------- */
function current_user(): ?array {
    static $user = null;
    static $loaded = false;
    if ($loaded) return $user;
    $loaded = true;
    if (empty($_SESSION['user_id'])) return null;
    $st = db()->prepare('SELECT * FROM users WHERE id = ?');
    $st->execute([(int)$_SESSION['user_id']]);
    $user = $st->fetch() ?: null;
    if ($user) {
        // ===== Sesión única (parche de seguridad) =====
        // Si otro dispositivo entró con la misma cuenta después que nosotros,
        // nuestra sesión deja de ser la "activa": nos echan. Comprobamos que
        // el token de ESTA sesión siga siendo el último registrado para el
        // usuario. Si no, cerramos sesión y mandamos al login con un aviso.
        $stTok = db()->prepare('SELECT token FROM user_sessions WHERE user_id = ? ORDER BY id DESC LIMIT 1');
        $stTok->execute([(int)$user['id']]);
        $lastToken = $stTok->fetchColumn();
        if ($lastToken !== false && $lastToken !== session_id()) {
            // Otra sesión más nueva nos reemplazó: nos echan a nosotros.
            // Registramos el evento con datos del dispositivo nuevo (para que
            // el usuario entienda qué pasó) y cerramos esta sesión.
            $nuevaSesion = null;
            try {
                $stNs = db()->prepare('SELECT ip, user_agent, last_seen FROM user_sessions WHERE user_id = ? AND token = ?');
                $stNs->execute([(int)$user['id'], $lastToken]);
                $nuevaSesion = $stNs->fetch();
            } catch (Throwable $e) {}
            $detalle = 'Se cerró esta sesión porque la cuenta se abrió en otro dispositivo';
            if ($nuevaSesion) {
                $ua = $nuevaSesion['user_agent'] ?? '';
                // Detectar tipo de dispositivo a partir del User-Agent
                $dispositivo = 'otro dispositivo';
                if (preg_match('/android/i', $ua)) $dispositivo = 'un Android';
                elseif (preg_match('/iphone|ipad|ipod/i', $ua)) $dispositivo = 'un iPhone/iPad';
                elseif (preg_match('/windows/i', $ua)) $dispositivo = 'una PC Windows';
                elseif (preg_match('/macintosh|mac os/i', $ua)) $dispositivo = 'una Mac';
                elseif (preg_match('/linux/i', $ua)) $dispositivo = 'una PC Linux';
                $detalle .= ' (' . $dispositivo;
                if (!empty($nuevaSesion['ip'])) $detalle .= ', IP ' . $nuevaSesion['ip'];
                $detalle .= ')';
            }
            sec_log('sesion_reemplazada', $detalle, (int)$user['id']);
            // Borramos nuestra fila de user_sessions (la vieja)
            try { db()->prepare('DELETE FROM user_sessions WHERE user_id = ? AND token = ?')->execute([(int)$user['id'], session_id()]); } catch (Throwable $e) {}
            // Guardamos info del dispositivo nuevo para mostrarla en el aviso
            $infoDisp = $nuevaSesion ? ($nuevaSesion['user_agent'] ?? '') : '';
            $infoIp = $nuevaSesion['ip'] ?? '';
            $_SESSION = [];
            if (ini_get('session.use_cookies')) {
                $p = session_get_cookie_params();
                setcookie(session_name(), '', time() - 42000, $p['path'], $p['domain'], $p['secure'], $p['httponly']);
            }
            @session_destroy();
            @session_start();
            $_SESSION['expulsado_info'] = ['ua' => $infoDisp, 'ip' => $infoIp, 'cuando' => date('Y-m-d H:i:s')];
            // Redirigimos al login con marca de expulsión (aviso grande allí)
            $dest = basename($_SERVER['SCRIPT_NAME'] ?? 'index.php');
            header('Location: login.php?expulsado=1&volver=' . urlencode($dest));
            exit;
        }
        db()->prepare('UPDATE user_sessions SET last_seen = ? WHERE token = ?')
            ->execute([date('Y-m-d H:i:s'), session_id()]);
        $user['cart_count'] = (int)(function_exists('cart_count') ? cart_count((int)$user['id']) : 0);
    }
    return $user;
}
function require_login(string $returnTo = ''): array {
    $u = current_user();
    if (!$u) {
        flash('Inicia sesión para continuar.', 'info');
        redirect('login.php' . ($returnTo ? '?volver=' . urlencode($returnTo) : ''));
    }
    return $u;
}
function require_admin(): array {
    $u = require_login();
    if ($u['role'] !== 'admin') { http_response_code(403); die('Solo para administradores.'); }
    return $u;
}
function require_seller(): array {
    $u = require_login();
    if (!in_array($u['role'], ['seller', 'admin'], true)) {
        flash('Necesitas una mini tienda para vender. ¡Créala gratis!', 'info');
        redirect('mi-tienda.php');
    }
    return $u;
}

/* ---------- Conteo del carrito ---------- */
function cart_count(int $userId): int {
    $st = db()->prepare('SELECT COALESCE(SUM(qty),0) c FROM cart_items WHERE user_id = ?');
    $st->execute([$userId]);
    return (int)$st->fetch()['c'];
}

/* ---------- Registro ---------- */
function register_user(string $name, string $email, string $phone, string $password): int {
    $hash = password_hash($password, PASSWORD_DEFAULT);
    db()->prepare('INSERT INTO users (name, email, phone, password_hash, role, created_at) VALUES (?,?,?,?,?,?)')
        ->execute([$name, $email ?: null, $phone, $hash, 'customer', date('Y-m-d H:i:s')]);
    $id = (int)db()->lastInsertId();
    sec_log('registro', 'Nueva cuenta: ' . $name . ' <' . $email . '>', $id);
    return $id;
}

/* ---------- Login ---------- */
function login_user(array $user): void {
    session_regenerate_id(true);
    $_SESSION['user_id'] = (int)$user['id'];
    // ===== Sesión única =====
    // Antes de registrar la nueva sesión, borramos todas las sesiones
    // anteriores de este usuario. Así solo queda UNA sesión activa por
    // cuenta: si alguien entra con la misma cuenta, echa a los demás.
    try {
        db()->prepare('DELETE FROM user_sessions WHERE user_id = ?')->execute([(int)$user['id']]);
    } catch (Throwable $e) {}
    db()->prepare('INSERT INTO user_sessions (user_id, token, ip, user_agent, created_at, last_seen) VALUES (?,?,?,?,?,?)')
        ->execute([(int)$user['id'], session_id(), $_SERVER['REMOTE_ADDR'] ?? '', mb_substr($_SERVER['HTTP_USER_AGENT'] ?? '', 0, 250), date('Y-m-d H:i:s'), date('Y-m-d H:i:s')]);
    db()->prepare('UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login = ? WHERE id = ?')
        ->execute([date('Y-m-d H:i:s'), (int)$user['id']]);
    sec_log('login', 'Sesión iniciada (sesiones previas cerradas)', (int)$user['id']);
}

function logout_user(): void {
    $u = current_user();
    if ($u) {
        db()->prepare('DELETE FROM user_sessions WHERE token = ?')->execute([session_id()]);
        sec_log('logout', 'Sesión cerrada', (int)$u['id']);
    }
    $_SESSION = [];
    if (ini_get('session.use_cookies')) {
        $p = session_get_cookie_params();
        setcookie(session_name(), '', time() - 42000, $p['path'], $p['domain'], $p['secure'], $p['httponly']);
    }
    session_destroy();
}

/* ---------- Intento de contraseña: bloqueo y registro ---------- */
function login_attempt_failed(int $userId): void {
    $st = db()->prepare('SELECT failed_attempts FROM users WHERE id = ?');
    $st->execute([$userId]);
    $fails = ((int)($st->fetch()['failed_attempts'] ?? 0)) + 1;
    $lockedUntil = null;
    if ($fails >= MAX_LOGIN_ATTEMPTS) {
        $lockedUntil = date('Y-m-d H:i:s', time() + LOCK_MINUTES * 60);
        $fails = 0;
    }
    db()->prepare('UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?')->execute([$fails, $lockedUntil, $userId]);
    if ($lockedUntil) sec_log('cuenta_bloqueada', 'Cuenta bloqueada ' . LOCK_MINUTES . ' min tras ' . MAX_LOGIN_ATTEMPTS . ' intentos fallidos', $userId);
}

/* ---------- Recuperación de contraseña ---------- */
function create_reset_code(int $userId): string {
    $code = (string)random_int(100000, 999999);
    db()->prepare('DELETE FROM password_resets WHERE user_id = ?')->execute([$userId]);
    db()->prepare('INSERT INTO password_resets (user_id, code, expires_at, used, created_at) VALUES (?,?,?,0,?)')
        ->execute([$userId, $code, date('Y-m-d H:i:s', time() + RESET_CODE_MINUTES * 60), date('Y-m-d H:i:s')]);
    sec_log('codigo_recuperacion', 'Código generado (vigencia ' . RESET_CODE_MINUTES . ' min)', $userId);
    return $code;
}
function verify_reset_code(int $userId, string $code): bool {
    $st = db()->prepare('SELECT * FROM password_resets WHERE user_id = ? AND code = ? AND used = 0');
    $st->execute([$userId, $code]);
    $row = $st->fetch();
    return $row && strtotime($row['expires_at']) >= time();
}
function complete_reset(int $userId, string $newPassword): void {
    db()->prepare('UPDATE users SET password_hash = ? WHERE id = ?')
        ->execute([password_hash($newPassword, PASSWORD_DEFAULT), $userId]);
    db()->prepare('UPDATE password_resets SET used = 1 WHERE user_id = ?')->execute([$userId]);
    // Cierra todas las sesiones por seguridad
    db()->prepare('DELETE FROM user_sessions WHERE user_id = ?')->execute([$userId]);
    sec_log('password_reset', 'Contraseña restablecida con código', $userId);
}

/* ---------- Cambiar contraseña (desde Mi Cuenta) ---------- */
function change_password(int $userId, string $current, string $new): bool {
    $st = db()->prepare('SELECT password_hash FROM users WHERE id = ?');
    $st->execute([$userId]);
    $row = $st->fetch();
    if (!$row || !password_verify($current, $row['password_hash'])) return false;
    db()->prepare('UPDATE users SET password_hash = ? WHERE id = ?')
        ->execute([password_hash($new, PASSWORD_DEFAULT), $userId]);
    // Cierra las demás sesiones (deja la actual)
    db()->prepare('DELETE FROM user_sessions WHERE user_id = ? AND token != ?')->execute([$userId, session_id()]);
    sec_log('password_change', 'Contraseña cambiada desde Mi Cuenta', $userId);
    return true;
}
