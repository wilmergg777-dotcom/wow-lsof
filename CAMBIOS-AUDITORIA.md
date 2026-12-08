# Auditoría completa de KlikCuba — versión PHP (bug hunt + seguridad)

Rama: `php` · Fecha: 2 de diciembre de 2026

Se analizó el proyecto entero (≈40 archivos, 11 000 líneas) con revisión estática línea
a línea, 4 baterías de pruebas automáticas contra servidor real (funcional 71, seguridad
activa 33, soporte 33, correo 26 + 10 de protocolo SMTP) y simulación de ataques reales.
Resultado: **173 comprobaciones en verde** y **8 fallos reales reparados**.

## 1. Fallos de funcionamiento encontrados y reparados

| # | Gravedad | Fallo | Dónde | Reparación |
|---|---|---|---|---|
| 1 | 🔴 Crítico | **El catálogo público estaba roto**: `productos.php` (la página principal de venta) daba un error fatal `TypeError` al cargar. La tienda abría en blanco en la página donde se compra todo. | `productos.php:56` | La función `fetch_layered()` declaraba `array $whereSql` pero recibía un string (que es como la usa por dentro). Corregido el tipo. |
| 2 | 🔴 Crítico | **Nadie podía crear una mini tienda**: el formulario de "Abrir mi mini tienda" fallaba siempre con `15 values for 14 columns` (un `?` de más en el INSERT). También rompía las tiendas de administradores. | `mi-tienda.php:91` | VALUES realineado con las 14 columnas (`subscription_until` a NULL y 13 parámetros). |
| 3 | 🔴 Crítico | **El carrito podía superar el stock**: agregar al carrito usaba `MIN(qty + ?, ?)` en SQL y algunas versiones de SQLite lo evalúan mal dentro de `UPDATE/ON CONFLICT` (probado: devolvía 13 con stock 12). El checkout lo salvaba rechazando el pedido, pero el carrito mostraba cantidades imposibles. | `producto.php` | La cantidad final se calcula en PHP y se guarda con `UPDATE`/`INSERT` simples (portable para MySQL y SQLite). |
| 4 | 🟠 Grave | **Los productos de bienvenida nacían sin tienda**: el sembrado de `install.php` guardaba el `store_id` del elemento equivocado del array → los audífonos y el altavoz de Carlos quedaban "huérfanos" (sin tienda). Consecuencias en cadena: la tienda de Carlos se veía vacía, **las reseñas con estrellas nunca se guardaban** (la valoración tras confirmar entrega no sabía a qué tienda ir), **los vendedores no recibían el aviso "¡Nueva venta!"** y `ventas.php` no encontraba nada. | `install.php:428-429` | Sembrado corregido: los 2 productos de Carlos van a su tienda. Las reseñas, avisos y ventas ya funcionan. |
| 5 | 🟡 Menor | Constante `DEMO_CODES` usada sin `defined()` en `recuperar.php`: si una instalación no la definía en config.php, la recuperación de contraseña moría con error fatal de PHP 8. | `recuperar.php` | Ahora con `defined('DEMO_CODES') && DEMO_CODES`. |

## 2. Seguridad: hallazgos y endurecimiento

### Reparado

| # | Riesgo | Hallazgo | Reparación |
|---|---|---|---|
| 6 | 🔴 Alto | **`DEMO_CODES = true` por defecto** en la plantilla de configuración: si el correo no está configurado, el código de recuperar contraseña se muestra en pantalla a quien lo pida → **cualquiera podía robar cualquier cuenta, incluida la del administrador**. | `includes/config.dist.php` ahora nace en `false` con la explicación del riesgo; el **panel del admin muestra un aviso rojo permanente** mientras esté en `true` (Resumen → Administración) indicando cómo apagarlo una vez configurado el SMTP. |
| 7 | 🟠 Medio | **`diagnostico.php` público**: mostraba versión de PHP, rutas del servidor, si config.php existe y sus permisos — información útil para un atacante. | Eliminado del proyecto. |
| 8 | 🟢 Limpieza | Restos del nombre viejo en `.htaccess` y `.gitignore` (comentarios "Violetero"). | Renombrados a KlikCuba. |

