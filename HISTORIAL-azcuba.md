# HISTORIAL DEL PROYECTO — WEBMAIL AZCUBA PRIMERO DE ENERO

**Rama: `correo-php70` · Última actualización: 2026-12-04**

Documento de memoria del proyecto. Si se abre un chat nuevo (por ejemplo,
porque salió una versión nueva de Roundcube), este archivo resume todo lo
hecho y cómo continuar. **No contiene credenciales** (el token de GitHub
nunca debe guardarse aquí).

## 1. Situación del servidor (datos conocidos)

- Servidor: Debian 9 (stretch), PHP **7.0.33**, Apache, MySQL/MariaDB.
- Roundcube instalado antes de este proyecto: **1.4.15**.
- Restricción clave: PHP 7.0 NO puede ejecutar la serie Roundcube 1.6/1.7
  (exigen PHP ≥ 7.1) ni la sintaxis moderna del código de 1.7.

## 2. Las dos ramas del repositorio (github.com/wilmergg777-dotcom/wow-lsof)

| Rama | Contenido | Para qué |
|---|---|---|
| `correo` | Roundcube **1.7.7** oficial + marca Azcuba + guard de compatibilidad PHP 8.5 | Para el día que el servidor tenga PHP moderno |
| `correo-php70` | Roundcube **1.5.15** oficial + marca + plugins portados de 1.7.7 + icono Azcuba | **Producción con PHP 7.0.33 (esta rama)** |

## 3. Qué se ha hecho (cronológico = versiones del paquete)

### Paquete Azcuba v1.0 — base + marca
- Base oficial `roundcubemail-1.5.15` (serie con soporte PHP 5.5+ que
  recibe parches de seguridad propios: ver CHANGELOG.md 1.5.12–1.5.15).
- Marca "Azcuba Primero de Enero": product_name, títulos y logo de login.
- Guard de compatibilidad `array_first()` para poder probar el paquete
  con PHP moderno durante las verificaciones.
- Layout plano: index.php en la raíz del sitio (sin public_html).
- Verificación: 538/538 archivos PHP sin errores de sintaxis + arranque
  real (login, assets, instalador, esquema SQLite) sin errores.

### Paquete Azcuba v1.1 — mejoras de la serie 1.6/1.7
- Descubrimiento: el **modo oscuro** ya viene en 1.5.15 (upstream lo
  backporteó a la serie 1.5; changelog: "Elastic: Dark mode").
- Portados los únicos 2 plugins que diferían de 1.7.7:
  - `markdown_editor` (adaptación: `include_script` sin atributos
    `type=module`, que la salida de 1.5.15 no soporta; el JS no usa
    sintaxis de módulo, así que carga como script clásico)
  - `autologout` (compatible tal cual)
- Verificación previa de portabilidad: hooks `message_compose_body` y
  `message_ready` existen en 1.5.15; `rcmail_sendmail::draftinfo_encode/`
  `decode` existen; `Mail_mime::headers()` sirve como getter; la clave
  `X-Draft-Info` es idéntica.
- Verificación: 540/540 lint + smoke con plugins activos, 0 errores.
- Guía INSTALL-azcuba.txt con sección "Mejoras de la serie 1.6/1.7".

### Paquete Azcuba v1.2 — icono de la empresa
- Favicon generado desde el logo oficial (upload/images.jfif, 447x447):
  fondo blanco quitado por flood-fill → transparencia, recorte al
  contenido (444x132) y centrado en lienzo cuadrado; ICO multi-tamaño
  16/32/48/64.
- Instalado en: `skins/elastic/images/favicon.ico`,
  `skins/classic/images/favicon.ico`,
  `skins/larry/images/favicon.ico` y
  `plugins/newmail_notifier/favicon.ico`.
- Guía actualizada. Este documento creado (v1.2).

## 4. Decisiones y porqués (leer antes de tocar nada)

1. **La versión del motor NO se renombra 1.5.15 → 1.7.7.** La versión
   real vive en `program/include/iniset.php` (`RCMAIL_VERSION`) y la
   usan `bin/update.sh` y `bin/installto.sh` para decidir los pasos de
   actualización. Si se fingiera 1.7.7, una futura actualización real a
   1.7.x se saltaría pasos y rompería la instalación. El versionado del
   PAQUETE (v1.x de Azcuba) es el que refleja el trabajo propio.
2. **No se portó el resto del código de 1.7**: censo de sintaxis 1.7.7 =
   500+ puntos que PHP 7.0 no puede ejecutar (443 `const` con
   visibilidad, ~90 tipos nullable, etc.). Portarlos rompería el correo.
3. **La seguridad no depende del número mayor**: la serie 1.5 tiene su
   propio canal de parches (1.5.14/1.5.15 corrigen vulnerabilidades de
   2025/2026).

## 5. Procedimiento cuando salga algo nuevo

### Caso A: sale Roundcube 1.5.16 (o 1.5.x) — sin tocar PHP
1. Descargar el paquete completo oficial de la nueva versión.
2. Re-aplicar la marca (checklist del apartado 6) y los plugins
   portados si siguen sin existir en esa serie (comparar `ls plugins/`).
3. Correr las verificaciones (apartado 7), generar ZIP, push a esta
   rama y actualizar este documento (nueva entrada en el apartado 3).

### Caso B: el servidor actualiza PHP (7.3+/8.x)
1. Usar la rama `correo` (1.7.7) tras pasar las mismas verificaciones.
2. Migración con `bin/installto.sh` + `bin/update.sh` desde la
   instalación 1.5 vigente (ver INSTALL-azcuba.txt, Opción A).
3. Conservar config.inc.php (des_key, db_dsnw) y revisar plugins.

### Caso C: sale una versión nueva de la serie 1.7
Repetir el flujo en la rama `correo` (PHP moderno); no afecta a esta
rama mientras el servidor siga en PHP 7.0.

## 6. Checklist de marca Azcuba (aplicar a cualquier base nueva)

- [ ] config: `product_name = 'Azcuba Primero de Enero'`; `language = 'es_ES'`
- [ ] Logo de login/escritorio en `skins/elastic/images/` (logo textual)
- [ ] favicon.ico de los 3 skins + `plugins/newmail_notifier/favicon.ico`
      (logo Grupo Azucarero; regenerar con `scripts/favicon_azcuba.py`
      si cambia el logo; script guardado junto a los del proyecto)
- [ ] INSTALL-azcuba.txt con los datos reales del servidor
- [ ] SIN `config/config.inc.php` dentro del paquete (solo `.sample`)

## 7. Verificación estándar antes de entregar

- Lint de sintaxis de TODOS los `.php` del árbol (0 fallos reales).
- Arranque real con PHP + sqlite (`bin/initdb.sh`) y curl: GET / 200 con
  la marca, assets 200, installer 200, plugins 200, 0 errores graves.
- ZIP en download/ + push a la rama + este documento actualizado.

## 8. Artefactos entregables (ruta download/)

- `webmail-azcuba-php7.zip` — el paquete de instalación (v1.2).
- `INSTALL-azcuba.txt` — guía de instalación/actualización.
- `HISTORIAL-azcuba.md` — este documento (copia del que vive en la rama).

## 9. Cómo retomar en un chat nuevo

Decirle al agente: "continúa el proyecto webmail Azcuba; lee
HISTORIAL-azcuba.md en la rama `correo-php70` de mi repo wow-lsof y haz
lo que toque según el apartado 5". Las credenciales de GitHub se
piden/regeneran en la sesión; nunca se guardan en este documento.
