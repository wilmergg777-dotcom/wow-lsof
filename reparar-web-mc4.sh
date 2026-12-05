#!/usr/bin/env bash
# ============================================================================
# MC4 — REPARADOR de los dos problemas reportados (ADITIVO, con backup)
#
#   PROBLEMA 1 — 403 en https://astroio.duckdns.org/MC4/
#     La web copiada en /var/www/html/MC4 no tiene índice en su raíz; la
#     entrada real es MC4/public/index.php. Solución: restaurar los archivos
#     (incluido el router .htaccess y el shim index.php) y añadir el Alias
#     de Apache /MC4/ → public/ (reutiliza instalar-alias-subcarpeta.sh).
#
#   PROBLEMA 2 — «Not Found … Apache/2.4.68 (Debian) … Port 80» en
#     http://82.29.53.143/ tras borrar y volver a copiar la carpeta.
#     Causas típicas que arregla este script:
#       · /var/www/mc4-publica restaurada MAL (anidada: web-publica/public)
#         o incompleta → el DocumentRoot del vhost no existe → 404.
#       · /etc/apache2/sites-available/mc4-publica.conf borrada → el vhost
#         que reclamaba la IP ya no existe.
#       · includes/config.php perdido o sustituido por el del repo (con
#         claves de ejemplo) → la web no puede hablar con MySQL.
#
# Qué hace (por este orden, todo con copia de seguridad en /root):
#   0. Diagnóstico impreso en pantalla (vhosts, carpetas, códigos HTTP).
#   1. Restaura /var/www/mc4-publica desde web-publica/ (respeta la
#      config.php real si ya funciona; recupera las claves de
#      /root/mc4-web-instalacion.txt o las regenera si MySQL da acceso root).
#   2. Restaura el vhost mc4-publica.conf si falta y lo activa (sin tocar
#      Xnova, royalbet ni la tienda).
#   3. Restaura el agente (/opt/mc4 + systemd) si se borró.
#   4. Arregla /var/www/html/MC4 (archivos + router + Alias).
#   5. apache2ctl configtest antes de recargar (rollback si falla).
#   6. Comprobación final con curl de las dos webs.
#
# Uso (en el VPS, como root, con este ZIP descomprimido):
#   sudo bash reparar-web-mc4.sh
#
# Variables opcionales:
#   IP_PUBLICA=82.29.53.143      → IP que debe responder la web de MC4
#   MC4_DIR=/var/www/mc4-publica → instalación oficial (vhost, puerto 80)
#   MC4_HTML=/var/www/html/MC4   → copia en subcarpeta del vhost de astroio
#   MC4_DOMINIO=mc4.duckdns.org  → ServerName del vhost si hay que recrearlo
# ============================================================================

set -u

ROJO='\033[0;31m'; VERDE='\033[0;32m'; AMAR='\033[1;33m'; NEUTRO='\033[0m'
ok()   { echo -e "${VERDE}[OK]${NEUTRO} $*"; }
info() { echo -e "${AMAR}[..]${NEUTRO} $*"; }
mal()  { echo -e "${ROJO}[MAL]${NEUTRO} $*"; }

if [ "$(id -u)" -ne 0 ]; then
    mal "Ejecuta como root:  sudo bash reparar-web-mc4.sh"; exit 1
fi

DIR_SCRIPT="$(cd "$(dirname "$0")" && pwd)"
FUENTE="$DIR_SCRIPT/web-publica"
[ -f "$FUENTE/public/index.php" ] || {
    mal "No encuentro $FUENTE/public/index.php — descomprime el ZIP COMPLETO y lanza el script desde dentro."; exit 1
}

IP_PUBLICA="${IP_PUBLICA:-82.29.53.143}"
MC4_DOMINIO="${MC4_DOMINIO:-mc4.duckdns.org}"
MC4_DIR="${MC4_DIR:-/var/www/mc4-publica}"
MC4_HTML="${MC4_HTML:-/var/www/html/MC4}"
DB="mc4_web"; DBUSER="mc4_web"
FECHA="$(date +%Y%m%d-%H%M%S)"
BACKUP="/root/mc4-backup-repara-$FECHA"
mkdir -p "$BACKUP"
echo "=== MC4 · Reparación de la web pública — $FECHA ==="

