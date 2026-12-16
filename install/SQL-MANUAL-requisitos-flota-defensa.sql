-- ═══════════════════════════════════════════════════════════════
-- AstroIO v2.5.3 — REQUISITOS DE FLOTA Y DEFENSA (17.12.2026)
-- Tablas: uni1_vars / uni2_vars + uni1_vars_requriements / uni2_vars_requriements
--
-- CAMBIOS PEDIDOS POR EL PROPIETARIO:
-- 1) Fragata de Plasma (229 plasma_frigate):
--    · Motor real de vuelo: quitado HIPERESPACIAL -> IMPULSO (vars.speedTech 3 -> 2).
--      Era el fallo de "pide motor impulso y dice que es motor hiper": el requisito
--      era de impulso (117@8) pero la nave VOLABA con speedTech=3 (hiper).
--    · Requisito expedición (124@4) -> PLASMA 4 (122@4).
--    · Requisito HANGAR 7 (nuevo).
-- 2) Crucero Blindado (230 armored_cruiser):
--    · + Tecnología de hiperespacio 6 (114@6) y + Propulsor hiperespacial 5 (118@5).
--    · Tecnología iónica 5 -> 8 (121@8).
--    · Requisito HANGAR 8 (nuevo). Defensa 12 se mantiene.
-- 3) Acorazado de Norio (232 norium_battleship):
--    · + Tecnología de hiperespacio 6 (114@6) y + Propulsor hiperespacial 5 (118@5).
--    · Requisito HANGAR 8 (nuevo). Iónica 10 y Norium 3 se mantienen.
-- 4) heavy_plasma_cannon (416) en uni1: se le añade PLASMA 12 (122@12), que uni2
--    ya tenía — las dos universas quedan idénticas.
-- 5) HANGAR OBLIGATORIO en TODAS las naves y defensas que no lo llevaban:
--    Flota: 228 stealth_hunter -> 5, 231 light_carrier -> 9, 233 carrier_station -> 11,
--           235 destroyer_corvette -> 9, 236 general_frigate -> 12, 237 emperor_dreadnought -> 16
--    Defensa: 409 planet_protector -> 15, 417 advanced_ion_tower -> 8, 418 orbital_antimissile_net -> 7,
--             419 planet_shield -> 9, 420 improved_graviton_cannon -> 17, 421 defender_tower -> 9,
--             422 bunker_bastion -> 11
--    (229 -> 7, 230 -> 8 y 232 -> 8 van en el bloque de abajo, según lo pedido.)
--
-- IDEMPOTENTE: se puede ejecutar varias veces sin duplicar ni dañar.
-- La caché de variables se regenera SOLA al cambiar la BD (firma astrosig en
-- includes/vars.php): no hay que borrar nada a mano.
-- El hangar sólo exige nivel para CONSTRUIR unidades nuevas: flotas y defensas
-- ya construidas no se tocan.
-- ═══════════════════════════════════════════════════════════════

-- ─────────────────────────────────────────────────────────────
-- BLOQUE A — sets completos de las 4 unidades retocadas (uni1 y uni2)
-- Se borran sus filas de requisito y se vuelven a insertar limpias.
-- ─────────────────────────────────────────────────────────────

DELETE FROM uni1_vars_requriements WHERE elementID IN (229,230,232,416);
INSERT INTO uni1_vars_requriements (elementID, requireID, requireLevel) VALUES
-- Fragata de Plasma: hangar 7 + impulso 8 + plasma 4 (adiós expedición 124@4)
(229, 21, 7),
(229,117, 8),
(229,122, 4),
-- Crucero Blindado: hangar 8 + defensa 12 + hiper tec 6 + propulsor hiper 5 + iónica 8
(230, 21, 8),
(230,110,12),
(230,114, 6),
(230,118, 5),
(230,121, 8),
-- Acorazado de Norio: hangar 8 + hiper tec 6 + propulsor hiper 5 + iónica 10 + norium 3
(232, 21, 8),
(232,114, 6),
(232,118, 5),
(232,121,10),
(232,134, 3),
-- Cañón de plasma pesado: hangar 9 + plasma 12 + expedición 6 (igual que uni2)
(416, 21, 9),
(416,122,12),
(416,124, 6);

DELETE FROM uni2_vars_requriements WHERE elementID IN (229,230,232,416);
INSERT INTO uni2_vars_requriements (elementID, requireID, requireLevel) VALUES
(229, 21, 7),
(229,117, 8),
(229,122, 4),
(230, 21, 8),
(230,110,12),
(230,114, 6),
(230,118, 5),
(230,121, 8),
(232, 21, 8),
(232,114, 6),
(232,118, 5),
(232,121,10),
(232,134, 3),
(416, 21, 9),
(416,122,12),
(416,124, 6);

-- ─────────────────────────────────────────────────────────────
-- BLOQUE B — hangar para el resto de naves y defensas que no lo llevaban
-- (sólo se toca su fila de hangar, las demás requisito quedan intactas)
-- ─────────────────────────────────────────────────────────────

