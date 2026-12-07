<?php
/**
 * ShowWarShopPage - Tienda de Guerra del sistema WAR (pagina propia)
 * AstroIO v1.0 — WAR 3D
 *
 * La Tienda de Guerra vive DENTRO del sistema de guerras WAR y paga con
 * Monedas de Guerra (war_points.monedas, mismo reparto que los Puntos War).
 * game.php?page=warshop
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';
require_once 'includes/classes/WarShopHelper.class.php';

class ShowWarShopPage extends AbstractGamePage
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
        $allyId = isset($USER['ally_id']) ? (int)$USER['ally_id'] : 0;

        // Catalogo agrupado por tipo (el orden lo fija la columna orden)
        $items = WarShopHelper::getItems(true);
        if (!$items) $items = array();

        // Icono FontAwesome por tipo de producto
        $iconos = array(
            'escudo'        => 'fa-shield-alt',
            'potenciador'   => 'fa-fist-raised',
            'cofre_alianza' => 'fa-chess-rook',
            'lote_naves'    => 'fa-rocket',
            'contenedor'    => 'fa-box-open',
            'cofre'         => 'fa-archive',
        );
        foreach ($items as &$it) {
            $it['icono_fa'] = isset($iconos[$it['tipo']]) ? $iconos[$it['tipo']] : 'fa-cube';
        }
        unset($it);

        // Saldo y estado
        $saldo = WarShopHelper::getSaldo($userId);
        $boxes = WarShopHelper::getUserBoxes($userId);
        $temporadaActiva = WarHelper::seasonActive();
        $escudoLeft = ($allyId > 0) ? WarShopHelper::getEscudoLeft($allyId) : 0;

        // Tiempo restante del escudo en formato legible
        $escudoFmt = '';
        if ($escudoLeft > 0) {
            $h = (int)floor($escudoLeft / 3600);
            $m = (int)floor(($escudoLeft % 3600) / 60);
            $escudoFmt = ($h > 0 ? $h . 'h ' : '') . $m . 'min';
        }

        // Feedback
        $ok  = HTTP::_GP('ok', '');
        $err = HTTP::_GP('err', '');

        $this->assign(array(
            'warshop_items'   => $items,
            'warshop_saldo'   => $saldo,
            'warshop_boxes'   => $boxes,
            'warshop_ally_id' => $allyId,
            'warshop_escudo_left' => $escudoLeft,
            'warshop_escudo_fmt'  => $escudoFmt,
            'warshop_temporada'   => $temporadaActiva,
            'warshop_ok'      => $ok,
            'warshop_err'     => $err,
        ));

        $this->display('page.warshop.default.tpl');
    }

    /** POST: comprar un articulo con Monedas de Guerra. */
    public function buy()
    {
        global $USER;

        $userId = (int)$USER['id'];
        $itemId = (int)HTTP::_GP('item_id', 0);

        $res = WarShopHelper::buy($userId, $itemId);
        if (!empty($res['ok'])) {
            HTTP::redirectTo('game.php?page=warshop&ok=' . rawurlencode($res['msg']));
        }
        HTTP::redirectTo('game.php?page=warshop&err=' . rawurlencode($res['msg']));
    }
}
