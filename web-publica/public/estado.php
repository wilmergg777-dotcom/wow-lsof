<?php
/**
 * MC4 — Diagnóstico de la instalación (estado.php)
 *
 * Abre esta página en el navegador cuando algo falle: muestra en verde/rojo
 * qué está bien y qué falta (versión de PHP, extensiones, archivos, base de
 * datos, tablas y columnas). No muestra contraseñas ni datos sensibles.
 */

require_once __DIR__ . '/boot.php';

$chequeos = [];

function chequear(string $nombre, callable $prueba): void
{
    global $chequeos;
    try {
        $r = $prueba();
        $chequeos[] = ['nombre' => $nombre, 'ok' => (bool) ($r['ok'] ?? false),
                       'detalle' => (string) ($r['detalle'] ?? ''), 'ayuda' => (string) ($r['ayuda'] ?? '')];
    } catch (Throwable $e) {
        $chequeos[] = ['nombre' => $nombre, 'ok' => false, 'detalle' => $e->getMessage(), 'ayuda' => ''];
    }
}

/* 1 · PHP y extensiones */
chequear('Versión de PHP (7.4 o superior)', static fn () => [
    'ok' => version_compare(PHP_VERSION, '7.4.0', '>='),
    'detalle' => 'PHP ' . PHP_VERSION,
    'ayuda' => 'Si tu VPS tiene PHP 7.0-7.3, activa PHP 8.x en el panel o pide ayuda: la web usa sintaxis moderna.',
]);

foreach (['pdo_mysql' => 'driver MySQL (PDO)', 'session' => 'sesiones', 'json' => 'JSON',
          'filter' => 'validaciones', 'hash' => 'hash seguro', 'mbstring' => 'texto multibyte'] as $ext => $que) {
    chequear("Extensión PHP «{$ext}» ({$que})", static fn () => [
        'ok' => extension_loaded($ext),
        'detalle' => extension_loaded($ext) ? 'cargada' : 'NO cargada',
        'ayuda' => "Instala la extensión: sudo apt install php-{$ext}  (o activa su casilla en el panel del hosting).",
    ]);
}

/* 2 · Archivos de la web */
chequear('Carpeta includes/ encontrada', static fn () => [
    'ok' => is_dir(MC4_INCLUDES),
    'detalle' => MC4_INCLUDES,
    'ayuda' => 'Sube también la carpeta includes/ del ZIP, al mismo nivel que los archivos .php.',
]);
chequear('Configuración includes/config.php', static function () {
    $ruta = MC4_INCLUDES . '/config.php';
    if (!is_file($ruta)) {
        return ['ok' => false, 'detalle' => 'no existe', 'ayuda' => 'Copia includes/config.php desde el ZIP (viene de ejemplo).'];
    }
    $cfg = require $ruta;
    $sinCambiar = ($cfg['db']['clave'] ?? '') === 'CAMBIA_ESTA_CLAVE_MYSQL';
    return [
        'ok' => !$sinCambiar,
        'detalle' => $sinCambiar ? 'config.php está SIN EDITAR (clave de ejemplo)' : 'presente',
        'ayuda' => $sinCambiar ? 'Edita includes/config.php con la clave real de MySQL (la que usaría instalar-web-publica.sh).' : '',
    ];
});
chequear('Carpeta assets/ con el diseño (CSS)', static fn () => [
    'ok' => is_file(__DIR__ . '/assets/estilo.css'),
    'detalle' => is_file(__DIR__ . '/assets/estilo.css') ? 'estilo.css presente' : 'falta assets/estilo.css',
    'ayuda' => 'Sube la carpeta assets/ completa por FTP.',
]);
chequear('Imágenes (fondo y avatares)', static function () {
    $okFondo = is_file(__DIR__ . '/img/fondo.jpg');
    $okAva   = is_file(__DIR__ . '/img/avatares/a1.jpg');
    return [
        'ok' => $okFondo && $okAva,
        'detalle' => ($okFondo ? 'fondo ✓' : 'FALTA img/fondo.jpg') . ' · ' . ($okAva ? 'avatares ✓' : 'FALTA img/avatares/'),
        'ayuda' => 'Sube la carpeta img/ completa del ZIP (fondo + 8 avatares).',
    ];
});

