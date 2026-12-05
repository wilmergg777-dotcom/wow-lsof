# MC4 · Servidor privado — Modern Combat 4: Zero Hour

> Servidor no oficial de multijugador para **Modern Combat 4** con web pública
> estilo Battlelog, cuentas de jugador en MySQL y APK propia.
> Rama de trabajo: `mc4`. (El proyecto anterior, Aethelgard, está en `main`
> y su documentación quedó en [docs/README-aethelgard.md](docs/README-aethelgard.md).)

## Estado actual (2026-12-05)

| Pieza | Estado | Detalle |
| --- | --- | --- |
| **APK base NUEVA** | ✅ | APK **original de Gameloft** (27,5 MB, minSdk 9) + `main.1100.obb` (2 GB) + `patch.12222.obb` en `astroio.duckdns.org/de/` — la base antigua (port 1,2 GB) se descarta y su decompilado se limpia de la rama |
| **APK v0.4 con login** | ✅ | `MC4-Servidor-v0.4.apk`: acceso obligatorio con la cuenta de la web (ver [`apk/README.md`](apk/README.md)) |
| **Web pública (PHP + MySQL)** | ✅ | [`web-publica/`](web-publica/) — cuentas compartidas SQL↔juego, partidas en vivo, chat, panel admin |
| Conexión directa APK ↔ servidor | 🔜 Fase 2b | redirigir los endpoints Gameloft (`201205igp`, `livewebapp`, `d.cdn.php`) al VPS y levantar el emulador PHP; **sin VPN ni red local** (decisión del proyecto) |
| Partidas reportadas en vivo | 🔜 Fase 2b | `/api/reportar.php` listo; falta integrarlo con el flujo del juego |
| Contenido nuevo (armas, mapas, pase) | 🔜 Fase 3 | requiere el índice `ZET_`/`.sobfs` de la OBB (análisis en [`apk/README.md`](apk/README.md)) |

> ⚠️ El método anterior de red (supernodo n2n UDP 7654, carpeta `server/`)
> quedó **en desuso**: el objetivo acordado es que la APK se conecte
> directamente al servidor. Sus scripts se conservan por si hicieran falta.

## Mapa de servicios del VPS (todo convive)

Todos los dominios apuntan a la misma IP; Apache reparte por el `Host:` de
cada petición. La instalación de la web de MC4 es **aditiva**: no desactiva
ningún sitio.

| Servicio | Dominio / puerto | Notas |
| --- | --- | --- |
| **Xnova** + tienda (PHP) | `astroio.duckdns.org` | vhost que ya existía; la APK y las OBB se descargan en `/de/` |
| **royalbet** (Node tras Apache) | `royalbet.duckdns.org` | vhost que ya existía |
| **Web pública MC4 + API** | `https://astroio.duckdns.org/MC4/` | subcarpeta del vhost (instalación aditiva con alias) |
| phpMyAdmin | el que ya está configurado | base `mc4_web` (esquema en `web-publica/sql/`) |

Para separar también la **tienda** a su propio dominio:
`sudo TIENDA_DOMINIO=tienda.duckdns.org bash instalar-web-publica.sh`
(detalles en [`web-publica/INSTALL.md`](web-publica/INSTALL.md)).

## Estructura de la rama

```
├── apk/                    ← trabajo del APK de MC4 (base nueva desde 0)
│   ├── login-src/          ← LoginGate.java (pantalla de acceso de la APK)
│   ├── firma/              ← keystore del proyecto (¡no perder!)
│   └── analisis/           ← listados OBB/APK y URLs de la base nueva
├── web-publica/            ← ★ WEB PÚBLICA (PHP + MySQL) — ver su README
│   ├── public/             ← páginas y API (DocumentRoot de Apache)
│   ├── includes/           ← config, BD, funciones (fuera del docroot)
│   ├── sql/                ← mc4_web.sql + migraciones para phpMyAdmin
│   └── agente/             ← agente del VPS (jugadores conectados → web)
├── instalar-web-publica.sh ← comando único que instala la web en el VPS
├── server/                 ← scripts del VPS (n2n, systemd — en desuso)
├── servidor/ + cliente/    ← proyecto Aethelgard (en `main`, no tocar)
└── docs/                   ← documentación (arquitectura, protocolo, aethelgard)
```

## Cómo juega un jugador (objetivo final)

1. Crea su cuenta en la web pública (`https://astroio.duckdns.org/MC4/` → CREAR CUENTA).
2. Descarga `MC4-Servidor-vX.apk` + las dos OBB y las instala/copía
   (`Android/obb/com.gameloft.android.ANMP.GloftM4HM/`).
3. Abre el juego → introduce su usuario y contraseña de la web (obligatorio;
   sin credenciales válidas no se entra).
4. Juega en red contra el servidor; su partida aparece en `partidas.php` en directo.

## Web pública en 30 segundos

```bash
# en el VPS, con el ZIP descomprimido:
sudo bash instalar-web-publica.sh
# → crea la BD mc4_web, configura Apache, instala el agente
# → resumen con claves en /root/mc4-web-instalacion.txt
```

Endpoints clave (documentación completa en `web-publica/README.md`):

| Endpoint | Para qué |
| --- | --- |
| `POST /api/login.php` | la APK entra con usuario+contraseña de la web → token |
| `POST /api/token.php` | la APK revalida su sesión guardada (7 días por uso) |
| `GET /api/version.php` | la APK pregunta si hay datos del juego más nuevos |
| `GET /api/partidas.php` | partidas en vivo (JSON) — web y APK |
| `POST /api/reportar.php` | servidor da de alta partidas (X-Server-Key) |
| `POST /api/ping.php` | agente reporta jugadores conectados (X-Server-Key) |
| `GET /api/health.php` | estado de la web y la BD |

## Plan de trabajo

1. ✅ **Web pública**: cuentas (crear/entrar), partidas en vivo, jugadores,
   agentes, SQL para phpMyAdmin, instalador único.
2. ✅ **APK v0.4** sobre la base nueva (Gameloft original + OBB separada):
   login obligatorio, sesión con token y aviso de versión de datos.
3. 🔜 **Fase 2b — conexión directa**: parchear endpoints Gameloft en la APK
   (`201205igp`, `livewebapp`, `d.cdn.php`) y emularlos en PHP en el VPS;
   partidas visibles y multijugador en red.
4. 🔜 **Fase 3 — contenido**: armas y mapas nuevos, pase de batalla,
   regalos; pasa por el índice `ZET_`/`.sobfs` de la OBB.
5. 🔜 Extras: estadísticas por partida, perfiles públicos, recortes de
   campaña si se quiere ligar la instalación.
