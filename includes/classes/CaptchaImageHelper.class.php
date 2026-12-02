<?php

/**
 * AstroIO — CAPTCHA DE IMAGEN PROPIO (v2.4.28)
 * ------------------------------------------------------------
 * Captcha de texto distorsionado generado con GD de PHP.
 * SIN Composer, SIN servicios externos, SIN páginas ajenas:
 * todo lo genera el propio juego.
 *
 * Flujo correcto (este es el corazón del fix v2.4.28):
 *
 *   1) El navegador pide captcha.php?t=... cuando carga el login.
 *   2) captcha.php arranca la MISMA SESIÓN que el juego
 *      (session_name('2Moons') + mismo save_path que Session::init())
 *      y llama a CaptchaImageHelper::outputImage().
 *   3) outputImage() genera un código de 5 caracteres, lo GUARDA en
 *      $_SESSION y pinta la imagen PNG distorsionada.
 *      El código NUNCA se envía en el HTML: solo vive en la sesión.
 *   4) El usuario escribe el código. Al enviar el formulario, el
 *      controlador (login/registro/recuperación) arranca la sesión
 *      con Session::init() + session_start() (OJO: en modo LOGIN el
 *      juego NO inicia la sesión por sí solo, eso era la causa del
 *      bug v2.4.27 "captcha correcto y no deja entrar") y llama a
 *      CaptchaImageHelper::verify().
 *   5) verify() compara SIN distinguir mayúsculas/minúsculas y
 *      CONSUME el código (un solo uso, se destruye al validar).
 *
 * Requisito: extensión GD de PHP (php-gd). Sin ella captcha.php
 * muestra un mensaje de error claro en texto plano.
 */

class CaptchaImageHelper
{
        /** Clave de sesión donde se guarda el código (nunca se imprime en HTML) */
        const SESSION_KEY    = 'astroio_captcha_code';

        /** Clave de sesión con el momento de generación (para caducidad) */
        const SESSION_TIME   = 'astroio_captcha_time';

        /** Cantidad de caracteres del código */
        const CODE_LENGTH    = 5;

        /** Segundos de validez del código (10 minutos) */
        const EXPIRE_SECONDS = 600;

        /**
         * Caracteres permitidos, SIN ambigüedades:
         * sin 0/O (cero/letra O), sin 1/I/L (uno/i/el), sin S/5 confusos en fuentes GD.
         */
        private static $charset = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';

        /**
         * Genera un código aleatorio criptográficamente seguro.
         */
        public static function generateCode($length = null)
        {
                if (empty($length) || (int)$length < 1) {
                        $length = self::CODE_LENGTH;
                }

                $max   = strlen(self::$charset) - 1;
                $code  = '';
                for ($i = 0; $i < $length; $i++) {
                        $code .= self::$charset[random_int(0, $max)];
                }

                return $code;
        }

        /**
         * Guarda un código en la sesión (con marca de tiempo).
         * La sesión DEBE estar ya iniciada por el llamador (captcha.php).
         */
        public static function setCode($code = null)
        {
                if (empty($code)) {
                        $code = self::generateCode();
                }

                $_SESSION[self::SESSION_KEY]  = strtoupper((string)$code);
                $_SESSION[self::SESSION_TIME] = time();

                return $_SESSION[self::SESSION_KEY];
        }

        /**
         * Valida el código escrito por el usuario contra la sesión.
         *
         *  - Comparación insensible a mayúsculas/minúsculas y sin espacios.
         *  - Caduca a los EXPIRE_SECONDS segundos.
         *  - UN SOLO USO: se destruye de la sesión al validar (bien o mal),
         *    para que no se pueda reutilizar el mismo código.
         *
         * @return bool true si el código es correcto y vigente.
         */
        public static function verify($input)
        {
                $stored = isset($_SESSION[self::SESSION_KEY]) ? $_SESSION[self::SESSION_KEY] : '';
                $time   = isset($_SESSION[self::SESSION_TIME]) ? (int)$_SESSION[self::SESSION_TIME] : 0;

                // Consumir SIEMPRE, acierte o no (un solo uso).
                unset($_SESSION[self::SESSION_KEY], $_SESSION[self::SESSION_TIME]);

                if ($stored === '' || $time <= 0) {
                        return false;
                }

                if ((time() - $time) > self::EXPIRE_SECONDS) {
                        return false; // caducado
                }

                $input = strtoupper(preg_replace('/\s+/u', '', (string)$input));

                $ok = ($input !== '' && $input === $stored);

                // Persistir el consumo YA (un solo uso real): cerramos la sesión
                // para que el código borrado no siga vivo en el archivo de sesión
                // si el flujo termina aquí con un redirect.
                if (session_status() === PHP_SESSION_ACTIVE) {
                        @session_write_close();
                }

                return $ok;
        }

