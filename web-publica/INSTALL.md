# INSTALL — Instalar la web pública MC4 en el VPS

Hay dos caminos. El **A (automático)** es el recomendado: un comando y listo.
El **B (manual)** es el mismo resultado paso a paso, útil si quieres hacerlo
todo desde phpMyAdmin y FileZilla.

VPS de referencia: `82.29.53.143` (Debian + Apache + MySQL + phpMyAdmin).

## Mapa de servicios del VPS (todo convive, nada se toca)

| Servicio | Dónde vive | Estado |
| --- | --- | --- |
| **Xnova** (+ la tienda dentro de su carpeta html) | `astroio.duckdns.org` | ya estaba — sin cambios |
| **royalbet** (Node tras Apache) | `royalbet.duckdns.org` | ya estaba — sin cambios |
| **Web pública MC4 + API** (PHP, BD `mc4_web`) | `mc4.duckdns.org` **y** la IP `82.29.53.143` | lo que instala este INSTALL |
| Panel de administración MC4 | puerto `5000` (y `/panel/` en el vhost de MC4) | ya estaba |
| Red del juego (n2n supernodo) | UDP `7654`, comunidad `mc4-9b1a7e38` | ya estaba |
| APK del juego (descarga) | `astroio.duckdns.org/de/MC4.apk` | ya estaba (también sale en el vhost de MC4) |

La instalación es **ADITIVA**: crea el vhost de MC4 con
`ServerName mc4.duckdns.org` + `ServerAlias 82.29.53.143` y **no desactiva
ningún sitio** (antes se hacía `a2dissite 000-default`, ya no). Apache elige
el vhost por el nombre de host (Host:) de cada petición, así que cada dominio
sigue entrando donde estaba. La IP directa pasa a responder la web de MC4
(por eso la APK v0.2 funciona sin cambiar nada); si algo más usara la IP,
lánzalo con `MC4_SIN_IP=1`.

---

## Camino A — Automático (recomendado)

1. Sube al VPS el ZIP `web-publica-mc4.zip` (o la carpeta del repo) con
   FileZilla/SCP, por ejemplo a `/root/`.
2. Descomprímelo: `unzip web-publica-mc4.zip`
3. (Recomendado) En tu panel de **DuckDNS** añade el subdominio
   `mc4` (quedaría `mc4.duckdns.org`) apuntando a `82.29.53.143`.
   Mientras no lo crees, la web ya funciona entrando por la IP.
4. Ejecuta el instalador:
   ```bash
   sudo bash instalar-web-publica.sh
   ```
   Variables opcionales (mismo comando, solo si quieres cambiar algo):
   ```bash
   # dominio distinto para la web de MC4:
   sudo MC4_DOMINIO=juego.duckdns.org bash instalar-web-publica.sh
   # NO reclamar la IP directa (dejar la IP como estaba):
   sudo MC4_SIN_IP=1 bash instalar-web-publica.sh
   # separar TAMBIÉN la tienda a su propio dominio:
   sudo TIENDA_DOMINIO=tienda.duckdns.org bash instalar-web-publica.sh
   # si la carpeta de la tienda no la detecta sola:
   sudo TIENDA_DOMINIO=tienda.duckdns.org TIENDA_RUTA=/var/www/html/tienda bash instalar-web-publica.sh
   ```
5. Abre `http://mc4.duckdns.org/` (o `http://82.29.53.143/`) → crea tu cuenta
   en **CREAR CUENTA**.
6. Guarda el archivo `/root/mc4-web-instalacion.txt` que genera el instalador:
   ahí están la contraseña de MySQL y la clave de servidor.

El instalador crea copias de seguridad en `/root/mc4-backup-<fecha>/` y deja
escritos los pasos para volver atrás en el resumen final. Si Xnova ya sirve
PHP con mod_php o php-fpm, el vhost de MC4 reutiliza el mismo sistema
(no cambia el MPM de Apache ni instala módulos que puedan romperlo).

## Servir la web en una SUBCARPETA (p. ej. `astroio.duckdns.org/MC4/`)

Si en lugar de un vhost propio copias la web dentro del vhost de Xnova
(`/var/www/html/MC4/`) y la abres en `https://astroio.duckdns.org/MC4/`,
**Apache responde 403 Forbidden**. Por qué:

