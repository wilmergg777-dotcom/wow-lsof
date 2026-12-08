/* KlikCuba — scripts pequeños */
// El helper global fillMunis() y window.CUBA_MUNIS se definen en includes/header.php (<head>).

// Carrusel de portada
(function () {
  var hero = document.querySelector('.hero');
  if (!hero) return;
  var slides = hero.querySelectorAll('.slide');
  var dots = hero.querySelectorAll('.dots button');
  var i = 0, timer;
  function show(n) {
    slides.forEach(function (s) { s.classList.remove('on'); });
    dots.forEach(function (d) { d.classList.remove('on'); });
    if (slides[n]) slides[n].classList.add('on');
    if (dots[n]) dots[n].classList.add('on');
    i = n;
  }
  function next() { show((i + 1) % Math.max(slides.length, 1)); }
  slides.forEach(function (s, n) {
    s.addEventListener('click', function (e) {
      if (e.target.closest('a')) return;
      next();
    });
  });
  dots.forEach(function (d, n) {
    d.addEventListener('click', function () { show(n); reset(); });
  });
  function reset() { clearInterval(timer); timer = setInterval(next, 6000); }
  reset();
})();

// Galería del detalle de producto
function galShow(src, el) {
  var main = document.getElementById('gal-main');
  if (main) main.src = src;
  document.querySelectorAll('.gallery-thumbs img').forEach(function (t) { t.classList.remove('on'); });
  if (el) el.classList.add('on');
}

// Métodos de pago en el checkout
function pickMethod(el, id) {
  document.querySelectorAll('.pay-method').forEach(function (m) { m.classList.remove('on'); });
  el.classList.add('on');
  document.getElementById(id).checked = true;
  var boxT = document.getElementById('box-transferencia');
  var boxC = document.getElementById('box-efectivo');
  if (boxT) boxT.style.display = id === 'transferencia' ? '' : 'none';
  if (boxC) boxC.style.display = id === 'efectivo' ? '' : 'none';
}

// Copiar al portapapeles
function copyTxt(el) {
  var txt = el.getAttribute('data-copy') || '';
  if (navigator.clipboard) navigator.clipboard.writeText(txt);
  var old = el.textContent;
  el.textContent = '¡Copiado!';
  setTimeout(function () { el.textContent = old; }, 1500);
}

// Confirmación antes de enviar (usar con onsubmit="return confirmDel('...')")
function confirmDel(msg) {
  return confirm(msg || '¿Seguro que quieres hacer esto?');
}

// Selector de fotos de galería / subidas
function togglePhoto(img, inputId) {
  img.classList.toggle('on');
  var input = document.getElementById(inputId);
  if (!input) return;
  var arr = [];
  document.querySelectorAll('#' + input.closest('form').id + ' .photo-pick img.on, #' + input.closest('form').id + ' .upload-list img').forEach(function (im) {
    if (im.getAttribute('data-src')) arr.push(im.getAttribute('data-src'));
  });
  input.value = JSON.stringify(arr);
}
function removeUpload(btn) {
  var wrap = btn.parentElement;
  var src = wrap.querySelector('img').getAttribute('data-src');
  var input = document.querySelector('#' + btn.closest('form').id + ' input[name="photos"]');
  var arr = [];
  try { arr = JSON.parse(input.value || '[]'); } catch (e) {}
  arr = arr.filter(function (x) { return x !== src; });
  input.value = JSON.stringify(arr);
  wrap.remove();
}

// Menú del avatar/foto de perfil: se abre con CLIC y se queda abierto.
// Antes era por hover (CSS) y se cerraba solo al bajar el mouse hacia una
// opción; en pantallas táctiles el hover no existe. Se cierra al pulsar de
// nuevo el chip, hacer clic fuera del menú o pulsar Esc.
(function () {
  var chip = document.getElementById('userChip');
  var wrap = document.getElementById('userMenu');
  if (!chip || !wrap) return;
  function setOpen(open) {
    wrap.classList.toggle('open', open);
    chip.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  chip.addEventListener('click', function (e) {
    e.preventDefault();
    setOpen(!wrap.classList.contains('open'));
  });
  document.addEventListener('click', function (e) {
    if (wrap.classList.contains('open') && !wrap.contains(e.target)) setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && wrap.classList.contains('open')) setOpen(false);
  });
})();

// Menú de administración en móvil: la barra de chips se desplaza en
// horizontal, así que al entrar en una opción la dejamos centrada y a la
// vista (en PC el menú es la columna fija y esto no afecta en nada).
(function () {
  var nav = document.querySelector('.admin-nav');
  if (!nav) return;
  var on = nav.querySelector('a.on');
  if (!on || typeof on.scrollIntoView !== 'function') return;
  function centerar() {
    try {
      if (window.matchMedia && !window.matchMedia('(max-width: 860px)').matches) return;
      var target = on.offsetLeft - (nav.clientWidth - on.offsetWidth) / 2;
      if (typeof nav.scrollTo === 'function') nav.scrollTo({ left: Math.max(0, target), behavior: 'smooth' });
      else nav.scrollLeft = Math.max(0, target);
    } catch (e) { /* sin problema si el navegador no soporta scrollTo */ }
  }
  centerar();
  window.addEventListener('resize', centerar);
})();

