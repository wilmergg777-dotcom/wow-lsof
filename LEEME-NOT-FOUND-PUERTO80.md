# MC4 — ARREGLAR EL «Not Found» EN http://82.29.53.143/ (PUERTO 80)

> Este fix es SOLO para el problema pendiente (el 403 de
> `astroio.duckdns.org/MC4/` ya está resuelto — este script no toca eso).

## El problema

Al abrir `http://82.29.53.143/` (puerto 80) Apache responde:

```
Not Found
The requested URL was not found on this server.
Apache/2.4.68 (Debian) Server at 82.29.53.143 Port 80
```

**Por qué pasa:** borraste la carpeta de la web del servidor y volviste a
copiar las cosas. El vhost de Apache que atiende la IP busca los archivos
en UNA carpeta concreta (su `DocumentRoot`, normalmente
`/var/www/mc4-publica/public`). Al volver a copiar, la web quedó en otro
sitio (típico: anidada, `mc4-publica/web-publica/public`) o incompleta, así
que Apache no encuentra ningún `index.php` en la carpeta que le toca servir
y responde **404 Not Found**. Si además se perdió `includes/config.php`
(las claves de MySQL), la web tampoco podría hablar con la base de datos.

## La solución — un comando

1. Sube este ZIP al VPS (FileZilla/SCP) y descomprímelo:

   ```bash
   unzip mc4-arreglar-not-found-puerto80.zip -d mc4-fix && cd mc4-fix
   ```

2. (Opcional, recomendado) Solo diagnostico, sin cambiar nada:

   ```bash
   sudo SOLO_DIAGNOSTICO=1 bash reparar-notfound-puerto80.sh
   ```

   Te dirá qué vhost reclama la IP, cuál es su `DocumentRoot` y qué hay ahí.

3. Reparación:

   ```bash
   sudo bash reparar-notfound-puerto80.sh
   ```

4. Al final imprime el resultado:

   ```
   http://82.29.53.143/                → 200   (antes Not Found)
   http://82.29.53.143/api/health.php  → 200   (web + MySQL OK — el login de la APK vuelve a funcionar)
   ```

## Qué hace exactamente el script (todo con backup, sin tocar otras webs)

- **Diagnostica** qué vhost de Apache reclama la IP y lee su `DocumentRoot`
  real (no asume rutas).
- **Restaura la web EN LA CARPETA QUE PIDE ESE VHOST** desde `web-publica/`:
  - si la copia quedó **anidada** (`…/web-publica/…`), la aplana;
  - si faltaban archivos, los restaura;
  - **conserva tu `config.php` real** si tiene claves válidas.
- **Recupera las claves de MySQL** si `config.php` se perdió o trae las de
  ejemplo del repo: primero las lee de `/root/mc4-web-instalacion.txt`
  (resumen del instalador) y las verifica; si no valen, y MySQL acepta
  root por socket, regenera usuario/clave/tablas y deja las claves nuevas
  en `/root/mc4-reparacion-claves.txt` (actualizando el agente systemd si
  cambia la clave de servidor).
- **Si ningún vhost reclama la IP** (se borró la conf): restaura la web en
  `/var/www/mc4-publica` y recrea el vhost `mc4-publica` ADITIVO con
  `ServerAlias` de la IP — Xnova, royalbet y la tienda no se tocan.
- **Corrige el `DocumentRoot`** si apunta a una carpeta sin `index.php`
  cuando la web sí está en su subcarpeta `public/`.
- Restaura el agente en `/opt/mc4` si se borró.
- Prueba Apache con `configtest` antes de recargar (rollback si falla) y
  guarda copias de todo en `/root/mc4-backup-puerto80-<fecha>/`.

## Seguridad del script

- Si la carpeta que reclama el vhost contiene **otra web** (no MC4), NO la
  toca: te muestra qué hay dentro y se detiene.
- No borra nada de la base de datos; si faltan tablas las recrea desde
  `sql/mc4_web.sql`.

## Si prefieres hacerlo a mano

1. Mira qué vhost reclama la IP y su DocumentRoot:
   ```bash
   apache2ctl -S
   grep -r "82.29.53.143" /etc/apache2/sites-enabled/
   ```
2. La web debe estar EXACTAMENTE así: `<DocumentRoot>/../public/index.php`
   (p. ej. `/var/www/mc4-publica/public/index.php`). Si la copiaste como
   `mc4-publica/web-publica/…`, súbela un nivel:
   ```bash
   cp -a /var/www/mc4-publica/web-publica/. /var/www/mc4-publica/
   rm -rf /var/www/mc4-publica/web-publica
   chown -R www-data:www-data /var/www/mc4-publica
   ```
3. `includes/config.php` debe tener la clave REAL de MySQL (no
   `CAMBIA_ESTA_CLAVE_MYSQL`). La tienes en `/root/mc4-web-instalacion.txt`.
4. `apache2ctl configtest && systemctl reload apache2`

## Qué cambió en el repo (rama `mc4`)

- `reparar-notfound-puerto80.sh` — NUEVO (este reparador enfocado).
- `reparar-web-mc4.sh` — el reparador combinado de los dos problemas (sigue
  disponible, por si algún día lo necesitas).
