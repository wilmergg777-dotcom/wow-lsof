### AstroIO v2.5.4 — 17.12.2026

**Versión actual de AstroIO**
**FIX base de flota completa: "Undefined variable $resource" en fleetStep2 (línea 164) + HY093 de reunirRecursos portado al repo + flota auditada de punta a punta**
- **Causa raíz del error reportado** (`Message: Undefined variable $resource, File: ShowFleetStep2Page.class.php, Line: 164`): el bloque `stocks` añadido en v2.5.2 (v7.64) lee `$PLANET[$resource[901]]` para mandar el stock real al JS de los botones max, pero el `show()` declaraba `global $USER, $PLANET, $LNG;` SIN `$resource`. Con PHP 8.2 el errorHandler del juego convierte ese warning en excepción y **toda fleetStep2 caía** — por eso "todos los botones que están dentro de la flota dan error" desde el último arreglo. **FIX**: `global $USER, $PLANET, $LNG, $resource;` — exactamente el mismo parche que ya aplicaste a mano en el servidor (el `.txt` que subiste): repo y servidor quedan idénticos.
- **Segundo fallo encontrado al comparar repo vs servidor**: `ShowFleettoolsPage.class.php` (reunirRecursos de recursos) tenía en tu SERVIDOR un fix v7.42 que NUNCA llegó al repo — las UPDATE de la deducción y de la compensación iban SIN `WHERE id = :pid`, con lo que PDO veía 6 parámetros para 5 placeholders → `SQLSTATE[HY093]: Invalid parameter number`, y de haber entrado, habría restado recursos a TODOS los planetas del universo. **Portado al repo la versión exacta de tu servidor** (deducción + compensación con `WHERE \`id\` = :pid`).
- **Refuerzos defensivos en fleetStep2** (sin cambiar el comportamiento normal): (1) guardia cuando el objetivo no tiene fila de planeta — antes `$targetPlanetData['der_metal']` reventaba si el SELECT no devolvía fila; ahora sale el mensaje de escombros vacíos; (2) `$fleet_group` → `$fleetGroup` en el `if(!empty(...))` que fuerza la misión 2 con ACS: la variable se renombró en el refactor de AstroIO y esa línea quedó huérfana (nunca entraba, silenciosamente).
- **AUDITORÍA COMPLETA del repositorio pedida por el propietario**: barrido de los 199 archivos PHP de `includes/pages/game/` + `includes/classes/` buscando variables globales del framework ($resource, $reslist, $requeriments, $pricelist, $CombatCaps, $ProdGrid, $LNG, $CONF) usadas sin su `global` — **el único bug real en todo el código era el de fleetStep2** (los otros dos avisos eran asignaciones locales legítimas en Language.class y MissionFunctions). Barrido de variables locales usadas sin asignar en las 6 páginas de flota (Table, Step1, Step2, Step3, Ajax, Missile): solo falsos positivos (parámetros, `catch (Exception $e)`, propiedades estáticas).
- **Flujo de flota verificado de punta a punta**: cadena de sesión fleet1 → step1 (escribe fleet + fleetRoom + time) → step2 (escribe speed/distancia/objetivo, manda stocks) → step3 (consume token, valida misión/combustible/bodega, descuenta recursos y llama sendFleet) → misiones 1,2,3,4,5,6,7,8,9,11,15,32 con sus validaciones — claves de sesión consistentes en los 4 archivos, `fleetRoom` escrito en Step1Page:166 y leído donde toca. La plantilla `page.fleetStep2.default.tpl` pasa `fleetdata` completo al JS (`{$fleetdata|json}` incluye `stocks`) y `flotten.js` lo consume con `getStock()` (respaldo topnav). IDs del topnav con llaves Smarty OK (v2.5.2). `node --check` OK en flotten.js y topnav.js.
- **Sobre phpMyAdmin vs MariaDB**: el error de la flota NO era de la base de datos — era código PHP que crasheaba antes de tocar la BD. El SQL-MANUAL de requisitos (v2.5.3) son sentencias planas DELETE/INSERT/UPDATE sin procedimientos ni DELIMITER, válidas tal cual en phpMyAdmin (idempotente, se puede re-ejecutar).
- Los `.txt` que subiste como referencia quedan en el repo sin tocar (puedes borrarlos cuando quieras: ahora el `.class.php` del repo ya los incluye).

### AstroIO v2.5.3 — 17.12.2026

**Versión actual de AstroIO**
**Requisitos de flota y defensa: motor de la Fragata de Plasma, plasma/hiperespacio y HANGAR obligatorio en todas las naves y defensas**
- **Fragata de Plasma (229) — el fallo de "pide motor impulso y dice que es motor hiper"**: su requisito era de impulso (117@8) pero la nave VOLABA con `speedTech=3` (hiperespacial) en `uni1_vars`/`uni2_vars` — esa es la causa de la contradicción que se ve en la foto del foro. Ahora `speedTech=2` (impulso, +20% de velocidad por nivel): requisito y motor dicen lo mismo. Con impulso 8 la nave va a 28.600 de base (antes con hiper 3 iba a 20.900), o sea que sale MÁS rápida, encaja con ser una fragata.
- **Fragata de Plasma**: requisito de expedición (124@4) ELIMINADO y sustituido por **Plasma 4** (122@4), y **hangar 7** añadido.
- **Crucero Blindado (230)**: + **Tecnología de hiperespacio 6** (114@6) + **Propulsor hiperespacial 5** (118@5), **iónica 5 → 8** (121@8) y **hangar 8**. Defensa 12 se mantiene.
- **Acorazado de Norio (232)**: + **Tecnología de hiperespacio 6** (114@6) + **Propulsor hiperespacial 5** (118@5) y **hangar 8**. Iónica 10 y Norium 3 se mantienen.
- **Cañón de plasma pesado (416)**: en uni1 le FALTABA el requisito de plasma 12 (uni2 sí lo tenía) — unificado: plasma 12 + expedición 6 + hangar 9 en las dos universas.
- **HANGAR OBLIGATORIO en TODA la flota y la defensa** (21 en `vars_requriements`): les faltaba a 9 naves y 8 defensas y por eso en el foro se veían sin requisito de hangar. Niveles asignados siguiendo la escalera de las unidades que ya lo tenían (coste + nivel tecnológico): 228 Cazador furtivo → 5, 231 Nodriza ligera → 9, 233 Portaestaciones → 11, 235 Corbeta destructora → 9, 236 Fragata de general → 12, 237 Dreadnought del emperador → 16, 409 Protector planetario → 15, 417 Torre iónica avanzada → 8, 418 Red antimisiles orbital → 7, 419 Escudo planetario → 9, 420 Cañón de gravitón mejorado → 17, 421 Torre de defensa → 9, 422 Bastión búnker → 11 (y 229 → 7, 230 → 8, 232 → 8 según lo pedido). Misiles (clase 500) ya los llevaban todos.
- **Archivo nuevo `install/SQL-MANUAL-requisitos-flota-defensa.sql`**: uni1 + uni2, IDEMPOTENTE (se puede ejecutar varias veces), borrado + re-inserción limpia de los sets de 229/230/232/416 y filas de hangar para el resto; UPDATE de `speedTech` para la 229. Termina con 4 consultas de CONTROL que DEBEN salir sin filas: (1) toda nave/defensa/misil con su requisito de hangar, (2) sets exactos de las unidades retocadas, (3) cero requisitos duplicados, (4) motor de la 229 en 2.
- **Los 3 dumps de instalación** (`astroio_install_full.sql`, `astroio_install_full_phpmyadmin.sql`, `INSTALAR-BD-NUEVA_astroio_install_full_uni1_phpmyadmin.sql`) llevan al final el mismo bloque en versión uni1, así que una instalación nueva sale ya con los requisitos correctos.
- **No hace falta tocar código ni limpiar caché**: `BuildFunctions::isTechnologieAccessible` comprueba estos requisitos al construir (el hangar se lee del planeta), y la caché de variables (`includes/vars.php`) se regenera SOLA porque la firma `astrosig` incluye la suma de `requireLevel` de `vars_requriements`. El hangar sólo exige nivel para CONSTRUIR unidades nuevas: las flotas y defensas ya construidas no se tocan y las misiones de transporte siguen igual.
- **VERIFICACIÓN**: simulación en Python del SQL completo sobre el dump real de la BD (`xnova_db_2026-12-17_01-30`), uni1 y uni2, ejecutado DOS veces para probar idempotencia — sets exactos de las 4 unidades, hangar universal (16 elementos), otros requisitos intactos, cero duplicados y `speedTech=2` en ambas universas: TODO CORRECTO.

### AstroIO v2.5.2 — 17.12.2026

**Versión actual de AstroIO**
**FIX botones "max" de recursos en flotas (no hacían nada) y deuterio NEGATIVO al dar max — causa raíz en el topnav**
- **Causa raíz encontrada**: los 10 atributos `id` del topnav (`main.topnav.tpl`) llevaban la variable SIN llaves de Smarty (`id="current_$resourceTable[901].name"`): Smarty no interpola variables sin `{ }` en HTML, así que el id se pintaba LITERAL (`current_$resourceTable[901].name`) y los ids reales `#current_metal`/`#current_deuterium`/etc. NUNCA existieron. `getRessource()` en `scripts/game/topnav.js` devolvía NaN → en `flotten.js` el max cargaba 0 (el botón "no hacía nada") y el max de DEUTERIO hacía `0 - consumo` = valor NEGATIVO (el -964 de la captura del 16.12).
- **FIX topnav**: los ids `current_` y `max_` de metal, cristal, deuterio, norio y germanio ahora van con llaves `{$resourceTable[...]}` — el topnav vuelve a exponer el stock real para todo el JS del juego.
- **Refuerzo en flotten.js (v2.5.2)**: nuevo `getStock()` que usa `data.stocks` (stock crudo que AHORA manda el servidor en `fleetData`, ver abajo) con respaldo en el topnav; `maxResource()` y `maxResources()` reescritos: nunca NaN ni negativos, el deuterio respeta SIEMPRE el combustible (carga máxima = stock − consumo, mínimo 0), la bodega útil = `fleetroom − consumo`, y un valor negativo escrito a mano cuenta como 0 (ya no infla la capacidad). `calculateTransportCapacity()` blindado contra inputs ausentes. `setResource()` tenía un bug aparte: escribía en `"resource"+id` (elemento que no existe) — corregido.
- **Refuerzo en el servidor** (`ShowFleetStep2Page.class.php`): `fleetData` ahora incluye `stocks` con el stock real crudo del planeta (metal/cristal/deuterio + norio/germanio cuando la migración 17 está aplicada): los botones max funcionan aunque el topnav falle. La validación del paso 3 (`ShowFleetStep3Page`) ya topeaba por stock, bodega y combustible — verificada, sin cambios necesarios.
- **AUDITORÍA DE MISIONES**: se ofrecen las misiones 1 ataque, 2 ACS, 3 transporte, 4 desplegar, 5 retener, 6 espionaje, 7 colonizar, 8 reciclar, 9 destruir luna, 11 estancia, 15 expedición y 32 (asteroide/reciclaje especial); el paso 3 valida todas las de reglas propias (1,2,3,5,6,7,9,11,15,23 boss fantasma, 32) y la 4 desplegar va por el camino genérico (no necesita reglas extra); la 10 misiles tiene su página propia (`ShowFleetMissilePage`). Todas con camino de envío completo paso1→paso2→paso3→sendFleet.
- **VERIFICACIÓN REAL**: arnés en Node con DOM simulado ejecutando `flotten.js` tal cual del repo — 22/22 pruebas pasadas (caso exacto de la captura: 12000/8000/236 con restante 77.836; stock menor que el combustible → 0, jamás negativo; stock negativo del planeta → 0; topnav roto pero con data.stocks → funciona; bodega pequeña → reparto proporcional que llena la bodega AL EXACTO; carga manual + max encadenados idempotentes; norio/germanio en el reparto; negativos a mano no infla). `node --check` OK en flotten.js y balance de llaves/paréntesis OK en el PHP tocado.

### AstroIO v2.5.1 — 17.12.2026

**Versión actual de AstroIO**
**FIX página Imperium (Undefined array key "heavy_gauss") — unidades registradas en la BD sin su columna física**
- **Causa raíz encontrada**: el error `Undefined array key "heavy_gauss"` en `ShowImperiumPage.class.php` (línea 99, PHP 8.2) venía de que las unidades nuevas de los lotes v7.56/v7.59 (238-249, 423-428) se registraron en `uni1_vars`/`uni2_vars` pero NINGÚN SQL creó su columna física en `uni1_users`/`uni1_planets` (el `SQL-MANUAL-unidades-v759.sql` solo hace INSERT en vars, no tiene ni un ALTER TABLE). En la BD del servidor la 426 `heavy_gauss` está clasificada como investigación (clase 100), así que el Imperium pedía `$USER['heavy_gauss']`, la columna no existe y PHP 8.2 aborta la página.
- **FIX en código**: `ShowImperiumPage.class.php` blindado con `isset()` en los 4 bucles (build/fleet/defense sobre `$Planet` y tech sobre `$USER`): si a una unidad le falta su columna, se muestra 0 y la página NO se cae. La página Imperium vuelve a funcionar con solo subir el archivo, incluso antes de tocar la BD.
- **FIX en BD (la raíz)**: `install/SQL-MANUAL-fix-columnas-faltantes.sql` NUEVO, idempotente y para uni1+uni2: un procedimiento recorre TODAS las unidades de clase 0/100/200/400/500 de la tabla vars, valida el nombre (RLIKE), comprueba con information_schema si su columna existe y la crea con PREPARE solo si falta — clase 100 (investigación) en `users` como int(11) y el resto en `planets` como double(255,0), el mismo tipo que usan las defensas existentes. Termina con un CONTROL que debe salir SIN filas (si sale alguna, esa unidad se revisa a mano).
- **Cómo aplicarlo**: 1) subir el PHP corregido (o hacer pull de la rama testeo), 2) phpMyAdmin sobre `xnova_db` → pegar el SQL-MANUAL-fix-columnas-faltantes.sql completo y ejecutar (se puede ejecutar varias veces sin daño), 3) el CONTROL final debe venir vacío.
- **Decisión pendiente del propietario**: si la 426 heavy_gauss debe ser DEFENSA (como la clasifica el SQL v7.59 con class=400), el nuevo SQL trae comentado el UPDATE de uni1/uni2 para devolverla a clase 400 y luego re-ejecutar el archivo, que creará su columna en `planets`. Tal como está ahora (clase 100), funciona como investigación y también queda operativa.
- **Registro del BLOQUE 2** (que se subió en el commit e52e111b sin entrar en CHANGES): `.htaccess` raíz con compresión HTTP al vuelo (Brotli si existe, si no Gzip; nunca los dos) para html/css/js/json/svg + caché del navegador (imágenes 1 mes, fuentes 1 año, css/js 1 día, version.json de la APK siempre fresco); medido con los JS/CSS reales del juego: 1.723 KB → 501 KB (71% menos). Las páginas PHP del juego no se tocan.

