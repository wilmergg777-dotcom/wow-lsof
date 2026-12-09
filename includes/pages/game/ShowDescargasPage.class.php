<?php
/**
 * ShowDescargasPage — Página de descargas DENTRO del juego
 * AstroIO v2.4.11
 *
 * URL: game.php?page=descargas
 *
 * Muestra al jugador los enlaces oficiales para descargar:
 *   - APK para Android (AstroIO.apk)
 *   - Launcher para Windows — Setup recomendado + portable
 *     (AstroIO-Setup-Windows.exe / AstroIO-Launcher-windows.exe)
 *   - Launcher para Linux + el script instalar-linux.sh
 *     (AstroIO-Launcher-linux / instalar-linux.sh)
 *
 * La versión de la APK y de los launchers se lee DIRECTO de
 *    apk/version.json (igual que la página de descargas del login,
 *    ShowDownloadsPage: las dos trabajan a la par). El workflow de
 *    GitHub Actions genera ese archivo con versiones, URLs y
 *    SHA-256 correctos en cada compilación, así que esta página
 *    SIEMPRE muestra lo publicado sin tocar código.
 *    Si el archivo no existe (servidor sin la carpeta apk/), se usan
 *    los valores de respaldo definidos más abajo.
 *
 * Además:
 *   - Detecta el dispositivo del jugador (Android / Windows / Linux) para
 *     resaltar la tarjeta de descarga que le corresponde.
 *   - Muestra el tamaño real de cada archivo si está en el servidor.
 */

if (!defined('MODE')) die('Hacking attempt');

class ShowDescargasPage extends AbstractGamePage
{
        // Sin módulo asociado: siempre disponible para todos los jugadores
        public static $requireModule = 0;

        // v7.21 — ¿existe el fichero en el servidor con ese nombre exacto?
        private static function _fileOk($ruta)
        {
                $abs = ROOT_PATH . $ruta;
                return (file_exists($abs) && is_file($abs) && filesize($abs) > 0) ? 1 : 0;
        }

        // Valores de respaldo si el servidor no tiene apk/version.json
        private static $DEFAULTS = array(
                'apkVersion'   => '2.4.4',
                'apkUrl'       => 'https://astroio.duckdns.org/apk/AstroIO.apk',
                'winVersion'   => '2.4.11',
                'setupUrl'     => 'https://astroio.duckdns.org/launcher/AstroIO-Setup-Windows',
                'winUrl'       => 'https://astroio.duckdns.org/launcher/AstroIO-Launcher-windows',
                'linuxVersion' => '2.4.11',
                'linuxUrl'     => 'https://astroio.duckdns.org/launcher/AstroIO-Launcher-linux',
        );

        public function __construct()
        {
                parent::__construct();
                // BORRADA LA LÍNEA $this->setWindow('normal'); 
        // para que herede el menú de la izquierda y la barra de recursos
        }

