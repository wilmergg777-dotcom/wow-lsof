<?php
/**
 * ============================================================
 * CORREO DE KlikCuba — envío por SMTP o por mail() nativo
 * ============================================================
 * Todo el correo de la tienda sale por aquí (un solo lugar):
 *   - Código de verificación al crear cuenta (registro.php)
 *   - Código para recuperar la contraseña (recuperar.php)
 *   - Contraseña temporal que manda un admin (admin/usuarios.php)
 *   - Copia al correo de las notificaciones internas: respuestas
 *     del soporte, cambios en pedidos, etc. (notify() en functions.php)
 *
 * Se configura desde el panel de administración → "Correo (SMTP)"
 * (admin/correo.php). Los ajustes se guardan en la tabla settings:
 *   smtp_enabled, smtp_host, smtp_puerto, smtp_seguridad (ssl|tls|ninguno),
 *   smtp_usuario, smtp_clave, smtp_de_email, smtp_de_nombre,
 *   smtp_notificar, smtp_no_verificar_tls
 *
 * Si el SMTP está activado se envía por SMTP REAL con un cliente
 * escrito en PHP puro (sockets, sin dependencias: funciona en
 * cualquier hosting, admite SSL 465, STARTTLS 587 y AUTH LOGIN).
 * Si no está activado, se intenta con la función mail() del servidor.
 * Y si tampoco se puede, send_mail() devuelve ok=false con el motivo:
 * el resto de la web sigue funcionando (los códigos aparecen en
 * modo demostración).
 * ============================================================
 */

if (!defined('SITE_NAME')) { require_once __DIR__ . '/config.php'; }

/* ---------- Ajustes de correo ---------- */
function mail_settings(): array {
    return [
        'enabled'           => setting_get('smtp_enabled', '0') === '1',
        'host'              => setting_get('smtp_host', ''),
        'puerto'            => (int)setting_get('smtp_puerto', '587'),
        'seguridad'         => setting_get('smtp_seguridad', 'tls'), // 'ssl' | 'tls' (STARTTLS) | 'ninguno'
        'usuario'           => setting_get('smtp_usuario', ''),
        'clave'             => setting_get('smtp_clave', ''),
        'de_email'          => setting_get('smtp_de_email', ''),
        'de_nombre'         => setting_get('smtp_de_nombre', ''),
        'notificar'         => setting_get('smtp_notificar', '1') === '1',
        'sin_verificar_tls' => setting_get('smtp_no_verificar_tls', '0') === '1',
    ];
}

// Remitente por defecto: el que puso el admin, o no-reply@ el dominio de la tienda
function mail_from(): array {
    $s = mail_settings();
    $email = $s['de_email'];
    if ($email === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
        $h = parse_url(SITE_URL, PHP_URL_HOST) ?: ($_SERVER['HTTP_HOST'] ?? 'localhost');
        $email = 'no-reply@' . preg_replace('/^www\./', '', strtolower((string)$h));
    }
    $nombre = $s['de_nombre'] !== '' ? $s['de_nombre'] : SITE_NAME;
    return [$email, $nombre];
}

// Codifica un encabezado para que acentos y ñ lleguen bien (RFC 2047)
function mail_enc_header(string $s): string {
    return preg_match('/[^\x20-\x7E]/', $s) ? '=?UTF-8?B?' . base64_encode($s) . '?=' : $s;
}

// Convierte el texto plano a un HTML simple y decente (párrafos)
function mail_html_from_text(string $t): string {
    $t = htmlspecialchars(trim($t), ENT_QUOTES, 'UTF-8');
    $parrafos = preg_split('/\r\n|\n|\r/', $t);
    $html = '<div style="font-family:Arial,Helvetica,sans-serif;font-size:15px;color:#1f2937;line-height:1.6">';
    foreach ($parrafos as $p) $html .= '<p style="margin:0 0 12px">' . $p . '</p>';
    return $html . '</div>';
}

/* ---------- Envío principal ---------- */
/**
 * Envía un correo. $cuerpo es texto plano (se manda también como HTML simple).
 * Devuelve ['ok' => bool, 'via' => 'smtp'|'mail', 'error' => ''].
 * NUNCA lanza excepciones ni interrumpe la página que lo llama.
 */