/* 3 · Base de datos */
chequear('Conexión a la base de datos', static function () {
    $pdo = db();
    if (method_exists($pdo, 'getAttribute') && ($pdo->getAttribute(PDO::ATTR_SERVER_VERSION) ?? '') !== '') {
        return ['ok' => true, 'detalle' => 'conectada · servidor MySQL/MariaDB ' . $pdo->getAttribute(PDO::ATTR_SERVER_VERSION), 'ayuda' => ''];
    }
    return ['ok' => true, 'detalle' => 'conectada', 'ayuda' => ''];
});
chequear('Tablas de la base de datos', static function () {
    $pdo   = db();
    $tablas = ['cuentas', 'sesiones_api', 'partidas', 'estado_servidor', 'intentos_login', 'chat'];
    $faltan = [];
    foreach ($tablas as $t) {
        try {
            $pdo->query("SELECT 1 FROM {$t} LIMIT 1");
        } catch (Throwable $e) {
            $faltan[] = $t;
        }
    }
    return [
        'ok' => !$faltan,
        'detalle' => $faltan ? 'falta(n): ' . implode(', ', $faltan) : 'las 6 tablas existen',
        'ayuda' => $faltan ? 'Importa en phpMyAdmin sql/mc4_web.sql (esquema) y luego sql/migracion_chat_avatares.sql (chat + avatares).' : '',
    ];
});
chequear('Columnas nuevas (rol y avatar en cuentas)', static function () {
    $pdo = db();
    $faltan = [];
    foreach (['rol', 'avatar'] as $col) {
        try {
            $pdo->query("SELECT {$col} FROM cuentas LIMIT 1");
        } catch (Throwable $e) {
            $faltan[] = $col;
        }
    }
    return [
        'ok' => !$faltan,
        'detalle' => $faltan ? 'falta(n): ' . implode(', ', $faltan) : 'rol ✓ · avatar ✓',
        'ayuda' => $faltan ? 'Importa en phpMyAdmin sql/migracion_chat_avatares.sql (añade avatar y tabla chat).' : '',
    ];
});

/* 4 · Resumen */
$malos = array_filter($chequeos, static fn ($c) => !$c['ok']);

$titulo = 'Diagnóstico · MC4';
require mc4_includes('cabecera.php');
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">INSTALACIÓN · DIAGNÓSTICO</p>
    <h1>ESTADO DE LA <span class="acento">WEB</span></h1>
    <p class="nota">Esta página revisa la instalación por dentro. Si todo sale verde, la web está completa.</p>
  </div>
  <a class="btn btn-mini btn-vacio" href="index.php">VOLVER AL INICIO</a>
</section>

<section class="bloque">
  <?php if (!$malos): ?>
    <div class="aviso"><strong>TODO EN ORDEN</strong> — la web está completa y conectada a su base de datos.</div>
  <?php else: ?>
    <div class="aviso error"><strong>Hay <?= count($malos) ?> cosa(s) que arreglar</strong> — sigue la «ayuda» de cada línea en rojo:</div>
  <?php endif; ?>

  <div class="contenedor-tabla">
    <table class="tabla">
      <thead><tr><th>COMPROBACIÓN</th><th>ESTADO</th><th>DETALLE</th></tr></thead>
      <tbody>
      <?php foreach ($chequeos as $c): ?>
        <tr>
          <td><strong><?= limpiar($c['nombre']) ?></strong></td>
          <td class="<?= $c['ok'] ? 'ok-verde' : 'ok-rojo' ?>"><?= $c['ok'] ? '✓ BIEN' : '✕ FALTA' ?></td>
          <td>
            <?= limpiar($c['detalle']) ?>
            <?php if (!$c['ok'] && $c['ayuda']): ?>
              <br><span class="nota">Ayuda: <?= limpiar($c['ayuda']) ?></span>
            <?php endif; ?>
          </td>
        </tr>
      <?php endforeach; ?>
      </tbody>
    </table>
  </div>
  <p class="nota">Esta página es pública pero no muestra claves ni datos personales. Cuando todo esté bien puedes dejarla sin problema.</p>
</section>

<?php require mc4_includes('pie.php');
