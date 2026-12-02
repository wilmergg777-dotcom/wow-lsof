<?php

/**
 * AstroIO v2.4.28 — ENDPOINT DEL CAPTCHA DE IMAGEN PROPIO
 * ------------------------------------------------------------
 * URL: captcha.php  (junto a index.php)
 *
 * Este archivo NO carga includes/common.php a propósito:
 * common.php en modo LOGIN no inicia ninguna sesión y además
 * conecta a la base de datos, cosa que aquí no hace falta.
 *
 * Lo CRÍTICO es replicar EXACTAMENTE los parámetros de sesión de
 * includes/classes/Session.class.php (Session::init()):
 *
 *   - session_name('2Moons')                          ← igual
 *   - session.save_path = CACHE_PATH.'sessions'       ← igual
 *   - cookie: SESSION_LIFETIME, HTTP_ROOT, HTTPS      ← igual
 *
 * Si alguno de los tres cambia, el código guardado aquí viviría
 * en OTRA sesión distinta a la que valida el login y el captcha
 * diría siempre "incorrecto" aunque el usuario lo escriba bien
 * (ese era el bug de la v2.4.27).
 *
 * Genera SIEMPRE un código nuevo y lo guarda en la sesión.
 * El código jamás se envía en el HTML: solo se pinta en la imagen.
 */

define('ROOT_PATH', str_replace('\\', '/', dirname(__FILE__)).'/');

// Trae HTTPS, HTTP_ROOT, CACHE_PATH y SESSION_LIFETIME del juego
// (constants.php es autocontenido, no toca la base de datos).
require ROOT_PATH.'includes/constants.php';

// ═══ SESIÓN IDÉNTICA A LA DEL JUEGO (copia de Session::init()) ═══
ini_set('session.use_cookies', '1');
ini_set('session.use_only_cookies', '1');
ini_set('session.use_trans_sid', 0);
ini_set('session.auto_start', '0');
ini_set('session.serialize_handler', 'php');
ini_set('session.gc_maxlifetime', SESSION_LIFETIME);
ini_set('session.cookie_httponly', true);
ini_set('session.save_path', CACHE_PATH.'sessions');

session_set_cookie_params(SESSION_LIFETIME, HTTP_ROOT, NULL, HTTPS, true);
session_cache_limiter('nocache');
session_name('2Moons');
@session_start();

require_once ROOT_PATH.'includes/classes/CaptchaImageHelper.class.php';

// Genera código nuevo → lo guarda en la sesión → pinta el PNG → exit.
CaptchaImageHelper::outputImage();
