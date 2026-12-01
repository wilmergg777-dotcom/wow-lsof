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

		$postBody = http_build_query($postData);

		// Transporte 1: cURL (preferido)
		$ch = curl_init('https://challenges.cloudflare.com/turnstile/v0/siteverify');
		curl_setopt_array($ch, array(
			CURLOPT_POST           => true,
			CURLOPT_POSTFIELDS     => $postBody,
			CURLOPT_RETURNTRANSFER => true,
			CURLOPT_TIMEOUT        => 10,
			CURLOPT_SSL_VERIFYPEER => true,
		));

		$response = curl_exec($ch);
		$curlErr  = curl_error($ch);
		curl_close($ch);

		if ($response === false) {
			// ✅ FIX v2.4.14: si el VPS no puede contactar con Cloudflare por
			// cURL (certificados CA anticuados, red bloqueada...), probamos
			// con file_get_contents antes de rendirnos. Sigue validando por
			// HTTPS y rechazando si no hay respuesta (no hay bypass).
			error_log('[AstroIO][Turnstile][Login] cURL error: ' . $curlErr . ' — probando fallback file_get_contents');
			$context  = stream_context_create(array(
				'http' => array(
					'method'  => 'POST',
					'header'  => "Content-Type: application/x-www-form-urlencoded\r\n",
					'content' => $postBody,
					'timeout' => 10,
				),
				'ssl'  => array(
					'verify_peer' => true,
				),
			));
			$response = @file_get_contents('https://challenges.cloudflare.com/turnstile/v0/siteverify', false, $context);
			if ($response === false) {
				error_log('[AstroIO][Turnstile][Login] Fallback file_get_contents falló: Cloudflare inalcanzable desde el VPS');
				return false;
			}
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

		// ✅ FIX v3.0: Validar Turnstile SOLO SI está activado en el Panel de Administración.
		if ($config->capaktiv == 1) {
			$turnstileToken = HTTP::_GP('cf-turnstile-response', '');
			$remoteIp       = Session::getClientIp();

			if (!$this->validateTurnstile($turnstileToken, $config->capprivate, $remoteIp)) {
				// ✅ FIX v2.4.14: fallo del captcha → código 5 (mensaje propio).
				// Antes redirigía con code=1 y el jugador veía 'Usuario/
				// Contraseña incorrectos' aunque su contraseña fuera buena.
				HTTP::redirectTo('index.php?code=5');
			}
		}

		$username = HTTP::_GP('username', '', UTF8_SUPPORT);
		$password = HTTP::_GP('password', '', true);

		// ✅ FIX v2.5: Buscamos también el authlevel para saber si es admin
		$sql = "SELECT id, password, authlevel FROM %%USERS%% WHERE universe = :universe AND username = :username;";
		$loginData = $db->selectSingle($sql, array(
			':universe'	=> Universe::current(),
			':username'	=> $username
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
					':hashedPassword'	=> $hashedPassword,
					':loginID'			=> $loginData['id']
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
		$session	= Session::create();
		$session->userId		= (int) $loginData['id'];
		$session->adminAccess	= 0;
		$session->save();

		HTTP::redirectTo('game.php');	
	}
}