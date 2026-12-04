<?php
/**
 * MC4 — Web pública · Shim de entrada para servirse en SUBCARPETA
 * (p. ej. la web copiada en /var/www/html/MC4 y abierta en
 *  https://astroio.duckdns.org/MC4/)
 *
 * Es el PLAN B del router .htaccess de esta misma carpeta:
 *  - Si el .htaccess está activo (mod_rewrite + AllowOverride All), esta
 *    página nunca llega a ejecutarse: /MC4/ se sirve directamente desde
 *    public/ sin cambiar la URL.
 *  - Si el .htaccess se ignora (AllowOverride None), Apache busca un
 *    archivo de índice en la raíz, encuentra ESTE index.php y redirige al
 *    front controller real: /MC4/public/index.php. Todos los enlaces de la
 *    web son relativos, así que desde ahí todo funciona sin más cambios.
 */

$ruta = rtrim(dirname($_SERVER['SCRIPT_NAME']), '/');
header('Location: ' . $ruta . '/public/index.php', true, 302);
exit;
