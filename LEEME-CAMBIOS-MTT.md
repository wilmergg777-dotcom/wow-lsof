# 🔥 CLON MTT REAL — Mesa estilo MTT Sports (rama poker, 12-dic)

## Qué cambió

Se rediseñó `frontend/src/PokerTable.jsx` para que la mesa se vea **igual a MTT Sports** (mtt.xyz), usando el diseño REAL capturado desde la web de MTT y los **assets originales de MTT** extraídos de la rama `MTT` de este mismo repositorio.

### 1. La mesa (vista)
- **Rail antracita** con textura de fieltro real de MTT (`rail-texture.png`) y línea de acento dorada fina.
- **Paño verde** con luz radial + textura con patrón de palos (`felt-pattern.png`); Omaha azul y Short Deck púrpura conservan su tinte.
- **Doble logo de marca de agua** "ROYALBET SPORTS" (izquierda y derecha, como los dos logos de MTT).
- **Texto de la sala al centro**: Players 9-Max / Blinds / tipo de juego — como MTT.
- **Mazo rojo del dealer** con el dorso real de MTT.
- **Fondo de sala** gris tela oscura con textura (antes azul oscuro).

### 2. Asientos
- **Efecto al SENTARSE**: `bounce-in` real de MTT (`mttBounceIn`) + aro teal + sonido de silla.
- **Anillo de turno**: verde neón para rivales y **DORADO para ti**, con el **contador de segundos DENTRO del avatar** (igual que MTT).
- **Píldora de acción/posición encima del asiento**: Fold / All-In (roja) / Small Blind / Big Blind.
- Caja de nombre **negra translúcida** con el **stack en AMARILLO**.
- Asientos vacíos: círculo oscuro con silueta (antesborde punteado).

### 3. Cartas estilo MTT
- **Colores por palo**: ♦ azul, ♥ rojo, ♠ negro, ♣ verde.
- **Rank GIGANTE abajo-centro y palo arriba-centro** (nuevo layout de carta).
- **Dorso ROJO ornamental real de MTT** (`card-back.png`) para el estilo Clásico (los estilos comprados en la Tienda se respetan).

### 4. Marcadores de apuestas
- **Ficha real de MTT** (azul/dorada, `chip-vector.png`) en apuestas y bote.
- Píldora oscura con el **monto en blanco** (antes dorada).
- **Pot**: "Pot:" en blanco + monto en amarillo.

### 5. Panel de acciones (los marcadores para subir)
- **Fila de sizing estilo MTT**: `2 BB · 3 BB · 4 BB · 5 BB · 6 BB · All-In` (cajas oscuras).
- **Slider con agarradera BLANCA tipo píldora** + caja del monto a la derecha.
- Botones grandes: **Pasar/Fold ROJO · Igualar/Call AZUL · Subir/Raise NARANJA**, cada uno con el monto debajo (igual a MTT).
- En móvil: mismos colores MTT.

### 6. Sonidos reales de MTT (`frontend/public/mtt/sounds/`)
- **Voces del anunciante**: `voice-fold / voice-call / voice-check / voice-bet / voice-raise / voice-allin` (mp3 reales de MTT).
- El frontend detecta la acción de cada rival y pone la voz correcta (subió → "Raise", igualó → "Bet", pasó → "Fold", check → "Check", all-in → "All-in").
- **Victoria**: `win.mp3` al ganar el showdown. **Knockout**: `knock-out.mp3` cuando un jugador queda a 0.
- Fichas: golpe de ficha `dothit.mp3` en cada apuesta. Todo respeta el volumen y el interruptor de sonido de Ajustes.

## Archivos tocados
- `frontend/src/PokerTable.jsx` (mesa, asientos, cartas, fichas, panel, sonido)
- `frontend/public/mtt/sounds/*.mp3` (9 audios reales de MTT)
- `frontend/public/mtt/img/*.png|jpg` (ficha, dorso, texturas, paño)

## Cómo actualizar tu servidor
1. Sube los archivos (o haz `git pull origin poker` en el servidor).
2. En `frontend/`: `npm install` (si es install limpio) y luego `npm run build`.
3. Reinicia el proceso del frontend (`pm2 restart <nombre>` según `ecosystem.config.js`).
4. Recarga la mesa con Ctrl+F5 (los navegadores cachean los mp3).

---

