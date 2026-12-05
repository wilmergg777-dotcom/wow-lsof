#!/usr/bin/env bash
# ============================================================================
# MC4 — REPARADOR del «Not Found» en http://82.29.53.143/ (puerto 80)
#
#   Síntoma:
#     Not Found
#     The requested URL was not found on this server.
#     Apache/2.4.68 (Debian) Server at 82.29.53.143 Port 80
#
#   Cuándo aparece: tras borrar la carpeta de la web del servidor y volver a
#   copiar las cosas. Causas que arregla este script:
#     · La copia quedó ANIDADA (…/mc4-publica/web-publica/public en vez de
#       …/mc4-publica/public) → el DocumentRoot del vhost no existe → 404.
#     · La copia quedó INCOMPLETA (sin public/index.php).
#     · El vhost que atiende la IP se borró de sites-available/enabled.
#     · includes/config.php se perdió o se sustituyó por el del repo
#       (claves de ejemplo) → la web no hablaría con MySQL.
#
#   Cómo trabaja (sin tocar el resto de webs — Xnova, royalbet, tienda):
#     0. Diagnóstico: busca el vhost que reclama la IP, lee su DocumentRoot
#        real y comprueba si ahí existe el index.php de la web.
#     1. Restaura la web EN LA CARPETA REAL que pide ese vhost (aplana
#        copias anidadas; conserva una config.php con claves válidas).
#     2. Si el DocumentRoot del vhost apunta a una carpeta sin index.php
#        pero la web está en su subcarpeta public/, corrige el DocumentRoot.
#     3. Si NINGÚN vhost reclama la IP: restaura /var/www/mc4-publica y
#        recrea el vhost mc4-publica (aditivo) con ServerAlias con la IP.
#     4. Recupera o regenera las claves de MySQL (resumen del instalador o
#        root por socket), actualizando el agente si cambia la clave.
#     5. apache2ctl configtest antes de recargar (rollback si falla).
#     6. Comprobación final con curl.
#
# Uso (en el VPS, como root, con este ZIP descomprimido):
#   sudo bash reparar-notfound-puerto80.sh
#   SOLO_DIAGNOSTICO=1 sudo bash reparar-notfound-puerto80.sh   (sin cambiar nada)
#
# Variables opcionales:
#   IP_PUBLICA=82.29.53.143       → la IP que debe responder
#   MC4_DIR=/var/www/mc4-publica  → carpeta estándar si hay que recrear el vhost
#   MC4_DOMINIO=mc4.duckdns.org   → ServerName del vhost recreado
# ============================================================================

set -u

ROJO='\033[0;31m'; VERDE='\033[0;32m'; AMAR='\033[1;33m'; NEUTRO='\033[0m'
ok()   { echo -e "${VERDE}[OK]${NEUTRO} $*"; }
info() { echo -e "${AMAR}[..]${NEUTRO} $*"; }
mal()  { echo -e "${ROJO}[MAL]${NEUTRO} $*"; }

if [ "$(id -u)" -ne 0 ]; then
    mal "Ejecuta como root:  sudo bash reparar-notfound-puerto80.sh"; exit 1
fi

DIR_SCRIPT="$(cd "$(dirname "$0")" && pwd)"
FUENTE="$DIR_SCRIPT/web-publica"
[ -f "$FUENTE/public/index.php" ] || {
    mal "No encuentro $FUENTE/public/index.php — descomprime el ZIP COMPLETO y lanza el script desde dentro."; exit 1
}

IP_PUBLICA="${IP_PUBLICA:-82.29.53.143}"
MC4_DOMINIO="${MC4_DOMINIO:-mc4.duckdns.org}"
MC4_DIR="${MC4_DIR:-/var/www/mc4-publica}"
DB="mc4_web"; DBUSER="mc4_web"
FECHA="$(date +%Y%m%d-%H%M%S)"
BACKUP="/root/mc4-backup-puerto80-$FECHA"
mkdir -p "$BACKUP"
echo "=== MC4 · Reparación del «Not Found» en http://$IP_PUBLICA/ — $FECHA ==="

