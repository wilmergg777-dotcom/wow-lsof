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

## Novedades de esta versión (probada de punta a punta)

La web se ha probado COMPLETA antes de entregarla: registro, login, bloqueo
anti fuerza bruta, chat, avatares, panel admin (crear/banear/claves), API de
la APK (login, token, reportar, ping, importar) y las imágenes — suite de
72 pruebas en verde. Además:

1. **Nada más errores 500 en blanco.** Cada página arranca por `boot.php`:
   si algo falla (BD sin conectar, tabla sin migrar, subida incompleta por
   FTP), se muestra una pantalla oscura con el motivo y la instrucción de
   abrir `estado.php` — nunca una página en blanco.
2. **`estado.php` — diagnóstico de la instalación.** Ábrelo en el navegador
   y te dice en verde/rojo: versión de PHP, extensiones, si está
   `includes/`, si `config.php` sigue de ejemplo, conexión a la BD, tablas y
   columnas (`rol`, `avatar`). Es la primera página que debes abrir si algo
   va raro (el error 500 de `registro.php` que viste se diagnostica ahí).
3. **Web en cualquier carpeta.** Funciona igual en la raíz del sitio, en una
   subcarpeta (`/MC4/`) o aplanada (los `.php` junto a `includes/`) — detecta
   la estructura solo.
4. **Diseño con imagen de fondo** estilo Battlelog/Battlefield (escena oscura
   de soldado generada + acentos naranja, tarjetas con esquina cortada HUD).
5. **Página de DESCARGA** (`descargar.php`): botón grande de la APK,
   requisitos, pasos de instalación y preguntas frecuentes.
6. **CHAT interno** (`chat.php`, menú CHAT): solo para cuentas de la web, se
   actualiza solo cada 3 s, máx. 1 mensaje cada 3 s por cuenta, los admins
   ocultan mensajes con la ✕ (quedan como «eliminado por un administrador»).
7. **Avatares para los jugadores**: 8 soldados generados para elegir en
   MI PERFIL → MI AVATAR; se ven en la barra superior, el chat y la lista
   de jugadores.
8. **La web antigua (Node/MongoDB) se apaga sola**: `unificar-web.sh`
   desactiva sus servicios (y `mongod`) y mata `node app.js` si siguieran
   vivos; además ahora actualiza la web respetando tu layout (anidado o
   aplanado).
9. **API de versiones para la APK** (`api/version.php` + `api/datos.php`,
   paquetes en `public/datos/`): la APK del servidor comprueba al entrar si
   hay datos del juego más nuevos y los descarga SIN reinstalar la APK.
   Para publicar una actualización: sube el paquete a `datos/` y edita
   `datos/version.json` (pasos en el LEEME-APK).

## Migración nueva para el chat y los avatares

En phpMyAdmin importa `sql/migracion_chat_avatares.sql` (una sola vez;
añade la columna `avatar` y la tabla `chat`). `unificar-web.sh` la aplica
solo si hace falta. Si la web está de recién instalada, basta el esquema
completo `sql/mc4_web.sql`.

## Migración OBLIGATORIA para el login de la APK

Si tu base de datos es anterior a la web unificada, **`api/login.php` da
HTTP 500 al entrar con una cuenta buena** (probado en el VPS: falla el INSERT
en `sesiones_api`, tabla que no existe). Importa en phpMyAdmin
`sql/migracion_sesiones_api.sql` — crea `sesiones_api` (sesiones de la APK)
e `intentos_login` (bloqueo de fuerza bruta) sin tocar datos. Tras importar,
un login real deja de dar 500 y `api/health.php` sigue en `"db":"conectada"`.

## PANEL ADMIN ampliado: ELIMINAR CUENTA y CONTROL DEL SERVIDOR

Dos funciones nuevas del panel unificado (2026-12-05) que recuperan y mejoran
lo que hacía el panel antiguo del puerto 5000:

1. **ELIMINAR CUENTA** (en `admin.php`, botón ELIMINAR de cada fila): borra
   TODO el usuario — cuenta, estadísticas, sesiones de juego y mensajes del
   chat — con confirmación escribiendo el nombre exacto y protecciones
   (no puedes eliminarte a ti mismo ni al último admin). El nombre queda
   7 días en la tabla `cuentas_borradas` y `sincronizar_cuentas.py` borra
   también su archivo del servidor de juego en la pasada siguiente.
2. **CONTROL DEL SERVIDOR** (en `servidor.php`, sección CONTROL): los botones
   REINICIAR / ARRANCAR / PARAR SERVIDOR DE JUEGO, REINICIAR SUPERNODO (VPN)
   y VER ÚLTIMOS LOGS. La orden queda en la tabla `comandos`, el agente del
   VPS la recoge en ≤ 30 s, la ejecuta (SOLO las de su lista blanca) y la
   salida vuelve al panel con su historial.

