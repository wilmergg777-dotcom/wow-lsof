<?php
/**
 * ════════════════════════════════════════════════════════════════════
 * ASTROIO v7.38 — DIAGNÓSTICO Y REPARACIÓN (herramienta de un uso)
 * Copia este archivo a la MISMA CARPETA donde está el game.php del
 * universo que estás probando y ábrelo en el navegador:
 *     https://tu-host/ProjectX/uni1/diagnostico_v737.php
 * Hace:
 *   1) Muestra la carpeta real que ejecuta el navegador (para saber
 *      dónde copiar los archivos corregidos).
 *   2) Comprueba si los 4 archivos corregidos están APLICADOS ahí.
 *   3) VACÍA la caché de plantillas Smarty (causa nº1 de "sigo viendo
 *      lo viejo").
 *   4) Crea la tarea de WhatsApp (250 MO) en todos los catálogos
 *      tasks_catalog que encuentre. Idempotente.
 *   5) Muestra cómo quedarán los últimos 5 mensajes de la campanita
 *      tras la limpieza (antes → después).
 * ⚠ BORRA ESTE ARCHIVO después de usarlo.
 * ════════════════════════════════════════════════════════════════════
 */
error_reporting(E_ALL & ~E_DEPRECATED & ~E_NOTICE);
header('Content-Type: text/html; charset=UTF-8');

function checkFile($rel, $marker) {
    $ruta = __DIR__ . '/' . $rel;
    if (!file_exists($ruta)) {
        return array(false, $ruta, 'NO EXISTE en esta carpeta');
    }
    $t = @file_get_contents($ruta);
    if ($t === false) return array(false, $ruta, 'no se pudo leer');
    if (strpos($t, $marker) !== false) {
        return array(true, $ruta, 'APLICADO');
    }
    return array(false, $ruta, 'existe pero es la versión VIEJA (sin la corrección)');
}

function limpiarTexto($s) {
    $s = htmlspecialchars_decode((string)$s, ENT_QUOTES);
    $s = preg_replace('/<[^>]*>/u', ' ', $s);
    $s = preg_replace('/\s+/u', ' ', $s);
    return trim($s);
}

