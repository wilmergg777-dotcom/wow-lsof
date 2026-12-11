<?php
/**
 *  AstroIO v7.51 — ShowTutorialPage
 *  Archivo: includes/pages/game/ShowTutorialPage.class.php
 *
 *  MINI TUTORIAL para cuentas nuevas (page=tutorial).
 *
 *  Flujo completo del onboarding de una cuenta nueva:
 *    1. Registro -> cuenta con race_id=0 y faction_id=0.
 *    2. game.php lleva al jugador a page=racefaction (gate v4.0).
 *    3. Al confirmar raza+faccion, ShowRacefactionPage lo manda a
 *       page=tutorial (ESTA pagina) en vez de al overview.
 *    4. El tutorial muestra lo basico del juego en 8 pasos y se puede
 *       OMITIR en cualquier momento (boton Omitir).
 *    5. Al completarlo (o omitirlo) se guarda en {p}tutorial_state y
 *       el jugador pasa a la vista principal. NUNCA vuelve a salir
 *       (para cuentas ya existentes no sale nunca: se marcan vistas
 *       automaticamente por register_time).
 *
 *  El gate en game.php (v7.51) redirige a esta pagina mientras
 *  OnboardingTutorialHelper::estaVisto() sea FALSE, con page=tutorial
 *  y page=logout excluidos (misma tecnica del gate racefaction).
 */

require_once ROOT_PATH.'includes/classes/OnboardingTutorialHelper.class.php';

class ShowTutorialPage extends AbstractGamePage
{
    /* El tutorial funciona aunque algun modulo este apagado: es la
     * puerta de entrada de la cuenta nueva. */
    public static $requireModule = 0;

    function __construct()
    {
        parent::__construct();
    }

    /* ============================================================
     * show() — la guia
     * ============================================================ */

    function show()
    {
        global $USER;

        /* Ya lo vio (completo u omitio): al overview como si nada. */
        if (OnboardingTutorialHelper::estaVisto((int)$USER['id'])) {
            HTTP::redirectTo('game.php?page=overview');
        }

        $db     = Database::get();
        $p      = DB_PREFIX;
        $config = Config::get();

        /* Raza y Faccion ELEGIDAS por el jugador al crear la cuenta
         * (las mismas fuentes de page.racefaction.default.tpl). */
        $myRace    = null;
        $myFaction = null;

        if ((int)$USER['race_id'] > 0) {
            $myRace = $db->selectSingle(
                "SELECT * FROM `".$p."races` WHERE race_id = :rid;",
                array(':rid' => (int)$USER['race_id'])
            );
        }
        if ((int)$USER['faction_id'] > 0) {
            $myFaction = $db->selectSingle(
                "SELECT * FROM `".$p."factions` WHERE faction_id = :fid;",
                array(':fid' => (int)$USER['faction_id'])
            );
        }

        /* Si por algun motivo la cuenta llego aqui SIN raza o SIN faccion
         * (p.ej. modulos RACES/FACTIONS apagados durante el registro), el
         * paso 2 muestra un texto generico y no la tarjeta: no rompe. */

        $this->assign(array(
            'tutUsername' => $USER['username'],
            'tutRace'     => $myRace,
            'tutFaction'  => $myFaction,
            'tutGameName' => $config->game_name,
            'tutUniName'  => $config->uni_name,
        ));

        $this->display('page.tutorial.default.tpl');
    }

    /* ============================================================
     * done() — completar u omitir (form POST del propio tutorial)
     * ============================================================ */

    function done()
    {
        global $USER;

        OnboardingTutorialHelper::marcarVisto((int)$USER['id']);

        /* De vuelta a la vista principal, como cualquier onboarding. */
        HTTP::redirectTo('game.php?page=overview');
    }
}
