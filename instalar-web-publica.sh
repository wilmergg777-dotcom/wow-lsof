#!/usr/bin/env bash
# ============================================================================
# MC4 — Instalador de la WEB PÚBLICA en el VPS (ADITIVO, convive con todo)
#
# Qué hace (todo solo):
#   1. Comprueba Apache/PHP/MySQL e instala lo que falte
#   2. Copia web-publica/ a /var/www/mc4-publica
#   3. Crea la base de datos mc4_web y su usuario MySQL (claves generadas)
#   4. Genera includes/config.php con esas claves
#   5. Crea un vhost PROPIO para MC4 — NO desactiva ningún sitio existente:
#      Xnova (astroio.duckdns.org), royalbet (Node) y la tienda siguen igual.
#      Reutiliza el PHP que ya sirve el Apache (mod_php o php-fpm).
#   6. (Opcional) vhost para separar la TIENDA a su propio dominio
#   7. Instala el agente que reporta jugadores conectados (systemd)
#   8. Comprueba que la web responde y guarda un resumen en /root
#
# Uso (en el VPS, como root):
#   sudo bash instalar-web-publica.sh
#
# Variables opcionales (todas tienen valor por defecto):
#   MC4_DOMINIO=mc4.duckdns.org   → ServerName del vhost de MC4
#                                   (crea antes el subdominio en DuckDNS → IP)
#   MC4_SIN_IP=1                  → NO reclamar la IP directa para MC4
#                                   (por defecto la reclama: la APK entra por
#                                    http://82.29.53.143/api/login.php)
#   TIENDA_DOMINIO=tienda.duckdns.org  → crea además un vhost para la tienda
#   TIENDA_RUTA=/ruta/a/la/tienda      → carpeta de la tienda (si no la detecta)
#
# Volver atrás (rollback): todo lo sustituido queda en /root/mc4-backup-<fecha>/
# ============================================================================

set -u

ROJO='\033[0;31m'; VERDE='\033[0;32m'; AMAR='\033[1;33m'; NEUTRO='\033[0m'
ok()   { echo -e "${VERDE}[OK]${NEUTRO} $*"; }
info() { echo -e "${AMAR}[..]${NEUTRO} $*"; }
mal()  { echo -e "${ROJO}[MAL]${NEUTRO} $*"; }

# ── Comprobaciones previas ──────────────────────────────────────────────────
if [ "$(id -u)" -ne 0 ]; then
    mal "Ejecuta como root:  sudo bash instalar-web-publica.sh"; exit 1
fi
DIR_SCRIPT="$(cd "$(dirname "$0")" && pwd)"
FUENTE="$DIR_SCRIPT/web-publica"
if [ ! -f "$FUENTE/public/index.php" ]; then
    mal "No encuentro $FUENTE — descomprime el ZIP completo antes de instalar."; exit 1
fi

IP_PUBLICA="${IP_PUBLICA:-82.29.53.143}"
FECHA="$(date +%Y%m%d-%H%M%S)"
BACKUP="/root/mc4-backup-$FECHA"
RESUMEN="/root/mc4-web-instalacion.txt"
mkdir -p "$BACKUP"
echo "=== MC4 · Instalación de la web pública — $FECHA ==="

# ── 1. Paquetes ─────────────────────────────────────────────────────────────
info "Comprobando Apache, PHP y MySQL…"
if command -v apt-get >/dev/null; then
    FALTAN=""
    command -v apache2 >/dev/null || FALTAN="$FALTAN apache2"
    php -v >/dev/null 2>&1 || FALTAN="$FALTAN php php-mysql php-fpm"
    export DEBIAN_FRONTEND=noninteractive
    [ -n "$FALTAN" ] && { info "Instalando:$FALTAN"; apt-get update -qq && apt-get install -y -qq $FALTAN; }
else
    info "No es Debian/Ubuntu con apt: asumo que Apache/PHP/MySQL ya están instalados."
fi
php -v >/dev/null 2>&1 && ok "PHP listo: $(php -v | head -1 | cut -d' ' -f2)" || mal "PHP no está disponible"
php -m 2>/dev/null | grep -qi pdo_mysql && ok "PDO MySQL disponible" || {
    mal "Falta php-mysql (PDO). Instálalo y relanza."; exit 1; }
command -v apache2 >/dev/null && OKAPACHE=1 || OKAPACHE=0
command -v mysql >/dev/null && OKMYSQL=1 || OKMYSQL=0

# ── 2. Copiar la web ────────────────────────────────────────────────────────
info "Copiando la web a /var/www/mc4-publica…"
if [ -d /var/www/mc4-publica ]; then
    tar -czf "$BACKUP/mc4-publica-anterior.tar.gz" -C /var/www mc4-publica 2>/dev/null