# ── 0. DIAGNÓSTICO: ¿quién atiende la IP y dónde espera la web? ─────────────
CONF_IP=""
for f in /etc/apache2/sites-enabled/*; do
    [ -f "$f" ] || continue
    if grep -E '^[[:space:]]*Server(Alias|Name)' "$f" 2>/dev/null | grep -qw "$IP_PUBLICA"; then
        CONF_IP="$f"; break
    fi
done

info "── Diagnóstico ──"
if command -v apache2 >/dev/null; then
    apache2ctl -S 2>/dev/null | grep -E "82\.29\.53\.143|mc4|astroio|default" | sed 's/^/    /' || true
else
    mal "No hay apache2 en este sistema — ¿es el VPS correcto?"; exit 1
fi
if [ -n "$CONF_IP" ]; then
    ok "El vhost que reclama la IP $IP_PUBLICA es: $CONF_IP"
    DOCROOT="$(grep -oP '(?<=DocumentRoot ")[^"]+' "$CONF_IP" | head -1 || true)"
    [ -z "$DOCROOT" ] && DOCROOT="$(grep -oP '(?<=DocumentRoot )[^\s"]+' "$CONF_IP" | head -1 || true)"
    info "Su DocumentRoot es: ${DOCROOT:-<sin DocumentRoot>}"
    WEBROOT="$DOCROOT"
    [ "$(basename "$DOCROOT" 2>/dev/null)" = "public" ] && WEBROOT="$(dirname "$DOCROOT")"
    info "Carpeta raíz de la web (donde van includes/, public/, sql/): $WEBROOT"
else
    mal "NINGÚN vhost reclama la IP $IP_PUBLICA → por eso el 404 (Apache no tiene web para esa dirección)."
    WEBROOT="$MC4_DIR"
    info "Se restaurará la web en $WEBROOT y se recreará el vhost que reclame la IP."
fi

# ¿Ese sitio parece la web MC4? (marcas: public/, includes/db.php, sql/)
PARECE_MC4=0
[ -f "$WEBROOT/public/index.php" ]            && PARECE_MC4=1
[ -f "$WEBROOT/includes/db.php" ]             && PARECE_MC4=1
[ -f "$WEBROOT/sql/mc4_web.sql" ]             && PARECE_MC4=1
[ -f "$WEBROOT/web-publica/public/index.php" ] && PARECE_MC4=1

if [ -f "$WEBROOT/public/index.php" ]; then
    ok "$WEBROOT/public/index.php existe — los archivos están; el fallo estará en el vhost o en config.php."
elif [ -f "$WEBROOT/web-publica/public/index.php" ]; then
    mal "$WEBROOT tiene la copia ANIDADA (web-publica/ dentro) — el vhost busca en $WEBROOT/public y no la ve: 404."
elif [ ! -d "$WEBROOT" ] || [ -z "$(ls -A "$WEBROOT" 2>/dev/null)" ]; then
    mal "$WEBROOT está vacía o NO existe — el DocumentRoot del vhost no tiene nada: 404."
elif [ "$PARECE_MC4" = 0 ] && [ -n "${CONF_IP:-}" ]; then
    mal "$WEBROOT contiene OTRO contenido (no es la web MC4):"
    ls -A "$WEBROOT" 2>/dev/null | head -15 | sed 's/^/      /'
    mal "NO lo toco. Si ahí debe ir la web MC4, mueve/copla tú los archivos o lanza reparar-web-mc4.sh."
    exit 1
fi

COD_IP="$(curl -s -m 6 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/" || true)"
COD_API="$(curl -s -m 6 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/api/health.php" || true)"
info "Ahora mismo:  http://$IP_PUBLICA/ → $COD_IP   ·   /api/health.php → $COD_API"
echo

if [ "${SOLO_DIAGNOSTICO:-0}" = "1" ]; then
    info "SOLO_DIAGNOSTICO=1: no cambio nada. Revisa lo de arriba y relanza sin esa variable para reparar."
    exit 0
fi

# ── Backups de lo que se va a tocar ─────────────────────────────────────────
info "Guardando copias de seguridad en $BACKUP …"
[ -d "$WEBROOT" ] && tar -czf "$BACKUP/webroot-anterior.tar.gz" -C "$(dirname "$WEBROOT")" "$(basename "$WEBROOT")" 2>/dev/null
[ -n "${CONF_IP:-}" ] && cp -a "$CONF_IP" "$BACKUP/$(basename "$CONF_IP")"
tar -czf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2 sites-available sites-enabled 2>/dev/null
ok "Backups listos (nada se pierde)."
echo

# ── FUNCIONES ───────────────────────────────────────────────────────────────
config_real() { [ -f "$1" ] && ! grep -q 'CAMBIA_ESTA_CLAVE' "$1"; }

desanidar() {
    local DEST="$1"
    if [ -f "$DEST/web-publica/public/index.php" ]; then
        info "Aplanando la copia anidada $DEST/web-publica → $DEST …"
        cp -a "$DEST/web-publica/." "$DEST/"
        rm -rf -- "$DEST/web-publica"
        ok "Archivos colocados donde el vhost los espera."
    fi
}

restaurar_web() {
    local DEST="$1" PRESERVA=""
    desanidar "$DEST"
    if config_real "$DEST/includes/config.php"; then
        cp -a "$DEST/includes/config.php" "$BACKUP/config-real.php"
        PRESERVA=1
    fi
    mkdir -p "$DEST"
    cp -a "$FUENTE/." "$DEST/"
    chown -R www-data:www-data "$DEST"
    if [ -n "$PRESERVA" ]; then
        cp -a "$BACKUP/config-real.php" "$DEST/includes/config.php"
        chown www-data:www-data "$DEST/includes/config.php"; chmod 640 "$DEST/includes/config.php"
        ok "Web restaurada en $DEST (tu config.php real se ha CONSERVADO)."
    else
        ok "Web restaurada en $DEST."
    fi
}

arreglar_config() {
    local CFG="$WEBROOT/includes/config.php"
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
        if ! mysql -N -e "SHOW TABLES FROM \`${DB}\` LIKE 'cuentas'" 2>/dev/null | grep -q cuentas \
             && [ -f "$WEBROOT/sql/mc4_web.sql" ]; then
            mysql "$DB" < "$WEBROOT/sql/mc4_web.sql" 2>/dev/null && ok "   tablas recreadas desde sql/mc4_web.sql"
        fi
        local SVC="/etc/systemd/system/mc4-agente.service"
        if [ -f "$SVC" ]; then
            sed -i "s|^Environment=CLAVE_SERVIDOR=.*|Environment=CLAVE_SERVIDOR=${CLV_SERV}|" "$SVC"
            systemctl daemon-reload; systemctl restart mc4-agente 2>/dev/null || true
            ok "   agente (mc4-agente.service) actualizado con la nueva clave."
        fi
        echo "=== Reparación MC4 — $FECHA ===
Clave MySQL de mc4_web : $CLV_MYSQL
Clave de servidor      : $CLV_SERV
(guardadas también en $WEBROOT/includes/config.php)" > /root/mc4-reparacion-claves.txt
        chmod 600 /root/mc4-reparacion-claves.txt
        ok "   claves nuevas guardadas en /root/mc4-reparacion-claves.txt (no lo compartas)."
    fi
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
/* Regenerado por reparar-notfound-puerto80.sh el $FECHA */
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