### AstroIO v2.5.0 — 16.12.2026

**Versión actual de AstroIO**
**Optimización masiva de datos móviles: TODAS las imágenes del juego en formato WebP (mismo nombre, mismas dimensiones, cero distorsión)**
- **910 imágenes del tema eliminadas y 513 .webp nuevas**: todo `styles/theme/gow` (gebaeude, planeten + planeten/small, img, premios, tourney/divisions, minijuego/navidad, mercado, razas, facciones, pic), `styles/resource` (login, flags, fancybox, screens, admin, icons), chat (sprites, emoticonos) y capturas que usaban las plantillas. El tema pasa de ~124 MB a ~33 MB de imágenes (73% menos) con dimensiones EXACTAS verificadas una a una con PIL (513/513) — nada se reescala, nada se deforma; los GIF animados conservan sus frames y los PNG con transparencia conservan el canal alfa.
- **612 referencias actualizadas** en 129 archivos (tpl/css/php/js/sql): patrones dinámicos de Smarty (`gebaeude/{$ID}`, `planeten/{$planetimage}`, `planeten/small/s_{$image}`, `tourney/divisions/{$touneyGroup}`, `{$elementID}.{if 600-699}jpg{else}gif`), concatenaciones de galaxia3D (`DPATH + 'planeten/' + f.img + '.jpg'`) y todos los nombres estáticos, con barrido insensible a mayúsculas (GO.png/CLOSE.png incluidos).
- **398 archivos basura borrados del repo (~35 MB)**: fondos sin usar (img/Designer.png, img/bkd_page1.jpg), PNGs de prueba de install/, gemelos .png de navidad no referenciados, topo1/topo2, alien_cyber.png, 214.gif raíz y capturas huérfanas. Barrera final anti-rotura: 0 borrados citados en el código (verificado con límites de palabra).
- **Código preparado para la BD**: class.RaceFactionHelper v7.61 añade normalizeImagePath() y las rutas race_img/faction_img que vengan de la BD con extensión vieja se apuntan solas al .webp equivalente (ShowRace/ShowFaction/ShowRacefaction/ShowStatistics). Pantallas de login aceptan .webp (ShowScreensPage). Se puede limpiar la BD con install/SQL-MANUAL-imagenes-webp.sql (idempotente, uni1 y uni2).
- **VERIFICACIÓN**: 513/513 webp válidos con dimensiones exactas; 0 referencias viejas apuntando a archivos convertidos; 604 referencias .webp resueltas; fuentes SVG/ICO, avatares y los recursos de la carpeta apk/ (los PNG son obligatorios en Android) se conservan intactos.
- **AJUSTE**: el icono de Telegram del footer (icons8-aplicación-telegrama-48) restaurado y convertido con su referencia de entidad HTML intacta; fancybox ahora reconoce .webp como imagen; y se corrigió de paso la caché del menu-top en los cambios de referencia.

### AstroIO v2.4.41 — 15.12.2026
 (Satélite Fotónico 249 + Galaxia 3D: asteroides y escombros a la vista y todos los botones vivos)**
- **NUEVA UNIDAD 249 «Satélite Fotónico»**: la mejora del Satélite Solar (212) que faltaba en los lotes v7.56/v7.59. Produce el TRIPLE de energía por unidad (misma fórmula con factor 0.1→0.3), costes 3x (0 M / 6.000 C / 1.500 D), igual de fija (no vuela), requisitos Hangar 6 + Tecnología de energía 10, y 30 barridos entrantes espejo por universo con el MISMO multiplicador que usan contra la 212 (regla de balance v7.56, lista sacada de la BD real del respaldo del 14/12). Aparece solo en Hangar, Recursos y Mejoras por la tabla vars.
- **FIX TECH.php es**: el array de nombres largos en español traía los nombres CORTOS de las unidades v7.59 (C. Veloz, Bomb. Plasma...) — se corrigen a los largos. El 427 pasa a llamarse Antimisil de Riel (es) / Rail Antimissile (en) para coincidir con las descripciones que el propietario escribió a mano (commit "ctau nueav", que se conserva intacto). En inglés se completan las 17 descripciones cortas y largas de 238-248/423-428 que solo estaban en español.
- **Galaxia 3D — asteroides y escombros VISIBLES a simple vista**: los escombros ahora son un cinturón de 16 rocas reales + polvo + halo naranja + imagen debris.jpg del juego con etiqueta permanente "Escombros" (antes un polvo casi invisible); el asteroide crece x1.4 con etiqueta "Asteroides" en planeta, ruinas y posición libre; el ASTEROIDE GIGANTE y el PVE en posiciones libres ahora SE DIBUJAN (sus marcadores solo existían para planetas ocupados y como esos eventos nacen en posiciones libres, nunca se veían).
- **Galaxia 3D — clic en asteroide o escombros = su misión**: el cinturón de escombros y las rocas (y sus etiquetas) son clicables: se abre el OBJETIVO de la posición con la misión correspondiente DESTACADA con borde cian pulsante (Reciclar m.8 / Reciclar asteroide m.32 / gigante / PVE).
- **Galaxia 3D — auditoría de TODOS los botones** (Espiar 6, Reciclar 8, asteroide 32, fantasma PVE, Espiar posición, Atacar/Transportar/Retener/Desplegar/Colonizar/Destruir luna/Expedir por fleetTable, Misiles, Phalanx, Mensaje/Amigo/ficha, Gestionar/Flotas, IR y flechas): 3 botones rotos arreglados — los planetas PROPIOS no ofrecían Desplegar (mision 4 era inalcanzable), ni Transportar, ni Reciclar (los escombros propios no se podían reciclar desde la 3D); y no existía Espiar luna. Además FIX heredado de v7.16: el servicio envía "moon" y el JS leía "f.luna", así que las LUNAS NUNCA se dibujaban en la escena 3D.
- Archivos tocados: `install/SQL-MANUAL-unidades-v760.sql` (nuevo, 66 INSERT idempotentes uni1/uni2, 70 columnas como la v7.59, funciona desde cualquier base activa), `language/es/TECH.php`, `language/en/TECH.php`, `styles/theme/gow/gebaeude/249.gif` (nuevo 736x736), `includes/pages/game/ShowFleetStep1Page.class.php` y `ShowInformationPage.class.php` (249 nave fija como el 212/234), `scripts/game/galaxy3d.js`, `styles/templates/game/page.galaxy.default.tpl` (?v=astro3d36 + CSS de misión destacada), `install/VERIFICAR-estado-BD.sql` (nuevo bloque G del 249), `docs/cambios-v7.60.txt`. Verificado: SQL 70/70 columnas-valores, node --check OK, y GALAXIA 3D REAL en Chromium con 21 comprobaciones (clic raycast en escombros/asteroide/gigante → misión destacada; misiones capturadas por doit/doitAst reales; capturas incluidas). Sin SQL destructivo, sin emojis.
- **Escombros: FUERA la imagen plana** (petición del propietario, 16.12.2026: "no quiero que salga la imagen en el fondo"): el campo de escombros de v7.60 todavía llevaba un sprite plano con la imagen `debris.jpg` + un halo naranja que se veía como una pegatina de fondo sobre el planeta. Ambos se ELIMINAN. El campo ahora se dibuja SOLO con trozos 3D reales que se ven desde cualquier ángulo.
- **Escombros: trozos de METAL, CRISTAL y RESTOS QUEMADOS y ahora VIVOS**: los 16 trozos del cinturón pasan de ser 16 rocas iguales congeladas a una mezcla realista (30% cristal cian octaédrico brillante, 42% metal gris en 2 tonos, 28% restos quemados marrón) que ORBITAN el borde del planeta en su anillo inclinado (cada uno a su velocidad y sentido, algunos al revés) y GIRAN sobre sí mismos. El polvo fino naranja de partículas se mantiene. Sigue todo CLICABLE (toro invisible + etiqueta "Escombros" -> OBJETIVO con Reciclar m.8 destacado).
- **Asteroides: CAMPOS 3D REALES ("haz también el dibujo 3D de los asteroides")**: la roca única estática de v7.60 se sustituye por `campoAsteroides3D()` — 4-9 rocas IRREGULARES (dodecaedro/icosaedro, escala aplastada aleatoria, textura rocosa + textura real `s_asteroid.jpg` en caché) que ORBITAN el punto y giran sobre sí mismas, todas CLICABLES: en PLANETAS con asteroide (banda exterior a los escombros, sin solaparse), en RUINAS y en POSICIONES LIBRES (el reciclable, m.32). La etiqueta "Asteroides" se mantiene.
- **GIGANTE y PVE también giran**: las rocas grandes de los eventos Asteroide GIGANTE (azul) y PVE (rojo/amarillo/verde), en planetas y en posiciones libres, ahora son rocas irregulares con rotación propia (antes: dodecaedro congelado). Siguen con su halo pulsante, etiqueta y clic.
- **Rendimiento**: las rocas de cada campo comparten UNA textura procedural en caché (`texAst`) y los escombros 3 materiales compartidos + 2 geometrías globales; la limpieza (`limpiar`) no cambia y el cap de texturas reales sigue en 40.
- Archivos tocados: `scripts/game/galaxy3d.js` (campoEscombros reescrito sin imagen + rocaAsteroide + campoAsteroides3D + registrarRocas/registrarGiro + animación en animar() + cabecera documentada), `styles/templates/game/page.galaxy.default.tpl` (solo caché-buster `?v=astro3d37`, mayor que el astro3d36 desplegado en v7.60). Sin SQL. Probado headless con Three.js real y el flujo de misiones simulado: 0 errores JS; clic en escombros [1:42:1] -> panel "Escombros 1.3M M · 340K C" + botón Reciclar que emite `doit(8, pid=101)`; clic en el campo de asteroides de la posición libre [1:42:10] -> panel "Campo de asteroides Reciclable" + botón que emite `doitAst(1,42,10)` (misión 32); capturas incluidas en el paquete.
- **Rocas de asteroides x2 (petición del propietario, 16.12.2026: "hagámoslas más grandes para que los usuarios las identifiquen mejor")**: las rocas de los CAMPOS 3D de asteroides pasan de 0.14-0.30 a **0.28-0.52** por roca en PLANETAS y en POSICIONES LIBRES, y de 0.12-0.26 a **0.24-0.44** en RUINAS. La roca del evento Asteroide GIGANTE pasa de 0.5 a **0.72** (conserva su x1.35) y la del PVE de 0.44 a **0.62**. Antes, a la distancia normal de cámara, varios campos eran casi invisibles; ahora el cúmulo de rocas se distingue de un vistazo.
- **Bandas de órbita más anchas para rocas tan grandes**: planeta `radio+1.9…radio+3.1` (antes radio+1.7…radio+2.6), ruinas `1.05…2.15` (la banda empieza más lejos para NO atravesar la esfera de la ruina) y posición libre `0.85…2.0` (antes 0.55…1.45, se quedaba estrecha). Más variación de altura (±0.225, antes ±0.15) para que el cúmulo no se aplaste. El campo libre lleva 5-7 rocas (antes 6-8) porque cada una es el doble.
- **GIGANTE y PVE apartados del halo**: sus rocas únicas se desplazan un poco hacia fuera (planeta: radio+2.15 y radio+2.0, antes radio+1.9; posición libre: radioE+1.75 y radioE+1.65, antes radioE+1.5) para no pisar el anillo de alerta ni el planeta ahora que son grandes, y sus etiquetas siguen a la roca. Nada cambia de misiones, clics ni SQL: siguen TODAS las rocas y etiquetas CLICABLES (OBJETIVO con Reciclar asteroide m.32 destacado).
- Archivos tocados: `scripts/game/galaxy3d.js` (tamaños y bandas de campoAsteroides3D/rocaAsteroide en sus 3 escenarios + rocas GIGANTE/PVE en planeta y posición libre + cabecera documentada v7.62), `styles/templates/game/page.galaxy.default.tpl` (solo caché-buster `?v=astro3d38`, mayor que el astro3d37 desplegado en v7.61). Sin SQL.
- Probado headless (Chromium + Three.js real, banco `scripts/g3d_test`): 0 errores JS; al ser la misma semilla por sistema se compara v7.61 vs v7.62 píxel a píxel — el campo de posición libre pasa de INVISIBLE (2px) a claramente visible (201px) y el área visible de rocas del campo puro crece **x2**; clic en el campo de la posición libre [1:42:7] → panel OBJETIVO "Campo de asteroides Reciclable" → `doitAst(1,42,7)` (misión 32); regresión escombros v7.61 OK: clic → panel "Escombros 1.3M M · 340K C" → `doit(8, pid=101)`.
- **FIX BOTONES MUERTOS (bug del propietario, 16.12.2026: "el botón de espiar ni el de reciclar me inicia la misión al apretar y no hacen nada")**: los botones Espiar, Espiar luna, Espiar posición, Reciclar, Reciclar asteroide, Reciclar GIGANTE y Reciclar PVE del panel OBJETIVO llamaban a `window.doit` / `window.doitAst` / `window.doitEmpty`, funciones que viven en `scripts/game/galaxy.js`. Si ese archivo no llegaba a cargar/ejecutar en el navegador (caché vieja, cualquier error previo de JS en la página), el código del panel lo comprobaba con `typeof === 'function'` y **se quedaba mudo**: ni misión ni aviso. Eso es exactamente lo que veía el propietario (y por eso los demás botones como Atacar/Transportar, que navegan por URL, sí funcionaban).
- **La vista 3D ahora envía las misiones POR SÍ MISMA**: nueva función `ag3dFleetAjax()` en galaxy3d.js que llama con `fetch` (sin jQuery ni galaxy.js) al **MISMO endpoint que la vista clásica** (`game.php?page=fleetAjax&ajax=1&mission=N...`), con las mismas convenciones: m.6 con `planetID` (Espiar planeta/luna), m.6 con `galaxy/system/planet&planetID=0` (Espiar posición sin colonizar), m.8 con `planetID` (escombros y fantasma PVE), m.32 con coordenadas (campo de asteroide y GIGANTE). `ShowFleetAjaxPage` no se toca: sigue siendo el mismo código servidor de siempre.
- **Feedback SIEMPRE visible**: toast propio de la vista 3D — VERDE si el servidor acepta (code 600) con el mensaje real ("Flota enviada: N naves..."), ROJO si el servidor rechaza (code 601/612/613/640...) con el motivo exacto, y ROJO "Error de conexión al enviar la flota" si no responde. Antes todos los avisos se veían iguales y un rechazo parecía "que no pasa nada". Paridad con la vista clásica: también actualiza los contadores ocultos `#slots`, `#elementID210/209/219` y escribe la fila de estado en `#fleetstatusrow` (ids que la plantilla 3D ya traía ocultas para eso).
- **Caché-buster subido**: `page.galaxy.default.tpl` pide ahora `galaxy3d.js?v=astro3d39` (antes astro3d38) + CSS nuevo para los toasts verde/rojo (`.ag3d_toast.ok` / `.ag3d_toast.fail`). Sin SQL. `scripts/game/galaxy.js` NO se toca (la vista clásica sigue usándolo tal cual).
- **Probado headless (Chromium real + Three.js, banco `scripts/g3d_test`, esta vez SIN galaxy.js y SIN stubs de doit — la condición exacta que rompía en producción)**: Espiar planeta [1:42:1] → petición `mission=6&planetID=101` + toast verde + `#slots` actualizado; Reciclar escombros → `mission=8&planetID=101`; Reciclar asteroide pos. 7 → `mission=32&galaxy=1&system=42&planet=7`; Espiar posición libre pos. 9 → `mission=6&planetID=0`; Reciclar PVE fantasma → `mission=8&planetID=777`; respuesta 612 del servidor → toast ROJO con "No tienes más flotas disponibles"; servidor sin respuesta → toast ROJO de conexión. 0 errores JS. Captura: `scripts/g3d_test/t63_sistema.png`.