DELETE FROM uni1_vars_requriements
WHERE requireID = 21
  AND elementID IN (228,231,233,235,236,237,409,417,418,419,420,421,422);
INSERT INTO uni1_vars_requriements (elementID, requireID, requireLevel) VALUES
(228, 21,  5), -- Cazador furtivo
(231, 21,  9), -- Nodriza ligera
(233, 21, 11), -- Portaestaciones
(235, 21,  9), -- Corbeta destructora
(236, 21, 12), -- Fragata de general
(237, 21, 16), -- Dreadnought del emperador
(409, 21, 15), -- Protector planetario
(417, 21,  8), -- Torre iónica avanzada
(418, 21,  7), -- Red antimisiles orbital
(419, 21,  9), -- Escudo planetario
(420, 21, 17), -- Cañón de gravitón mejorado
(421, 21,  9), -- Torre de defensa
(422, 21, 11); -- Bastión búnker

DELETE FROM uni2_vars_requriements
WHERE requireID = 21
  AND elementID IN (228,231,233,235,236,237,409,417,418,419,420,421,422);
INSERT INTO uni2_vars_requriements (elementID, requireID, requireLevel) VALUES
(228, 21,  5),
(231, 21,  9),
(233, 21, 11),
(235, 21,  9),
(236, 21, 12),
(237, 21, 16),
(409, 21, 15),
(417, 21,  8),
(418, 21,  7),
(419, 21,  9),
(420, 21, 17),
(421, 21,  9),
(422, 21, 11);

-- ─────────────────────────────────────────────────────────────
-- BLOQUE C — motor real de la Fragata de Plasma: HIPER -> IMPULSO
-- (1 = combustión, 2 = impulso, 3 = hiperespacial; class.FleetFunctions.php)
-- ─────────────────────────────────────────────────────────────
UPDATE uni1_vars SET speedTech = 2 WHERE elementID = 229 AND speedTech <> 2;
UPDATE uni2_vars SET speedTech = 2 WHERE elementID = 229 AND speedTech <> 2;

-- ═══════════════════════════════════════════════════════════════
-- CONTROL — estas 4 consultas DEBEN salir SIN filas.
-- Si sale alguna, revisar antes de continuar.
-- ═══════════════════════════════════════════════════════════════

-- 1) TODA nave/defensa/misil debe llevar requisito de hangar (uni1 y uni2)
SELECT 1 AS uni, v.elementID, v.name
FROM uni1_vars v
LEFT JOIN uni1_vars_requriements r ON r.elementID = v.elementID AND r.requireID = 21
WHERE v.class IN (200,400,500) AND r.elementID IS NULL
UNION ALL
SELECT 2 AS uni, v.elementID, v.name
FROM uni2_vars v
LEFT JOIN uni2_vars_requriements r ON r.elementID = v.elementID AND r.requireID = 21
WHERE v.class IN (200,400,500) AND r.elementID IS NULL;

-- 2) Sets exactos de las unidades retocadas: cualquier fila rara se lista aquí
SELECT 1 AS uni, elementID, requireID, requireLevel
FROM uni1_vars_requriements
WHERE elementID IN (229,230,232,416)
  AND (elementID,requireID,requireLevel) NOT IN (
    (229,21,7),(229,117,8),(229,122,4),
    (230,21,8),(230,110,12),(230,114,6),(230,118,5),(230,121,8),
    (232,21,8),(232,114,6),(232,118,5),(232,121,10),(232,134,3),
    (416,21,9),(416,122,12),(416,124,6))
UNION ALL
SELECT 2 AS uni, elementID, requireID, requireLevel
FROM uni2_vars_requriements
WHERE elementID IN (229,230,232,416)
  AND (elementID,requireID,requireLevel) NOT IN (
    (229,21,7),(229,117,8),(229,122,4),
    (230,21,8),(230,110,12),(230,114,6),(230,118,5),(230,121,8),
    (232,21,8),(232,114,6),(232,118,5),(232,121,10),(232,134,3),
    (416,21,9),(416,122,12),(416,124,6));

-- 3) Requisitos duplicados (no debe existir ni uno)
SELECT 1 AS uni, elementID, requireID, COUNT(*) AS repetidos
FROM uni1_vars_requriements GROUP BY elementID, requireID HAVING COUNT(*) > 1
UNION ALL
SELECT 2 AS uni, elementID, requireID, COUNT(*) AS repetidos
FROM uni2_vars_requriements GROUP BY elementID, requireID HAVING COUNT(*) > 1;

-- 4) Motor real de la Fragata de Plasma (debe quedar en 2 = impulso)
SELECT 1 AS uni, elementID, speedTech FROM uni1_vars WHERE elementID = 229 AND speedTech <> 2
UNION ALL
SELECT 2 AS uni, elementID, speedTech FROM uni2_vars WHERE elementID = 229 AND speedTech <> 2;
