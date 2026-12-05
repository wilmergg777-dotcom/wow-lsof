<?php
/**
 * MC4 · Arranque común de todas las páginas de la web.
 *
 * 1. Encuentra la carpeta includes/ esté la web en la raíz del sitio o dentro
 *    de una subcarpeta (p. ej. /MC4/), y también si por FTP se subió todo
 *    aplanado (los .php y includes/ juntos).
 * 2. Si falta includes/ muestra un aviso claro en vez de un error 500 en blanco.
 * 3. Carga funciones.php y activa el candado de errores amistosos.
 *
 * Uso en cada página:  require_once __DIR__ . '/boot.php';
 *   (las páginas de api/ primero ponen define('MC4_JSON', true) para que los
 *    errores salgan en JSON en vez de HTML.)
 */

if (!defined('MC4_INCLUDES')) {
    if (is_dir(__DIR__ . '/../includes')) {
        define('MC4_INCLUDES', __DIR__ . '/../includes');
    } elseif (is_dir(__DIR__ . '/includes')) {
        define('MC4_INCLUDES', __DIR__ . '/includes');
    } else {
        http_response_code(500);
        header('Content-Type: text/html; charset=utf-8');
        echo '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
           . '<meta name="viewport" content="width=device-width, initial-scale=1">'
           . '<title>MC4 · Falta la carpeta includes</title></head>'
           . '<body style="background:#10131a;color:#d7dde5;font-family:Arial,sans-serif;'
           . 'max-width:700px;margin:8vh auto;padding:0 20px;line-height:1.65">'
           . '<h1 style="color:#ff8c1a;letter-spacing:.05em">MC4 · FALTA LA CARPETA INCLUDES/</h1>'
           . '<p>La web está instalada sin su carpeta de servidor. En el ZIP, junto a '
           . '<code>public/</code> (los .php de la web), hay otra carpeta llamada '
           . '<code>includes/</code>: súbela también por FTP.</p>'
           . '<p>Tiene que quedar así, todo dentro de la misma carpeta:</p>'
           . '<pre style="background:#1b1f26;border:1px solid #2a303a;padding:12px">'
           . "tu-carpeta/\n"
           . "├── index.php, registro.php, login.php…   (contenido de public/)\n"
           . "└── includes/  (funciones.php, db.php, config.php, cabecera.php, pie.php)"
           . '</pre>'
           . '<p>Si la subes y recargas, la web arranca sola. '
           . 'Más ayuda: abre <code>estado.php</code> cuando exista, o mira el '
           . 'LEEME-UNIFICACION.md del ZIP.</p>'
           . '</body></html>';
        exit;
    }
}

require_once MC4_INCLUDES . '/funciones.php';
mc4_manejadores_errores();
