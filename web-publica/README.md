# web-publica/ — Web pública del servidor MC4 (PHP + MySQL)

Web estilo **Battlelog / Battlefield 4** donde los jugadores:

- **crean su cuenta** (usuario y contraseña) — las mismas que luego usan para
  entrar en el juego desde la APK,
- ven las **partidas en vivo** del servidor (en directo, auto-refresco 10 s),
- ven **jugadores conectados**, salas activas y el ranking de la comunidad.

Todo el código es **PHP puro** (sin frameworks) conectado a **MySQL** — la
misma base de datos que se gestiona desde **phpMyAdmin**.

## Estructura

```
web-publica/
├── public/                 ← carpeta pública de Apache (DocumentRoot)
│   ├── index.php           ← portada: estado + resumen de partidas
│   ├── partidas.php        ← partidas en vivo + historial
│   ├── jugadores.php       ← cuentas registradas y estadísticas
│   ├── registro.php        ← crear cuenta
│   ├── login.php           ← entrar
│   ├── logout.php          ← salir
│   ├── perfil.php          ← datos y estadísticas del jugador
│   ├── api/
│   │   ├── health.php      ← estado (web + BD)
│   │   ├── login.php       ← LOGIN DE LA APK (usuario+contrasena → token)
│   │   ├── token.php       ← LA APK valida la sesión guardada (auto-entrada)
│   │   ├── registro.php    ← registro desde el juego (desactivado por defecto)
│   │   ├── partidas.php    ← partidas en curso (JSON)
│   │   ├── ping.php        ← agente del VPS reporta jugadores/salas
│   │   ├── comandos.php    ← cola de órdenes del PANEL ADMIN · SERVIDOR
│   │   └── reportar.php    ← servidor reporta/actualiza partidas
│   └── assets/
│       ├── estilo.css      ← tema oscuro estilo Battlelog
│       └── app.js          ← auto-refresco y filtro de partidas
├── includes/               ← FUERA del docroot (no accesible por web)
│   ├── config.php          ← EDITAR: MySQL + clave de servidor
│   ├── db.php              ← conexión PDO
│   ├── funciones.php       ← sesiones, CSRF, validación, JSON
│   ├── cabecera.php / pie.php
├── sql/mc4_web.sql         ← esquema para phpMyAdmin (7 tablas)
│   ├── migracion_panel_admin.sql  ← para webs YA instaladas (comandos + bajas)
│   └── migracion_sesiones_api.sql ← para webs YA instaladas (login de la APK)
├── agente/
│   ├── agente_mc4.py       ← agente VPS: reporta jugadores/salas Y ejecuta
│   │                          las órdenes del PANEL ADMIN · SERVIDOR
│   ├── sincronizar_cuentas.py ← cuentas web ↔ juego (borra las eliminadas)
│   └── mc4-agente.service  ← unidad systemd del agente
├── INSTALL.md              ← instalación (automática y manual)
└── README.md               ← este archivo
```

## Seguridad incluida

- Contraseñas con **bcrypt** (`password_hash` / `password_verify`).
- Consultas **PDO con parámetros** (sin SQL inyectable).
- Formularios con **token CSRF** y cookies `httponly` + `SameSite`.
- **Anti fuerza bruta**: 8 intentos fallidos en 10 min → bloqueo temporal.
- `includes/` fuera del DocumentRoot y `config.php` con permisos 640.
- Tokens de juego (API) con caducidad de 7 días y limpieza automática.
- La misma respuesta en "usuario no existe" y "contraseña mala" (no filtra).

## Instalación

Ver [INSTALL.md](INSTALL.md). Resumen:

```bash
sudo bash instalar-web-publica.sh     # desde el ZIP, en el VPS
```

## Integración con la APK (hecha — APK v0.2)

La APK parcheada (rama `mc4`, carpeta `apk/`) pide usuario y contraseña al
abrir el juego y los valida contra `http://82.29.53.143/api/login.php`.
La sesión se guarda en el móvil y se revalida en cada arranque con
`/api/token.php` (amplía la sesión 7 días; con eso el jugador no vuelve a
escribir su cuenta salvo que caduque o cierre sesión). Respuesta de ejemplo:

```json
{
  "ok": true,
  "token": "9f86d081884c7d659a2f…",
  "expira": "2026-12-11 20:00:00",
  "jugador": { "id": 1, "usuario": "Wilmer", "bajas": 0, "muertes": 0, "partidas": 0 }
}
```

Las partidas que empiece el juego se publicarán en la web vía
`/api/reportar.php` (con la clave de servidor), y aparecerán en
`partidas.php` y en `index.php` en directo.
