<?php
/**
 *  AstroIO - Página de la Tienda (Jugador) con Doble Riel
 *  Archivo: includes/pages/game/ShowShopPage.class.php
 *  URL:     game.php?page=shop
 *  Compatible con 2Moons 2.0.git (PDO)
 *
 *  Reglas:
 *   - El admin define las ofertas (precio + cantidad)
 *   - Descuento VIP del 25% al precio base
 *   - Ofertas fijas o temporales (7, 15, 29 días)
 *   - Si no hay ofertas activas → mensaje "No hay ofertas activas"
 * - v1.4 (DOBLE RIEL): Si el jugador es QVAPAY, el precio en UNTX-20
 * es el DOBLE (x2) que en NTX-20. El icono siempre es .
 */

class ShowShopPage extends AbstractGamePage
{
    function __construct()
    {
        parent::__construct();

        if (!class_exists('ShopHelper')) {
            require_once ROOT_PATH . 'includes/classes/ShopHelper.class.php';
        }
    }

    /**
     * Prefijo de las tablas
     */
    private function getPrefix()
    {
        if (defined('DB_PREFIX')) return DB_PREFIX;
        if (defined('PREFIX'))    return PREFIX;
        return 'uni1_';
    }

    /**
     * Formatea una duración en segundos a texto legible
     */
    private function formatDuration($seconds)
    {
        $seconds = (int)$seconds;
        if ($seconds <= 0) return '—';

        $days  = (int)floor($seconds / 86400);
        $hours = (int)floor(($seconds % 86400) / 3600);
        $mins  = (int)floor(($seconds % 3600) / 60);

        if ($days > 0)  return $days.'d';
        if ($hours > 0) return $hours.'h';
        return $mins.'m';
    }

    /**
     * Formatea un countdown completo
     */
    private function formatCountdown($seconds)
    {
        $seconds = (int)$seconds;
        if ($seconds <= 0) return '0s';

        $days  = (int)floor($seconds / 86400);
        $hours = (int)floor(($seconds % 86400) / 3600);
        $mins  = (int)floor(($seconds % 3600) / 60);
        $secs  = $seconds % 60;

        $parts = array();
        if ($days  > 0) $parts[] = $days.'d';
        if ($hours > 0) $parts[] = $hours.'h';
        if ($mins  > 0) $parts[] = $mins.'m';
        if ($secs  > 0 || empty($parts)) $parts[] = $secs.'s';

        return implode(' ', $parts);
    }

    /**
     * Devuelve el estado de urgencia según el tiempo restante
     */
    private function getUrgencyState($segundosRestantes)
    {
        $segundosRestantes = (int)$segundosRestantes;
        if ($segundosRestantes <= 0)             return 'expired';
        if ($segundosRestantes < 86400)          return 'urgent';
        if ($segundosRestantes < 3 * 86400)      return 'soon';
        return 'far';
    }

    /**
     * Devuelve el HTML del icono para una oferta.
     */
    private function buildIconoItem($tipo, $iconoAdmin)
    {
        if (!empty($iconoAdmin)) {
            return (string)$iconoAdmin;
        }

        $cofreImages = array(
            'cofre_common'    => '100.webp',
            'cofre_rare'      => '200.webp',
            'cofre_legendary' => '300.webp',
        );

        if (isset($cofreImages[$tipo])) {
            $file = $cofreImages[$tipo];
            $alt  = 'Cofre';
            return '<img src="styles/theme/gow/gebaeude/'.$file.'" '
                 . 'alt="'.$alt.'" '
                 . 'style="max-height:48px;max-width:48px;vertical-align:middle;">';
        }

        return ShopHelper::getTypeIcon($tipo);
    }

    /**
     * v2.0 (WAR 3D) — Grupo de categoría para el filtro de la estantería
     */
    private function getCatGroup($tipo)
    {
        if (strpos($tipo, 'cofre') === 0) return 'cofres';
        $map = array(
            'recurso' => 'recursos',
            'nave'    => 'naves',
            'defensa' => 'defensas',
            'misil'   => 'misiles',
            'booster' => 'boosters',
        );
        return isset($map[$tipo]) ? $map[$tipo] : 'otros';
    }