# ── 0. DIAGNÓSTICO (solo lectura) ───────────────────────────────────────────
info "── Diagnóstico antes de tocar nada ──"
if command -v apache2 >/dev/null; then
    apache2ctl -S 2>/dev/null | grep -E "82\.29\.53\.143|mc4|astroio|default" | sed 's/^/    /' || true
else
    mal "No hay apache2 en este sistema — ¿es el VPS correcto?"
fi
for D in "$MC4_DIR" "$MC4_HTML"; do
    if [ -f "$D/public/index.php" ]; then
        ok "   $D → public/index.php presente"
    elif [ -f "$D/web-publica/public/index.php" ]; then
        mal "   $D → copia ANIDADA (…/$D/web-publica/public) — el vhost no la ve (causa del Not Found)"
    elif [ -d "$D" ]; then
        mal "   $D existe pero SIN public/index.php (incompleta)"
    else
        mal "   $D NO existe (borrada)"
    fi
done
COD_IP="$(curl -s -m 6 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/" || true)"
COD_MC4="$(curl -sk -m 6 --resolve astroio.duckdns.org:443:127.0.0.1 -o /dev/null -w '%{http_code}' "https://astroio.duckdns.org/MC4/" || true)"
info "   http://$IP_PUBLICA/ → $COD_IP   ·   https://astroio.duckdns.org/MC4/ → $COD_MC4"
echo

# ── Copias de seguridad ─────────────────────────────────────────────────────
info "Guardando copias de seguridad en $BACKUP …"
[ -d "$MC4_DIR" ]        && tar -czf "$BACKUP/mc4-publica-anterior.tar.gz" -C /var/www "$(basename "$MC4_DIR")" 2>/dev/null
[ -d "$MC4_HTML" ]       && tar -czf "$BACKUP/html-MC4-anterior.tar.gz" -C /var/www/html "$(basename "$MC4_HTML")" 2>/dev/null
tar -czf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2 sites-available sites-enabled 2>/dev/null
ok "Backups listos (nada se pierde)."

# ── FUNCIONES ───────────────────────────────────────────────────────────────
# config.php real = existe y NO trae los placeholders del repo
config_real() { [ -f "$1" ] && ! grep -q 'CAMBIA_ESTA_CLAVE' "$1"; }

# Deshace una copia anidada (…/web-publica dentro de la carpeta destino)
desanidar() {
    local DEST="$1"
    if [ -f "$DEST/web-publica/public/index.php" ]; then
        info "   $DEST: aplanando la copia anidada web-publica/ …"
        cp -a "$DEST/web-publica/." "$DEST/"
        rm -rf -- "$DEST/web-publica"
        ok "   $DEST: archivos colocados en su sitio."
    fi
}

# Restaura la web en DEST desde FUENTE conservando una config.php real
restaurar_web() {
    local DEST="$1" PRESERVA=""
    desanidar "$DEST"
    if config_real "$DEST/includes/config.php"; then
        cp -a "$DEST/includes/config.php" "$BACKUP/config-real-$(basename "$DEST").php"
        PRESERVA=1
    fi
    mkdir -p "$DEST"
    cp -a "$FUENTE/." "$DEST/"
    chown -R www-data:www-data "$DEST"
    if [ -n "$PRESERVA" ]; then
        cp -a "$BACKUP/config-real-$(basename "$DEST").php" "$DEST/includes/config.php"
        chown www-data:www-data "$DEST/includes/config.php"; chmod 640 "$DEST/includes/config.php"
        ok "   $DEST restaurada (tu config.php real se ha CONSERVADO)."
    else
        ok "   $DEST restaurada."
    fi
}

