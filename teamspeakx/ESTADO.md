# TeamSpeakX · Estado del proyecto

> App de voz para que los miembros de la comunidad se conecten por voz a servidores
> TeamSpeak 3. Base legal: proyecto open source **ts3-mobile (Apache-2.0)** renombrado
> y reestilizado. **NO se descompila ni modifica el APK propietario** subido por el
> usuario (TeamSpeak 3 Android 3.0.31): solo se usa como referencia visual.

## REGLA DE TRABAJO (acordada con el usuario)

**Cada avance se guarda en esta rama (`ro`) de este repo.** Después de cada hito
(maquetas, rebranding, build, fix) se hace commit + push aquí, para que ninguna
sesión de trabajo pierda el contexto.

## Parámetros acordados

| Parámetro | Valor |
|---|---|
| Nombre de la app | TeamSpeakX (aviso: si se distribuye público, el nombre podría recibir queja de marca; plan B: TSX / VozX) |
| Servidor | Manual: el usuario escribe IP / puerto / contraseña / apodo |
| Tema | Oscuro casi negro + acento teal (#00B8D4), estilo de la captura de referencia |
| Sistema de voz | Por defecto **activación por voz** (VAD); modo manual (PTT) solo desde Ajustes, y entonces se mantiene pulsado el micro central |
| Estados de usuario | Bolita **azul que parpadea** = hablando; **crema** = silencio |
| Iconos de estado | Idénticos a TeamSpeak 3: mic tachado (mute micro), bocina tachada (mute sonido), reloj (ausente), corona (comandante), candado, casa (canal por defecto) |
| Iconos personalizados | El servidor puede asignar iconos a canales y jugadores (grupos de servidor); la app los descarga y muestra en el árbol |
| Barra inferior | 5 iconos: chat · mute micro · **MIC central grande con onda azul animada** · mute bocina · usuarios en subcanales (badge con número) |

## Estado actual (v0.3 — este commit)

Maquetas HTML renderizadas a PNG (6 pantallas), verificadas automáticamente:

1. Splash / marca
2. Conexión manual (IP, puerto, contraseña, apodo + recientes)
3. **Árbol de canales idéntico a la captura del usuario** ("Gaming Server", burbujas
   azules, Gaming rojo, Rocket League desplegado con Armstrong/Cougar/Fury/Jester/
   Maverick/Slider, Study recortado como en la foto) + FAB teal + barra inferior de
   5 iconos con micro central y onda azul animada + chip de activación por voz
4. Chat de canal
5. Ajustes: modo de voz (reconocimiento por defecto / PTT), medidor de micrófono con
   prueba, slider de sensibilidad, reducir eco (AEC) y reducir ruido (RNNoise)
6. Detalle: onda azul animada vs silencio + catálogo de iconos de estado de TS3

## Próximos pasos

1. Aprobación del diseño v0.3 por el usuario.
2. Rebranding de `ts3-mobile`: `app_name` → TeamSpeakX, `applicationId`/`namespace`
   nuevos, icono y colores teal oscuro, conexión manual por defecto.
3. Implementar en Kotlin/Compose: VAD por defecto + PTT opcional, estados de la
   bolita azul/crema, iconos TS3 y personalizados, barra inferior de 5 iconos,
   Ajustes con sensibilidad/eco/ruido/medidor (ver `docs/logica-ts3.md`).
4. Compilar APK debug y firmar.

## Mapa de archivos

```
teamspeakx/
├── ESTADO.md                  <- este archivo (estado + regla)
├── README.md                  <- resumen del proyecto
├── docs/logica-ts3.md         <- mapping UI -> protocolo/lógica TS3
└── mockups/
    ├── mockup_teamspeakx.html <- fuente de las maquetas (v0.3)
    ├── render_mockup.py       <- renderer Playwright + verificación
    └── previews/*.png         <- PNG renderizados (overview + 6 pantallas)
```

Base del código: clonar `ts3-mobile` (Apache-2.0) cuando se pase a la fase de build.
