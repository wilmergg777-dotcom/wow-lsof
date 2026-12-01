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
 * AstroIO v2.4.14 — FIX NAVES HUÉRFANAS (candados muertos en uni1_fleet_event)
 * -------------------------------------------------------------------
 * El problema:
 *   Si una ejecución del motor de flotas crasheaba a mitad de pasada
 *   (fatal error, timeout, kill del proceso), la liberación de los
 *   candados de uni1_fleet_event NUNCA se ejecutaba. Esos eventos
 *   quedaban con un candado de un proceso muerto y la condición
 *   `lock IS NULL` impedía reclamarlos NUNCA MÁS: las flotas se
 *   quedaban volando para siempre ("naves huérfanas") y solo se
 *   salvaban a mano con el botón "Desbloquear" del panel admin.
 *
 * La solución (3 capas):
 *   1. Liberación garantizada: run() corre dentro de try/catch y los
 *      candados de ESTA pasada se liberan SIEMPRE, fallen o no.
 *   2. Recuperación automática de candados muertos: un evento que sigue
 *      bloqueado cuando ya está vencido desde hace más de 600 segundos
 *      (nadie sano lo procesa en ese tiempo) se reclama de nuevo.
 *   3. Se respeta el candado ADM_LOCK que pone el administrador a mano:
 *      una flota bloqueada por el admin sigue bloqueada.
 */

$token	= getRandomString();
$db		= Database::get();

$fleetResult	= $db->update("UPDATE %%FLEETS_EVENT%% SET `lock` = :token
WHERE `time` <= :time
AND (`lock` IS NULL OR (`lock` <> 'ADM_LOCK' AND `time` <= :stale));", array(
	':time'		=> TIMESTAMP,
	':stale'	=> TIMESTAMP - 600,
	':token'	=> $token
));

if($db->rowCount() !== 0) {
	// ✅ FIX v2.4.14: el require está DENTRO del try. Si el archivo del
	// motor de flotas tuviera un error de parseo, antes la página entera
	// moría y los candados quedaban puestos para siempre (naves huérfanas).
	try {
		require 'includes/classes/class.FlyingFleetHandler.php';

		$fleetObj	= new FlyingFleetHandler();
		$fleetObj->setToken($token);
		$fleetObj->run();
	} catch (Throwable $e) {
		@file_put_contents(
			ROOT_PATH . 'cache/astroio_error.log',
			'[' . date('Y-m-d H:i:s') . '] ERROR FLEET HANDLER (web): ' . $e->getMessage()
			. ' en ' . $e->getFile() . ':' . $e->getLine() . PHP_EOL,
			FILE_APPEND
		);
	}
	// ✅ v2.4.14: liberar SIEMPRE los candados de esta pasada, también si run() falló.
	$db->update("UPDATE %%FLEETS_EVENT%% SET `lock` = NULL WHERE `lock` = :token;", array(
		':token' => $token
	));
}