    /**
     * v2.0 (WAR 3D) — Cofre con volumen (mismo arte que la Tienda de Guerra):
     * madera + bandas metálicas + brillo interior + remate superior.
     * $swirl: remolino de clima encima (opcional).
     */
    private function arteCofre3D($uid, $woodA, $woodB, $bandA, $bandB, $glowA, $glowB, $swirl = '')
    {
        $u = (int)$uid;
        $s = '';
        if ($swirl !== '') {
            $s .= '<path d="M15 12 c8-9 26-9 34 0" fill="none" stroke="'.$swirl.'" stroke-width="2.4" stroke-linecap="round" opacity=".85"/>'
                . '<path d="M21 7 c6-5 16-5 22 0" fill="none" stroke="'.$swirl.'" stroke-width="1.8" stroke-linecap="round" opacity=".55"/>';
        }
        return '<svg viewBox="0 0 64 58">'
            . '<defs>'
            . '<linearGradient id="nxw'.$u.'" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="'.$woodA.'"/><stop offset="1" stop-color="'.$woodB.'"/></linearGradient>'
            . '<linearGradient id="nxb'.$u.'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="'.$bandA.'"/><stop offset="1" stop-color="'.$bandB.'"/></linearGradient>'
            . '<radialGradient id="nxg'.$u.'" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="'.$glowA.'"/><stop offset="1" stop-color="'.$glowB.'"/></radialGradient>'
            . '</defs>'
            . '<ellipse cx="32" cy="31" rx="20" ry="9" fill="url(#nxg'.$u.')"/>'
            . $s
            . '<path d="M12 24 L32 16 L52 24 L52 26 L32 19 L12 26 Z" fill="#241703"/>'
            . '<path d="M14 28 L50 28 L48 48 L16 48 Z" fill="url(#nxw'.$u.')"/>'
            . '<rect x="26" y="28" width="12" height="20" rx="1.5" fill="url(#nxb'.$u.')"/>'
            . '<rect x="14" y="28" width="5" height="20" rx="1.5" fill="url(#nxb'.$u.')"/>'
            . '<rect x="45" y="28" width="5" height="20" rx="1.5" fill="url(#nxb'.$u.')"/>'
            . '<circle cx="32" cy="37" r="3.6" fill="#2c1c00"/><circle cx="32" cy="37" r="1.8" fill="#ffe9a8"/>'
            . '<path d="M14 28 L50 28" stroke="rgba(255,255,255,.35)" stroke-width="1.4"/>'
            . '</svg>';
    }

