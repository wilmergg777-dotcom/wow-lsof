# 🤖 XNOVA BOT DE MENSAJERÍA (Telegram) — v7.33

Bot de Telegram de Ultimate Xnova **con paridad total de contenido y datos con
el XNova web** (rama `testeo`) y persistencia en SQLite.

## 🚀 Arranque

```bash
pip install python-telegram-bot httpx apscheduler requests
export TOKEN='tu_token_de_bot'        # del @BotFather
export ADMIN_USER_ID='tu_id_telegram' # opcional pero recomendado
python3 UltimateXnova.py
```

**Migración de datos** (si ya tenías el bot con .json):

```bash
python3 migrar_json_a_sqlite.py            # migra TODO y archiva los originales
python3 migrar_json_a_sqlite.py --verificar # comprobar integridad después
python3 migrar_json_a_sqlite.py --exportar carpeta   # exportar a .json legibles
```

La migración es automática también en caliente: la primera vez que el bot lee
un archivo `.json` antiguo lo importa a `data/botdata.db` y archiva el original
en `data/json_original/` (nunca se borra). Los `.json` ya NO se usan ni se
corrompen con mucha población.

## ✅ v7.33 — qué se arregló y añadió

### 1. El bot VOLVÍA A ARRANCAR (errores de importación)
- `config.py` no definía `DATA_DIR`, `ADMIN_USER_ID`, `RECURSOS_INICIALES`,
  `VERSION`, `DURACION_SESION_HORAS`, `Config` → ImportError en 10+ módulos.
- `utils.py` no tenía `abreviar_numero`, `formatear_tiempo`,
  `formatear_tiempo_corto`, `barra_progreso_3c` → ImportError en 20+ módulos.
- 14 módulos usaban imports relativos de un paquete que no existía →
  convertidos a absolutos; `typing.Optional` faltante en 10 módulos.
- **84/84 módulos importan ahora sin errores** (verificado por tests).
- Reactivado con shims de compatibilidad: sistema de misiones
  (`sistema_misiones/`), recolector de escombros y extracción de MO
  (aliases que `UltimateXnova.py` esperaba y no existían).

### 2. PARIDAD WEB → BOT (los mismos datos reales de tu web)
Generado `datos_web.py` desde el respaldo REAL del universo 1
(uni1_vars + uni1_vars_requriements). `paridad.py` lo aplica al bot:

| Sistema        | Antes | Ahora | Añadidos con datos reales del web |
|----------------|-------|-------|------------------------------------|
| Edificios      | 12    | 21    | Universidad, Mina de Norio, Mina de Germanio, 3 Almacenes, Almacén de Norio/Germanio, Depósito de Alianza |
| Investigación  | 19    | 21    | Procesado de Norium, Procesado de Germanium |
| Naves          | 23    | 40    | Luna Negra, Titán Estelar, Coloso de Guerra, Acorazado Elite, Fragata Pesada, Corbeta de Asalto, Acorazado de Asedio, Súper Carguero, Cazador Furtivo, Fragata de Plasma, Crucero Blindado, Nodriza Ligera, Acorazado de Norio, Portaestaciones, Taladrador de Norio, Corbeta del Destructor, Fragata del General, Dreadnought del Emperador, Colonizador |
| Defensas       | 20    | 34    | Protección Planetaria, Cañón de Gravitón, Plataforma Orbital, Torreta de Riel, Antimateria, Bastión Estelar, Escudo Deflector, Plasma Pesado, Torre de Iones, Red Antimisiles, Escudo Planetario, Gravitónico Mejorado, Torre del Defensor, Bastión del Búnker, Misil Antimateria, Interceptor Avanzado |
| Oficiales      | 6     | 14+   | Astrónomo, Cartógrafo, Comerciante, Destructor, General, Navegante, Supervisor, Emperador |

- **Árbol de requisitos EXACTO al de tu web** (segunda cifra de tu lista:
  "Nivel X/Y" → Y): Estrella de la Muerte pide Hangar 12 · Gravitón 1,
  Universidad pide Robots 20 · Lab 22, Luna Negra Espionaje 12, etc.
  (70 entradas con el árbol exacto, verificado por tests).
- Los extras que ya tenía el bot (ifrit, segador, xwing…) se conservan.
- Almacenes nuevos → +10%/nivel de capacidad real; minas de Norio/Germanio →
  producen `norio`/`germanio` por minuto (recursos nuevos en la cuenta).

### 3. SQLITE (anti-corrupción con mucha población)
- `data/botdata.db` en modo WAL, escrituras atómicas, acceso concurrente.
- `database.py` mantiene la API `load_json/save_json` → los 82 módulos no cambian.
- Los `.json` viejos se auto-importan y se ARCHIVAN en `data/json_original/`.
- Backups: `sqlite_store.backup_seguro()` (copia física sin parar el bot) y
  `exportar_todo_json()` (carpeta legible).

### 4. PARCHES DE SEGURIDAD (`seguridad.py`)
- **Rate limiting** global por usuario (40/min, configurable con
  `BOT_RATE_LIMIT`) con handler en el grupo -1; los admins sin límite;
  límites duros en registro (3/5min) y login (5/min). Persistente en SQLite.
- **Contraseñas PBKDF2-HMAC-SHA256** (210.000 iteraciones). Los hashes
  sha256 antiguos siguen funcionando y se **re-hashean solos al loguear**.
- **Sanitización** de entradas (nicks, textos) y validaciones de cantidades/IDs.
- **Auditoría** de eventos sensibles (registro, login, fallos, rate limit)
  en la tabla `auditoria` de SQLite.
- **Admin** verificado desde el entorno (`ADMIN_USER_ID`, `ADMIN_IDS_EXTRA`),
  con decorador `@decorador_admin` para defensa en profundidad.
- SQLite siempre con consultas parametrizadas (anti SQL-injection).

### 5. PRUEBAS (3 ejecuciones consecutivas, 12/12 en todas)
```bash
python3 tests_bot/test_bot.py
```
Cubre: 84 imports, SQLite (roundtrip, globales, autoimport, estrés de 40
hilos, JSON corrupto), paridad (cobertura, árbol exacto, recuentos),
seguridad (PBKDF2, rate limit, sanitización, admin, auditoría) y flujo del
juego simulado (registro → login → recursos → requisito insuficiente).

## ⚙️ Variables de entorno

| Variable | Por defecto | Para qué |
|----------|-------------|----------|
| `TOKEN` | — | Token del bot (obligatorio) |
| `ADMIN_USER_ID` | — | Tu ID de Telegram como administrador |
| `ADMIN_IDS_EXTRA` | — | Más IDs admin separados por comas |
| `BOT_RATE_LIMIT` | 40 | Mensajes/botones por minuto por usuario |
| `BOT_DATA_DIR` | data | Carpeta de datos |
| `BOT_SQLITE_DB` | data/botdata.db | Ruta de la base SQLite |
| `BOT_BACKEND_JSON` | 0 | Poner 1 solo para diagnóstico (volver a .json) |