function send_mail(string $toEmail, string $subject, string $body, string $toName = ''): array {
    try {
        $s = mail_settings();
        if ($s['enabled'] && $s['host'] !== '') {
            $r = mail_smtp_send($toEmail, $subject, $body, $toName, $s);
            if (!$r['ok']) sec_log('correo_error', 'SMTP a ' . $toEmail . ': ' . mb_substr($r['error'], 0, 180));
            return $r;
        }
        return mail_native_send($toEmail, $subject, $body);
    } catch (Throwable $e) {
        return ['ok' => false, 'via' => '', 'error' => 'Error inesperado al enviar: ' . $e->getMessage()];
    }
}

function mail_native_send(string $toEmail, string $subject, string $body): array {
    if (!function_exists('mail')) {
        return ['ok' => false, 'via' => 'mail', 'error' => 'El servidor no tiene la función mail() y el SMTP no está configurado.'];
    }
    [$from, $fromName] = mail_from();
    $cab = 'From: ' . mail_enc_header($fromName) . ' <' . $from . ">\r\n"
         . "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\n";
    $ok = @mail($toEmail, mail_enc_header($subject), $body, $cab);
    return ['ok' => $ok, 'via' => 'mail',
            'error' => $ok ? '' : 'La función mail() del servidor no aceptó el mensaje. Configura el SMTP en el panel de administración.'];
}

/* ---------- Copia al correo de las notificaciones internas ---------- */
function mail_notify_user(int $userId, string $title, string $body, string $link): void {
    try {
        $s = mail_settings();
        if (!$s['enabled'] || !$s['notificar'] || $s['host'] === '') return;
        $st = db()->prepare('SELECT email, name FROM users WHERE id = ?');
        $st->execute([$userId]);
        $u = $st->fetch();
        if (!$u || empty($u['email']) || !filter_var($u['email'], FILTER_VALIDATE_EMAIL)) return;
        $txt = 'Hola ' . ($u['name'] !== '' ? $u['name'] : 'usuario') . ",\n\n" . $body;
        if ($link !== '') $txt .= "\n\nVerlo en la tienda: " . rtrim(SITE_URL, '/') . '/' . ltrim($link, '/');
        $txt .= "\n\n— " . SITE_NAME;
        send_mail($u['email'], $title, $txt, (string)$u['name']);
    } catch (Throwable $e) {
        // Nunca romper la página principal por un correo que no se pudo enviar
    }
}