1. Ese dominio sirve con `DocumentRoot /var/www/html`, así que `/MC4/`
   equivale a `/var/www/html/MC4/`.
2. En la raíz de esa carpeta **no hay ningún `index.html` ni `index.php`**:
   solo las carpetas (`agente`, `includes`, `public`, `sql`) y dos `.md`.
   El archivo de entrada real es `/var/www/html/MC4/public/index.php`.
3. Sin archivo de índice y con el listado de directorios desactivado,
   Apache responde 403.

Hay dos soluciones. La **1 es la más rápida** (solo subir dos archivos, sin
SSH). La **2 es la más robusta** (toca la configuración de Apache).

### Solución 1 — Router `.htaccess` + shim `index.php` (sin SSH)

El repo ya trae ambos archivos en `web-publica/`:

- **`web-publica/.htaccess`** — router: enruta `/MC4/` y todo lo que vaya
  detrás hacia `public/` sin cambiar la URL del navegador, y bloquea el
  acceso por HTTP a `includes/` (ahí viven las claves de la BD), `sql/`,
  `agente/` y los `.md`.
- **`web-publica/index.php`** — plan B si Apache ignora el `.htaccess`
  (`AllowOverride None`): al ser el único archivo de índice de la raíz, evita
  el 403 redirigiendo a `public/index.php`.

Pasos: copia esos DOS archivos a `/var/www/html/MC4/` (FileZilla) y comprueba
que `https://astroio.duckdns.org/MC4/` ya abre la portada. Si sigue el 403 o
ves un 500, es que el vhost no permite `.htaccess` → usa la solución 2.

Requisitos: `mod_rewrite` activo (`a2enmod rewrite`) y `AllowOverride All`
para `/var/www/html/MC4`. Los enlaces de la web son relativos, así que con
el router activo TODO funciona en la subcarpeta (portada, `login.php`,
`assets/`, `api/`…) como si fuera la raíz.

### Solución 2 — Alias de Apache (robusta, con SSH)

Con un `Alias`, Apache sirve `/MC4/` directamente desde `public/` y el 403
desaparece sea cual sea la política de `.htaccess`. El repo trae el script
**`instalar-alias-subcarpeta.sh`**: localiza el vhost de astroio, añade el
Alias dentro del bloque `<VirtualHost>`, conecta el handler de PHP si hace
falta, prueba la config y recarga con rollback. Sin variables, como root:

```bash
sudo bash instalar-alias-subcarpeta.sh
```

Lo que añade equivale a esto (por si prefieres editarlo a mano en
`/etc/apache2/sites-enabled/<tu-vhost-de-astroio>.conf`, dentro del
`<VirtualHost>` que tiene `DocumentRoot /var/www/html`):

```apache
Alias /MC4/ /var/www/html/MC4/public/

<Directory /var/www/html/MC4/public>
    Options -Indexes
    AllowOverride All
    Require all granted
    # Solo si PHP se sirve por php-fpm (replica el socket del vhost de Xnova):
    # <FilesMatch \.php$>
    #     SetHandler "proxy:unix:/run/php/php8.2-fpm.sock|fcgi://localhost"
    # </FilesMatch>
</Directory>
```

Después: `apache2ctl configtest && systemctl reload apache2`.

> La API para la APK espera estar en la raíz (`/api/login.php`). Con el
> vhost propio de Camino A ocurre tal cual. En subcarpeta, la API queda en
> `/MC4/api/login.php`; si algún cliente (APK vieja, agente) apunta a la
> raíz, cámbialo a la ruta con `/MC4/` o usa el Camino A.

## Camino B — Manual (phpMyAdmin)

### 1. Crear la base de datos

1. Entra a phpMyAdmin.
2. Pestaña **Importar** → elige `sql/mc4_web.sql` → **Continuar**.
   (Crea la base `mc4_web` y las 5 tablas.)
3. Pestaña **Privilegios de cuentas de usuario** → **Añadir cuenta de usuario**:
   - Nombre: `mc4_web` · Servidor: `localhost` (o `127.0.0.1`)
   - Contraseña: genera una (guárdala)
   - Privilegios sobre `mc4_web`: **TODOS** (ALL PRIVILEGES sobre esa base)