fi
mkdir -p /var/www/mc4-publica
cp -a "$FUENTE/." /var/www/mc4-publica/
chown -R www-data:www-data /var/www/mc4-publica
ok "Copiada (copia anterior en $BACKUP)"

# ── 3. Base de datos ────────────────────────────────────────────────────────
CLAVE_MYSQL="$(openssl rand -hex 12)"
CLAVE_SERVIDOR="$(openssl rand -hex 24)"
DB="mc4_web"; DBUSER="mc4_web"
SQL_CREAR="
CREATE DATABASE IF NOT EXISTS \`${DB}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${DBUSER}'@'localhost' IDENTIFIED BY '${CLAVE_MYSQL}';
CREATE USER IF NOT EXISTS '${DBUSER}'@'127.0.0.1' IDENTIFIED BY '${CLAVE_MYSQL}';
GRANT ALL PRIVILEGES ON \`${DB}\`.* TO '${DBUSER}'@'localhost';
GRANT ALL PRIVILEGES ON \`${DB}\`.* TO '${DBUSER}'@'127.0.0.1';
FLUSH PRIVILEGES;"

DB_OK=0
if [ "$OKMYSQL" = 1 ]; then
    info "Creando base de datos y usuario…"
    if mysql -e "$SQL_CREAR" 2>/dev/null; then                      # root por socket (típico Debian/MariaDB)
        DB_OK=1; ok "Base de datos creada (acceso root por socket)"
    elif [ -n "${MYSQL_ROOT_CLAVE:-}" ] && mysql -uroot -p"$MYSQL_ROOT_CLAVE" -e "$SQL_CREAR" 2>/dev/null; then
        DB_OK=1; ok "Base de datos creada (con MYSQL_ROOT_CLAVE)"
    else
        info "MySQL no aceptó root sin contraseña: importarás el SQL a mano por phpMyAdmin (paso 6)."
    fi
    if [ "$DB_OK" = 1 ]; then
        mysql "$DB" < /var/www/mc4-publica/sql/mc4_web.sql 2>/dev/null && ok "Tablas creadas" \
            || mal "No pude importar sql/mc4_web.sql — impórtalo a mano por phpMyAdmin"
    fi
fi

# ── 4. config.php con las claves reales ─────────────────────────────────────
info "Generando includes/config.php…"
cat > /var/www/mc4-publica/includes/config.php <<EOF
<?php
/* Generado por instalar-web-publica.sh el $FECHA */
return [
    'db' => [
        'host'    => '127.0.0.1',
        'puerto'  => 3306,
        'nombre'  => '${DB}',
        'usuario' => '${DBUSER}',
        'clave'   => '${CLAVE_MYSQL}',
    ],
    'clave_servidor' => '${CLAVE_SERVIDOR}',
    'registro_api'   => false,
    'url_apk'        => 'https://astroio.duckdns.org/de/MC4.apk',
    'debug'          => false,
];
EOF
chown www-data:www-data /var/www/mc4-publica/includes/config.php
chmod 640 /var/www/mc4-publica/includes/config.php
ok "config.php generado"

# ── 5. Apache: vhost PROPIO para MC4 (aditivo — nada se desactiva) ──────────
if [ "$OKAPACHE" = 1 ]; then
    MC4_DOMINIO="${MC4_DOMINIO:-mc4.duckdns.org}"
    MC4_SIN_IP="${MC4_SIN_IP:-0}"

    info "Configurando el vhost de MC4 (sin tocar Xnova, royalbet ni la tienda)…"
    tar -czf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2 sites-available sites-enabled 2>/dev/null

    # PHP: Xnova ya sirve PHP con este Apache — reutilizamos su sistema.
    # mod_php → el vhost hereda PHP sin más. Si no, buscamos el socket de php-fpm.
    BLOQUE_PHP=""
    if apache2ctl -M 2>/dev/null | grep -qE 'php[0-9]'; then
        info "PHP por mod_php: el vhost hereda PHP automáticamente."
    else
        SOCK_FPM="$(ls -1 /run/php/php*-fpm.sock 2>/dev/null | head -1 || true)"
        if [ -z "$SOCK_FPM" ]; then
            export DEBIAN_FRONTEND=noninteractive
            apt-get install -y -qq php-fpm >/dev/null 2>&1 || true
        fi
        SOCK_FPM="$(ls -1 /run/php/php*-fpm.sock 2>/dev/null | head -1 || true)"
        if [ -n "$SOCK_FPM" ]; then
            BLOQUE_PHP="    <FilesMatch \\.php\$>
        SetHandler \"proxy:unix:$SOCK_FPM|fcgi://localhost\"
    </FilesMatch>"
            a2enmod proxy_fcgi setenvif >/dev/null 2>&1 || true
            ok "PHP por php-fpm conectado al vhost ($SOCK_FPM)."
        else
            mal "No encontré mod_php ni php-fpm: los .php podrían servirse como texto. Revisa PHP."
        fi
    fi

    # /de/ con la APK: detectamos el DocumentRoot del vhost de astroio (Xnova)
    ASTROIO_CONF="$(grep -ril 'astroio' /etc/apache2/sites-enabled/ 2>/dev/null | head -1 || true)"
    ALIAS_DE=""
    DOCROOT_ASTROIO=""
    if [ -n "$ASTROIO_CONF" ]; then
        DOCROOT_ASTROIO="$(grep -oP '(?<=DocumentRoot ")[^"]+' "$ASTROIO_CONF" | head -1 || true)"
        if [ -n "$DOCROOT_ASTROIO" ] && [ -d "$DOCROOT_ASTROIO/de" ]; then
            ALIAS_DE="    Alias /de/ $DOCROOT_ASTROIO/de/

    <Directory $DOCROOT_ASTROIO/de>
        Require all granted
    </Directory>"
            info "astroio detectado: /de/ (la APK) también servirá desde el vhost de MC4 ($DOCROOT_ASTROIO/de)"
        fi
    fi

    # ¿La IP directa va a responder como MC4? (la APK entra por la IP)
    SERVERALIAS_IP="    ServerAlias $IP_PUBLICA"
    if [ "$MC4_SIN_IP" = "1" ]; then
        SERVERALIAS_IP=""
        info "MC4_SIN_IP=1: la IP directa seguirá respondiendo como hasta ahora."
    fi

    cat > /etc/apache2/sites-available/mc4-publica.conf <<EOF
# MC4 · Web pública — generado por instalar-web-publica.sh ($FECHA)
# Vhost ADITIVO: no desactiva ningún otro sitio.
#   Xnova + tienda     → astroio.duckdns.org  (sin cambios)
#   royalbet (Node)    → royalbet.duckdns.org (sin cambios)
#   MC4 web + API      → este vhost ($MC4_DOMINIO$( [ "$MC4_SIN_IP" = "1" ] || echo " + IP $IP_PUBLICA" ))
<VirtualHost *:80>
    ServerName $MC4_DOMINIO
$SERVERALIAS_IP
    ServerAdmin webmaster@localhost
    DocumentRoot /var/www/mc4-publica/public

$ALIAS_DE

$BLOQUE_PHP

    # El panel de administración (Node, puerto 5000) sigue disponible aquí:
    # WEB UNIFICADA: la parte admin vive en esta misma web (/servidor.php).
    RedirectMatch permanent ^/panel/$ http://${IP_PUBLICA}/servidor.php

    <Directory /var/www/mc4-publica/public>
        Options -Indexes
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog \${APACHE_LOG_DIR}/mc4-publica-error.log
    CustomLog \${APACHE_LOG_DIR}/mc4-publica-access.log combined
</VirtualHost>
EOF

    a2enmod proxy proxy_http rewrite >/dev/null 2>&1 || true
    a2ensite mc4-publica >/dev/null 2>&1
    # IMPORTANTE: aquí NO se desactiva 000-default ni ningún otro sitio.

    if apache2ctl configtest 2>/dev/null | grep -q "Syntax OK"; then
        systemctl reload apache2 && ok "Apache recargado — MC4 responde en http://$MC4_DOMINIO/$( [ "$MC4_SIN_IP" = "1" ] || echo " y http://$IP_PUBLICA/" )"
    else
        mal "Apache dio error de configuración: restaurando copia de seguridad…"
        tar -xzf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2
        systemctl reload apache2
        mal "Revisado el fallo puedes relanzar: sudo bash instalar-web-publica.sh"
        exit 1
    fi

    # ── 5b. TIENDA separada (opcional): TIENDA_DOMINIO=tienda.duckdns.org ────
    if [ -n "${TIENDA_DOMINIO:-}" ]; then
        RUTA_TIENDA="${TIENDA_RUTA:-}"
        if [ -z "$RUTA_TIENDA" ] && [ -n "$DOCROOT_ASTROIO" ]; then
            for cand in tienda shop store; do
                [ -d "$DOCROOT_ASTROIO/$cand" ] && { RUTA_TIENDA="$DOCROOT_ASTROIO/$cand"; break; }
            done
        fi
        if [ -n "$RUTA_TIENDA" ] && [ -d "$RUTA_TIENDA" ]; then
            cat > /etc/apache2/sites-available/mc4-tienda.conf <<EOF
# MC4 · Tienda separada a su propio dominio — $FECHA
# OJO: si la tienda usa rutas absolutas (/tienda/...), mejor déjala dentro
# de astroio.duckdns.org/tienda/ y no actives este vhost.
<VirtualHost *:80>
    ServerName $TIENDA_DOMINIO
    DocumentRoot $RUTA_TIENDA

$BLOQUE_PHP

    <Directory $RUTA_TIENDA>
        Options -Indexes
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog \${APACHE_LOG_DIR}/mc4-tienda-error.log
    CustomLog \${APACHE_LOG_DIR}/mc4-tienda-access.log combined
</VirtualHost>
EOF
            a2ensite mc4-tienda >/dev/null 2>&1
            if apache2ctl configtest 2>/dev/null | grep -q "Syntax OK"; then
                systemctl reload apache2 && ok "Tienda separada en http://$TIENDA_DOMINIO/ ($RUTA_TIENDA)"
            else
                a2dissite mc4-tienda >/dev/null 2>&1
                systemctl reload apache2
                mal "El vhost de la tienda daba error de configuración: desactivado (lo demás sigue bien)."
            fi
        else
            mal "TIENDA_DOMINIO indicado pero no encontré la carpeta de la tienda."
            mal "Pásasela a mano: TIENDA_RUTA=/ruta/a/la/tienda sudo bash instalar-web-publica.sh"
        fi
    fi
else
    mal "Apache no encontrado: copia los archivos y configura el vhost a mano (ver INSTALL.md)"
fi

# ── 6. Agente (jugadores conectados → web) ──────────────────────────────────
info "Instalando el agente del servidor…"
mkdir -p /opt/mc4
cp /var/www/mc4-publica/agente/agente_mc4.py /opt/mc4/agente_mc4.py
sed -i "s/CAMBIA_ESTA_CLAVE_DE_SERVIDOR/${CLAVE_SERVIDOR}/" /var/www/mc4-publica/agente/mc4-agente.service
cp /var/www/mc4-publica/agente/mc4-agente.service /etc/systemd/system/mc4-agente.service
systemctl daemon-reload
systemctl enable --now mc4-agente.service >/dev/null 2>&1 && ok "Agente activado (mc4-agente.service)" \
    || mal "El agente no arrancó: mira journalctl -u mc4-agente -n 20"

# ── 7. Comprobación final + resumen ─────────────────────────────────────────
sleep 2
SALUD="$(curl -s -m 8 -H "Host: $MC4_DOMINIO" http://127.0.0.1/api/health.php || true)"
echo "$SALUD" | grep -q '"status":"ok"' && ok "API health responde: $SALUD" \
    || mal "La API no respondió todavía: revisa Apache y config.php"

if [ "$MC4_SIN_IP" = "1" ]; then
    URL_WEB="http://$MC4_DOMINIO/"
else
    URL_WEB="http://$MC4_DOMINIO/  ·  http://$IP_PUBLICA/   (misma web)"
fi

cat > "$RESUMEN" <<EOF
=== MC4 · Web pública instalada — $FECHA ===
Web pública     : $URL_WEB
Panel admin     : http://$IP_PUBLICA/panel/   (igual que el puerto 5000 de siempre)
APK (descarga)  : http://astroio.duckdns.org/de/MC4.apk   (sin cambios, en Xnova)
API para la APK : http://$IP_PUBLICA/api/login.php   (POST usuario + contrasena)

Servicios SIN TOCAR (conviven con MC4):
  Xnova + tienda : astroio.duckdns.org   (vhost que ya tenías)
  royalbet (Node): royalbet.duckdns.org  (vhost que ya tenías)

DNS recomendado (en tu panel de DuckDNS añade el subdominio → 82.29.53.143):
  $MC4_DOMINIO  →  $IP_PUBLICA
  (mientras no lo crees, la web ya funciona entrando por la IP)

Base de datos (phpMyAdmin):
  Base     : $DB
  Usuario  : $DBUSER
  Contraseña: $CLAVE_MYSQL

Clave de servidor (X-Server-Key, para /api/ping.php y /api/reportar.php):
  $CLAVE_SERVIDOR

Archivos:
  Web      : /var/www/mc4-publica
  Agente   : /opt/mc4/agente_mc4.py  (systemd: mc4-agente.service)
  Vhost MC4: /etc/apache2/sites-available/mc4-publica.conf
  Backups  : $BACKUP
  Resumen  : $RESUMEN

Para deshacer la instalación (no toca ningún otro sitio):
  a2dissite mc4-publica $( [ -n "${TIENDA_DOMINIO:-}" ] && [ -f /etc/apache2/sites-enabled/mc4-tienda.conf ] && echo "mc4-tienda" ) \
    && systemctl reload apache2 && systemctl disable --now mc4-agente.service
EOF
chmod 600 "$RESUMEN"
ok "Resumen guardado en $RESUMEN (contiene las claves — no lo compartas)"
echo
echo "=== LISTO. Abre http://$IP_PUBLICA/ y crea tu cuenta en «CREAR CUENTA» ==="
