# MC4 · Servidor privado — Modern Combat 4: Zero Hour

> Servidor no oficial de multijugador para **Modern Combat 4** con web pública
> estilo Battlelog, cuentas de jugador en MySQL y APK propia.
> Rama de trabajo: `mc4`. (El proyecto anterior, Aethelgard, está en `main`
> y su documentación quedó en [docs/README-aethelgard.md](docs/README-aethelgard.md).)

## Estado actual (2026-12-04)

| Pieza | Estado | Detalle |
| --- | --- | --- |
| Servidor (VPS) | ✅ EN LÍNEA | `82.29.53.143` · supernodo n2n UDP 7654 · panel 5000 · Apache en el 80 (ver mapa de servicios) |
| Supernodo n2n | ✅ | `mc4-supernode.service`, comunidad `mc4-9b1a7e38` (v3) |
| Panel de administración | ✅ | `mc4-web.service` (puerto 5000), salas, logs, administradores |
| APK original | ✅ DISPONIBLE | `https://astroio.duckdns.org/de/MC4.apk` (1,29 GB, 64 bits, port comunitario) |
| APK descompilada (apktool) | ✅ | [`apk/descompilado/`](apk/) — smali, res, urls localizadas |
| APK descomprimida (rama `apk`) | ✅ | [`apk/descomprimida/`](apk/) — copiada desde la rama `apk` para tener todo organizado |
| **Web pública (PHP + MySQL)** | ✅ | [`web-publica/`](web-publica/) — cuentas, partidas en vivo, ranking |
| **Login de la APK (v0.2)** | ✅ **NUEVO** | pantalla de acceso al abrir el juego, valida contra `/api/login.php` y auto-entrada con `/api/token.php` |
| **APK de primera prueba** | ✅ **NUEVO** | reconstruida y firmada (ver [`apk/README.md`](apk/README.md)) — lista para instalar en un móvil |
| Partidas reportadas en vivo | 🔜 Fase 2b | `/api/reportar.php` ya está listo; falta integrarlo con el juego |
| Reducir APK (campaña) | 🔜 Fase 3 | los mapas van dentro de los paquetes `.sobfs`/ZET de Gameloft mezclados con el multijugador; análisis avanzado en [`apk/README.md`](apk/README.md) |

## Mapa de servicios del VPS (todo convive)

Todos los dominios apuntan a la misma IP; Apache reparte por el `Host:` de
cada petición. La instalación de la web de MC4 es **aditiva**: no desactiva
ningún sitio.

| Servicio | Dominio / puerto | Notas |
| --- | --- | --- |
| **Xnova** + tienda (PHP) | `astroio.duckdns.org` | vhost que ya existía; la APK se descarga en `/de/MC4.apk` |
| **royalbet** (Node tras Apache) | `royalbet.duckdns.org` | vhost que ya existía |
| **Web pública MC4 + API** | `mc4.duckdns.org` *(crear en DuckDNS)* **+ IP directa** | vhost nuevo (`mc4-publica.conf`); la APK entra por la IP (`/api/login.php`) |
| Panel de administración | puerto `5000` · `/panel/` | `mc4-web.service`, sin cambios |
| Red del juego (n2n) | UDP `7654` | comunidad `mc4-9b1a7e38`, sin cambios |

Para separar también la **tienda** a su propio dominio:
`sudo TIENDA_DOMINIO=tienda.duckdns.org bash instalar-web-publica.sh`
(detalles en [`web-publica/INSTALL.md`](web-publica/INSTALL.md)).

## Estructura de la rama

```
├── apk/                    ← trabajo del APK de MC4
│   ├── descompilado/       ← salida de apktool (smali, res, manifest legible)
│   └── descomprimida/      ← la APK abierta tal cual (ex rama «apk»)
├── web-publica/            ← ★ WEB PÚBLICA (PHP + MySQL) — ver su README
│   ├── public/             ← páginas y API (DocumentRoot de Apache)
│   ├── includes/           ← config, BD, funciones (fuera del docroot)
│   ├── sql/                ← mc4_web.sql para phpMyAdmin
│   ├── agente/             ← agente del VPS (jugadores conectados → web)
│   └── INSTALL.md          ← instalación en el VPS (automática o manual)
├── instalar-web-publica.sh ← comando único que instala la web en el VPS
├── server/                 ← scripts y docs del VPS (n2n, systemd)
├── web/                    ← panel de administración y prototipos antiguos
└── docs/                   ← documentación (arquitectura, protocolo, aethelgard)
```

## Cómo juega un jugador (objetivo final)

1. Crea su cuenta en la web pública (`http://82.29.53.143/` → CREAR CUENTA).
2. Descarga la APK nueva del servidor (`MC4-Servidor-v0.2.apk`).
3. Abre el juego → introduce su usuario y contraseña de la web.
4. Juega en red; su partida aparece en `partidas.php` en directo.

Mientras la web no esté instalada en el VPS, la APK no podrá validar la cuenta
(no hay modo sin conexión: el acceso es obligatorio, como se acordó).
El método de red vigente es la VPN local
(Hin2n / EasyN2N → `82.29.53.143:7654`, comunidad `mc4-9b1a7e38`, n2n v3).

## Web pública en 30 segundos

```bash
# en el VPS, con el ZIP descomprimido:
sudo bash instalar-web-publica.sh
# → crea la BD mc4_web, configura Apache (puerto 80), instala el agente
# → resumen con claves en /root/mc4-web-instalacion.txt
```

Endpoints clave (documentación completa en `web-publica/README.md`):

| Endpoint | Para qué |
| --- | --- |
| `POST /api/login.php` | la APK entra con usuario+contraseña de la web → token |
| `GET /api/partidas.php` | partidas en vivo (JSON) — web y APK |
| `POST /api/reportar.php` | servidor da de alta partidas (X-Server-Key) |
| `POST /api/ping.php` | agente reporta jugadores conectados (X-Server-Key) |
| `GET /api/health.php` | estado de la web y la BD |

## Plan de trabajo

1. ✅ **Web pública**: cuentas (crear/entrar), partidas en vivo, jugadores,
   agentes, SQL para phpMyAdmin, instalador único.
2. 🔜 **APK v0.2**: login con usuario/contraseña (valida contra la web),
   redirección de endpoints Gameloft al servidor (`82.29.53.143`).
3. 🔜 **Servidor ↔ web**: reporte automático de partidas en curso.
4. 🔜 **APK ligera**: quitar el sistema de campaña para reducir el tamaño.
5. 🔜 Extras: nuevas armas/mapas, estadísticas por partida, perfiles públicos.
