-- ============================================================
-- ELEGIR EL SISTEMA ANTI-BOT POR SQL (cambio manual)
-- ============================================================
-- Con este archivo eliges cómo proteger el registro, el login y la
-- recuperación de contraseña, SIN entrar al panel de administración:
--
--   🔢 Captcha de imagen  = la imagen con letras y números (propio, sin Internet)
--   ☁️ Cloudflare Turnstile = el widget de Cloudflare (necesita claves)
--
-- CÓMO USARLO:
--   1. Abre la base de datos de la tienda (db/klikcuba.sqlite) con tu
--      programa de SQLite y ejecuta SOLO UNO de los bloques OPCIÓN A/B/C/D.
--   2. Si la tienda estaba abierta, no hace falta reiniciar nada: los
--      cambios valen en el siguiente envío de formulario.
--
-- NOTA: si el modo incluye Turnstile de verdad (A o C), pon también tus
-- claves en el bloque "CLAVES" de abajo.
-- ============================================================

-- Preparación: crea los ajustes si no existen (con valores por defecto).
INSERT OR IGNORE INTO settings (k, value) VALUES
  ('captcha_image_enabled', '1'),
  ('turnstile_enabled',     '0'),
  ('turnstile_test_mode',   '0'),
  ('turnstile_site_key',    ''),
  ('turnstile_secret_key',  '');


-- ============================================================
-- OPCIÓN A — AMBOS: captcha de imagen + Cloudflare Turnstile
-- (doble capa; requiere claves de Cloudflare abajo)
-- ============================================================
-- UPDATE settings SET value = '1' WHERE k = 'captcha_image_enabled';
-- UPDATE settings SET value = '1' WHERE k = 'turnstile_enabled';

-- ============================================================
-- OPCIÓN B — SOLO CAPTCHA DE IMAGEN (letras y números)
-- (RECOMENDADO: funciona sin Internet y sin servicios externos)
-- ============================================================
UPDATE settings SET value = '1' WHERE k = 'captcha_image_enabled';
UPDATE settings SET value = '0' WHERE k = 'turnstile_enabled';

-- ============================================================
-- OPCIÓN C — SOLO CLOUDFLARE TURNSTILE
-- (requiere claves de Cloudflare abajo; sin token NO se pasa)
-- ============================================================
-- UPDATE settings SET value = '0' WHERE k = 'captcha_image_enabled';
-- UPDATE settings SET value = '1' WHERE k = 'turnstile_enabled';

-- ============================================================
-- OPCIÓN D — NINGUNO (sin protección anti-bot, NO recomendado)
-- ============================================================
-- UPDATE settings SET value = '0' WHERE k = 'captcha_image_enabled';
-- UPDATE settings SET value = '0' WHERE k = 'turnstile_enabled';

-- ============================================================
-- CLAVES de Cloudflare (solo para las opciones A o C).
-- Descomenta y pega TUS claves reales (las sacas gratis de
-- https://dash.cloudflare.com → Turnstile → Add site).
-- ============================================================
-- UPDATE settings SET value = '0xPEGA_AQUI_TU_SITE_KEY'   WHERE k = 'turnstile_site_key';
-- UPDATE settings SET value = '0xPEGA_AQUI_TU_SECRET_KEY' WHERE k = 'turnstile_secret_key';

-- Modo prueba de Turnstile ('1' = usa las claves de demostración de
-- Cloudflare, sirve para ver el widget pero NO protege de verdad):
-- UPDATE settings SET value = '0' WHERE k = 'turnstile_test_mode';

-- ============================================================
-- COMPROBAR el estado después del cambio:
-- ============================================================
SELECT k, value FROM settings
 WHERE k IN ('captcha_image_enabled', 'turnstile_enabled',
             'turnstile_test_mode', 'turnstile_site_key', 'turnstile_secret_key');

-- ============================================================
-- VARIANTE MySQL (solo si tu tienda usa MySQL en vez de SQLite):
-- sustituye cada UPDATE por:
--   INSERT INTO settings (k, value) VALUES ('CAPA', 'VALOR')
--   ON DUPLICATE KEY UPDATE value = VALUES(value);
-- y el INSERT OR IGNORE inicial por:
--   INSERT IGNORE INTO settings (k, value) VALUES
--     ('captcha_image_enabled','1'), ('turnstile_enabled','0'),
--     ('turnstile_test_mode','0'), ('turnstile_site_key',''),
--     ('turnstile_secret_key','');
-- ============================================================
