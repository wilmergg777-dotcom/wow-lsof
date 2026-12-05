<?php
/**
 * ============================================================
 * CAPTCHA DE IMAGEN (librería) — v2, con LETRAS Y NÚMEROS
 * ============================================================
 * Captcha de imagen alfanumérico usado por el LOGIN, el REGISTRO
 * y la RECUPERACIÓN de contraseña, para frenar ataques de bots.
 *
 * Diseño portado de la implementación propia del proyecto AstroIO
 * (rama testeo, includes/classes/CaptchaImageHelper.class.php):
 *
 *   - Código de 5 caracteres con LETRAS MAYÚSCULAS y NÚMEROS.
 *     Charset sin ambigüedades: sin 0/O, sin 1/I/L, sin S/5.
 *   - Se compara SIN distinguir mayúsculas/minúsculas.
 *   - Caduca a los 10 minutos de generarse.
 *   - UN SOLO USO: se consume al validar, acierte o no.
 *   - Imagen oscura 180×60 con caracteres rotados y de colores,
 *     ruido de puntos, líneas cruzadas y ondas (GD, sin .ttf).
 *   - El código NUNCA se envía en el HTML: solo vive en la sesión.
 *
 * Este archivo se perdió en una actualización anterior y las
 * páginas daban "undefined function": aquí está de nuevo, con
 * las funciones que el resto del código espera:
 *
 *   captcha_enabled()      ¿está activado el captcha? (ajuste del panel)
 *   captcha_field($id)     pinta la imagen + el campo del código
 *   captcha_scripts()      JS para recargar la imagen al tocarla
 *   captcha_check_post()   valida el código enviado en el POST
 *   captcha_render_image() dibuja la imagen (la usa captcha.php)
 * ============================================================
 */

/* Longitud del código y vigencia (misma regla que AstroIO). */
const CAPTCHA_CODE_LENGTH = 5;
const CAPTCHA_EXPIRE_SECONDS = 600;

/* Charset SIN caracteres ambiguos: sin 0/O, sin 1/I/L, sin S/5. */
function captcha_charset(): string {
    return 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
}

/* ¿Está activado el captcha de imagen? Se cambia desde
   Administración → Anti-bot (setting captcha_image_enabled). */
function captcha_enabled(): bool {
    return setting_get('captcha_image_enabled', '1') === '1';
}

/* Código alfanumérico aleatorio criptográficamente seguro. */
function captcha_generate_code(int $length = CAPTCHA_CODE_LENGTH): string {
    $charset = captcha_charset();
    $max = strlen($charset) - 1;
    $code = '';
    for ($i = 0; $i < $length; $i++) {
        $code .= $charset[random_int(0, $max)];
    }
    return $code;
}

/* Genera (o reutiliza) el código de la imagen actual y lo guarda en la
   sesión con marca de tiempo para la caducidad de 10 minutos. */
function captcha_code(): string {
    vlt_session_start();
    if (empty($_SESSION['captcha_code']) || empty($_SESSION['captcha_time'])) {
        $_SESSION['captcha_code'] = captcha_generate_code();
        $_SESSION['captcha_time'] = time();
    }
    return $_SESSION['captcha_code'];
}

/* Imagen + campo del código. $id identifica el formulario (para el JS). */
function captcha_field(string $id = 'captcha'): void {
    if (!captcha_enabled()) return;
    ?>
    <div>
      <label class="f">Código de seguridad de la imagen *</label>
      <div class="row" style="gap:10px;align-items:center;flex-wrap:wrap">
        <img id="<?= e($id) ?>-img" src="captcha.php?r=<?= e(bin2hex(random_bytes(4))) ?>"
             alt="Código de seguridad (letras y números)" width="180" height="60"
             style="border:1px solid var(--violet-border);border-radius:8px;cursor:pointer"
             title="Toca la imagen para cambiar el código">
        <input class="input" style="max-width:180px" name="captcha_code" required
               pattern="[A-Za-z0-9]{5}" title="Las 5 letras y números de la imagen"
               placeholder="Las 5 letras y números" autocomplete="off" maxlength="10">
      </div>
      <p class="help">Escribe las <b>letras y números</b> de la imagen (no distingue mayúsculas de minúsculas). Si no se ve bien, toca la imagen: se cambia por otra con un código nuevo.</p>
    </div>
    <?php
}

/* JS que recarga la imagen al tocarla (un código nuevo cada vez). */
function captcha_scripts(): void {
    if (!captcha_enabled()) return;
    ?>
    <script>
    (function () {
      document.querySelectorAll('img[id$="-img"][src^="captcha.php"]').forEach(function (img) {
        img.addEventListener('click', function () {
          img.src = 'captcha.php?r=' + Math.random().toString(36).slice(2);
        });
      });
    })();
    </script>
    <?php
}

/* Valida el código del POST (igual que AstroIO CaptchaImageHelper::verify):
   - sin distinguir mayúsculas/minúsculas y sin espacios;
   - caduca a los 10 minutos;
   - UN SOLO USO: se consume siempre, acierte o no.
   Si el captcha está desactivado, deja pasar. */
function captcha_check_post(): bool {
    if (!captcha_enabled()) return true;
    vlt_session_start();
    $stored = (string)($_SESSION['captcha_code'] ?? '');
    $time = (int)($_SESSION['captcha_time'] ?? 0);
    // Consumir SIEMPRE (un solo uso), acierte o no
    unset($_SESSION['captcha_code'], $_SESSION['captcha_time']);
    if ($stored === '' || $time <= 0) return false;
    if ((time() - $time) > CAPTCHA_EXPIRE_SECONDS) return false; // caducado
    $enviado = strtoupper(preg_replace('/\s+/u', '', (string)($_POST['captcha_code'] ?? '')));
    return $enviado !== '' && hash_equals($stored, $enviado);
}

