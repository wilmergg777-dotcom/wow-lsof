-- ══════════════════════════════════════════════════════════════════
-- AstroIO v7.34 — TAREA NUEVA: "Unirse a la Comunidad Oficial de WhatsApp"
-- Recompensa: 250 MO (darkmatter) | Enlace: https://chat.whatsapp.com/D50zNdaNu0n2JxqxtBmKiK
-- Se aplica a TODOS los universos (uni1..uni5). IDEMPOTENTE:
-- se puede ejecutar varias veces sin duplicar la tarea.
-- Ejecutar en phpMyAdmin sobre la base de datos del juego.
-- ══════════════════════════════════════════════════════════════════
SET NAMES utf8mb4;

-- 1) UNIVERSO 1 (principal): inserta o actualiza la tarea
INSERT INTO `uni1_tasks_catalog`
    (`code`, `title`, `description`, `type`, `action`, `target_amount`, `reward_type`, `reward_amount`, `external_url`, `icon`, `sort_order`, `is_active`, `created_at`)
VALUES
    ('whatsapp_join', 'Unirse a la Comunidad Oficial de WhatsApp',
     'Únete a nuestra comunidad oficial de WhatsApp para soporte directo, eventos y estar al día con la comunidad.',
     'once', 'whatsapp_join', 1, 'darkmatter', 250, 'https://chat.whatsapp.com/D50zNdaNu0n2JxqxtBmKiK', 'whatsapp', 4, 1, UNIX_TIMESTAMP())
ON DUPLICATE KEY UPDATE
    `title`         = VALUES(`title`),
    `description`   = VALUES(`description`),
    `type`          = VALUES(`type`),
    `action`        = VALUES(`action`),
    `target_amount` = VALUES(`target_amount`),
    `reward_type`   = VALUES(`reward_type`),
    `reward_amount` = VALUES(`reward_amount`),
    `external_url`  = VALUES(`external_url`),
    `icon`          = VALUES(`icon`),
    `sort_order`    = VALUES(`sort_order`),
    `is_active`     = VALUES(`is_active`);

-- 2) UNIVERSOS 2..5: copiar la tarea desde uni1 (crea la tabla si falta)
CREATE TABLE IF NOT EXISTS `uni2_tasks_catalog` LIKE `uni1_tasks_catalog`;
INSERT INTO `uni2_tasks_catalog` SELECT * FROM `uni1_tasks_catalog` WHERE `code` = 'whatsapp_join'
ON DUPLICATE KEY UPDATE `title` = VALUES(`title`), `reward_amount` = VALUES(`reward_amount`), `external_url` = VALUES(`external_url`), `is_active` = VALUES(`is_active`);

CREATE TABLE IF NOT EXISTS `uni3_tasks_catalog` LIKE `uni1_tasks_catalog`;
INSERT INTO `uni3_tasks_catalog` SELECT * FROM `uni1_tasks_catalog` WHERE `code` = 'whatsapp_join'
ON DUPLICATE KEY UPDATE `title` = VALUES(`title`), `reward_amount` = VALUES(`reward_amount`), `external_url` = VALUES(`external_url`), `is_active` = VALUES(`is_active`);

CREATE TABLE IF NOT EXISTS `uni4_tasks_catalog` LIKE `uni1_tasks_catalog`;
INSERT INTO `uni4_tasks_catalog` SELECT * FROM `uni1_tasks_catalog` WHERE `code` = 'whatsapp_join'
ON DUPLICATE KEY UPDATE `title` = VALUES(`title`), `reward_amount` = VALUES(`reward_amount`), `external_url` = VALUES(`external_url`), `is_active` = VALUES(`is_active`);

CREATE TABLE IF NOT EXISTS `uni5_tasks_catalog` LIKE `uni1_tasks_catalog`;
INSERT INTO `uni5_tasks_catalog` SELECT * FROM `uni1_tasks_catalog` WHERE `code` = 'whatsapp_join'
ON DUPLICATE KEY UPDATE `title` = VALUES(`title`), `reward_amount` = VALUES(`reward_amount`), `external_url` = VALUES(`external_url`), `is_active` = VALUES(`is_active`);

-- 3) Verificación rápida: debe devolver una fila por universo
-- SELECT 'uni1', code, reward_amount, external_url FROM uni1_tasks_catalog WHERE code = 'whatsapp_join';