    /**
     * v2.0 (WAR 3D) — Arte SVG por código para cada tipo de producto,
     * con el mismo estilo 3D de la Tienda de Guerra (escudos metálicos,
     * cofre con brillo interior, naves con motor encendido). Si el admin
     * definió un icono propio, ese manda (la plantilla lo recibe tal cual).
     */
    private function buildArte3D($tipo, $itemId, $uid)
    {
        $u = (int)$uid;

        switch ($tipo) {

            case 'recurso':
                return '<svg viewBox="0 0 64 58">'
                    . '<defs>'
                    . '<linearGradient id="nxr'.$u.'" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fb6cc"/><stop offset="1" stop-color="#3d5568"/></linearGradient>'
                    . '<linearGradient id="nxrb'.$u.'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset="1" stop-color="#d9a013"/></linearGradient>'
                    . '</defs>'
                    . '<circle cx="20" cy="13" r="5" fill="#7ee9ff" stroke="rgba(255,255,255,.55)" stroke-width="1.2"/>'
                    . '<circle cx="32" cy="10" r="5.5" fill="#c084fc" stroke="rgba(255,255,255,.55)" stroke-width="1.2"/>'
                    . '<circle cx="44" cy="13" r="5" fill="#ffd166" stroke="rgba(255,255,255,.55)" stroke-width="1.2"/>'
                    . '<ellipse cx="32" cy="15" rx="16" ry="3.4" fill="rgba(255,255,255,.14)"/>'
                    . '<path d="M12 26 L32 18 L52 26 L52 28 L32 21 L12 28 Z" fill="#1c2a38"/>'
                    . '<rect x="14" y="28" width="36" height="24" rx="2" fill="url(#nxr'.$u.')" stroke="rgba(255,255,255,.4)" stroke-width="1.2"/>'
                    . '<rect x="27" y="28" width="10" height="24" fill="url(#nxrb'.$u.')"/>'
                    . '<circle cx="32" cy="38" r="2.6" fill="#2c1c00"/>'
                    . '<ellipse cx="22" cy="34" rx="5" ry="2.6" fill="rgba(255,255,255,.30)" transform="rotate(-16 22 34)"/>'
                    . '</svg>';

            case 'nave':
                return '<svg viewBox="0 0 68 52">'
                    . '<defs>'
                    . '<linearGradient id="nxn'.$u.'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6fbff"/><stop offset=".5" stop-color="#57d2f2"/><stop offset="1" stop-color="#0a4a68"/></linearGradient>'
                    . '<radialGradient id="nxe'.$u.'" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#b6f6ff"/><stop offset="1" stop-color="rgba(182,246,255,0)"/></radialGradient>'
                    . '</defs>'
                    . '<circle cx="56" cy="30" r="9" fill="url(#nxe'.$u.')"/>'
                    . '<path d="M6 34 L24 14 h12 L44 24 L58 20 L52 38 L20 40 Z" fill="url(#nxn'.$u.')"/>'
                    . '<path d="M24 14 h12 L44 24 L34 26 Z" fill="#0a4a68"/>'
                    . '<ellipse cx="32" cy="22" rx="5" ry="3" fill="#eafcff" transform="rotate(-8 32 22)"/>'
                    . '<path d="M10 35 L48 37" stroke="rgba(255,255,255,.4)" stroke-width="1.6"/>'
                    . '<circle cx="55" cy="30" r="3" fill="#fff"/>'
                    . '</svg>';

            case 'defensa':
                return '<svg viewBox="0 0 64 58">'
                    . '<defs>'
                    . '<linearGradient id="nxd'.$u.'" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a7f3d0"/><stop offset=".55" stop-color="#34d399"/><stop offset="1" stop-color="#065f46"/></linearGradient>'
                    . '<radialGradient id="nxde'.$u.'" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#a7f3d0"/><stop offset="1" stop-color="rgba(167,243,208,0)"/></radialGradient>'
                    . '</defs>'
                    . '<ellipse cx="52" cy="20" rx="7" ry="5" fill="url(#nxde'.$u.')"/>'
                    . '<path d="M30 32 L50 21" stroke="#2f4f63" stroke-width="6" stroke-linecap="round"/>'
                    . '<path d="M30 32 L50 21" stroke="#123247" stroke-width="2.4" stroke-linecap="round"/>'
                    . '<ellipse cx="32" cy="48" rx="18" ry="5" fill="#0c2033" stroke="rgba(255,255,255,.25)" stroke-width="1.2"/>'
                    . '<path d="M18 48 a14 14 0 0 1 28 0 Z" fill="url(#nxd'.$u.')" stroke="rgba(255,255,255,.5)" stroke-width="1.4"/>'
                    . '<ellipse cx="26" cy="38" rx="7" ry="3.4" fill="rgba(255,255,255,.35)" transform="rotate(-14 26 38)"/>'
                    . '<circle cx="50" cy="21" r="3" fill="#eafcff"/>'
                    . '</svg>';

            case 'misil':
                return '<svg viewBox="0 0 56 66">'
                    . '<defs>'
                    . '<linearGradient id="nxm'.$u.'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff9db0"/><stop offset=".5" stop-color="#f43f5e"/><stop offset="1" stop-color="#7a0c22"/></linearGradient>'
                    . '</defs>'
                    . '<path d="M14 18 L8 24 M42 18 L48 24 M28 2 v6" stroke="#fb7185" stroke-width="2.4" stroke-linecap="round"/>'
                    . '<rect x="22" y="10" width="12" height="40" rx="5" fill="url(#nxm'.$u.')" stroke="rgba(255,255,255,.5)" stroke-width="1.4"/>'
                    . '<rect x="20" y="6" width="16" height="7" rx="2.5" fill="#fecdd3"/>'
                    . '<rect x="25" y="20" width="6" height="18" rx="3" fill="rgba(255,255,255,.55)"/>'
                    . '<path d="M22 44 L10 56 L22 52 Z" fill="#fb7185"/>'
                    . '<path d="M34 44 L46 56 L34 52 Z" fill="#fb7185"/>'
                    . '<path d="M28 50 v8" stroke="#fecdd3" stroke-width="3" stroke-linecap="round"/>'
                    . '</svg>';

            case 'cofre_common':
                return $this->arteCofre3D($uid, '#5b7f9e', '#22384c', '#bfe9ff', '#57a8cc', 'rgba(125,211,252,.55)', 'rgba(125,211,252,0)');

            case 'cofre_rare':
                return $this->arteCofre3D($uid, '#4a3b8f', '#1c1436', '#c4b5fd', '#7c5cd6', 'rgba(192,132,252,.55)', 'rgba(192,132,252,0)');

            case 'cofre_legendary':
                return $this->arteCofre3D($uid, '#8a5c10', '#3d2a06', '#ffe9a8', '#d9a013', 'rgba(255,209,102,.6)', 'rgba(255,209,102,0)');

            case 'cofre_climate_minor':
                return $this->arteCofre3D($uid, '#5b7f9e', '#22384c', '#bfe9ff', '#57a8cc', 'rgba(125,211,252,.55)', 'rgba(125,211,252,0)', '#7ee9ff');

            case 'cofre_climate_major':
                return $this->arteCofre3D($uid, '#4a3b8f', '#1c1436', '#c4b5fd', '#7c5cd6', 'rgba(192,132,252,.55)', 'rgba(192,132,252,0)', '#c084fc');

            case 'cofre_climate_dominion':
                return $this->arteCofre3D($uid, '#8a5c10', '#3d2a06', '#ffe9a8', '#d9a013', 'rgba(255,209,102,.6)', 'rgba(255,209,102,0)', '#fb7185');

            case 'cofre':
                return $this->arteCofre3D($uid, '#a06a2c', '#5a3512', '#ffe9a8', '#d9a013', 'rgba(255,243,176,.6)', 'rgba(255,243,176,0)');

            case 'booster':
                return '<svg viewBox="0 0 56 66">'
                    . '<defs>'
                    . '<linearGradient id="nxbo'.$u.'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fde68a"/><stop offset=".5" stop-color="#f59e0b"/><stop offset="1" stop-color="#7c2d12"/></linearGradient>'
                    . '</defs>'
                    . '<circle cx="28" cy="30" r="16" fill="none" stroke="url(#nxbo'.$u.')" stroke-width="4"/>'
                    . '<circle cx="28" cy="30" r="3.5" fill="#fbbf24"/>'
                    . '<path d="M28 8 v9 M28 43 v9 M6 30 h9 M41 30 h9" stroke="#fbbf24" stroke-width="3.4" stroke-linecap="round"/>'
                    . '<path d="M31 12 L22 30 h6 L25 44 L34 26 h-6 Z" fill="#fff7ed"/>'
                    . '</svg>';
        }

        // Fallback: caja de suministros (mismo estilo que la Tienda de Guerra)
        return '<svg viewBox="0 0 56 66">'
            . '<defs>'
            . '<linearGradient id="nxf'.$u.'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7dd3fc"/><stop offset="1" stop-color="#0b5f86"/></linearGradient>'
            . '</defs>'
            . '<rect x="12" y="20" width="32" height="30" rx="3" fill="url(#nxf'.$u.')" stroke="rgba(255,255,255,.55)" stroke-width="1.5"/>'
            . '<path d="M10 20 L28 12 L46 20 L28 26 Z" fill="#eafcff"/>'
            . '<rect x="24" y="30" width="8" height="9" rx="1.5" fill="#0b5f86"/>'
            . '</svg>';
    }

