<?php
/**
 * ============================================================
 * INTEGRACIÓN DE CLOUDFLARE TURNSTILE (anti-bot)
 * ============================================================
 * Turnstile es la alternativa gratuita de Cloudflare a reCAPTCHA:
 * en la mayoría de los casos valida al usuario automáticamente sin
 * pedirle que resuelva un captcha. Solo necesita un Site Key (público)
 * y un Secret Key (privado), que el admin configura una sola vez en
 * Administración → Seguridad anti-bot.
 *
 * Funciona así:
 *  - turnstile_enabled()           → ¿está activado y configurado?
 *  - turnstile_site_key()          → la clave pública (para el widget)
 *  - turnstile_field($id)          → imprime el div del widget
 *  - turnstile_scripts()           → imprime el <script> de CF (una vez)
 *  - turnstile_verify($token)      → valida el token con la API de CF
 *  - turnstile_require($token)     → verifica o muere con error
 * ============================================================
 */

/* ¿Turnstile está activado? SOLO manda el interruptor del panel
   (Administración → Seguridad anti-bot). Que falten las claves no cambia
   el interruptor: el widget simplemente no se muestra hasta que el admin
   las pegue (y el panel lo avisa con la etiqueta "Faltan claves"). */
function turnstile_enabled(): bool {
    return setting_get('turnstile_enabled', '0') === '1';
}

/* Clave pública del sitio (Site Key). */
function turnstile_site_key(): string {
    return trim(setting_get('turnstile_site_key', ''));
}

/* Clave privada del sitio (Secret Key). */
function turnstile_secret_key(): string {
    return trim(setting_get('turnstile_secret_key', ''));
}

/* Modo de prueba: Cloudflare ofrece claves de prueba que siempre pasan/fallan.
   Si el admin no ha puesto claves reales pero activó el modo prueba, usamos estas. */
function turnstile_test_keys(): array {
    // Site keys de prueba oficiales de Cloudflare:
    //  - 1x00000000000000000000AA → siempre pasa (visible)
    //  - 2x00000000000000000000AB → siempre bloquea (visible)
    //  - 3x00000000000000000000FF → siempre pasa (invisible)
    return [
        'site'   => '1x00000000000000000000AA',
        'secret' => '1x0000000000000000000000000000000AA',
    ];
}

/* Si el admin no ha configurado claves reales pero activó "modo prueba",
   usamos las claves de prueba de Cloudflare. */
function turnstile_effective_site_key(): string {
    $k = turnstile_site_key();
    if ($k !== '') return $k;
    if (setting_get('turnstile_test_mode', '0') === '1') return turnstile_test_keys()['site'];
    return '';
}
function turnstile_effective_secret_key(): string {
    $k = turnstile_secret_key();
    if ($k !== '') return $k;
    if (setting_get('turnstile_test_mode', '0') === '1') return turnstile_test_keys()['secret'];
    return '';
}

/* ¿Mostrar el widget en esta página? (activo + con clave pública efectiva) */
function turnstile_show(): bool {
    return turnstile_enabled() && turnstile_effective_site_key() !== '';
}

/**
 * Imprime el <div> donde se renderiza el widget de Turnstile.
 * Integración ESTÁNDAR de Cloudflare: el widget se dibuja solo dentro del
 * <div class="cf-turnstile"> e inyecta su propio <input name="cf-turnstile-response">
 * dentro del formulario, que es el que lee turnstile_check_post().
 *
 * Antes había aquí dos fallos que dejaban el POST SIEMPRE sin token (y por
 * tanto el error "No pudimos verificar que eres humano" aunque el usuario
 * lo resolviera todo):
 *  1. data-callback="onTurnstileSuccess_<id>" apuntaba a una función que
 *     nunca se definió (solo existía onTurnstileSuccess_global).
 *  2. Un <input hidden> manual vacío con el mismo nombre que el input que
 *     inyecta Cloudflare; en PHP el último valor pisa al bueno.
 * Se quitaron los dos.
 */
