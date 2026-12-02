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
 * ✅ AstroIO v5.7 (LECTURA DINÁMICA DE VERSIÓN):
 *    - Lee la versión desde CHANGES.md y la envía al footer.
 * ✅ AstroIO v5.8 (FIX PHP 8.2):
 *    - Protegido acceso a $config->capaktiv y demás claves con ?? 
 *    - Asignadas variables 'capaktiv' y 'cappublic' al template para evitar
 *      "Undefined array key" en plantillas que las referencian directamente.
 */

abstract class AbstractLoginPage
{

        /**
         * reference of the template object
         * @var template
         */
        protected $tplObj = null;
        protected $window;
        public $defaultWindow = 'normal';
        
        protected function __construct() {
                
                if(!AJAX_REQUEST)
                {
                        $this->setWindow($this->defaultWindow);
                        $this->initTemplate();
                } else {
                        $this->setWindow('ajax');
                }
        }

        protected function getUniverseSelector()
        {
                $universeSelect = array();
                foreach(Universe::availableUniverses() as $uniId)
                {
                        $universeSelect[$uniId] = Config::get($uniId)->uni_name;
                }

                return $universeSelect;
        }

        protected function initTemplate()
        {
                if(isset($this->tplObj))
                        return true;
                        
                $this->tplObj   = new template;
                list($tplDir)   = $this->tplObj->getTemplateDir();
                $this->tplObj->setTemplateDir($tplDir.'login/');
                return true;
        }
        
        protected function setWindow($window) {
                $this->window   = $window;
        }
                
        protected function getWindow() {
                return $this->window;
        }
        
        protected function getQueryString() {
                $queryString    = array();
                $page                   = HTTP::_GP('page', '');
                
                if(!empty($page)) {
                        $queryString['page']    = $page;
                }
                
                $mode                   = HTTP::_GP('mode', '');
                if(!empty($mode)) {
                        $queryString['mode']    = $mode;
                }
                
                return http_build_query($queryString);
        }
        
        protected function getPageData() 
    {           
                global $LNG;

                $config = Config::get();

                // ✅ FIX v5.6 — PHP 8.2: definir 'page' siempre, con fallback a 'index'
                $page = HTTP::_GP('page', '');
                if ($page === '') {
                        $page = 'index';
                }

                // ✅ NUEVO v5.7 — Leer la versión desde CHANGES.md
                $gameVersion = '2.0.git'; // Fallback por si el archivo no existe o falla
                $changesFile = ROOT_PATH . 'CHANGES.md'; 
                
                if (file_exists($changesFile)) {
                        $fileContent = file_get_contents($changesFile);
                        // Busca la primera línea que diga "### AstroIO... v2.4.0"
                        if (preg_match('/###\s*AstroIO.*?v([0-9\.]+)/i', $fileContent, $matches)) {
                                $gameVersion = $matches[1];
                        }
                }

                // ✅ FIX v5.8 — PHP 8.2: blindar acceso a claves de $config con ??
                $capaktiv  = $config->capaktiv  ?? 0;
                $cappublic = $config->cappublic ?? '';
                $version   = $config->VERSION   ?? '';

                // ✅ v2.4.28 — Tipo de captcha (Turnstile o imagen propia).
                //    El token cifrado en la URL de la v2.4.14 queda ELIMINADO: el
                //    captcha de imagen ahora guarda el código en la SESIÓN del juego
                //    (captcha.php genera + guarda; el controlador valida y consume).
                $captipo = (isset($config->captipo) && $config->captipo === 'imagen') ? 'imagen' : 'turnstile';

        $this->tplObj->assign_vars(array(
                        // ✅ FIX v5.6 — variable que faltaba y rompía el template en PHP 8.2
                        'page'                                  => $page,
                        // ✅ NUEVO v5.7 — Versión dinámica para el footer
                        'gameVersion'           => $gameVersion,
                        'recaptchaEnable'               => $capaktiv,
                        'recaptchaPublicKey'    => $cappublic,
                        // ✅ FIX v5.8 — claves directas por si la plantilla las usa sin prefijo
                        'capaktiv'                              => $capaktiv,
                        'cappublic'                             => $cappublic,
                        // ✅ v2.4.28 — datos del captcha configurable
                        'captipo'                                       => $captipo,
                        'gameName'                              => $config->game_name     ?? '',
                        'facebookEnable'                => $config->fb_on         ?? 0,
                        'fb_key'                                => $config->fb_apikey     ?? '',
                        'discordEnable'                 => $config->discord_on    ?? 0,
                        'discord_apikey'                => $config->discord_apikey ?? '',
                        'mailEnable'                    => $config->mail_active   ?? 0,
                        'reg_close'                             => $config->reg_closed    ?? 0,
                        // ✅ v5.5: ELIMINADO 'referralEnable' => $config->ref_active
                        'analyticsEnable'               => $config->ga_active     ?? 0,
                        'analyticsUID'                  => $config->ga_key        ?? '',
                        'lang'                                  => $LNG->getLanguage(),
                        'UNI'                                   => Universe::current(),
                        'VERSION'                               => $version,
                        'REV'                                   => substr($version, -4),
                        'languages'                             => Language::getAllowedLangs(false),
                ));
        }
        
