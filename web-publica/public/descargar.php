<?php
/**
 * MC4 — Web pública · Página de descarga de la APK del servidor
 */

require_once __DIR__ . '/boot.php';
$cfg    = require MC4_INCLUDES . '/config.php';
$cuenta = cuenta_actual();
$urlApk = (string) ($cfg['url_apk'] ?? '');

$titulo = 'Descargar la APK · MC4';
$activa = 'descarga';
require mc4_includes('cabecera.php');
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">CLIENTE DEL SERVIDOR · MULTIJUGADOR</p>
    <h1>DESCARGAR LA <span class="acento">APK</span></h1>
    <p class="nota">La versión del juego adaptada a este servidor, con el multijugador
      conectado a nuestras partidas. No es la app de la tienda oficial.</p>
  </div>
  <a class="btn btn-mini btn-vacio" href="index.php">VOLVER</a>
</section>

<section class="bloque bloque-descarga">
  <div class="caja-descarga">
    <div class="descarga-icono" aria-hidden="true">⬇</div>
    <div class="descarga-info">
      <h2>MODERN COMBAT 4 · APK DEL SERVIDOR</h2>
      <p class="nota">Tamaño: <strong>27,5 MB</strong> la APK · aparte van las <strong>dos OBB del juego</strong>
        (main.1100 y patch.12222, ≈ 2 GB, en <code>astroio.duckdns.org/de/</code>) ·
        Android 4.0 o superior · funciona con la cuenta que creas aquí en la web.</p>
    </div>
    <a class="btn btn-grande" href="<?= limpiar($urlApk) ?>" download rel="noopener">DESCARGAR AHORA</a>
  </div>
  <?php if (!$cuenta): ?>
    <p class="nota center">Antes de instalar, <a class="enlace" href="registro.php">crea tu cuenta</a>
      aquí en la web — la vas a necesitar para entrar en el juego.</p>
  <?php else: ?>
    <p class="nota center">Tu cuenta <strong><?= limpiar($cuenta['usuario']) ?></strong> ya está lista:
      úsala en el juego cuando la APK lo pida.</p>
  <?php endif; ?>
</section>

<section class="bloque dos-columnas">
  <div>
    <h2 class="titulo-seccion">CÓMO <span class="acento">INSTALARLA</span></h2>
    <ol class="pasos">
      <li><strong>Desinstala el MC4 original</strong> si lo tienes instalado
        (la APK del servidor sustituye a la de la tienda).</li>
      <li><strong>Descarga la APK</strong> con el botón de arriba.</li>
      <li><strong>Permite orígenes desconocidos</strong> cuando Android lo pida
        (Ajustes → Seguridad, o el aviso al abrir el archivo).</li>
      <li><strong>Copia las dos OBB</strong> (main.1100…obb y patch.12222…obb) en
        <code>Android/obb/com.gameloft.android.ANMP.GloftM4HM/</code> de tu memoria
        — sin las OBB el juego no arranca.</li>
      <li><strong>Instala</strong> tocando el archivo descargado y espera a que termine.</li>
      <li><strong>Abre el juego</strong>: cuando pida usuario y contraseña,
        usa exactamente los de tu cuenta de esta web.</li>
      <li><strong>Juega</strong>: tu partida aparecerá en
        <a class="enlace" href="partidas.php">partidas en vivo</a>.</li>
    </ol>
    <p class="nota">Si el juego no conecta: revisa que la cuenta esté activa
      (<a class="enlace" href="perfil.php">mi perfil</a>) y prueba otra vez —
      el estado del servidor se ve en la <a class="enlace" href="index.php">portada</a>.</p>
  </div>
  <div>
    <h2 class="titulo-seccion">PREGUNTAS <span class="acento">FRECUENTES</span></h2>
    <div class="faq">
      <p><strong>¿Es gratis?</strong><br>
        Sí: la cuenta se crea gratis aquí y el servidor lo mantiene la comunidad.</p>
      <p><strong>¿Sirve mi cuenta antigua del juego oficial?</strong><br>
        No: este servidor usa sus propias cuentas, creadas en esta web.</p>
      <p><strong>¿Puedo jugar con amigos?</strong><br>
        Sí — entrais a la misma partida y aparece en la lista de partidas en vivo.
        También podéis hablar en el <a class="enlace" href="chat.php">chat de la web</a>.</p>
      <p><strong>La instalación dice «app no instalada»</strong><br>
        Suele ser porque sigue instalado el MC4 original: desinstálalo y prueba de nuevo.</p>
      <p><strong>¿Dónde está el chat para hablar con los demás?</strong><br>
        Dentro de la web, en la sección <a class="enlace" href="chat.php">CHAT</a> del menú.</p>
    </div>
  </div>
</section>

<?php require mc4_includes('pie.php');