Para activarlo en el VPS:

- Importa en phpMyAdmin `sql/migracion_panel_admin.sql` (una vez; crea
  `comandos` y `cuentas_borradas`, no toca datos).
- Sube el agente nuevo y reinícialo: `sudo cp agente/agente_mc4.py /opt/mc4/
  && sudo systemctl restart mc4-agente.service`.
- **Ajusta los nombres de servicio en la lista blanca** del agente
  (`COMANDOS` al principio de `agente_mc4.py`): el supernodo es
  `mc4-supernode.service`; el del servidor de juego se pone por defecto como
  `mc4-servidor.service` — cámbialo si el tuyo se llama distinto
  (`systemctl list-units --type=service | grep mc4`), o pásalo con
  `--comandos /etc/mc4/agente_comandos.json` (JSON `{"nombre": "comando"}`)
  sin editar el código.

## Comprobación rápida

| URL / cosa | Esperado |
| --- | --- |
| `http://82.29.53.143/` | La web única (200) — y SIN IP del VPS ni datos de la VPN |
| Portada siendo admin | Botón **PANEL ADMIN** también en la portada |
| Entrar como admin → perfil | Botón **ABRIR WEB DEL SERVIDOR** + **GESTIONAR CUENTAS** |
| Barra superior siendo admin | Botón rojo **PANEL ADMIN** |
| `estado.php` | Todo en verde (✓ BIEN) |
| `descargar.php` | Página de descarga de la APK con el botón grande |
| `chat.php` entrando con tu cuenta | Caja de mensajes y envío (se actualiza solo) |
| Mi perfil → MI AVATAR | Elegir entre los 8 soldados y guardar |
| `servidor.php` sin ser admin | «Esa sección es solo para administradores» |
| `journalctl -u mc4-cuentas -n 5` | «DESCARGA: N cuentas … SUBIDA: …» cada 5 min |
| `http://82.29.53.143/panel/` | Redirige a `/servidor.php` |
| phpMyAdmin → cuentas | columnas `rol` y `avatar` · tabla `chat` |

## Privacidad: nada del VPS en las páginas públicas

La portada ya NO muestra el IP del VPS, ni el puerto de la VPN, ni el nombre
de la comunidad n2n (Hin2n / EasyN2N). Ahora solo dice: «si el juego te pide
datos de la VPN, pídelos al administrador en privado». Esos datos los
mantienes tú (WhatsApp/Discord a cada jugador) — nadie ajeno debe verlos.
La tabla de partidas pública nunca mostró la IP interna; esa columna solo
se ve en `servidor.php`, que es solo para admins.

## La IP/admin da «Error: ENOENT … backend/admin/panel.html» — la web vieja sigue viva

Si al entrar a `http://TU-IP/admin` (como antes) ves un error así:

```
Error: ENOENT: no such file or directory, stat
'/var/www/html/web-MC4/backend/admin/panel.html'
```

eso **NO lo da la web unificada** (PHP no escribe esos errores): es el
**servidor Node antiguo que todavía corre** en el VPS — o Apache que aún
tiene un `ProxyPass` que lo llama — y como borraste sus archivos por FTP,
ahora casca al buscar `panel.html`. No es que «la unificación esté mal»:
es basura del panel viejo que hay que apagar. Arreglo en un comando:

```bash
sudo bash apagar-web-vieja.sh
```

El script: localiza y desactiva los servicios systemd de Node (los detecta
por su `ExecStart`, aunque se llamen distinto), detiene `pm2` si existiera,
mata los procesos `node` sueltos de la web vieja, apaga `mongod`, **comenta
los `ProxyPass` de Apache** que apuntaban al panel viejo (con copia de cada
archivo `.conf.pre-apagar-web-vieja`) y recarga Apache. Todo se puede
repetir sin peligro y nunca toca `mc4-cuentas.service` (el sincronizador
nuestro) ni la web única.

Después, el panel de admin se entra como corresponde ahora:

- **`http://TU-IP/servidor.php`** con tu cuenta admin, o el botón
  **PANEL ADMIN** de la web (aparece solo si tu cuenta tiene `rol='admin'`).
- La ruta vieja `/admin` **ya no existe a propósito** — todo el panel vive
  dentro de la web única desde la unificación.

## ¿Puedo borrar la carpeta vieja del panel admin (Node/MongoDB)? — SÍ

Ya no hace falta nada de eso: el código del panel antiguo (`web/mc4` React y
`web/backend` Node) salió del repo en esta misma rama (sigue en el historial
de git por si algún día hiciera falta) y en el VPS se borra a mano. Tras
ejecutar `unificar-web.sh` y comprobar que la web única funciona con tu
cuenta admin:

```bash
# 1. Para el panel viejo y limpia Apache (lo hace TODO):
sudo bash apagar-web-vieja.sh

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
