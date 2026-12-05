<?php
/**
 * MC4 — Web pública · Chat interno de la comunidad
 * Solo usuarios con cuenta: los mensajes viven en MySQL (tabla chat).
 */

require_once __DIR__ . '/boot.php';
$cuenta = exigir_cuenta();      // sin sesión → al login
$db     = db();

// últimos 50 mensajes (el navegador luego pide solo los nuevos)
$st = $db->prepare(
    'SELECT * FROM (
        SELECT ch.id, cu.usuario, cu.rol, cu.avatar, ch.mensaje, ch.estado, ch.momento
        FROM chat ch JOIN cuentas cu ON cu.id = ch.cuenta_id
        ORDER BY ch.id DESC LIMIT 50
     ) ultimos ORDER BY id ASC'
);
$st->execute();
$mensajes = $st->fetchAll();
$esAdmin  = ($cuenta['rol'] ?? '') === 'admin';

$titulo = 'Chat de la comunidad · MC4';
$activa = 'chat';
require mc4_includes('cabecera.php');
?>

<section class="cabecera-pagina">
  <div>
    <p class="hero-antetitulo">COMUNIDAD · MENSAJES INTERNOS</p>
    <h1>CHAT DE LA <span class="acento">COMUNIDAD</span></h1>
    <p class="nota">Solo para jugadores con cuenta aquí en la web. Se actualiza solo.</p>
  </div>
  <div class="live"><span class="punto verde"></span>EN DIRECTO</div>
</section>

<section class="bloque bloque-chat">
  <div id="chat" class="chat"
       data-csrf="<?= limpiar(csrf_token()) ?>"
       data-usuario="<?= limpiar($cuenta['usuario']) ?>"
       data-admin="<?= $esAdmin ? '1' : '0' ?>">
    <div id="chat-mensajes" class="chat-mensajes">
      <?php foreach ($mensajes as $m): ?>
        <div class="chat-linea" data-id="<?= (int) $m['id'] ?>">
          <?= avatar_img($m['avatar'] ?? null, (string) $m['usuario']) ?>
          <div class="chat-cuerpo">
            <p class="chat-meta">
              <strong class="<?= ($m['rol'] ?? '') === 'admin' ? 'chat-admin' : '' ?>"><?= limpiar($m['usuario']) ?></strong>
              <?php if (($m['rol'] ?? '') === 'admin'): ?><span class="etiqueta-admin">ADMIN</span><?php endif; ?>
              <span class="nota"><?= hace_cuanto($m['momento']) ?></span>
            </p>
            <p class="chat-texto">
              <?php if (($m['estado'] ?? 'visible') === 'borrado'): ?>
                <span class="chat-borrado">[mensaje eliminado por un administrador]</span>
              <?php else: ?>
                <?= limpiar($m['mensaje']) ?>
              <?php endif; ?>
            </p>
          </div>
          <?php if ($esAdmin && ($m['estado'] ?? 'visible') === 'visible'): ?>
            <form class="chat-borrar" method="post" action="api/chat.php?accion=borrar">
              <input type="hidden" name="csrf" value="<?= limpiar(csrf_token()) ?>">
              <input type="hidden" name="id" value="<?= (int) $m['id'] ?>">
              <button class="btn btn-mini btn-vacio" type="submit" title="Ocultar este mensaje">✕</button>
            </form>
          <?php endif; ?>
        </div>
      <?php endforeach; ?>
      <?php if (!$mensajes): ?>
        <div class="vacio">Nadie ha escrito nada todavía. ¡Rompe el hielo!</div>
      <?php endif; ?>
    </div>

    <form id="chat-formulario" class="chat-formulario">
      <input type="hidden" name="csrf" value="<?= limpiar(csrf_token()) ?>">
      <input id="chat-texto" type="text" maxlength="500" autocomplete="off"
             placeholder="Escribe un mensaje a la comunidad…" autofocus>
      <button class="btn" type="submit">ENVIAR</button>
    </form>
    <p class="nota" id="chat-aviso">Escribiendo como <strong><?= limpiar($cuenta['usuario']) ?></strong>
      — respeto por encima de todo; un admin puede ocultar mensajes fuera de lugar.</p>
  </div>
</section>

