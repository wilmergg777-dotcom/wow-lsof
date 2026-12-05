<?php
/**
 * MC4 — Web pública · Conexión a la base de datos (PDO / MySQL)
 */

require_once __DIR__ . '/config.php';

function db(): PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }

    $cfg = require __DIR__ . '/config.php';
    $db  = $cfg['db'];

    // Modo de PRUEBA LOCAL (driver sqlite en config.php): mismo código, otra
    // base de datos. En producción queda 'mysql' y aquí no se entra nunca.
    if (($db['driver'] ?? 'mysql') === 'sqlite') {
        try {
            $pdo = new PDO('sqlite:' . ($db['ruta'] ?? __DIR__ . '/mc4_dev.sqlite'), null, null, [
                PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            ]);
            // Equivalente de funciones de MySQL que usan las páginas
            $pdo->sqliteCreateFunction('FIND_IN_SET', function ($aguja, $pajar) {
                if ($aguja === null || $pajar === null) {
                    return false;
                }
                foreach (explode(',', (string) $pajar) as $i => $v) {
                    if (trim((string) $v) === (string) $aguja) {
                        return $i + 1;
                    }
                }
                return 0;
            }, 2);
        } catch (PDOException $e) {
            http_response_code(500);
            die('Error abriendo la base de datos de prueba (sqlite): ' . htmlspecialchars($e->getMessage()));
        }
        return $pdo;
    }

    $dsn = "mysql:host={$db['host']};port={$db['puerto']};dbname={$db['nombre']};charset=utf8mb4";

    try {
        $pdo = new PDO($dsn, $db['usuario'], $db['clave'], [
            PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES   => false,
        ]);
    } catch (PDOException $e) {
        // Se lanza una excepción (la capturan los manejadores de boot.php):
        // las páginas la muestran con una pantalla de ayuda, nunca un 500 en blanco.
        throw new RuntimeException(
            'No se puede conectar con la base de datos. Revisa includes/config.php — detalle: ' . $e->getMessage()
        );
    }

    return $pdo;
}
