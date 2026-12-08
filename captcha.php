<?php
/**
 * Endpoint que genera la imagen del captcha.
 * No carga toda la sesión de usuario (auth.php) para no meter cookies
 * extra ni comprobaciones de DB en cada petición de imagen: solo arranca
 * la sesión y dibuja.
 */
require_once __DIR__ . '/includes/functions.php';
require_once __DIR__ . '/includes/captcha.php';
vlt_session_start();
captcha_render_image();
