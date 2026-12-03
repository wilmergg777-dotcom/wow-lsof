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

// VARS DB -> SCRIPT WRAPPER

$cache  = Cache::get();
$cache->add('vars', 'VarsBuildCache');

/* ═══════════════════════════════════════════════════════════════════
   ✅ AstroIO v2.4.30 — AUTO-REFRESCO de la caché de VARS
   Antes: la caché (cache/cache.vars.php) sólo se regeneraba si BORRASTE
   el archivo a mano. Si ejecutabas un SQL que añadía un oficial/edificio
   (ej. Cartógrafo 620 en la v2.4.16) y el archivo seguía ahí, el juego
   NO veía el nuevo elemento en Tecnología ni en Oficiales.
   Ahora: en cada carga se compara una FIRMA ligera de las tablas vars
   (conteo, ID máximo, suma de niveles/costes y requisitos). Si cambió,
   la caché se regenera SOLA. Ya no hace falta borrar cache/ a mano.
   ═══════════════════════════════════════════════════════════════════ */
require_once 'includes/classes/cache/builder/VarsBuildCache.class.php';
$varsAstroSig     = VarsBuildCache::dbSignature();
$varsAstroCache   = $cache->getData('vars', false); // intenta leer SIN reconstruir
if (empty($varsAstroCache) || !isset($varsAstroCache['astrosig']) || $varsAstroCache['astrosig'] !== $varsAstroSig) {
    // La tabla vars cambió (o la caché es de otra versión/universo) → regenera.
    $cache->flush('vars');
    $varsAstroCache = $cache->getData('vars');
}
unset($varsAstroCache['astrosig']);
extract($varsAstroCache);
unset($varsAstroCache, $varsAstroSig);

$resource[901] = 'metal';
$resource[902] = 'crystal';
$resource[903] = 'deuterium';
$resource[911] = 'energy';
$resource[921] = 'darkmatter';
$resource[931] = 'ntx20';

// 🆕 v2.4.0 — Expansión Norium & Germanium: recursos planetarios nuevos
$resource[932] = 'norium';
$resource[933] = 'germanium';

$reslist['ressources']  = array(901, 902, 903, 911, 921, 931, 932, 933);
$reslist['resstype'][1] = array(901, 902, 903, 932, 933); // 🆕 v2.4.0 — Norium y Germanium con los planetarios
$reslist['resstype'][2] = array(911);
$reslist['resstype'][3] = array(921);
$reslist['resstype'][4] = array(931);