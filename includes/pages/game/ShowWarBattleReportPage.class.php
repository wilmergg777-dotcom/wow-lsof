<?php
/**
 * ShowWarBattleReportPage - Reporte de Batalla 3D (pagina propia)
 * AstroIO v1.0 — WAR 3D
 *
 * game.php?page=warreport            -> ultima batalla finalizada de tu alianza
 * game.php?page=warreport&id=X       -> una batalla concreta (de tu alianza)
 *
 * Muestra: emblemas 3D de ambas alianzas enfrentadas, puntuacion total de
 * cada bando, resultado, rondas y TABLA GENERAL miembro a miembro de ambas
 * alianzas (peso de aporte, Puntos War, Monedas de Guerra, cofres y carta)
 * con datos de war_battle_results.
 */

if (!defined('MODE')) { die('Hacking attempt'); }

require_once 'includes/classes/WarHelper.class.php';
require_once 'includes/classes/WarCombatHelper.class.php';
require_once 'includes/classes/WarEmblemHelper.class.php';

class ShowWarBattleReportPage extends AbstractGamePage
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

        if ($allyId <= 0) {
            HTTP::redirectTo('game.php?page=war&err=invalid');
            return;
        }

        $p  = DB_PREFIX;
        $db = Database::get();

        $battleId = (int)HTTP::_GP('id', 0);
        if ($battleId > 0) {
            $battle = $db->selectSingle(
                "SELECT * FROM `" . $p . "war_battles`
                 WHERE `id` = " . $battleId . "
                   AND (`atacante_id` = " . $allyId . " OR `defensor_id` = " . $allyId . ")
                 LIMIT 1"
            );
        } else {
            $battle = $db->selectSingle(
                "SELECT * FROM `" . $p . "war_battles`
                 WHERE `estado` = 'finalizada'
                   AND (`atacante_id` = " . $allyId . " OR `defensor_id` = " . $allyId . ")
                 ORDER BY `fin` DESC
                 LIMIT 1"
            );
        }

        if (empty($battle)) {
            HTTP::redirectTo('game.php?page=war&tab=historial');
            return;
        }

        $battleId = (int)$battle['id'];
        $atkId    = (int)$battle['atacante_id'];
        $defId    = (int)$battle['defensor_id'];

        // Resultado individual de cada participante (tabla general)
        $results = $db->select(
            "SELECT r.*, u.`username`
             FROM `" . $p . "war_battle_results` r
             LEFT JOIN `" . $p . "users` u ON u.`id` = r.`user_id`
             WHERE r.`battle_id` = " . $battleId . "
             ORDER BY r.`puntos` DESC, r.`peso` DESC"
        );
        if (!$results) $results = array();

        $rowsA = array();
        $rowsD = array();
        $totA  = array('puntos' => 0, 'monedas' => 0, 'peso' => 0);
        $totD  = array('puntos' => 0, 'monedas' => 0, 'peso' => 0);
        foreach ($results as &$r) {
            $r['es_atacante'] = ((int)$r['alliance_id'] === $atkId);
            if ((int)$r['alliance_id'] === $atkId) {
                $rowsA[] = $r;
                $totA['puntos']  += (int)$r['puntos'];
                $totA['monedas'] += (int)$r['monedas'];
                $totA['peso']    += (int)$r['peso'];
            } else {
                $rowsD[] = $r;
                $totD['puntos']  += (int)$r['puntos'];
                $totD['monedas'] += (int)$r['monedas'];
                $totD['peso']    += (int)$r['peso'];
            }
        }
        unset($r);

        // Emblemas 3D de ambas alianzas
        $embAtk = WarEmblemHelper::urlForAlly($atkId);
        $embDef = WarEmblemHelper::urlForAlly($defId);

        // Porcentajes de las barras de la arena (relativos al bando mayor)
        $maxTot = max(1, $totA['puntos'], $totD['puntos']);
        $pctA   = min(100, (int)round($totA['puntos'] / $maxTot * 100));
        $pctD   = min(100, (int)round($totD['puntos'] / $maxTot * 100));

        // Bonos aplicados (banco de alianza + bonos WAR con sus topes)
        $warA = WarCombatHelper::getWarBonuses($atkId, $battleId);
        $warD = WarCombatHelper::getWarBonuses($defId, $battleId);

        // Rondas y bajas
        $rondas = array();
        if (!empty($battle['rondas_json'])) {
            $dec = json_decode($battle['rondas_json'], true);
            if (is_array($dec)) $rondas = $dec;
        }
        $bajasA = array();
        $bajasD = array();
        if (!empty($battle['bajas_atacante_json'])) {
            $dec = json_decode($battle['bajas_atacante_json'], true);
            if (is_array($dec)) $bajasA = $dec;
        }
        if (!empty($battle['bajas_defensor_json'])) {
            $dec = json_decode($battle['bajas_defensor_json'], true);
            if (is_array($dec)) $bajasD = $dec;
        }

        $clima = null;
        if (!empty($battle['clima_key']) && class_exists('WarClimatesHelper')) {
            $clima = WarClimatesHelper::get($battle['clima_key']);
        }

        $this->assign(array(
            'wrep_battle'   => $battle,
            'wrep_rowsA'    => $rowsA,
            'wrep_rowsD'    => $rowsD,
            'wrep_totA'     => $totA,
            'wrep_totD'     => $totD,
            'wrep_emb_atk'  => $embAtk,
            'wrep_emb_def'  => $embDef,
            'wrep_pctA'     => $pctA,
            'wrep_pctD'     => $pctD,
            'wrep_warA'     => $warA,
            'wrep_warD'     => $warD,
            'wrep_rondas'   => $rondas,
            'wrep_bajasA'   => $bajasA,
            'wrep_bajasD'   => $bajasD,
            'wrep_clima'    => $clima,
            'wrep_my_ally'  => $allyId,
        ));

        $this->display('page.warreport.default.tpl');
    }
}