# Deja config.php con claves VÁLIDAS (recupera o regenera) en $MC4_DIR
arreglar_config() {
    local CFG="$MC4_DIR/includes/config.php"
    if config_real "$CFG"; then
        ok "config.php con claves reales: se conserva tal cual."
        return 0
    fi
    info "config.php ausente o con claves de ejemplo: recupero las claves…"
    local CLV_MYSQL="" CLV_SERV=""
    local RESUMEN="/root/mc4-web-instalacion.txt"
    local VERIFICADAS=0
    # Intento 1: resumen del instalador original
    if [ -f "$RESUMEN" ]; then
        CLV_MYSQL="$(grep -m1 -oP '(?<=Contraseña: ).*' "$RESUMEN" 2>/dev/null | tr -d '[:space:]' || true)"
        CLV_SERV="$(awk '/Clave de servidor/{getline; print; exit}' "$RESUMEN" 2>/dev/null | tr -d '[:space:]' || true)"
        if [ -n "$CLV_MYSQL" ]; then
            info "   claves recuperadas de $RESUMEN"
            if ! command -v mysql >/dev/null; then
                info "   no hay cliente mysql para verificar: las uso tal cual (la web las probará)."
                VERIFICADAS=1
            elif mysql -h127.0.0.1 -u"$DBUSER" -p"$CLV_MYSQL" -e 'SELECT 1' >/dev/null 2>&1; then
                ok "   las claves recuperadas funcionan contra MySQL."
                VERIFICADAS=1
            else
                info "   las claves del resumen NO funcionan: pruebo regenerarlas…"
            fi
        fi
    fi
    # Intento 2: regenerar con acceso root de MySQL (socket)
    if [ "$VERIFICADAS" = 0 ] && mysql -e 'SELECT 1' >/dev/null 2>&1; then
        info "   regenerando claves (MySQL acepta root por socket)…"
        CLV_MYSQL="$(openssl rand -hex 12)"
        CLV_SERV="$(openssl rand -hex 24)"
        mysql <<SQL 2>/dev/null || true
CREATE DATABASE IF NOT EXISTS \`${DB}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '${DBUSER}'@'localhost' IDENTIFIED BY '${CLV_MYSQL}';
CREATE USER IF NOT EXISTS '${DBUSER}'@'127.0.0.1' IDENTIFIED BY '${CLV_MYSQL}';
ALTER USER '${DBUSER}'@'localhost' IDENTIFIED BY '${CLV_MYSQL}';
ALTER USER '${DBUSER}'@'127.0.0.1' IDENTIFIED BY '${CLV_MYSQL}';
GRANT ALL PRIVILEGES ON \`${DB}\`.* TO '${DBUSER}'@'localhost';
GRANT ALL PRIVILEGES ON \`${DB}\`.* TO '${DBUSER}'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
        # ¿Faltan las tablas? (carpeta borrada = solo archivos, la BD suele seguir)
        if ! mysql -N -e "SHOW TABLES FROM \`${DB}\` LIKE 'cuentas'" 2>/dev/null | grep -q cuentas \
             && [ -f "$MC4_DIR/sql/mc4_web.sql" ]; then
            mysql "$DB" < "$MC4_DIR/sql/mc4_web.sql" 2>/dev/null && ok "   tablas recreadas desde sql/mc4_web.sql"
        fi
        # La clave nueva debe llegar también al agente (systemd)
        local SVC="/etc/systemd/system/mc4-agente.service"
        if [ -f "$SVC" ]; then
            sed -i "s|^Environment=CLAVE_SERVIDOR=.*|Environment=CLAVE_SERVIDOR=${CLV_SERV}|" "$SVC"
            systemctl daemon-reload; systemctl restart mc4-agente 2>/dev/null || true
            ok "   agente (mc4-agente.service) actualizado con la nueva clave."
        fi
        echo "=== Reparación MC4 — $FECHA ===
Clave MySQL de mc4_web : $CLV_MYSQL
Clave de servidor      : $CLV_SERV
(guardadas también en $MC4_DIR/includes/config.php)" > /root/mc4-reparacion-claves.txt
        chmod 600 /root/mc4-reparacion-claves.txt
        ok "   claves nuevas guardadas en /root/mc4-reparacion-claves.txt (no lo compartas)."
    fi
    # Sin claves verificadas tras ambos intentos → placeholders y aviso claro
    if [ "$VERIFICADAS" = 0 ]; then
        CLV_MYSQL="CAMBIA_ESTA_CLAVE_MYSQL"; CLV_SERV="CAMBIA_ESTA_CLAVE_DE_SERVIDOR"
        mal "   NO pude recuperar las claves (no hay resumen ni acceso root a MySQL)."
        mal "   Edita a mano $CFG con la contraseña de mc4_web (está en phpMyAdmin)."
    fi
    if [ "$VERIFICADAS" = 1 ] && [ -z "$CLV_SERV" ]; then
        CLV_SERV="$(openssl rand -hex 24)"
        mal "   clave de servidor no encontrada: generé una nueva — actualízala en /etc/systemd/system/mc4-agente.service (Environment=CLAVE_SERVIDOR=…) y reinicia el agente."
    fi
    cat > "$CFG" <<EOF
<?php
/* Regenerado por reparar-web-mc4.sh el $FECHA */
return [
    'db' => [
        'host'    => '127.0.0.1',
        'puerto'  => 3306,
        'nombre'  => '${DB}',
        'usuario' => '${DBUSER}',
        'clave'   => '${CLV_MYSQL}',
    ],
    'clave_servidor' => '${CLV_SERV}',
    'registro_api'   => false,
    'url_apk'        => 'https://astroio.duckdns.org/de/MC4.apk',
    'debug'          => false,
];
EOF
    chown www-data:www-data "$CFG"; chmod 640 "$CFG"
    ok "config.php escrito en $CFG"
}

# Vhost del puerto 80 (IP + dominio) — solo se crea si NO existe
asegurar_vhost() {
    local CONF="/etc/apache2/sites-available/mc4-publica.conf"
    if [ -f "$CONF" ]; then
        a2ensite mc4-publica >/dev/null 2>&1 || true
        ok "vhost mc4-publica.conf ya existe (activado)."
        return 0
    fi
    info "El vhost mc4-publica.conf NO existe: lo recreo (aditivo)…"
    local BLOQUE_PHP="" ALIAS_DE="" SERVERALIAS_IP="    ServerAlias $IP_PUBLICA"
    if apache2ctl -M 2>/dev/null | grep -qE 'php[0-9]'; then
        info "   PHP por mod_php (heredado)."
    else
        local SOCK_FPM="$(ls -1 /run/php/php*-fpm.sock 2>/dev/null | head -1 || true)"
        if [ -n "$SOCK_FPM" ]; then
            BLOQUE_PHP="    <FilesMatch \\.php\$>
        SetHandler \"proxy:unix:$SOCK_FPM|fcgi://localhost\"
    </FilesMatch>"
            a2enmod proxy_fcgi setenvif >/dev/null 2>&1 || true
            ok "   PHP por php-fpm ($SOCK_FPM)."
        else
            mal "   ni mod_php ni php-fpm: los .php podrían servirse como texto."
        fi
    fi
    local ASTROIO_CONF="$(grep -ril 'astroio' /etc/apache2/sites-enabled/ 2>/dev/null | head -1 || true)"
    if [ -n "$ASTROIO_CONF" ]; then
        local DOCROOT_ASTROIO="$(grep -oP '(?<=DocumentRoot ")[^"]+' "$ASTROIO_CONF" | head -1 || true)"
        if [ -n "$DOCROOT_ASTROIO" ] && [ -d "$DOCROOT_ASTROIO/de" ]; then
            ALIAS_DE="    Alias /de/ $DOCROOT_ASTROIO/de/

    <Directory $DOCROOT_ASTROIO/de>
        Require all granted
    </Directory>"
        fi
    fi
    cat > "$CONF" <<EOF
# MC4 · Web pública — regenerado por reparar-web-mc4.sh ($FECHA)
# Vhost ADITIVO: Xnova (astroio), royalbet y la tienda siguen igual.
<VirtualHost *:80>
    ServerName $MC4_DOMINIO
$SERVERALIAS_IP
    ServerAdmin webmaster@localhost
    DocumentRoot $MC4_DIR/public

$ALIAS_DE

$BLOQUE_PHP

    # WEB UNIFICADA: la parte admin vive en esta misma web (/servidor.php).
    RedirectMatch permanent ^/panel/$ http://${IP_PUBLICA}/servidor.php

    <Directory $MC4_DIR/public>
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
    ok "vhost recreado y activado: $CONF"
}

# ── 1+2+3. PROBLEMA 2: /var/www/mc4-publica + vhost + agente ────────────────
echo
info "── PROBLEMA 2 · puerto 80 ($IP_PUBLICA) ──"
restaurar_web "$MC4_DIR"
arreglar_config
asegurar_vhost

info "Agente del servidor (/opt/mc4 + systemd)…"
if [ -f "$FUENTE/agente/agente_mc4.py" ]; then
    mkdir -p /opt/mc4
    [ -f /opt/mc4/agente_mc4.py ] || cp "$FUENTE/agente/agente_mc4.py" /opt/mc4/
    if [ -f /etc/systemd/system/mc4-agente.service ]; then
        systemctl enable --now mc4-agente.service >/dev/null 2>&1 && ok "agente activo (mc4-agente.service)" \
            || mal "el agente no arrancó: journalctl -u mc4-agente -n 20"
    else
        info "mc4-agente.service no existe en systemd — se instala con instalar-web-publica.sh si lo quieres."
    fi
fi

# ── 4. PROBLEMA 1: copia en subcarpeta /var/www/html/MC4 + Alias ────────────
echo
info "── PROBLEMA 1 · https://astroio.duckdns.org/MC4/ ──"
if [ -d "$MC4_HTML" ] && { [ -d "$MC4_HTML/public" ] || [ -f "$MC4_HTML/includes/db.php" ]; }; then
    restaurar_web "$MC4_HTML"
    cp -a "$FUENTE/.htaccess" "$MC4_HTML/.htaccess"
    cp -a "$FUENTE/index.php"  "$MC4_HTML/index.php"
    chown www-data:www-data "$MC4_HTML/.htaccess" "$MC4_HTML/index.php"
    ok "router .htaccess + shim index.php colocados en $MC4_HTML"
    if [ -f "$DIR_SCRIPT/instalar-alias-subcarpeta.sh" ]; then
        bash "$DIR_SCRIPT/instalar-alias-subcarpeta.sh" || true
    else
        info "(instalar-alias-subcarpeta.sh no está junto a este script: el .htaccess debería bastar)"
    fi
elif [ -d "$MC4_HTML" ]; then
    info "$MC4_HTML existe pero NO parece la web pública (sin public/ ni includes/): no la toco."
    info "Si ahí va la web pública, cópiala a mano o usa: MC4_HTML=… sudo bash reparar-web-mc4.sh"
else
    info "No existe $MC4_HTML (no hay copia en subcarpeta): el problema 1 no aplica en este VPS."
fi

# ── 5. Configtest + recarga (rollback si falla) ─────────────────────────────
echo
if apache2ctl configtest 2>/dev/null | grep -q "Syntax OK"; then
    systemctl reload apache2 && ok "Apache recargado con la configuración verificada."
else
    mal "Apache dio error de configuración: restaurando backups…"
    [ -f "$BACKUP/sites-apache.tar.gz" ] && tar -xzf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2
    systemctl reload apache2 2>/dev/null
    mal "Revisa la config a mano y vuelve a lanzar el script."
    exit 1
fi

# ── 6. Comprobación final ───────────────────────────────────────────────────
sleep 2
COD_IP="$(curl -s -m 8 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/" || true)"
COD_API="$(curl -s -m 8 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/api/health.php" || true)"
COD_MC4="$(curl -sk -m 8 --resolve astroio.duckdns.org:443:127.0.0.1 -o /dev/null -w '%{http_code}' "https://astroio.duckdns.org/MC4/" || true)"
echo
echo "════════ RESULTADO ════════"
echo "  http://$IP_PUBLICA/                        → $COD_IP   (antes Not Found; 200 = arreglado)"
echo "  http://$IP_PUBLICA/api/health.php          → $COD_API   (200 = web+MySQL OK; 500 = revisa config.php)"
echo "  https://astroio.duckdns.org/MC4/           → $COD_MC4   (antes 403; 200 = arreglado)"
[ -f "$MC4_DIR/includes/config.php" ] && grep -q 'CAMBIA_ESTA_CLAVE' "$MC4_DIR/includes/config.php" && \
    mal "PENDIENTE: edita $MC4_DIR/includes/config.php con la clave real de MySQL."
echo
echo "Backups: $BACKUP  ·  Resumen original del instalador: /root/mc4-web-instalacion.txt"
