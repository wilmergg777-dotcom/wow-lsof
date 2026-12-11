<?php
require_once 'includes/classes/ImprovementHelper.class.php';

class ShowImprovementsPage extends AbstractGamePage {

    public $defaultController = 'show';

    // v7.49: ya NO hay listas fijas de naves/defensas aqui. Antes este
    // archivo tenia hardcodeado el roster ESTANDAR de 2Moons con IDs que
    // NO coinciden con las naves reales del universo (ej. el selector
    // llamaba "Reciclador" a la 202 N.C pequena, y "Acorazado" a la 208
    // Colonizador): al elegir una nave la foto no coincidia con el nombre,
    // y las naves nuevas del juego (221-237) y las defensas nuevas
    // (412-422) NO salian en el selector.
    // Ahora el roster se arma SOLO con datos del juego: $reslist['fleet']
    // y $reslist['defense'] (tabla vars del universo) + los nombres
    // oficiales $LNG['tech'] (los mismos que ve el Hangar y el combate).
    // Cualquier nave/defensa nueva que se agregue en el futuro aparece
    // sola en Mejoras, sin tocar este archivo.

    public function __construct() {
        parent::__construct();
    }

    public function show() {
        global $LNG, $reslist;

        $userId = isset($GLOBALS['USER']['id']) ? (int)$GLOBALS['USER']['id'] : 0;
        $unitId = isset($_GET['unit_id']) ? (int)$_GET['unit_id'] : 204;
        $tab = isset($_GET['tab']) ? $_GET['tab'] : 'equipar';
        $filter = isset($_GET['filter']) ? $_GET['filter'] : 'all';

        $category = ($unitId >= 400) ? 'defense' : 'ship';
        // v7.49: nombre oficial de la unidad, el mismo del resto del juego
        $unitName = isset($LNG['tech'][$unitId]) ? $LNG['tech'][$unitId] : ('Unidad ' . $unitId);

        // v7.49: selector armado con el roster REAL del universo
        // ($reslist['fleet'] = naves de la tabla vars, $reslist['defense']
        // = defensas) y los nombres oficiales $LNG['tech']. Las 36 naves
        // (202-237) y las 22 defensas (401-422) salen siempre, en orden
        // por ID, y cualquier unidad nueva aparece sola.
        $shipList = [];
        foreach ($reslist['fleet'] as $id) {
            $shipList[$id] = isset($LNG['tech'][$id]) ? $LNG['tech'][$id] : ('Nave ' . $id);
        }
        ksort($shipList);
        $defenseList = [];
        foreach ($reslist['defense'] as $id) {
            $defenseList[$id] = isset($LNG['tech'][$id]) ? $LNG['tech'][$id] : ('Defensa ' . $id);
        }
        ksort($defenseList);

        // Construir array del selector (naves + defensas)
        $selector = [];
        foreach ($shipList as $id => $name) {
            $selector[] = ['id' => $id, 'name' => $name, 'cat' => 'ship'];
        }
        foreach ($defenseList as $id => $name) {
            $selector[] = ['id' => $id, 'name' => $name, 'cat' => 'defense'];
        }

        // Mensajes
        $msgSuccess = '';
        $msgError   = '';
        if (isset($_GET['msg'])) {
            switch ($_GET['msg']) {
                case 'comprar_ok':
                    $msgSuccess = ' Compra realizada con exito. La mejora ya esta en tu Stock de Mejoras.';
                    break;
                case 'equipar_ok':
                    $msgSuccess = ' Mejora equipada correctamente.';
                    break;
                case 'desequipar_ok':
                    $msgSuccess = ' Mejora desequipada. Ha vuelto a tu Stock de Mejoras conservando su durabilidad: puedes equiparla de nuevo cuando quieras.';
                    break;
                case 'desinstalar_ok':
                    $msgSuccess = ' Todas las mejoras equipadas han vuelto a tu Stock de Mejoras (durabilidad conservada).';
                    break;
                case 'vender_ok':
                    $msgSuccess = ' Mejora vendida correctamente.';
                    break;
                case 'fusionar_ok':
                    $msgSuccess = ' Fusion completada.';
                    break;
                case 'error':
                    $msgError = isset($_GET['text']) ? urldecode($_GET['text']) : 'No se pudo completar la accion.';
                    break;
            }
        }

        // Contar compras disponibles hoy
        $comprasHoy = isset($GLOBALS['USER']['improvements_compras_hoy']) ? (int)$GLOBALS['USER']['improvements_compras_hoy'] : 0;
        $comprasDisponibles = max(0, 7 - $comprasHoy);

        // Determinar qué categoría pasar al Helper
        $catalogCategory = $category;
        if ($tab == 'comprar') {
            if ($filter === 'ship') {
                $catalogCategory = 'ship';
            } elseif ($filter === 'defense') {
                $catalogCategory = 'defense';
            } else {
                $catalogCategory = 'todas';
            }
        }

        $this->assign([
            'unit_id'            => $unitId,
            'unit_name'          => $unitName,
            'tab'                => $tab,
            'filter'             => $filter,
            'category'           => $category,
            'selector'           => $selector,
            'equipped'           => ImprovementHelper::getEquipped($userId, $unitId),
            'inventory'          => ImprovementHelper::getInventory($userId),
            'catalog'            => ImprovementHelper::getCatalog($catalogCategory),
            'bonuses'            => ImprovementHelper::getBonuses($userId, $unitId),
            'unit_info'          => ImprovementHelper::getUnitInfo($unitId),
            'max_slots'          => ImprovementHelper::MAX_SLOTS,
            'mo'                 => isset($GLOBALS['USER']['darkmatter']) ? $GLOBALS['USER']['darkmatter'] : 0,
            'inv_slots'          => ImprovementHelper::countInventorySlots($userId),
            'compras_hoy'        => $comprasHoy,
            'compras_disponibles'=> $comprasDisponibles,
            'msg_success'        => $msgSuccess,
            'msg_error'          => $msgError
        ]);

        $this->display('page.improvements.default.tpl');
    }