function turnstile_field(string $id = 'turnstile-widget'): void {
    if (!turnstile_show()) return;
    $siteKey = e(turnstile_effective_site_key());
    echo '<div class="cf-turnstile" id="' . $id . '" data-sitekey="' . $siteKey . '"></div>';
}

/**
 * Imprime el script de Cloudflare (solo una vez por página).
 * Llamarlo una sola vez en el footer o antes de cerrar </body>.
 */
function turnstile_scripts(): void {
    static $printed = false;
    if ($printed || !turnstile_show()) return;
    $printed = true;
    echo '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>';
}

/**
 * Valida el token de Turnstile contra la API de Cloudflare.
 * Devuelve true si el token es válido, false en caso contrario.
 * Si Turnstile no está activado, devuelve true (no hay nada que validar).
 */
function turnstile_verify(?string $token): bool {
    if (!turnstile_enabled()) return true;          // desactivado → no valida
    if (!$token || $token === '') return false;     // sin token → falla
    $secret = turnstile_effective_secret_key();
    if ($secret === '') return false;
    $post = http_build_query([
        'secret'   => $secret,
        'response' => $token,
        'remoteip' => $_SERVER['REMOTE_ADDR'] ?? '',
    ]);
    $resp = false;
    // Preferimos cURL (más fiable con timeouts); si no está, usamos file_get_contents.
    if (function_exists('curl_init')) {
        $ch = curl_init('https://challenges.cloudflare.com/turnstile/v0/siteverify');
        curl_setopt_array($ch, [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_POST           => true,
            CURLOPT_POSTFIELDS     => $post,
            CURLOPT_TIMEOUT        => 10,
            CURLOPT_CONNECTTIMEOUT => 8,
        ]);
        $resp = curl_exec($ch);
        $err  = curl_error($ch);
        curl_close($ch);
        if ($resp === false || $err) {
            error_log('Turnstile: cURL falló (' . $err . '); intentando con file_get_contents');
            $resp = false;
        }
    }
    if ($resp === false) {
        // Fallback: file_get_contents con contexto HTTP
        $ctx = stream_context_create(['http' => [
            'method'  => 'POST',
            'header'  => "Content-Type: application/x-www-form-urlencoded\r\n",
            'content' => $post,
            'timeout' => 10,
        ]]);
        $resp = @file_get_contents('https://challenges.cloudflare.com/turnstile/v0/siteverify', false, $ctx);
    }
    if ($resp === false || $resp === null || $resp === '') {
        // Si no hay internet en el servidor, fallamos cerrado: no dejamos pasar.
        // El admin puede desactivar Turnstile si su servidor no tiene salida a Internet.
        error_log('Turnstile: no se pudo contactar con Cloudflare (sin cURL ni file_get_contents).');
        return false;
    }
    $data = json_decode($resp, true);
    return is_array($data) && !empty($data['success']);
}

/**
 * Verifica el token de Turnstile del POST actual.
 *
 * El admin elige el sistema en Administración → Seguridad anti-bot:
 * solo captcha de imagen, solo Turnstile, ambos o ninguno. La regla:
 *   - Si el POST trae token → se valida de verdad con Cloudflare (un
 *     token falso o ya usado rechaza el envío).
 *   - Si llega SIN token (el widget no cargó, p. ej. porque la red no
 *     alcanza challenges.cloudflare.com):
 *       · Si el captcha de imagen está ACTIVO, ese es el muro → se deja
 *         pasar y solo se anota en el log.
 *       · Si el captcha de imagen está APAGADO, Turnstile es el único
 *         muro → sin token NO se pasa.
 */
function turnstile_check_post(): bool {
    if (!turnstile_enabled()) return true;
    $token = trim((string)($_POST['cf-turnstile-response'] ?? ''));
    if ($token === '') {
        if (captcha_enabled()) {
            sec_log('turnstile_sin_token', 'POST sin token de Turnstile (se deja pasar: el captcha de imagen es el muro)');
            return true;
        }
        sec_log('turnstile_sin_token_bloqueado', 'POST sin token de Turnstile y captcha de imagen apagado: envío rechazado');
        return false;
    }
    return turnstile_verify($token);
}
