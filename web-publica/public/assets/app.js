/* MC4 — Web pública
 * Auto-refresco de partidas (cada 10 s) y filtro de búsqueda.
 * Se carga en todas las páginas; solo actúa si encuentra sus elementos.
 */

(function () {
  'use strict';

  var lista = document.getElementById('lista-partidas');
  if (!lista) return;

  var filtro = document.getElementById('filtro');
  var contador = document.getElementById('contador-partidas');
  var INTERVALO = 10000;

  function esc(s) {
    var d = document.createElement('div');
    d.textContent = s == null ? '' : String(s);
    return d.innerHTML;
  }

  function haceCuando(iso) {
    if (!iso) return '—';
    var t = new Date(iso.replace(' ', 'T'));
    if (isNaN(t.getTime())) return '—';
    var s = Math.floor((Date.now() - t.getTime()) / 1000);
    if (s < 5) return 'ahora mismo';
    if (s < 60) return 'hace ' + s + ' s';
    if (s < 3600) return 'hace ' + Math.floor(s / 60) + ' min';
    return 'hace ' + Math.floor(s / 3600) + ' h';
  }

  function tarjeta(p) {
    var max = Math.max(1, parseInt(p.max_jugadores, 10) || 12);
    var jug = parseInt(p.jugadores, 10) || 0;
    var ocup = Math.min(100, Math.round(100 * jug / max));
    var nombre = p.nombre || 'Partida sin nombre';
    return '<article class="partida" data-buscar="' + esc((nombre + ' ' + (p.mapa || '') + ' ' + (p.modo || '')).toLowerCase()) + '">' +
      '<div class="partida-mapa">' + esc(p.mapa || 'MAPA') + '</div>' +
      '<div class="partida-info">' +
        '<h3>' + esc(nombre) + '</h3>' +
        '<p class="nota">' + esc(p.modo || 'modo libre') + ' · empezó ' + haceCuando(p.iniciada) +
        ' · actividad ' + haceCuando(p.actualizada) + '</p>' +
        '<div class="barra-jugadores"><span style="width:' + ocup + '%"></span></div>' +
      '</div>' +
      '<div class="partida-jugadores">' +
        '<p class="cifra">' + jug + '<span class="dim">/' + max + '</span></p>' +
        '<p class="nota">JUGADORES</p>' +
      '</div>' +
    '</article>';
  }

  function aplicarFiltro() {
    if (!filtro) return;
    var q = filtro.value.trim().toLowerCase();
    var visibles = 0;
    var arts = lista.querySelectorAll('.partida');
    arts.forEach(function (a) {
      var mostrar = !q || (a.getAttribute('data-buscar') || '').indexOf(q) !== -1;
      a.style.display = mostrar ? '' : 'none';
      if (mostrar) visibles++;
    });
    if (contador) {
      contador.textContent = visibles + ' de ' + arts.length + ' partidas';
    }
  }

  function refrescar() {
    fetch('api/partidas.php', { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d.ok) return;
        var ps = d.partidas || [];
        if (!ps.length) {
          lista.innerHTML = '<div class="vacio">No hay partidas en curso ahora mismo.<br>' +
            'Cuando alguien empiece una, aparecerá aquí al instante.</div>';
        } else {
          lista.innerHTML = ps.map(tarjeta).join('');
        }
        aplicarFiltro();
      })
      .catch(function () { /* sin conexión: se reintenta al siguiente ciclo */ });
  }

  if (filtro) {
    filtro.addEventListener('input', aplicarFiltro);
  }
  setInterval(refrescar, INTERVALO);
})();
