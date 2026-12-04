<?php
/**
 * MC4 — Web pública · Configuración
 *
 * EDITA ESTE ARCHIVO con los datos de tu VPS antes de usar la web.
 * La clave de la base de datos y la clave de servidor se generan
 * automáticamente si instalas con instalar-web-publica.sh.
 */

return [
    // ── Base de datos MySQL (la misma que ves en phpMyAdmin) ─────────────
    'db' => [
        'host'    => '127.0.0.1',
        'puerto'  => 3306,
        'nombre'  => 'mc4_web',      // nombre de la base de datos
        'usuario' => 'mc4_web',      // usuario de MySQL para la web
        'clave'   => 'CAMBIA_ESTA_CLAVE_MYSQL',
    ],

    // ── Clave compartida servidor ↔ web ─────────────────────────────────
    // La usan el agente del VPS y (en el futuro) el servidor de partidas
    // para reportar a la web. Debe ser secreta y distinta de la de MySQL.
    'clave_servidor' => 'CAMBIA_ESTA_CLAVE_DE_SERVIDOR',

    // ¿Se pueden crear cuentas desde la API (la APK)? El plan es que las
    // cuentas se creen SOLO desde la web pública, así que va en false.
    'registro_api' => false,

    // Ruta del juego para mostrar en la web (descarga de la APK)
    'url_apk' => 'https://astroio.duckdns.org/de/MC4.apk',

    // Modo depuración: muestra los errores de PHP en pantalla.
    // Déjalo en false en producción.
    'debug' => false,
];