        protected function printMessage($message, $redirectButtons = null, $redirect = null, $fullSide = true)
        {
                // ✅ FIX v2.9 — Blindaje contra argumentos en orden equivocado
                if (is_bool($redirectButtons)) {
                        $fullSide        = $redirectButtons;
                        $redirectButtons = null;
                }

                if (!is_array($redirectButtons)) {
                        $redirectButtons = null;
                }

                $this->assign(array(
                        'message'                       => $message,
                        'redirectButtons'       => $redirectButtons,
                ));
                
                if(isset($redirect)) {
                        $this->tplObj->gotoside($redirect[0], $redirect[1]);
                }
                
                if(!$fullSide) {
                        $this->setWindow('popup');
                }
                
                $this->display('error.default.tpl');
        }
        
        protected function save() {
                
        }

        protected function assign($array, $nocache = true) {
                $this->tplObj->assign_vars($array, $nocache);
        }
        
        protected function display($file) {
                global $LNG;
                
                $this->save();
                
                if($this->getWindow() !== 'ajax') {
                        $this->getPageData();
                }

                if (UNIS_WILDCAST) {
                        $hostParts = explode('.', HTTP_HOST);
                        if (preg_match('/uni[0-9]+/', $hostParts[0])) {
                                array_shift($hostParts);
                        }
                        $host = implode('.', $hostParts);
                        $basePath = PROTOCOL.$host.HTTP_BASE;
                } else {
                        $basePath = PROTOCOL.HTTP_HOST.HTTP_BASE;
                }
                
                $this->assign(array(
            'lang'                      => $LNG->getLanguage(),
                        'bodyclass'                     => $this->getWindow(),
                        'basepath'                      => $basePath,
                        'isMultiUniverse'       => count(Universe::availableUniverses()) > 1,
                        'unisWildcast'          => UNIS_WILDCAST,
                ));

                $this->assign(array(
                        'LNG'                   => $LNG,
                ), false);
                
                $this->tplObj->display('extends:layout.'.$this->getWindow().'.tpl|'.$file);
                exit;
        }
        
        protected function sendJSON($data) {
                $this->save();
                echo json_encode($data);
                exit;
        }
        
        protected function redirectTo($url) {
                $this->save();
                HTTP::redirectTo($url);
                exit;
        }
        
        protected function redirectPost($url, $postFields) {
                $this->save();
                $this->tplObj->assign_vars(array(
            'url'               => $url,
                        'postFields'    => $postFields,
                ));
                
                $this->display('info.redirectPost.tpl');
        }
}