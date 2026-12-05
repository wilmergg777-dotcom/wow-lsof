#!/usr/bin/env bash
# ============================================================================
# MC4 · UNIFICACIÓN de webs — despliega «UNA SOLA WEB» en el VPS
#
# Qué hace (ADITIVO, con backups):
#   1. Detecta dónde vive la web (el vhost que reclama la IP) y restaura los
#      archivos ACTUALIZADOS de web-publica/ (conserva tu config.php real).
#      También actualiza la copia de la subcarpeta /var/www/html/MC4 si existe.
#   2. Aplica la migración SQL (columna `rol` en cuentas) si falta — necesita
#      las claves de includes/config.php (o hazlo a mano con phpMyAdmin
#      importando sql/migracion_unificar.sql).
#   3. Instala y arranca el sincronizador de cuentas (mc4-cuentas.service):
#      la web, phpMyAdmin y el juego comparten las MISMAS cuentas (bcrypt).
#   4. Sustituye el antiguo proxy /panel/ (Node :5000) por un salto a
#      /servidor.php — ya no hay dos webs.
#
# Tras ejecutarlo:
#   · Entra en la web con una cuenta admin → botón PANEL ADMIN arriba.
#   · Poner admins:  UPDATE cuentas SET rol='admin' WHERE usuario='X';
#     (phpMyAdmin) o desde la propia web → ADMIN → «Hacer admin».
#
# Uso:  sudo bash unificar-web.sh
# Opcional:  IP_PUBLICA=…  DIR_CUENTAS=/ruta/…/datos/cuentas  sudo bash unificar-web.sh
# ============================================================================

set -u

ROJO='\033[0;31m'; VERDE='\033[0;32m'; AMAR='\033[1;33m'; NEUTRO='\033[0m'
ok()   { echo -e "${VERDE}[OK]${NEUTRO} $*"; }
info() { echo -e "${AMAR}[..]${NEUTRO} $*"; }
mal()  { echo -e "${ROJO}[MAL]${NEUTRO} $*"; }

if [ "$(id -u)" -ne 0 ]; then
    mal "Ejecuta como root:  sudo bash unificar-web.sh"; exit 1
fi

DIR_SCRIPT="$(cd "$(dirname "$0")" && pwd)"
FUENTE="$DIR_SCRIPT/web-publica"
[ -f "$FUENTE/public/servidor.php" ] && [ -f "$FUENTE/public/index.php" ] || {
    mal "No encuentro $FUENTE — descomprime el ZIP COMPLETO y lanza el script desde dentro."; exit 1
}

IP_PUBLICA="${IP_PUBLICA:-82.29.53.143}"
MC4_DIR="${MC4_DIR:-/var/www/mc4-publica}"
MC4_HTML="${MC4_HTML:-/var/www/html/MC4}"
FECHA="$(date +%Y%m%d-%H%M%S)"
BACKUP="/root/mc4-backup-unificar-$FECHA"
mkdir -p "$BACKUP"
echo "=== MC4 · UNIFICACIÓN de las dos webs en una — $FECHA ==="

