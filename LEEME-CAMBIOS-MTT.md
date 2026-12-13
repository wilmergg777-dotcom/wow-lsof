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