## 2b. Modelo del dinero corregido: las ventas son del vendedor

El apartado «Datos de cobro (transferencias)» del admin estaba mal concebido: el checkout
mostraba **la tarjeta de la plataforma** para pagar los productos, cuando en realidad el
dinero de cada venta **es del vendedor** — la plataforma solo cobra la suscripción mensual
de la mini tienda (350 CUP, `SUBSCRIPTION_CUP` en `includes/config.php`). Corregido de
código a código:

- **Checkout y pedido**: al elegir transferencia, el cliente ve los datos de la
  **cuenta del vendedor de esa tienda** (nueva tabla `user_bank_accounts`, que cada
  vendedor configura en *Mi Cuenta → Mis datos bancarios*), con el aviso claro de que
  el dinero va directo al vendedor. Si el carrito tiene tiendas varias, muestra cada
  tienda con sus datos. El formulario antiguo de cobro de la plataforma quedó retirado.
- **admin/cobros.php** fue sustituido por una página explicativa del modelo («el dinero
  de las ventas es del vendedor; la plataforma solo cobra la suscripción mensual») y
  salió del menú del admin. Las cuentas donde se acredita el saldo (inversiones) siguen
  en **Mis bancos**.
- **Textos de vender.php y cuenta.php** alineados con el modelo correcto.
- **Textos del precio viejo (200 CUP)**: los avisos de instalación y la guía decían
  200 CUP aunque el precio ya es 350. Ahora todo usa el precio real, dinámico.
- **Instalador**: `create_tables()` no creaba las tablas `user_bank_accounts` ni
  `store_reviews` (fallaba la instalación nueva). Añadidas para MySQL y SQLite, más la
  **migración automática v6** para bases de datos ya existentes (se ejecuta sola al
  abrir cualquier página) y cuentas bancarias de ejemplo para los vendedores sembrados.
- Probado: funcional 97/97 (incluye 8 pruebas nuevas: el pedido y el checkout muestran
  la cuenta del vendedor, no la de la plataforma; la suscripción dice 350; la página
  admin explica el modelo), seguridad 33/33.

## 2c. Vista móvil, menú del avatar y App Android 1.1

- **Menú del avatar/foto de perfil**: antes se abría por «hover» (se abría solo al
  pasar el mouse y se cerraba al bajar hacia una opción, y en táctil el hover no
  existe). Ahora el chip del avatar es un botón: un **clic** abre el menú y se queda
  abierto; se cierra al pulsar de nuevo el chip, hacer clic fuera o pulsar Esc
  (`app.js`). Verificado en navegador real: abre, no navega a otra página y cierra
  correctamente; probado también en viewport móvil.
- **Vista móvil**: la barra superior desbordaba a 375px (Soporte + Saldo + iconos +
  avatar = 550px). Ahora en pantallas pequeñas el buscador baja a su propia línea, el
  logo se compacta y en móviles muy estrechos el chip de Soporte sale de la barra
  (sigue en el menú del avatar). Verificado: **sin scroll horizontal en 7 páginas
  clave** (inicio, catálogo, producto, tienda, login, cuenta, carrito) a 375px, y la
  barra de categorías tiene scroll propio por diseño.
- **App Android 1.1 (versionCode 2)**: recompilada desde el código fuente que quedó
  en `android/` (aapt2 + ecj + d8 + zipalign + apksigner, firma v1+v2+v3, validez 100
  años). WebView de `https://astroio.duckdns.org/violetero/index.php` con: JS y
  sesiones persistentes (cookies), pantalla «Sin conexión» con botón Reintentar,
  botón atrás dentro de la app, subida de fotos (elegidor de archivos) y descargas
  al gestor del sistema (ej: descargar la APK desde la propia app). Solo 3 permisos.
  minSdk 24 (Android 7.0+), targetSdk 34.
