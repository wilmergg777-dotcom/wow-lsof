-- ================================================================
--  ASTROIO v7.60 - SATELITE FOTONICO (249) POR SQL MANUAL
--  Mejora del Satelite Solar (212): produce el TRIPLE de energia.
--
--  Disenado sobre la BD real del servidor (respaldo 14/12/2026):
--  - costes 3x de la 212 (0 M / 6.000 C / 1.500 D)
--  - formula de energia 911 con factor 0.3 (la base usa 0.1)
--  - mismo comportamiento: inmovil, sin bodega, sin ataque
--  - 30 barridos ENTRANTES espejo: quien barre a la 212 barre
--    a la 249 con el MISMO multiplicador (regla de balance v7.56)
--  - requisitos: Hangar 6 + Tecnologia de energia 10
--
--  COMO USAR: pestana SQL de phpMyAdmin -> pega TODO -> Continuar.
--  Funciona desde cualquier base seleccionada (todo lleva xnova_db).
--  SOLO INSERTA lo que NO existe: se puede importar DOS VECES sin
--  duplicar nada. NO toca flotas, planetas, usuarios ni datos
--  existentes. NO cambia dbVersion. Es independiente del SQL de
--  v7.59: da igual el orden en que se importen.
-- ================================================================

-- ---- uni1: Satelite Fotonico (249) ----
-- 249 photonic_satellite (MEJORA del Satelite Solar (212): 3x energia)
INSERT INTO `xnova_db`.`uni1_vars` (elementID, name, class, onPlanetType, onePerPlanet, factor, maxLevel, cost901, cost902, cost903, cost911, cost921, consumption1, consumption2, speedTech, speed1, speed2, speed2Tech, speed2onLevel, speed3Tech, speed3onLevel, capacity, attack, defend, timeBonus, bonusAttack, bonusDefensive, bonusShield, bonusBuildTime, bonusResearchTime, bonusShipTime, bonusDefensiveTime, bonusResource, bonusEnergy, bonusResourceStorage, bonusShipStorage, bonusFlyTime, bonusFleetSlots, bonusPlanets, bonusSpyPower, bonusExpedition, bonusGateCoolTime, bonusMoreFound, bonusAttackUnit, bonusDefensiveUnit, bonusShieldUnit, bonusBuildTimeUnit, bonusResearchTimeUnit, bonusShipTimeUnit, bonusDefensiveTimeUnit, bonusResourceUnit, bonusEnergyUnit, bonusResourceStorageUnit, bonusShipStorageUnit, bonusFlyTimeUnit, bonusFleetSlotsUnit, bonusPlanetsUnit, bonusSpyPowerUnit, bonusExpeditionUnit, bonusGateCoolTimeUnit, bonusMoreFoundUnit, speedFleetFactor, production901, production902, production903, production911, production921, storage901, storage902, storage903) SELECT 249, 'photonic_satellite', 200, '1,3', 0, 1.00, NULL, 0, 6000, 1500, 0, 0, 0, 0, 0, 0, 0, NULL, NULL, NULL, NULL, 0, 0, 0, NULL, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, NULL, NULL, NULL, '((($BuildTemp + 160) / 6) * (0.3 * $BuildLevelFactor) * $BuildLevel)', NULL, NULL, NULL, NULL FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars` x WHERE x.elementID = 249);

-- uni1: barridos ENTRANTES espejo (quien barre a la 212 barre a la 249)
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 202, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 202);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 203, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 203);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 204, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 204);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 205, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 205);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 206, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 206);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 207, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 207);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 208, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 208);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 209, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 209);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 211, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 211);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 213, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 213);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 214, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 214);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 215, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 215);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 216, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 216);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 217, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 217);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 218, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 218);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 219, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 219);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 220, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 220);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 221, 2500 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 221);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 222, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 222);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 223, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 223);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 224, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 224);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 225, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 225);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 226, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 226);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 244, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 244);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 245, 10 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 245);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 246, 10 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 246);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 247, 2500 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 247);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 248, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 248);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 426, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 426);
INSERT INTO `xnova_db`.`uni1_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 427, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 427);

-- uni1: requisitos (la base 212 solo pedia Hangar 1)
INSERT INTO `xnova_db`.`uni1_vars_requriements` (elementID, requireID, requireLevel) SELECT 249, 21, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_requriements` x WHERE x.elementID = 249 AND x.requireID = 21);
INSERT INTO `xnova_db`.`uni1_vars_requriements` (elementID, requireID, requireLevel) SELECT 249, 113, 10 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni1_vars_requriements` x WHERE x.elementID = 249 AND x.requireID = 113);

