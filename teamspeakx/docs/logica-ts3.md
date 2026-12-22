# TeamSpeakX · Lógica UI ↔ TeamSpeak 3

Cómo se conecta cada elemento del diseño con el protocolo/lógica real de TeamSpeak 3
(implementación prevista sobre `ts3-mobile` / ts3j, Apache-2.0). Objetivo: que la app
trabaje bien con servidores TeamSpeak 3 reales **sin romper nada**.

## 1. Conexión manual

| UI | Lógica |
|---|---|
| IP + Puerto (9987) + contraseña + apodo | Conexión TS3 según librería (`ts3-protocol`); el puerto de voz es 9987 UDP por defecto |
| Servidores recientes | Historial local (Room/SharedPreferences); no toca el servidor |

## 2. Sistema de voz (por defecto: reconocimiento de voz)

- **VAD (activación por voz)** es una decisión 100% del CLIENTE: el micrófono se
  abre siempre, se mide el nivel (dB) y solo se transmiten paquetes Opus cuando el
  nivel supera el umbral. El servidor TS3 no cambia nada.
  - Slider **Sensibilidad de voz** = umbral en dB (estilo TeamSpeak: de -40 dB a 0 dB).
  - **Medidor de micrófono** = nivel en vivo para que el usuario haga pruebas y ajuste
    el umbral (la barra debe superar la línea al hablar normal).
- **PTT (modo manual)**: se activa solo desde Ajustes. Mientras el botón central del
  micro esté pulsado se transmite; al soltar, se corta.
- **Reducir eco (AEC)** y **Reducir ruido (RNNoise)**: filtros de audio del cliente
  (módulo `audio-opus` / capa de captura). No afectan al protocolo.

## 3. Estados y su icono (idénticos a TeamSpeak 3)

| Estado | Cómo llega | Icono en el árbol |
|---|---|---|
| Mute micrófono propio | Flag `input muted` del cliente, se anuncia al servidor | Mic tachado (rojo) |
| Mute sonido propio | Flag `output muted` del cliente, se anuncia al servidor | Bocina tachada (roja) |
| Ausente (AFK) | Flag `away` + mensaje de ausencia | Reloj (ámbar) + nombre gris itálica |
| Hablando | Evento de "cliente hablando" que el servidor difunde al canal | Bolita azul con halo que parpadea (TS3 nativo usa halo verde; aquí azul/crema por diseño propio) |
| Silencio | Sin eventos de voz | Bolita crema |
| Comandante de canal | Flag `channel commander` del cliente | Corona dorada |
| Grupos de servidor (iconos de jugador) | `client_servergroups` → iconos asociados a los grupos | Estrella/badge junto al nombre |

## 4. Iconos de canales y jugadores (personalizados)

- El servidor TS3 puede asignar un icono a cada canal (`channel_icon_id`) y a los
  grupos de servidor (iconos de jugador).
- Los iconos viven en la carpeta `/icons` del servidor y se descargan por
  **FileTransfer** (mismo mecanismo que usa el cliente oficial); se cachean
  localmente y se muestran en el árbol.
- Iconos estándar que siempre se respetan: **casa** = canal por defecto,
  **candado** = canal con contraseña, **bocina** = canal subscrito/no subscrito
  (se oye o no se oye).

## 5. Usuarios en subcanales

- Opción (botón 5º de la barra inferior): mostrar los clientes que están dentro de
  subcanales **colapsados**, agregados bajo el canal padre (como en TeamSpeak 3).
- El badge teal del botón indica cuántos usuarios quedaron ocultos al colapsar.

## 6. Barra inferior

| Icono | Acción | Nota |
|---|---|---|
| 1 Chat | Abre el chat del canal/servidor | Mensajes de texto TS3 |
| 2 Micro | Mutea/desmutea tu micrófono | Flag cliente → todos ven el icono tachado |
| 3 Micro central (grande) | Indicador de voz + PTT en modo manual | Onda azul animada mientras transmites |
| 4 Bocina | Mutea/desmutea el sonido (no oír a los demás) | Flag cliente |
| 5 Usuarios | Mostrar usuarios de los subcanales | Badge = nº de ocultos |

## 7. Límites y cuidado (para no romper nada)

- No se toca el APK propietario ni sus assets; todo el diseño es propio.
- VAD/PTT/estados son del cliente: cualquier cliente TS3 legítimo puede hacerlos.
- Los iconos estándar se dibujan como vector assets propios (mismas formas
  reconocibles: mic tachado, bocina tachada, reloj, corona, candado, casa).
- Si el servidor no tiene iconos personalizados, el árbol se muestra sin ellos.