/* Dibuja la imagen del captcha (estilo oscuro de AstroIO con GD y la fuente
   interna de PHP: no necesita archivos .ttf). La llama captcha.php. */
function captcha_render_image(): void {
    if (!function_exists('imagecreatetruecolor')) {
        header('Content-Type: text/plain; charset=UTF-8');
        echo 'ERROR: La extension GD de PHP no esta activa en tu servidor.';
        echo ' Instala php-gd (por ejemplo: apt install php-gd) y reinicia Apache.';
        exit;
    }
    $code = captcha_code();

    // ═══ Lienzo base (estilo oscuro, como el captcha de AstroIO) ═══
    $width = 180; $height = 60;
    $img = imagecreatetruecolor($width, $height);
    $bg = imagecolorallocate($img, 10, 15, 25);
    imagefilledrectangle($img, 0, 0, $width, $height, $bg);

    // Degradado sutil de fondo (líneas cada vez más claras)
    for ($i = 0; $i < $height; $i++) {
        $shade = imagecolorallocate($img, 10, 15, 25 + (int)($i * 0.5));
        imageline($img, 0, $i, $width, $i, $shade);
    }

    // ═══ Ruido: puntos ═══
    for ($i = 0; $i < 170; $i++) {
        $color = imagecolorallocate($img, random_int(40, 120), random_int(50, 140), random_int(60, 160));
        imagesetpixel($img, random_int(0, $width - 1), random_int(0, $height - 1), $color);
    }

    // ═══ Ruido: líneas cruzadas ═══
    $lineColors = [
        imagecolorallocate($img, 0, 120, 160),
        imagecolorallocate($img, 120, 40, 140),
        imagecolorallocate($img, 40, 120, 70),
        imagecolorallocate($img, 160, 80, 20),
    ];
    for ($i = 0; $i < 4; $i++) {
        imageline($img, random_int(0, (int)($width / 2)), random_int(0, $height),
            random_int((int)($width / 2), $width), random_int(0, $height), $lineColors[$i]);
    }

    // ═══ Texto distorsionado: un tile por carácter, escalado y rotado ═══
    $palette = [
        [0, 224, 255],     // cyan
        [255, 255, 255],   // blanco
        [255, 140, 40],    // naranja
        [53, 255, 143],    // verde
        [217, 70, 239],    // violeta
    ];
    $charCount = strlen($code);
    $slotWidth = (int)($width / $charCount);
    for ($i = 0; $i < $charCount; $i++) {
        $char = $code[$i];
        // Tile pequeño con el carácter (fuente GD integrada)
        $tileW = 30; $tileH = 26;
        $tile = imagecreatetruecolor($tileW, $tileH);
        imagealphablending($tile, false);
        imagesavealpha($tile, true);
        $transparent = imagecolorallocatealpha($tile, 0, 0, 0, 127);
        imagefilledrectangle($tile, 0, 0, $tileW, $tileH, $transparent);
        $col = $palette[random_int(0, count($palette) - 1)];
        $color = imagecolorallocate($tile, $col[0], $col[1], $col[2]);
        imagestring($tile, 5, (int)(($tileW - imagefontwidth(5)) / 2), (int)(($tileH - imagefontheight(5)) / 2), $char, $color);
        // Escalado (agrandar la letra) + rotación aleatoria (distorsión)
        $bigW = 44; $bigH = 42;
        $big = imagecreatetruecolor($bigW, $bigH);
        imagealphablending($big, false);
        imagesavealpha($big, true);
        $transparent2 = imagecolorallocatealpha($big, 0, 0, 0, 127);
        imagefilledrectangle($big, 0, 0, $bigW, $bigH, $transparent2);
        imagecopyresampled($big, $tile, 0, 0, 0, 0, $bigW, $bigH, $tileW, $tileH);
        imagedestroy($tile);
        $angle = random_int(-28, 28);
        // En PHP 8 imagerotate() recibe exactamente 3 argumentos (el 4.º
        // "ignore_transparent" se eliminó): sin él funciona en todas las versiones.
        $rot = imagerotate($big, $angle, $transparent2);
        imagedestroy($big);
        // Pegar el carácter rotado sobre el lienzo
        imagealphablending($img, true);
        $x = (int)($i * $slotWidth + ($slotWidth - imagesx($rot)) / 2 + random_int(-3, 3));
        $y = (int)(($height - imagesy($rot)) / 2 + random_int(-4, 4));
        if ($x < 1) $x = 1;
        if ($y < 1) $y = 1;
        if ($x + imagesx($rot) > $width - 1) $x = $width - 1 - imagesx($rot);
        if ($y + imagesy($rot) > $height - 1) $y = $height - 1 - imagesy($rot);
        imagecopy($img, $rot, $x, $y, 0, 0, imagesx($rot), imagesy($rot));
        imagedestroy($rot);
    }

    // ═══ Ondas finales por encima del texto ═══
    for ($i = 0; $i < 2; $i++) {
        $color = imagecolorallocate($img, random_int(60, 130), random_int(70, 140), random_int(80, 150));
        imagearc($img, random_int(0, $width), random_int(0, $height), random_int(60, 140), random_int(30, 70), 0, 360, $color);
    }

    // ═══ Salida PNG con anti-caché agresivo (evita la imagen vieja) ═══
    header('Content-Type: image/png');
    header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
    header('Pragma: no-cache');
    header('Expires: Mon, 01 Jan 2001 00:00:00 GMT');
    imagepng($img);
    imagedestroy($img);
    exit;
}
