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
 *
 * ✅ AstroIO — Página de Changelog del LOGIN (index.php?page=changelog)
 *    Antes el footer del login abría el archivo CHANGES.md crudo (texto plano).
 *    Ahora muestra el mismo changelog que la versión del juego (game.php?page=changelog),
 *    pero con el estilo propio del login (panel oscuro + fondo de la nave del login).
 *    NO modifica la página del juego.
 */

class ShowChangelogPage extends AbstractLoginPage
{
	public static $requireModule = 0;

	function __construct()
	{
		parent::__construct();
		$this->setWindow('light');
	}

	function show()
	{
		include ROOT_PATH.'includes/libs/Parsedown/Parsedown.php';

		$changelogHtml = '';
		$changesFile   = ROOT_PATH.'CHANGES.md';

		if (file_exists($changesFile)) {
			$raw = file_get_contents($changesFile);
			if ($raw !== false && trim($raw) !== '') {
				$raw           = str_replace(array("\r\n", "\r"), "\n", $raw);
				$parsedown     = new Parsedown();
				$changelogHtml = $parsedown->text($raw);
			}
		}

		if ($changelogHtml === '') {
			$changelogHtml = '<p>No se encontró el archivo CHANGES.md en el servidor.</p>';
		}

		$this->assign(array(
			'ChangelogList' => $changelogHtml,
		));

		$this->display('page.changelog.default.tpl');
	}
}