        public function show()
        {
                // ─────────────────────────────────────────────────────────
                // 1) Leer apk/version.json de la raíz del dominio
                // ─────────────────────────────────────────────────────────
                $data = array(
                        'apkVersion'   => self::$DEFAULTS['apkVersion'],
                        'apkUrl'       => self::$DEFAULTS['apkUrl'],
                        'winVersion'   => self::$DEFAULTS['winVersion'],
                        'setupUrl'     => self::$DEFAULTS['setupUrl'],
                        'winUrl'       => self::$DEFAULTS['winUrl'],
                        'linuxVersion' => self::$DEFAULTS['linuxVersion'],
                        'linuxUrl'     => self::$DEFAULTS['linuxUrl'],
                );

                $jsonFile = ROOT_PATH.'apk/version.json';
                if (is_file($jsonFile)) {
                        $json = json_decode((string) @file_get_contents($jsonFile), true);
                        if (is_array($json)) {
                                // Versión y URL de la APK (bloque principal del JSON)
                                if (!empty($json['versionName'])) {
                                        $data['apkVersion'] = (string) $json['versionName'];
                                }
                                if (!empty($json['url'])) {
                                        $data['apkUrl'] = (string) $json['url'];
                                }
                                // Versión de los launchers (bloque "launcher", INDEPENDIENTE
                                // de la APK: Windows y Linux van siempre a la par)
                                if (!empty($json['launcher']['versionName'])) {
                                        $data['winVersion']   = (string) $json['launcher']['versionName'];
                                        $data['linuxVersion'] = (string) $json['launcher']['versionName'];
                                }
                                // Setup recomendado en Windows (instalador completo)
                                if (!empty($json['launcher']['windowsInstaller']['url'])) {
                                        $data['setupUrl'] = (string) $json['launcher']['windowsInstaller']['url'];
                                }
                                // Launcher portable de Windows (sin instalar)
                                if (!empty($json['launcher']['windows']['url'])) {
                                        $data['winUrl'] = (string) $json['launcher']['windows']['url'];
                                }
                                // Launcher Linux
                                if (!empty($json['launcher']['linux']['url'])) {
                                        $data['linuxUrl'] = (string) $json['launcher']['linux']['url'];
                                }
                        }
                }

                // instalar-linux.sh vive en la MISMA carpeta del servidor que el
                // launcher Linux: se deriva de su URL (no está en version.json).
                // FIX: Cambiado el delimitador de '#' a '~' para evitar el error
                // "Unknown modifier ']'" causado por el '#' dentro de [?#].
                $data['linuxShUrl'] = preg_replace(
                        '~/AstroIO-Launcher-linux([?#].*)?$~',
                        '/instalar-linux.sh',
                        $data['linuxUrl']
                );

                // ─────────────────────────────────────────────────────────
                // 1b) ASTROIO v7.18 — APK BETA (ProyectX): sección NUEVA de la
                //     página de descargas. Lee ProyectX/apk/version.json del
                //     MISMO servidor (la beta se auto-actualiza desde ahí);
                //     si el archivo todavía no existe se usan los respaldos.
                //     NO toca la APK oficial de arriba: cada una con su JSON.
                // ─────────────────────────────────────────────────────────
                $data['betaVersion'] = '2.4.8';
                $data['betaCode']    = '10';
                $data['betaUrl']     = 'apk/AstroIO-beta.apk'; // v7.21: la beta vive en apk/ con nombre fijo
                $betaJsonFile = ROOT_PATH.'ProyectX/apk/version.json';
                if (is_file($betaJsonFile)) {
                        $bjson = json_decode((string) @file_get_contents($betaJsonFile), true);
                        if (is_array($bjson)) {
                                if (!empty($bjson['versionName'])) {
                                        $data['betaVersion'] = (string) $bjson['versionName'];
                                }
                                if (!empty($bjson['versionCode'])) {
                                        $data['betaCode'] = (string) $bjson['versionCode'];
                                }
                                if (!empty($bjson['url'])) {
                                        $data['betaUrl'] = (string) $bjson['url'];
                                }
                        }
                }
                // Tamaño real de la beta si está en el servidor
                $data['betaSize'] = self::fileSizeMB(ROOT_PATH.'ProyectX/apk/AstroIO-beta.apk');

                // ─────────────────────────────────────────────────────────
                // 2) Tamaño real de cada archivo si está en el servidor
                // ─────────────────────────────────────────────────────────
                $data['apkSize']     = self::fileSizeMB(ROOT_PATH.'apk/AstroIO.apk');
                $data['setupSize']   = self::fileSizeMB(ROOT_PATH.'launcher/AstroIO-Setup-Windows.exe');
                $data['winSize']     = self::fileSizeMB(ROOT_PATH.'launcher/AstroIO-Launcher-windows.exe');
                $data['linuxSize']   = self::fileSizeMB(ROOT_PATH.'launcher/AstroIO-Launcher-linux');
                $data['linuxShSize'] = self::fileSizeKB(ROOT_PATH.'launcher/instalar-linux.sh');

                // ─────────────────────────────────────────────────────────
                // 3) Detectar el dispositivo del jugador (User-Agent)
                // ─────────────────────────────────────────────────────────
                $ua = isset($_SERVER['HTTP_USER_AGENT']) ? $_SERVER['HTTP_USER_AGENT'] : '';
                if (stripos($ua, 'android') !== false) {
                        $data['device'] = 'android';
                } elseif (stripos($ua, 'windows') !== false) {
                        $data['device'] = 'windows';
                } elseif (stripos($ua, 'linux') !== false && stripos($ua, 'android') === false) {
                        $data['device'] = 'linux';
                } else {
                        $data['device'] = 'otro';
                }

                // ─────────────────────────────────────────────────────────
                // 4) Variables del juego (barra superior y menú)
                //    Sin esto, Smarty lanza "Undefined array key".
                // ─────────────────────────────────────────────────────────
                $data['username']  = isset($this->user['username'])  ? $this->user['username']  : '';
                $data['userid']    = isset($this->user['id'])        ? $this->user['id']        : 0;
                $data['authlevel'] = isset($this->user['authlevel']) ? $this->user['authlevel'] : 0;

                // Contadores de la barra de navegación (en línea / total)
                $data['onlineCount'] = 0;
                $data['totalCount']  = 0;
                if (isset($this->db)) {
                        try {
                                $rows = $this->db->select(
                                        "SELECT COUNT(*) as total FROM %%USERS%% WHERE `onlinetime` > :time",
                                        array(':time' => time() - 900)
                                );
                                if (is_array($rows) && !empty($rows)) {
                                        $data['onlineCount'] = (int) ($rows[0]['total'] ?? 0);
                                }

                                $rows2 = $this->db->select(
                                        "SELECT COUNT(*) as total FROM %%USERS%%"
                                );
                                if (is_array($rows2) && !empty($rows2)) {
                                        $data['totalCount'] = (int) ($rows2[0]['total'] ?? 0);
                                }
                        } catch (\Throwable $e) {
                                // Silencioso: si falla, dejamos 0 y la página carga igual
                        }
                }

                // Hora del servidor (muchos navigation.tpl la muestran)
                $data['serverTime'] = date('H:i:s');

                // Nombre de la alianza del jugador
                $data['allyName'] = '';
                if (isset($this->user['ally_id']) && (int) $this->user['ally_id'] > 0 && isset($this->db)) {
                        try {
                                $ally = $this->db->select(
                                        "SELECT `ally_name` FROM %%ALLIANCE%% WHERE `id` = :id LIMIT 1",
                                        array(':id' => (int) $this->user['ally_id'])
                                );
                                if (is_array($ally) && !empty($ally)) {
                                        $data['allyName'] = (string) ($ally[0]['ally_name'] ?? '');
                                }
                        } catch (\Throwable $e) {
                                $data['allyName'] = '';
                        }
                }

                // Recursos y datos del planeta actual
                if (isset($this->planet) && is_array($this->planet)) {
                        $data['metal']      = isset($this->planet['metal'])      ? $this->planet['metal']      : 0;
                        $data['crystal']    = isset($this->planet['crystal'])    ? $this->planet['crystal']    : 0;
                        $data['deuterium']  = isset($this->planet['deuterium'])  ? $this->planet['deuterium']  : 0;
                        $data['energy']     = isset($this->planet['energy'])     ? $this->planet['energy']     : 0;
                        $data['planetname'] = isset($this->planet['name'])       ? $this->planet['name']       : '';
                        $data['planetid']   = isset($this->planet['id'])         ? $this->planet['id']         : 0;
                } else {
                        $data['metal']      = 0;
                        $data['crystal']    = 0;
                        $data['deuterium']  = 0;
                        $data['energy']     = 0;
                        $data['planetname'] = '';
                        $data['planetid']   = 0;
                }

                // Materia oscura, rango y puntos del usuario
                $data['darkmatter'] = isset($this->user['darkmatter']) ? $this->user['darkmatter'] : 0;
                $data['rank']       = isset($this->user['rank'])       ? $this->user['rank']       : 0;
                $data['points']     = isset($this->user['points'])     ? $this->user['points']     : 0;

                /* ASTROIO v7.21 — los botones SOLO salen si el fichero existe
                 * en el servidor con el nombre exacto acordado. Si falta,
                 * la plantilla muestra "En estos momentos no hay versión
                 * disponible" en lugar de un enlace roto. */
                $data['dl_ok_apk']    = self::_fileOk('apk/AstroIO.apk');
                $data['dl_ok_setup']  = self::_fileOk('launcher/AstroIO-Setup-Windows');
                $data['dl_ok_win']    = self::_fileOk('launcher/AstroIO-Launcher-windows');
                $data['dl_ok_linux']  = self::_fileOk('launcher/AstroIO-Launcher-linux');
                $data['dl_ok_linuxSh'] = self::_fileOk('launcher/instalar-linux.sh');
                $data['dl_ok_beta']   = self::_fileOk('apk/AstroIO-beta.apk');

                $this->assign($data);
                $this->display('page.descargas.default.tpl');
        }

        /**
         * Devuelve el tamaño del archivo en MB (texto), o '' si no existe.
         */
        private static function fileSizeMB($path)
        {
                if (!is_file($path)) {
                        return '';
                }
                $bytes = (int) filesize($path);
                if ($bytes <= 0) {
                        return '';
                }
                return round($bytes / 1048576, 1).' MB';
        }

        /**
         * Devuelve el tamaño del archivo en KB (texto), o '' si no existe.
         */
        private static function fileSizeKB($path)
        {
                if (!is_file($path)) {
                        return '';
                }
                $bytes = (int) filesize($path);
                if ($bytes <= 0) {
                        return '';
                }
                return round($bytes / 1024, 0).' KB';
        }
}