    /**
     * Devuelve el texto de "info extra" según tipo.
     */
    private function buildInfoExtra($tipo, $itemId)
    {
        global $db;
        $prefix = $this->getPrefix();

        if ($tipo === 'booster') {
            $bRow = $db->selectSingle(
                "SELECT booster_value, booster_duration FROM `".$prefix."boosters` WHERE booster_id = :id;",
                [':id' => $itemId]
            );
            if ($bRow) {
                $valor  = (float)$bRow['booster_value'];
                $durTxt = $this->formatDuration((int)$bRow['booster_duration']);
                return '+'.$valor.'% durante '.$durTxt;
            }
            return '';
        }

        if ($tipo === 'cofre_common') {
            return 'Contenido aleatorio · Multiplicador x2';
        }
        if ($tipo === 'cofre_rare') {
            return 'Contenido aleatorio · Multiplicador x5';
        }
        if ($tipo === 'cofre_legendary') {
            return 'Contenido aleatorio · Multiplicador x7';
        }
        if ($tipo === 'cofre') {
            return 'Contenido aleatorio';
        }

        return '';
    }

    /**
     * v1.4 — Prepara las ofertas con doble riel.
     *
     * Añade el método de pago para calcular el precio final:
     *   - Si es CUP: precio normal (con descuento VIP aplicado)
     *   - Si es QVAPAY: precio * 2 (con descuento VIP aplicado)
     */
    private function prepareOffers($rawOffers, $isVip, $method)
    {
        $result = array();
        foreach ($rawOffers as $o) {
            $precioBase = (int)$o['precio_ntx'];

            // Detectar el multiplicador según el método
            $multiplier = ($method === 'QVAPAY') ? 2 : 1;

            // Precio final: primero VIP, luego multiplicador
            $precioFin = ShopHelper::getFinalPrice($precioBase, $isVip, $method);
            $descuento = ($precioBase * $multiplier) - $precioFin;

            $tipo      = (string)$o['tipo'];
            $itemId    = (int)$o['item_id'];
            $cantidad  = max(1, (int)$o['cantidad']);
            $tipoIcon  = ShopHelper::getTypeIcon($tipo);
            $tipoLabel = ShopHelper::getTypeLabel($tipo);

            $iconoAdmin = isset($o['icono']) ? (string)$o['icono'] : '';
            $iconoItem  = $this->buildIconoItem($tipo, $iconoAdmin);

            // v2.0 (WAR 3D) — arte de la tarjeta: si el admin definió icono propio
            // se muestra ese; si no, el SVG por código del tipo (estilo Tienda de Guerra)
            $arte3d = (!empty($iconoAdmin)) ? $iconoAdmin : $this->buildArte3D($tipo, $itemId, (int)$o['id']);

            $nombreReal = ShopHelper::getItemName($tipo, $itemId, '—');
            $infoExtra  = $this->buildInfoExtra($tipo, $itemId);
            $cantidadTxt = ($cantidad === 1) ? '1 unidad' : $cantidad.' unidades';

            // Expiración
            $expira       = (int)($o['expira'] ?? 0);
            $expiraEn     = (int)($o['expira_en'] ?? 0);
            $duracionDias = (int)($o['duracion_dias'] ?? 0);

            $esTemporal       = ($expira === 1 && $expiraEn > 0);
            $tiempoRestante   = $esTemporal ? ($expiraEn - TIMESTAMP) : 0;
            $tiempoTexto      = $esTemporal ? $this->formatCountdown(max(0, $tiempoRestante)) : '';
            $urgencia         = $esTemporal ? $this->getUrgencyState($tiempoRestante) : 'permanent';
            $expiraFecha      = $esTemporal ? date('d/m/Y H:i', $expiraEn) : '';

            $result[] = array(
                'id'             => (int)$o['id'],
                'nombre'         => (string)$o['nombre'],
                'nombre_real'    => $nombreReal,
                'descripcion'    => (string)$o['descripcion'],
                'tipo'           => $tipo,
                'tipo_icon'      => $tipoIcon,
                'tipo_label'     => $tipoLabel,
                'icono_item'     => $iconoItem,
                'arte3d'         => $arte3d,
                'cat'            => $this->getCatGroup($tipo),
                'es_cofre'       => (strpos($tipo, 'cofre') === 0),
                'cantidad'       => $cantidad,
                'cantidad_txt'   => $cantidadTxt,

                // Precios con multiplicador
                'precio_base'    => $precioBase * $multiplier,
                'precio_final'   => $precioFin,
                'descuento'      => max(0, $descuento),
                'popular'        => (int)$o['popular'],
                'tiene_desc'     => !empty($o['descripcion']),
                'muestra_desc'   => $isVip && $descuento > 0,
                'info_extra'     => $infoExtra,

                // Expiración
                'es_temporal'    => $esTemporal,
                'expira'         => $expira,
                'expira_en'      => $expiraEn,
                'expira_fecha'   => $expiraFecha,
                'duracion_dias'  => $duracionDias,
                'tiempo_restante'=> max(0, $tiempoRestante),
                'tiempo_texto'   => $tiempoTexto,
                'urgencia'       => $urgencia,
            );
        }
        return $result;
    }

