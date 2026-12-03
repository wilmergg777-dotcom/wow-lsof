<?php

/**
 * AstroIO v2.4.16 — EmptyPlanetHelper
 *
 * Vista previa DETERMINISTA de las posiciones SIN colonizar.
 * Usa las MISMAS bandas y los MISMO hashes que
 * MissionCaseSpy::probeEmptyPosition() (v2.4.15), de forma que los datos
 * que se ven en la galaxia coinciden SIEMPRE con el reporte de espionaje.
 * Añade la selección de la imagen del planeta potencial (mismos tipos de
 * imagen por posición que includes/PlanetData.php).
 */
if (!defined('MODE')) {
    die('Hacking attempt');
}

class EmptyPlanetHelper
{
    public static function preview($universe, $galaxy, $system, $position)
    {
        $config           = Config::get($universe);
        $maxPlanets       = max(1, (int) $config->max_planets);
        $planetFactor     = max(1, (float) $config->planet_factor);
        $universe         = (int) $universe;
        $galaxy           = (int) $galaxy;
        $system           = (int) $system;
        $position         = (int) $position;

        // Bandas por posición (idénticas a includes/PlanetData.php y a
        // MissionCaseSpy::probeEmptyPosition)
        $bands            = array(
            1  => array('temp' => array(220, 260),  'fields' => array(95, 108),  'name' => 'Árido / Desierto'),
            2  => array('temp' => array(170, 210),  'fields' => array(97, 110),  'name' => 'Árido / Desierto'),
            3  => array('temp' => array(120, 160),  'fields' => array(98, 137),  'name' => 'Árido / Desierto'),
            4  => array('temp' => array(70, 110),   'fields' => array(123, 203), 'name' => 'Selva / Jungla'),
            5  => array('temp' => array(60, 100),   'fields' => array(148, 210), 'name' => 'Selva / Jungla'),
            6  => array('temp' => array(50, 90),    'fields' => array(148, 226), 'name' => 'Selva / Jungla'),
            7  => array('temp' => array(40, 80),    'fields' => array(141, 273), 'name' => 'Templado'),
            8  => array('temp' => array(30, 70),    'fields' => array(169, 246), 'name' => 'Templado'),
            9  => array('temp' => array(20, 60),    'fields' => array(161, 238), 'name' => 'Templado / Oceánico'),
            10 => array('temp' => array(10, 50),    'fields' => array(154, 224), 'name' => 'Templado / Oceánico'),
            11 => array('temp' => array(0, 40),     'fields' => array(148, 204), 'name' => 'Templado / Oceánico'),
            12 => array('temp' => array(-10, 30),   'fields' => array(136, 171), 'name' => 'Frío / Oceánico'),
            13 => array('temp' => array(-50, -10),  'fields' => array(109, 121), 'name' => 'Glacial'),
            14 => array('temp' => array(-90, -50),  'fields' => array(81, 93),   'name' => 'Glacial'),
            15 => array('temp' => array(-130, -90), 'fields' => array(65, 74),   'name' => 'Glacial'),
        );

        $dataIndex        = min(15, max(1, (int) ceil($position / ($maxPlanets / 15))));
        $band             = $bands[$dataIndex];

        // Hashes estables por universo+coordenada (los mismos del reporte)
        $hashA            = crc32('astroio-probe-a:' . $universe . ':' . $galaxy . ':' . $system . ':' . $position);
        $hashB            = crc32('astroio-probe-b:' . $universe . ':' . $galaxy . ':' . $system . ':' . $position);
        $hashC            = crc32('astroio-probe-img:' . $universe . ':' . $galaxy . ':' . $system . ':' . $position);
        $hashA            = abs($hashA);
        $hashB            = abs($hashB);
        $hashC            = abs($hashC);

        $tempRange        = $band['temp'];
        $tempMax          = $tempRange[0] + ($hashA % max(1, $tempRange[1] - $tempRange[0] + 1));
        $tempMin          = $tempMax - 40;

        $fieldRange       = $band['fields'];
        $baseFields       = $fieldRange[0] + ($hashB % max(1, $fieldRange[1] - $fieldRange[0] + 1));
        $maxFields        = (int) floor($baseFields * $planetFactor);
        $diameter         = (int) floor(1000 * sqrt($maxFields));

        // Tipos de imagen por posición (mismos sets que PlanetData.php)
        $imageTypes       = array(
            1  => array('trocken' => 10, 'wuesten' => 4),
            2  => array('trocken' => 10, 'wuesten' => 4),
            3  => array('trocken' => 10, 'wuesten' => 4),
            4  => array('dschjungel' => 10),
            5  => array('dschjungel' => 10),
            6  => array('dschjungel' => 10),
            7  => array('normaltemp' => 7),
            8  => array('normaltemp' => 7),
            9  => array('normaltemp' => 7, 'wasser' => 9),
            10 => array('normaltemp' => 7, 'wasser' => 9),
            11 => array('normaltemp' => 7, 'wasser' => 9),
            12 => array('normaltemp' => 7, 'wasser' => 9),
            13 => array('eis' => 10),
            14 => array('eis' => 10),
            15 => array('eis' => 10),
        );

        $types            = array_keys($imageTypes[$dataIndex]);
        $type             = $types[$hashC % count($types)];
        $num              = (($hashC >> 16) % $imageTypes[$dataIndex][$type]) + 1;
        $image            = $type . 'planet' . ($num < 10 ? '0' : '') . $num;

        return array(
            'galaxy'    => $galaxy,
            'system'    => $system,
            'planet'    => $position,
            'typeName'  => $band['name'],
            'temp_min'  => $tempMin,
            'temp_max'  => $tempMax,
            'fields'    => $maxFields,
            'diameter'  => $diameter,
            'image'     => $image,
        );
    }
}