        /**
         * ¿El captcha de imagen es el tipo activo en el panel admin?
         * Lectura segura: si la columna captipo no existe en la BD,
         * se comporta como Turnstile (compatibilidad total).
         */
        public static function isImageMode($config)
        {
                $tipo = isset($config->captipo) ? $config->captipo : 'turnstile';
                return ($tipo === 'imagen');
        }

        /**
         * ✅ COMPATIBILIDAD v2.4.28 — validación de Cloudflare Turnstile como
         * método estático (la página de recuperación de contraseña la llamaba
         * CaptchaImageHelper::validarTurnstile() en la entrega v2.4.14).
         * Misma lógica que el método privado validateTurnstile() de los
         * controladores: cURL contra la API siteverify de Cloudflare.
         */
        public static function validarTurnstile($token, $secret, $remoteIp = null)
        {
                if (empty($token) || empty($secret)) {
                        return false;
                }

                $postData = array(
                        'secret'   => $secret,
                        'response' => $token,
                );

                if (!empty($remoteIp)) {
                        $postData['remoteip'] = $remoteIp;
                }

                $ch = curl_init('https://challenges.cloudflare.com/turnstile/v0/siteverify');
                curl_setopt_array($ch, array(
                        CURLOPT_POST           => true,
                        CURLOPT_POSTFIELDS     => http_build_query($postData),
                        CURLOPT_RETURNTRANSFER => true,
                        CURLOPT_TIMEOUT        => 10,
                        CURLOPT_SSL_VERIFYPEER => true,
                ));

                $response = curl_exec($ch);
                $curlErr  = curl_error($ch);
                curl_close($ch);

                if ($response === false) {
                        error_log('[AstroIO][Turnstile] cURL error: ' . $curlErr);
                        return false;
                }

                $result = json_decode($response, true);
                if (!is_array($result) || empty($result['success'])) {
                        error_log('[AstroIO][Turnstile] Fallo de validación: ' . $response);
                        return false;
                }

                return true;
        }

