# TeamSpeakX

App de voz (Android) para comunidades que usan servidores **TeamSpeak 3**:
conexión manual por IP/puerto, voz por reconocimiento de voz por defecto
(PTT opcional en Ajustes) y diseño oscuro con acento teal.

- **Base de código**: `ts3-mobile` (Apache-2.0) — fork legal, renombrado y reestilizado.
- **Estado actual**: fase de diseño (maquetas v0.3). Ver `ESTADO.md` y `docs/logica-ts3.md`.
- **Regla de trabajo**: cada avance se guarda en esta rama del repo.

## Contenido

```
teamspeakx/
├── ESTADO.md            estado del proyecto, parámetros acordados, próximos pasos
├── docs/logica-ts3.md   mapping de cada pantalla/elemento con la lógica real de TS3
└── mockups/             maquetas HTML + renderer + PNGs renderizados
```

## Maquetas (v0.3)

Para regenerar los PNG: `python3 mockups/render_mockup.py`
(requiere Playwright + Chromium; guarda en `mockups/previews/`).

Pantallas: splash · conexión manual · árbol de canales (idéntico a la captura de
referencia) · chat · ajustes de voz (sensibilidad, eco/ruido, medidor de micro) ·
detalle del micrófono.
