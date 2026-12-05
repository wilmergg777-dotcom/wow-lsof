#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════
# MC4 · APAGAR LA WEB VIEJA (Node/MongoDB) Y LIMPIAR SUS RESTOS
#
# ¿Por qué existe? Porque la parte admin ahora vive DENTRO de la web única
# (PHP): /servidor.php con tu cuenta admin. Pero si en el VPS sigue vivo el
# servidor Node antiguo (o Apache sigue teniendo un ProxyPass que lo llama),
# al entrar a http://TU-IP/admin verás errores como:
#     Error: ENOENT: no such file or directory, stat
#     '/var/www/html/web-MC4/backend/admin/panel.html'
# Eso es Node (no PHP): este script lo apaga, lo desactiva del arranque,
# comenta sus ProxyPass en Apache y lo verifica.
#
# Uso:    sudo bash apagar-web-vieja.sh
# Es seguro para repetirlo (todo es "best effort" y con copia de seguridad).
#
# Después de esto, el panel entra por:
#     http://TU-IP/servidor.php   (o el botón PANEL ADMIN en la web)
# ═══════════════════════════════════════════════════════════════════════

set -u

# Rutas configurables (para poder probarlo fuera del VPS)
DIR_SYSTEMD="${DIR_SYSTEMD:-/etc/systemd/system}"
DIRS_APACHE="${DIRS_APACHE:-/etc/apache2/sites-available /etc/apache2/conf-available}"

ok()   { echo "  ✓ $*"; }
info() { echo "  · $*"; }
mal()  { echo "  ✕ $*"; }

if [ "${MC4_SALTAR_ROOT:-0}" != "1" ] && [ "$(id -u)" != "0" ]; then
    mal "Ejecuta con sudo: sudo bash apagar-web-vieja.sh"
    exit 1
fi

echo "── 1. Servicios systemd de la web vieja (Node) ──"
# Busca archivos .service cuyo ExecStart arranque node/npm/pm2 o que apunten
# a las carpetas de la web vieja. NUNCA toca mc4-cuentas.service (nuestro
# sincronizador de cuentas, en Python) ni nada que no sea la web vieja.
ENCONTRADOS=0
if [ -d "$DIR_SYSTEMD" ]; then
    for U in "$DIR_SYSTEMD"/*.service; do
        [ -f "$U" ] || continue
        NOMBRE="$(basename "$U")"
        [ "$NOMBRE" = "mc4-cuentas.service" ] && continue
        if grep -qE 'ExecStart=.*(node |node$|npm |pm2 |/bin/node)|web-MC4|web_MC4' "$U" 2>/dev/null \
           || (grep -qiE 'execstart=.*node' "$U" 2>/dev/null && grep -qiE 'mc4|panel|backend' "$U" 2>/dev/null); then
            ENCONTRADOS=$((ENCONTRADOS+1))
            if systemctl disable --now "$NOMBRE" >/dev/null 2>&1; then
                ok "Servicio viejo apagado y desactivado del arranque: $NOMBRE"
            else
                info "No pude apagar $NOMBRE con systemctl (¿ya estaba apagado?)"
            fi
        fi
    done
    [ "$ENCONTRADOS" = 0 ] && ok "Ningún servicio systemd de la web vieja."
else
    info "Sin carpeta systemd ($DIR_SYSTEMD): nada que revisar."
fi

echo "── 2. pm2 ──"
if command -v pm2 >/dev/null 2>&1; then
    if pm2 list 2>/dev/null | grep -qE 'online|stopped|errored'; then
        pm2 kill >/dev/null 2>&1 && ok "pm2 detenido por completo (pm2 kill)."
    else
        ok "pm2 instalado pero sin procesos."
    fi
else
    ok "pm2 no está instalado."
fi

echo "── 3. Procesos node sueltos de la web vieja ──"
if command -v pgrep >/dev/null 2>&1; then
    MATADOS=0
    while IFS= read -r PID; do
        [ -n "$PID" ] || continue
        COMANDO="$(ps -p "$PID" -o args= 2>/dev/null | head -c 140)"
        MATADOS=$((MATADOS+1))
        if kill "$PID" 2>/dev/null; then
            ok "Proceso node detenido (pid $PID): $COMANDO"
        else
            info "No pude detener el pid $PID: $COMANDO"
        fi
    done < <(pgrep -f node 2>/dev/null | while read -r P; do
                 ps -p "$P" -o args= 2>/dev/null \
                    | grep -Ei 'web-MC4|web_mc4|backend|mc4.*(panel|serv|web)|app\.js|server\.js|panel\.js' \
                    | awk '{print $1}'
             done)
    [ "$MATADOS" = 0 ] && ok "Ningún proceso node de la web vieja corriendo."
else
    info "pgrep no disponible: salto la búsqueda de procesos."
fi

echo "── 4. MongoDB (ya no se usa) ──"
if command -v systemctl >/dev/null 2>&1; then
    if systemctl disable --now mongod >/dev/null 2>&1; then
        ok "MongoDB (mongod) apagado y desactivado del arranque."
    else
        ok "MongoDB no estaba activo (normal si ya se quitó)."
    fi
fi

echo "── 5. Restos de proxy en Apache (lo que «llama» a la web vieja) ──"
LIMPIADOS=0
for f in $DIRS_APACHE/*.conf /etc/apache2/apache2.conf; do
    [ -f "$f" ] || continue
    if grep -qE '^\s*ProxyPass(Match|Reverse)?\b|^\s*BalancerMember\b' "$f" 2>/dev/null; then
        cp -a "$f" "$f.pre-apagar-web-vieja"
        # comenta todas las líneas de proxy (con su <Location> queda inerte)
        sed -i -E 's/^([[:space:]]*)(ProxyPass|ProxyPassMatch|ProxyPassReverse|BalancerMember)\b/# APAGADA-WEB-VIEJA: \1\2/' "$f"
        LIMPIADOS=$((LIMPIADOS+1))
        ok "Proxy del panel viejo comentado en $f  (copia: $f.pre-apagar-web-vieja)"
    fi
done
[ "$LIMPIADOS" = 0 ] && ok "Apache no tiene ProxyPass hacia la web vieja."
if command -v systemctl >/dev/null 2>&1; then
    if [ "$LIMPIADOS" -gt 0 ] && systemctl is-active --quiet apache2 2>/dev/null; then
        systemctl reload apache2 >/dev/null 2>&1 && ok "Apache recargado."
    fi
fi

echo "── 6. Verificación ──"
if command -v pgrep >/dev/null 2>&1 && pgrep -f node >/dev/null 2>&1; then
    info "Queda vivo algún proceso node (revisa si es tuyo):"
    pgrep -af node 2>/dev/null | head -5 | sed 's/^/      /'
else
    ok "No queda ningún proceso node corriendo."
fi
if command -v curl >/dev/null 2>&1 && curl -s -o /dev/null -m 4 "http://127.0.0.1/" 2>/dev/null; then
    CODIGO="$(curl -s -o /dev/null -w '%{http_code}' -m 4 "http://127.0.0.1/servidor.php")"
    if [ "$CODIGO" = "200" ] || [ "$CODIGO" = "302" ]; then
        ok "La web única responde: /servidor.php → HTTP $CODIGO (el panel de admin de verdad)."
    else
        info "/servidor.php responde HTTP $CODIGO (revisa el DocumentRoot si no es la web MC4)."
    fi
fi

echo
echo "LISTO. Entra al panel admin con tu cuenta en:  http://TU-IP/servidor.php"
echo "(el botón PANEL ADMIN de la web te lleva ahí; la ruta vieja /admin ya no existe)"