### 2. Configurar la web

1. Sube `web-publica/` a `/var/www/mc4-publica` (FileZilla).
2. Edita `/var/www/mc4-publica/includes/config.php`:
   - `clave` → la contraseña del usuario `mc4_web` del paso anterior.
   - `clave_servidor` → inventa una clave larga (o `openssl rand -hex 24` por SSH).
3. Permisos: `chown -R www-data:www-data /var/www/mc4-publica`

### 3. Apache (vhost aditivo, puerto 80)

Crea `/etc/apache2/sites-available/mc4-publica.conf`:

```apache
<VirtualHost *:80>
    ServerName mc4.duckdns.org
    ServerAlias 82.29.53.143
    DocumentRoot /var/www/mc4-publica/public

    # La APK sigue descargándose desde el vhost de astroio (Xnova);
    # así también queda a mano en el dominio/IP de MC4:
    # Alias /de/ /var/www/html/de/

    # Si Xnova sirve PHP con php-fpm, replica aquí su bloque:
    # <FilesMatch \.php$>
    #     SetHandler "proxy:unix:/run/php/php8.2-fpm.sock|fcgi://localhost"
    # </FilesMatch>

    # WEB UNIFICADA: la parte admin vive en esta misma web (/servidor.php).
    RedirectMatch permanent ^/panel/$ http://82.29.53.143/servidor.php

    <Directory /var/www/mc4-publica/public>
        Options -Indexes
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog ${APACHE_LOG_DIR}/mc4-publica-error.log
    CustomLog ${APACHE_LOG_DIR}/mc4-publica-access.log combined
</VirtualHost>
```

Después:

```bash
a2enmod proxy proxy_http rewrite
a2ensite mc4-publica
apache2ctl configtest        # debe decir "Syntax OK"
systemctl reload apache2
```

> ✅ **No se desactiva nada.** Xnova (`astroio.duckdns.org`), royalbet
> (`royalbet.duckdns.org`) y la tienda siguen con sus vhost de siempre.
> Apache reparte por el encabezado `Host:` de cada petición. La IP directa
> (`82.29.53.143`) pasa a responder la web de MC4 — es lo que usa la APK
> para `api/login.php`. Si no quieres eso, quita la línea `ServerAlias`.

### 3b. Separar la tienda a su propio dominio (opcional)

Si la tienda vive dentro de la carpeta de Xnova (p. ej. `/var/www/html/tienda`)
y quieres darle su propio dominio, crea el subdominio en DuckDNS
(`tienda.duckdns.org` → `82.29.53.143`) y añade
`/etc/apache2/sites-available/mc4-tienda.conf`:

```apache
<VirtualHost *:80>
    ServerName tienda.duckdns.org
    DocumentRoot /var/www/html/tienda

    <Directory /var/www/html/tienda>
        Options -Indexes
        AllowOverride All
        Require all granted
    </Directory>
</VirtualHost>
```

```bash
a2ensite mc4-tienda && apache2ctl configtest && systemctl reload apache2
```

> ⚠️ Si la tienda usa **rutas absolutas** (`/tienda/...` para su CSS o sus
> imágenes), servida como raíz se quedaría sin estilos: en ese caso déjala
> como está (`astroio.duckdns.org/tienda/`) o ajusta sus rutas.

### 4. Probar

| Prueba | URL | Resultado esperado |
| --- | --- | --- |
| Web (dominio) | `http://mc4.duckdns.org/` | Portada con estado del servidor |
| Web (IP) | `http://82.29.53.143/` | La misma portada |
| API health | `http://82.29.53.143/api/health.php` | `{"status":"ok","db":"conectada",...}` |
| Registro | `http://82.29.53.143/registro.php` | Crear cuenta de jugador |
| Partidas | `http://82.29.53.143/partidas.php` | Lista en vivo (vacía al principio) |
| Web del servidor (admins) | `http://82.29.53.143/servidor.php` | Estado, partidas en vivo y BD — con botón PANEL ADMIN en la barra |
| Gestión de cuentas (admins) | `http://82.29.53.143/admin.php` | Crear admins, roles, ban, reset de clave |
| `/panel/` (antiguo) | `http://82.29.53.143/panel/` | Redirige a `servidor.php` (la web de :5000 ya no hace falta) |
| Xnova | `http://astroio.duckdns.org/` | Igual que siempre (sin cambios) |
| royalbet | `http://royalbet.duckdns.org/` | Igual que siempre (sin cambios) |
| APK | `http://astroio.duckdns.org/de/MC4.apk` | Descarga de la APK (sin cambios) |

