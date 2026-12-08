<?php

/**
 *  2Moons
 *   by Jan-Otto Kröpke 2009-2016
 *
 * For the full copyright and license information, please view the LICENSE
 *
 * @package 2Moons
 * @author Jan-Otto Kröpke <slaver7@gmail.com>
 * @copyright 2009 Lucky
 * @copyright 2016 Jan-Otto Kröpke <slaver7@gmail.com>
 * @licence MIT
 * @version 1.8.0
 * @link https://github.com/jkroepke/2Moons
 */


class ShowTraderPage extends AbstractGamePage
{
	public static $requireModule = MODULE_TRADER;

	/* ═══════════════════════════════════════════════════════════════
	 * v7.11 — EL ANTIGUO 'MERCADER' SE JUBILA (petición del propietario)
	 *
	 * En la vista de PC el Comerciante abre SIEMPRE el Comerciante de
	 * Recursos (game.php?page=resourceTrader), pero en el móvil podía
	 * abrirse por error la página vieja game.php?page=trader (el comercio
	 * clásico de 2Moons que cobra 750 de Materia Oscura por intercambio)
	 * a través de un enlace guardado, el historial del navegador o el
	 * botón 'Comercio' del Mercado de Flotas.
	 *
	 * Solución: TODAS las entradas a page=trader (show, trade y send)
	 * redirigen ahora al Comerciante de Recursos. Así el móvil y el PC
	 * abren exactamente la misma página, sea cual sea el punto de partida.
	 * ═══════════════════════════════════════════════════════════════ */

	function __construct()
	{
		parent::__construct();
	}

	public static $Charge = array(
		901	=> array(901 => 1, 902 => 2, 903 => 4),
		902	=> array(901 => 0.5, 902 => 1, 903 => 2),
		903	=> array(901 => 0.25, 902 => 0.5, 903 => 1),
	);

	public function show()
	{
		// v7.11 — el antiguo 'Mercader' redirige SIEMPRE al Comerciante de Recursos
		$this->redirectTo('game.php?page=resourceTrader');
	}

	function trade()
	{
		// v7.11 — el flujo antiguo de intercambio queda retirado
		$this->redirectTo('game.php?page=resourceTrader');
	}

	function send()
	{
		// v7.11 — el flujo antiguo de intercambio queda retirado
		$this->redirectTo('game.php?page=resourceTrader');
	}
}