# ── 0. ¿Dónde vive la web? (igual que el reparador del puerto 80) ───────────
CONF_IP=""
for f in /etc/apache2/sites-enabled/*; do
    [ -f "$f" ] || continue
    if grep -E '^[[:space:]]*Server(Alias|Name)' "$f" 2>/dev/null | grep -qw "$IP_PUBLICA"; then
        CONF_IP="$f"; break
    fi
done
WEBROOT="$MC4_DIR"
if [ -n "$CONF_IP" ]; then
    DOCROOT="$(grep -oP '(?<=DocumentRoot ")[^"]+' "$CONF_IP" | head -1 || true)"
    [ -z "$DOCROOT" ] && DOCROOT="$(grep -oP '(?<=DocumentRoot )[^\s"]+' "$CONF_IP" | head -1 || true)"
    if [ -n "$DOCROOT" ]; then
        WEBROOT="$DOCROOT"
        [ "$(basename "$DOCROOT" 2>/dev/null)" = "public" ] && WEBROOT="$(dirname "$DOCROOT")"
    fi
    info "Vhost de la IP: $(basename "$CONF_IP") · web en: $WEBROOT"
else
    info "Ningún vhost reclama la IP: uso la instalación estándar $MC4_DIR"
fi

PARECE_MC4=0
[ -f "$WEBROOT/public/index.php" ]             && PARECE_MC4=1
[ -f "$WEBROOT/includes/db.php" ]              && PARECE_MC4=1
[ -f "$WEBROOT/web-publica/public/index.php" ] && PARECE_MC4=1
if [ -d "$WEBROOT" ] && [ -n "$(ls -A "$WEBROOT" 2>/dev/null)" ] && [ "$PARECE_MC4" = 0 ]; then
    mal "$WEBROOT contiene otra web (sin rastros de MC4): no la toco."
    mal "Rutas admitidas: MC4_DIR=… sudo bash unificar-web.sh"
    exit 1
fi

info "Guardando backups en $BACKUP …"
[ -d "$WEBROOT" ]  && tar -czf "$BACKUP/webroot.tar.gz" -C "$(dirname "$WEBROOT")" "$(basename "$WEBROOT")" 2>/dev/null
[ -d "$MC4_HTML" ] && tar -czf "$BACKUP/html-MC4.tar.gz" -C /var/www/html "$(basename "$MC4_HTML")" 2>/dev/null
[ -n "$CONF_IP" ]  && cp -a "$CONF_IP" "$BACKUP/$(basename "$CONF_IP")"
tar -czf "$BACKUP/sites-apache.tar.gz" -C /etc/apache2 sites-available sites-enabled 2>/dev/null
ok "Backups listos."

# ── Funciones ───────────────────────────────────────────────────────────────
config_real() { [ -f "$1" ] && ! grep -q 'CAMBIA_ESTA_CLAVE' "$1"; }

restaurar_web() {
    local DEST="$1" PRESERVA=""
    if [ -f "$DEST/web-publica/public/index.php" ]; then
        info "$DEST: aplanando copia anidada…"
        cp -a "$DEST/web-publica/." "$DEST/"; rm -rf -- "$DEST/web-publica"
    fi
    if config_real "$DEST/includes/config.php"; then
        cp -a "$DEST/includes/config.php" "$BACKUP/config-real-$(basename "$DEST").php"
        PRESERVA=1
    fi
    # ¿La web vive ANIDADA (…/public/index.php + …/includes/) o APLANADA
    # (index.php junto a includes/, como en /var/www/html/MC4)? Se respeta
    # el layout que ya tenga el servidor.
    local DESTINO_PUBLICO="$DEST/public"
    [ -f "$DEST/index.php" ] && DESTINO_PUBLICO="$DEST"
    mkdir -p "$DESTINO_PUBLICO" "$DEST/includes" "$DEST/sql"
    cp -a "$FUENTE/public/." "$DESTINO_PUBLICO/"
    cp -a "$FUENTE/includes/." "$DEST/includes/"
    cp -a "$FUENTE/sql/." "$DEST/sql/"
    chown -R www-data:www-data "$DEST"
    if [ -n "$PRESERVA" ]; then
        cp -a "$BACKUP/config-real-$(basename "$DEST").php" "$DEST/includes/config.php"
        chown www-data:www-data "$DEST/includes/config.php"; chmod 640 "$DEST/includes/config.php"
        ok "$DEST actualizada (config.php real CONSERVADA)."
    else
        ok "$DEST actualizada."
    fi
}

# ── 1. Archivos actualizados (web unificada) ────────────────────────────────
echo
info "── 1. Archivos de la web ──"
restaurar_web "$WEBROOT"
if [ -d "$MC4_HTML" ] && { [ -d "$MC4_HTML/public" ] || [ -f "$MC4_HTML/includes/db.php" ]; }; then
    info "La copia de la subcarpeta $MC4_HTML también se actualiza (misma web)."
    restaurar_web "$MC4_HTML"
fi

# ── 1b. Web antigua (Node/MongoDB): apagar si sigue corriendo ───────────────
echo
info "── 1b. Web del servidor antigua (Node/MongoDB) ──"
if [ -f "$(dirname "$0")/apagar-web-vieja.sh" ]; then
    bash "$(dirname "$0")/apagar-web-vieja.sh"
else
    if command -v systemctl >/dev/null; then
        for SVC in $(systemctl list-units --type=service --all --no-legend 2>/dev/null \
                     | awk '{print $1}' | grep -Ei 'mc4.*(web|panel)|node|pm2' || true); do
            systemctl disable --now "$SVC" >/dev/null 2>&1 \
                && ok "Servicio antiguo apagado y desactivado: $SVC"
        done
        if systemctl disable --now mongod >/dev/null 2>&1; then
            ok "MongoDB (mongod) apagado y desactivado — ya no se usa."
        else
            info "MongoDB no estaba activo (normal si ya se quitó)."
        fi
    fi
    if pkill -f 'node app.js' 2>/dev/null; then
        ok "Proceso suelto «node app.js» detenido."
    fi
    info "Consejo: sube también apagar-web-vieja.sh y ejecútalo — limpia los restos"
    info "de Apache (ProxyPass) que aún «llaman» a la web vieja."
fi
info "La parte admin vive ahora DENTRO de la web única (/servidor.php)."

# ── 2. Migración SQL (columna rol, avatar y tabla chat) ─────────────────────
echo
info "── 2. Base de datos (columnas rol y avatar, tabla chat) ──"
CFG="$WEBROOT/includes/config.php"
if ! command -v php >/dev/null || ! command -v mysql >/dev/null; then
    mal "Falta php o mysql en consola: importa a mano en phpMyAdmin los archivos"
    mal "  $FUENTE/sql/migracion_unificar.sql        (columna rol)"
    mal "  $FUENTE/sql/migracion_chat_avatares.sql   (avatar + tabla chat)"
    mal "  (si dicen «Duplicate column/table», ya estaba aplicado)"
elif config_real "$CFG"; then
    DB_NOMBRE="$(php -r '$c=require $argv[1]; echo $c["db"]["nombre"];' "$CFG" 2>/dev/null)"
    DB_USUARIO="$(php -r '$c=require $argv[1]; echo $c["db"]["usuario"];' "$CFG" 2>/dev/null)"
    DB_CLAVE="$(php -r '$c=require $argv[1]; echo $c["db"]["clave"];' "$CFG" 2>/dev/null)"

    ROL_HAY="$(mysql -h127.0.0.1 -u"$DB_USUARIO" -p"$DB_CLAVE" -N -e \
        "SHOW COLUMNS FROM \`${DB_NOMBRE}\`.cuentas LIKE 'rol'" 2>/dev/null | head -1 || true)"
    if [ -n "$ROL_HAY" ]; then
        ok "La columna «rol» ya existe en la base de datos."
    else
        if mysql -h127.0.0.1 -u"$DB_USUARIO" -p"$DB_CLAVE" < "$FUENTE/sql/migracion_unificar.sql" 2>/dev/null; then
            ok "Migración aplicada: cuentas.rol creada (jugador/admin)."
        else
            mal "No pude aplicar la migración con esas claves — importa a mano en phpMyAdmin:"
            mal "  $FUENTE/sql/migracion_unificar.sql"
        fi
    fi

    AVA_HAY="$(mysql -h127.0.0.1 -u"$DB_USUARIO" -p"$DB_CLAVE" -N -e \
        "SHOW COLUMNS FROM \`${DB_NOMBRE}\`.cuentas LIKE 'avatar'" 2>/dev/null | head -1 || true)"
    if [ -n "$AVA_HAY" ]; then
        ok "La columna «avatar» ya existe."
    else
        if mysql -h127.0.0.1 -u"$DB_USUARIO" -p"$DB_CLAVE" < "$FUENTE/sql/migracion_chat_avatares.sql" 2>/dev/null; then
            ok "Migración aplicada: cuentas.avatar y tabla chat."
        else
            mal "No pude aplicar la migración del chat/avatares — importa a mano:"
            mal "  $FUENTE/sql/migracion_chat_avatares.sql"
        fi
    fi

    CHAT_HAY="$(mysql -h127.0.0.1 -u"$DB_USUARIO" -p"$DB_CLAVE" -N -e \
        "SHOW TABLES FROM \`${DB_NOMBRE}\` LIKE 'chat'" 2>/dev/null | head -1 || true)"
    if [ -z "$CHAT_HAY" ]; then
        mysql -h127.0.0.1 -u"$DB_USUARIO" -p"$DB_CLAVE" "$DB_NOMBRE" <<'SQL' >/dev/null 2>&1 \
            && ok "Tabla chat creada (faltaba a medias)." \
            || mal "Crea la tabla chat a mano: $FUENTE/sql/migracion_chat_avatares.sql"
CREATE TABLE IF NOT EXISTS `chat` (
  `id`        INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  `cuenta_id` INT UNSIGNED NOT NULL,
  `mensaje`   VARCHAR(500) NOT NULL,
  `estado`    ENUM('visible','borrado') NOT NULL DEFAULT 'visible',
  `momento`   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  KEY `ix_chat_orden` (`id`),
  KEY `ix_chat_cuenta` (`cuenta_id`, `momento`),
  CONSTRAINT `fk_chat_cuenta` FOREIGN KEY (`cuenta_id`) REFERENCES `cuentas` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SQL
    else
        ok "La tabla «chat» ya existe."
    fi
else
    mal "config.php tiene claves de ejemplo: repáralo primero (reparar-notfound-puerto80.sh)"
    mal "y luego importa $FUENTE/sql/migracion_unificar.sql y $FUENTE/sql/migracion_chat_avatares.sql por phpMyAdmin."
fi

# ── 3. Sincronizador de cuentas (web SQL ↔ juego) ───────────────────────────
echo
info "── 3. Sincronización de cuentas con el juego ──"
mkdir -p /opt/mc4
cp -a "$FUENTE/agente/sincronizar_cuentas.py" /opt/mc4/
CLAVE_SERV="$(php -r '$c=require $argv[1]; echo $c["clave_servidor"] ?? "";' "$CFG" 2>/dev/null || true)"
if ! config_real "$CFG" || [ -z "$CLAVE_SERV" ]; then
    CLAVE_SERV="CAMBIA_ESTA_CLAVE_DE_SERVIDOR"
    mal "Clave de servidor no disponible: edita /etc/systemd/system/mc4-cuentas.service"
fi
DIR_CUENTAS="${DIR_CUENTAS:-}"
if [ -z "$DIR_CUENTAS" ]; then
    for cand in /var/lib/mc4/datos/cuentas /var/lib/mc4-servidor/datos/cuentas \
                /opt/mc4/datos/cuentas /srv/mc4/datos/cuentas /root/datos/cuentas; do
        if [ -d "$cand" ]; then DIR_CUENTAS="$cand"; break; fi
    done
fi
if [ -z "$DIR_CUENTAS" ]; then
    while IFS= read -r d; do
        if [ -d "$(dirname "$d")/personajes" ] || compgen -G "$d/*.json" >/dev/null; then
            DIR_CUENTAS="$d"; break
        fi
    done < <(find /var/lib /opt /srv /root /home -maxdepth 5 -type d -name cuentas 2>/dev/null)
fi
if [ -n "$DIR_CUENTAS" ]; then
    ok "Directorio de cuentas del juego: $DIR_CUENTAS"
else
    DIR_CUENTAS="/var/lib/mc4/datos/cuentas"
    mal "No encontré el directorio de cuentas del juego: edita DIR_CUENTAS en"
    mal "  /etc/systemd/system/mc4-cuentas.service  (es …/datos/cuentas del servidor Go)"
fi
cat > /etc/systemd/system/mc4-cuentas.service <<EOF
[Unit]
Description=MC4 — Sincroniza cuentas entre la web (MySQL) y el servidor de juego
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
Environment=WEB_URL=http://$IP_PUBLICA
Environment=CLAVE_SERVIDOR=$CLAVE_SERV
Environment=DIR_CUENTAS=$DIR_CUENTAS
ExecStart=/usr/bin/python3 /opt/mc4/sincronizar_cuentas.py --web \${WEB_URL} --clave \${CLAVE_SERVIDOR} --dir \${DIR_CUENTAS} --intervalo 300
Restart=always
RestartSec=15

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now mc4-cuentas.service >/dev/null 2>&1 && ok "Servicio mc4-cuentas.service activo (sincroniza cada 5 min)." \
    || mal "El servicio no arrancó: journalctl -u mc4-cuentas -n 20"

# ── 4. /panel/ → servidor.php (adiós a la web separada de :5000) ────────────
echo
info "── 4. Antiguo /panel/ (Node :5000) ──"
if [ -n "$CONF_IP" ] && grep -q 'ProxyPass /panel/' "$CONF_IP"; then
    sed -i -e 's|^\([[:space:]]*ProxyPass /panel/.*\)$|# UNIFICADO: \1|' \
           -e 's|^\([[:space:]]*ProxyPassReverse /panel/.*\)$|# UNIFICADO: \1|' "$CONF_IP"
    if grep -q 'ProxyPreserveHost' "$CONF_IP" && ! grep -q 'RedirectMatch.*servidor\.php' "$CONF_IP"; then
        sed -i "0,/^[[:space:]]*ProxyPreserveHost/s||    RedirectMatch permanent ^/panel/\$ http://$IP_PUBLICA/servidor.php\n&|" "$CONF_IP"
    fi
    ok "El /panel/ antiguo ahora salta a /servidor.php (la parte admin de ESTA web)."
else
    info "No hay proxy /panel/ que cambiar (nada que hacer)."
fi

# ── 5. Configtest + recarga con rollback ────────────────────────────────────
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

# ── 6. Resumen ──────────────────────────────────────────────────────────────
sleep 2
COD_WEB="$(curl -s -m 8 -o /dev/null -w '%{http_code}' "http://$IP_PUBLICA/" || true)"
echo
echo "════════ UNIFICACIÓN COMPLETADA ════════"
echo "  Una sola web (http://$IP_PUBLICA/ → $COD_WEB):"
echo "    · Cuentas: misma tabla SQL para web, APK, phpMyAdmin y juego."
echo "    · Admins: entra con una cuenta admin → botón PANEL ADMIN arriba,"
echo "      o secciones SERVIDOR / ADMIN del menú (servidor.php y admin.php)."
echo "    · Poner un admin por phpMyAdmin:"
echo "        UPDATE cuentas SET rol='admin' WHERE usuario='TUUSUARIO';"
echo "    · Cuentas del juego ↔ web: servicio mc4-cuentas.service (cada 5 min)."
echo "    · El Node/MongoDB de :5000 ya NO hace falta (puedes pararlo)."
echo
echo "Backups: $BACKUP"