# 🔥 RONDA 13-dic — ZONA PRIVADA MTT COMPLETA (sesión real con login)

## Análisis hecho dentro de MTT (sesión logueada de verdad)
Con el código de verificación se entró a la cuenta real y se capturaron:
- **Mini juegos**: Plinko (tablero+bet+ROWS/BALLS+Difficulty+Public Bets), Crash (cohete, auto-withdraw, tabla de jugadores), **Video Poker** (tabla de pagos exacta), y descubiertos **Mines y Flip**.
- **Mesa real jugando**: paño azul con borde madera, jackpot 777, fichas con monto, píldoras Fold/Check/Call, Big Blind con anillo timer.
- **Paneles "arriba del bar"**: chat con frases rápidas de MTT (12 frases reales) y grid de emojis 3D de poker.
- **Multimesa**: tabs arriba (Finish verde / Spectating azul / activa naranja) + límite de 4 salas con reemplazo de la más antigua.
- **Tab "Me"**: menú completo de perfil (Wallet, Tickets, Backpack, Friends Room, Career, My Games, VIP Center, Invite Friends, Marked Hands, Tags, Identity Verification, Account Security, Settings…).
- **Invite Friends**: banner compartido, rebate multinivel (10%/4%/4% en MTT), link + Copy/Share, Income/User stats.
- **Settings**: tabs Sounds/Display/Notifications/Theme/Bet, toggles iOS menta, selector de voz, vibration.

