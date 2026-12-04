#!/usr/bin/env bash
# ============================================================================
# MC4 — Alias de Apache para servir la web en una SUBCARPETA del vhost
#       existente  (p. ej. https://astroio.duckdns.org/MC4/)
#
# El problema que resuelve:
#   La web MC4 copiada en /var/www/html/MC4/ NO tiene un index en su raíz:
#   su entrada real es /var/www/html/MC4/public/index.php. Apache busca el
#   índice en /var/www/html/MC4/, no lo encuentra y responde 403 Forbidden.
#
# Qué hace este script (aditivo, no toca ningún otro sitio):
#   1. Localiza el/los vhost que sirven /var/www/html (el de astroio/Xnova)
#   2. Les añade DENTRO del bloque <VirtualHost>:
#        Alias /MC4/ /var/www/html/MC4/public/
#        <Directory /var/www/html/MC4/public> … </Directory>
#      para que /MC4/ se sirva directamente desde public/ (donde vive el
#      index.php). Xnova, la tienda y royalbet siguen igual.
#   3. Si PHP se sirve por php-fpm, conecta el handler en ese Directory.
#   4. apache2ctl configtest ANTES de recargar; si falla, restauración.
#
# Uso (en el VPS, como root):
#   sudo bash instalar-alias-subcarpeta.sh
#
# Variables opcionales:
#   MC4_CARPETA=/var/www/html/MC4   → carpeta donde está copiada la web
#   MC4_CONF=/ruta/vhost.conf       → conf concreto (si la autodetección falla)
# ============================================================================

set -u

ROJO='\033[0;31m'; VERDE='\033[0;32m'; AMAR='\033[1;33m'; NEUTRO='\033[0m'
ok()   { echo -e "${VERDE}[OK]${NEUTRO} $*"; }
info() { echo -e "${AMAR}[..]${NEUTRO} $*"; }
mal()  { echo -e "${ROJO}[MAL]${NEUTRO} $*"; }

if [ "$(id -u)" -ne 0 ]; then
    mal "Ejecuta como root:  sudo bash instalar-alias-subcarpeta.sh"; exit 1
fi
command -v apache2 >/dev/null || { mal "No hay Apache (apache2). ¿Es el VPS correcto?"; exit 1; }

CARPETA_MC4="${MC4_CARPETA:-/var/www/html/MC4}"
if [ ! -f "$CARPETA_MC4/public/index.php" ]; then
    mal "No encuentro $CARPETA_MC4/public/index.php — esa es la entrada real de la web."
    mal "Si la web está en otra carpeta: MC4_CARPETA=/ruta sudo bash instalar-alias-subcarpeta.sh"
    exit 1
fi
SEGMENTO="$(basename "$CARPETA_MC4")"          # p. ej. MC4  →  URL /MC4/
FECHA="$(date +%Y%m%d-%H%M%S)"
BACKUP="/root/mc4-backup-alias-$FECHA"
mkdir -p "$BACKUP"
echo "=== MC4 · Alias de subcarpeta — $FECHA ==="
info "Objetivo: /$SEGMENTO/  →  $CARPETA_MC4/public/"

# ── 1. Handler de PHP (igual que instalar-web-publica.sh) ───────────────────
BLOQUE_PHP=""
if apache2ctl -M 2>/dev/null | grep -qE 'php[0-9]'; then
    ok "PHP por mod_php: el Directory hereda PHP sin más."
else
    SOCK_FPM="$(ls -1 /run/php/php*-fpm.sock 2>/dev/null | head -1 || true)"
    if [ -n "$SOCK_FPM" ]; then
        BLOQUE_PHP="    <FilesMatch \\.php\$>
        SetHandler \"proxy:unix:$SOCK_FPM|fcgi://localhost\"
    </FilesMatch>"
        ok "PHP por php-fpm ($SOCK_FPM) conectado al Directory."
    else
        mal "No vi mod_php ni php-fpm: si los .php salen como texto, revisa PHP."
    fi
fi

# ── 2. Localizar las confs que sirven /var/www/html ─────────────────────────
DOCS_ABS="/var/www/html"
if [ -n "${MC4_CONF:-}" ]; then
    CONFS="$(ls -1 "$MC4_CONF")"