- Nota: la APK nueva se firma con un keystore nuevo (el anterior no se conservó);
  quien tenga instalada la APK vieja debe **desinstalarla primero** y luego instalar
  esta. Si el día de mañana la tienda cambia de carpeta, actualizar `START_URL` en
  `android/src/cu/klikcuba/tienda/MainActivity.java` y recompilar.

## 2d. Biblioteca de fotos por tienda (reutilizar + cuota de 500 MB)

- **Qué es**: cada foto que un vendedor sube para sus productos queda guardada en la
  «Biblioteca de fotos» de su tienda (tabla nueva `media` con el tamaño real de cada
  archivo). Aunque borre un producto, la foto sigue guardada y puede reutilizarla al
  publicar otro producto **sin volver a subirla** y sin gastar espacio de nuevo.
- **Deduplicación por contenido (sha1)**: si sube dos veces la misma foto (o la misma
  imagen con otro nombre), el sistema la detecta y reutiliza el archivo ya guardado:
  no se duplica el archivo en el disco ni se cobra cuota dos veces.
- **Cuota por tienda: 500 MB** (`photo_quota_mb` en ajustes, 500 por defecto). Al
  publicar se suma el tamaño de cada foto nueva; si no cabe, el aviso dice
  «Tu biblioteca de fotos llegó al tope de 500 MB… Libera espacio borrando fotos en
  Mi Tienda → Biblioteca de fotos». El propio vendedor gestiona su espacio.
