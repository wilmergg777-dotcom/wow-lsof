<?php
/**
 * MC4 — Web pública · Funciones comunes
 * (sesiones seguras, CSRF, validación, respuestas JSON, anti-spam de login)
 */

require_once __DIR__ . '/db.php';

/* ── Sesión segura ─────────────────────────────────────────────────── */

function iniciar_sesion(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    session_set_cookie_params([
        'lifetime' => 60 * 60 * 24 * 14,   // 14 días
        'path'     => '/',
        'httponly' => true,
        'samesite' => 'Lax',
        // 'secure' => true,  // actívalo si sirves la web por HTTPS
    ]);
    session_name('mc4sesion');
    session_start();
}

/* ── CSRF ──────────────────────────────────────────────────────────── */

function csrf_token(): string
{
    iniciar_sesion();
    if (empty($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
    return $_SESSION['csrf'];
}

function verificar_csrf(?string $token): bool
{
    iniciar_sesion();
    return isset($_SESSION['csrf'], $token)
        && hash_equals($_SESSION['csrf'], $token);
}

function campo_csrf(): string
{
    return '<input type="hidden" name="csrf" value="' . csrf_token() . '">';
}

/* ── Cuenta conectada ──────────────────────────────────────────────── */

function cuenta_actual(): ?array
{
    iniciar_sesion();
    if (empty($_SESSION['cuenta_id'])) {
        return null;
    }
    $db = db();
    $st = $db->prepare(
        'SELECT id, usuario, correo, creado, ultimo_acceso, bajas, muertes, partidas_jugadas, estado, rol
         FROM cuentas WHERE id = ? LIMIT 1'
    );
    $st->execute([$_SESSION['cuenta_id']]);
    $c = $st->fetch();
    if (!$c || $c['estado'] !== 'activo') {
        session_destroy();
        return null;
    }
    return $c;
}

function exigir_cuenta(): array
{
    $c = cuenta_actual();
    if (!$c) {
        header('Location: login.php');
        exit;
    }
    return $c;
}

/* ── Administradores (rol='admin' en la tabla cuentas) ─────────────── */

/** ¿La cuenta conectada es administrador? El rol se guarda en MySQL
 *  (tabla cuentas, columna rol): también se puede poner con phpMyAdmin:
 *  UPDATE cuentas SET rol='admin' WHERE usuario='TUUSUARIO'; */
function es_admin(): bool
{
    $c = cuenta_actual();
    return $c !== null && ($c['rol'] ?? 'jugador') === 'admin';
}

/** Exige sesión de ADMIN; si no, aviso y vuelta al inicio. */
function exigir_admin(): array
{
    $c = exigir_cuenta();
    if (($c['rol'] ?? 'jugador') !== 'admin') {
        iniciar_sesion();
        $_SESSION['aviso'] = 'Esa sección es solo para administradores.';
        header('Location: index.php');
        exit;
    }
    return $c;
}

/** True si la tabla cuentas ya tiene la columna rol (migración aplicada). */
function hay_columna_rol(PDO $db): bool
{
    try {
        $db->query('SELECT rol FROM cuentas LIMIT 1');
        return true;
    } catch (PDOException $e) {
        return false;
    }
}

/* ── Validación ────────────────────────────────────────────────────── */

function usuario_valido(string $u): bool
{
    return (bool) preg_match('/^[A-Za-z0-9_]{3,20}$/', $u);
}

function correo_valido(string $c): bool
{
    return filter_var($c, FILTER_VALIDATE_EMAIL) !== false && strlen($c) <= 120;
}

function clave_valida(string $c): bool
{
    // mín. 6 caracteres — pensado para que los jugadores no se bloqueen
    return strlen($c) >= 6 && strlen($c) <= 72;
}

function limpiar(?string $t): string
{
    return htmlspecialchars(trim((string) $t), ENT_QUOTES, 'UTF-8');
}

/** Recorta texto a $max caracteres (usa mbstring si está disponible). */
function recortar(string $t, int $max): string
{
    $t = trim($t);
    return function_exists('mb_substr') ? mb_substr($t, 0, $max) : substr($t, 0, $max);
}

/* ── Respuestas JSON (API) ─────────────────────────────────────────── */

function json_respuesta(array $datos, int $codigo = 200): void
{
    http_response_code($codigo);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($datos, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function leer_cuerpo(): array
{
    // Acepta JSON (la APK) y formularios normales (la web)
    $tipo = $_SERVER['CONTENT_TYPE'] ?? '';
    if (stripos($tipo, 'application/json') !== false) {
        $raw = file_get_contents('php://input');
        $d = json_decode($raw ?: '', true);
        return is_array($d) ? $d : [];
    }
    return $_POST;
}

/* ── Clave de servidor (agente / servidor de partidas) ─────────────── */

function clave_servidor_valida(): bool
{
    $cfg   = require __DIR__ . '/config.php';
    $recib = $_SERVER['HTTP_X_SERVER_KEY'] ?? ($_POST['clave_servidor'] ?? '');
    return is_string($recib)
        && !empty($cfg['clave_servidor'])
        && !str_starts_with($cfg['clave_servidor'], 'CAMBIA_')
        && hash_equals($cfg['clave_servidor'], $recib);
}

/* ── Anti fuerza bruta en el login ─────────────────────────────────── */

function login_bloqueado(string $usuario, string $ip): bool
{
    $db = db();
    $st = $db->prepare(
        'SELECT COUNT(*) FROM intentos_login
         WHERE (usuario = ? OR ip = ?) AND ok = 0 AND momento > (NOW() - INTERVAL 10 MINUTE)'
    );
    $st->execute([$usuario, $ip]);
    return (int) $st->fetchColumn() >= 8;
}

function registrar_intento(string $usuario, string $ip, bool $ok): void
{
    $db = db();
    $st = $db->prepare('INSERT INTO intentos_login (usuario, ip, ok) VALUES (?, ?, ?)');
    $st->execute([$usuario, $ip, $ok ? 1 : 0]);
}

function ip_cliente(): string
{
    return $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0';
}

/* ── Presentación ──────────────────────────────────────────────────── */

function hace_cuanto(?string $cuando): string
{
    if (!$cuando) {
        return 'nunca';
    }
    $t = strtotime($cuando);
    if ($t === false) {
        return '—';
    }
    $d = time() - $t;
    if ($d < 5)      return 'ahora mismo';
    if ($d < 60)     return "hace {$d} s";
    if ($d < 3600)   return 'hace ' . floor($d / 60) . ' min';
    if ($d < 86400)  return 'hace ' . floor($d / 3600) . ' h';
    return 'hace ' . floor($d / 86400) . ' días';
}

function kd(float $bajas, float $muertes): string
{
    if ($muertes <= 0) {
        return $bajas > 0 ? number_format($bajas, 2) : '0.00';
    }
    return number_format($bajas / $muertes, 2);
}

/* ── Consultas usadas por varias páginas ───────────────────────────── */

function partidas_en_curso(PDO $db, int $limite = 50): array
{
    $st = $db->prepare(
        'SELECT id, clave, nombre, mapa, modo, jugadores, max_jugadores, estado,
                ip_red, iniciada, actualizada
         FROM partidas
         WHERE estado = "en_curso"
         ORDER BY jugadores DESC, actualizada DESC
         LIMIT ' . (int) $limite
    );
    $st->execute();
    return $st->fetchAll();
}

function estado_servidor(PDO $db): array
{
    $st = $db->prepare('SELECT clave, valor, actualizada FROM estado_servidor');
    $st->execute();
    $out = [];
    foreach ($st->fetchAll() as $f) {
        $out[$f['clave']] = ['valor' => $f['valor'], 'actualizada' => $f['actualizada']];
    }
    return $out;
}

function cuentas_ranking(PDO $db, int $limite = 100): array
{
    $st = $db->prepare(
        'SELECT usuario, bajas, muertes, partidas_jugadas, creado, ultimo_acceso
         FROM cuentas
         WHERE estado = "activo"
         ORDER BY bajas DESC, (bajas / IF(muertes = 0, 1, muertes)) DESC
         LIMIT ' . (int) $limite
    );
    $st->execute();
    return $st->fetchAll();
}

/** Borra sesiones API caducadas y marca partidas estancadas como finalizadas. */
function mantenimiento_rapido(): void
{
    $db = db();
    $db->exec('DELETE FROM sesiones_api WHERE expira < NOW()');
    $db->exec(
        "UPDATE partidas SET estado = 'finalizada'
         WHERE estado = 'en_curso' AND actualizada < (NOW() - INTERVAL 10 MINUTE)"
    );
}
