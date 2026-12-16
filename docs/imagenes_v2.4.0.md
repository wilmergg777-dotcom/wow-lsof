# AstroIO v2.4.0 — Mapa de imágenes nuevas (ID → ubicación)

Este documento lista TODAS las imágenes añadidas en la versión 2.4.0 con su
**ID de elemento del juego**, su **ubicación exacta** dentro del repo y su
**nombre mostrado**. Para cambiar cualquier imagen en el futuro: reemplaza el
archivo en esa ruta manteniendo el nombre (los GIF para elementos del juego,
JPG para razas/facciones).

> Convención del tema: los elementos (edificios, técnicas, naves, defensas)
> usan `styles/theme/gow/gebaeude/<ID>.gif` y las plantillas los referencian
> automáticamente por `{$dpath}gebaeude/{$ID}.gif`. No hay que tocar código
> para actualizar una imagen: basta sustituir el archivo.

## 1. Edificios y técnicas (recursos nuevos)

| ID | Elemento | Ubicación |
|----|----------|-----------|
| 7 | Mina de Norio | `styles/theme/gow/gebaeude/7.webp` |
| 17 | Mina de Germanio | `styles/theme/gow/gebaeude/17.webp` |
| 25 | Almacén de Norio | `styles/theme/gow/gebaeude/25.webp` |
| 26 | Almacén de Germanio | `styles/theme/gow/gebaeude/26.webp` |
| 134 | Tecnología de Procesado de Norium | `styles/theme/gow/gebaeude/134.webp` |
| 135 | Tecnología de Procesado de Germanium | `styles/theme/gow/gebaeude/135.webp` |

## 2. Naves nuevas (228-237)

| ID | Nave | Ubicación |
|----|------|-----------|
| 228 | Cazador Furtivo | `styles/theme/gow/gebaeude/228.webp` |
| 229 | Fragata de Plasma | `styles/theme/gow/gebaeude/229.webp` |
| 230 | Crucero Blindado | `styles/theme/gow/gebaeude/230.webp` |
| 231 | Nodriza Ligera | `styles/theme/gow/gebaeude/231.webp` |
| 232 | Acorazado de Norio | `styles/theme/gow/gebaeude/232.webp` |
| 233 | Portaestaciones | `styles/theme/gow/gebaeude/233.webp` |
| 234 | Taladrador de Norio | `styles/theme/gow/gebaeude/234.webp` |
| 235 | Corbeta del Destructor | `styles/theme/gow/gebaeude/235.webp` |
| 236 | Fragata del General | `styles/theme/gow/gebaeude/236.webp` |
| 237 | Dreadnought del Emperador | `styles/theme/gow/gebaeude/237.webp` |

## 3. Defensas nuevas (416-422)

| ID | Defensa | Ubicación |
|----|---------|-----------|
| 416 | Cañón de Plasma Pesado | `styles/theme/gow/gebaeude/416.webp` |
| 417 | Torre de Iones Avanzada | `styles/theme/gow/gebaeude/417.webp` |
| 418 | Red Antimisiles Orbital | `styles/theme/gow/gebaeude/418.webp` |
| 419 | Escudo Planetario | `styles/theme/gow/gebaeude/419.webp` |
| 420 | Cañón Gravitónico Mejorado | `styles/theme/gow/gebaeude/420.webp` |
| 421 | Torre del Defensor | `styles/theme/gow/gebaeude/421.webp` |
| 422 | Bastión del Búnker | `styles/theme/gow/gebaeude/422.webp` |

## 4. Iconos del mercado (módulo 45)

| Recurso | Ubicación |
|---------|-----------|
| Norium | `styles/theme/gow/mercado/norium.webp` |
| Germanio | `styles/theme/gow/mercado/germanio.webp` |

## 5. Razas (tabla `uni1_races`, columna `race_img`)

| race_id | Raza | Ubicación |
|---------|------|-----------|
| 1 | PREDATORS | `styles/theme/gow/razas/raza_predators.webp` |
| 2 | ALIENS | `styles/theme/gow/razas/raza_aliens.webp` |
| 3 | CHARTER | `styles/theme/gow/razas/raza_charter.webp` |
| 4 | SARCKS | `styles/theme/gow/razas/raza_sarcks.webp` |
| 5 | ESPECTROS | `styles/theme/gow/razas/raza_espectros.webp` |
| 6 | MERCADERES | `styles/theme/gow/razas/raza_mercaderes.webp` |

## 6. Facciones (tabla `uni1_factions`, columna `faction_img`)

| faction_id | Facción | Ubicación |
|------------|---------|-----------|
| 1 | Pirata | `styles/theme/gow/facciones/fac_pirata.webp` |
| 2 | Mineros | `styles/theme/gow/facciones/fac_mineros.webp` |
| 3 | Defensores | `styles/theme/gow/facciones/fac_defensores.webp` |
| 4 | Tecnócratas | `styles/theme/gow/facciones/fac_tecnocratas.webp` |
| 5 | Exploradores | `styles/theme/gow/facciones/fac_exploradores.webp` |
| 6 | Comerciantes | `styles/theme/gow/facciones/fac_comerciantes.webp` |

## 7. Cómo actualizar una imagen en el futuro

1. Prepara la imagen nueva (GIF 512×512 o más para elementos; JPG para razas/facciones).
2. Sustituye el archivo en la ruta de la tabla correspondiente, con el MISMO nombre.
3. Si es una raza/facción, no hace falta nada más (la ruta ya está en la BD).
4. Las imágenes de elementos no requieren rebuild de caché: el navegador las
   referencia directamente (`{$dpath}gebaeude/<ID>.gif`). Haz Ctrl+F5 para
   verlas si el navegador las cacheó.
