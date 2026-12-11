<?php
/**
 *  AstroIO v7.51 — OnboardingTutorialHelper
 *  Archivo: includes/classes/OnboardingTutorialHelper.class.php
 *
 *  MINI TUTORIAL para cuentas NUEVAS (page=tutorial).
 *
 *  Cuando una cuenta se crea por primera vez y ya eligio Raza y Faccion
 *  (gate de racefaction en game.php), el juego la lleva al mini tutorial
 *  que explica lo basico: construir, recursos, hangar, investigaciones,
 *  mapa/flota, mensajes y los extras del proyecto (minijuegos, mercado,
 *  banco...). El tutorial se puede OMITIR en cualquier momento.
 *
 *  Reglas:
 *    - El estado se guarda en la tabla {p}tutorial_state (SE CREA SOLA,
 *      mismo patron de las tablas del Crash: CREATE TABLE IF NOT EXISTS).
 *      NO hay que ejecutar SQL a mano en el servidor.
 *    - Solo cuentas de jugador normal (AUTH_USR). Los admins/mods no lo ven.
 *    - SOLO sale a cuentas creadas DESPUES del despliegue de v7.51:
 *      las cuentas ya existentes (users.register_time < CORTE) se marcan
 *      como vistas automaticamente la primera vez que entran, para que
 *      el tutorial NUNCA aparezca a jugadores veteranos.
 *    - Se marca como visto al COMPLETAR el ultimo paso o al pulsar
 *      Omitir (form POST a game.php?page=tutorial&mode=done).
 *
 *  Uso:
 *    if (!OnboardingTutorialHelper::estaVisto($USER['id'])) ...
 *    OnboardingTutorialHelper::marcarVisto($USER['id']);
 */

class OnboardingTutorialHelper
{
    /* Cuentas con register_time ANTERIOR a esta fecha se consideran
     * veteranas y no ven el tutorial. 1797033600 = 12/12/2026 00:00 UTC,
     * fecha del despliegue de v7.51. */
    const CORTE_EXISTENTES = 1797033600;

    private static $tablaLista = false;
    private static $cache = array();

    /* ============================================================
     * TABLA (se crea sola)
     * ============================================================ */

    public static function ensureTabla()
    {
        if (self::$tablaLista) {
            return;
        }
        $p = DB_PREFIX;
        Database::get()->nativeQuery(
            "CREATE TABLE IF NOT EXISTS `".$p."tutorial_state` (
              `userid` INT UNSIGNED NOT NULL,
              `done` TINYINT UNSIGNED NOT NULL DEFAULT 0,
              `updated_at` INT UNSIGNED NOT NULL DEFAULT 0,
              PRIMARY KEY (`userid`)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8;"
        );
        self::$tablaLista = true;
    }

    /* ============================================================
     * ESTADO
     * ============================================================ */

    /**
     * TRUE si el usuario ya completo (u omitio) el tutorial.
     * Las cuentas veteranas (register_time < CORTE_EXISTENTES) se marcan
     * solas como vistas: el tutorial es solo para cuentas nuevas.
     */
    public static function estaVisto($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) {
            return true;
        }
        if (isset(self::$cache[$userId])) {
            return (bool)self::$cache[$userId];
        }

        $visto = false;

        try {
            self::ensureTabla();
            $row = Database::get()->selectSingle(
                "SELECT done FROM `".DB_PREFIX."tutorial_state` WHERE userid = :uid;",
                array(':uid' => $userId)
            );
            if (is_array($row) && isset($row['done'])) {
                $visto = ((int)$row['done'] === 1);
            }
        } catch (Exception $e) {
            /* La tabla no existe todavia (primera pasada tras el despliegue):
             * se crea y se considera no visto. */
            try {
                self::$tablaLista = false;
                self::ensureTabla();
            } catch (Exception $e2) {
                /* Si ni siquiera se puede crear la tabla, NO bloqueamos el
                 * juego: mejor no mostrar el tutorial que dejar atrapado
                 * al jugador. */
                return true;
            }
        }

        if (!$visto) {
            // ¿Cuenta veterana? (creada antes del despliegue de v7.51)
            $regTime = self::getRegisterTime($userId);
            if ($regTime > 0 && $regTime < self::CORTE_EXISTENTES) {
                self::marcarVisto($userId);
                $visto = true;
            }
        }

        self::$cache[$userId] = $visto;
        return $visto;
    }

    /**
     * Marca el tutorial como visto (al completarlo o al omitirlo).
     */
    public static function marcarVisto($userId)
    {
        $userId = (int)$userId;
        if ($userId <= 0) {
            return;
        }
        try {
            self::ensureTabla();
            Database::get()->nativeQuery(
                "INSERT INTO `".DB_PREFIX."tutorial_state` (userid, done, updated_at)
                 VALUES (:uid, 1, :ts)
                 ON DUPLICATE KEY UPDATE done = 1, updated_at = VALUES(updated_at);",
                array(':uid' => $userId, ':ts' => TIMESTAMP)
            );
            self::$cache[$userId] = true;
        } catch (Exception $e) {
            /* Sin tabla no hay nada que hacer; el gate no debe romper el juego. */
        }
    }

    /**
     * Fecha de registro de la cuenta (0 si no se conoce).
     */
    private static function getRegisterTime($userId)
    {
        try {
            $row = Database::get()->selectSingle(
                "SELECT register_time FROM `".DB_PREFIX."users` WHERE id = :uid;",
                array(':uid' => (int)$userId)
            );
            if (is_array($row) && isset($row['register_time'])) {
                return (int)$row['register_time'];
            }
        } catch (Exception $e) {
            /* columna vieja sin register_time: tratamos como veterana */
            return 0;
        }
        return 0;
    }
}