/* ---------- Cliente SMTP (PHP puro, sockets) ---------- */
function mail_smtp_send(string $toEmail, string $subject, string $body, string $toName, array $s): array {
    [$from, $fromName] = mail_from();
    $fp = null;
    try {
        $host = $s['host'];
        $port = $s['puerto'] > 0 ? $s['puerto'] : 587;
        $seg  = in_array($s['seguridad'], ['ssl', 'tls', 'ninguno'], true) ? $s['seguridad'] : 'tls';
        $timeout = 12;

        // Contexto TLS: verifica el certificado salvo que el admin lo desactive
        // (casilla "No verificar el certificado TLS", para servidores propios)
        $noTls = $s['sin_verificar_tls'];
        $ctx = stream_context_create(['ssl' => [
            'verify_peer'       => !$noTls,
            'verify_peer_name'  => !$noTls,
            'allow_self_signed' => $noTls,
        ]]);

        $remote = ($seg === 'ssl' ? 'ssl://' : 'tcp://') . $host . ':' . $port;
        $errNo = 0; $errStr = '';
        $fp = @stream_socket_client($remote, $errNo, $errStr, $timeout, STREAM_CLIENT_CONNECT, $ctx);
        if (!$fp) throw new RuntimeException("No se pudo conectar a $host:$port ($errStr)");
        stream_set_timeout($fp, $timeout);

        // Lee una respuesta del servidor (junta también las líneas "250-..." multilinea)
        $leer = function () use ($fp): string {
            $data = '';
            while (($line = fgets($fp, 1024)) !== false) {
                $data .= $line;
                if (strlen($line) < 4 || $line[3] !== '-') break;
            }
            if ($data === '') throw new RuntimeException('El servidor cerró la conexión sin responder (tiempo de espera).');
            return $data;
        };
        // Manda un comando y comprueba el código de respuesta
        $cmd = function (string $c, array $espera = [250]) use ($fp, $leer): string {
            fwrite($fp, $c . "\r\n");
            $r = $leer();
            $code = (int)substr($r, 0, 3);
            if (!in_array($code, $espera, true)) {
                throw new RuntimeException('El servidor rechazó «' . strtok($c, "\r\n") . '»: ' . trim($r));
            }
            return $r;
        };

        $saludo = $leer();
        if ((int)substr($saludo, 0, 3) !== 220) throw new RuntimeException('El servidor no dio la bienvenida: ' . trim($saludo));

        $ehloHost = parse_url(SITE_URL, PHP_URL_HOST) ?: ($_SERVER['HTTP_HOST'] ?? 'localhost');
        $caps = $cmd('EHLO ' . $ehloHost);

        if ($seg === 'tls') { // STARTTLS: primero en claro, luego cifra
            if (!stripos($caps, 'STARTTLS')) {
                throw new RuntimeException("El servidor no admite STARTTLS en el puerto $port. Prueba SSL (puerto 465) o seguridad «Ninguna».");
            }
            $cmd('STARTTLS', [220]);
            if (!@stream_socket_enable_crypto($fp, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)) {
                throw new RuntimeException('No se pudo iniciar el cifrado TLS con el servidor. Si el certificado es propio, marca «No verificar el certificado TLS».');
            }
            $caps = $cmd('EHLO ' . $ehloHost);
        }

        if ($s['usuario'] !== '' && $s['clave'] !== '') {
            if (!preg_match('/AUTH/i', $caps)) {
                throw new RuntimeException('El servidor no ofrece autenticación (AUTH). ¿Es el host y puerto correctos?');
            }
            $cmd('AUTH LOGIN', [334]);
            $cmd(base64_encode($s['usuario']), [334]);
            $cmd(base64_encode($s['clave']), [235]);
        }

        $cmd("MAIL FROM:<$from>", [250]);
        $cmd("RCPT TO:<$toEmail>", [250, 251]);

        // Mensaje MIME multipart/alternative: texto plano + HTML simple
        $bound = 'klk-' . bin2hex(random_bytes(10));
        $dominio = preg_replace('/^www\./', '', strtolower((string)(parse_url(SITE_URL, PHP_URL_HOST) ?: 'klikcuba.local')));
        $cabeceras = 'From: ' . mail_enc_header($fromName) . " <$from>\r\n"
                   . 'To: ' . ($toName !== '' ? mail_enc_header($toName) . ' ' : '') . "<$toEmail>\r\n"
                   . 'Subject: ' . mail_enc_header($subject) . "\r\n"
                   . 'Date: ' . date('r') . "\r\n"
                   . 'Message-ID: <' . bin2hex(random_bytes(10)) . "@$dominio>\r\n"
                   . "MIME-Version: 1.0\r\n"
                   . "Content-Type: multipart/alternative; boundary=\"$bound\"\r\n";
        $mensaje = "--$bound\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
                 . chunk_split(base64_encode($body))
                 . "--$bound\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
                 . chunk_split(base64_encode(mail_html_from_text($body)))
                 . "--$bound--\r\n";

        $cmd('DATA', [354]);
        fwrite($fp, $cabeceras . "\r\n" . $mensaje . ".\r\n");
        $r = $leer();
        if ((int)substr($r, 0, 3) !== 250) throw new RuntimeException('El servidor rechazó el mensaje: ' . trim($r));
        @fwrite($fp, "QUIT\r\n");

        return ['ok' => true, 'via' => 'smtp', 'error' => ''];
    } catch (Throwable $e) {
        return ['ok' => false, 'via' => 'smtp', 'error' => $e->getMessage()];
    } finally {
        if (is_resource($fp)) @fclose($fp);
    }
}