# Recrea el vhost que reclama la IP — SOLO si no hay ninguno
crear_vhost() {
    local CONF="/etc/apache2/sites-available/mc4-publica.conf"
    if [ -f "$CONF" ]; then
        a2ensite mc4-publica >/dev/null 2>&1 || true
        ok "vhost mc4-publica.conf ya existe (activado)."
        return 0
    fi
    info "Creando el vhost mc4-publica (aditivo — nada más se toca)…"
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
# MC4 · Web pública — regenerado por reparar-notfound-puerto80.sh ($FECHA)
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

# ── 1. Restaurar la web donde el vhost (o el estándar) la espera ────────────
echo
info "── Reparación ──"
restaurar_web "$WEBROOT"

# 2. Si el DocumentRoot del vhost sigue apuntando a una carpeta sin index,
#    pero la web está en su public/, se corrige el DocumentRoot del vhost.
if [ -n "${CONF_IP:-}" ] && [ -n "${DOCROOT:-}" ] && [ ! -f "$DOCROOT/index.php" ] \
   && [ -f "$WEBROOT/public/index.php" ] && [ "$DOCROOT" != "$WEBROOT/public" ]; then
    info "El DocumentRoot $DOCROOT no tiene index.php pero la web sí en $WEBROOT/public:"
    sed -i "s|^[[:space:]]*DocumentRoot[[:space:]].*|    DocumentRoot $WEBROOT/public|" "$CONF_IP"
    ok "DocumentRoot corregido en $(basename "$CONF_IP") → $WEBROOT/public (copia previa en $BACKUP)"
fi

# 3. Sin vhost para la IP → crear el estándar
[ -z "${CONF_IP:-}" ] && crear_vhost

# 4. Claves de MySQL en config.php
arreglar_config

# 5. Agente (por si se borró /opt/mc4 con la carpeta)
if [ -f "$FUENTE/agente/agente_mc4.py" ] && [ -f /etc/systemd/system/mc4-agente.service ]; then
    mkdir -p /opt/mc4
    [ -f /opt/mc4/agente_mc4.py ] || cp "$FUENTE/agente/agente_mc4.py" /opt/mc4/
    systemctl enable --now mc4-agente.service >/dev/null 2>&1 && ok "agente activo (mc4-agente.service)" \
        || mal "el agente no arrancó: journalctl -u mc4-agente -n 20"
fi

# ── 6. Configtest + recarga (rollback si falla) ─────────────────────────────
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

# ── 7. Comprobación final ───────────────────────────────────────────────────
sleep 2
COD_IP="$(curl -s -m 8 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/" || true)"
COD_API="$(curl -s -m 8 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/api/health.php" || true)"
echo
echo "════════ RESULTADO ════════"
echo "  Web raíz de la IP ($WEBROOT):"
echo "  http://$IP_PUBLICA/               → $COD_IP   (404 = Not Found; 200 = ARREGLADO)"
echo "  http://$IP_PUBLICA/api/health.php → $COD_API   (200 = web + MySQL OK — el login de la APK vuelve a funcionar)"
[ -f "$WEBROOT/includes/config.php" ] && grep -q 'CAMBIA_ESTA_CLAVE' "$WEBROOT/includes/config.php" && \
    mal "PENDIENTE: edita $WEBROOT/includes/config.php con la clave real de MySQL."
echo
echo "Backups: $BACKUP  ·  Resumen original: /root/mc4-web-instalacion.txt"
