<?php
/**
 * ShowWarCardsPage - Coleccion de Cartas de Heroe del sistema WAR
 * AstroIO v1.0 — WAR 3D
 *
 * Pagina propia del sistema WAR (game.php?page=warcards).
 * 4 tipos (ataque, defensa, blindaje, doble ataque) x 5 rangos.
 * Equipado: maximo 1 carta por tipo (hasta 4) con tope de bonos (D7).
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';
require_once 'includes/classes/WarCardsHelper.class.php';

class ShowWarCardsPage extends AbstractGamePage
{
    public $requireModule = MODULE_WAR;

    public function __construct()
    {
        parent::__construct();
    }

    public function show()
    {
        global $USER;

        $userId = (int)$USER['id'];

        $cards = WarCardsHelper::getUserCards($userId);
        $bonos = WarCardsHelper::getBonosEquipados($userId);
        $tope  = 15;
        $s     = WarHelper::getSeason();
        if (!empty($s['tope_bonos'])) $tope = max(0, min(100, (int)$s['tope_bonos']));

        $ok  = HTTP::_GP('ok', '');
        $err = HTTP::_GP('err', '');

        $this->assign(array(
            'warcards_cards'  => $cards,
            'warcards_bonos'  => $bonos,
            'warcards_tope'   => $tope,
            'warcards_tipos'  => array('ataque', 'defensa', 'blindaje', 'doble'),
            'warcards_ok'     => $ok,
            'warcards_err'    => $err,
        ));

        $this->display('page.warcards.default.tpl');
    }

    /** POST: desbloquear carta por copias. */
    public function desbloquear()
    {
        global $USER;
        $res = WarCardsHelper::desbloquear((int)$USER['id'], (int)HTTP::_GP('carta_id', 0));
        $this->_redirigir($res);
    }

    /** POST: subir de nivel gastando copias. */
    public function subir()
    {
        global $USER;
        $res = WarCardsHelper::subirNivel((int)$USER['id'], (int)HTTP::_GP('carta_id', 0));
        $this->_redirigir($res);
    }

    /** POST: equipar (max 1 por tipo). */
    public function equipar()
    {
        global $USER;
        $res = WarCardsHelper::equipar((int)$USER['id'], (int)HTTP::_GP('carta_id', 0));
        $this->_redirigir($res);
    }

    /** POST: desequipar. */
    public function desequipar()
    {
        global $USER;
        $res = WarCardsHelper::desequipar((int)$USER['id'], (int)HTTP::_GP('carta_id', 0));
        $this->_redirigir($res);
    }

    private function _redirigir($res)
    {
        if (!empty($res['ok'])) {
            HTTP::redirectTo('game.php?page=warcards&ok=' . rawurlencode($res['msg']));
        }
        HTTP::redirectTo('game.php?page=warcards&err=' . rawurlencode($res['msg']));
    }
}
