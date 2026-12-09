<?php

class ShowDownloadsPage extends AbstractLoginPage
{
        public function __construct()
        {
                parent::__construct();
                $this->setWindow('normal'); // Usa 'normal' para que tenga el fondo y el menú
        }

        public function show()
        {
                /* ============================================================
                 * ASTROIO v2.4.18 — REGLA DE RUTAS FIJAS DE DESCARGA
                 * ------------------------------------------------------------
                 * apk/AstroIO.apk                    → la app Android
                 * launcher/AstroIO-Launcher-windows  → launcher Windows
                 * launcher/AstroIO-Setup-Windows     → instalador Windows
                 * launcher/AstroIO-Launcher-linux    → launcher Linux
                 * launcher/instalar-linux.sh         → script instalación Linux
                 *
                 * Se suben a mano SIEMPRE con esos nombres; al salir una
                 * versión nueva se reemplaza el fichero y los enlaces de
                 * esta página siguen funcionando igual. Si un fichero no
                 * está en su ruta, la tarjeta muestra
                 * "No disponible por el momento" (no un enlace roto).
                 * ============================================================ */
                $files = array(
                        'dl_ok_apk'      => ROOT_PATH.'apk/AstroIO.apk',
                        'dl_ok_win'      => ROOT_PATH.'launcher/AstroIO-Launcher-windows',
                        'dl_ok_winSetup' => ROOT_PATH.'launcher/AstroIO-Setup-Windows',
                        'dl_ok_linux'    => ROOT_PATH.'launcher/AstroIO-Launcher-linux',
                        'dl_ok_linuxSh'  => ROOT_PATH.'launcher/instalar-linux.sh',
                );

                $disponibles = array();
                foreach ($files as $var => $abs) {
                        $disponibles[$var] = (file_exists($abs) && is_file($abs) && filesize($abs) > 0) ? 1 : 0;
                }

                /* ASTROIO v2.4.19 — versión mostrada en las tarjetas, leída
                 * de apk/version.json (el mismo .json que comprueban el APK
                 * y el launcher). La plantilla no cambia de estilo: solo el
                 * número de versión sale del .json y nunca queda viejo.
                 * Fallback: últimos valores conocidos del .json del repo. */
                $dlVersion = array(
                        'dl_version_apk'      => '2.4.7',
                        'dl_version_launcher' => '2.4.13',
                );
                foreach (array(ROOT_PATH.'apk/version.json', ROOT_PATH.'apk/server/version.json') as $dlJsonRuta) {
                        if (!is_file($dlJsonRuta)) {
                                continue;
                        }
                        $dlJson = json_decode((string) file_get_contents($dlJsonRuta), true);
                        if (!is_array($dlJson)) {
                                continue;
                        }
                        if (!empty($dlJson['versionName'])) {
                                $dlVersion['dl_version_apk'] = htmlspecialchars((string) $dlJson['versionName']);
                        }
                        if (!empty($dlJson['launcher']['versionName'])) {
                                $dlVersion['dl_version_launcher'] = htmlspecialchars((string) $dlJson['launcher']['versionName']);
                        }
                        break;
                }

                /* ASTROIO v7.20 — APK BETA (juego nuevo): versión leída de
                 * ProyectX/apk/version.json con respaldo conocido. La beta
                 * usa LAS MISMAS BASES DE DATOS que la versión oficial, así
                 * que probarla NO borra el progreso de la oficial. */
                $beta = array(
                        'dl_version_beta' => '2.4.8',
                        'dl_code_beta'    => '10',
                        'dl_url_beta'     => 'ProyectX/apk/AstroIO-beta.apk',
                        'dl_ok_beta'      => 0,
                );
                $betaJsonRuta = ROOT_PATH.'ProyectX/apk/version.json';
                if (is_file($betaJsonRuta)) {
                        $betaJson = json_decode((string) @file_get_contents($betaJsonRuta), true);
                        if (is_array($betaJson)) {
                                if (!empty($betaJson['versionName'])) {
                                        $beta['dl_version_beta'] = htmlspecialchars((string) $betaJson['versionName']);
                                }
                                if (!empty($betaJson['versionCode'])) {
                                        $beta['dl_code_beta'] = htmlspecialchars((string) $betaJson['versionCode']);
                                }
                                if (!empty($betaJson['url'])) {
                                        $beta['dl_url_beta'] = (string) $betaJson['url'];
                                }
                        }
                }
                $betaFile = ROOT_PATH.'ProyectX/apk/AstroIO-beta.apk';
                $beta['dl_ok_beta'] = (file_exists($betaFile) && is_file($betaFile) && filesize($betaFile) > 0) ? 1 : 0;
                if ($beta['dl_ok_beta'] == 0 && !empty($beta['dl_url_beta'])) {
                        $beta['dl_ok_beta'] = 1; // el .json manda: el canal beta puede estar fuera del raíz
                }

                $this->assign($disponibles);
                $this->assign($dlVersion);
                $this->assign($beta);
                $this->display('page.downloads.default.tpl');
        }
}
