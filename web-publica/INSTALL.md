# INSTALL — Instalar la web pública MC4 en el VPS

Hay dos caminos. El **A (automático)** es el recomendado: un comando y listo.
El **B (manual)** es el mismo resultado paso a paso, útil si quieres hacerlo
todo desde phpMyAdmin y FileZilla.

VPS de referencia: `82.29.53.143` (Debian + Apache + MySQL + phpMyAdmin).
La web queda en el **puerto 80**; el panel de administración de siempre sigue
funcionando en el **puerto 5000** (y en `http://82.29.53.143/panel/`).

---

## Camino A — Automático (recomendado)

1. Sube al VPS el ZIP `web-publica-mc4.zip` (o la carpeta del repo) con
   FileZilla/SCP, por ejemplo a `/root/`.
2. Descomprímelo: `unzip web-publica-mc4.zip`
3. Ejecuta el instalador:
   ```bash
   sudo bash instalar-web-publica.sh
   ```
4. Abre `http://82.29.53.143/` → crea tu cuenta en **CREAR CUENTA**.
5. Guarda el archivo `/root/mc4-web-instalacion.txt` que genera el instalador:
   ahí están la contraseña de MySQL y la clave de servidor.

El instalador crea copias de seguridad en `/root/mc4-backup-<fecha>/` y deja
escritos los pasos para volver atrás en el resumen final.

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

### 3. Apache (puerto 80)

Crea `/etc/apache2/sites-available/mc4-publica.conf`:

```apache
<VirtualHost *:80>
    ServerName 82.29.53.143
    DocumentRoot /var/www/mc4-publica/public

    # Panel de administración (Node) también en /panel/
    ProxyPreserveHost Off
    ProxyPass /panel/ http://127.0.0.1:5000/
    ProxyPassReverse /panel/ http://127.0.0.1:5000/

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
a2dissite 000-default
a2ensite mc4-publica
apache2ctl configtest        # debe decir "Syntax OK"
systemctl reload apache2
```

> ⚠️ **Importante:** `a2dissite 000-default` hace que el puerto 80 deje de
> servir el sitio por defecto (hasta hoy el proxy al panel). El panel NO se
> pierde: sigue en `http://82.29.53.143:5000/` y ahora también en `/panel/`.
> Si tu vhost de `astroio.duckdns.org` sirve la APK con `ServerName`, no se toca.

### 4. Probar

| Prueba | URL | Resultado esperado |
| --- | --- | --- |
| Web | `http://82.29.53.143/` | Portada con estado del servidor |
| API health | `http://82.29.53.143/api/health.php` | `{"status":"ok","db":"conectada",...}` |
| Registro | `http://82.29.53.143/registro.php` | Crear cuenta de jugador |
| Partidas | `http://82.29.53.143/partidas.php` | Lista en vivo (vacía al principio) |
| Panel | `http://82.29.53.143:5000/` | Panel de siempre, intacto |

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

## Qué hace cada endpoint (API)

| Endpoint | Método | Quién lo usa | Qué hace |
| --- | --- | --- | --- |
| `/api/health.php` | GET | todos | Estado de la web y de la BD |
| `/api/login.php` | POST | **la APK** | Entra con usuario+contraseña de la web; devuelve `token` |
| `/api/partidas.php` | GET | web y APK | Partidas en curso + jugadores conectados (JSON) |
| `/api/registro.php` | POST | (desactivado) | Crear cuenta desde el juego (por plan: solo desde la web) |
| `/api/ping.php` | POST | agente (X-Server-Key) | Reporta jugadores conectados y salas |
| `/api/reportar.php` | POST | servidor (X-Server-Key) | Alta/actualización de partidas en curso |

## Preguntas rápidas

- **¿La cuenta del panel y la del juego son lo mismo?** No. El panel usa su
  `usuarios.json` (administradores). Las cuentas de juego están en MySQL
  (`cuentas`) y se crean en la web pública.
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
