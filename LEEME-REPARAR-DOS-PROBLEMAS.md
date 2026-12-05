# MC4 — LOS DOS PROBLEMAS Y CÓMO SE ARREGLAN (un solo comando)

Estado que cuentas ahora mismo:

| Problema | Síntoma | Causa |
| --- | --- | --- |
| 1 | `https://astroio.duckdns.org/MC4/` → **403 Forbidden** | La web copiada en `/var/www/html/MC4` no tiene índice en su raíz: la entrada real es `MC4/public/index.php`. Sin el router `.htaccess`/Alias, Apache no encuentra qué servir. |
| 2 | `http://82.29.53.143/` (puerto 80) → **Not Found … Apache/2.4.68 (Debian)** | Al borrar y volver a copiar la carpeta de la web, quedó MAL colocada o incompleta. El vhost que atiende la IP tiene `DocumentRoot /var/www/mc4-publica/public`; si esa carpeta no está exactamente ahí (p. ej. copiada anidada como `mc4-publica/web-publica/public`), Apache responde **404 Not Found**. Si además se perdió `includes/config.php` (las claves de MySQL), la web tampoco podría hablar con la base de datos. |

OJO: borrar `MC4` no afecta al juego en sí ni al panel — solo a las webs.
El servidor de partidas, el supernodo n2n y el panel (puerto 5000) siguen
funcionando sin la web; la web es la vitrina y la API de login de la APK.

---

## LA SOLUCIÓN — un solo comando (con este ZIP descomprimido en el VPS)

1. Sube este ZIP al VPS (FileZilla/SCP), por ejemplo a `/root/`.
2. Descomprímelo y ejecuta:

   ```bash
   unzip mc4-fix-dos-problemas.zip -d mc4-fix
   cd mc4-fix
   sudo bash reparar-web-mc4.sh
   ```

3. Al final imprime el resultado:

   ```
   http://82.29.53.143/              → 200   (antes Not Found)
   http://82.29.53.143/api/health.php → 200   (web + MySQL OK)
   https://astroio.duckdns.org/MC4/  → 200   (antes 403)
   ```

### Qué hace exactamente `reparar-web-mc4.sh` (todo con backup)

- **Problema 2 (puerto 80):**
  - Restaura la web en `/var/www/mc4-publica` desde la carpeta
    `web-publica/` del ZIP. Si la copia estaba **anidada**
    (`mc4-publica/web-publica/…`), la aplana a su sitio — esa es la causa
    más típica del «Not Found» tras volver a copiar.
  - Recupera las claves de MySQL desde `/root/mc4-web-instalacion.txt`
    (el resumen que dejó el instalador). Si no valen o no existe, y MySQL
    acepta root por socket, **regenera** usuario/clave y tablas, guarda las
    claves nuevas en `/root/mc4-reparacion-claves.txt` y actualiza el
    agente para que sigan coincidiendo.
  - Si el vhost `/etc/apache2/sites-available/mc4-publica.conf` se borró,
    lo recrea ADITIVO (la IP y `mc4.duckdns.org` responden la web de MC4;
    Xnova, royalbet y la tienda no se tocan) y lo activa.
  - Restaura el agente en `/opt/mc4` si se borró.
- **Problema 1 (astroio/MC4):**
  - Restaura los archivos en `/var/www/html/MC4` y coloca el router
    `.htaccess` + el shim `index.php` (conservando tu `config.php` real).
  - Ejecuta `instalar-alias-subcarpeta.sh`, que añade el
    `Alias /MC4/ → public/` al vhost de astroio (la solución definitiva
    aunque tu Apache ignore los `.htaccess`).
- **Seguridad de siempre:** guarda copia de TODO lo que toca en
  `/root/mc4-backup-repara-<fecha>/`, prueba Apache con `configtest` antes
  de recargar y revierte si algo falla.

## Si prefieres hacerlo a mano (sin el script)

### Problema 2 (Not Found, puerto 80)

1. Comprueba dónde está la web: el vhost espera `public/index.php` EN
   `/var/www/mc4-publica/public/`. Si la copiaste como
   `/var/www/mc4-publica/web-publica/public/`, muévela un nivel arriba:
   ```bash
   cp -a /var/www/mc4-publica/web-publica/. /var/www/mc4-publica/
   rm -rf /var/www/mc4-publica/web-publica
   ```
2. `includes/config.php` debe tener la clave REAL de MySQL (no
   `CAMBIA_ESTA_CLAVE_MYSQL`). La tienes en `/root/mc4-web-instalacion.txt`
   (línea «Contraseña:») si borraste la generada.
3. Comprueba que existe el vhost:
   `ls /etc/apache2/sites-enabled/ | grep mc4` — si no está, recrea
   `mc4-publica.conf` (plantilla en `web-publica/INSTALL.md`, Camino B).
4. `apache2ctl configtest && systemctl reload apache2`.

### Problema 1 (403, astroio/MC4)

Sube a `/var/www/html/MC4/` los DOS archivos de la carpeta
`fix-403-solo-2-archivos/` de este ZIP (`.htaccess` e `index.php`), o
ejecuta `sudo bash instalar-alias-subcarpeta.sh` para la vía Apache.

## Comprobación final

| URL | Esperado |
| --- | --- |
| `http://82.29.53.143/` | Portada de MC4 (200) |
| `http://82.29.53.143/api/health.php` | `{"status":"ok",...}` (200) — esta API es la que usa la APK para el login |
| `http://82.29.53.143/api/login.php` (POST) | login de la APK funcionando otra vez |
| `https://astroio.duckdns.org/MC4/` | Portada de MC4 (200) |
| `https://astroio.duckdns.org/MC4/includes/config.php` | **403** (protegido por el router) |
| `https://astroio.duckdns.org/` (Xnova) | igual que siempre, sin cambios |

## Qué cambió en el repo (rama `mc4`, commit `acbdf16`)

- `reparar-web-mc4.sh` — NUEVO (reparador de los dos problemas).
- `web-publica/.htaccess` + `web-publica/index.php` — router y shim para
  subcarpeta (del fix anterior).
- `instalar-alias-subcarpeta.sh` — Alias de Apache para `/MC4/`.
- `web-publica/INSTALL.md` — secciones «Servir en SUBCARPETA» y
  «Reparar la web tras un borrado o error».
