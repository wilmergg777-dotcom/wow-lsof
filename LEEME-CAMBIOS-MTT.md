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
