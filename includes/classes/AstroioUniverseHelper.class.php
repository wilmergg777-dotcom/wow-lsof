<?php

/**
 * AstroIO v7.31 — HELPER DE UNIVERSOS
 * ═══════════════════════════════════════════════════════════════
 * Rutina ÚNICA para crear/repairar la estructura de un universo
 * tomando SIEMPRE uni1 como referencia (el universo que tiene las
 * 228 tablas con TODOS los cambios: naves/vars, norio, ediciones,
 * talentos, contenedores, war, wallet, etc.).
 *
 * Lo usan:
 *   - ShowCloneUniversePage (panel admin → crear universos)
 *   - ShowUniversePage (panel admin → crear universo)
 *   - crear_universo.php (script por consola/URL)
 *
 * REGLAS:
 *   - ESTRUCTURA: toda tabla de uni1 se crea en el destino con
 *     CREATE TABLE ... LIKE uni1_x (hereda columnas e índices nuevos).
 *   - DATOS ESTÁTICOS (catálogos/config): copiados SIEMPRE desde uni1.
 *   - DATOS DINÁMICOS (usuarios, planetas, flotas, wallets, logs...):
 *     el universo nuevo queda VACÍO.
 *   - TABLA NUEVA EN EL FUTURO: no hay que tocar nada — si uni1 la
 *     tiene, el destino la recibirá vacía automáticamente (el default
 *     es vacío; lo estático es una lista EXPLÍCITA).
 * ═══════════════════════════════════════════════════════════════
 */

class AstroioUniverseHelper
{
	/** Catálogos/config estáticos que SÍ se copian con datos desde uni1 */
	public static $tablasEstaticas = array(
		'cronjobs', 'system', 'vars', 'vars_requriements', 'vars_rapidfire',
		'news', 'ticket_category', 'bug_categories', 'currencies', 'races', 'factions',
		'faction_missions', 'faction_global_missions', 'faction_daily_rotation',
		'faction_buff_pool', 'events', 'events_rotation',
		'pve_config', 'pve_rewards', 'pve_empire_templates', 'pvp_config',
		'lottery_config', 'lottery_percentages', 'bp_config', 'gamedu_config',
		'shop_items', 'improvements_catalog', 'tasks_catalog', 'mistic_items',
		'raffle_prizes', 'war_shop_items', 'war_cartas', 'war_emblemas',
		'war_seasons', 'weekend_boost', 'climas', 'container_loot',
		'referral_rewards', 'achievements_catalog',
	);

	/** Respaldos manuales que no se tocan */
	public static $tablasIgnorar = array('events_backup_v1', 'events_backup_v12');

	/**
	 * Crea (o repara) el universo $destino con la estructura COMPLETA de uni1.
	 * Devuelve array('creadas'=>n, 'estaticas'=>n, 'errores'=>[...]).
	 * $pdo: conexión PDO (el panel usa $GLOBALS['DATABASE'] con su propia API,
	 * por eso aquí se trabaja con PDO directo como hacía la clonación).
	 */
	public static function crearEstructuraDesdeUni1(PDO $pdo, $destino)
	{
		$destino = (int) $destino;
		if ($destino < 1) {
			throw new Exception('Número de universo inválido.');
		}
		$resultado = array('creadas' => 0, 'estaticas' => 0, 'errores' => array());

		$stmt = $pdo->prepare("SHOW TABLES LIKE 'uni1_%'");
		$stmt->execute();
		$tablasUni1 = $stmt->fetchAll(PDO::FETCH_COLUMN);
		if (empty($tablasUni1)) {
			throw new Exception('No se encontraron tablas de referencia (uni1_*).');
		}

		foreach ($tablasUni1 as $tablaUni1) {
			$sufijo = preg_replace('/^uni1_/', '', $tablaUni1);
			if (in_array($sufijo, self::$tablasIgnorar)) {
				continue;
			}
			$tablaDestino = 'uni' . $destino . '_' . $sufijo;

			try {
				// Estructura SIEMPRE desde uni1 (y si la tabla del destino
				// existía a medias — como las 6 tablas de uni3/4/5 — se
				// recrea completa desde cero)
				$pdo->exec("DROP TABLE IF EXISTS `" . str_replace('`', '', $tablaDestino) . "`");
				$pdo->exec("CREATE TABLE `" . str_replace('`', '', $tablaDestino) . "` LIKE `" . $tablaUni1 . "`");
				$resultado['creadas']++;

				if ($sufijo === 'config') {
					// Una sola fila de configuración para el universo nuevo
					$pdo->exec("INSERT INTO `" . str_replace('`', '', $tablaDestino) . "` SELECT * FROM uni1_config WHERE uni = 1");
					$pdo->exec("UPDATE `" . str_replace('`', '', $tablaDestino) . "` SET uni = " . $destino . ", uni_name = 'Universo " . $destino . "', users_amount = 0 WHERE uni = 1");
				} elseif (in_array($sufijo, self::$tablasEstaticas)) {
					$pdo->exec("INSERT IGNORE INTO `" . str_replace('`', '', $tablaDestino) . "` SELECT * FROM `" . $tablaUni1 . "`");
					$resultado['estaticas']++;
				}
				// resto de tablas: quedan VACÍAS (universo nuevo desde 0)

				if (ob_get_level() > 0) { ob_flush(); }
				flush();
			} catch (Exception $e) {
				$resultado['errores'][] = $tablaDestino . ' — ' . $e->getMessage();
			}
		}

		return $resultado;
	}