## Implementado en este proyecto (commit ae0c708d)
1. **Settings**: estilo MTT — tabs con subrayado MENTA, toggles iOS menta (#3cf2b6), panels oscuros redondeados, fondo negro.
2. **Perfil = hub "Me"**: al abrir Perfil se ve el menú MTT (avatar + @handle + cards agrupadas con navegación a Cartera/Tienda/Actividad/Salas/Carrera/Mis Juegos/Invitar Amigos/Seguridad/Ajustes). La vista anterior es "Carrera".
3. **Invite Friends**: banda dorada de REBATE MULTINIVEL con el **25% real** (backend `referral_rake_share=25`), link + Copiar + **Compartir** (Web Share API).
4. **Mesa — frases rápidas**: las 12 frases reales de MTT traducidas, en el chat desktop y móvil; al tocar se envían.
5. **Tabs multimesa estilo MTT**: píldoras arriba-centro (verde = mesa, naranja = activa) con botón ✕ para salir de cada una; solo cuando hay más de 1 mesa.
6. **3 mini juegos nuevos** en Mini Juegos:
   - **Video Poker**: tabla de pagos EXACTA de MTT (Royal 4,000 → Jacks or Better 5), HOLD de cartas, coin value ×2/÷2, 5 monedas por mano.
   - **Mines**: grid 5×5, 3/5/10 minas, multiplicador matemático justo (edge 1%) y retiro en cualquier momento.
   - **Flip**: cara/cruz con pago x1.98 y animación de giro.
   - (Plinko y Crash ya existían; renombrados a Plinko/Crash en el selector.)

## Endpoints afectados
- `GET /api/games/ranking` (nuevo, público) — top por balance_ntx.
- No se cambió ninguna otra ruta de backend.

---

# 🔧 RONDA 15 (13-dic) — ADMIN, MÓDULO Y CLUB

Analizado primero el repo fresco de GitHub (rama poker) con TODOS los cambios manuales (rondas 1-14) — no se trabajó sobre versiones viejas.

## 1. Admin · Billetera (Gestión del Casino)
- La pestaña "Módulos" se sustituyó por **"Inversiones · Retiro"** con UN solo interruptor **MUERTO** (decorativo, con candado 🔒, cursor bloqueado): las inversiones y el retiro son fijos y están SIEMPRE activos.
- El interruptor ya no llama a ninguna API.

## 2. Config Servidor → nueva pestaña "🧩 Módulo"
- Toda la gestión de módulos (activar/desactivar funciones del casino) se movió aquí, segunda pestaña después de Discord.
- Filtra fuera las claves `inversion*` / `retiro*` (ya no son configurables).
- Nota clara: desactivado = oculto para usuarios Y admin, instantáneo.

## 3. Club: desactivado = invisible para admin y usuario
- Causa del bug: el frontend solo miraba la clave EXACTA `clubs` y tu fila en `app_modules` puede tener otra clave (`club`), así que el filtro nunca saltaba.
- Ahora `clubOn` exige un módulo de club EXPLÍCITAMENTE activo (`clubs` **o** `club`); sin fila activa → el Club desaparece del menú lateral, de las rutas y redirige al lobby — para admin y usuario por igual.
- Si un día quieres el club de vuelta: actívalo en Config Servidor → 🧩 Módulo y reaparece.

## Archivos tocados
- `frontend/src/App.jsx` — `clubOn` multi-clave + guard de redirección + nav/rutas con `clubOn`.
- `frontend/src/AdminPanel.jsx` — pestaña Inversiones · Retiro (interruptor muerto); fuera loadModules/toggleModule.
- `frontend/src/ServerConfig.jsx` — pestaña 🧩 Módulo con la gestión completa de módulos.
- Sin cambios de backend (GET/PUT /api/modules ya existían; retiros/inversiones siguen activos por defecto en system_settings).

---

# 🏆 RONDA 16 (13-dic) — CLASIFICATORIAS CON PREMIO AUTOMÁTICO + BILLETERA FUNCIONAL

Basado en la captura de ClubGG ("Crear Una Tabla De Clasificación") subida por el usuario.

## 1. Torneos clasificatorios (nuevo)
- **El admin crea la tabla** en Config Servidor → pestaña nueva **🏆 Clasificatoria**: Título + Periodo (inicio ~ fin) + Premio NTX-20 al puesto 1. Botón Crear (verde, como ClubGG).
- **Puntos = NTX-20 netos ganados en las mesas CASH** durante el periodo: el motor de poker toma un snapshot de stacks al empezar cada mano (startHand) y reporta el delta neto al terminar (showdown y awardPot) por el endpoint interno `/api/poker/internal/leaderboard-hand` (X-Internal-Token). Práctica y torneos internos NO puntúan.
- **Burbuja flotante en el lobby** (pulso verde, estilo ClubGG) cuando hay clasificatoria activa: muestra nombre + premio y al pulsarla se abre la **Tabla de Clasificación** (página nueva TournamentClasificatoria).
- La tabla muestra: EN VIVO, premio, **desde cuándo empezó**, **cuándo termina (cuenta atrás en vivo)**, posiciones con medallas 🥇🥈🥉 y **tu fila resaltada en verde** (aunque estés fuera del top 50 se ancla tu puesto). Refresco automático cada 20s.
- **Premio automático**: cron cada 60s en el backend; cuando end_at llega, acredita el premio al 1º (UPDATE wallets) y le envía notificación al buzón. Botones admin "🏁 Terminar ahora" (entrega al líder actual) y "✖ Cancelar" (sin premio).
- Tablas nuevas auto-creadas al arrancar (no hace falta re-importar init_db.sql): `leaderboard_tournaments` y `leaderboard_scores`.

## 2. Admin Billetera 100% funcional (pide: DOS botones independientes)
- La pestaña "Inversiones · Retiro" de Admin · Gestión del Casino ahora tiene **DOS interruptores independientes y funcionales**: Inversiones y Retiros (wallet_settings vía GET /api/admin/settings + POST /api/admin/settings/toggle).
- Desactivado = el botón RECIBIR / RETIRAR **desaparece de la billetera del usuario** (Wallet.jsx ya leía systemStatus).

## 3. 🔥 Bug crítico corregido: system-status invertido
- `setting_value` es VARCHAR: con '1' guardado como texto, `=== 1` daba false y el usuario veía los botones **OCULTOS cuando el admin activaba** (y visibles al desactivar). `/wallet/system-status` ahora parsea '1'/'0'/'1' string/int correctamente.

## Archivos tocados
- backend/routes/tournaments.js (NUEVO), server.js (mount), pokerGame.js (snapshot + reportScores), routes/wallet.js (fix), init_db.sql (tablas)
- frontend: TournamentClasificatoria.jsx (NUEVO), App.jsx (burbuja + ruta + poll), ServerConfig.jsx (pestaña Clasificatoria), AdminPanel.jsx (2 interruptores funcionales)

---

# 🛍️ RONDA 17 (13-dic) — TIENDA LLENA + SOPORTE (idea de la rama `tienda`)

## 1. La Tienda ya NO sale vacía (emojis y cartas en venta)
- **Causa**: el catálogo vivía solo en init_db.sql y en la BD del servidor nunca se re-importó → sección de emojis sin nada.
- **Fix**: el backend ahora **siembra el catálogo solo al arrancar** (`services/shop.js → ensureCatalog()`, INSERT IGNORE con IDs fijos, no duplica): 24 emojis con efecto (1-4 NTX-20), 8 regalos consumibles (6-100 NTX-20) y **6 estilos de cartas**.
- **Estilos de cartas nuevos comprables**: Clásico (gratis), **Neón 5**, **Vintage 8**, **Esmeralda 12**, **Real Púrpura 20**, **Dorado 30 NTX-20**. La mesa los usa al equiparlos en la Tienda (PokerTable CARD_STYLES) y la Tienda los previsualiza.
- 🔥 Corregido el desajuste `classic`(EN) vs `clasico`(ES): el estilo equipado ahora sí pega en la mesa.
- 🔥 Corregido el "Fiesta0": en la pestaña "Todos" JSX pintaba un `0` tras el nombre (`cat==='all' && item.consumable` con consumable=0 numérico).
- Los emojis comprados salen disponibles en el selector de la mesa (solo se pueden enviar los propios; `table:emote` valida con X-Internal... con ownership).

## 2. Tragamonedas ELIMINADO por completo
- Quitado del nav móvil, del lobby (icono) y su ruta placeholder. En su lugar quedó el icono **🎧 Soporte** en el lobby.

## 3. Anuncio del admin → Buzón de Mensajes de TODOS los usuarios
- Ya existía (Anuncios Globales: buzón + correo opcional); ahora es **sin límite práctico de caracteres** (validador de 5000 → 50000; la columna es TEXT de 65k). Etiqueta actualizada en la UI.

## 4. 🎧 Sistema de Soporte (copiado de la idea de tu rama `tienda`)
- **Usuario (página nueva Soporte, icono en el lobby)**: 3 pestañas **Soporte (5 máx) / Bugs (10 máx) / Sugerencias (5 máx)** con contador "X de N abiertos"; "+ Abrir un ticket" (asunto 120 + descripción 5000); lista con insignias de estado; conversación por ticket con respuestas del EQUIPO destacadas en verde; responder; cerrar/reabrir (responder en uno cerrado no rompe: se avisa; cerrar libera cupo). Límites aplicados EN EL SERVIDOR.
- **Admin (Admin → pestaña 🎧 Soporte)**: resumen por tipo (abiertos/total), filtros (tipo, solo abiertos, búsqueda), detalle con conversación completa, **responder como equipo** (notifica al buzón del usuario), **cambiar estado** (Abierto/En revisión/Resuelto/Cerrado) y **prioridad** (Baja/Normal/Alta), eliminar ticket con confirmación.
- Tablas nuevas auto-creadas al arrancar: `support_tickets` y `support_messages` (no hay que importar SQL).
- Cada respuesta/cambio de estado avisa al usuario por el buzón.

## Archivos tocados
- backend: services/shop.js (ensureCatalog + regla de precios), routes/support.js (NUEVO), server.js (mount), middlewares/validators.js (anuncio 50000), init_db.sql (estilos)
- frontend: Tienda.jsx (fix 0), Soporte.jsx (NUEVO), App.jsx (ruta Soporte, sin Tragamonedas), AdminPanel.jsx (pestaña Soporte), ServerConfig.jsx (etiqueta anuncio)

## 4b. 🔥 AJUSTE 13-dic (2ª pasada): entradas del Soporte en el MENÚ DEL AVATAR
- Dónde se marca el usuario en la captura: menú desplegable del avatar (Perfil, Billetera, ...).
  - **"🎧 Soporte y reportes"** (icono de chat, estilo normal del menú) → TODOS los usuarios: abre la página para abrir tickets (soporte/bug/sugerencia).
  - **"🛡 Soporte Admin"** (DORADO igual que Admin Billetera) → **SOLO superadmin** (misma condición `user.role === 'superadmin'`); los usuarios normales NO la ven. Abre la nueva página `AdminSoporte`.
- **Quitada** la pestaña "🎧 Soporte" que estaba dentro de Admin Billetera (Gestión del Casino) — la gestión del soporte ahora vive en su propia página desde el menú.
- El icono "Soporte" del lobby sigue existiendo (abre la misma página de tickets del usuario).
