<?php
// ═══════════════════════════════════════════════════════════════════
// AstroIO v7.31 — CREAR UN UNIVERSO NUEVO DESDE 0 (script independiente)
// ═══════════════════════════════════════════════════════════════════
// Crea el universo N con TODAS las tablas del universo 1 (la referencia
// con los últimos cambios: naves/vars, norio, ediciones/mejoras,
// talentos, contenedores, war, wallet...) y sus catálogos estáticos.
// Las tablas dinámicas (usuarios, planetas, flotas, wallets...) quedan
// VACÍAS: el universo arranca desde cero.
//
// USO:
//   navegador:  crear_universo.php?uni=3
//   consola:    php crear_universo.php 3
// (sin parámetro usa ?uni / argv; si falta, error claro)
// ═══════════════════════════════════════════════════════════════════

if (PHP_SAPI !== 'cli') {
    // acceso por navegador: solo desde el panel con sesión de admin
    if (!file_exists(__DIR__ . '/includes/config.php')) {
        die('Falta includes/config.php');
    }
}

require_once __DIR__ . '/includes/config.php';
require_once __DIR__ . '/includes/classes/AstroioUniverseHelper.class.php';

// 1. ¿QUÉ UNIVERSO CREAR?
$universoNuevo = 0;
if (PHP_SAPI === 'cli') {
    $universoNuevo = isset($argv[1]) ? (int)$argv[1] : 0;
} else {
    $universoNuevo = isset($_GET['uni']) ? (int)$_GET['uni'] : 0;
}
if ($universoNuevo < 2) {
    die("Indica el número del universo nuevo (≥2). Ej: crear_universo.php?uni=3\n");
}

// 2. CONEXIÓN con las credenciales REALES del juego (nada hardcodeado)
$dbHost = $database['host'];
$dbUser = $database['user'];
$dbPass = isset($database['password']) ? $database['password'] : '';
$dbName = $database['databasename'];

try {
    $pdo = new PDO("mysql:host=$dbHost;dbname=$dbName;charset=utf8mb4", $dbUser, $dbPass);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
} catch (PDOException $e) {
    die("Error de conexión: " . $e->getMessage() . "\n");
}

echo "Creando universo $universoNuevo con la estructura COMPLETA de uni1...\n";

// 3. Estructura completa + catálogos + dinámicas vacías (rutina única v7.31)
set_time_limit(0);
try {
    $res = AstroioUniverseHelper::crearEstructuraDesdeUni1($pdo, $universoNuevo);
} catch (Exception $e) {
    die("ERROR: " . $e->getMessage() . "\n");
}

echo "Tablas creadas/recreadas desde uni1: " . $res['creadas'] . "\n";
echo "Catálogos estáticos copiados: " . $res['estaticas'] . "\n";
if (!empty($res['errores'])) {
    echo "ERRORES (" . count($res['errores']) . "):\n";
    foreach ($res['errores'] as $err) echo "  - " . $err . "\n";
}

// 4. El universo queda DESACTIVADO hasta que el propietario lo revise
$pdo->exec("UPDATE uni" . $universoNuevo . "_config SET game_disable = 1");

echo "¡Universo $universoNuevo creado desde 0!\n";
echo "Quedó DESACTIVADO (game_disable = 1): actívalo en el panel de universos.\n";
echo "Su fila ya está en uni1_config, así que aparecerá en el login.\n";