	/**
	 * Elimina un universo de verdad: DROP de todas sus tablas uni{N}_*
	 * y borrado de su fila en uni1_config (la lista de universos).
	 */
	public static function eliminarUniverso(PDO $pdo, $destino)
	{
		$destino = (int) $destino;
		if ($destino < 1) {
			throw new Exception('Número de universo inválido.');
		}

		$stmt = $pdo->prepare("SHOW TABLES LIKE ?");
		$stmt->execute(array('uni' . $destino . '_%'));
		$tablas = $stmt->fetchAll(PDO::FETCH_COLUMN);
		$borradas = 0;
		foreach ($tablas as $tabla) {
			try {
				$pdo->exec("DROP TABLE IF EXISTS `" . str_replace('`', '', $tabla) . "`");
				$borradas++;
			} catch (Exception $e) { /* seguimos con el resto */ }
		}

		// la fila de uni1_config ES la lista de universos del login
		$pdo->exec("DELETE FROM uni1_config WHERE uni = " . $destino);

		return array('borradas' => $borradas, 'total' => count($tablas));
	}

	/**
	 * RESET TOTAL de un universo: TRUNCATE de TODA tabla dinámica
	 * (deja catálogos/config/cron intactos y la config a cero).
	 * $prefijo = prefijo del universo (ej: uni1_).
	 */
	public static function resetTotal(PDO $pdo, $prefijo)
	{
		$prefijo = preg_replace('/[^a-z0-9_]/i', '', $prefijo);
		$noTocar = array('config', 'cronjobs', 'system', 'vars', 'vars_requriements', 'vars_rapidfire');
		$noTocar = array_merge($noTocar, self::$tablasEstaticas, self::$tablasIgnorar);
		// config y catálogos sobreviven; también los logs del sistema
		$noTocar[] = 'cronjobs_log';

		$stmt = $pdo->prepare("SHOW TABLES LIKE ?");
		$stmt->execute(array($prefijo . '%'));
		$tablas = $stmt->fetchAll(PDO::FETCH_COLUMN);

		$truncadas = 0;
		$errores = array();
		foreach ($tablas as $tabla) {
			$sufijo = preg_replace('/^' . preg_quote($prefijo, '/') . '/', '', $tabla);
			if (in_array($sufijo, $noTocar)) {
				continue;
			}
			try {
				$pdo->exec("TRUNCATE TABLE `" . str_replace('`', '', $tabla) . "`");
				$truncadas++;
			} catch (Exception $e) {
				$errores[] = $tabla . ' — ' . $e->getMessage();
			}
		}

		// config del universo a estado inicial (sin tocar uni_name ni claves)
		$pdo->exec("UPDATE `" . $prefijo . "config` SET users_amount = 0");

		return array('truncadas' => $truncadas, 'total' => count($tablas), 'errores' => $errores);
	}
}