### 5. Agente de jugadores conectados (opcional pero recomendado)

```bash
mkdir -p /opt/mc4
cp /var/www/mc4-publica/agente/agente_mc4.py /opt/mc4/
# pon TU clave de servidor en la línea Environment= del .service:
nano /var/www/mc4-publica/agente/mc4-agente.service
cp /var/www/mc4-publica/agente/mc4-agente.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now mc4-agente.service
journalctl -u mc4-agente -n 20      # para ver cómo va
```

### 6. WEB UNIFICADA — una sola web, una sola base de datos (recomendado)

La web del servidor (antes Node/MongoDB en :5000) ya NO es una web aparte:
vive dentro de esta misma web (`servidor.php` y `admin.php`) con la MISMA
base de datos MySQL, y las cuentas de la web y del juego se sincronizan.
Para desplegarlo en una instalación ya hecha:

```bash
sudo bash unificar-web.sh
```

(Actualiza archivos, aplica la migración SQL de la columna `rol`, instala el
servicio de sincronización `mc4-cuentas.service` y redirige `/panel/` a
`servidor.php`.) Para una instalación NUEVA con `instalar-web-publica.sh`
ya sale todo así; solo falta importar `sql/mc4_web.sql` (que ya incluye
`rol`) y crear el admin:

```sql
UPDATE cuentas SET rol = 'admin' WHERE usuario = 'TUUSUARIO';
```

Detalles completos (roles, botón PANEL ADMIN, sincronización de cuentas
web ↔ juego, problemas típicos) en `LEEME-UNIFICACION.md` del repositorio.

## Reparar la web tras un borrado o error (reparador de los 2 problemas)

Si borraste carpetas, volviste a copiar cosas y ahora ves **403** en
`astroio.duckdns.org/MC4/` o **«Not Found … Apache … Port 80»** en
`http://82.29.53.143/`, ejecuta el reparador desde el ZIP descomprimido:

```bash
sudo bash reparar-web-mc4.sh
```

> ¿Solo te falla el «Not Found» del puerto 80? Hay un reparador enfocado
> únicamente en ese problema: `sudo bash reparar-notfound-puerto80.sh`
> (con `SOLO_DIAGNOSTICO=1` delante solo informa, sin cambiar nada).

Qué arregla y cómo:

| Problema | Causa típica | Lo que hace el script |
| --- | --- | --- |
| **403 en `astroio.duckdns.org/MC4/`** | La copia en `/var/www/html/MC4` quedó sin el router `.htaccess` / `index.php`, o está anidada (`MC4/web-publica/…`) | Restaura los archivos desde `web-publica/` (conservando una `config.php` real), aplana copias anidadas y añade el Alias de Apache con `instalar-alias-subcarpeta.sh` |
| **«Not Found» en `http://82.29.53.143/` (puerto 80)** | `/var/www/mc4-publica` restaurada mal o incompleta (el `DocumentRoot …/public` del vhost no existe → Apache da 404), o el vhost `mc4-publica.conf` se borró, o `includes/config.php` se perdió/sustituyó por el del repo | Restaura `/var/www/mc4-publica`, recrea y activa el vhost si falta, y recupera las claves de `/root/mc4-web-instalacion.txt` (o las regenera si MySQL acepta root) escribiendo un `config.php` válido |

Detalles importantes:

- **Tu `config.php` real se conserva** si ya tiene claves válidas; solo se
  regenera si falta o trae los placeholders del repo (`CAMBIA_ESTA_CLAVE…`).
  Si genera claves nuevas, las deja en `/root/mc4-reparacion-claves.txt` y
  actualiza el agente (`mc4-agente.service`) para que sigan coincidiendo.
- Todo lo que toca queda con copia de seguridad en
  `/root/mc4-backup-repara-<fecha>/`, y prueba la configuración de Apache
  con `configtest` antes de recargar (rollback si algo falla).
