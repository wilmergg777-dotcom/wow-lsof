<?php
/**
 * ============================================================
 * CAPTCHA DE IMAGEN (librería)
 * ============================================================
 * Librería de captcha de imagen usada por el REGISTRO y la
 * RECUPERACIÓN de contraseña (login usa Cloudflare Turnstile).
 * Este archivo se perdió en una actualización anterior y las
 * páginas daban "undefined function": aquí está de nuevo, con
 * las mismas funciones que el resto del código espera:
 *
 *   captcha_enabled()      ¿está activado el captcha? (ajuste del panel)
 *   captcha_field($id)     pinta la imagen + el campo del código
 *   captcha_scripts()      JS para recargar la imagen al tocarla
 *   captcha_check_post()   valida el código enviado en el POST
 *   captcha_render_image() dibuja la imagen (la usa captcha.php)
 *
 * La imagen se genera con GD (incluida en PHP) usando la fuente
 * interna de GD: no necesita ningún archivo .ttf en el servidor.
 * El código (5 dígitos) se guarda en la sesión y solo vale UNA vez.
 * ============================================================
 */

/* ¿Está activado el captcha de imagen? Se cambia desde
   Administración → Anti-bot (setting captcha_image_enabled). */
function captcha_enabled(): bool {
    return setting_get('captcha_image_enabled', '1') === '1';
}

/* Código de 5 dígitos que se guarda en la sesión para la imagen actual. */
function captcha_code(): string {
    vlt_session_start();
    if (empty($_SESSION['captcha_code'])) {
        $_SESSION['captcha_code'] = (string)random_int(10000, 99999);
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
             alt="Código de seguridad" width="150" height="46"
             style="border:1px solid var(--violet-border);border-radius:8px;cursor:pointer"
             title="Toca la imagen para cambiar el código">
        <input class="input" style="max-width:160px" name="captcha_code" required
               inputmode="numeric" pattern="[0-9]{5}" title="Los 5 dígitos de la imagen"
               placeholder="Los 5 dígitos" autocomplete="off">
      </div>
      <p class="help">Toca la imagen si no se ve bien: se cambia por otra con un código nuevo.</p>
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

/* Valida el código del POST. Si el captcha está desactivado, deja pasar. */
function captcha_check_post(): bool {
    if (!captcha_enabled()) return true;
    vlt_session_start();
    $esperado = $_SESSION['captcha_code'] ?? '';
    $enviado = preg_replace('/\D/', '', (string)($_POST['captcha_code'] ?? ''));
    // Un solo uso: da igual acertar o fallar, el código se quema
    unset($_SESSION['captcha_code']);
    return $esperado !== '' && $enviado !== '' && hash_equals($esperado, $enviado);
}

/* Dibuja la imagen del captcha (GD + fuente interna, sin archivos .ttf).
   La llama captcha.php. Sale con imagepng(). */
function captcha_render_image(): void {
    if (!captcha_enabled()) {
        header('Content-Type: image/png');
        // Imagen en blanco de 1x1 si está desactivado
        echo base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==');
        exit;
    }
    $code = captcha_code();
    $w = 150; $h = 46;
    $img = imagecreatetruecolor($w, $h);

    // Colores: fondo violeta claro del estilo de la tienda, texto violeta oscuro
    $bg     = imagecolorallocate($img, 245, 243, 255);
    $ink    = imagecolorallocate($img, 60, 34, 116);
    $noise  = imagecolorallocate($img, 124, 58, 237);
    $noise2 = imagecolorallocate($img, 167, 139, 250);
    imagefilledrectangle($img, 0, 0, $w, $h, $bg);

    // Ruido: líneas y puntos para que un robot no lo lea solo
    for ($i = 0; $i < 6; $i++) {
        imageline($img, random_int(0, $w), random_int(0, $h), random_int(0, $w), random_int(0, $h), $i % 2 ? $noise : $noise2);
    }
    for ($i = 0; $i < 120; $i++) {
        imagesetpixel($img, random_int(0, $w - 1), random_int(0, $h - 1), $noise2);
    }

    // Los 5 dígitos, cada uno con tamaño y posición ligeramente distintos
    $len = strlen($code);
    $boxW = (int)(($w - 20) / $len);
    for ($i = 0; $i < $len; $i++) {
        $size = random_int(4, 5);              // tamaños de la fuente interna de GD
        $x = 10 + $i * $boxW + random_int(0, 4);
        $y = random_int(8, $h - 20);
        $color = ($i % 2) ? $ink : $noise;
        imagestring($img, $size, $x, $y, $code[$i], $color);
    }

    header('Content-Type: image/png');
    header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
    header('Pragma: no-cache');
    imagepng($img);
    imagedestroy($img);
    exit;
}
