/**
 * ASTROIO — GALAXIA 3D (cliente 3D del Xnova tradicional) — rama xnova3d
 * -----------------------------------------------------------------------
 * La página de galaxia pasa a ser un visor 3D a pantalla completa.
 * El cliente 3D consume la MISMA base de datos que el juego clásico:
 *  - Datos: window.ASTRO_G3D (inyectado por page.galaxy.default.tpl desde
 *    ShowGalaxyPage::show()).
 *  - Navegación sin recargar por la API JSON del juego:
 *      game.php?page=galaxy&mode=fetch&galaxy=G&system=S
 *    (cobra deuterio igual que la vista clásica).
 *  - Acciones REALES usando las funciones estándar del juego:
 *      doit(missionID, planetID)   -> fleetAjax (scripts/game/galaxy.js):
 *                                   6 = espionaje, 8 = reciclar escombros
 *      doitAst(g, s, p)            -> fleetAjax: 32 = reciclar asteroide
 *      ?page=fleetTable&...target_mission=N -> flujo real de flotas:
 *                                   1 atacar, 3 transportar, 4 desplegar,
 *                                   5 retener, 7 COLONIZAR, 9 destruir luna,
 *                                   15 expedición, 32 asteroide
 *      Dialog.Playercard / Dialog.PM / Dialog.Buddy / OpenPopup (base.js)
 * Reglas visuales v2.4.34 (petición del propietario, maqueta aprobada):
 *  - SIN cabecera superior y SIN panel de tablas: visor 3D a pantalla completa
 *    con SOLO la barra de navegación G/S flotante arriba a la izquierda.
 *  - El panel OBJETIVO (detalle + acciones reales) aparece SOLO al hacer clic
 *    en un planeta; clic en el vacío lo desmarca y lo cierra. Sin auto-selección.
 * - Botón Reciclar SOLO si la posición tiene escombros (o asteroide 32).
 * - Botón Colonizar SOLO en posiciones libres (sin asteroides).
 * - Destruir luna SOLO si hay luna.
 */
