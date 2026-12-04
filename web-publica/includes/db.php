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

    $dsn = "mysql:host={$db['host']};port={$db['puerto']};dbname={$db['nombre']};charset=utf8mb4";

    try {
        $pdo = new PDO($dsn, $db['usuario'], $db['clave'], [
            PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES   => false,
        ]);
    } catch (PDOException $e) {
        http_response_code(500);
        if (!empty($cfg['debug'])) {
            die('Error de conexión a la base de datos: ' . htmlspecialchars($e->getMessage()));
        }
        die('No se puede conectar con la base de datos. Revisa includes/config.php.');
    }

    return $pdo;
}
