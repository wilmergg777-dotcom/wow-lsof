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
 * ✅ FIX AstroIO v2.5:
 *   - El bloqueo por servidor cerrado AHORA respeta a los administradores.
 *   - Primero valida credenciales, luego comprueba authlevel.
 *
 * ✅ FIX AstroIO v3.0 (Cloudflare Turnstile Configurable):
 *   - Eliminada la constante de clave secreta del código.
 *   - Ahora lee la clave secreta ($config->capprivate) y el estado ($config->capaktiv)
 *     directamente desde el Panel de Administración.
 *   - Si está desactivado en el panel, el login funciona normal sin pedir captcha.
 *
 * ✅ FIX AstroIO v2.4.28 (Captcha de imagen por SESIÓN + errores separados):
 *   - El captcha de imagen vuelve a usar la SESIÓN del juego (fin del
 *     token cifrado en la URL). CAUSA DEL BUG v2.4.27: el modo LOGIN no
 *     inicia la sesión PHP (common.php solo la arranca en INGAME/ADMIN/
 *     CRON) → aquí se inicia con Session::init() + session_start() antes
 *     de validar. Sin eso el código correcto fallaba siempre.
 *   - El fallo de CUALQUIER captcha redirige a index.php?code=5
 *     ("Código captcha incorrecto!") y NO al code=1
 *     ("Incorrecto Usuario/Contraseña!", solo para credenciales mal).
 */

class ShowLoginPage extends AbstractLoginPage
{
        public static $requireModule = 0;

        function __construct() 
        {
                parent::__construct();
        }
        
        /**
         * Valida un token de Cloudflare Turnstile contra la API oficial.
         *
         * @param string      $token     Valor de cf-turnstile-response enviado por el widget.
         * @param string      $secret    Secret Key de Cloudflare (leída del panel).
         * @param string|null $remoteIp  IP del cliente (opcional pero recomendado).
         * @return bool                  true si Cloudflare confirma que el token es válido.
         */
        private function validateTurnstile($token, $secret, $remoteIp = null)
        {
                if (empty($token) || empty($secret)) {
                        return false;
                }

                $postData = array(
                        'secret'   => $secret,
                        'response' => $token,
                );

                if (!empty($remoteIp)) {
                        $postData['remoteip'] = $remoteIp;
                }

                $ch = curl_init('https://challenges.cloudflare.com/turnstile/v0/siteverify');
                curl_setopt_array($ch, array(
                        CURLOPT_POST           => true,
                        CURLOPT_POSTFIELDS     => http_build_query($postData),
                        CURLOPT_RETURNTRANSFER => true,
                        CURLOPT_TIMEOUT        => 10,
                        CURLOPT_SSL_VERIFYPEER => true,
                ));

                $response = curl_exec($ch);
                $curlErr  = curl_error($ch);
                curl_close($ch);

                if ($response === false) {
                        // No se pudo contactar con Cloudflare: por seguridad, rechazamos.
                        error_log('[AstroIO][Turnstile] cURL error: ' . $curlErr);
                        return false;
                }

                $result = json_decode($response, true);
                if (!is_array($result) || empty($result['success'])) {
                        error_log('[AstroIO][Turnstile] Fallo de validación: ' . $response);
                        return false;
                }

                return true;
        }

        function show() 
        {
                if (empty($_POST)) {
                        HTTP::redirectTo('index.php');  
                }

                global $LNG;

                $db = Database::get();
                
                // ✅ Cargamos la configuración del juego para leer el estado del panel de admin
                $config = Config::get();

                // ✅ FIX v2.4.28: Validar el captcha activado en el Panel de Administración.
                //    Dos tipos posibles ($config->captipo):
                //      - 'turnstile' → Cloudflare Turnstile (comportamiento clásico).
                //      - 'imagen'    → Captcha de imagen propio del juego (GD, por sesión).
                //    En ambos casos el fallo del captcha redirige con code=5
                //    ("Código captcha incorrecto") para NO confundirlo con el error
                //    de usuario/contraseña (code=1).
                if ($config->capaktiv == 1) {
                        $captchaTipo = isset($config->captipo) ? $config->captipo : 'turnstile';

                        if ($captchaTipo === 'imagen') {
                                // OJO: en modo LOGIN el juego NO inicia la sesión PHP
                                // (common.php solo la arranca en INGAME/ADMIN/CRON).
                                // Sin session_start aquí, $_SESSION estaría vacía y el
                                // captcha fallaría SIEMPRE aunque se escriba bien.
                                Session::init();
                                @session_start();

                                require_once ROOT_PATH.'includes/classes/CaptchaImageHelper.class.php';
                                $captchaCode = HTTP::_GP('captcha_code', '');

                                if (!CaptchaImageHelper::verify($captchaCode)) {
                                        HTTP::redirectTo('index.php?code=5');
                                }
                        } else {
                                $turnstileToken = HTTP::_GP('cf-turnstile-response', '');
                                $remoteIp       = isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : null;
                                if (!$this->validateTurnstile($turnstileToken, $config->capprivate, $remoteIp)) {
                                        // Fallo del Turnstile TAMBIÉN es fallo de captcha (code=5).
                                        HTTP::redirectTo('index.php?code=5');
                                }
                        }
                }

                $username = HTTP::_GP('username', '', UTF8_SUPPORT);
                $password = HTTP::_GP('password', '', true);

                // ✅ FIX v2.5: Buscamos también el authlevel para saber si es admin
                $sql = "SELECT id, password, authlevel FROM %%USERS%% WHERE universe = :universe AND username = :username;";
                $loginData = $db->selectSingle($sql, array(
                        ':universe'     => Universe::current(),
                        ':username'     => $username
                ));

                if (empty($loginData))
                {
                        HTTP::redirectTo('index.php?code=1');
                }

                // ✅ Validar contraseña
                $hashedPassword = PlayerUtil::cryptPassword($password);
                if($loginData['password'] != $hashedPassword)
                {
                        // Fallback pre 1.7
                        if($loginData['password'] == md5($password)) {
                                $sql = "UPDATE %%USERS%% SET password = :hashedPassword WHERE id = :loginID;";
                                $db->update($sql, array(
                                        ':hashedPassword'       => $hashedPassword,
                                        ':loginID'                      => $loginData['id']
                                ));
                        } else {
                                HTTP::redirectTo('index.php?code=1');   
                        }
                }

                // ✅ FIX v2.5: Si el servidor está cerrado y el usuario NO es admin → bloquear.
                // Los admins (authlevel > 0) pueden entrar para desactivar el cierre.
                if($config->game_disable == 1 && $loginData['authlevel'] == AUTH_USR) {
                        $message = $LNG['sys_closed_game'];
                        if(!empty($config->close_reason)) {
                                $message .= '<br><br>' . $config->close_reason;
                        }
                        $this->printMessage($message, array(array(
                                'label' => $LNG['registerBack'],
                                'url'   => 'index.php',
                        )));
                        return;
                }

                // ✅ Crear sesión y redirigir
                $session        = Session::create();
                $session->userId                = (int) $loginData['id'];
                $session->adminAccess   = 0;
                $session->save();

                HTTP::redirectTo('game.php');   
        }
}