    public function doEquip() {
        $userId = (int)$GLOBALS['USER']['id'];
        $unitId = isset($_POST['unit_id']) ? (int)$_POST['unit_id'] : 204;
        $slot   = isset($_POST['slot'])    ? (int)$_POST['slot']    : 1;
        $itemId = isset($_POST['item_id']) ? (int)$_POST['item_id'] : 0;

        $ok = ImprovementHelper::equip($userId, $unitId, $slot, $itemId);

        if ($ok) {
            $this->redirectTo('game.php?page=improvements&unit_id='.$unitId.'&msg=equipar_ok');
        } else {
            $this->redirectTo('game.php?page=improvements&unit_id='.$unitId.'&msg=error&text='.urlencode('No se pudo equipar: la mejora debe estar en tu Stock y respetar la progresion escalonada (maximo 1 nivel de diferencia entre ranuras; en una ranura ocupada solo se puede subir de nivel).'));
        }
    }

    public function doUnequip() {
        $userId = (int)$GLOBALS['USER']['id'];
        $unitId = isset($_GET['unit_id']) ? (int)$_GET['unit_id'] : 204;
        $slot   = isset($_GET['slot'])    ? (int)$_GET['slot']    : 1;

        $ok = ImprovementHelper::unequip($userId, $unitId, $slot);

        if ($ok) {
            $this->redirectTo('game.php?page=improvements&unit_id='.$unitId.'&msg=desequipar_ok');
        } else {
            $this->redirectTo('game.php?page=improvements&unit_id='.$unitId.'&msg=error&text='.urlencode('No se pudo quitar la mejora (la ranura ya estaba vacia).'));
        }
    }

    // v2.4.26 - Boton DESINSTALAR TODO del Stock de Mejoras
    public function doUninstallAll() {
        $userId = (int)$GLOBALS['USER']['id'];
        $unitId = isset($_POST['unit_id']) ? (int)$_POST['unit_id'] : (isset($_GET['unit_id']) ? (int)$_GET['unit_id'] : 204);

        $quitadas = ImprovementHelper::uninstallAll($userId, $unitId);

        if ($quitadas > 0) {
            $this->redirectTo('game.php?page=improvements&unit_id='.$unitId.'&msg=desinstalar_ok');
        } else {
            $this->redirectTo('game.php?page=improvements&unit_id='.$unitId.'&msg=error&text='.urlencode('No tienes mejoras equipadas en esta unidad.'));
        }
    }

    public function doBuy() {
        $userId = (int)$GLOBALS['USER']['id'];
        $itemId = isset($_POST['item_id']) ? (int)$_POST['item_id'] : 0;

        $result = ImprovementHelper::buy($userId, $itemId);

        if (isset($result['error'])) {
            $this->redirectTo('game.php?page=improvements&tab=comprar&msg=error&text='.urlencode($result['error']));
        } else {
            $this->redirectTo('game.php?page=improvements&tab=comprar&msg=comprar_ok');
        }
    }

    public function doSell() {
        $userId = (int)$GLOBALS['USER']['id'];
        $itemId = isset($_POST['item_id'])  ? (int)$_POST['item_id']  : 0;
        $qty    = isset($_POST['quantity']) ? (int)$_POST['quantity'] : 1;
        // v2.4.26: vender directamente desde las ranuras equipadas
        $preferEq = isset($_POST['prefer_eq']) ? (bool)(int)$_POST['prefer_eq'] : false;

        $result = ImprovementHelper::sell($userId, $itemId, $qty, $preferEq);

        if (isset($result['error'])) {
            $this->redirectTo('game.php?page=improvements&tab=vender&msg=error&text='.urlencode($result['error']));
        } else {
            $this->redirectTo('game.php?page=improvements&tab=vender&msg=vender_ok');
        }
    }

    public function doFuse() {
        $userId = (int)$GLOBALS['USER']['id'];
        $itemId = isset($_POST['item_id']) ? (int)$_POST['item_id'] : 0;

        $result = ImprovementHelper::fuse($userId, $itemId);

        if (isset($result['error'])) {
            $this->redirectTo('game.php?page=improvements&tab=vender&msg=error&text='.urlencode($result['error']));
        } else {
            $this->redirectTo('game.php?page=improvements&tab=vender&msg=fusionar_ok');
        }
    }
}
?>
