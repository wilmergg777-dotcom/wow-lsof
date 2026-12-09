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
 
if ($USER['authlevel'] != AUTH_ADM || $_GET['sid'] != session_id())
{
	throw new Exception("Permission error!");
}

function ShowUniversePage() {
	global $LNG, $USER;
	$template	= new template();
	
	$action		= HTTP::_GP('action', '');
	$universe	= HTTP::_GP('uniID', 0);
	
	switch($action)
	{
		case 'open':
			$config = Config::get($universe);
			$config->game_disable = 1;
			$config->save();
		break;
		case 'closed':
			$config = Config::get($universe);
			$config->game_disable = 0;
			$config->save();
		break;
		case 'delete':
			if(!empty($universe) && $universe != ROOT_UNI && $universe != Universe::current())
			{
				// ═══ ASTROIO v7.31 — BORRADO REAL DEL UNIVERSO ═══
				// Antes solo borraba FILAS de tablas del universo actual y
				// las tablas uni{N}_* quedaban en la base de datos con todos
				// sus datos. Ahora: DROP de TODAS las tablas uni{N}_* y
				// borrado de su fila en uni1_config (la lista del login).
				try {
					$pdo = new PDO(
						"mysql:host=".$GLOBALS['database']['host'].";dbname=".$GLOBALS['database']['databasename'].";charset=utf8mb4",
						$GLOBALS['database']['user'],
						$GLOBALS['database']['password'],
						array(PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION)
					);
					require_once ROOT_PATH . 'includes/classes/AstroioUniverseHelper.class.php';
					$resDel = AstroioUniverseHelper::eliminarUniverso($pdo, $universe);

					if(Universe::getEmulated() == $universe)
					{
						Universe::setEmulated(Universe::current());
					}

					if(count(Universe::availableUniverses()) == 2)
					{
						// Hack The Session
						setcookie(session_name(), session_id(), SESSION_LIFETIME, HTTP_BASE, NULL, HTTPS, true);
						HTTP::redirectTo("../admin.php?reload=r");
					}
				} catch (Exception $e) {
					$template = new template();
					$template->message("Error al eliminar el universo ".$universe.": ".htmlspecialchars($e->getMessage()));
					exit;
				}
			}
		break;
		case 'create':
			$universeCount = count(Universe::availableUniverses());
			// Check Multiuniverse Support
			$ch	= curl_init();
			if($universeCount == 1)
			{
				curl_setopt($ch, CURLOPT_URL, PROTOCOL.HTTP_HOST.HTTP_BASE."uni".ROOT_UNI."/");
			}
			else
			{
				curl_setopt($ch, CURLOPT_URL, PROTOCOL.HTTP_HOST.HTTP_BASE);
			}
			curl_setopt($ch, CURLOPT_HTTPGET, true);
			curl_setopt($ch, CURLOPT_AUTOREFERER, true);
			curl_setopt($ch, CURLOPT_FOLLOWLOCATION, false);
			curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
			curl_setopt($ch, CURLOPT_USERAGENT, "Mozilla/5.0 (compatible; 2Moons/".Config::get()->VERSION."; +http://2moons.cc)");
			curl_setopt($ch, CURLOPT_HTTPHEADER, array(
				"Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
				"Accept-Charset: ISO-8859-1,utf-8;q=0.7,*;q=0.3",
				"Accept-Language: de-DE,de;q=0.8,en-US;q=0.6,en;q=0.4",
			));
			curl_exec($ch);
			$httpCode	= curl_getinfo($ch, CURLINFO_HTTP_CODE);
			
			curl_close($ch);
			if($httpCode != 302)
			{
				$template = new template();
				$template->message(str_replace(
					array(
						'{NGINX-CODE}'
					), 
					array(
						#'rewrite '.HTTP_ROOT.'uni[0-9]+/?(.*)?$ '.HTTP_ROOT.'$2 break;'
						'rewrite /(.*)/?uni[0-9]+/?(.*) /$1/$2 break;'
					),
					$LNG->getTemplate('createUniverseInfo')
				)
				.'<a href="javascript:window.history.back();"><button>'.$LNG['uvs_back'].'</button></a>'
				.'<a href="javascript:window.location.reload();"><button>'.$LNG['uvs_reload'].'</button></a>');
				exit;
			}

			$config	= Config::get();
			
			$configSQL	= array();
			foreach(Config::getGlobalConfigKeys() as $basicConfigKey)
			{
				$configSQL[]	= '`'.$basicConfigKey.'` = "'.$config->$basicConfigKey.'"';
			}
			
			$configSQL[]	= '`uni_name` = "'.$LNG['fcm_universe'].' '.($universeCount + 1).'"';
			$configSQL[]	= '`close_reason` = ""';
			$configSQL[]	= '`OverviewNewsText` = "'.$GLOBALS['DATABASE']->escape($config->OverviewNewsText).'"';

			$GLOBALS['DATABASE']->query("INSERT INTO ".CONFIG." SET ".implode(', ', $configSQL).";");
			$newUniverse	= $GLOBALS['DATABASE']->GetInsertID();

			Config::reload();

			// ═══ ASTROIO v7.31 — CREACIÓN CON ESTRUCTURA COMPLETA ═══
			// Antes PlayerUtil::createPlayer escribía el jugador admin en las
			// tablas del universo ACTUAL (prefijo uni1_...) y el universo nuevo
			// quedaba SIN las 228 tablas (como pasó con uni3/4/5).
			// Ahora el universo nuevo se construye desde uni1: estructura
			// completa + catálogos estáticos + dinámicas vacías.
			try {
				$pdo = new PDO(
					"mysql:host=".$GLOBALS['database']['host'].";dbname=".$GLOBALS['database']['databasename'].";charset=utf8mb4",
					$GLOBALS['database']['user'],
					$GLOBALS['database']['password'],
					array(PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION)
				);
				require_once ROOT_PATH . 'includes/classes/AstroioUniverseHelper.class.php';
				$resNew = AstroioUniverseHelper::crearEstructuraDesdeUni1($pdo, $newUniverse);
				// el universo se crea desactivado hasta que el admin lo revise
				$GLOBALS['DATABASE']->query("UPDATE ".CONFIG." SET game_disable = 1 WHERE uni = ".(int)$newUniverse.";");
			} catch (Exception $e) {
				$template = new template();
				$template->message("El universo ".(int)$newUniverse." se registró pero NO se pudo crear su estructura: ".htmlspecialchars($e->getMessage()));
				exit;
			}

			if($universeCount === 1)
			{
				// Hack The Session
				setcookie(session_name(), session_id(), SESSION_LIFETIME, HTTP_ROOT.'uni'.$USER['universe'].'/', NULL, HTTPS, true);
				HTTP::redirectTo("uni".$USER['universe']."/admin.php?reload=r");
			}
		break;
	}
	
	$uniList	= array();
	
	$uniResult	= $GLOBALS['DATABASE']->query("SELECT uni, users_amount, game_disable, energySpeed, halt_speed, resource_multiplier, fleet_speed, game_speed, uni_name, COUNT(DISTINCT inac.id) as inactive, COUNT(planet.id) as planet
	FROM ".CONFIG." conf
	LEFT JOIN ".USERS." as inac ON uni = inac.universe AND inac.onlinetime < ".(TIMESTAMP - INACTIVE)."
	LEFT JOIN ".PLANETS." as planet ON uni = planet.universe
	GROUP BY conf.uni, inac.universe, planet.universe
	ORDER BY uni ASC;");
	
	while($uniRow = $GLOBALS['DATABASE']->fetch_array($uniResult)) {
		$uniList[$uniRow['uni']]	= $uniRow;
	}
	
	$template->assign_vars(array(
		'uniList'	=> $uniList,
		'SID'		=> session_id(),
	));
	
	$template->show('UniversePage.tpl');
}