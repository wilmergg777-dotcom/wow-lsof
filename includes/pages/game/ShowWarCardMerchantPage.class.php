<?php
/**
 * ShowWarCardMerchantPage - Comerciante de Cartas del sistema WAR
 * AstroIO v1.0 — WAR 3D
 *
 * Pagina propia del sistema WAR (game.php?page=warmerchant).
 * Intercambio: 5 copias del mismo rango + Monedas de Guerra
 * -> 1 copia del rango superior del mismo tipo. Limite diario configurable
 * (constante de WarCardsHelper) y tasas por constantes del helper.
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';
require_once 'includes/classes/WarCardsHelper.class.php';
require_once 'includes/classes/WarShopHelper.class.php';

class ShowWarCardMerchantPage extends AbstractGamePage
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

        // Solo se listan las cartas con copias suficientes para el canje
        $candidatas = array();
        foreach ($cards as $c) {
            if ((int)$c['copias'] >= WarCardsHelper::MERCHANT_COPIAS && (int)$c['rango'] < 5) {
                $candidatas[] = $c;
            }
        }

        $saldo = WarShopHelper::getSaldo($userId);

        // Limite diario restante (cuenta los canjes de hoy en war_log)
        $hechosHoy = 0;
        $p    = DB_PREFIX;
        $hoy0 = (int)TIMESTAMP - ((int)TIMESTAMP % 86400);
        $row  = Database::get()->selectSingle(
            "SELECT COUNT(*) AS c FROM `" . $p . "war_log`
             WHERE `user_id` = " . $userId . " AND `accion` = 'card_merchant' AND `fecha` >= " . $hoy0
        );
        if (!empty($row)) $hechosHoy = (int)$row['c'];
        $restantes = max(0, WarCardsHelper::MERCHANT_DAILY_MAX - $hechosHoy);

        $ok  = HTTP::_GP('ok', '');
        $err = HTTP::_GP('err', '');

        $this->assign(array(
            'merchant_cards'     => $candidatas,
            'merchant_copias'    => WarCardsHelper::MERCHANT_COPIAS,
            'merchant_fee'       => WarCardsHelper::MERCHANT_FEE,
            'merchant_daily'     => WarCardsHelper::MERCHANT_DAILY_MAX,
            'merchant_restantes' => $restantes,
            'merchant_saldo'     => $saldo,
            'merchant_ok'        => $ok,
            'merchant_err'       => $err,
        ));

        $this->display('page.warmerchant.default.tpl');
    }

    /** POST: canjear 5 copias del mismo rango por 1 del rango superior. */
    public function canjear()
    {
        global $USER;
        $res = WarCardsHelper::canjearMerchant((int)$USER['id'], (int)HTTP::_GP('carta_id', 0));
        if (!empty($res['ok'])) {
            HTTP::redirectTo('game.php?page=warmerchant&ok=' . rawurlencode($res['msg']));
        }
        HTTP::redirectTo('game.php?page=warmerchant&err=' . rawurlencode($res['msg']));
    }
}
