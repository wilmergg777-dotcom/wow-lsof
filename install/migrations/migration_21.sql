-- ============================================================
-- AstroIO v7.29 — REQUISITOS EXACTOS DE LOS 20 OFICIALES (601-620)
-- Cadena de dependencias oficial (pide el propietario):
--   603 Ingeniero   ← Geólogo 5
--   604 Tecnócrata  ← Almirante 5
--   605 Constructor ← Geólogo 10 + Ingeniero 2
--   606 Científico  ← Geólogo 10 + Ingeniero 2
--   607 Almacenista ← Constructor 1
--   608 Defensor    ← Científico 1
--   609 Protector   ← Geólogo 20 + Ingeniero 10 + Constructor 3 +
--                     Científico 3 + Almacenista 2 + Defensor 2
--   610 Espía       ← Almirante 10 + Tecnócrata 5
--   611 Comandante  ← Almirante 10 + Tecnócrata 5
--   612 Destructor  ← Espía 1
--   613 General     ← Comandante 1
--   614 Conquistador← Almirante 20 + Tecnócrata 10 + Espía 2 +
--                     Comandante 2 + Destructor 1 + General 3
--   615 Emperador   ← Conquistador 1 + Protector 1
--   616 Astrónomo   ← Espionaje (106) 8 + Almirante 10
--   617 Comerciante ← Constructor 3 + Científico 2 + Geólogo 7
--   618 Navegante   ← Espía 3 + Almirante 7 + Tecnócrata 6
--   619 Supervisor  ← Constructor 5 + Ingeniero 5 + Almirante 5
--   620 Cartógrafo  ← Espía 1 + Espionaje (106) 10
--   601 Geólogo y 602 Almirante: sin requisitos (raíz del árbol)
-- Ejecutar en la BD del universo (uni1_ por defecto). Tras ejecutar,
-- limpiar la caché de vars (el juego reconstruye $requeriments solo).
-- ============================================================

DELETE FROM `%PREFIX%vars_requriements` WHERE `elementID` BETWEEN 601 AND 620;

INSERT INTO `%PREFIX%vars_requriements` (`elementID`, `requireID`, `requireLevel`) VALUES
(603, 601, 5),
(604, 602, 5),
(605, 601, 10),
(605, 603, 2),
(606, 601, 10),
(606, 603, 2),
(607, 605, 1),
(608, 606, 1),
(609, 601, 20),
(609, 603, 10),
(609, 605, 3),
(609, 606, 3),
(609, 607, 2),
(609, 608, 2),
(610, 602, 10),
(610, 604, 5),
(611, 602, 10),
(611, 604, 5),
(612, 610, 1),
(613, 611, 1),
(614, 602, 20),
(614, 604, 10),
(614, 610, 2),
(614, 611, 2),
(614, 612, 1),
(614, 613, 3),
(615, 614, 1),
(615, 609, 1),
(616, 106, 8),
(616, 602, 10),
(617, 605, 3),
(617, 606, 2),
(617, 601, 7),
(618, 610, 3),
(618, 602, 7),
(618, 604, 6),
(619, 605, 5),
(619, 603, 5),
(619, 602, 5),
(620, 610, 1),
(620, 106, 10);