else
    CONFS="$(grep -lE "DocumentRoot[[:space:]]+\"?${DOCS_ABS}/?\"?([[:space:]]|$)" /etc/apache2/sites-enabled/* 2>/dev/null || true)"
fi
if [ -z "$CONFS" ]; then
    mal "Ningún vhost de sites-enabled sirve $DOCS_ABS."
    mal "Pásame la conf a mano: MC4_CONF=/etc/apache2/sites-enabled/mi-sitio.conf sudo bash instalar-alias-subcarpeta.sh"
    exit 1
fi
info "Confs candidatas:"; for c in $CONFS; do info "  $c"; done

# ── 3. Insertar el Alias dentro de cada <VirtualHost> afectado ──────────────
ALIAS_BLOQUE="/tmp/mc4-alias-bloque.$$.conf"
cat > "$ALIAS_BLOQUE" <<EOF

    # ── Web pública MC4 (añadido por instalar-alias-subcarpeta.sh $FECHA) ──
    # /$SEGMENTO/ se sirve desde public/ (ahí vive el index.php de verdad).
    Alias /$SEGMENTO/ $CARPETA_MC4/public/

    <Directory $CARPETA_MC4/public>
        Options -Indexes
        AllowOverride All
        Require all granted
$BLOQUE_PHP
    </Directory>
EOF

CAMBIOS=0
for CONF in $CONFS; do
    if grep -qE "^[[:space:]]*Alias[[:space:]]+/$SEGMENTO/" "$CONF"; then
        ok "$CONF ya tiene el Alias /$SEGMENTO/ — no lo repito."
        continue
    fi
    cp -a "$CONF" "$BACKUP/$(basename "$CONF")"
    awk -v bloque="$ALIAS_BLOQUE" '
        /^[[:space:]]*<VirtualHost/ { invh = 1; docroot = 0 }
        invh && /DocumentRoot[[:space:]]+"?\/var\/www\/html\/?"?([[:space:]]|$)/ { docroot = 1 }
        /^[[:space:]]*<\/VirtualHost>/ {
            if (invh && docroot) { while ((getline line < bloque) > 0) print line; close(bloque) }
            invh = 0; docroot = 0
        }
        { print }
    ' "$CONF" > "$CONF.tmp" && mv "$CONF.tmp" "$CONF"
    if grep -qE "^[[:space:]]*Alias[[:space:]]+/$SEGMENTO/" "$CONF"; then
        ok "Alias /$SEGMENTO/ añadido en $CONF (copia previa en $BACKUP)"
        CAMBIOS=$((CAMBIOS+1))
    else
        mal "No pude insertar el Alias en $CONF — revísalo a mano."
    fi
done
rm -f "$ALIAS_BLOQUE"

if [ "$CAMBIOS" -eq 0 ]; then
    info "No hubo cambios que aplicar."; exit 0
fi

# ── 4. Probar la configuración y recargar (rollback si falla) ───────────────
if apache2ctl configtest 2>/dev/null | grep -q "Syntax OK"; then
    systemctl reload apache2 && ok "Apache recargado."
else
    mal "Apache dio error de configuración: restaurando copia de seguridad…"
    for CONF in $CONFS; do
        [ -f "$BACKUP/$(basename "$CONF")" ] && cp -a "$BACKUP/$(basename "$CONF")" "$CONF"
    done
    systemctl reload apache2
    mal "Restaurado. Revisa la conf a mano y vuelve a intentarlo."
    exit 1
fi

# ── 5. Comprobación ─────────────────────────────────────────────────────────
sleep 2
PRUEBA="$(curl -sk -m 8 -o /dev/null -w '%{http_code}' "https://127.0.0.1/$SEGMENTO/" || true)"
[ "$PRUEBA" = "200" ] || PRUEBA="$(curl -s -m 8 -o /dev/null -w '%{http_code}' -H "Host: astroio.duckdns.org" "http://127.0.0.1/$SEGMENTO/" || true)"
if [ "$PRUEBA" = "200" ]; then
    ok "¡Listo! /$SEGMENTO/ responde 200 (antes 403)."
else
    mal "Aún no responde 200 (código: $PRUEBA). Si tu vhost es solo HTTPS con
otro ServerName, abre la URL desde fuera y revisa los logs:"
    mal "  tail -n 20 /var/log/apache2/*error*.log"
fi
echo
echo "Prueba desde tu navegador:  https://astroio.duckdns.org/$SEGMENTO/"
echo "Alternativa sin tocar Apache: sube el .htaccess + index.php que ya trae"
echo "web-publica/ a $CARPETA_MC4/ (ver INSTALL.md → «Servir la web en una SUBCARPETA»)."