        /**
         * Genera el código, lo guarda en la sesión y envía la imagen PNG.
         * Termina la ejecución (exit) tras enviar la imagen.
         */
        public static function outputImage()
        {
                if (!function_exists('imagecreatetruecolor')) {
                        header('Content-Type: text/plain; charset=UTF-8');
                        echo 'ERROR: La extension GD de PHP no esta activa en tu servidor.';
                        echo ' Instala php-gd (por ejemplo: apt install php-gd) y reinicia Apache.';
                        exit;
                }

                $code = self::setCode(self::generateCode());

                // ═══ Lienzo base (estilo oscuro, acorde al login AstroIO) ═══
                $width  = 180;
                $height = 60;
                $img    = imagecreatetruecolor($width, $height);

                $bg = imagecolorallocate($img, 10, 15, 25);
                imagefilledrectangle($img, 0, 0, $width, $height, $bg);

                // Degradado sutil de fondo (rectángulos cada vez más claros)
                for ($i = 0; $i < $height; $i++) {
                        $shade = imagecolorallocate($img, 10, 15, 25 + (int)($i * 0.5));
                        imageline($img, 0, $i, $width, $i, $shade);
                }

                // ═══ Ruido: puntos ═══
                $dots = 170;
                for ($i = 0; $i < $dots; $i++) {
                        $color = imagecolorallocate(
                                $img,
                                random_int(40, 120),
                                random_int(50, 140),
                                random_int(60, 160)
                        );
                        imagesetpixel($img, random_int(0, $width - 1), random_int(0, $height - 1), $color);
                }

                // ═══ Ruido: líneas cruzadas ═══
                $lineColors = array(
                        imagecolorallocate($img, 0, 120, 160),
                        imagecolorallocate($img, 120, 40, 140),
                        imagecolorallocate($img, 40, 120, 70),
                        imagecolorallocate($img, 160, 80, 20),
                );
                for ($i = 0; $i < 4; $i++) {
                        imageline(
                                $img,
                                random_int(0, (int)($width / 2)), random_int(0, $height),
                                random_int((int)($width / 2), $width), random_int(0, $height),
                                $lineColors[$i]
                        );
                }

                // ═══ Texto distorsionado: un tile por carácter, escalado y rotado ═══
                $palette = array(
                        array(0, 224, 255),   // cyan
                        array(255, 255, 255), // blanco
                        array(255, 140, 40),  // naranja
                        array(53, 255, 143),  // verde
                        array(217, 70, 239),  // violeta
                );

                $charCount = strlen($code);
                $slotWidth = (int)($width / $charCount);

                for ($i = 0; $i < $charCount; $i++) {
                        $char = $code[$i];

                        // Tile pequeño con el carácter (fuente GD integrada, sin TTF externo)
                        $tileW = 30;
                        $tileH = 26;
                        $tile  = imagecreatetruecolor($tileW, $tileH);

                        // Fondo transparente para poder rotar sin bordes negros
                        imagealphablending($tile, false);
                        imagesavealpha($tile, true);
                        $transparent = imagecolorallocatealpha($tile, 0, 0, 0, 127);
                        imagefilledrectangle($tile, 0, 0, $tileW, $tileH, $transparent);

                        $col = $palette[random_int(0, count($palette) - 1)];
                        $color = imagecolorallocate($tile, $col[0], $col[1], $col[2]);

                        $charW = imagefontwidth(5);
                        $charH = imagefontheight(5);
                        imagestring($tile, 5, (int)(($tileW - $charW) / 2), (int)(($tileH - $charH) / 2), $char, $color);

                        // Escalado (agrandar la letra) + rotación aleatoria (distorsión)
                        $bigW = 44;
                        $bigH = 42;
                        $big  = imagecreatetruecolor($bigW, $bigH);
                        imagealphablending($big, false);
                        imagesavealpha($big, true);
                        $transparent2 = imagecolorallocatealpha($big, 0, 0, 0, 127);
                        imagefilledrectangle($big, 0, 0, $bigW, $bigH, $transparent2);
                        imagecopyresampled($big, $tile, 0, 0, 0, 0, $bigW, $bigH, $tileW, $tileH);
                        imagedestroy($tile);

                        $angle = random_int(-28, 28);
                        $rot   = imagerotate($big, $angle, $transparent2, 0);
                        imagedestroy($big);

                        // Pegar el carácter rotado sobre el lienzo
                        imagealphablending($img, true);
                        $x = (int)($i * $slotWidth + ($slotWidth - imagesx($rot)) / 2 + random_int(-3, 3));
                        $y = (int)(($height - imagesy($rot)) / 2 + random_int(-4, 4));

                        if ($x < 1)      $x = 1;
                        if ($y < 1)      $y = 1;
                        if ($x + imagesx($rot) > $width - 1)  $x = $width - 1 - imagesx($rot);
                        if ($y + imagesy($rot) > $height - 1) $y = $height - 1 - imagesy($rot);

                        imagecopy($img, $rot, $x, $y, 0, 0, imagesx($rot), imagesy($rot));
                        imagedestroy($rot);
                }

                // ═══ Ondas finales por encima del texto ═══
                for ($i = 0; $i < 2; $i++) {
                        $color = imagecolorallocate($img, random_int(60, 130), random_int(70, 140), random_int(80, 150));
                        imagearc(
                                $img,
                                random_int(0, $width), random_int(0, $height),
                                random_int(60, 140), random_int(30, 70),
                                0, 360,
                                $color
                        );
                }

                // ═══ Salida PNG con anti-caché agresivo (evita la imagen vieja/rota) ═══
                header('Content-Type: image/png');
                header('Cache-Control: no-store, no-cache, must-revalidate, max-age=0');
                header('Pragma: no-cache');
                header('Expires: Mon, 01 Jan 2001 00:00:00 GMT');

                imagepng($img);
                imagedestroy($img);
                exit;
        }
}
