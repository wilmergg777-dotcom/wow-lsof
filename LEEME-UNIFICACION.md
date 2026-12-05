# MC4 · WEB UNIFICADA — Una sola web, una sola base de datos

Antes había DOS webs separadas:

| | Antes | Ahora |
| --- | --- | --- |
| Web pública | PHP + MySQL (`mc4_web`) | **LA WEB ÚNICA** (una carpeta) |
| Web del servidor | Node :5000 + React + **MongoDB** (datos aparte) | **DENTRO de la web única**: secciones SERVIDOR y ADMIN, alimentadas por la misma MySQL |
| Cuentas del juego | archivos `.json` del servidor Go (separadas) | **las mismas que la web**: sincronizadas con MySQL cada 5 min |

## Cómo funciona ahora

1. **Un solo sitio:** `http://82.29.53.143/` (la web pública). La web del
   servidor ya no es una web aparte: la página `servidor.php` (estado del
   servidor, partidas en vivo, salas, estadísticas de la BD) y `admin.php`
   (gestión de cuentas) viven dentro de la misma web y de la misma base de
   datos SQL.
2. **Roles admin:** la tabla `cuentas` tiene una columna nueva
   `rol` = `jugador` (por defecto) o `admin`. Cuando un admin entra en la
   web, arriba aparece el botón **PANEL ADMIN** y el menú añade SERVIDOR y
   ADMIN — el botón salta a la parte admin, todo dentro de la misma web.
3. **Los admins se crean por SQL/phpMyAdmin o desde la propia web:**
   - phpMyAdmin:
     ```sql
     UPDATE cuentas SET rol = 'admin' WHERE usuario = 'TUUSUARIO';
     ```
   - o entra un admin y en **ADMIN → CREAR CUENTA** elige rol `admin`.
4. **El servidor de juego también trabaja con SQL:** el servicio
   `mc4-cuentas.service` sincroniza cada 5 minutos:
   - **Web/phpMyAdmin → juego:** las cuentas creadas en la web (y sus
     cambios de contraseña) se escriben en los `.json` del juego (mismo
     formato bcrypt — la misma clave sirve en web y en el juego).
   - **Juego → web:** las cuentas creadas dentro del juego entran en MySQL
     (tabla `cuentas`, rol `jugador`), así se ven en phpMyAdmin y en la web.
   - Los personajes nunca se tocan; solo cuentas y contraseñas.
5. **phpMyAdmin** sigue siendo la vista de TODO: cuentas (y su rol),
   partidas, sesiones… ahora también lo que antes estaba en MongoDB ya no
   existe — todo es la misma base de datos `mc4_web`.

## Cómo se instala (un comando)

Con el ZIP descomprimido en el VPS:

```bash
sudo bash unificar-web.sh
```

El script: detecta dónde vive tu web, actualiza los archivos (conserva tu
`config.php` real), aplica la migración SQL de la columna `rol`, instala y
arranca el sincronizador, y convierte el viejo `/panel/` en un salto a
`/servidor.php`. Con backups y `configtest` de Apache. Opcional:
`DIR_CUENTAS=/ruta/…/datos/cuentas sudo bash unificar-web.sh` si no encuentra
el directorio de cuentas del juego (también te avisa).

## Comprobación rápida

| URL / cosa | Esperado |
| --- | --- |
| `http://82.29.53.143/` | La web única (200) — y SIN IP del VPS ni datos de la VPN |
| Portada siendo admin | Botón **PANEL ADMIN** también en la portada |
| Entrar como admin → perfil | Botón **ABRIR WEB DEL SERVIDOR** + **GESTIONAR CUENTAS** |
| Barra superior siendo admin | Botón rojo **PANEL ADMIN** |
| `http://82.29.53.143/servidor.php` sin ser admin | «Esa sección es solo para administradores» |
| `journalctl -u mc4-cuentas -n 5` | «DESCARGA: N cuentas … SUBIDA: …» cada 5 min |
| `http://82.29.53.143/panel/` | Redirige a `/servidor.php` |
| phpMyAdmin → cuentas | columna `rol` con jugador/admin |

## Privacidad: nada del VPS en las páginas públicas

La portada ya NO muestra el IP del VPS, ni el puerto de la VPN, ni el nombre
de la comunidad n2n (Hin2n / EasyN2N). Ahora solo dice: «si el juego te pide
datos de la VPN, pídelos al administrador en privado». Esos datos los
mantienes tú (WhatsApp/Discord a cada jugador) — nadie ajeno debe verlos.
La tabla de partidas pública nunca mostró la IP interna; esa columna solo
se ve en `servidor.php`, que es solo para admins.

## ¿Puedo borrar la carpeta vieja del panel admin (Node/MongoDB)? — SÍ

Ya no hace falta nada de eso: el código del panel antiguo (`web/mc4` React y
`web/backend` Node) salió del repo en esta misma rama (sigue en el historial
de git por si algún día hiciera falta) y en el VPS se borra a mano. Tras
ejecutar `unificar-web.sh` y comprobar que la web única funciona con tu
cuenta admin:

```bash
# 1. Para el panel viejo si corría como servicio o proceso suelto:
systemctl list-units --type=service | grep -iE "mc4|node|pm2"   # localiza el nombre
systemctl disable --now <nombre-del-servicio-del-panel>          # si existía
pkill -f "node app.js" 2>/dev/null                               # si estaba suelto

# 2. MongoDB ya NO se usa: se puede parar y desactivar
systemctl disable --now mongod 2>/dev/null || true

# 3. Borra la carpeta del panel viejo (la que tenía app.js y la build de React).
#    NO es /var/www/mc4-publica — esa es la WEB ÚNICA, ¡no la toques!
rm -rf /ruta-de-la-carpeta-del-panel-viejo
```

Lo que **NO** debes borrar nunca: `/var/www/mc4-publica` (web única),
la base de datos MySQL `mc4_web`, los `datos/` del servidor de juego
(cuentas y personajes) ni el agente (`/opt/mc4`).

## Si algo falla

- **No veo el botón PANEL ADMIN:** tu cuenta no tiene `rol='admin'` —
  ponlo por phpMyAdmin o desde otra cuenta admin.
- **La migración no se aplicó:** importa a mano
  `web-publica/sql/migracion_unificar.sql` en phpMyAdmin (si dice
  «Duplicate column 'rol'», ya estaba aplicada).
- **El juego no acepta las cuentas de la web:** revisa
  `journalctl -u mc4-cuentas -n 20` y que `DIR_CUENTAS` del service apunte
  al directorio `datos/cuentas` del servidor Go (el que tiene un
  `personajes` al lado).
- **Nombres raros del juego:** las cuentas creadas en el juego con
  caracteres fuera de letras/números/`_` no pueden entrar en la web (la web
  valida `A-Z a-z 0-9 _`): quedarán solo en el juego (el sincronizador las
  cuenta como «rechazadas»).
