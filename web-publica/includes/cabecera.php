<?php
/**
 * MC4 — Web pública · Cabecera común de las páginas
 * Uso: $titulo = '...'; $activa = 'partidas'; require includes/cabecera.php;
 */

require_once __DIR__ . '/funciones.php';

$titulo     = $titulo     ?? 'MC4 · Servidor privado';
$activa     = $activa     ?? '';
// Si la base de datos no responde, la web sigue pintándose como visitante
// (el diagnóstico de estado.php explica qué pasa).
$cuenta = null;
try {
    $cuenta = cuenta_actual();
} catch (Throwable $e) {
    $cuenta = null;
}
$cfg        = require __DIR__ . '/config.php';
$menu = [
    ''         => ['index.php',    'INICIO'],
    'partidas' => ['partidas.php', 'PARTIDAS'],
    'jugadores'=> ['jugadores.php','JUGADORES'],
    'chat'     => ['chat.php',     'CHAT'],
    'descarga' => ['descargar.php','DESCARGA'],
];
// WEB UNIFICADA: la parte admin vive DENTRO de esta web y solo se ve
// con rol='admin' (se pone en MySQL/phpMyAdmin o en admin.php).
if ($cuenta && ($cuenta['rol'] ?? '') === 'admin') {
    $menu['servidor'] = ['servidor.php', 'SERVIDOR'];
    $menu['admin']    = ['admin.php', 'ADMIN'];
}
?><!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title><?= limpiar($titulo) ?></title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&display=swap">
<link rel="icon" type="image/png" href="img/favicon.png">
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
        <?php if (($cuenta['rol'] ?? '') === 'admin'): ?>
          <a class="btn btn-mini btn-admin" href="servidor.php">PANEL&nbsp;ADMIN</a>
        <?php endif; ?>
        <a class="btn btn-mini btn-perfil" href="perfil.php">
          <?= avatar_img($cuenta['avatar'] ?? null, $cuenta['usuario']) ?>
          <span><?= limpiar($cuenta['usuario']) ?></span>
        </a>
        <a class="btn btn-mini btn-vacio" href="logout.php">SALIR</a>
      <?php else: ?>
        <a class="btn btn-mini btn-vacio" href="login.php">ENTRAR</a>
        <a class="btn btn-mini" href="registro.php">CREAR&nbsp;CUENTA</a>
      <?php endif; ?>
    </div>
  </div>
</header>
<main class="pagina">
<?php if (!empty($_SESSION['aviso'])): ?>
  <div class="aviso error"><?= limpiar($_SESSION['aviso']) ?></div>
  <?php unset($_SESSION['aviso']); ?>
<?php endif; ?>