- Al final imprime los códigos HTTP de las dos webs:
  `http://82.29.53.143/` debe dar **200** (antes Not Found) y
  `https://astroio.duckdns.org/MC4/` **200** (antes 403).
- No toca Xnova, royalbet ni la tienda; la reparación es aditiva.

Variables opcionales (por si tus rutas son distintas):
`IP_PUBLICA=…`, `MC4_DIR=/var/www/mc4-publica`, `MC4_HTML=/var/www/html/MC4`,
`MC4_DOMINIO=mc4.duckdns.org`.

## Qué hace cada endpoint (API)

| Endpoint | Método | Quién lo usa | Qué hace |
| --- | --- | --- | --- |
| `/api/health.php` | GET | todos | Estado de la web y de la BD |
| `/api/login.php` | POST | **la APK** | Entra con usuario+contraseña de la web; devuelve `token` |
| `/api/token.php` | POST | **la APK** | Revalida la sesión guardada (auto-entrada) y la amplía 7 días; `accion=cerrar` la borra |
| `/api/partidas.php` | GET | web y APK | Partidas en curso + jugadores conectados (JSON) |
| `/api/registro.php` | POST | (desactivado) | Crear cuenta desde el juego (por plan: solo desde la web) |
| `/api/ping.php` | POST | agente (X-Server-Key) | Reporta jugadores conectados y salas |
| `/api/reportar.php` | POST | servidor (X-Server-Key) | Alta/actualización de partidas en curso |
| `/api/cuentas_servidor.php` | GET | sincronizador (X-Server-Key) | Exporta las cuentas (SQL) para el servidor de juego |
| `/api/importar_cuentas.php` | POST | sincronizador (X-Server-Key) | Da de alta en la web las cuentas creadas en el juego |

## Preguntas rápidas

- **¿Las cuentas de la web y las del juego son lo mismo?** SÍ (desde la
  unificación): web, APK y juego usan la MISMA base MySQL (`cuentas`). Los
  administradores son cuentas con `rol='admin'` (se ponen en phpMyAdmin o
  en ADMIN de la propia web).
- **¿Cómo pruebo la API del juego sin tener la APK nueva?**
  ```bash
  curl -X POST http://82.29.53.143/api/login.php \
       -H "Content-Type: application/json" \
       -d '{"usuario":"TUUSUARIO","contrasena":"TUCLAVE"}'
  ```
  Si devuelve `"ok": true` con token, la APK nueva ya podrá entrar igual.
- **¿Las partidas aparecen solas?** Los datos de partidas los reporta el
  servidor vía `/api/reportar.php` (se integrará con la APK/servidor en la
  fase de parcheo). El agente ya reporta los **jugadores conectados** hoy mismo.

## Novedades: diagnóstico, descarga, chat y avatares

- **`estado.php`** — diagnóstico público de la instalación: PHP, extensiones,
  archivos, conexión a la BD, tablas y columnas. Si algo falla muestra la
  ayuda exacta. Ábrelo SIEMPR tras instalar o si una página da error; y si
  una página llegara a fallar, ya no verás un 500 en blanco: verás una
  pantalla oscura con el motivo y el consejo de abrir `estado.php`.
- **`descargar.php`** — página de descarga de la APK (menú DESCARGA): botón
  grande, requisitos, pasos de instalación y preguntas frecuentes.
- **`chat.php` + `api/chat.php`** — chat interno para cuentas de la web.
  Requiere la tabla `chat`: importa `sql/migracion_chat_avatares.sql`
  (añade la tabla y la columna `avatar` de las cuentas). Los admins ocultan
  mensajes con la ✕; no se borran, quedan como «eliminado por un
  administrador».
- **Avatares** — 8 soldados en `public/img/avatares/` que cada jugador elige
  en su perfil. Fondo del sitio en `public/img/fondo.jpg` (si al subir por
  FTP falta la carpeta `img/`, `estado.php` lo marca en rojo).
- **La web funciona en cualquier layout**: raíz, subcarpeta (`/MC4/`) o
  aplanada (`.php` junto a `includes/`) — lo detecta `boot.php` solo.

| Ruta | Método | Quién | Para qué |
| --- | --- | --- | --- |
| `/api/chat.php` | GET/POST | usuarios de la web | Leer/enviar mensajes del chat interno |