- **Panel «Mi Tienda» → Biblioteca de fotos** (sección nueva con ancla #biblioteca):
  barra de progreso con el espacio usado («X de 500 MB, N%»), cuadrícula de fotos con
  su tamaño, y botón Borrar. Las fotos que algún producto está usando llevan el
  distintivo «En uso (N)» y **no se pueden borrar** hasta quitarlas de esos productos
  (protege las imágenes de la tienda). Solo el dueño ve y gestiona su biblioteca.
- **Formulario de publicar/editar producto**: bloque «Mis fotos guardadas» con las
  miniaturas de la biblioteca; un toque marca/desmarca la foto para el producto
  (igual que la galería incluida). Debajo se ve el espacio usado con enlace directo.
- **Seguridad y limpieza**: la ruta a borrar se valida (`uploads/products/…` sin
  `..`), se comprueba el dueño por sesión y el token CSRF. Al eliminar un usuario
  desde Administración se borran también sus archivos y registros de biblioteca.
- **Migración automática**: la tabla se crea con `CREATE TABLE IF NOT EXISTS` y un
  ensure idempotente al entrar a Publicar o Mi Tienda; las fotos de los productos
  ya existentes se registran solas en la biblioteca (backfill con marca
  `media_backfill`). No hay que reinstalar nada en producción: basta subir los
  archivos nuevos.
- **Probado**: funcional 113/113 (16 pruebas nuevas: registro en biblioteca, selector
  en el formulario, reutilización sin duplicar archivo, deduplicación por sha1,
  protección «en uso», borrado con espacio liberado, cuota rechaza y no crea el
  producto, foto sobrevive al borrado del producto), seguridad 33/33, y verificado a
  375px en navegador real (biblioteca y selector sin desbordes, toque funciona).

## 2e. Últimos restos de «Violetero» en el sitio publicado

- **Dónde estaban**: el código del repo ya decía KlikCuba, pero el sitio en vivo
  seguía mostrando «Violetero» en el **título de la pestaña** («Violetero — Tu tienda
  online en Cuba») y en la línea del **pie** («© 2026 Violetero»). Ambos salen de la
  constante `SITE_NAME` dentro de `includes/config.php` del servidor, un archivo de
  configuración que no está en el repositorio (cada instalación tiene el suyo) y que
  quedó con el nombre viejo.
- **Solución**: `arreglar-nombre.php`, script de **un solo uso** que va en la raíz del
  sitio. Entrando como **administrador**, corrige `includes/config.php` (con copia de
  seguridad en `includes/config.php.viejo.php`, protegida con extensión `.php` para
  que nadie pueda leerla desde el navegador), limpia los textos viejos guardados en
  la base de datos (notificaciones, soporte, registros, nombre de usuario) y **se
  borra solo del servidor** al terminar. Sin sesión de administrador no hace nada:
  manda al login.
- **Probado** en el entorno local con config y datos contaminados a propósito: config
  corregido, 2 textos de BD corregidos, autodestrucción OK, y tras él la página
  muestra `<title>KlikCuba — Tu tienda online en Cuba</title>` y «© 2026 KlikCuba».
- **Nota sobre la dirección**: que el navegador muestre `astroio.duckdns.org/violetero/`
  es el nombre de la **carpeta del servidor** donde está instalada la tienda, no un
  texto del programa. Si algún día se quiere que la dirección diga `/klikcuba/`, hay
  que renombrar esa carpeta en el VPS y actualizar `START_URL` en la APK (ver
  `android/LEEME.md`); no afecta a lo que se ve dentro de la tienda.

## 2f. Análisis de la base de datos real (`tienda.sql`) y parche manual

- **De dónde salió**: el usuario exportó su base de datos real desde phpMyAdmin
  (MariaDB 10.11.19 del VPS, 25 tablas) y se analizó tabla por tabla y columna por
  columna contra todo lo que el código espera (`schema.sql` + las migraciones
  automáticas de `includes/functions.php`: features_v2, v3, v4, v5, v6 y la
  biblioteca de fotos).
- **Veredicto**: la estructura estaba al 99 %. Solo faltaba la tabla `media`
  (biblioteca de fotos), sobraba `topups` (billetera del sistema viejo, vacía), el
  índice único de 1 tienda por usuario (`uq_owner` en `stores`) y dos ajustes nuevos
  con valor por defecto. **Ningún dato se pierde con el parche.**
- **Solución**: `ACTUALIZAR-BD.sql`, idempotente (se puede ejecutar varias veces sin
  dañar nada): crea `media` igual que lo hace el código, agrega por `IF NOT EXISTS`
  todas las columnas de las migraciones v2–v6 como seguro, crea los índices únicos
  (`uq_media`, `uq_review`, `uq_owner`), borra `topups` y guarda los ajustes
  `photo_quota_mb=500` y `email_verify_on_register=1` solo si no existen.
- **Probado de verdad**: se restauró el volcado del usuario en un MariaDB 10.11.19
  limpio, se ejecutó el parche dos veces (cero errores en la segunda = idempotente),
  un verificador automático confirmó que las 20 tablas esperadas quedaron con todas
  sus columnas e índices, y la tienda PHP completa se levantó contra esa base:
  login del administrador y 14 páginas clave (incluidos `admin/pedidos` con la
  consulta de mensajeros, `admin/inversiones`, `mi-tienda` con el ensure de media)
  respondieron 200 sin un solo error PHP. Los 302 de `vender`/`publicar` son
  correctos: redirigen a crear la mini tienda cuando el usuario no tiene ninguna.
- **Aviso importante sobre el volcado**: el archivo exportado **no contiene tiendas,
  productos, pedidos ni carritos** (solo estructura, usuarios, categorías,
  notificaciones, ajustes y bancos del admin). Si se esperaba una copia de seguridad
  completa, hay que reexportarla: phpMyAdmin → seleccionar la base → «Exportar» →
  método «Rápido» → formato «SQL» (eso exporta todas las tablas con sus datos). Si
  la tienda de verdad está así de vacía, el primer paso es crear la mini tienda en
  Vender. También conviene saber que sin el ajuste `captcha_image_enabled=0` el
  login muestra la imagen de verificación (comportamiento por defecto; se puede
  cambiar en Administración → Seguridad).

### Verificado sin fallos (ataques simulados reales, todos bloqueados)

- **Botones del catálogo**: los 13 filtros (Ofertas, Todo, Electrónica, Computadoras,
  Hogar y cocina, Ropa, Calzado, Belleza, órdenes de precio, provincia y combinados)
  responden 200 sin ningún error PHP. Si no hay ofertas activas, la tienda muestra el
  mensaje amable «Ahora mismo no hay ofertas activas… ¡Vuelve pronto!» en vez de un
  aviso que pareciera error. (El error 500 que se veía en el servidor era el catálogo
  roto del fallo nº 1 con el código viejo: basta con subir los archivos nuevos.)
- **IDOR**: un usuario no puede ver, cancelar ni inyectar datos en pedidos ajenos
  (`pedido.php` valida comprador/vendedor/admin); no ve ni escribe en tickets ajenos
  (`soporte-ticket.php`); un vendedor no toca ventas de otras tiendas (`ventas.php`).
- **Permisos**: todas las páginas `admin/*` responden 403 a clientes; las páginas de
  vendedor exigen tienda; los mensajeros y entregas piden sesión.
- **CSRF**: los 14 formularios POST validan el token; sin él no se crean pedidos ni tickets.
- **Inyección SQL**: PDO con consultas preparadas en todo el proyecto (0 interpolaciones
  detectadas); los parámetros manipulados (`id=1 OR 1=1`, `q=' OR 1=1 --`, login) se
  truncan de forma segura y no rompen ni fugan datos.
- **XSS almacenado**: títulos y descripciones de producto con `<script>`, asuntos de
  tickets y comentarios de reseñas salen escapados en catálogo, tienda y panel.
- **Subida de archivos**: un `.php` disfrazado y un `.php` renombrado a `.png` con
  contenido PHP+GIF son rechazados (lista blanca de extensiones + `getimagesize`);
  `uploads/.htaccess` impide ejecutar PHP y la raíz bloquea servir `.sqlite/.db/.log`.
- **Bloqueos por tasa**: el 7.º código de recuperación en una hora se niega; **5
  contraseñas malas bloquean la cuenta 15 minutos** (ni con la correcta se entra, y
  queda marcado en la base `locked_until`); el login limita 10 intentos/10 min por IP.
- **Sesiones**: cookies HttpOnly + SameSite=Lax + Secure en HTTPS; una sesión por
  cuenta (el aviso de expulsión ya existía y funciona); tras logout la cuenta exige login.
- **Cabeceras**: X-Frame-Options, X-Content-Type-Options, Referrer-Policy y
  Permissions-Policy presentes; HSTS activo bajo HTTPS.
- **Redirects**: el `?volver=` del login rechaza URLs absolutas y `//` (no hay open
  redirect); el install ya instalado se bloquea solo; `config.php` y la base SQLite
  no se sirven por Apache (`.htaccess`).

## 3. Cobertura funcional probada (todo en verde)

Catálogo con filtros y búsqueda · ficha de producto · tiendas públicas y reseñas con
estrellas · carrito (sumar, cambiar cantidad, límite de stock) · checkout en efectivo y
por transferencia con ID al admin · cambio de estados por el admin con aviso al cliente ·
confirmar entrega + valoración · abrir mini tienda (con datos bancarios del vendedor) ·
publicar/editar producto con fotos · ventas recibidas · inversión solicitada por el
cliente → aceptada → comprobante → aprobada → saldo acreditado → suscripción pagada con
el saldo (350 CUP → 30 días) · cuenta (datos, avatar, cambio de contraseña, cerrar
sesiones) · registro con verificación de correo · recuperación completa de contraseña ·
notificaciones (marcar leídas) · panel admin completo (13 páginas sin errores) ·
ocultar/mostrar/reponer stock · logout · y todo el sistema de soporte y de correo SMTP
de los cambios anteriores.

## 4. Recomendaciones al publicar (no son fallos del código)

1. Pon `DEMO_CODES = false` en `includes/config.php` en cuanto el SMTP funcione (el
   panel te lo recuerda).
2. Cambia la contraseña del admin sembrado (`KlikCuba2026`) desde Mi Cuenta → Seguridad.
3. En el panel, Correo (SMTP) → "Enviar correo de prueba" antes de abrir al público.
4. Si el servidor es **nginx** (no Apache), añade a la configuración: denegar
   `~* \.(sqlite|db|log)$`, denegar ejecución de PHP en `uploads/` y `includes/`.
5. Borra `install.php` del servidor tras instalar (la web ya lo bloquea, pero sin el
   archivo no hay nada que intentar).