### AstroIO v2.4.40 — 14.12.2026
- NAVES Y DEFENSAS NUEVAS + BALANCE con la BD real + 2 fixes reportados...
- ARREGLO IMPORTACION SQL (#1064 %DB_VERSION% y #1146 uni3_vars) + INSTALADOR COMPLETO RECONSTRUIDO desde la BD real...
- FIX #1109 (Tabla desconocida ... en information_schema) + SQL de ayuda 100% CALIFICADO + volcado de estadisticas para el SQL manual...
- LOTE DE 8 UNIDADES NUEVAS por SQL manual sobre la BD real (5 naves 244-248 que TERMINAN todas las mejoras que faltaban + 3 defensas 426-428) + reciclador cuantico reconocido por el juego + limpieza final de basura...

### AstroIO v2.4.39 — 13.12.2026
- VISTA MOVIL Y TABLET EN TODOS LOS APARTADOS: auditoria de las 287 paginas con Playwright en 6 anchos...
- BASELINE MOBILE-NATIVE en la vista movil (skill emilkowalski/skills): tap-highlight transparente...

### AstroIO v2.4.38 — 12.12.2026
- COFRES DEL JUEGO en expediciones + tutorial v1.1 (primer objetivo exacto) + FAQ/Crash mas cortos en movil...
- FIX del Syntax error de Smarty en la MEMORIA NAVIDENA ('Unexpected : ' con el literal de METAL en la linea 431: cada '{name:' del JS era tomado como etiqueta Smarty porque el script no tenia literal): el JS entero va ahora dentro de un bloque literal que Smarty no toca y los 2 valores de PHP...

### AstroIO v7.41 — 11.12.2026
- flujo de flotas (reunir recursos / reunir flotas / distribuir) blindado...
- CRASH DEL CORSARIO funcionando + SISTEMA WAR auditado al 100%...
- contador de la barra superior (24h: 7/41) alineado con la tabla de Estadisticas...
- Memoria Navidena 100% jugable: (1) CARTAS SIN IMAGEN al voltear: las caras eran PNG 1248x832 de 326-525KB...
- CRASH PIRATA automatico global + COMERCIANTE corregido: (A) CRASH: antes cada jugador lanzaba su ronda en sesion y al retirarse el grafico se congelaba...
- CRASH: botón ABORDAR TODO (cobra todas las apuestas activas de una vez al mismo multiplicador del reloj del servidor, claim atómico por lote UPDATE..IN, botón con conteo ABORDAR TODO...
- CRASH DEL CORSARIO VISTA MOVIL REAL (paquete del propietario 11/12/2026, no estaba en el repo): el canvas se dibuja a resolucion fisica clientWidth x devicePixelRatio...
- CRASH refresco automatico al explotar + FAQ contencion total...
- MEJORAS DE NAVES con el roster REAL del universo + Crash overflow 360px corregido...
- VERIFICACION contra las 2 fotos del propietario (vista movil que seguia viendose mal) + 2 mejoras reales...
- MINI TUTORIAL para cuentas nuevas (guia inicial omitible, como los de otros juegos): al crear una cuenta y elegir Raza + Faccion el juego la lleva UNA vez a page=tutorial con lo basico en 8 pasos...

### AstroIO v2.4.36— 10.12.2026
- Memoria navideña visible, tarea de WhatsApp (250 MO) y bienvenida con comunidad
- Panel de notificaciones: campanas del admin como texto limpio (sin <span class=admin>) y layout blindado: mensajes siempre apilados uno debajo del otro e icono SVG a la izquierda del texto en la misma fila (PC y móvil)
- Tarea WhatsApp auto-instalable al copiar TaskHelper (sin SQL, idempotente, 250 MO) y campanas del admin en texto plano también en getRecent (blindaje junto al fix JS v7.35)
- El panel de la campanita limpia <span class=admin> de TODOS los mensajes del admin (tipos 50 y 100, viejos y nuevos): el formulario ShowSendMessagesPage guarda el span en cada envío y el panel solo filtraba el tipo 100
- Herramienta de diagnóstico diagnostico_v737.php: detecta la carpeta real del universo, comprueba si los 4 fixes están aplicados, vacía la caché Smarty, crea la tarea WhatsApp en todos los tasks_catalog y muestra la vista previa limpia de la campanita
- dos arreglos de las fotos del propietario (10/12/2026): (1) ENERGIA de la barra de recursos vuelve a marcar negativo/positivo: el motor guarda energy_used YA NEGATIVO...
- vista MOVIL también en el navegador del celular (Chrome): el header...

### AstroIO v2.4.35 — 09.12.2026
- Recursos: la tabla compacta de la referencia vale tambien en PC...
- Galaxia movil: la barra G/S ya no se corta por la derecha (S» e IR volvian cortados en la foto del propietario): la barra ocupa justo el ancho del visor...
- navegacion igual en todas las paginas de comercio: (1) Contenedores ahora tiene la barra Contenedores/Referidos con el MISMO visual de pastillas que Referidos...
- Galaxia 3D como pide la foto del propietario: (1) OBJETIVO en movil pasa de hoja inferior que tapaba el 62% de la pantalla a tarjeta compacta en la esquinita superior derecha bajo la barra G/S...
- vuelven las FOTOS REALES de Raza y Faccion (igual que en Oficiales v7.15): las 3 paginas de eleccion...
- Oficiales: vuelven las fotos reales de las tarjetas (Tienda de Bonus con gebaeude/701-707.gif y Oficiales con los retratos gebaeude/601-609.jpg que existen en el tema), fuera los SVG genericos de rayo y estrella; CSS .astroofc_card_img arreglado para que las fotos no se deformen nunca: el shorthand background del bloque war3d reseteaba...
- la beta APK abre la VISTA MOVIL (ya no la de PC): el script heredado de v3.5/v3.6 forzaba el viewport a width=1024 en cuanto habia pantalla tactil o UA Android/Mobile, y el WebView de la app cumple las dos condiciones, asi que la APK siempre cargaba la interfaz de PC escalada...
- tres arreglos de la foto del propietario: contador 24h, energia del planeta en la barra de recursos y descripcion de la APK BETA. RECURSOS...
- pagina de Recursos como la referencia del propietario + descargas a prueba de enlaces rotos. RECURSOS...
- contadores con el formato del propietario + Pachinko y Crash con apuestas de materia oscura. BARRA DE RECURSOS...
- las 3 cosas de las fotos: panel de notificaciones limpio, minijuegos visibles SIN admin NI SQL y tarjetas de la Cueva alineadas. NOTIFICACIONES...
- las 3 cosas de las fotos: tarjetas de Pachinko y Crash EN la Cueva Pirata, campanas del admin ya no muestran HTML crudo y Guerra WAR/Tienda de Guerra pasan a la fila de pestañas del Pase de Batalla. CUEVA...
- el radar táctico vuelve a tener imágenes y la barra de recursos se lee completa. RADAR TÁCTICO...
- Pachinko y Crash con interfaz 3D del proyecto, mínimo 100 DM y selector de bolas en el Pachinko; Crash arreglado...
- la misión volando recupera su estética: GIFS REALES DE NAVES del juego en el radar del overview, en la tabla de flotas en vuelo y en la Base de flotas...
- dibujos por código en el vuelo (sin imágenes ni emojis), guía de oficiales en el árbol, filtrado de bloqueados y Pachinko Pirata con dificultad y steppers como el Plinko de la foto. VUELO DIBUJADO POR CODIGO...
- las 4 cosas pedidas: requisitos exactos de los 20 oficiales, cambio de planeta conserva la página, Pachinko en pirámide con bolas paralelas, Crash estilo casino y radar de vuelo con progreso real...
- pantalla de carga fuera de contenedores/talentos, recursos sin superposición y planeta siempre en su pestaña...
- navegación de los 4 minijuegos, retirada de Dados/Blackjack, fix del Pachinko...
- 4 correcciones: Cartógrafo en colonización, botones de galaxia, reporte de batalla y flujo PVE

### AstroIO v2.4.34 — 08.12.2026
- vista movil de Recursos como la referencia: orden Balance->Produccion->Almacenes->Oficiales, tabla compacta con las 7 columnas visibles sin scroll, botones 100%/0%/Reset compactos, balance en 3 tarjetas, almacenes en fila, oficiales 2 columnas, subtitulo con planeta y coordenadas
- el Comerciante abre SIEMPRE la pagina buena en PC y movil: cualquier entrada al antiguo Mercader (page=trader, 750 MO por intercambio) redirige al Comerciante de Recursos (resourceTrader, 50 MO), tambien trade/send por si hay paginas viejas en cache; el boton Comercio del Mercado de Flotas lleva directo a resourceTrader
- como la foto del propietario: (1) el triangulo del boton del menu movil...

### AstroIO v2.4.33 — 09.12.2026
- **La campana muestra los últimos 5 mensajes** (getRecent LIMIT 5): asunto, remitente, fecha relativa, icono SVG por tipo y puntito en los no leídos. Sin cambios visuales, se mantiene tal cual.
- **FIX: apretar una notificación abre el sistema de mensajes con ESE mensaje ya abierto, SIEMPRE** (petición del propietario, foto del 9/12/2026). Antes solo funcionaba si el mensaje caía en la página 1 de la bandeja "Todos" (10 por página): si era más antiguo, el lector quedaba vacío. Ahora: nuevo modo AJAX `getOne` en `ShowMessagesPage` (devuelve un mensaje propio/no borrado con el filtro de bloqueados) y `message.js` lo usa como respaldo cuando el mensaje no está en la bandeja cargada ("Abriendo mensaje..." → lector completo con chip de tipo, fecha relativa y botón Eliminar; marca leído y refresca contadores + badge). El enlace pendiente (`&mid=ID`) se limpia siempre tras atenderse para no reabrir mensajes viejos al cambiar de pestaña.
- **"Ver todos los mensajes"** abre la bandeja completa (`game.php?page=messages`) para elegir libremente qué mensaje abrir. Verificado.
- **Fechas relativas en singular correcto**: "hace 1 minuto / 1 hora / 1 día" (antes "hace 1 dias"). En el panel de la campana (PHP), el lector y la lista (JS).
- Archivos tocados: `includes/pages/game/ShowMessagesPage.class.php` (getOne + relTime), `scripts/game/message.js` (abrirPendiente reescrito, openMessageData, enfocarLector, escHtml, relTime), `styles/templates/game/main.navigation_header.tpl` (solo comentario del panel). Sin SQL. Probado: 10 comprobaciones headless OK (panel con 5, hrefs con mid, ver todos, deep-link local y remoto, arranque sin mid), 0 emojis.

### AstroIO v2.4.32 — 08.12.2026

**Versión actual de AstroIO (Panel v7.2 — cero emojis, organización de botones)**
- **CERO EMOJIS EN TODO EL PANEL** (indicación del propietario: los iconos se dibujan por código, no emojis): los ~50 iconos del menú lateral y de la cabecera pasan a ser **SVG dibujados en código** (clase `.mico`, mismo estilo de trazo que el módulo de Mensajes v7.1). Esto incluye: accesos directos, cabezas de grupo y botones de cada submenú, las 3 alertas (Ataque/Espionaje/Transporte), el icono PvP de la cabecera, el menú del avatar (Billetera, Correo, Posición, Ajustes, Amigos, Estadísticas, Imperio, Salón de la Fama, Records, Notas, Cerrar sesión), el título de la alianza, el badge de Admin Wallet y el icono del toggle móvil. Verificado automáticamente: **0 caracteres emoji** en las dos plantillas del panel.
- **LOS ICONOS DE LA CABECERA VUELVEN A VERSE**: los `<i class="fas">` de Font Awesome apuntaban a un CSS que ya no existe en el repo (`ln-free-5.0.6`), así que se veían VACÍOS. Ahora cada botón de la barra superior (Inicio, Imperio, Puntuación, Salón de la Fama, Récords, Bugs, Búsqueda, Mensajes, Torneos, Árbol, Amigos, Sancionados, Chat, Ayuda, Ajustes, Descargas, Campana, Salir y las flechas de planeta) lleva su propio SVG dibujado por código, sin depender de ninguna librería externa.
- **Puntos de estado de la alianza en CSS puro**: el punto verde/gris de los miembros conectados ya no es un emoji, es un círculo CSS (`.status_dot`) con brillo.
- **Badges PvE/PvP sin emojis**: los contadores ("ACTIVA", "EN CURSO", "N activas", "N abiertas", cuentas regresivas) pierden los emojis decorativos; el color y el parpadeo ya los dan las clases de estado.
- **ALIANZA ahora es un submenú** (indicación del propietario): el botón de Alianza vivía SUELTO en el menú; ahora es un grupo plegable llamado **"Alianza"** (igual que el botón que guarda) con el botón **Alianza** dentro. Marcado activo `.nav_active` intacto.
- **El submenú "Raza y facción" pasa a llamarse "Oficiales"** y dentro viven los botones **Oficiales** (página officier, antes acceso directo suelto), **Raza** y **Facción**.
- **CSS nuevo**: `.mico` da tamaño/alineación a todos los SVG del panel (14-15px, alineados al texto, `currentColor` para que hereden el color de cada botón, también en hover y activo).
- Archivos tocados: `styles/templates/game/main.navigation.tpl` (menú lateral completo), `styles/templates/game/main.navigation_header.tpl` (cabecera + avatar + campana). Sin cambios de PHP ni de rutas: todos los `href`, condiciones `isModuleAvailable`, IDs y clases para el JS (contadores, acordeón, nav_active, campana) quedaron intactos.
- Probado: render estático del panel con los submenús abiertos (Alianza, Oficiales, Galaxia, MOP y eventos) — todos los botones visibles, 0 errores de JS, 0 emojis.

### AstroIO v2.4.31 — 07.12.2026

**Versión actual de AstroIO (sistema de Mensajes v7.1, estilo fotos v69)**
- **FIX "cuando entras a ver los mensajes no sale la interfaz"**: la página de Mensajes no garantizaba la carga de la bandeja al entrar (y en versiones desplegadas el contenido quedaba vacío). Ahora el arranque SIEMPRE llama a `Message.getMessages()` con la categoría de la URL (`&category=X`) o "Todos" (100) por defecto, marca la pestaña activa correspondiente (Recibidos/Enviados/Público o el filtro) y muestra estado de carga y error controlado si el AJAX falla. El pestañón **Público** (tipo 50, "Noticias del Juego") ya está visible y funcional, antes estaba oculto con `display:none`.
- **FIX "el mensaje se pinta mal / se reinicia el ciclo de abrir"**: el texto guardado trae `<br>` + `\n` (makebr) y el lector usaba `white-space:pre-wrap`, así que cada salto se pintaba DOBLE y el cuadro quedaba descuadrado. Ahora el lector usa `white-space:normal` (un salto por `<br>`), el lector se re-renderiza sin recargar la lista y abrir/cerrar/reabrir cualquier mensaje deja 1 solo lector sin duplicados (probado en navegador: abrir 1 → cerrar → abrir 2 → reabrir 1 mantiene la lista intacta).
- **FIX "el botón de la campana debe mostrar 5 mensajes"**: el badge vivía en `$USER['messages']`, una columna que NADIE actualizaba en este proyecto (PlayerUtil::sendMessage no la toca y el login no la recalcula), así que la campana mostraba el valor viejo (0 o 1) aunque hubiera 5 sin leer. Ahora la cabecera cuenta EN VIVO `message_unread = 1 AND message_deleted IS NULL` en cada render, y además el badge se refresca por AJAX cuando lees o borras mensajes sin recargar la página.
- **NUEVO: Panel de notificaciones de la campana** (como en la foto): al pulsar la campana se abre un panel con los últimos 8 mensajes recibidos (icono por tipo, remitente, fecha relativa "hace 14 horas", puntito en los no leídos) y el enlace **"Ver todos los mensajes"** que lleva a la bandeja. Clic fuera lo cierra. El enlace clásico de la campana sigue funcionando sin JS.
- **NUEVO: Botón "Bloqueados" + remitentes bloqueados**: modal igual a la foto (lista de bloqueados con desbloquear, campo "Nombre exacto del jugador...", Cerrar/Bloquear). La tabla `<prefix>msg_blocked` **se crea sola** la primera vez (CREATE TABLE IF NOT EXISTS, sin SQL manual). Los mensajes tipo JUGADOR (type 1) de un remitente bloqueado desaparecen de Recibidos/Todos/No leídos (las Noticias Públicas y la Bandeja de Salida no se tocan), los contadores de pestañas y la campana respetan el filtro, y un bloqueado NO te puede escribir (error claro al enviar).
- **Borrar UN mensaje ahora es AJAX (mode=deleteOne)**: la fila desaparece sin recargar la página, se refrescan los contadores y la campana. Respeta `message_delete_behavior` (borrado suave o definitivo).
- **Fechas relativas** estilo fotos: "hace un momento / hace X minutos / hace X horas / hace X días" en la lista (JS, con fecha absoluta si es mayor a 7 días) y en el panel de la campana (PHP).
- **CERO EMOJIS en todo el módulo de Mensajes**: todos los iconos (cabecera, pestañas, lista, lector, modales, panel de la campana) son SVG dibujados por código, como pide el propietario. Verificado automáticamente: 0 caracteres emoji en el HTML renderizado.
- **Icono por tipo de mensaje** en la lista: avión de papel (Público/Enviados), persona (Jugadores), escudo (Alianza), rayo (Batallas), ojo (Espionaje), brújula (Expediciones), caja (Transportes), engranaje (Sistema). El chip del lector colorea por tipo (Público verde, Batalla rojo, Sistema violeta, etc.). Los informes de espionaje mantienen su CSS específico dentro del lector.
- Archivos tocados: `styles/templates/game/page.messages.default.tpl` (rediseño completo), `page.messages.view.tpl` (lista AJAX), `scripts/game/message.js` (lector/borrado/bloqueos/campana), `main.navigation_header.tpl` (campana + panel), `includes/pages/game/ShowMessagesPage.class.php` (modos getBlocked/blockSender/unblockSender/getRecent/deleteOne + filtro de bloqueados + timestamp), `AbstractGamePage.class.php` (contador real de la campana), `includes/dbtables.php` (tabla MSG_BLOCKED). Probado: lint PHP OK, render Smarty de las 3 plantillas 0 fallos, capturas headless comparadas con las fotos v69.

### AstroIO v2.4.30 — 03.12.2026

**Versión actual de AstroIO**
- **🔧 FIX CRÍTICO "Undefined array key msgSuccess"**: al abrir "Abrir un ticket" (mode=ticketCrear) o "Reportar bug" (mode=bugNuevo) la página lanzaba warnings de PHP 8.2 porque la plantilla usaba variables que esos modos no recibían. Ahora TODOS los modos del centro de soporte (hub, ticketCrear, ticketVer, bugNuevo, sugerNueva, sugerVer) comparten una base común que asigna msgSuccess, msgError, los contadores de las 3 pestañas y los límites. Probado en PHP 8.2 con Smarty real: 23 renders del módulo completo con 0 warnings y 0 notices.
- **🔒 FIX de seguridad en respuestas de ticket**: ticketResponder comprobaba el ticket con `=== null` pero la base devuelve `false` cuando el ticket no existe o no es tuyo, por lo que la comprobación no saltaba y un jugador podía colar una respuesta (y resetear el estado) en un ticket ajeno. Corregido: ahora sí se bloquea. Los tickets siguen siendo 100% privados (creador + admin).
- **📊 LÍMITES nuevos por jugador (pedidos por el usuario)**:
  <br>• Tickets abiertos a la vez: **5** (antes 3). El 6º se bloquea con mensaje claro.
  <br>• Reportes de bug activos: **10** (sin cambio, verificado: el 11º se bloquea).
  <br>• Sugerencias activas: **10** (antes 5). La 11ª se bloquea con mensaje claro.
  <br>• Los hints de los formularios ahora leen los límites desde el código (si mañana cambias una constante, el texto se actualiza solo).
- **💬 Texto coherente con la aprobación**: el aviso al enviar una sugerencia ahora dice "Cuando el equipo la apruebe será visible para todos" (antes decía que la comunidad ya podía votarla, lo cual era incorrecto desde el flujo de revisión de la v2.5.1).
- **⚙️ Optimización**: el hub y todos los modos traen los nombres de los autores de bugs en UNA consulta (antes una consulta por reporte).

### AstroIO v2.4.29 — 03.12.2026
- **✏️ FIX: Vuelve a poder renombrar planetas**
  • La plantilla del Overview rediseñada había perdido el acceso al menú clásico
    de Xnova (popup `page.overview.actions.tpl`) donde están los formularios de
    renombrar y eliminar planeta. Sin ese acceso, ninguna de las dos funciones
    se podía usar.
  • El Overview muestra ahora una tarjeta "Renombrar / Eliminar planeta" con los
    recuadros VISIBLES: campo de texto para el nuevo nombre y campo de contraseña
    para confirmar el borrado.
  • Los formularios usan los endpoints clásicos intactos del controlador
    (`mode=rename` con validación de nombre y `mode=delete` con contraseña).
  • Se restaura además el enlace al popup clásico de acciones
    (`game.php?page=overview&mode=actions`).
- **❌ FIX: Eliminar / Abandonar planeta con confirmación por contraseña**
  • Overview: "Eliminar planeta" pide la contraseña de la cuenta y la valida el
    servidor (`PlayerUtil::cryptPassword`) antes de marcar el planeta como
    destruido (24 h). La lógica clásica se mantiene: no se puede eliminar el
    planeta principal ni un planeta con flotas en vuelo.
  • Planetario: "Abandonar Planeta" también exige ahora la contraseña de la
    cuenta (antes se borraba sin confirmación real de contraseña).
- **📦 Planetario: panel de recursos visible**
  • Se añade "Recursos del planeta" al Planetario: Metal, Cristal, Deuterio,
    Energía, Materia Oscura, Norio y Germanio.
- **🌌 Galaxia: los planetas SIN colonizar ahora muestran su imagen**
  • Las posiciones libres muestran la IMAGEN del planeta potencial (determinista
    por coordenada, con los mismos tipos de imagen del juego) en la tabla clásica,
    en el visor 3D (tabla HUD) y hasta como planeta real en la escena 3D.
  • El resto de columnas queda vacío (Nombre/Actividad, Luna, Escombros, Jugador,
    Alianza): no se revela ningún dato.
  • Clic en la imagen = sondear la posición (envía sondas de espionaje).
- **👁️ Sondeo de posiciones libres con informe de espionaje**
  • El informe muestra DIÁMETRO, CAMPOS y TEMPERATURA del planeta potencial
    (datos deterministas por coordenada: todos los jugadores ven lo mismo).
  • Sirve para decidir ANTES de colonizar y evitar colonizar planetas con pocos
    campos para luego eliminarlos.
- **🎖 Oficial NUEVO: Cartógrafo (620)**
  • Requisitos: Tecnología de espionaje nivel 10 + oficial Espía (610) nivel 1.
  • Coste: 1.000 MO · nivel máximo 1 · bono +35% poder de espionaje.
  • SOLO con el Cartógrafo contratado se puede sondear posiciones sin colonizar
    (controlado en el servidor; sin él, el botón muestra un candado).
  • Incluye imagen nueva (styles/theme/gow/gebaeude/620.jpg) y textos en español.
  
### AstroIO Beta v2.4.28 — 02.12.2026
- **🖼️ FIX: Captcha de imagen propio REHECHO por SESIÓN (ya se puede entrar)**
  El captcha de la v2.4.27 validaba contra un token cifrado en la URL y el
  modo LOGIN del juego nunca inicia la sesión PHP: el login fallaba aunque
  el código fuese correcto y además mostraba "Incorrecto Usuario/Contraseña!".
  <br>• El código ahora vive en la SESIÓN del juego (jamás en el HTML ni en la URL), un solo uso, caduca en 10 minutos.
  <br>• Login, registro y recuperación inician la sesión con Session::init() antes de validar (causa raíz del bug).
  <br>• captcha.php genera la imagen y guarda el código con anti-caché: sale bien DESDE LA PRIMERA carga.
  <br>• Clic en la imagen o botón Refrescar → código nuevo.
- **🌌 Galaxia: los planetas SIN colonizar ahora muestran su imagen**
  • Las posiciones libres muestran la IMAGEN del planeta potencial (determinista
    por coordenada, con los mismos tipos de imagen del juego) en la tabla clásica,
    en el visor 3D (tabla HUD) y hasta como planeta real en la escena 3D.
  • El resto de columnas queda vacío (Nombre/Actividad, Luna, Escombros, Jugador,
    Alianza): no se revela ningún dato.
  • Clic en la imagen = sondear la posición (envía sondas de espionaje).
- **👁️ Sondeo de posiciones libres con informe de espionaje**
  • El informe muestra DIÁMETRO, CAMPOS y TEMPERATURA del planeta potencial
    (datos deterministas por coordenada: todos los jugadores ven lo mismo).
  • Sirve para decidir ANTES de colonizar y evitar colonizar planetas con pocos
    campos para luego eliminarlos.
- **🎖 Oficial NUEVO: Cartógrafo (620)**
  • Requisitos: Tecnología de espionaje nivel 10 + oficial Espía (610) nivel 1.
  • Coste: 1.000 MO · nivel máximo 1 · bono +35% poder de espionaje.
  • SOLO con el Cartógrafo contratado se puede sondear posiciones sin colonizar
    (controlado en el servidor; sin él, el botón muestra un candado).
  • Incluye imagen nueva (styles/theme/gow/gebaeude/620.jpg) y textos en español.
  
### AstroIO Beta v2.4.27 — 02.12.2026
- **🛠️ FIX: Multi-Expediciones vuelve a funcionar con VIP activo**
Se corrige el bloqueo del sistema de Herramientas de Flota → Multi-Expediciones.
• La página hacía su propia consulta VIP sin filtrar `vip_active = 1` ni ordenar por `vip_end`:
  leía la fila más antigua de `users_vip` y bloqueaba a jugadores con VIP comprado y activo.
• Ahora se usa `VIPHelper::isVIP()`, la misma consulta correcta que usa el resto del juego.
• Con VIP activo → el módulo se abre y permite enviar expediciones; sin VIP → sigue bloqueado.
• Se carga `VIPHelper.class.php` en FleetTools, por lo que los slots de expedición
  vuelven a incluir el bonus VIP (+1 Semanal/Quincenal, +2 Mensual).
- **🔒 NUEVO: CAPTCHA de imagen propio del juego (sin servicios externos)**
Nuevo sistema antibots generado por el propio servidor, alternativa a Cloudflare Turnstile.
• Se elige en Panel Admin → Configuración básica, junto al bloque de Turnstile:
  "Tipo de CAPTCHA: Cloudflare Turnstile / Imagen propia (del juego)".
• El Turnstile queda intacto y por defecto se mantiene el comportamiento actual.
• La imagen se genera con GD de PHP (5 caracteres, distorsión, líneas y ruido).
• El código viaja cifrado y firmado (HMAC) en un token con caducidad de 10 minutos;
  nunca se muestra en el HTML y no depende de sesiones ni de tablas nuevas.
• Aplicado a LOGIN, REGISTRO y RECUPERAR CONTRASEÑA, con botón para refrescar el código.
• Recuperar contraseña dejaba de funcionar con Turnstile activo (usaba el viejo
  Google reCAPTCHA): ahora los tres formularios usan el mismo sistema unificado.
- **📋 Requisito mínimo en el servidor**
• Extensión GD de PHP activa (estándar en la mayoría de hostings) solo si se
  elige "Imagen propia". El Turnstile no necesita nada nuevo.
  
### AstroIO v2.4.26 — 01.12.2026 — Rediseño completo de Mejoras: 10 ranuras, Stock nuevo y venta libre
- **🧩 10 ranuras de equipación (antes 4)**
  <br>• Cada nave y defensa ahora tiene 10 ranuras (Slots) para equipar mejoras.
  <br>• Las bonificaciones se aplican igual en combate y flotas: cualquier mejora de las 10 ranuras cuenta.
- **🖼️ Interfaz nueva (estilo Slots / Stock de Mejoras)**
  <br>• Panel superior con la imagen de la unidad, fuego rápido contra/de otras unidades y estadísticas
  (Puntos de Estructura, Poder de ataque, Integridad del Escudo, Capacidad de carga, Velocidad base,
  Consumo de combustible) con el nombre del propulsor, como en la foto de referencia.
  <br>• Fila de 10 Slots con insignia de nivel en romanos; clic en ranura vacía para instalar, clic en
  ranura ocupada para gestionar la mejora.
  <br>• Sección "Stock de Mejoras" con cuadrícula de 30 espacios y botón DESINSTALAR TODO (vuelve todas
  las mejoras al Stock conservando la durabilidad).
  <br>• Botones COMPRAR y VENDER siempre visibles en la barra del Stock; popups con las acciones de cada mejora.
- **🧤 Desequipar conserva la durabilidad y permite re-equipar**
  <br>• Al desequipar, la mejora vuelve al Stock SIN penalización (antes quedaba "penalizada" y vendía al 20%).
  <br>• La mejora desequipada conserva su nivel y se puede equipar de nuevo en cualquier momento.
  <br>• Al reemplazar una mejora por una superior en la misma ranura, la anterior YA NO se destruye: vuelve al Stock.
- **💰 Vender libre (Comprar y Vender)**
  <br>• El precio de venta es el 40% del precio de compra SIEMPRE: da igual si la mejora está equipada o desequipada.
  <br>• Se puede vender una mejora directamente estando equipada: se desequipa sola de la ranura (botón preferente en el popup
  y sección "Equipadas" en la pestaña Vender).
  <br>• La pestaña Comprar y la pestaña Vender se rediseñan con el mismo estilo nuevo.

### AstroIO v2.4.22 — 30.11.2026 — Rifas con premios visibles y Mejoras con imágenes
- **🎰 Sistema de Rifas: premios visibles SIN comprar el boleto**
  <br>• La lista de rifas (jugador) ahora muestra TODOS los premios por lugar (L1, L2, L3...)
  con la insignia "N lugares con premio". Antes solo se veía el primer premio.
  <br>• El widget de resumen (Resumen/Overview) muestra el mismo detalle completo.
  <br>• El detalle de cada rifa y el sorteo por lugares ya existentes se mantienen.
- **🎰 Admin: DOS modos de premios al crear una rifa**
  <br>• **Varios regalos (premio por lugar):** lista de regalos; cada lugar recibe el suyo
  (1º → regalo 1, 2º → regalo 2...). Permite varios premios con el mismo lugar.
  <br>• **Un regalo específico:** un único regalo que reciben TODOS los ganadores,
  según la "cantidad de lugares con premio" (1 a 20).
  <br>• El nº de lugares ganadores se sincroniza automáticamente con los premios definidos.
- **🔧 Sistema de Mejoras: imagen para cada mejora (estilo del proyecto)**
  <br>• 38 imágenes SVG nuevas (37 cadenas + genérica) en `styles/images/improvements/`.
  <br>• Insignia de nivel en números romanos (I-XV) sobre cada imagen, en ranuras,
  Stock de Mejoras, tienda y venta — estilo "ficha de componente".
  <br>• El inventario ahora se titula "Stock de Mejoras" y los chips R1-R4 instalan la mejora.
- **🔧 Acceso a Mejoras desde Hangar y Defensa**
  <br>• Nueva cabecera en Hangar y Defensa con botón **Mejoras** al lado del botón **Planetario**.
  <br>• Cada nave/defensa conserva su botón MEJORA para abrir sus mejoras directas.

---

### AstroIO Beta v2.4.14 — 30.11.2026 — FIX Naves Huérfanas, FAQ y Insignia VIP
- **🚢 Corrección crítica: transportes que no entregaban la carga (naves huérfanas, 2ª fase)**
  El síntoma que reportaban los jugadores: las naves de transporte llegaban al planeta
  destino, se enviaban los mensajes de "flota ha llegado" (a veces repetidos), pero los
  recursos seguían como estaban: no se descargaban y las naves no regresaban nunca.
  Causa confirmada y probada: el mensaje de llegada se enviaba ANTES de descargar la
  carga, así que cualquier fallo en la descarga dejaba la flota atascada con los
  mensajes ya mandados (y el cron viejo relanzaba la llegada cada minuto: bucle de
  mensajes). Se reconstruyó `MissionCaseTransport::TargetEvent()`:
  <br>• Reclamo EXCLUSIVO de la entrega: solo el primer proceso que pasa
    `fleet_mess` de 0 a 1 descarga la carga — elimina dobles entregas y mensajes
    repetidos si web y cron procesan la flota a la vez.
  <br>• La carga se descarga PRIMERO; los mensajes de llegada se envían AL FINAL con
    las cantidades reales. Si la descarga falla, no hay mensaje falso y el
    auto-rescate devuelve la flota a casa con la carga a bordo (nada se pierde).
  <br>• `StoreGoodsToPlanet()`: columnas calificadas (`p.metal`, `u.darkmatter`,
    `p.norium`, `p.germanium`) para blindar el UPDATE multi-tabla.
  <br>• `class.FlyingFleetHandler.php`: CORREGIDO parse error fatal en las SQL del
    auto-rescate (faltaban las comillas de cierre) y el rescate ahora pone
    `fleet_mess = 1` (regreso real por ReturnEvent, antes quedaba como ataque).
  <br>• `includes/FleetHandler.php`: el `require` del motor ahora está dentro del
    try/catch (un archivo roto no tumba la página ni deja candados puestos).
  <br>• `cron.php`: auto-recuperación de EVENTOS PERDIDOS — si una flota vencida no
    tiene fila en `uni1_fleet_event` (se perdió al enviar), el evento se recrea
    solo y la flota se procesa en el siguiente tick.
  <br>• Nuevo `SQL-v2.4.14-REPARAR-NAVESHUERFANAS.sql` para sanear de una vez las
    flotas ya atascadas en el VPS (libera candados muertos y recrea eventos
    perdidos en uni1–uni5; respeta ADM_LOCK).
  <br>• Prueba de confirmación incluida (`sim_fleet_transport.py`): el escenario con
    el código viejo reproduce el bug exacto (mensajes repetidos, 0 entregas,
    flota atascada) y con el fix nuevo la flota entrega en destino, o vuelve a
    casa con la carga si algo falla.

- **📚 FAQ (Preguntas Frecuentes) completamente actualizada**
  La guía para jugadores nuevos estaba desactualizada respecto a todo lo añadido
  al proyecto. Ahora:
  <br>• Nuevo **Paso 4: guía de construcción paso a paso (1-40)** con el orden
    recomendado completo (solar, minas, deuterio, robots, laboratorio, hangar y
    las 2 primeras investigaciones), con las notas de energía de cada paso y
    consejos para completarla.
  <br>• 15 secciones avanzadas nuevas: Norium y Germanium, Mercado y Mercado
    Cruzado (con comisiones), Banco/Contenedores/Banco de Alianza, Comerciante
    de Recursos, Razas-Facciones-Árbol de Talentos, VIP Prime, Tienda NTX-20 y
    Pase de Batalla, Cueva Pirata/Mini Torneos/Lotería/Rifas, PvE (Imperio
    Caído, Torneo del Devorador, Crisis, Bastión Asediado), Asteroides, Clima y
    Boost de fin de semana, Guerra WAR y Arena PvP, Tareas/Referidos/Eventos,
    Mejoras de naves y defensas, y Galaxia 3D/APKs/Descargas.

- **🌟 Estadísticas: insignia VIP dorada en lugar de la estrella**
  En la tabla de puntuación, los jugadores con VIP activo ya no se marcan con la
  estrellita de texto (⭐): ahora llevan la **insignia VIP dorada** oficial
  (escudo con corona y alas azules, `styles/theme/gow/img/vip_badge.png`), con
  brillo animado, tooltip "Jugador VIP" y tamaño adaptado también al móvil.

- **🚑 Corrección crítica: naves huérfanas (flotas que nunca volvían a casa)**
  Las flotas quedaban volando para siempre con sus naves atrapadas cuando el motor
  de flotas fallaba a mitad de pasada. Causa: los candados de la tabla
  `uni1_fleet_event` quedaban "muertos" (puestos por un proceso que crasheó) y
  ninguna condición de reclamo podía tomarlos de nuevo.
  <br>• `cron.php`: la liberación de candados ahora está en un bloque `finally`
    y se ejecuta SIEMPRE, aunque el motor falle.
  <br>• `includes/FleetHandler.php`: ídem para la ruta web; además ahora se
    recuperan solos los candados muertos (evento vencido hace más de 600 s) y se
    respeta el candado `ADM_LOCK` que pone el administrador a mano.
  <br>• `class.FlyingFleetHandler.php`: blindaje por flota — el error de UNA flota
    ya no congela todo el lote; se registra en `cache/asteroid_error.log` y si la
    misma flota falla 3 veces recibe AUTO-RESCATE (regreso forzado a casa, mismo
    mecanismo que el botón "Desbloquear" del admin), con contador en
    `cache/fleet_rescue.json`.
  <br>• Las flotas atascadas actuales se recuperan solas con el fix + el SQL de
    reparación incluido (ver el punto de transportes más arriba).

- **🔐 Cloudflare Turnstile: página de Recuperar Contraseña migrada**
  La página "Recuperar contraseña" seguía validando con el reCAPTCHA viejo de
  Google usando la clave de Cloudflare: con el captcha activado la recuperación
  fallaba SIEMPRE.
  <br>• Migrada al mismo Turnstile que login y registro (widget + siteverify).
  <br>• Revisión general: login, registro y panel admin están correctos.

- **🖥️ Login: presentación bajo el panel de estado + última noticia**
  La tarjeta de presentación (descripción + botones de registro e imágenes)
  ahora sale directamente debajo del panel de estado del servidor, y su lugar
  lo ocupa una tarjeta con la ÚLTIMA NOTICIA publicada en el juego (título,
  fecha/autor, texto y botón para ver todas las noticias).
  <br>• Si no hay noticias publicadas muestra un mensaje elegante.

- **🧬 Raza y Facción: la página de cuentas nuevas ahora es idéntica al estilo del juego**
  La página `game.php?page=racefaction` (que se ve al crear una cuenta nueva)
  usaba un CSS propio incompleto: imágenes gigantes sin marco y tarjetas de
  facciones sin bonos (usaba campos que no existen en la tabla de facciones).
  <br>• Reconstruida con el mismo estilo exacto de las páginas de Raza y de
    Facción del juego (tarjetas glass, bonos correctos, estado actual).
  <br>• La primera elección sigue siendo gratuita; el flujo de confirmación no cambia.

### AstroIO Beta v2.4.13 — 28.11.2026
- **🌌 Ítems de Galaxia en 3D — 🚧 EN DESARROLLO**
  Implementación inicial del sistema de ítems de galaxia con renderizado 3D.
  <br>• Actualmente en fase de pruebas internas.
  <br>• Visible para testing, sujeto a cambios de diseño y rendimiento.
  <br>• No afecta al sistema de galaxia 2D existente.

- **⛏️ Corrección: Producción de Minas Nuevas (Norium / Germanium)**
  Se corrige el cálculo de producción por hora de la Mina de Norio (7) y la Mina de Germanio (17).
  <br>• Se corrige el consumo de energía de ambas minas.
  <br>• Se corrige la producción por hora mostrada en la página de Recursos.
  <br>• Se asegura que los valores aparezcan correctamente en el overview y en la economía del juego.

- **🔢 Corrección: Sistema de Base Floats con Recursos Nuevos**
  Se corrige el manejo de números flotantes en las operaciones con Norium (932) y Germanio (933) para evitar pérdidas de precisión en producción, almacenamiento y comercio.

- **📊 Corrección: Reportes de Batalla y Espionaje**
  Se corrigen los reportes para incluir correctamente Norium y Germanio en el botín y en los informes de espionaje.
  <br>• Los reportes de batalla muestran el botín de los nuevos recursos.
  <br>• Los reportes de espionaje muestran las cantidades de Norium y Germanio del objetivo.

- **🎭 Nuevo Sistema de Talentos y Razas — 🚧 EN DESARROLLO**
  Se implementa el sistema de talentos vinculado a razas.
  <br>• Árbol de talentos por raza con bonos únicos.
  <br>• Interfaz renovada del sistema de talentado de alianza.
  <br>• Compatible con el sistema de razas y facciones existente (v2.1).

- **📦 Ampliación del Pool de Recompensas de Contenedores**
  Los contenedores ahora pueden entregar Norium y Germanio al abrirse.
  <br>• Añadidos al pool de recompensas con peso bajo (menos frecuentes que metal/cristal).
  <br>• Configurables desde el panel admin.
  <br>• El drop de contenedores en expediciones no cambia.

- **🎟️ Ampliación de Recompensas del Pase de Batalla**
  El Pase de Batalla ahora puede entregar Norium, Germanio, las 10 naves nuevas (228–237) y las 7 defensas nuevas (416–422).
  <br>• La validación de requisitos existente se mantiene intacta: si el jugador no cumple los requisitos de una nave o defensa, no se le entrega.
  <br>• En caso de no cumplir requisitos, [ELEGIR: se entrega compensación en recursos / queda como recompensa pendiente].

- **🏦 Banco de Alianza — Norium y Germanio (verificación)**
  Se verifica y completa la integración de Norium y Germanio en el banco de alianza.
  <br>• Depósito y retiro funcional para ambos recursos.
  <br>• Límite diario global del líder aplicado también a los nuevos recursos.
  <br>• Historial de transacciones actualizado.

- **🖥️ Corrección Visual: Columna de Porcentaje en Recursos**
  Se ensancha la columna del porcentaje en la tabla de recursos para evitar que el texto quede cortado.
  <br>• Ajuste solo CSS, sin cambios en datos ni lógica.

- **🪨 Nuevo Evento: Asteroide Gigante Automático**
  Aparece un debris field especial automáticamente cada 16 días.
  <br>• Dura 7 días en el mapa (configurable).
  <br>• Solo reciclaje; bonus del +50% y drop raro al 25%.
  <br>• Desactivable con `$config->evt1_enabled`.

- **⚔️ Nuevo Evento: Sistema PVE — Asteroide con Flota NPC**
  Aparece en galaxias PVE designadas cada 3 días (configurable).
  <br>• 3 asteroides simultáneos, duración 48h.
  <br>• Requiere destruir flota NPC y luego reciclar.
  <br>• Bonus del +100% y drop garantizado.
  <br>• Desactivable con `$config->evt2_enabled`.
  
### AstroIO v2.4.8 — 26.11.2026
- **🎄 Minijuego de Navidad con los recursos nuevos**
  El minijuego "Memoria Navideña" ahora tiene 10 parejas de cartas.
  <br>• Nuevas cartas de Norio (barril) y Germanio (diamante) con estilo navideño.
  <br>• Nuevos premios: Norio y Germanio proporcionales a la producción del planeta (como metal y cristal).
  <br>• Si el universo no tiene la expansión, el premio se sustituye por Metal/Cristal.
  <br>• Contador de parejas actualizado a /10.

- **🚀 Transporte de Norio/Germanio arreglado**
  La pantalla de envío de flota (paso 2) ahora muestra las casillas de Norio y Germanio.
  <br>• Botón MAX y contador de espacio restante incluyen los recursos nuevos.
  <br>• La flota lleva los recursos nuevos y llegan al planeta destino (requiere migration_17.sql).
  <br>• Se descuentan del planeta origen al enviar.
  <br>• Se añade la migración migration_18.sql (VERSION 2.4.13).

### AstroIO Beta v2.4.1 — 24.11.2026

**Versión actual de AstroIO**
- **💬 Actualización del Chat Global**
  Se reemplaza el antiguo emoji de la burbuja del chat por el icono oficial del tema GoW para una mejor integración visual.

- **☢️ Corrección de Misiles**
  Se corrigen los requisitos de Norium para los misiles especiales.
  <br>• Misil de Intercepción e Interplanetario ya no requieren Norium.
  <br>• Misil Antimateria e Interceptor Avanzado ahora requieren Norium.
  <br>• Se añade la migración migration_12.sql para corregir instalaciones existentes.

- **🌎 Banderas de País**
  Las estadísticas ahora muestran la bandera del país del jugador.
  <br>• Las imágenes se cargan localmente desde el servidor.
  <br>• Los jugadores pueden seleccionar su país desde Ajustes.

- **📱 Aplicación Oficial AstroIO para Android**
  Se incorpora el proyecto Android oficial del juego.
  <br>• Actualización automática integrada.
  <br>• Verificación de integridad de las actualizaciones.
  <br>• Medidas adicionales de protección y seguridad.

- **🛠️ Mejoras Generales**
  <br>• Optimización de recursos y rendimiento.
  <br>• Ajustes de estabilidad y compatibilidad para futuras expansiones.

- **📝 Nota Importante**
  <br>• Tras actualizar o ejecutar las migraciones SQL, es recomendable limpiar la carpeta cache/ para aplicar correctamente todos los cambios.
  
### AstroIO Beta v2.4.0 — 23.11.2026
-🚀 ** GRAN EXPANSIÓN: RECURSOS NORIUM & GERMANIUM + 10 NAVES + 7 DEFENSAS NUEVAS ** ✅ DISPONIBLE

  La expansión más grande del servidor hasta la fecha, basada en el plan de trabajo aprobado (Plan de Trabajo — Expansión de AstroIO v1.1). Dos recursos planetarios nuevos inspirados en xNova Revolution 5.8/5.9, con mina, almacén, técnicas de procesado, comercio con tasas asimétricas y presencia en todo el sistema económico.

  • 🪐 ** Nuevos Recursos Planetarios:**
    - ⛏️ ** Norium (932)** → Mina de Norio (edificio 7, coste base 500 metal + 150 cristal, factor 1.5), Almacén de Norio (25) y Tecnología de Procesado de Norium (134, +2% producción por nivel). Es el recurso de la guerra: naves capitales y superarmas. Fórmula: 15 × nivel × 1.1^nivel.
    - 💎 ** Germanium (933)** → Mina de Germanio (17, base 10 × nivel × 1.1^nivel: más escaso que el cristal), Almacén de Germanio (26) y Tecnología de Procesado de Germanium (135, +2% por nivel). Es el recurso de la tecnología y la defensa.
    - Ambos recursos comienzan en 0 para todas las cuentas existentes (retrocompatible) y se muestran en la economía del juego con su propio tope de almacén y producción por hora.

  • 🛒 ** Comerciante de Recursos (módulo 62) — Norium y Germanio integrados:**
    - Nuevas pestañas de compra y venta con tasas asimétricas del plan: comprar 1 Norium = 4.000 metal (o 2.000 cristal); vender 1 Norium = 1.000 metal (500 cristal). Germanio: comprar con 6.000 metal / 3.000 cristal; vender por 1.500 metal / 800 cristal.
    - Regla de diseño del mercader original respetada: comprar SIEMPRE más caro que vender.
    - Límite diario anti-arbitraje: 50.000 Norium/día y 30.000 Germanio/día por jugador, con registro en la nueva tabla trader_daily.
    - El fee del comerciante se mantiene en MO / NTX-20 (doble riel QvaPay) y el bonus del Oficial Comerciante sigue aplicando.

  • 🤝 ** Mercado Jugador a Jugador (módulo 45):**
    - Norium y Germanio ya se pueden publicar como anuncios de venta y como buy orders, con sus iconos propios y saldos validados.

  • 🏦 ** Banco de Alianza (módulo 60):**
    - Nuevas columnas en el pozo de la alianza: los miembros ya pueden depositar y retirar Norium y Germanio igual que metal, cristal y deuterio.

  • 🚀 ** 10 Naves Nuevas (IDs 228-237):**
    - Cazador Furtivo (228), Fragata de Plasma (229), Crucero Blindado (230), Nodriza Ligera (231), Acorazado de Norio (232, consume 1.500 Norium), Portaestaciones (233, consume 8.000 Germanio), ** Taladrador de Norio (234)**, Corbeta del Destructor (235), Fragata del General (236, 3.000 Norium + 2.000 Germanio) y Dreadnought del Emperador (237, 2.000.000 Norium + 500.000 Germanio — endgame supremo).
    - Desbloqueos: 6 naves por investigaciones (Impulsor, Armas, Plasma, Blindaje, Computación, Hiperespacio) y 4 por oficiales (Comandante 611 n.2, Destructor 612 n.1, General 613 n.2, Emperador 615 n.1), todo vía uni1_vars_requriements.
    - ⚙️ ** Taladrador de Norio:** cada nave suma +0.02% de producción de TODOS los recursos del planeta, con límite estricto de 4 naves por nivel de la Mina de Norio (validado en el astillero, contando lo ya construido y lo encolado).
    - Fuego rápido nuevo: Dreadnought 5× contra Estrella de la Muerte y 3× contra Star Crasher; Fragata del General 4× cazadores / 3× cruceros; Corbeta del Destructor 6× sondas / 3× cazadores; Acorazado de Norio 3× bombarderos.

  • 🛡️ ** 7 Defensas Nuevas (IDs 416-422):**
    - Cañón de Plasma Pesado (416), Torre de Iones Avanzada (417), Red Antimisiles Orbital (418), Escudo Planetario (419, consume 12.000 Germanio), Cañón Gravitónico Mejorado (420, 20.000 Norium), Torre del Defensor (421) y Bastión del Búnker (422, 5.000 Norium + 3.000 Germanio).
    - Desbloqueos: 5 por investigaciones (Plasma, Iones, Blindaje+Silo, Escudo, Investigación 199) y 2 por oficiales (Defensor 608 n.3 y Búnker 609 n.1).

  • ⚖️ ** Reestructuración de Balance (8 ajustes sobre el roster real):**
    - Acorazado (215): ataque 700 → 1.400 (6.5 → 13.0 atk/k) · Elite Battleship (223): 1.000 → 2.000 · Heavy Frigate (224): 1.100 → 2.600 · Lune Noir (216): 150.000 → 180.000.
    - Deflector Shield (415): escudo 200.000 → 1.200.000 y coste rebajado (3.5 → 40 esc/k) · Buster Canyon (406): 3.000 → 5.000 · Graviton Canyon (410): 500.000 → 900.000 · Planet Protector (409): 1.000.000 → 1.500.000.
    - La prima endgame (218/221/222) se mantiene intacta; todas las naves de combate mid-game quedan en banda 12-15 atk/k.

  • 💰 ** Costes nuevos sobre elementos existentes** (demanda real desde el día 1): Crucero, Nave de Batalla, Reciclador, Bombardero, Satélite Solar, Destructor, Estrella de la Muerte, Star Crasher, Giga Reciclador, Gauss, Iones, Buster y Estación Orbital ahora consumen Norium; Portaaviones, Deflector, Planet Protector, Sonda, Transportador y las investigaciones de Espionaje, Computación e Hiperespacio consumen Germanio.

  • 🖼️ ** Imágenes nuevas (37):** ilustraciones para las 6 razas y 6 facciones (nuevo sistema de imágenes con columnas race_img/faction_img en la página de elección), 23 elementos nuevos del juego y 2 iconos de recursos para el mercado. Mapa completo ID → ubicación en docs/imagenes_v2.4.0.md.

  • 🌐 ** Idiomas:** entradas completas en español e inglés (nombres, nombres cortos, descripciones cortas y largas) para los 23 elementos nuevos.

  • 🗄️ ** Migración:** install/migrations/migration_10.sql (columnas de recursos, edificios, técnicas, naves, defensas, requisitos, fuego rápido, banco de alianza, razas/facciones y trader_daily). ⚠️ Tras aplicarla es OBLIGATORIO reconstruir la caché de variables desde el panel de administración.

  • ⚙️ ** Estado:** Implementado y verificado estáticamente (SQL validado, pagos y tasas comprobados). Las pruebas de combate con el motor real y el checklist del capítulo 9 del plan se ejecutan en universo de pruebas antes del despliegue en producción.


### AstroIO Beta v2.3.5 — 19.11.2026
-🚧 Avances en Desarrollo de AstroIO
  
  • 👨‍🚀 ** Nuevo Sistema de Oficiales:** Hemos comenzado la implementación de un nuevo Sistema de Oficiales, diseñado para integrarse con futuras mecánicas del juego y ofrecer nuevas formas de progresión para todos los jugadores.
    - 🌦️ ** Sistema de Clima Ampliado** → También estamos desarrollando una nueva expansión para el Sistema de Clima, incorporando nuevas características y eventos que tendrán impacto directo en la experiencia de juego.

  • 🚀 ** Nuevas Naves en Desarrollo:** Además, se encuentran en desarrollo tres nuevas naves:
    - 📦 1 nave de carga.
    - ⚔️ 2 nuevas naves de combate.
    Estas unidades estarán vinculadas al progreso de un nuevo oficial que actualmente se encuentra en fase de desarrollo e implementación.

-⚙️ Estado Actual

  • Todos estos sistemas continúan en desarrollo activo y aún pueden sufrir cambios, ajustes de balance y mejoras antes de su lanzamiento oficial.
  
  • Agradecemos vuestra paciencia y apoyo mientras seguimos trabajando para ofrecer una experiencia cada vez más completa y divertida dentro de AstroIO.

        
### AstroIO Beta v2.3.4 — 17.11.2026
- **🏆 Expansión del Sistema de Logros (Oficiales) — ✅ DISPONIBLE**
  Se ha ampliado el Sistema de Logros actual para incluir una nueva categoría basada en el progreso de los Oficiales. Ahora los jugadores recibirán recompensas adicionales de Materia Oscura al mejorar sus oficiales, igual que ocurría con edificios e investigaciones.
  
  • 🪐 **Nuevas cadenas añadidas:** Se añaden 5 cadenas de 10 niveles cada una, sumando **50 logros nuevos** al juego (Total general: 170 logros).
    - 🪐 **Geólogo Supremo** → Progresión del Nv.2 al Nv.20.
    - 🧭 **Almirante Supremo** → Progresión del Nv.2 al Nv.20.
    - ⚙️ **Ingeniero Maestro** → Progresión del Nv.1 al Nv.10.
    - 🧬 **Tecnócrata Legendario** → Progresión del Nv.1 al Nv.10.
    - 👑 **Consejo Imperial** → Logro especial que requiere combinar los oficiales anteriores.
  
  • 💎 **Recompensas:** Cada nivel superado otorga entre **100 MO y 550 MO**. Completar una cadena entera otorga **3.250 MO**.
  
  • ⚙️ **Mecánica de verificación:** El sistema funciona automáticamente. Al subir el nivel del oficial requerido, el logro se marca como completado y aparece el botón "Reclamar logro".
  
  • 👑 **Detalle del Consejo Imperial:** La interfaz ahora muestra los requisitos exactos de forma dinámica (Ej: *"Geo 2 + Alm 2"* o *"Geo 20 + Alm 20 + Ing 10 + Tec 10"*), permitiendo saber qué oficiales subir para desbloquear el siguiente nivel.
  
  • 🔄 **Progresión continua:** Al reclamar un logro, se desbloquea automáticamente el siguiente nivel de la cadena.

- **🛠️ Correcciones y mejoras generales**
  Se han aplicado ajustes de estabilidad y actualizaciones técnicas para soportar la nueva expansión de logros.
  
  • 🗄️ **Base de Datos:** Se ha modificado el `ENUM` de la tabla `uni1_achievements_catalog` para aceptar los nuevos tipos de requisito `officier` y `officier_all`.
  
  • 🧠 **Backend:** Actualización en `AchievementHelper.class.php` para la lectura dinámica de las columnas de oficiales (`rpg_geologue`, `rpg_amiral`, etc.) en la tabla de usuarios, y cálculo de la lógica combinada para el Consejo Imperial.
  
  • 🎨 **UI:** Renderizado automático de las 17 cadenas en el panel de logros, con textos de requisitos actualizados para los oficiales.

- **📝 Notas de la versión**
  • Esta actualización es **100% compatible** con el progreso actual. Si ya tienes oficiales subidos de nivel, es muy probable que tengas varias recompensas esperando en la pestaña de **Logros**.
  • Si detectas algún comportamiento extraño (logro que no se desbloquea a pesar de tener el nivel de oficial requerido), por favor repórtalo por el sistema de **🐛 Bugs** del juego indicando:
    - ID de jugador
    - Nombre del logro afectado
    - Captura de tu nivel de oficial actual
  • El **Mercado Negro de Colonias** y el **Sistema de Clima** de la versión 2.3.3 continúan estables y sin cambios.
  
### AstroIO Beta v2.3.3 — 16.11.2026
- **🏴‍☠️ Mercado Negro de Colonias — 🚧 EN DESARROLLO**
  Nueva pestaña dentro del Mercado que permitirá comprar y vender **colonias completas** entre jugadores por NTX-20. Actualmente en fase de pruebas internas — **visible para todos, pero puede sufrir cambios o reinicios antes del lanzamiento oficial**.
  
  • 🪐 **Solo colonias:** El **planeta principal NUNCA se puede vender**. Solo se pueden listar las colonias del jugador.
  
  • 📦 **Se vende TODO:** Al comprar una colonia, el comprador recibe **edificios, defensas, naves y recursos** tal como estaban. No hay pérdida de contenido.
  
  • 💰 **Pago en NTX-20:** El comprador paga en NTX-20 al vendedor. El sistema descuenta automáticamente la comisión del **5% normal / 3% VIP** al vendedor al concretarse la venta.
  
  • 🔒 **Validaciones automáticas:**
    - ❌ No se puede vender si hay **flotas en vuelo** o **estacionadas** en la colonia.
    - ❌ No se puede comprar tu **propia colonia**.
    - ❌ No se puede comprar si ya tienes el **máximo de planetas** (10).
    - ❌ No se puede vender en **modo vacaciones**.
  
  • 📊 **Preview antes de comprar:** El comprador puede ver un desplegable con los recursos, naves y defensas que incluye la colonia antes de confirmar la compra.
  
  • 🎨 **Interfaz integrada:** La pestaña aparece dentro del Market con acento dorado-pirata. El formulario de publicación, la tabla "Mis colonias en venta" y el grid "Colonias disponibles" usan el mismo estilo glassmorphism del resto del mercado.
  
  • ⚠️ **Aviso de desarrollo:** Esta funcionalidad está en **fase beta**. Se recomienda probar con precaución. Los listados activos y las ventas realizadas durante el período de pruebas **se conservarán**, pero la interfaz puede cambiar en próximas versiones.

- **🌦️ Sistema de Clima — ✅ DISPONIBLE**
  Ya está **totalmente funcional** el sistema climático global que afecta la producción de recursos y las operaciones de los jugadores.
  
  • ☀️ **Factores climáticos activos:** Cada planeta tiene un clima asignado que modifica su producción (positiva o negativamente).
  
  • 🎁 **Cofres Climáticos disponibles:** Ya se pueden obtener y usar los 3 cofres climáticos:
    - 🟢 **Cofre Climático Menor** → Reduce a la mitad los factores negativos del clima.
    - 🔵 **Cofre Climático Mayor** → Neutraliza todos los factores negativos del clima.
    - 🟣 **Cofre Climático Dominio** → Convierte los negativos en positivos.
  
  • 🛒 **Compra y venta en el Mercado:** Los cofres climáticos ya aparecen en el mercado dentro de la categoría **📦 Cofres**, tanto para **vender** como para **comprar**.
  
  • 🎲 **Drops en expediciones:** Además, los cofres climáticos pueden obtenerse como recompensa aleatoria en las misiones de expedición.
  
  • 🧪 **Accesible desde el menú:** Consulta el estado climático de tus planetas desde el panel de información del planeta.

- **🛠️ Correcciones y mejoras generales**
  Se han aplicado ajustes de estabilidad y limpieza en varios módulos del servidor.
  
  • 🧹 **Market:** Limpieza interna del sistema de ofertas y optimización de las consultas SQL del mercado para mejorar el rendimiento con muchas ofertas activas.
  
  • 🔒 **Seguridad:** Se ha revisado el control de acceso a las pestañas del Market. El Mercado Negro respeta el sistema de permisos y módulos activos del servidor.
  
  • 📝 **Log de auditoría NTX-20:** Las compras y ventas de colonias quedan registradas en el log de NTX-20 (`uni1_ntx20_log`) con el tipo correspondiente, permitiendo al admin auditar todas las transacciones.
  
  • 🎨 **UI:** Ajustes menores de estilos en la pestaña Colonias para que se adapte correctamente en móvil.

- **📝 Notas de la versión**
  • El **Mercado Negro de Colonias** se libera en **fase de pruebas** para que la comunidad pueda probarlo y reportar bugs antes del lanzamiento oficial.
  • Si detectas algún comportamiento extraño (colonia que no se transfiere, saldo que no cuadra, error al comprar), por favor repórtalo por el sistema de **🐛 Bugs** del juego indicando:
    - ID de la colonia o coordenadas
    - Captura del mensaje de error
    - Cuenta afectada
  • El sistema de **Clima** ya está estable y no sufrirá cambios disruptivos en próximas actualizaciones.
  
### _AstroIO Beta v2.3.2 — 08.11.2026_
- **🛡️ Límite Estricto de Miembros en Alianzas (Máximo 7)**
  Se ha implementado una restricción global para que ninguna alianza pueda superar los 7 miembros.
  
  • ⚙️ **Validación Backend:** El servidor rechaza automáticamente cualquier intento de enviar o aceptar una solicitud si la alianza ya está llena (incluso si se intenta hacer por URL).
  
  • 🎨 **Indicadores Visuales:** Se ha añadido el texto en rojo **(LLENA)** y contadores (ej: 7 / 7) en el buscador de alianzas, perfil de la alianza, lista de miembros y página principal.
  
  • 🚫 **Bloqueo de Formularios:** Si la alianza está llena, los formularios de solicitud y los botones de "Aceptar" en el panel de administración se desactivan u ocultan automáticamente.
  
  • 🔒 **Panel de Líder:** El campo para modificar el límite de miembros ahora es de solo lectura, forzando el valor a 7 de forma permanente.

- **🚫 Parches de Seguridad: Bloqueo Global de MOPs por URL**
  Se ha añadido una capa de seguridad en el enrutador principal para evitar el acceso a módulos desactivados.
  
  • 🔒 **Protección Total:** Si un administrador desactiva un módulo desde el panel (ej: Pase de Batalla, Mercado, Topo), los jugadores ya **no pueden acceder escribiendo la URL directamente**. El sistema detecta que el módulo está apagado y frena la carga.
  
  • ⚠️ **Nueva Interfaz Global de Errores:** Se ha rediseñado por completo la plantilla de errores (`error.default.tpl`). Ahora todos los errores (falta de recursos, módulos desactivados, etc.) muestran una ventana con estilo Glassmorphism, bordes cyan, el icono "⚠️ AVISO DEL SISTEMA" y un botón "Volver" centrado.

- **🛠️ Corrección de Errores en Módulos del Servidor**
  Se han solucionado errores lógicos y visuales para estabilizar el servidor.
  
  • 🎖️ **Menú MOP (Oficiales):** El botón ahora desaparece correctamente si se desactiva el módulo de Oficiales.
  
  • 🚀 **Menú MOP (Flota):** Se ha corregido la dependencia del botón. Ahora depende de su propio módulo (`MODULE_FLEET_TABLE`) y no del módulo del Comerciante.
  
  • 🧹 **FleetTools:** Se ha reajustado el módulo centralizado de herramientas de flota para asegurar que el cálculo de tiempo, capacidad de carga y consumo de deuterio sean exactos.

- **🎄 Implementación del Minijuego "Memoria Navideña"**
  Nuevo minijuego de memoria con temática navideña (accesible desde el menú MOP).
  
  • 🃏 **Mecánica:** 16 cartas (8 parejas) para encontrar antes de que termine el tiempo de 60 segundos.
  
  • 🎁 **Recompensas Dinámicas:** Al encontrar una pareja, se obtienen recompensas al instante: 1 hora de producción de recursos (Metal, Cristal o Deuterio), naves, defensas, Materia Oscura o Cofres Genéricos.
  
  • ⏱️ **Cooldown:** 5 horas de espera entre partidas.
  
  • 🔒 **Anti-Cheat:** Validación estricta de tiempo en el servidor y sistema de tokens para evitar trampas.
  
### _AstroIO Beta v2.3.1 — 07.11.2026_
- **🌦️ Implementación del Sistema de Clima de Combate (En desarrollo — Aún no disponible en el servidor)**
  Se añade una nueva capa táctica al juego que afecta exclusivamente a los combates PvP (no altera la economía, el PvE ni los misiles interplanetarios).
  
  • 🌦️ **14 Climas Únicos:** El universo cuenta ahora con 14 condiciones climáticas divididas en 3 categorías (Suaves, Medios y Raros). Cada clima modifica 4 factores clave en combate: Ataque, Defensa, Bajas y Botín.
  
  • ⏰ **Rotación y Predicción:** El clima de cada planeta y luna rota automáticamente todos los días a las 03:00 UTC. Además, a las 21:00 UTC se revela la predicción del clima para el día siguiente, permitiendo a los jugadores planificar sus estrategias con 6 horas de antelación.
  
  • ⚔️ **Fijación en Combate:** Para evitar abusos, el clima se congela en el momento exacto en que se lanza la flota. No importa si el clima rota mientras la flota está en vuelo; la batalla se resolverá con el clima que había al momento del despegue.
  
  • 👁️ **Visibilidad Total (5 Sitios):** Los jugadores tienen información táctica en todo momento:
    - **Espionaje:** Muestra el clima actual y la predicción del objetivo.
    - **Pantalla de Ataque:** Avisa si el clima favorece al atacante o al defensor antes de enviar la flota.
    - **Vista de Galaxia:** Iconos visuales del clima junto a cada planeta/luna.
    - **Informe de Batalla:** Indica qué clima se aplicó durante el combate.
    - **Overview:** Muestra el clima del planeta y la luna propia, junto con avisos automáticos (ej: "Tu defensa está debilitada hoy, haz fleetsave").
  
  • 🔮 **Simulador de Batalla:** Se integra un selector de climas en el simulador para que los jugadores puedan probar sus flotas bajo cualquier condición climática antes de arriesgar sus naves.
  
  • 📊 **Impacto Táctico:** Los climas extremos son raros (ej: "Singularidad" tiene solo un 1% de probabilidad de aparecer y reduce el ataque y defensa en un 50%), mientras que los climas suaves dominan la mayor parte del tiempo, manteniendo el equilibrio del servidor.

- **🌐 Nueva Integración de Chat Global (Discord y Telegram)**
  Se ha implementado un puente de comunicación bidireccional para unificar a toda la comunidad de AstroIO sin importar dónde se conecten.
  
  • 💬 **Chat del Juego Vinculado:** El chat interno del juego ahora envía y recibe mensajes en tiempo real hacia el servidor oficial de **Discord** y el grupo de **Telegram**.
  
  • 🔄 **Sincronización Total:** Los mensajes enviados desde el juego aparecen automáticamente en Discord y Telegram, y los mensajes escritos en esas plataformas se reflejan en el chat del juego.
  
  • 🛡️ **Sistema Anti-Flood:** Todos los mensajes cuentan con protección anti-spam y validación de usuarios para mantener el chat limpio y seguro.

- **🏴‍☠️ Corrección del Minijuego "Ajedrez Pirata" (La Cueva Pirata)**
  Se han solucionado varios errores críticos que afectaban a la experiencia de juego en las partidas de ajedrez 1v1.
  
  • ♟️ **Validación de Movimientos:** Se ha corregido un fallo que permitía a los jugadores mover piezas que no estaban en su turno o realizar movimientos ilegales (como saltar piezas o mover el rey a una posición de jaque).
  
  • ⏱️ **Control de Tiempo (Timeout):** El reloj de 60 segundos por turno ahora funciona correctamente. Si un jugador no realiza su movimiento a tiempo, el sistema declara automáticamente al rival como ganador y le entrega el pozo.
  
  • 🏆 **Fin de la Partida:** Se ha arreglado el sistema de detección de final de partida para que reconozca correctamente el "Jaque Mate", las "Tablas" (empate) y la "Rendición", entregando o devolviendo las apuestas (NTX-20 o recursos) de forma segura y sin pérdidas.
  
  • 🎨 **Estabilidad del Tablero:** Se ha corregido un error visual que hacía que el tablero se congelara o las piezas desaparecieran al recibir una actualización del servidor.

- **🛠️ Corrección de Errores en FleetTools (Herramientas de Flota)**
  Se ha reajustado el módulo centralizado de herramientas de flota para garantizar su correcto funcionamiento y estabilidad.
  
  • 🚀 **Reunir Flotas:** Se ha corregido un error que impedía seleccionar correctamente las naves de otros planetas y enviarlas al planeta de origen. Ahora el cálculo de tiempo y consumo de deuterio se actualiza en tiempo real.
  
  • 📦 **Reunir Recursos:** Se ha solucionado un fallo en el cálculo de la capacidad de carga de las naves, asegurando que los recursos se transporten correctamente sin exceder los límites de la bodega.
  
  • 🔄 **Distribuir Recursos:** Se ha corregido un problema que hacía que el sistema no detectara correctamente los recursos disponibles al momento de distribuirlos entre planetas. Ahora la validación es exacta y el envío se realiza sin errores.

---

### _AstroIO Beta v2.3.0 — 06.11.2026_
- Implementación del Sistema de Clima de Combate (Desarrollo todavia no disponible servidor)
  *(Nota: Este sistema fue anunciado en la v2.3.0 y se ha pulido en la v2.3.1. Aún sigue en fase de pruebas y no está activo en el servidor).*

### _AstroIO Beta v2.2.5 — 28.10.2026_
- Implementación de La Cueva Pirata
- Implementación de nueva moneda UNTX-20
- Implementación de siseta de Descarga
- Implementación de Mini Torneos 
- Implementación del sistema Misison para Faciones 
- Correcion error misiles interplanetarios
- Correcion error misión asteroides
- Correcion error Base de la Flotas
- Correcion error contenedor

  • Se reajusta sitema dropeo de Contenedores

### _AstroIO Beta v2.2.4 — 18.10.2026_
- Implementación del nuevo Interfas Movil
- Correcion error sistema de evento

  • Se reajusta el sistema de roatcion de misión
- Correcion error Base de la Flota

  • Se coriege los errores sigeintes botones (🚀 Reunir Flotas 📦 Reunir Recursos 🔄 Distribuir Recursos 🌌 Multi-Expediciones)
- Correcion error Mercado

  • Se soluciona el problema a crear un venta con MO
  
  • Se reajusta el Interfas de los Recurso Metal, Crsiatal, Dulterio y Materia Oscura MO.

### _AstroIO Beta v2.2.3 — 14.10.2026_
- Correcion sisteama Colas

  • Se corrige que las colas de las Defensa son difernets al Hangar
- Correcion de la Informacion del sitema VIP 
- Correcion error siseta de vuelo 
- Correcion sistema Comercisnte 

  • Se reajusta los precios del intercambio de Recurso
- Implementación del nuevo Interfas sisetma de Mensaje
- Correcion Sistema Reportes de bug

  • Se soluciona el problema que provocaba que los reportes enviados llegaran como mensajes del jugador en lugar de aparecer correctamente como mensajes de sistema.
- Correcion sistema alianza

  • Los jugadores que se encuentren en la misma alianza no se peuden realizar atakes entre si

  ### _AstroIO Beta v2.2.2 — 13.10.2026_
- Correcion sisteama Planetario

  • Creacion de luna 
- Correcion Sistema de Mercado

  • Renovacion del sitema de venta
- Correcion Sistema de Pase de Batalla

  • Entrega de recompensas
- Correcion Sistema de Misiones

  • Sisteama de Ataque
  
  • Sisteama de Tiempo de Vuelo
  
### _AstroIO Beta v2.2.1 — 9.10.2026_
- Correcion Potenciadores 
- Correcion de error en los oficiales
- Implementación del Boost Fin de Semana 
- Correcion de error Sitema de Baneo
- Correcion de error Interfas Prinicpla 
  
  • Cambio de Nombre de Planeta
- Correcion de error Oficiles 
  
  • Sitema Tienda de Bonus
- Correcion de los precios del sistema Planetario
 
### _AstroIO Beta v2.2.0 — 8.10.2026_
- Correcion error Sistema PVP
- Correcion error Sistema Banco
- Se reajusata el Interfas del Juego
  
  • Interfas de Edificios 
  
  • Interfas de Defenzas 
  
  • Interfas de Investigaciones 
- Implementación del Sitema Planetario 
- Renovacion del Sistema Banco
- Se renoava los premios
  
  • Se renoava los premios Sistema Tareas ya no dan NTX-20 si no Materias Oscura 
  
  • Se renoava los premios Sistema PVE ya no dan NTX-20 si no Materias Oscura
  
  • Se renoava los premios Sistema PVE ya no dan NTX-20 si no Materias Oscura
- Se cambia el sistema de pago Materia Oscura - Tienda
- Implementación del Torneo del Devorador Estelar
- Renovacion del Sistema VIP

  • Se reajusata la cantidad VIP a 3 tipos 
  
  • Se reajusata el precios de los VIP
- Renovacion del sietema de recompenas PVE 
  
  • Se Implementan nuevos logros al sisteama PVE  
  
### _AstroIO Beta v2.1.105 — 5.10.2026_
- Correcion error creacion nueva alaianza 
- Correcion error MOP de Repores de Bugs
- Correcion error Mop de Rifas 
- Correcion error Gaalxia
- Correcion error Sietma Puttuacion
- Correcion error Interfas Movil
- Implementación del Sitema PVP 
- Implementación del Sitema Rotacion de Eventos 

### _AstroIO Beta v2.1.97 — 1.10.2026_
- Implementación del Sitema PVE

### _AstroIO Beta v2.1.80 — 28.09.2026_
- Nuevo módulo que permite a los miembros de una alianza depositar recursos en un **pozo común** y al líder (o tesorero designado) retirarlos para lo que la alianza necesite:
  
  • 💰 **Depositar Recursos:** Cualquier miembro puede aportar Metal, Cristal, Deuterio, MO o NTX-20 al banco de la alianza sin límite diario.
  
  • ⬆️ **Retirar Recursos:** Solo el líder y el tesorero designado pueden retirar fondos, con límite diario global configurable por el líder.
  
  • 📈 **Ampliar Banco:** Sube el nivel del banco (0 a 25) pagando NTX-20, ya sea del propio banco o de la cuenta personal del líder. Aumenta la capacidad por recurso.
  
  • ✨ **Bonuses Activos:** Cada 2 niveles se desbloquea un hito de bonus que el líder asigna libremente entre 📦 Producción, ⚔️ Ataque, 🛡️ Defensa o 🚀 Velocidad. Se aplican a **todos los miembros** de la alianza automáticamente.
  
  • 👤 **Tesorero Designado:** El líder puede nombrar un único tesorero con permiso de retiro, sin necesidad de tocar el sistema de rangos de 2Moons.
  
  • 📜 **Historial Completo:** Registro de todas las transacciones (depósitos, retiros, ampliaciones, cambios de bonus y tesorero) visible para todos los miembros.

- Implementación de 4 naves nuevas de élite
Se añaden 4 naves de alto nivel que amplían la progresión del juego
entre el Acorazado y el Avatar:

  • 🚀 Titán Estelar (221)
  
  • ⚔️ Coloso de Guerra (222)
  
  • 🛡️ Acorazado de Élite (223)
  
  • 🛡️ Fragata Pesada (224)

- Implementación de 4 defensas nuevas
Se añaden 4 sistemas defensivos que equilibran el combate planetario:

  • 🎯 Torreta de Riel (412)
  
  • ☢️ Cañón de Antimateria (413)
  
  • 🏰 Bastión Estelar (414)
  
  • 🛡️ Escudo Deflector (415)

  Nota: Por el momento estas naves y defensas solo están disponibles
  para el sistema de ataques normales. No se pueden vender en el Mercado
  Negro ni usar en otras funciones.

- Implementación de 2 misiles nuevos
Se añaden 2 sistemas de misiles que aumentan la estrategia del combate
planetario entre ataque y defensa:

  • ☢️ **Misil Antimateria (504)** — Ofensivo de élite
    Destruye 3 sistemas de defensa enemigos por unidad. Costo 40.000 M + 30.000 C + 20.000 D.
    Requisitos: Silo 8, Hangar 6, Motor Impulso 5, Propulsor Hiperespacial 3, Militar 12, Blindaje 10.
  
  • 🛡️ **Interceptor Avanzado (505)** — Defensivo de élite
    Destruye 3 misiles interplanetarios enemigos por unidad. Costo 20.000 M + 10.000 C + 8.000 D.
    Requisitos: Silo 6, Hangar 5, Blindaje 12, Militar 10, Iónica 5.

  Nota: Aumentan la estrategia al introducir la decisión "cantidad vs calidad"
  tanto en ataque como en defensa.

- Correcion de error Panel Admin (sistema de modulo activo y desactivar)
- Correcion de error en isModuleAvailable() — ahora respeta módulos desactivados sin excepción admin
- Redirección a Overview en game.php cuando un módulo está inactivo (en vez de página de error)
- Ampliación del sistema MOP: de 55 módulos a 63 módulos registrados
- Añadidos 8 módulos nuevos al panel admin: Razas, Facciones, Contenedores, Tareas, Guerra WAR, Banco de Alianza, FleetTools, Comerciante

### _AstroIO Beta v2.1.70 — 25.09.2026_
- Implemenatcion del sistema tares y logros (todo en mismo susmenus)
- Implementación de FleetTools (Herramientas de Flota)
   Nuevo módulo centralizado con 4 herramientas de flota en un solo
  lugar, accesible desde la tabla de flotas:

  • 🚀 Reunir Flotas: Envía todas las naves de tus otros planetas
    al planeta donde estás ubicado.
  
  • 📦 Reunir Recursos: Trae los recursos de tus otros planetas al
    planeta destino que elijas.
  
  • 🔄 Distribuir Recursos: Envía recursos desde el planeta actual
    hacia otros planetas, con misión de Transportar o Desplegar.
  
  • 🌌 Multi-Expediciones: Envía múltiples flotas a expedición con
    un solo clic. Requiere VIP activo.
  
  Todas las herramientas incluyen cálculo de tiempo, consumo de
  deuterio y alertas visuales en tiempo real.
- Correcion de error tabla de Puntuacion
- 🔔 Sistema de Alerta de Ataques Entrantes
- Reporte de Batalla Restilizado.
- Implemenatcion del sistema login por Discord.

### _AstroIO Beta v2.1.40 — 20.09.2026_
- Implemenatcion del sistema Rifas
- Implemenatcion del sistema Loteria 
- Correcion error sistema Reprotes de Bog (los auto mesnjes llegaban al Informacion de Espionaje y deveria ser Mensajes del Sistema)

### _AstroIO Beta v2.1.20 — 17.09.2026_
- Implemenatcion del sistema VIP
- Implemenatcion del sistema Mercado Negro 
- Implemenatcion del sistema Banco
- Implemenatcion del sistema Referido
- Correcion error sistema Expediciones
- Correcion error Rediseño sistema de Mensaje

### _AstroIO Beta v2.1 — 15.09.2026_
[Nuevo — Estilo visual AstroIO] :
- Rediseño completo del proyecto con estilo moderno
- Paleta: fondo azul noche (#0f1624 → #1a2332) con acento cyan (#00e0ff)
- Menú lateral rediseñado con pestañas MC1 y MOP
- Barra superior rediseñada con badge de versión y selector de planeta
- Overview con contenedor de planeta, cajas de construcción/investigación/flota
- Scrollbars personalizadas y animaciones suaves
- Bordes redondeados, gradientes y glow en todos los módulos

[Nuevo — Sistema de Eventos] :
- 14 eventos en total: 8 diarios + 4 semanales + 2 élites
- 6 tipos de misiones: Cazador, Reciclador, Explorador, Magnate, Almirante, Científico
- Recompensas: metal, cristal, deuterio y contenedores
- Reset automático: Diarios cada 24h · Semanales cada 5 días · Élite cada 17 días
- Widget de eventos en el overview con barra de progreso en tiempo real
- Página completa en game.php?page=events con todos los eventos
- Historial de recompensas reclamadas por jugador
- Sistema de bonos y recompensas escalables

[Nuevo — Panel de Administración de Eventos] :
- Crear, editar y borrar eventos desde el panel admin
- Activar / desactivar eventos con 1 solo clic
- Resetear el progreso de todos los jugadores en 1 evento
- Estadísticas: cuántos jugadores han iniciado / reclamado cada evento
- Selector de tipo de evento, clase y recompensa

[Hooks Activos — Progreso automático] :
- Destruir unidades en combate → MissionCaseAttack
- Reciclar escombros → MissionCaseRecycling
- Expediciones → MissionCaseExpedition
- Construir naves → class.PlanetRessUpdate
- Investigar tecnologías → class.PlanetRessUpdate
- Conseguir recursos (producción) → class.PlanetRessUpdate

[Nuevo — Sistema de Potenciadores] :
- 5 tipos de potenciadores activos: Expedición, MO, Producción, Espionaje, Energía
- Boosters visibles en el overview con estado activo/inactivo
- Indicador de tiempo restante en tiempo real
- Panel admin para dar potenciadores a jugadores o a todos
- Bonos aplicados a producción, energía, expediciones y espionaje
- Iconos y colores personalizados por tipo

[Nuevo — Sistema de Razas y Facciones] :
- Sistema de razas con bonos únicos por raza
- Sistema de facciones con bonos adicionales
- Bonos aplicados a: recursos, energía, almacenamiento, expediciones, espionaje
- Página de selección de raza (game.php?page=race)
- Página de selección de facción (game.php?page=faction)
- Primera elección gratis, cambios con coste en MO

[Nuevo — Sistema de Contenedores] :
- Drop aleatorio en expediciones (25% de probabilidad)
- 1 a 5 contenedores por drop
- Contenedores como recurso acumulable por jugador
- Visible en la barra superior con icono y contador
- Uso futuro para abrir cajas de recompensas

[Nuevo — Recurso NTX-20] :
- Nuevo recurso premium del servidor
- Visible en la barra superior con icono propio
- Recompensa de eventos élite y semanales
- Sistema preparado para futuras funcionalidades premium

[Fixes técnicos] :
- Compatibilidad total con PHP 8.2
- Fix de Session.class.php para evitar acceso a arrays nulos
- Sistema de eventos con 3 tablas optimizadas y UNIQUE KEY
- Protección contra inyección SQL en todas las consultas nuevas
- Separación correcta de prefijos de tabla por universo

[Módulos integrados] :
- Potenciadores — Boosters activos en el overview
- Razas y Facciones — Bonos aplicados a producción, energía, expediciones
- Contenedores — Drop aleatorio en expediciones
- Eventos — Sistema completo de misiones con progreso automático
- NTX-20 — Recurso premium integrado en la barra superior

[Créditos] :
- Proyecto original: 2Moons 2.0.git por Jan-Otto Kröpke
- Diseño y desarrollo AstroIO: Equipo AstroIO 2026
- Sistemas nuevos: Eventos, Potenciadores, Razas/Facciones, Contenedores, NTX-20
- © Copyright AstroIO 2026

---

### _v2.0.1     Danter14 14.08.2018_
[Modules] :
- none

[Bugs] :
- none

[Improvements] :
- none

[Optimization] :
- none

[Design] :
- none

[Panel administration] :
- none

### _v2.0.0     Danter14 17.02.2018_
[Modules] :
- Percentage with bar and text for real-time resources
- Number of players connect
- Planet change with arrows

[Bugs] :
- Fix of the language buddyList
- Fix bug for debris fields on the moon that replace the fields already in place by byazrail
- Fix bug, with destroyed moon by Kaizoku

[Improvements] :
- Ability to make high speed server

[Optimization] :
- Switching to php version 7.2

[Design] :
- Redesign of the bootstrap 4 login page
- Redesign Ingame by Danter14

[Panel administration] :
- none