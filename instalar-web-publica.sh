#!/usr/bin/env bash
# ============================================================================
# MC4 — Instalador de la WEB PÚBLICA en el VPS
#
# Qué hace (todo solo):
#   1. Comprueba Apache/PHP/MySQL e instala lo que falte
#   2. Copia web-publica/ a /var/www/mc4-publica
#   3. Crea la base de datos mc4_web y su usuario MySQL (claves generadas)
#   4. Genera includes/config.php con esas claves
#   5. Crea el sitio de Apache (puerto 80) con copia de seguridad y rollback
#   6. Instala el agente que reporta jugadores conectados (systemd)
#   7. Comprueba que la web responde y guarda un resumen en /root
#
# Uso (en el VPS, como root):
#   sudo bash instalar-web-publica.sh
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
    php -v >/dev/null 2>&1 || FALTAN="$FALTAN php php-mysql libapache2-mod-php"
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

# ── 5. Apache: sitio en el puerto 80 ────────────────────────────────────────
if [ "$OKAPACHE" = 1 ]; then
    info "Configurando el sitio de Apache…"
    tar -czf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2 sites-available sites-enabled 2>/dev/null

    # ¿Hay un vhost que sirva astroio.duckdns.org? Guardamos su DocumentRoot
    ASTROIO_CONF="$(grep -ril 'astroio' /etc/apache2/sites-enabled/ 2>/dev/null | head -1 || true)"
    ALIAS_DE=""
    if [ -n "$ASTROIO_CONF" ]; then
        DOCROOT_ASTROIO="$(grep -oP '(?<=DocumentRoot ")[^"]+' "$ASTROIO_CONF" | head -1 || true)"
        if [ -n "$DOCROOT_ASTROIO" ] && [ -d "$DOCROOT_ASTROIO/de" ]; then
            ALIAS_DE="    Alias /de/ $DOCROOT_ASTROIO/de/

    <Directory $DOCROOT_ASTROIO/de>
        Require all granted
    </Directory>"
            info "astroio detectado: /de/ (la APK) seguirá sirviéndose desde $DOCROOT_ASTROIO/de"
        fi
    fi

    cat > /etc/apache2/sites-available/mc4-publica.conf <<EOF
# MC4 · Web pública — generado por instalar-web-publica.sh ($FECHA)
<VirtualHost *:80>
    ServerName $IP_PUBLICA
    ServerAdmin webmaster@localhost
    DocumentRoot /var/www/mc4-publica/public

$ALIAS_DE

    # El panel de administración (Node) sigue en el puerto 5000;
    # también queda a mano aquí: http://$IP_PUBLICA/panel/
    ProxyPreserveHost Off
    ProxyPass /panel/ http://127.0.0.1:5000/
    ProxyPassReverse /panel/ http://127.0.0.1:5000/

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
    a2dissite 000-default >/dev/null 2>&1 || true
    a2ensite mc4-publica >/dev/null 2>&1

    if apache2ctl configtest 2>/dev/null | grep -q "Syntax OK"; then
        systemctl reload apache2 && ok "Apache recargado — la web responde en http://$IP_PUBLICA/"
    else
        mal "Apache dio error de configuración: restaurando copia de seguridad…"
        tar -xzf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2
        systemctl reload apache2
        mal "Revisado el fallo puedes relanzar: sudo bash instalar-web-publica.sh"
        exit 1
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
SALUD="$(curl -s -m 8 -H "Host: $IP_PUBLICA" http://127.0.0.1/api/health.php || true)"
echo "$SALUD" | grep -q '"status":"ok"' && ok "API health responde: $SALUD" \
    || mal "La API no respondió todavía: revisa Apache y config.php"

cat > "$RESUMEN" <<EOF
=== MC4 · Web pública instalada — $FECHA ===
Web pública     : http://$IP_PUBLICA/
Panel admin     : http://$IP_PUBLICA/panel/   (igual que el puerto 5000 de siempre)
APK (descarga)  : http://$IP_PUBLICA/de/MC4.apk   (si /de/ estaba en el vhost por defecto)
API para la APK : http://$IP_PUBLICA/api/login.php   (POST usuario + contrasena)

Base de datos (phpMyAdmin):
  Base     : $DB
  Usuario  : $DBUSER
  Contraseña: $CLAVE_MYSQL

Clave de servidor (X-Server-Key, para /api/ping.php y /api/reportar.php):
  $CLAVE_SERVIDOR

Archivos:
  Web      : /var/www/mc4-publica
  Agente   : /opt/mc4/agente_mc4.py  (systemd: mc4-agente.service)
  Vhost    : /etc/apache2/sites-available/mc4-publica.conf
  Backups  : $BACKUP
  Resumen  : $RESUMEN

Para deshacer la instalación:
  cp $BACKUP/sites-apache.tar.gz /tmp/ && tar -xzf /tmp/sites-apache.tar.gz -C /etc/apache2 \
    && a2ensite 000-default && a2dissite mc4-publica && systemctl reload apache2 \
    && systemctl disable --now mc4-agente.service
EOF
chmod 600 "$RESUMEN"
ok "Resumen guardado en $RESUMEN (contiene las claves — no lo compartas)"
echo
echo "=== LISTO. Abre http://$IP_PUBLICA/ y crea tu cuenta en «CREAR CUENTA» ==="
