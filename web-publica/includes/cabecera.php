<?php
/**
 * MC4 — Web pública · Cabecera común de las páginas
 * Uso: $titulo = '...'; $activa = 'partidas'; require includes/cabecera.php;
 */

require_once __DIR__ . '/funciones.php';

$titulo     = $titulo     ?? 'MC4 · Servidor privado';
$activa     = $activa     ?? '';
$cuenta     = cuenta_actual();
$cfg        = require __DIR__ . '/config.php';
$menu = [
    ''         => ['index.php',    'INICIO'],
    'partidas' => ['partidas.php', 'PARTIDAS'],
    'jugadores'=> ['jugadores.php','JUGADORES'],
];
?><!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title><?= limpiar($titulo) ?></title>
<link rel="stylesheet" href="assets/estilo.css">
</head>
<body>
<header class="barra">
  <div class="barra-dentro">
    <a class="logo" href="index.php">
      <span class="logo-mc">MC4</span><span class="logo-resto">ZERO&nbsp;HOUR</span>
      <span class="logo-sub">SERVIDOR&nbsp;PRIVADO</span>
    </a>
    <nav class="menu">
      <?php foreach ($menu as $clave => [$enlace, $texto]): ?>
        <a href="<?= $enlace ?>" class="<?= $activa === $clave ? 'activa' : '' ?>"><?= $texto ?></a>
      <?php endforeach; ?>
    </nav>
    <div class="sesion">
      <?php if ($cuenta): ?>
        <a class="btn btn-mini" href="perfil.php"><?= limpiar($cuenta['usuario']) ?></a>
        <a class="btn btn-mini btn-vacio" href="logout.php">SALIR</a>
      <?php else: ?>
        <a class="btn btn-mini btn-vacio" href="login.php">ENTRAR</a>
        <a class="btn btn-mini" href="registro.php">CREAR&nbsp;CUENTA</a>
      <?php endif; ?>
    </div>
  </div>
</header>
<main class="pagina">