/* ============================================================
 * Subida de fotos: compresión automática + vista previa.
 * ¿Por qué? Las fotos de la galería del teléfono suelen pesar 3-8 MB y
 * el servidor las rechaza por el límite de subida de PHP sin avisar:
 * el usuario elegía la foto, parecía que no pasaba nada y el producto
 * nunca se publicaba ("la foto no se sube"). Ahora el NAVEGADOR reduce
 * la foto sola (máximo de lado + calidad) antes de enviarla y muestra
 * una miniatura, así se ve que la foto quedó elegida y la subida llega
 * completa. Si el navegador no soporta la compresión, se envía la
 * foto original (igual que antes).
 */
(function () {
  var MAX_GRANDE = 1600;          // lado mayor para fotos de producto y KYC
  var MAX_LOGO = 900;             // logo de la tienda y avatar
  var CALIDAD = 0.85;             // calidad JPEG del reescalado
  var MIN_COMPRIMIR = 350 * 1024; // por debajo de 350 KB se envía tal cual

  function comprimir(file, maxSide, done) {
    if (!file || file.size < MIN_COMPRIMIR) return done(file);
    if (file.type === 'image/gif') return done(file); // los GIF van tal cual
    var okTipo = /^image\/(jpeg|png|webp|bmp)$/i.test(file.type) || /\.(jpe?g|png|webp|bmp)$/i.test(file.name);
    if (!okTipo) return done(file);
    var img = new Image();
    var url = URL.createObjectURL(file);
    var limpiar = function () { URL.revokeObjectURL(url); };
    img.onload = function () {
      try {
        var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
        var esc = Math.min(1, maxSide / Math.max(w, h, 1));
        var nw = Math.max(1, Math.round(w * esc)), nh = Math.max(1, Math.round(h * esc));
        var cv = document.createElement('canvas');
        cv.width = nw; cv.height = nh;
        cv.getContext('2d').drawImage(img, 0, 0, nw, nh);
        cv.toBlob(function (blob) {
          limpiar();
          if (!blob) return done(file);
          var nueva;
          try {
            nueva = new File([blob], file.name.replace(/\.[^.]+$/, '') + '.jpg', { type: 'image/jpeg', lastModified: Date.now() });
          } catch (e) { return done(file); }
          done(blob.size < file.size ? nueva : file);
        }, 'image/jpeg', CALIDAD);
      } catch (e) { limpiar(); done(file); }
    };
    img.onerror = function () { limpiar(); done(file); };
    img.src = url;
  }

  function esImagen(input) {
    var a = (input.getAttribute('accept') || '').toLowerCase();
    if (!a || a.indexOf('apk') !== -1) return false; // el APK del admin no se toca
    return a.indexOf('image') !== -1 || a.indexOf('jpg') !== -1 || a.indexOf('jpeg') !== -1
        || a.indexOf('png') !== -1 || a.indexOf('webp') !== -1 || a.indexOf('gif') !== -1;
  }

  function miniatura(prev, src, texto) {
    var d = document.createElement('div');
    d.className = 'up';
    var im = document.createElement('img');
    im.src = src; im.alt = '';
    var t = document.createElement('span');
    t.textContent = texto;
    t.style.cssText = 'font-size:11px;color:#6B6580;display:block;max-width:84px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap';
    d.appendChild(im); d.appendChild(t);
    prev.appendChild(d);
  }

  function preparar(input) {
    if (!esImagen(input) || input.dataset.fotoComp === '1') return;
    input.dataset.fotoComp = '1';
    // Contenedor de miniaturas: en publicar es #preview-nuevas; en el resto
    // se crea justo debajo del input.
    var prev = input.multiple ? document.getElementById('preview-nuevas') : null;
    if (!prev) {
      prev = document.createElement('div');
      prev.className = 'upload-list';
      prev.style.marginTop = '8px';
      if (input.nextSibling) input.parentNode.insertBefore(prev, input.nextSibling);
      else input.parentNode.appendChild(prev);
    }
    input.addEventListener('change', function () {
      prev.innerHTML = '';
      var files = Array.prototype.slice.call(input.files || []);
      if (!files.length) return;
      var dt = (typeof DataTransfer === 'function') ? new DataTransfer() : null;
      var pend = files.length;
      files.forEach(function (f, i) {
        var maxSide = (input.id === 'photo_file' || input.name === 'avatar_file') ? MAX_LOGO : MAX_GRANDE;
        comprimir(f, maxSide, function (salida) {
          miniatura(prev, URL.createObjectURL(salida), salida.name + ' · ' + Math.round(salida.size / 1024) + ' KB');
          if (dt) { try { dt.items.add(salida); } catch (e) { dt = null; } }
          pend--;
          if (pend === 0 && dt) {
            try { input.files = dt.files; } catch (e) { /* navegador viejo: se envían las originales */ }
          }
        });
      });
    });
  }
  Array.prototype.slice.call(document.querySelectorAll('input[type="file"]')).forEach(preparar);
})();