    public function show()
    {
        global $USER, $LNG;

        $userId  = isset($USER['id']) ? (int)$USER['id'] : 0;
        $message = '';
        $msgType = 'info';

        // ============================================
        // PROCESAR COMPRA
        // ============================================
        if (isset($_POST['action']) && $_POST['action'] === 'buy') {
            $itemId = isset($_POST['item_id']) ? (int)$_POST['item_id'] : 0;

            if ($itemId <= 0) {
                $message = ' Oferta no válida.';
                $msgType = 'error';
            } else {
                $result  = ShopHelper::buy($userId, $itemId);
                $message = $result['msg'];
                $msgType = $result['ok'] ? 'success' : 'error';
            }
        }

        // ============================================
        // DETECTAR MÉTODO Y MONEDA
        // ============================================
        $method  = ShopHelper::getPlayerMethod($userId);
        $moneda  = ShopHelper::getCurrencyLabel($method);
        $isInternational = ($method === 'QVAPAY');

        // ============================================
        // CARGAR DATOS PARA LA VISTA
        // ============================================
        $isVip    = ShopHelper::isVip($userId);
        $saldo    = ShopHelper::getBalance($userId);
        $raw      = ShopHelper::getOffers();
        $hasOffer = count($raw) > 0;

        // Pasar el método a prepareOffers
        $offers = $this->prepareOffers($raw, $isVip, $method);

        $temporalesCount = 0;
        foreach ($offers as $of) {
            if (!empty($of['es_temporal'])) $temporalesCount++;
        }

        // v2.0 (WAR 3D) — categorías presentes (chips del filtro de la estantería)
        $catLabels = array(
            'recursos'  => 'Recursos',
            'naves'     => 'Naves',
            'defensas'  => 'Defensas',
            'misiles'   => 'Misiles',
            'cofres'    => 'Cofres',
            'boosters'  => 'Potenciadores',
            'otros'     => 'Otros',
        );
        $cats = array();
        foreach ($offers as $of) {
            $k = $of['cat'];
            if (!isset($cats[$k])) {
                $cats[$k] = array('key' => $k, 'label' => isset($catLabels[$k]) ? $catLabels[$k] : ucfirst($k));
            }
        }
        $cats = array_values($cats);

        $vipDiscountPct = (int)(ShopHelper::VIP_DISCOUNT * 100);

        $this->assign(array(
            'is_vip'            => $isVip,
            'vip_discount_pct'  => $vipDiscountPct,

            // Doble riel
            'metodo_retiro'     => $method,
            'moneda'            => $moneda,          // 'NTX-20' o 'UNTX-20'
            'es_internacional'  => $isInternational, // true/false

            'saldo'             => $saldo,
            'has_offer'         => $hasOffer,
            'offers'            => $offers,
            'offers_count'      => count($offers),
            'temporales_count'  => $temporalesCount,
            'has_temporales'    => ($temporalesCount > 0),
            'has_cofres'        => in_array('cofres', array_column($cats, 'key')),
            'cats'              => $cats,
            'message'           => $message,
            'msgType'           => $msgType,

            // Título dinámico
            'pageTitle'         => 'Tienda ' . $moneda,
            'shop_url'          => 'game.php?page=shop',
        ));

        $this->display('page.shop.default.tpl');
    }
}