(function () {
        'use strict';

        /* El fork carga los scripts del juego en el <head> (main.header.tpl),
           antes de que exista el HUD. Todo el motor se inicializa en DOM ready. */
        function iniciar() {

        if (!window.THREE) {
                var cg = document.getElementById('ag3d_carga');
                if (cg) cg.innerHTML = '<div style="color:#ff4488;letter-spacing:1px">ERROR: falta scripts/game/three.min.js</div>';
                return;
        }
        if (!window.ASTRO_G3D) {
                var cg2 = document.getElementById('ag3d_carga');
                if (cg2) cg2.innerHTML = '<div style="color:#ff4488;letter-spacing:1px">ERROR: faltan datos de la galaxia (ASTRO_G3D)</div>';
                return;
        }

        var D0 = window.ASTRO_G3D;
        var MAX_G = parseInt(D0.maxGalaxy, 10) || 1;
        var MAX_S = parseInt(D0.maxSystem, 10) || 1;
        var MAX_P = parseInt(D0.maxPlanets, 10) || 15;
        var HOME = { g: parseInt(D0.curGalaxy, 10), s: parseInt(D0.curSystem, 10), p: parseInt(D0.curPlanet, 10) };
        var DPATH = (D0.dpath || 'styles/themes/gow/').replace(/\/?$/, '/');

        /* ================= ESTADOS / COLORES ================= */
        var CLASES = {
                banned: '#ff4488', vacation: '#ffaa33', longinactive: '#667788',
                inactive: '#8899aa', strong: '#ff4488', noob: '#66ff99'
        };
        function colorDe(f) {
                if (f.own) return '#4a9eff';
                var cl = f.ucl || [];
                for (var i = 0; i < cl.length; i++) if (CLASES[cl[i]]) return CLASES[cl[i]];
                return '#c9d6e8';
        }
        function nombreEstado(f) {
                if (f.own) return 'Propio';
                var cl = f.ucl || [];
                for (var i = 0; i < cl.length; i++) {
                        if (D0.short && D0.short[cl[i]]) return D0.short[cl[i]];
                        return cl[i];
                }
                return 'Ocupado';
        }
        /* Iconos de clima dibujados por código (SVG mico, cero emojis) */
        var CLIMA_ICON = {
                        despejado: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
                        brisa_solar: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="8" r="3"/><path d="M8 2.5v1.5M2.5 8H4M4.2 4.2 3.2 3.2M11.8 4.2l1-1"/><path d="M13.5 20a4 4 0 0 1 0-8 5 5 0 0 1 9.4 1.5A3.5 3.5 0 0 1 21.5 20z"/></svg>',
                        viento_estelar: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 20A7 7 0 0 1 4 13c0-5 4-9 10-10 3 6 2 12-3 17z"/><path d="M4 21c3-5 7-9 12-12"/></svg>',
                        cristalino: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8L21.5 17.5l-1.8.7L19 20l-.7-1.8L16.5 17.5l1.8-.7z"/></svg>',
                        niebla: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h18M6 12h13M4 16h15M8 20h9"/></svg>',
                        tormenta_solar: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h7l-1 8 10-12h-7l1-8z"/></svg>',
                        meteoros: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="15.5" cy="15.5" r="4.5"/><path d="M12 12 3 3"/><path d="M10 15H6M12.5 18.5 10 21M15 11V7M18 9l3-3"/></svg>',
                        nebulosa: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2h4"/><path d="M12 2v3"/><path d="M18.5 13a6.5 6.5 0 1 1-13 0c0-4.2 3-7.5 6.5-7.5s6.5 3.3 6.5 7.5z"/><path d="M9.5 13h5"/></svg>',
                        plasma: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 8h.01M15 10h.01M11 15h.01M16 15h.01M7 12h.01"/><path d="M12 3a9 9 0 0 0 0 18"/></svg>',
                        eclipse: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 3v18"/></svg>',
                        campo_mag: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 12a3 3 0 1 1 3 3 6 6 0 1 1-6-6 9 9 0 0 1 9 9"/></svg>',
                        aurora: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l7 10-7 10-7-10z"/></svg>',
                        agujero: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="13" rx="8" ry="4"/><path d="M4 13c0 2.6 3.6 4.5 8 4.5s8-1.9 8-4.5"/></svg>',
                        singularidad: '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="#111827"/></svg>',
        };
        function climaEmoji(c) { return CLIMA_ICON[c] || '<svg class="mico" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 15a4.5 4.5 0 0 0 0-9 6 6 0 0 0-11.4 1.7A4 4 0 0 0 5.5 15z"/><path d="M8 19l-1 2.5M12 19l-1 2.5M16 19l-1 2.5"/></svg>'; }

        /* ================= UTILIDADES ================= */
        function mulberry32(a) {
                return function () {
                        a |= 0; a = a + 0x6D2B79F5 | 0;
                        var t = Math.imul(a ^ a >>> 15, 1 | a);
                        t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
                        return ((t ^ t >>> 14) >>> 0) / 4294967296;
                };
        }
        function fmt(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
        function fmtCorto(n) { if (n >= 1e6) return (n / 1e6).toFixed(1).replace('.0', '') + 'M'; if (n >= 1e4) return Math.round(n / 1e3) + 'K'; return fmt(n); }
        function fecha(ts) { // v2.4.17: formato dd/mm/aaaa hh:mm para eventos
                var d = new Date(ts * 1000);
                function p2(n) { return (n < 10 ? '0' : '') + n; }
                return p2(d.getDate()) + '/' + p2(d.getMonth() + 1) + '/' + d.getFullYear() + ' ' + p2(d.getHours()) + ':' + p2(d.getMinutes());
        }
        function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]; }); }
        function toast(msg) {
                var box = document.getElementById('ag3d_toasts');
                if (!box) return;
                var el = document.createElement('div');
                el.className = 'ag3d_toast'; el.innerHTML = msg;
                box.appendChild(el);
                setTimeout(function () { el.classList.add('visible'); }, 10);
                setTimeout(function () { el.classList.remove('visible'); setTimeout(function () { el.remove(); }, 350); }, 2600);
        }
        function $(id) { return document.getElementById(id); }

        /* ================= ESTADO GLOBAL ================= */
        var estado = {
                g: parseInt(D0.galaxy, 10), s: parseInt(D0.system, 10),
                filas: D0.rows || [],
                sel: null,
                orden: 'pos',
                construido: null,
                focus: null,
                seguir: 0,
                score: D0.score || [],
                scoreMe: D0.scoreMe || { rank: 0, pts: 0 },
                me: D0.me || { pts: 0, rank: 0 },
                cargando: false
        };

        /* ================= ESCENA 3D ================= */
        var cont = $('ag3d_canvas');
        var escena = new THREE.Scene();
        escena.fog = new THREE.FogExp2(0x0a101e, 0.0022);
        var camara = new THREE.PerspectiveCamera(55, cont.clientWidth / Math.max(cont.clientHeight, 1), 0.1, 3000);
        camara.position.set(0, 26, 46);
        var controles = new THREE.OrbitControls(camara, cont);
        controles.enableDamping = true;
        controles.dampingFactor = 0.08;
        controles.minDistance = 12;
        controles.maxDistance = 170;
        controles.maxPolarAngle = Math.PI * 0.52;
        controles.enablePan = false;
        controles.addEventListener('start', function () { estado.seguir = 0; estado.focus = null; });

        var renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        renderer.setSize(cont.clientWidth, cont.clientHeight);
        cont.appendChild(renderer.domElement);

        escena.add(new THREE.AmbientLight(0x3a4a66, 1.25));
        var luzSol = new THREE.PointLight(0xffdd88, 1.6, 260);
        escena.add(luzSol);

        (function estrellas() {
                var n = 2600, pos = new Float32Array(n * 3);
                for (var i = 0; i < n * 3; i += 3) {
                        pos[i] = (Math.random() - 0.5) * 900;
                        pos[i + 1] = (Math.random() - 0.5) * 500;
                        pos[i + 2] = (Math.random() - 0.5) * 900;
                }
                var geo = new THREE.BufferGeometry();
                geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
                escena.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xaec4e8, size: 0.6, transparent: true, opacity: 0.75 })));
        })();

        var sol = new THREE.Mesh(new THREE.SphereGeometry(3.1, 28, 22), new THREE.MeshBasicMaterial({ color: 0xffc766 }));
        escena.add(sol);

        function glow(hex, size) {
                var cv = document.createElement('canvas'); cv.width = cv.height = 64;
                var c = cv.getContext('2d');
                var h = hex.replace('#', '');
                var rgb = parseInt(h.slice(0, 2), 16) + ',' + parseInt(h.slice(2, 4), 16) + ',' + parseInt(h.slice(4, 6), 16);
                var rg = c.createRadialGradient(32, 32, 2, 32, 32, 30);
                rg.addColorStop(0, 'rgba(' + rgb + ',0.85)');
                rg.addColorStop(0.4, 'rgba(' + rgb + ',0.28)');
                rg.addColorStop(1, 'rgba(' + rgb + ',0)');
                c.fillStyle = rg; c.fillRect(0, 0, 64, 64);
                var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
                sp.scale.set(size, size, 1);
                return sp;
        }
        var corona = glow('#ffb347', 22);
        escena.add(corona);
        var nucleo = glow('#fff3d0', 7);
        escena.add(nucleo);

        function etiqueta(texto, color, escala) {
                var cv = document.createElement('canvas'); cv.width = 512; cv.height = 96;
                var c = cv.getContext('2d');
                var sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false }));
                sp.scale.set(escala * 5.3, escala, 1);
                redibujarEtiqueta(sp, texto, color);
                return sp;
        }
        function redibujarEtiqueta(sp, texto, color) {
                var cv = sp.material.map.image;
                var c = cv.getContext('2d');
                c.clearRect(0, 0, cv.width, cv.height);
                /* v7.16: si el texto no cabe en el canvas de 512px (nombres largos de
                   jugador), la fuente se reduce hasta caber — antes se recortaba */
                var fs = 34;
                c.font = '700 ' + fs + 'px "Segoe UI", Arial, sans-serif';
                var tw = c.measureText(texto).width;
                if (tw > 488) {
                        fs = Math.max(16, Math.floor(fs * 488 / tw));
                        c.font = '700 ' + fs + 'px "Segoe UI", Arial, sans-serif';
                }
                c.textAlign = 'center'; c.textBaseline = 'middle';
                c.shadowColor = 'rgba(0,0,0,0.95)'; c.shadowBlur = 8;
                c.fillStyle = color;
                c.fillText(texto, 256, 48);
                sp.material.map.needsUpdate = true;
        }

        function texPlaneta(cA, cB, seed) {
                var cv = document.createElement('canvas'); cv.width = cv.height = 128;
                var c = cv.getContext('2d');
                var rng = mulberry32(seed);
                c.fillStyle = cB; c.fillRect(0, 0, 128, 128);
                for (var i = 0; i < 30; i++) {
                        c.fillStyle = rng() < 0.5 ? cA : cB;
                        c.globalAlpha = 0.22 + rng() * 0.4;
                        c.fillRect(0, rng() * 128, 128, 3 + rng() * 15);
                }
                c.globalAlpha = 1;
                var g = c.createRadialGradient(46, 46, 8, 64, 64, 74);
                g.addColorStop(0, 'rgba(255,255,255,0.28)');
                g.addColorStop(0.55, 'rgba(0,0,0,0)');
                g.addColorStop(1, 'rgba(0,0,0,0.6)');
                c.fillStyle = g; c.fillRect(0, 0, 128, 128);
                return new THREE.CanvasTexture(cv);
        }

        // texturas REALES del juego (styles/theme/gow/planeten) con caché:
        // planetas grandes, luna, asteroide y escombros. Fallback: procedural.
        var texLoader = new THREE.TextureLoader();
        texLoader.setCrossOrigin('anonymous');
        var texCache = {}, texFila = [];
        function texPoner(url, tx) {
                texCache[url] = tx;
                texFila.push(url);
                if (texFila.length > 40) { // cap de memoria: evicta la más vieja
                        var viejo = texFila.shift();
                        if (texCache[viejo]) { texCache[viejo].dispose(); delete texCache[viejo]; }
                }
        }
        function aplicarTextura(malla, tx, comoBump) {
                if (!malla.parent) return;
                malla.material.map = tx;
                if (comoBump && malla.material.bumpMap !== undefined) {
                        malla.material.bumpMap = tx; malla.material.bumpScale = 0.02;
                }
                malla.material.needsUpdate = true;
        }
        function texturaReal(url, malla, comoBump) {
                try {
                        if (texCache[url]) { aplicarTextura(malla, texCache[url], comoBump); return; }
                        texLoader.load(url, function (tx) {
                                texPoner(url, tx);
                                aplicarTextura(malla, tx, comoBump);
                        }, undefined, function () { /* mantiene la procedural */ });
                } catch (e) { /* procedural */ }
        }

        /* v7.16 (petición del propietario): separación entre órbitas 1.65 -> 2.30.
           Los planetas grandes (radio hasta ~1.3) quedaban tocándose con los de
           la órbita vecina ("planetas muy pegados"). El encuadre de cámara usa
           R_SISTEMA y se adapta solo al nuevo tamaño del disco (ver encuadre). */
        var radioOrb = function (p) { return 8 + (p - 1) * 2.3; };
        var grupoSistema = null, objetivoSprites = [], rayTargets = [];

        /* v2.4.18 — ENCUADRE ADAPTATIVO (fix móvil): en pantallas estrechas
           (retrato) la cámara fija solo veía 3-4 órbitas y cielo negro, porque
           el sistema mide ~62 unidades de diámetro y el ancho visible ~24.
           Ahora, si el aspecto es vertical, la cámara se aleja lo justo para
           que el sistema COMPLETO entre por el ancho, con vista tipo mapa y
           el disco levantado por encima del panel inferior. En PC se conserva
           el encuadre de siempre (0,26,46) sin ningún cambio. */
        var R_SISTEMA = radioOrb(MAX_P) + 6;
        /* v2.4.20 — recorte vertical: con el panel de posiciones abierto (68% del
           alto) solo queda una franja visible arriba; setViewOffset desplaza la
           proyección para que el sistema se vea DENTRO de esa franja, sin tocar
           el target de OrbitControls (el giro sigue siendo natural).
           v2.4.20: recorte algo menor (0.26) para que el disco salga más grande
           (v2.4.19 lo había achicado demasiado según el usuario). */
        function vistaRecorte() {
                if (!window.matchMedia || !matchMedia('(max-width: 900px)').matches) return;
                var w = cont.clientWidth, h = Math.max(cont.clientHeight, 1);
                var app = document.getElementById('ag3d_app');
                var oculto = app && app.classList.contains('pos-off');
                /* v7.16: con el OBJETIVO abierto como tarjeta compacta en la esquina
                   superior derecha, el recorte 0.26 subía el sistema DETRÁS de la
                   tarjeta: se deja casi centrado (0.06) y el planeta enfocado cae
                   visible a la izquierda de la tarjeta. Sin tarjeta también se
                   centra más (0.26 -> 0.12): la hoja inferior que justificaba ese
                   hueco bajo desapareció en v2.4.34 y la mitad de la pantalla
                   quedaba en negro. */
                var abierto = app && app.classList.contains('det-open');
                camara.setViewOffset(w, h, 0, Math.round(h * (abierto ? 0.06 : (oculto ? 0.10 : 0.12))), w, h);
        }
        function encuadre() {
                var w = cont.clientWidth, h = Math.max(cont.clientHeight, 1);
                camara.aspect = w / h;
                camara.updateProjectionMatrix();
                renderer.setSize(w, h);
                if (w && w / h < 0.95) { // móvil / retrato
                        var vF = camara.fov * Math.PI / 180;
                        var hF = 2 * Math.atan(Math.tan(vF / 2) * (w / h));
                        var dist = Math.min((R_SISTEMA * 1.02) / Math.tan(hF / 2), 150); // v2.4.20: disco más grande
                        controles.maxDistance = Math.max(170, Math.round(dist * 1.25));
                        controles.target.set(0, 0, R_SISTEMA * 0.06); // leve, el recorte hace el resto
                        camara.position.set(0, dist * 0.70, dist * 0.72); // polar ~46°, vista mapa
                        vistaRecorte();
                } else { // PC: encuadre original; v7.16 SOLO se aleja si la ventana es
                        // estrecha, para que el disco (ahora más grande) no se corte
                        controles.maxDistance = 170;
                        controles.target.set(0, 0, 0);
                        var distBase = Math.sqrt(26 * 26 + 46 * 46);
                        var vF2 = camara.fov * Math.PI / 180;
                        var hF2 = 2 * Math.atan(Math.tan(vF2 / 2) * camara.aspect);
                        var kPC = Math.max(1, (R_SISTEMA * 1.05) / Math.tan(hF2 / 2) / distBase);
                        camara.position.set(0, 26 * kPC, 46 * kPC); // mismo ángulo, más lejos si hace falta
                        camara.clearViewOffset();
                }
        }
        encuadre();

        /* v2.4.20 — helpers móviles: detección en vivo y distancia de foco.
           En móvil el acercamiento a un planeta es más abierto (20) que en
           PC (16); v2.4.20 lo acerca de 24 a 20 porque el usuario notó los
           planetas demasiado pequeños en la vista de detalle. */
        function esMovil() { return window.matchMedia && matchMedia('(max-width: 900px)').matches; }
        function distFoco() { return esMovil() ? 20 : 16; }

        // órbitas 1..MAX_P + anillo de espacio profundo (pos MAX_P+1, expediciones)
        for (var po = 1; po <= MAX_P; po++) {
                var ptsO = [];
                for (var a = 0; a <= 96; a++) {
                        var angO = (a / 96) * Math.PI * 2;
                        ptsO.push(new THREE.Vector3(Math.cos(angO) * radioOrb(po), 0, Math.sin(angO) * radioOrb(po)));
                }
                escena.add(new THREE.Line(
                        new THREE.BufferGeometry().setFromPoints(ptsO),
                        new THREE.LineBasicMaterial({ color: 0x1e3a5f, transparent: true, opacity: 0.5 })
                ));
        }
        var spriteProfundo = null;
        (function anilloProfundo() {
                var r = radioOrb(MAX_P) + 6, ptsD = [];
                for (var i = 0; i <= 128; i++) {
                        var ang2 = (i / 128) * Math.PI * 2;
                        ptsD.push(new THREE.Vector3(Math.cos(ang2) * r, 0, Math.sin(ang2) * r));
                }
                var lin = new THREE.Line(
                        new THREE.BufferGeometry().setFromPoints(ptsD),
                        new THREE.LineDashedMaterial({ color: 0x5b6b8c, dashSize: 1.4, gapSize: 1.0, transparent: true, opacity: 0.75 })
                );
                lin.computeLineDistances();
                escena.add(lin);
                var sp = etiqueta(' ESPACIO PROFUNDO · EXPEDICIONES (' + (MAX_P + 1) + ')', '#b06cff', 2.2);
                /* v2.4.34 fix: en (0, 3.2, +r) proyectaba FUERA de la vista de
                   escritorio (y≈1155/900) — nunca se pudo clicar en PC. Al lado
                   visible del anillo queda centrada arriba y clicable. */
                sp.position.set(0, 5, -(r * 0.92));
                sp.userData = { tipo: 'profundo' };
                escena.add(sp);
                objetivoSprites.push(sp);
                spriteProfundo = sp;
        })();

        var selRing = new THREE.Mesh(
                new THREE.TorusGeometry(1.4, 0.05, 8, 44),
                new THREE.MeshBasicMaterial({ color: 0x00e0ff })
        );
        selRing.rotation.x = Math.PI / 2;
        selRing.visible = false;
        escena.add(selRing);
        var selLabel = etiqueta('', '#00e0ff', 1.6);
        selLabel.visible = false;
        escena.add(selLabel);

        /* ---------- construcción del sistema (datos reales) ---------- */
        function limpiar() {
                if (!grupoSistema) return;
                grupoSistema.traverse(function (o) {
                        if (o.geometry) o.geometry.dispose();
                        if (o.material) {
                                // solo se descartan texturas procedurales (canvas); las reales
                                // quedan en texCache para reutilizarlas entre sistemas
                                if (o.material.map && o.material.map.isCanvasTexture) o.material.map.dispose();
                                o.material.dispose();
                        }
                });
                escena.remove(grupoSistema);
                grupoSistema = null;
        }

        function colorTrio(hex) {
                var h = hex.replace('#', '');
                return [hex, '#' + h.slice(0, 4) + Math.round(parseInt(h.slice(4, 6), 16) * 0.25).toString(16)];
        }

        function construir() {
                limpiar();
                grupoSistema = new THREE.Group();
                objetivoSprites = [];
                /* v2.4.34 fix: re-añadir el sprite de ESPACIO PROFUNDO tras el reset,
                   su clic es el único acceso a expediciones desde el rediseño */
                if (spriteProfundo) objetivoSprites.push(spriteProfundo);
                rayTargets = [];
                var rng = mulberry32(estado.g * 3571 + estado.s * 101);
                for (var k = 0; k < estado.filas.length; k++) {
                        var f = estado.filas[k];
                        if (f.t === 'd') continue; // espacio profundo ya dibujado
                        var ang = rng() * Math.PI * 2;
                        var rOrb = radioOrb(f.pos);
                        var grupoOrb = new THREE.Group();
                        grupoOrb.userData = { fila: f, ang0: ang, rOrb: rOrb, vel: 0.05 / (0.7 + f.pos * 0.08) };
                        grupoOrb.position.set(Math.cos(ang) * rOrb, 0, Math.sin(ang) * rOrb);
                        grupoSistema.add(grupoOrb);
                        f._grupo = grupoOrb;

                        if (f.t === 'p') {
                                var col = colorDe(f);
                                var diaF = 8000 + ((estado.g * 7919 + estado.s * 104729 + f.pos * 137) % 11000);
                                var radio = 0.45 + (diaF / 16800) * 0.75;
                                var malla = new THREE.Mesh(
                                        new THREE.SphereGeometry(radio, 20, 16),
                                        new THREE.MeshStandardMaterial({ map: texPlaneta(colorTrio(col)[0], '#22314a', estado.s * 61 + f.pos), roughness: 0.85, metalness: 0.05 })
                                );
                                malla.userData = { tipo: 'planeta', pos: f.pos };
                                grupoOrb.add(malla);
                                rayTargets.push(malla);
                                f._malla = malla; f._radio = radio;
                                // textura REAL del juego (imagen grande de styles/theme/gow/planeten)
                                // + relieve (bump) para que no se vea pintada por código
                                if (f.img) texturaReal(DPATH + 'planeten/' + f.img + '.webp', malla, true);

                                /* v7.16 (petición del propietario): sobre cada planeta COLONIZADO
                                   se ve SIEMPRE el nombre del jugador, así el usuario nunca se
                                   pierde. Color = estado del jugador (propio azul, noob verde,
                                   fuerte rosa...). El tamaño en pantalla es constante: animar()
                                   reescala la etiqueta con la distancia de la cámara (_etqNombre). */
                                if (f.uname) {
                                        var etqN = etiqueta(' ' + f.uname + ' ', colorDe(f), 1);
                                        etqN.position.y = radio + 1.05;
                                        etqN.userData.esNombre = true;
                                        grupoOrb.add(etqN);
                                        f._etqNombre = etqN;
                                }

                                if (f.own) {
                                        var anilloPropio = new THREE.Mesh(
                                                new THREE.TorusGeometry(radio + 0.3, 0.045, 8, 40),
                                                new THREE.MeshBasicMaterial({ color: 0x4a9eff })
                                        );
                                        anilloPropio.rotation.x = Math.PI / 2;
                                        grupoOrb.add(anilloPropio);
                                }
                                if (f.inc === 'a') { // ataque entrante: anillo rojo pulsante + 
                                        grupoOrb.add(anilloAlerta(radio, 0xff4488));
                                        var etqA = etiqueta('', '#ff4488', 0.9);
                                        etqA.position.y = radio + 1.4;
                                        grupoOrb.add(etqA);
                                        f._pulso = grupoOrb.children[grupoOrb.children.length - 2];
                                }
                                if (f.moon) {
                                        var luna = new THREE.Mesh(
                                                new THREE.SphereGeometry(radio * 0.24, 12, 10),
                                                new THREE.MeshStandardMaterial({ color: 0xb8bcc4, roughness: 0.95 })
                                        );
                                        luna.userData = { tipo: 'luna', pos: f.pos };
                                        luna.userData.radioL = radio * 2.1;
                                        grupoOrb.add(luna);
                                        rayTargets.push(luna);
                                        f._lunaMalla = luna;
                                        texturaReal(DPATH + 'planeten/mond.webp', luna, true);
                                }
                                if (f.deb) { // v7.60: campo de escombros VISIBLE y CLICABLE
                                        grupoOrb.add(campoEscombros(rng, radio, f.pos));
                                }
                                if (f.ast) { // v7.60: asteroide del sistema AsteroidHelper, VISIBLE y CLICABLE
                                        grupoOrb.add(mallaAsteroide(radio, rng, f.pos));
                                        grupoOrb.add(etqMarcador('Asteroides', '#d9a05b', f.pos, radio + 1.9, 1.3, 0.72));
                                }
                                // v2.4.17 — EVENTO 1: ASTEROIDE GIGANTE (halo AZUL pulsante)
                                if (f.giant) {
                                        grupoOrb.add(anilloAlerta(radio + 0.75, 0x00aaff));
                                        f._pulsoGigante = grupoOrb.children[grupoOrb.children.length - 1];
                                        var gAst = mallaAsteroide(radio * 1.5, rng, undefined);
                                        gAst.scale.multiplyScalar(1.35);
                                        gAst.userData = { tipo: 'asteroide', pos: f.pos };
                                        rayTargets.push(gAst);
                                        grupoOrb.add(gAst);
                                        grupoOrb.add(etqMarcador('Asteroide GIGANTE', '#00aaff', f.pos, radio + 1.9, 1.85, 0.72));
                                        var etqG = etiqueta('', '#00aaff', 1.0);
                                        etqG.position.y = radio + 1.8;
                                        grupoOrb.add(etqG);
                                }
                                // v2.4.17 — EVENTO 2: ASTEROIDE PVE (ROJO vivo / AMARILLO regen / VERDE derrotado)
                                if (f.pve) {
                                        var colPve = f.pve.st === 'alive' ? 0xff4d4d : (f.pve.st === 'regen' ? 0xffc107 : 0x4caf50);
                                        grupoOrb.add(anilloAlerta(radio + 1.1, colPve));
                                        f._pulsoPve = grupoOrb.children[grupoOrb.children.length - 1];
                                        var pAst = mallaAsteroide(radio, rng, undefined);
                                        pAst.userData = { tipo: 'asteroide', pos: f.pos };
                                        rayTargets.push(pAst);
                                        grupoOrb.add(pAst);
                                        var txtPve = f.pve.st === 'alive' ? '' : (f.pve.st === 'regen' ? '' : 'OK');
                                        grupoOrb.add(etqMarcador('Asteroide PVE', f.pve.st === 'alive' ? '#ff4d4d' : (f.pve.st === 'regen' ? '#ffc107' : '#4caf50'), f.pos, radio + 1.9, 2.5, 0.72));
                                        var etqP = etiqueta(txtPve, f.pve.st === 'alive' ? '#ff4d4d' : (f.pve.st === 'regen' ? '#ffc107' : '#4caf50'), 1.0);
                                        etqP.position.y = radio + 2.3;
                                        grupoOrb.add(etqP);
                                }
                        } else if (f.t === 'r') { // ruinas
                                var ruina = new THREE.Mesh(
                                        new THREE.SphereGeometry(0.42, 12, 10),
                                        new THREE.MeshStandardMaterial({ color: 0x6b7280, roughness: 1 })
                                );
                                ruina.scale.set(1.15, 0.5, 0.9);
                                ruina.userData = { tipo: 'ruinas', pos: f.pos };
                                grupoOrb.add(ruina);
                                rayTargets.push(ruina);
                                var cala = etiqueta('', '#94a3b8', 0.8);
                                cala.position.y = 1.0;
                                grupoOrb.add(cala);
                                if (f.ast) { // v7.60: asteroide en ruinas, VISIBLE y CLICABLE
                                        grupoOrb.add(mallaAsteroide(0.42, rng, f.pos));
                                        grupoOrb.add(etqMarcador('Asteroides', '#d9a05b', f.pos, 2.3, 1.1, 0.66));
                                }
                        } else if (f.t === 'e' && f.ast) { // posición libre con asteroide
                                var ast2 = mallaAsteroide(0.34, rng, f.pos);
                                ast2.position.set(0.55, 0, 0);
                                ast2.userData = { tipo: 'asteroide', pos: f.pos };
                                grupoOrb.add(ast2);
                                grupoOrb.add(etqMarcador('Asteroides', '#d9a05b', f.pos, 0.55, 1.2, 0.66));
                        } else if (f.t === 'e' && (f.giant || f.pve)) { // v7.60: GIGANTE / PVE en posición libre (antes no se dibujaban)
                                var radioE = 0.45;
                                if (f.img) { // planeta potencial detrás (espiable / colonizable tras el evento)
                                        var mallaV = new THREE.Mesh(
                                                new THREE.SphereGeometry(radioE * 0.72, 18, 14),
                                                new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.05 })
                                        );
                                        mallaV.userData = { tipo: 'planeta', pos: f.pos };
                                        grupoOrb.add(mallaV);
                                        rayTargets.push(mallaV);
                                        f._malla = mallaV; f._radio = radioE * 0.72;
                                        texturaReal(DPATH + 'planeten/' + f.img + '.webp', mallaV, true);
                                }
                                if (f.giant) {
                                        var gAst2 = mallaAsteroide(radioE * 1.9, rng, undefined);
                                        gAst2.scale.multiplyScalar(1.35);
                                        gAst2.position.set(radioE + 1.5, 0.3, 0);
                                        gAst2.userData = { tipo: 'asteroide', pos: f.pos };
                                        rayTargets.push(gAst2);
                                        grupoOrb.add(gAst2);
                                        var pulG2 = anilloAlerta(radioE + 1.15, 0x00aaff);
                                        f._pulsoGigante = pulG2;
                                        grupoOrb.add(pulG2);
                                        grupoOrb.add(etqMarcador('Asteroide GIGANTE', '#00aaff', f.pos, 0, radioE + 1.9, 0.72));
                                }
                                if (f.pve) {
                                        var colPve2 = f.pve.st === 'alive' ? 0xff4d4d : (f.pve.st === 'regen' ? 0xffc107 : 0x4caf50);
                                        var pAst2 = mallaAsteroide(radioE, rng, undefined);
                                        pAst2.position.set(radioE + 1.5, 0.3, 0);
                                        pAst2.userData = { tipo: 'asteroide', pos: f.pos };
                                        rayTargets.push(pAst2);
                                        grupoOrb.add(pAst2);
                                        var pulP2 = anilloAlerta(radioE + 1.15, colPve2);
                                        f._pulsoPve = pulP2;
                                        grupoOrb.add(pulP2);
                                        grupoOrb.add(etqMarcador('Asteroide PVE', colPve2 === 0xff4d4d ? '#ff4d4d' : (colPve2 === 0xffc107 ? '#ffc107' : '#4caf50'), f.pos, 0, radioE + 2.2, 0.72));
                                }
                        } else if (f.t === 'e' && f.img) { // v2.4.16: planeta potencial (sin colonizar)
                                var diaV = f.dia || 8000;
                                var radioV = 0.45 + (Math.min(diaV, 16800) / 16800) * 0.75;
                                var mallaV = new THREE.Mesh(
                                        new THREE.SphereGeometry(radioV, 18, 14),
                                        new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0.05 })
                                );
                                mallaV.userData = { tipo: 'planeta', pos: f.pos };
                                grupoOrb.add(mallaV);
                                rayTargets.push(mallaV);
                                f._malla = mallaV; f._radio = radioV;
                                texturaReal(DPATH + 'planeten/' + f.img + '.webp', mallaV, true);
                                var etqV = etiqueta('', '#4aff88', 0.7);
                                etqV.position.y = radioV + 1.2;
                                grupoOrb.add(etqV);
                        }
                }
                escena.add(grupoSistema);
                estado.construido = estado.g + ':' + estado.s;
                $('ag3d_in_g').value = estado.g;
                $('ag3d_in_s').value = estado.s;
                try {
                        window.history.replaceState(null, '', 'game.php?page=galaxy&galaxy=' + estado.g + '&system=' + estado.s);
                } catch (e) { /* sin history API */ }
        }

        function anilloAlerta(radio, color) {
                var pul = new THREE.Mesh(
                        new THREE.TorusGeometry(radio + 0.55, 0.06, 8, 40),
                        new THREE.MeshBasicMaterial({ color: color })
                );
                pul.rotation.x = Math.PI / 2;
                return pul;
        }

        /* v7.60 — CAMPO DE ESCOMBROS VISIBLE: anillo de rocas reales + polvo
           + halo naranja + etiqueta "Escombros". Todo el conjunto es CLICABLE
           (toro invisible que cubre el anillo): al pulsarlo se abre el OBJETIVO
           con su mision (Reciclar, mision 8). Antes era un polvo casi invisible
           que solo se identificaba entrando al planeta. */
        var geoEscom = null, texEscom = null;
        function campoEscombros(rng, radio, pos) {
                if (!geoEscom) geoEscom = new THREE.DodecahedronGeometry(1, 0);
                if (!texEscom) texEscom = texPlaneta('#c98a4b', '#7a5230', 4242);
                var matEscom = new THREE.MeshStandardMaterial({ map: texEscom, roughness: 1 });
                var grupo = new THREE.Group();
                // rocas del cinturon (16, repartidas en el anillo inclinado)
                var incl = (rng() - 0.5) * 0.5;
                for (var d = 0; d < 16; d++) {
                        var th = (d / 16) * Math.PI * 2 + rng() * 0.3;
                        var rr = radio + 0.85 + rng() * 0.7;
                        var roca = new THREE.Mesh(geoEscom, matEscom);
                        roca.scale.set(0.09 + rng() * 0.09, 0.06 + rng() * 0.06, 0.07 + rng() * 0.07);
                        roca.position.set(Math.cos(th) * rr, Math.sin(th) * rr * Math.sin(incl) * 0.4 + (rng() - 0.5) * 0.22, Math.sin(th) * rr * Math.cos(incl));
                        roca.rotation.set(rng() * Math.PI, rng() * Math.PI, rng() * Math.PI);
                        grupo.add(roca);
                }
                // polvo fino del anillo
                var polvo = [];
                for (var p2 = 0; p2 < 60; p2++) {
                        var th2 = (p2 / 60) * Math.PI * 2;
                        var r2 = radio + 0.8 + rng() * 0.8;
                        polvo.push(new THREE.Vector3(Math.cos(th2) * r2, (rng() - 0.5) * 0.2, Math.sin(th2) * r2));
                }
                grupo.add(new THREE.Points(
                        new THREE.BufferGeometry().setFromPoints(polvo),
                        new THREE.PointsMaterial({ color: 0xffaa33, size: 0.09, transparent: true, opacity: 0.9 })
                ));
                // halo naranja + imagen real debris.jpg del juego (mas grande)
                var chispa = glow('#ffaa33', radio * 3.4);
                grupo.add(chispa);
                var sprDeb = new THREE.Sprite(new THREE.SpriteMaterial({
                        color: 0xffffff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
                }));
                sprDeb.scale.set(radio * 3.0, radio * 3.0, 1);
                grupo.add(sprDeb);
                texturaReal(DPATH + 'planeten/debris.webp', sprDeb);
                // objetivo CLICABLE: toro invisible que cubre todo el anillo
                var hit = new THREE.Mesh(
                        new THREE.TorusGeometry(radio + 1.15, 0.62, 6, 40),
                        new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })
                );
                hit.rotation.x = Math.PI / 2;
                hit.userData = { tipo: 'escombros', pos: pos };
                grupo.add(hit);
                rayTargets.push(hit);
                // etiqueta permanente para identificarlo de un vistazo
                var etq = etiqueta(' Escombros ', '#ffaa33', 0.78);
                etq.position.set(0, -(radio + 1.5), 0);
                etq.userData = { tipo: 'escombros', pos: pos };
                grupo.add(etq);
                rayTargets.push(etq);
                return grupo;
        }
        function mallaAsteroide(radioRef, rng, pos) {
                var ast = new THREE.Mesh(
                        new THREE.DodecahedronGeometry(Math.max(radioRef * 0.45, 0.42), 0),
                        new THREE.MeshStandardMaterial({
                                map: texPlaneta('#b08050', '#6b4f2e', Math.floor(rng() * 9999)),
                                roughness: 1
                        })
                );
                ast.scale.set(1, 0.7, 0.85);
                ast.position.set(radioRef + 1.9, 0.3, 0);
                // imagen real del asteroide del juego (fallback: procedural de arriba)
                texturaReal(DPATH + 'planeten/small/s_asteroid.webp', ast, true);
                // v7.60: CLICABLE — abre el OBJETIVO con sus misiones (Reciclar asteroide, mision 32)
                if (pos !== undefined) {
                        ast.userData = { tipo: 'asteroide', pos: pos };
                        rayTargets.push(ast);
                }
                return ast;
        }
        /* v7.60 — etiqueta CLICABLE de los marcadores (asteroides / gigante / PVE)
           junto al objeto, para identificarlos a simple vista sin abrir el planeta */
        function etqMarcador(texto, color, pos, x, y, escala) {
                var etq = etiqueta(' ' + texto + ' ', color, escala || 0.72);
                etq.position.set(x, y, 0);
                etq.userData = { tipo: 'asteroide', pos: pos };
                rayTargets.push(etq);
                return etq;
        }

        /* ---------- animación ---------- */
        var reloj = new THREE.Clock();
        var vecEtq = new THREE.Vector3(); // v7.16: temporal para etiquetas de nombre
        var primeraCarga = true;
        function animar() {
                requestAnimationFrame(animar);
                var dt = Math.min(reloj.getDelta(), 0.1);
                var t = reloj.elapsedTime;

                if (grupoSistema) {
                        for (var k = 0; k < estado.filas.length; k++) {
                                var f = estado.filas[k];
                                if (!f._grupo) continue;
                                var gu = f._grupo.userData;
                                gu.ang0 += gu.vel * dt;
                                f._grupo.position.set(Math.cos(gu.ang0) * gu.rOrb, 0, Math.sin(gu.ang0) * gu.rOrb);
                                if (f._malla) { f._malla.rotation.y += 0.3 * dt; }
                                if (f._lunaMalla) {
                                        var al = t * 0.9 + f.pos;
                                        f._lunaMalla.position.set(Math.cos(al) * f._lunaMalla.userData.radioL, f._radio * 0.55, Math.sin(al) * f._lunaMalla.userData.radioL);
                                }
                                if (f._pulso) { var s = 1 + 0.14 * Math.sin(t * 5); f._pulso.scale.set(s, s, 1); }
                                if (f._pulsoGigante) { var sg = 1 + 0.10 * Math.sin(t * 2.6); f._pulsoGigante.scale.set(sg, sg, 1); }
                                if (f._pulsoPve) { var sp = 1 + 0.12 * Math.sin(t * 3.4); f._pulsoPve.scale.set(sp, sp, 1); }
                        }
                }
                var pc = 0.78 + 0.18 * Math.sin(t * 2.1);
                corona.material.opacity = pc;

                /* v7.16 — nombres de jugador a tamaño de pantalla constante: en móvil
                   la cámara se aleja mucho para ver el disco entero y con tamaño fijo
                   en unidades 3D los nombres quedaban microscópicos. Se reescalan por
                   distancia -> misma altura en pantalla (~2.5% del visor) en PC y móvil. */
                for (var kn = 0; kn < estado.filas.length; kn++) {
                        var fn = estado.filas[kn];
                        if (fn._etqNombre && fn._etqNombre.visible) {
                                fn._etqNombre.getWorldPosition(vecEtq);
                                var dn = camara.position.distanceTo(vecEtq);
                                var sn = 0.026 * dn;
                                fn._etqNombre.scale.set(sn * 4.8, sn, 1);
                        }
                }

                if (estado.sel && estado.sel._grupo && reloj.elapsedTime < (estado.seguir || 0)) {
                        var pSel = new THREE.Vector3();
                        estado.sel._grupo.getWorldPosition(pSel);
                        pSel.y = 0.4;
                        if (esMovil()) { // v2.4.19: leve, el recorte de vista hace el grueso
                                var dirM = camara.position.clone().sub(pSel); dirM.y = 0;
                                if (dirM.lengthSq() > 0.001) pSel.add(dirM.normalize().multiplyScalar(R_SISTEMA * 0.06));
                        }
                        controles.target.lerp(pSel, 1 - Math.exp(-3.2 * dt));
                }
                if (estado.focus) {
                        var kk = 1 - Math.exp(-3.5 * dt);
                        controles.target.lerp(estado.focus.pos, kk);
                        var dir = camara.position.clone().sub(controles.target);
                        var dist = dir.length();
                        var nueva = dist + (estado.focus.dist - dist) * kk;
                        camara.position.copy(controles.target).add(dir.normalize().multiplyScalar(nueva));
                        if (Math.abs(dist - estado.focus.dist) < 0.15) estado.focus = null;
                }
                controles.update();
                renderer.render(escena, camara);

                if (primeraCarga) {
                        primeraCarga = false;
                        setTimeout(function () {
                                var c = $('ag3d_carga');
                                if (c) { c.style.opacity = '0'; setTimeout(function () { if (c.parentNode) c.remove(); }, 550); }
                        }, 350);
                }
        }

        /* ---------- selección ---------- */
        function seleccionar(pos, sinCamara, destacar) {
                var f = null;
                for (var i = 0; i < estado.filas.length; i++) if (estado.filas[i].pos === pos) f = estado.filas[i];
                if (!f) return;
                if (estado.sel && estado.sel._etqNombre) estado.sel._etqNombre.visible = true; // v7.16
                estado.sel = f;
                if (f._grupo) {
                        if (selRing.parent) selRing.parent.remove(selRing);
                        f._grupo.add(selRing);
                        var rr = (f._radio || 0.45) + 0.35;
                        selRing.scale.setScalar(rr / 1.4);
                        selRing.visible = true;
                        if (selLabel.parent) selLabel.parent.remove(selLabel);
                        f._grupo.add(selLabel);
                        var txt = f.t === 'd' ? ' ESPACIO PROFUNDO' : f.t === 'r' ? ' Ruinas' : f.t === 'e' ? ' Posición libre' : (f.name + ' · ' + f.uname);
                        redibujarEtiqueta(selLabel, txt, f.t === 'd' ? '#b06cff' : colorDe(f));
                        selLabel.position.set(0, (f._radio || 0.5) + 1.7, 0);
                        selLabel.visible = true;
                        if (f._etqNombre) f._etqNombre.visible = false; // v7.16: no duplicar el nombre sobre el planeta marcado
                        if (!sinCamara) { // v2.4.18: se puede seleccionar sin mover la cámara
                                var pF = f._grupo.position.clone().setY(0.4);
                                if (esMovil()) { // v2.4.19: leve, el recorte de vista hace el grueso
                                        var dirF = camara.position.clone().sub(pF); dirF.y = 0;
                                        if (dirF.lengthSq() > 0.001) pF.add(dirF.normalize().multiplyScalar(R_SISTEMA * 0.06));
                                }
                                estado.focus = { pos: pF, dist: distFoco() };
                                estado.seguir = reloj.elapsedTime + 2.8;
                        }
                }
                pintarDetalle();
                /* v2.4.34 (petición del propietario): el panel OBJETIVO se abre en
                   cuanto se marca un planeta, en PC y en móvil */
                appEl.classList.add('det-open');
                /* v7.60: si el clic vino del ASTEROIDE o de los ESCOMBROS, la mision
                   que le corresponde (Reciclar asteroide / Reciclar) sale DESTACADA
                   dentro del panel, sin buscarla */
                destacarMision(destacar);
                if (esMovil()) vistaRecorte();
        }

        /* v7.60 — subraya la mision del marcador pulsado dentro del OBJETIVO */
        function destacarMision(tipo) {
                var caja = $('ag3d_detbody');
                if (!caja) return;
                var previos = caja.querySelectorAll('.btn-accion.destacar');
                for (var i = 0; i < previos.length; i++) previos[i].classList.remove('destacar');
                if (!tipo || !estado.sel) return;
                var btn = null;
                if (tipo === 'ast') btn = caja.querySelector('[data-doitast]');
                else if (tipo === 'deb') btn = caja.querySelector('[data-doit="8"]');
                if (btn) btn.classList.add('destacar');
        }

        /* v2.4.34 (petición del propietario): clic en el vacío desmarca el
           planeta y cierra el panel OBJETIVO */
        function deseleccionar() {
                if (estado.sel && estado.sel._etqNombre) estado.sel._etqNombre.visible = true; // v7.16
                estado.sel = null;
                if (selRing.parent) selRing.parent.remove(selRing);
                if (selLabel.parent) selLabel.parent.remove(selLabel);
                selRing.visible = false;
                selLabel.visible = false;
                appEl.classList.remove('det-open');
                if (esMovil()) vistaRecorte(); // v7.16: recupera el encuadre al cerrar la tarjeta
                pintarDetalle();
                destacarMision(null); // v7.60: limpia el subrayado al deseleccionar
        }

        /* ---------- picking ---------- */
        var ray = new THREE.Raycaster(), mouseV = new THREE.Vector2(), downXY = null;
        /* v2.4.34 fix: los SPRITES (etiqueta de ESPACIO PROFUNDO) solo hacen hit
           si el raycaster conoce la cámara (Sprite.raycast en three r128).
           Con la tabla eliminada, el visor 3D es el único acceso a expediciones. */
        renderer.domElement.addEventListener('pointerdown', function (e) { downXY = { x: e.clientX, y: e.clientY }; });
        renderer.domElement.addEventListener('pointerup', function (e) {
                if (!downXY) return;
                var dx = e.clientX - downXY.x, dy = e.clientY - downXY.y;
                downXY = null;
                if (dx * dx + dy * dy > 36) return; // fue arrastre de cámara
                var rect = renderer.domElement.getBoundingClientRect();
                mouseV.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
                mouseV.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
                ray.setFromCamera(mouseV, camara);
                ray.camera = camara; // v2.4.34 fix: requerido para intersectar sprites
                var hits = ray.intersectObjects(rayTargets.concat(objetivoSprites), false);
                if (hits.length) {
                        var u = hits[0].object.userData;
                        if (u.tipo === 'profundo') seleccionar(MAX_P + 1);
                        else if (u.tipo === 'asteroide') seleccionar(u.pos, false, 'ast'); // v7.60: clic en el asteroide
                        else if (u.tipo === 'escombros') seleccionar(u.pos, false, 'deb'); // v7.60: clic en los escombros
                        else if (u.pos) seleccionar(u.pos);
                } else if (estado.sel) {
                        deseleccionar();
                }
        });

        /* v2.4.34: la tabla de posiciones del panel izquierdo se eliminó por
           petición del propietario — el visor 3D y el panel OBJETIVO la sustituyen */

        function pveBloquea(f) { return !!(f.pve && f.pve.st === 'alive'); } // v2.4.17: NPC vivo = reciclaje bloqueado

        /* v2.4.17 — bloque de detalle del ASTEROIDE PVE según su estado */
        function pveDetalle(f) {
                var p = f.pve;
                var h = '';
                if (p.st === 'alive') {
                        h += '<div class="kv"><span style="color:#ff4d4d"> Asteroide PVE</span><b style="color:#ff4d4d">Flota NPC VIVA</b></div>' +
                                '<p class="ag3d_nota">Hay que ATACAR primero para abrir el asteroide. El reciclaje está bloqueado.</p>';
                } else if (p.st === 'regen') {
                        h += '<div class="kv"><span style="color:#ffc107"> Asteroide PVE</span><b style="color:#ffc107">NPC regenerándose</b></div>' +
                                '<p class="ag3d_nota">La flota defensora vuelve el ' + fecha(p.regen) + '. Reciclaje bloqueado hasta derrotarla.</p>';
                } else {
                        h += '<div class="kv"><span style="color:#4caf50">✔ Asteroide PVE</span><b style="color:#4caf50">NPC derrotado · RECICLABLE</b></div>' +
                                '<p class="ag3d_nota">Primer reciclador: bonus + contenedor garantizado.</p>';
                }
                return h;
        }

        /* v2.4.17 — botones de acción del PVE (atacar si vive, reciclar si está derrotado) */
        function pveBotones(f) {
                var p = f.pve;
                if (p.st === 'alive') {
                        return '<button class="btn-accion acc-ataca" data-url="' + urlFleet(f.pos, 1) + '"> Atacar NPC</button>';
                }
                if (p.st === 'regen') {
                        return '';
                }
                return '<button class="btn-accion acc-recic" data-doitghost="' + p.ghost + '"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> Reciclar PVE</button>';
        }

        /* ================= PANEL DETALLE (acciones reales del juego) ================= */
        function urlFleet(pos, mission, type) {
                return 'game.php?page=fleetTable&galaxy=' + estado.g + '&system=' + estado.s + '&planet=' + pos + '&planettype=' + (type || 1) + '&target_mission=' + mission;
        }
        function pintarDetalle() {
                var f = estado.sel;
                var caja = $('ag3d_detbody');
                if (!f) {
                        caja.innerHTML = '<div class="ag3d_pt-titulo">OBJETIVO</div><p class="ag3d_nota">Haz clic en un planeta de la galaxia 3D o en una fila del panel de posiciones.</p>';
                        return;
                }
                var coords = '[' + estado.g + ':' + estado.s + ':' + f.pos + ']';
                // imagen REAL del juego en el detalle (planeta o asteroide)
                var detImg = '';
                if (f.t === 'p' && f.img) detImg = '<img class="det-img" src="' + DPATH + 'planeten/small/s_' + f.img + '.jpg" alt="" onerror="this.remove()">';
                else if (f.t === 'e' && f.img) detImg = '<img class="det-img" src="' + DPATH + 'planeten/small/s_' + f.img + '.jpg" alt="" onerror="this.remove()">'; // v2.4.16
                else if ((f.t === 'r' || f.t === 'e') && f.ast) detImg = '<img class="det-img" src="' + DPATH + 'planeten/small/s_asteroid.webp" alt="" onerror="this.remove()">';
                var html = '<div class="ag3d_pt-titulo">OBJETIVO <span class="mono">' + coords + '</span>' + detImg + '</div>';
                if (f.t === 'd') {
                        html += '<div class="kv"><span>Zona</span><b style="color:#b06cff">Espacio Profundo</b></div>' +
                                '<div class="kv"><span>Tipo</span><b>Expediciones (misión 15)</b></div>' +
                                '<div class="acciones"><button class="btn-accion acc-exped" data-url="' + urlFleet(f.pos, 15) + '"> Expedir</button></div>';
                } else if (f.t === 'r') {
                        html += '<div class="kv"><span>Estado</span><b style="color:#6b7280">Ruinas</b></div>' +
                                '<div class="kv"><span>Descripción</span><b>Planeta destruido</b></div>' +
                                (f.ast ? '<div class="acciones"><button class="btn-accion acc-recic" data-doitast="1"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> Reciclar asteroide</button></div>' : '');
                } else if (f.t === 'e') {
                        html += '<div class="kv"><span>Estado</span><b style="color:#475569">Posición libre</b></div>' +
                                '<div class="kv"><span>Colonizable</span><b style="color:#4aff88">' + (f.ast && !f.giant ? 'No · solo reciclable' : 'Sí · pos ' + f.pos) + '</b></div>' +
                                (f.ast ? '<div class="kv"><span style="color:#b08050"> Campo de asteroides</span><b>Reciclable</b></div>' : '') +
                                // v2.4.17 — ASTEROIDE GIGANTE (Evento 1, cada 16 días)
                                (f.giant ? '<div class="kv"><span style="color:#00aaff"> Asteroide GIGANTE</span><b style="color:#00aaff">BONUS · se va ' + fecha(f.giant.expires) + '</b></div>' +
                                        '<div class="kv"><span> Metal / Cristal</span><b>' + fmt(f.giant.metal) + ' / ' + fmt(f.giant.crystal) + '</b></div>' +
                                        '<div class="kv"><span> Deuterio</span><b>' + fmt(f.giant.deuterium) + '</b></div>' : '') +
                                '<div class="acciones">' +
                                ((f.ast || f.giant) && !pveBloquea(f) ? '<button class="btn-accion acc-recic" data-doitast="1"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> Reciclar asteroide</button>' : '') +
                                (!f.ast || f.giant ? '<button class="btn-accion acc-colon" data-url="' + urlFleet(f.pos, 7) + '"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2 0-2.8-.8-.7-2.2-.7-3 .8z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.9 7.4-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3.3 2-4.5c1.7-1.4 3 0 3 0"/><path d="M12 15v5s3.3-.6 4.5-2c1.4-1.7 0-3 0-3"/></svg> Colonizar</button>' : '') +
                                // v2.4.15/17 — ESPIAR posición sin colonizar (reporte: campos, diámetro, temperatura)
                                '<button class="btn-accion acc-espia" data-spyempty="1"> Espiar posición</button>' +
                                '</div>' +
                                (f.pve ? pveDetalle(f) : '');
                } else {
                        var col = colorDe(f);
                        var ms = f.ms || [];
                        function puede(m) { return ms.indexOf(m) !== -1; }
                        html += '<div class="kv"><span>Planeta</span><b>' + esc(f.name) + '</b></div>' +
                                '<div class="kv"><span>Jugador</span><span class="est" style="color:' + col + '">' + esc(f.uname) +
                                (f.ally ? ' <span class="tag-ally">[' + esc(f.ally.tag) + ']</span>' : '') + (f.own ? ' <span class="tu-chip">TÚ</span>' : '') + '</span></div>' +
                                '<div class="kv"><span>Estado</span><b class="est" style="color:' + col + '">' + esc(nombreEstado(f)) + '</b></div>' +
                                '<div class="kv"><span>Puntos</span><b style="color:#fbbf24">' + fmt(f.pts) + ' · #' + (f.rank || '-') + '</b></div>' +
                                (f.act ? '<div class="kv"><span>Actividad</span><b> ' + esc(f.act) + '</b></div>' : '') +
                                (f.clima ? '<div class="kv"><span>Clima</span><b style="color:#00e0ff">' + climaEmoji(f.clima.c) + ' ' + esc(f.clima.n) + '</b></div>' : '') +
                                (f.deb ? '<div class="kv"><span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> Escombros</span><b style="color:#ffaa33">' + fmtCorto(f.deb.m) + ' M · ' + fmtCorto(f.deb.c) + ' C</b></div>' : '') +
                                (f.moon ? '<div class="kv"><span><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg> Luna</span><b><img class="thumb" src="' + DPATH + 'planeten/small/s_mond.webp" alt="" onerror="this.style.display=\'none\'"> ' + fmt(f.moon.dia) + ' km</b></div>' : '') +
                                (f.inc === 'a' ? '<div class="kv"><span style="color:#ff4488"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4l6.5 6.5"/><path d="M20 4l-6.5 6.5"/><path d="M9.5 12 4 17.5 5.5 19 11 13.5"/><path d="M14.5 12 20 17.5 18.5 19 13 13.5"/><path d="M4 20l1-1M20 20l-1-1"/></svg> ¡Ataque entrante!</span><b style="color:#ff4488">Defiende</b></div>' : '') +
                                (f.inc === 's' ? '<div class="kv"><span style="color:#ffaa33"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/></svg> Espionaje entrante</span><b style="color:#ffaa33">—</b></div>' : '') +
                                (f.inc === 't' ? '<div class="kv"><span style="color:#4a9eff"><svg class="mico" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/></svg> Transporte entrante</span><b style="color:#4a9eff">—</b></div>' : '');

                        /* v7.60 — AUDITORIA DE BOTONES: en los planetas PROPIOS faltaban
                           Transportar, Desplegar y todo el bloque de escombros/asteroide
                           (el Desplegar era inalcanzable y los escombros propios no se
                           podian reciclar desde la vista 3D). Ahora: propio y ajeno
                           comparten el bloque de escombros/asteroide al final. */
                        var btns = '';
                        if (f.own) {
                                btns = '<button class="btn-accion acc-gestion" data-url="game.php?page=overview"> Gestionar</button>' +
                                        '<button class="btn-accion acc-gestion" data-url="game.php?page=fleetTable"> Flotas</button>';
                                if (puede(3)) btns += '<button class="btn-accion acc-trans" data-url="' + urlFleet(f.pos, 3) + '"> Transportar</button>';
                                if (puede(4)) btns += '<button class="btn-accion acc-trans" data-url="' + urlFleet(f.pos, 4) + '">↔ Desplegar</button>';
                        } else {
                                if (puede(6)) btns += '<button class="btn-accion acc-espia" data-doit="6" data-pid="' + f.pid + '"> Espiar</button>';
                                if (f.moon && puede(6)) btns += '<button class="btn-accion acc-espia" data-doit="6" data-pid="' + f.moon.id + '"> Espiar luna</button>'; // v7.60: espiar la LUNA con su ID real (antes solo el planeta)
                                if (puede(1)) btns += '<button class="btn-accion acc-ataca" data-url="' + urlFleet(f.pos, 1) + '"> Atacar</button>';
                                if (puede(3)) btns += '<button class="btn-accion acc-trans" data-url="' + urlFleet(f.pos, 3) + '"> Transportar</button>';
                                if (puede(5)) btns += '<button class="btn-accion acc-trans" data-url="' + urlFleet(f.pos, 5) + '"> Retener</button>';
                                if (puede(4)) btns += '<button class="btn-accion acc-trans" data-url="' + urlFleet(f.pos, 4) + '">↔ Desplegar</button>';
                                if (f.moon && puede(9)) btns += '<button class="btn-accion acc-ataca" data-url="' + urlFleet(f.pos, 9, 3) + '"> Destruir luna</button>';
                                if (puede(10)) btns += '<button class="btn-accion acc-ataca" data-url="game.php?page=galaxy&amp;action=sendMissle&amp;galaxy=' + estado.g + '&amp;system=' + estado.s + '&amp;planet=' + f.pos + '&amp;type=1"> Misiles</button>';
                                if (f.phx) btns += '<button class="btn-accion acc-espia" data-popup="game.php?page=phalanx&amp;galaxy=' + estado.g + '&amp;system=' + estado.s + '&amp;planet=' + f.pos + '&amp;planettype=1"> Phalanx</button>';
                                if (f.actBtns && f.actBtns.msg) btns += '<button class="btn-accion acc-gestion" data-dlg="pm" data-uid="' + f.uid + '"> Mensaje</button>';
                                if (f.actBtns && f.actBtns.bud) btns += '<button class="btn-accion acc-gestion" data-dlg="buddy" data-uid="' + f.uid + '"> Amigo</button>';
                        }
                        // escombros y asteroides: igual en planeta propio que ajeno
                        if (f.deb && puede(8)) btns += '<button class="btn-accion acc-recic" data-doit="8" data-pid="' + f.pid + '"> Reciclar</button>';
                        if (f.ast && !pveBloquea(f)) btns += '<button class="btn-accion acc-recic" data-doitast="1"><svg class="mico" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.6-6.4"/><path d="M21 3v6h-6"/></svg> Reciclar asteroide</button>';
                        if (f.giant) btns += '<button class="btn-accion acc-recic" data-doitast="1"> Reciclar GIGANTE</button>';
                        if (f.pve) btns += pveBotones(f);
                        if (btns) html += '<div class="acciones">' + btns + '</div>';
                        if (!f.own && f.uid) {
                                html += '<p class="ag3d_nota"><a href="#" data-dlg="pc" data-uid="' + f.uid + '"> Ver ficha del jugador</a>' +
                                        ' · <a href="game.php?page=statistics&amp;who=1&amp;start=' + (f.rank || 1) + '"> Ver en estadísticas</a>' +
                                        (f.ally && f.ally.id ? ' · <a href="game.php?page=alliance&amp;mode=info&amp;id=' + f.ally.id + '"> Alianza</a>' : '') + '</p>';
                        }
                }
                caja.innerHTML = html;
                caja.querySelectorAll('[data-doit]').forEach(function (b) {
                        b.addEventListener('click', function () {
                                if (typeof window.doit === 'function') window.doit(parseInt(b.dataset.doit, 10), parseInt(b.dataset.pid, 10));
                                else toast('Falta scripts/game/galaxy.js', false);
                        });
                });
                caja.querySelectorAll('[data-doitast]').forEach(function (b) {
                        b.addEventListener('click', function () {
                                if (typeof window.doitAst === 'function') window.doitAst(estado.g, estado.s, estado.sel.pos);
                                else toast('Falta scripts/game/galaxy.js', false);
                        });
                });
                // v2.4.17 — espionaje de posición SIN COLONIZAR (misión 6 por coordenadas:
                // el reporte muestra campos, diámetro y temperatura del planeta potencial)
                caja.querySelectorAll('[data-spyempty]').forEach(function (b) {
                        b.addEventListener('click', function () {
                                if (typeof window.doitEmpty === 'function') window.doitEmpty(6, estado.g, estado.s, estado.sel.pos);
                                else toast('Falta scripts/game/galaxy.js actualizado', false);
                        });
                });
                // v2.4.17 — reciclaje del planeta fantasma PVE (misión 8 con su ID real)
                caja.querySelectorAll('[data-doitghost]').forEach(function (b) {
                        b.addEventListener('click', function () {
                                if (typeof window.doit === 'function') window.doit(8, parseInt(b.dataset.doitghost, 10));
                                else toast('Falta scripts/game/galaxy.js', false);
                        });
                });
                caja.querySelectorAll('[data-url]').forEach(function (b) {
                        b.addEventListener('click', function () { window.location.href = b.dataset.url; });
                });
                caja.querySelectorAll('[data-popup]').forEach(function (b) {
                        b.addEventListener('click', function (ev) {
                                ev.preventDefault();
                                if (typeof window.OpenPopup === 'function') window.OpenPopup(b.dataset.popup, '', 640, 510);
                                else window.open(b.dataset.popup, 'phalanx', 'width=640,height=510');
                        });
                });
                caja.querySelectorAll('[data-dlg]').forEach(function (b) {
                        b.addEventListener('click', function (ev) {
                                ev.preventDefault();
                                var uid = parseInt(b.dataset.uid, 10);
                                var k = b.dataset.dlg;
                                if (k === 'pm' && window.Dialog && Dialog.PM) Dialog.PM(uid);
                                else if (k === 'buddy' && window.Dialog && Dialog.Buddy) Dialog.Buddy(uid);
                                else if (k === 'pc' && window.Dialog && Dialog.Playercard) {
                                        // v2.4.31 — feedback si el módulo de ficha del
                                        // jugador está desactivado (antes: clic muerto).
                                        var ok = Dialog.Playercard(uid);
                                        if (ok === false) toast('La ficha del jugador no está disponible en este servidor', false);
                                }
                                else toast('Diálogo no disponible en este tema', false);
                        });
                });
        }

        /* ================= NAVEGACIÓN POR LA API (fetch JSON) ================= */
        function resetCamara() {
                encuadre(); // v2.4.18: encuadre adaptativo (móvil y PC)
                estado.focus = null;
        }
        function irA(g, s, selPos) {
                if (estado.cargando) return;
                g = Math.min(MAX_G, Math.max(1, parseInt(g, 10) || estado.g));
                s = Math.min(MAX_S, Math.max(1, parseInt(s, 10) || estado.s));
                if (g === estado.g && s === estado.s) {
                        if (selPos) seleccionar(selPos);
                        return;
                }
                // v2.4.17 — al hacer scroll por la MISMA galaxia se conserva el zoom
                // y el ángulo de cámara (antes se reescalaba en cada sistema)
                var mismaGalaxia = (g === estado.g);
                estado.cargando = true;
                toast(' Sistema <b>' + g + ':' + s + '</b>…');
                jQuery.getJSON('game.php?page=galaxy&mode=fetch&galaxy=' + g + '&system=' + s, function (d) {
                        estado.cargando = false;
                        if (!d || d.ok !== true) {
                                toast((d && d.err ? d.err : 'Error al consultar la galaxia') + ' — volviendo a [' + estado.g + ':' + estado.s + ']', false);
                                return;
                        }
                        estado.g = parseInt(d.galaxy, 10); estado.s = parseInt(d.system, 10);
                        estado.filas = d.rows || [];
                        if (d.score) estado.score = d.score;
                        if (d.scoreMe) estado.scoreMe = d.scoreMe;
                        estado.sel = null;
                        selRing.visible = false;
                        construir();
                        if (!mismaGalaxia) resetCamara();
                        pintarDetalle();
                        if (selPos) seleccionar(selPos);
                }).fail(function () {
                        estado.cargando = false;
                        toast('Error de conexión con la galaxia', false);
                });
        }
        function ir() { irA($('ag3d_in_g').value, $('ag3d_in_s').value); }
        function pasoSistema(d) {
                var g = estado.g, s = estado.s + d;
                if (s > MAX_S) { s = 1; g = g >= MAX_G ? 1 : g + 1; }
                if (s < 1) { s = MAX_S; g = g <= 1 ? MAX_G : g - 1; }
                irA(g, s);
        }
        function pasoGalaxia(d) {
                var g = estado.g + d;
                if (g > MAX_G) g = 1;
                if (g < 1) g = MAX_G;
                irA(g, estado.s);
        }
        function irHome() {
                if (estado.g === HOME.g && estado.s === HOME.s) {
                        var posPropia = HOME.p;
                        for (var i = 0; i < estado.filas.length; i++) if (estado.filas[i].own) posPropia = estado.filas[i].pos;
                        seleccionar(posPropia);
                        toast(' Tu planeta <b>[' + HOME.g + ':' + HOME.s + ':' + posPropia + ']</b>');
                        return;
                }
                irA(HOME.g, HOME.s, HOME.p);
                toast(' Volviendo a tu planeta <b>[' + HOME.g + ':' + HOME.s + ':' + HOME.p + ']</b>');
        }

        var appEl = $('ag3d_app');

        /* v7.16 — gancho de diagnóstico (solo lectura, para tests de render):
           permite verificar que el sistema, las órbitas y las etiquetas de
           nombre se construyeron, y proyectar planetas para clics reales.
           v7.60: se expone también controles para que los tests puedan
           devolver la cámara al encuadre inicial tras un clic con foco. */
        window.ASTRO_G3D_DEBUG = { estado: estado, camara: camara, controles: controles, seleccionar: seleccionar };

        /* v2.4.20 — compensación del zoom de texto del WebView: las APK heredan
           la escala de fuente del sistema (textZoom ~1.5×) y el HUD sale con
           botones enormes y una tabla que no cabe. El CSS no puede frenarlo
           (text-size-adjust no afecta a textZoom), así que se MIDE con una
           sonda (8 'M' monoespaciadas de 10px ≈ 48px sin zoom; ~72px con 1.5×)
           y se aplica un factor --fz que reducen todos los tamaños móviles
           vía calc(). En un entorno limpio el factor es 1 y no cambia nada. */
        (function () {
                if (!window.matchMedia || !matchMedia('(max-width: 900px)').matches) return;
                var s = document.createElement('span');
                s.textContent = 'MMMMMMMM';
                s.style.cssText = 'position:absolute;visibility:hidden;white-space:pre;font:10px monospace;';
                document.body.appendChild(s);
                var w = s.getBoundingClientRect().width;
                s.remove();
                if (w > 1) {
                        var f = 48 / w; // 1 sin zoom; ~0.66 con textZoom 1.5×
                        appEl.style.setProperty('--fz', String(Math.max(0.55, Math.min(f, 1))));
                }
        })();

        $('ag3d_gm').addEventListener('click', function () { pasoGalaxia(-1); });
        $('ag3d_gp').addEventListener('click', function () { pasoGalaxia(1); });
        $('ag3d_sm').addEventListener('click', function () { pasoSistema(-1); });
        $('ag3d_sp').addEventListener('click', function () { pasoSistema(1); });
        $('ag3d_ir').addEventListener('click', ir);
        $('ag3d_in_s').addEventListener('keydown', function (e) { if (e.key === 'Enter') ir(); });
        $('ag3d_in_g').addEventListener('keydown', function (e) { if (e.key === 'Enter') ir(); });

        /* v2.4.34: sin botones MI PLANETA/CLÁSICO/POSICIONES/DETALLE ni órdenes de
           tabla — la topbar verde y el panel rojo se eliminaron por petición del
           propietario; el OBJETIVO se abre al hacer clic en un planeta */

        window.addEventListener('keydown', function (e) {
                var tag = (document.activeElement && document.activeElement.tagName) || '';
                if (tag === 'INPUT' || tag === 'TEXTAREA') return;
                if (e.key === 'ArrowLeft') pasoSistema(-1);
                else if (e.key === 'ArrowRight') pasoSistema(1);
                else if (e.key === 'ArrowUp') { e.preventDefault(); pasoGalaxia(-1); }
                else if (e.key === 'ArrowDown') { e.preventDefault(); pasoGalaxia(1); }
        });

        window.addEventListener('resize', function () {
                encuadre(); // v2.4.18: recalcula aspecto + encuadre (PC y móvil)
        });

        /* ================= ARRANQUE ================= */
        construir();
        pintarDetalle();
        animar();
        /* v2.4.34 (petición del propietario): SIN auto-selección al cargar — la
           vista arranca limpia y el OBJETIVO solo aparece al hacer clic */
        }

        if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', iniciar);
        } else {
                iniciar();
        }

})();