<script>
(function () {
  'use strict';
  var caja    = document.getElementById('chat');
  var lista   = document.getElementById('chat-mensajes');
  var formu   = document.getElementById('chat-formulario');
  var texto   = document.getElementById('chat-texto');
  var aviso   = document.getElementById('chat-aviso');
  if (!caja || !lista || !formu) return;

  var CSRF   = caja.getAttribute('data-csrf');
  var YO     = caja.getAttribute('data-usuario');
  var ADMIN  = caja.getAttribute('data-admin') === '1';
  var ultimo = 0;

  function esc(s) {
    var d = document.createElement('div');
    d.textContent = s == null ? '' : String(s);
    return d.innerHTML;
  }

  function haceCuando(iso) {
    var t = new Date(iso.replace(' ', 'T'));
    if (isNaN(t.getTime())) return '—';
    var s = Math.floor((Date.now() - t.getTime()) / 1000);
    if (s < 5)  return 'ahora mismo';
    if (s < 60) return 'hace ' + s + ' s';
    if (s < 3600) return 'hace ' + Math.floor(s / 60) + ' min';
    return 'hace ' + Math.floor(s / 3600) + ' h';
  }

  function linea(m) {
    var div = document.createElement('div');
    div.className = 'chat-linea';
    div.setAttribute('data-id', m.id);
    var textoMsg = m.borrado
      ? '<span class="chat-borrado">[mensaje eliminado por un administrador]</span>'
      : esc(m.texto);
    div.innerHTML =
      '<img class="avatar-mini" src="' + esc(m.avatar) + '" alt="avatar">' +
      '<div class="chat-cuerpo">' +
        '<p class="chat-meta"><strong' + (m.rol === 'admin' ? ' class="chat-admin"' : '') + '>' + esc(m.usuario) + '</strong>' +
        (m.rol === 'admin' ? '<span class="etiqueta-admin">ADMIN</span>' : '') +
        '<span class="nota">' + haceCuando(m.cuando) + '</span></p>' +
        '<p class="chat-texto">' + textoMsg + '</p>' +
      '</div>' +
      (ADMIN && !m.borrado
        ? '<button class="btn btn-mini btn-vacio chat-borrar" data-id="' + m.id + '" title="Ocultar mensaje">✕</button>'
        : '');
    return div;
  }

  function abrirAbajo() {
    lista.scrollTop = lista.scrollHeight;
  }

  function mayorId() {
    var filas = lista.querySelectorAll('.chat-linea[data-id]');
    var max = 0;
    filas.forEach(function (f) {
      max = Math.max(max, parseInt(f.getAttribute('data-id'), 10) || 0);
    });
    return max;
  }

  function leer() {
    ultimo = mayorId();
    fetch('api/chat.php?accion=leer&ultimo=' + ultimo, { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d.ok || !d.mensajes || !d.mensajes.length) return;
        d.mensajes.forEach(function (m) {
          var existente = lista.querySelector('.chat-linea[data-id="' + m.id + '"]');
          if (existente) return;
          lista.appendChild(linea(m));
        });
        abrirAbajo();
      })
      .catch(function () { /* se reintenta en el siguiente ciclo */ });
  }

  formu.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var t = texto.value.trim();
    if (!t) return;
    var datos = new FormData();
    datos.append('accion', 'enviar');
    datos.append('texto', t);
    datos.append('csrf', CSRF);
    fetch('api/chat.php', { method: 'POST', body: datos })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d.ok && d.mensaje) {
          texto.value = '';
          if (!lista.querySelector('.chat-linea[data-id="' + d.mensaje.id + '"]')) {
            lista.appendChild(linea(d.mensaje));
            abrirAbajo();
          }
        } else if (aviso) {
          aviso.textContent = d.error || 'No se pudo enviar.';
          setTimeout(function () { location.reload(); }, 2500);
        }
      })
      .catch(function () {
        if (aviso) aviso.textContent = 'Sin conexión con el chat — reintenta.';
      });
  });

  lista.addEventListener('click', function (ev) {
    var btn = ev.target.closest('.chat-borrar');
    if (!btn) return;
    ev.preventDefault();
    if (!confirm('¿Ocultar este mensaje?')) return;
    var datos = new FormData();
    datos.append('accion', 'borrar');
    datos.append('id', btn.getAttribute('data-id'));
    datos.append('csrf', CSRF);
    fetch('api/chat.php', { method: 'POST', body: datos })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d.ok) location.reload();
      });
  });

  abrirAbajo();
  setInterval(leer, 3000);
})();
</script>

<?php require mc4_includes('pie.php');