-- ---- uni2: Satelite Fotonico (249) ----
-- 249 photonic_satellite (MEJORA del Satelite Solar (212): 3x energia)
INSERT INTO `xnova_db`.`uni2_vars` (elementID, name, class, onPlanetType, onePerPlanet, factor, maxLevel, cost901, cost902, cost903, cost911, cost921, consumption1, consumption2, speedTech, speed1, speed2, speed2Tech, speed2onLevel, speed3Tech, speed3onLevel, capacity, attack, defend, timeBonus, bonusAttack, bonusDefensive, bonusShield, bonusBuildTime, bonusResearchTime, bonusShipTime, bonusDefensiveTime, bonusResource, bonusEnergy, bonusResourceStorage, bonusShipStorage, bonusFlyTime, bonusFleetSlots, bonusPlanets, bonusSpyPower, bonusExpedition, bonusGateCoolTime, bonusMoreFound, bonusAttackUnit, bonusDefensiveUnit, bonusShieldUnit, bonusBuildTimeUnit, bonusResearchTimeUnit, bonusShipTimeUnit, bonusDefensiveTimeUnit, bonusResourceUnit, bonusEnergyUnit, bonusResourceStorageUnit, bonusShipStorageUnit, bonusFlyTimeUnit, bonusFleetSlotsUnit, bonusPlanetsUnit, bonusSpyPowerUnit, bonusExpeditionUnit, bonusGateCoolTimeUnit, bonusMoreFoundUnit, speedFleetFactor, production901, production902, production903, production911, production921, storage901, storage902, storage903) SELECT 249, 'photonic_satellite', 200, '1,3', 0, 1.00, NULL, 0, 6000, 1500, 0, 0, 0, 0, 0, 0, 0, NULL, NULL, NULL, NULL, 0, 0, 0, NULL, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, NULL, NULL, NULL, '((($BuildTemp + 160) / 6) * (0.3 * $BuildLevelFactor) * $BuildLevel)', NULL, NULL, NULL, NULL FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars` x WHERE x.elementID = 249);

-- uni2: barridos ENTRANTES espejo (quien barre a la 212 barre a la 249)
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 202, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 202);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 203, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 203);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 204, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 204);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 205, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 205);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 206, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 206);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 207, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 207);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 208, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 208);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 209, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 209);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 211, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 211);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 213, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 213);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 214, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 214);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 215, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 215);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 216, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 216);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 217, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 217);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 218, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 218);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 219, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 219);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 220, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 220);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 221, 2500 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 221);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 222, 1250 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 222);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 223, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 223);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 224, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 224);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 225, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 225);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 226, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 226);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 244, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 244);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 245, 10 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 245);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 246, 10 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 246);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 247, 2500 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 247);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 248, 5 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 248);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 426, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 426);
INSERT INTO `xnova_db`.`uni2_vars_rapidfire` (elementID, rapidfireID, shoots) SELECT 249, 427, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_rapidfire` x WHERE x.elementID = 249 AND x.rapidfireID = 427);

-- uni2: requisitos (la base 212 solo pedia Hangar 1)
INSERT INTO `xnova_db`.`uni2_vars_requriements` (elementID, requireID, requireLevel) SELECT 249, 21, 6 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_requriements` x WHERE x.elementID = 249 AND x.requireID = 21);
INSERT INTO `xnova_db`.`uni2_vars_requriements` (elementID, requireID, requireLevel) SELECT 249, 113, 10 FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM `xnova_db`.`uni2_vars_requriements` x WHERE x.elementID = 249 AND x.requireID = 113);

-- ================================================================
--  COMPROBACION FINAL (deben salir 2 filas y 30+2+2 por universo)
-- ================================================================
SELECT elementID, name, cost901, cost902, cost903, production911
FROM `xnova_db`.`uni1_vars` WHERE elementID = 249;
SELECT elementID, name, cost901, cost902, cost903, production911
FROM `xnova_db`.`uni2_vars` WHERE elementID = 249;
SELECT (SELECT COUNT(*) FROM `xnova_db`.`uni1_vars_rapidfire` WHERE elementID = 249) AS barridos_propios_uni1,
       (SELECT COUNT(*) FROM `xnova_db`.`uni1_vars_rapidfire` WHERE rapidfireID = 249) AS barridos_entrantes_uni1,
       (SELECT COUNT(*) FROM `xnova_db`.`uni1_vars_requriements` WHERE elementID = 249) AS requisitos_uni1;
SELECT (SELECT COUNT(*) FROM `xnova_db`.`uni2_vars_rapidfire` WHERE elementID = 249) AS barridos_propios_uni2,
       (SELECT COUNT(*) FROM `xnova_db`.`uni2_vars_rapidfire` WHERE rapidfireID = 249) AS barridos_entrantes_uni2,
       (SELECT COUNT(*) FROM `xnova_db`.`uni2_vars_requriements` WHERE elementID = 249) AS requisitos_uni2;