$checks = array(
    array('styles/templates/game/main.navigation_header.tpl', 'textoPlano',
          'Campanita: mensajes del admin en texto plano + orden garantizado'),
    array('includes/classes/TaskHelper.class.php', 'whatsapp_join',
          'Tarea de WhatsApp auto-instalable (250 MO)'),
    array('includes/pages/game/ShowMessagesPage.class.php', 'strpos($subject',
          'Campanita: el servidor limpia las etiquetas (tipos 50/100)'),
    array('styles/templates/game/page.minijuegonavidad.default.tpl', 'background-size: cover',
          'Memoria navideña: cartas con imagen completa y centrada'),
);
?>
<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Diagnóstico AstroIO v7.38</title>
<style>
body{background:#0d1224;color:#cbd5e1;font-family:'Segoe UI',Arial,sans-serif;margin:0;padding:24px;}
.wrap{max-width:860px;margin:0 auto;}
h1{color:#fff;font-size:1.3rem;} h2{color:#00d4ff;font-size:1.05rem;margin:26px 0 10px;}
.ok{color:#4aff88;font-weight:700;} .bad{color:#ff6b6b;font-weight:700;}
.box{background:rgba(255,255,255,.04);border:1px solid rgba(0,212,255,.25);border-radius:10px;padding:12px 14px;margin:8px 0;}
code{color:#ffd76a;word-break:break-all;}
table{width:100%;border-collapse:collapse;font-size:.85rem;}
td,th{border-bottom:1px solid rgba(255,255,255,.08);padding:6px 8px;text-align:left;}
.viejo{color:#ff6b6b;} .limpio{color:#4aff88;}
.aviso{background:rgba(255,215,106,.08);border:1px solid #ffd76a;border-radius:10px;padding:12px 14px;margin-top:22px;}
</style></head><body><div class="wrap">
<h1>Diagnóstico AstroIO v7.38 — campanita, tarea WhatsApp y memoria navideña</h1>

<h2>1) Carpeta real de este universo</h2>
<div class="box">Este archivo está en: <code><?php echo htmlspecialchars(__DIR__); ?></code><br>
Si el juego abre por <code>.../ProjectX/uni1/game.php</code>, los archivos corregidos
deben estar en <code><?php echo htmlspecialchars(__DIR__); ?>/styles/templates/game/</code> y
<code><?php echo htmlspecialchars(__DIR__); ?>/includes/...</code> — si los copiaste en otra
carpeta (raíz del hosting u otro universo), el navegador sigue usando los viejos.</div>

<h2>2) ¿Los 4 archivos corregidos están APLICADOS en esta carpeta?</h2>
<?php foreach ($checks as $c): list($ok, $ruta, $msg) = checkFile($c[0], $c[1]); ?>
<div class="box"><b><?php echo htmlspecialchars($c[2]); ?></b><br>
<span class="<?php echo $ok ? 'ok' : 'bad'; ?>"><?php echo $ok ? '✓ APLICADO' : '✗ NO APLICADO'; ?></span>
— <?php echo htmlspecialchars($msg); ?><br>
<code><?php echo htmlspecialchars($ruta); ?></code></div>
<?php endforeach; ?>

<h2>3) Caché de plantillas Smarty (causa nº1 de "sigo viendo lo viejo")</h2>
<div class="box">
<?php
$borrados = 0; $dirs = array('cache/templates', 'cache/templates_c');
foreach ($dirs as $d) {
    $p = __DIR__ . '/' . $d;
    if (!is_dir($p)) { echo '<span class="bad">✗</span> no existe: <code>'.$d.'</code><br>'; continue; }
    foreach (glob($p.'/*') as $f) {
        if (is_file($f) && @unlink($f)) $borrados++;
    }
    echo '✓ vaciada <code>'.$d.'</code><br>';
}
echo '<b>Plantillas compiladas borradas: '.$borrados.'</b>';
?></div>

<h2>4) Tarea de WhatsApp (250 MO) en la base de datos</h2>
<div class="box">
<?php
if (!file_exists(__DIR__.'/includes/config.php')) {
    echo '<span class="bad">✗</span> No encontré <code>includes/config.php</code> junto a este archivo. Pon la herramienta en la carpeta del game.php.';
} else {
    require __DIR__.'/includes/config.php';
    global $database;
    $db = @new mysqli($database['host'], $database['user'], $database['userpw'], $database['databasename'], (int)($database['port'] ?: 3306));
    if ($db->connect_error) {
        echo '<span class="bad">✗</span> No pude conectar a la BD (revisa config).';
    } else {
        $db->set_charset('utf8mb4');
        $tablas = array();
        $res = $db->query("SHOW TABLES LIKE '%tasks_catalog'");
        while ($r = $res->fetch_array()) $tablas[] = $r[0];
        $LINK = 'https://chat.whatsapp.com/D50zNdaNu0n2JxqxtBmKiK';
        foreach ($tablas as $tb) {
            $sql = "INSERT INTO `".$tb."` (`code`,`title`,`description`,`type`,`action`,`target_amount`,`reward_type`,`reward_amount`,`external_url`,`icon`,`sort_order`,`is_active`,`created_at`)
                    VALUES ('whatsapp_join','Unirse a la Comunidad Oficial de WhatsApp',
                    'Únete a nuestra comunidad oficial de WhatsApp para soporte directo, eventos y estar al día con la comunidad.',
                    'once','whatsapp_join',1,'darkmatter',250,'".$LINK."','whatsapp',4,1,UNIX_TIMESTAMP())
                    ON DUPLICATE KEY UPDATE `reward_amount`=250, `external_url`=VALUES(`external_url`), `is_active`=1";
            echo $db->query($sql)
                ? '✓ <code>'.htmlspecialchars($tb).'</code>: tarea lista (250 MO)<br>'
                : '<span class="bad">✗</span> <code>'.htmlspecialchars($tb).'</code>: '.htmlspecialchars($db->error).'<br>';
        }
        if (!count($tablas)) echo '<span class="bad">✗</span> No hay tablas tasks_catalog en esta BD.';
    }
    if (isset($db) && $db instanceof mysqli) $db->close();
}
?></div>

<h2>5) Vista previa: cómo se verán los 5 mensajes de la campanita tras el fix</h2>
<div class="box">
<?php
if (file_exists(__DIR__.'/includes/config.php')) {
    require __DIR__.'/includes/config.php';
    $db2 = @new mysqli($database['host'], $database['user'], $database['userpw'], $database['databasename'], (int)($database['port'] ?: 3306));
    if (!$db2->connect_error) {
        $db2->set_charset('utf8mb4');
        $pref = $database['tableprefix'];
        $mtab = null;
        foreach (array($pref.'messages', 'uni1_messages') as $cand) {
            $r = $db2->query("SHOW TABLES LIKE '".str_replace('_','\_',$cand)."'");
            if ($r && $r->num_rows) { $mtab = $cand; break; }
        }
        if ($mtab) {
            echo '<table><tr><th>ASUNTO EN BD (crudo)</th><th>ASÚNTO QUE VERÁN (limpio)</th></tr>';
            $res = $db2->query("SELECT message_subject, message_from FROM `".$mtab."` ORDER BY message_time DESC LIMIT 5");
            while ($row = $res->fetch_assoc()) {
                echo '<tr><td class="viejo">'.htmlspecialchars(mb_substr($row['message_subject'],0,60)).'</td>'
                    .'<td class="limpio">'.htmlspecialchars(mb_substr(limpiarTexto($row['message_subject']),0,60)).'</td></tr>';
            }
            echo '</table>';
        } else {
            echo '<span class="bad">✗</span> No encontré la tabla de mensajes.';
        }
    }
    if (isset($db2) && $db2 instanceof mysqli) $db2->close();
}
?></div>

<div class="aviso">
<b>Ahora:</b> 1) si algún archivo salió ✗ NO APLICADO, cópialo a la ruta que muestra esta
página; 2) recarga el juego con <b>Ctrl+F5</b>; 3) <b>borra este archivo</b> del hosting
(diagnostico_v737.php) cuando todo salga ✓.
</div>
</div></body></html>
