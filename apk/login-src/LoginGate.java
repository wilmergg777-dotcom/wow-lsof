package com.gameloft.android.ANMP.GloftM4HM;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.json.JSONObject;

/**
 * MC4 · Puerta de acceso y avisos de actualización del servidor privado.
 *
 * v0.4 — ADAPTADO A LA APK ORIGINAL DE GAMELOFT (base separada de la OBB).
 *
 * Enganche: el motor nativo llama a MC4.startWelcomeScreen(I) cuando va a
 * mostrar la pantalla de bienvenida (EULA / menú). El smali de ese método
 * llama primero a LoginGate.bloquearInicio(); si devuelve true el juego no
 * continúa y se muestra el acceso. Al validar la cuenta contra la web
 * (base de datos MySQL mc4_web, la que se gestiona con phpMyAdmin) se llama
 * de nuevo a SplashScreenActivity.startCached() y el flujo sigue igual que
 * en el juego original. Sin cuenta válida NO se puede entrar al juego.
 *
 * Igual que en v0.2/v0.3:
 *  - POST /api/login.php  → valida usuario y contraseña (contrasena).
 *  - POST /api/token.php  → revalida la sesión guardada (7 días por uso).
 *  - GET  /api/version.php → avisa si el servidor tiene datos más nuevos.
 *
 * Diferencia con v0.3: la actualización de datos ahora es SOLO AVISO.
 * En esta base el contenido vive dentro de la OBB (main.1100 + patch.12222,
 * paquetes data_* → *.obfs / *.sobfs), que no se cambia en caliente; las
 * entregas de contenido nuevo se publicarán como OBB patch / nueva APK.
 */
public class LoginGate {

    /** Web pública del servidor (subcarpeta /MC4 del vhost astroio.duckdns.org). */
    private static final String URL_BASE = "https://astroio.duckdns.org/MC4";

    private static final String PREFS = "mc4_cuenta";

    /** Versión de los datos del juego incluidos en esta APK (res/raw/infoversion.txt). */
    private static final String DATOS_DE_LA_APK = "1.2.3";

    private static boolean logueado = false;
    private static boolean uiMostrada = false;

    private static EditText campoUsuario;
    private static EditText campoClave;
    private static TextView estado;
    private static Button botonEntrar;
    private static TextView progresoDatos;

    private static final Handler manejador = new Handler(Looper.getMainLooper());

    /* ── Punto de enganche (lo llama MC4.startWelcomeScreen) ───────────── */

    /** true = impedir el arranque y mostrar el acceso; false = continuar. */
    public static boolean bloquearInicio() {
        if (logueado) {
            return false;
        }
        if (!uiMostrada) {
            uiMostrada = true;
            pedirActividad(0);
        }
        return true;
    }

    /**
     * El motor llama al enganche desde cualquier hilo; la Activity principal
     * (MC4) se pide por reflexión hasta que esté disponible.
     */
    private static void pedirActividad(final int intento) {
        new Thread(new Runnable() {
            @Override
            public void run() {
                final Activity act = actividadPrincipal();
                if (act != null) {
                    mostrarUi(act);
                    return;
                }
                if (intento > 60) {
                    uiMostrada = false;
                    return;   // sin Activity visible: no bloquear eternamente
                }
                manejador.postDelayed(new Runnable() {
                    @Override
                    public void run() {
                        pedirActividad(intento + 1);
                    }
                }, 500);
            }
        }).start();
    }

    /** Activity activa del juego (MC4.getActivityContext) sin dependencia fija. */
    private static Activity actividadPrincipal() {
        try {
            Class<?> c = Class.forName("com.gameloft.android.ANMP.GloftM4HM.MC4");
            Object o = c.getMethod("getActivityContext").invoke(null);
            if (o instanceof Activity) {
                return (Activity) o;
            }
        } catch (Throwable t) {
            // el juego aún no ha registrado la Activity: reintentar
        }
        return null;
    }

    /** Continúa el flujo normal del juego (SplashScreenActivity.startCached). */
    private static void reanudarJuego() {
        try {
            Class<?> c = Class.forName("com.gameloft.android.ANMP.GloftM4HM.SplashScreenActivity");
            c.getMethod("startCached").invoke(null);
        } catch (Throwable t) {
            // si no se pudo reanudar por reflexión, el jugador puede
            // cerrar y volver a abrir: la sesión ya queda guardada
        }
    }

    /* ── Interfaz de acceso (construida por código, sin recursos nuevos) ─ */

    private static void mostrarUi(final Activity act) {
        act.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                try {
                    act.setContentView(construirInterfaz(act));
                } catch (Throwable t) {
                    return;
                }
                if (tieneSesionGuardada(act)) {
                    estado.setText("Conectando con el servidor…");
                    botonEntrar.setEnabled(false);
                    validarTokenGuardado(act);
                } else {
                    estado.setText("Introduce tu cuenta (créala en la web pública).");
                }
            }
        });
    }

    private static View construirInterfaz(Activity act) {
        float densidad = act.getResources().getDisplayMetrics().density;

        LinearLayout raiz = new LinearLayout(act);
        raiz.setOrientation(LinearLayout.VERTICAL);
        raiz.setBackgroundColor(Color.parseColor("#0B0F14"));
        raiz.setGravity(Gravity.CENTER);
        int pad = (int) (24 * densidad);
        raiz.setPadding(pad, pad, pad, pad);
        raiz.setFitsSystemWindows(true);

        LinearLayout tarjeta = new LinearLayout(act);
        tarjeta.setOrientation(LinearLayout.VERTICAL);
        GradientDrawable fondo = new GradientDrawable();
        fondo.setColor(Color.parseColor("#151B23"));
        fondo.setCornerRadius(14 * densidad);
        fondo.setStroke(2, Color.parseColor("#E88A1A"));
        tarjeta.setBackgroundDrawable(fondo);
        tarjeta.setGravity(Gravity.CENTER_HORIZONTAL);
        tarjeta.setPadding(pad, pad, pad, pad);

        LinearLayout.LayoutParams pTarjeta = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        raiz.addView(tarjeta, pTarjeta);

        TextView titulo = new TextView(act);
        titulo.setText("MODERN COMBAT 4");
        titulo.setTextColor(Color.parseColor("#E88A1A"));
        titulo.setTextSize(24);
        titulo.setTypeface(Typeface.DEFAULT_BOLD);
        titulo.setGravity(Gravity.CENTER);
        tarjeta.addView(titulo);

        TextView subtitulo = new TextView(act);
        subtitulo.setText("Servidor privado · entra con tu cuenta de la web");
        subtitulo.setTextColor(Color.parseColor("#8FA1B3"));
        subtitulo.setTextSize(13);
        subtitulo.setGravity(Gravity.CENTER);
        tarjeta.addView(subtitulo);

        LinearLayout.LayoutParams pCampo = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        int margen = (int) (10 * densidad);

        campoUsuario = new EditText(act);
        campoUsuario.setHint("Usuario");
        campoUsuario.setInputType(InputType.TYPE_CLASS_TEXT);
        campoUsuario.setTextColor(Color.WHITE);
        campoUsuario.setHintTextColor(Color.parseColor("#5B6B7C"));
        tarjeta.addView(campoUsuario, separar(pCampo, margen));

        campoClave = new EditText(act);
        campoClave.setHint("Contraseña");
        campoClave.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        campoClave.setTextColor(Color.WHITE);
        campoClave.setHintTextColor(Color.parseColor("#5B6B7C"));
        tarjeta.addView(campoClave, separar(pCampo, margen));

        botonEntrar = new Button(act);
        botonEntrar.setText("ENTRAR");
        botonEntrar.setTextColor(Color.parseColor("#0B0F14"));
        botonEntrar.setTypeface(Typeface.DEFAULT_BOLD);
        botonEntrar.getBackground().setColorFilter(Color.parseColor("#E88A1A"),
                android.graphics.PorterDuff.Mode.SRC_ATOP);
        tarjeta.addView(botonEntrar, separar(pCampo, margen * 3 / 2));
        botonEntrar.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                enviarLogin(actividadPrincipal());
            }
        });

        Button botonCuenta = new Button(act);
        botonCuenta.setText("CREAR CUENTA (WEB)");
        botonCuenta.setTextColor(Color.parseColor("#E88A1A"));
        botonCuenta.getBackground().setColorFilter(Color.parseColor("#1D2631"),
                android.graphics.PorterDuff.Mode.SRC_ATOP);
        tarjeta.addView(botonCuenta, separar(pCampo, margen));
        botonCuenta.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                try {
                    actividadPrincipal().startActivity(new android.content.Intent(
                            android.content.Intent.ACTION_VIEW,
                            android.net.Uri.parse(URL_BASE + "/registro.php")));
                } catch (Exception e) {
                    texto("No hay navegador para abrir la web.");
                }
            }
        });

        estado = new TextView(act);
        estado.setTextColor(Color.parseColor("#C9D6E2"));
        estado.setTextSize(13);
        estado.setGravity(Gravity.CENTER);
        tarjeta.addView(estado, separar(pCampo, margen));

        progresoDatos = new TextView(act);
        progresoDatos.setTextColor(Color.parseColor("#6E8296"));
        progresoDatos.setTextSize(12);
        progresoDatos.setGravity(Gravity.CENTER);
        tarjeta.addView(progresoDatos, separar(pCampo, margen));

        return raiz;
    }

    private static LinearLayout.LayoutParams separar(LinearLayout.LayoutParams base, int margen) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(base);
        p.setMargins(0, margen, 0, 0);
        return p;
    }

    private static void aviso(final String texto) {
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText(texto);
                botonEntrar.setEnabled(true);
            }
        });
    }

    /** Mensaje de estado sin reactivar el botón (para fases automáticas). */
    private static void texto(final String mensaje) {
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText(mensaje);
            }
        });
    }

    /** Línea de progreso (avisos de versión, etc.). */
    private static void progreso(final String mensaje) {
        manejador.post(new Runnable() {
            @Override
            public void run() {
                progresoDatos.setText(mensaje);
            }
        });
    }

    /* ── Sesión guardada (entrada automática) ──────────────────────────── */

    private static SharedPreferences prefs(Activity act) {
        return act.getSharedPreferences(PREFS, Activity.MODE_PRIVATE);
    }

    private static boolean tieneSesionGuardada(Activity act) {
        return prefs(act).getString("token", "").length() > 0;
    }

    private static void guardarSesion(Activity act, String token, String usuario) {
        prefs(act).edit()
                .putString("token", token)
                .putString("usuario", usuario)
                .putLong("momento", System.currentTimeMillis())
                .apply();
    }

    private static void borrarSesion(Activity act) {
        prefs(act).edit().clear().apply();
    }

    private static void validarTokenGuardado(final Activity act) {
        final String token = prefs(act).getString("token", "");
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    JSONObject r = new JSONObject(postForm(URL_BASE + "/api/token.php",
                            "token=" + codificar(token)));
                    if (r.optBoolean("ok", false)) {
                        guardarSesion(act, token,
                                r.getJSONObject("jugador").optString("usuario"));
                        entrar(act);
                        return;
                    }
                } catch (Exception e) {
                    aviso("Servidor no disponible.\nComprueba la conexión e inténtalo de nuevo.");
                    return;
                }
                borrarSesion(act);
                aviso("La sesión anterior caducó. Introduce tu cuenta otra vez.");
            }
        }).start();
    }

    /* ── Envío del login a la web ──────────────────────────────────────── */

    private static void enviarLogin(final Activity act) {
        if (act == null) {
            aviso("El juego aún está arrancando. Espera un momento.");
            return;
        }
        final String usuario = campoUsuario.getText().toString().trim();
        final String clave = campoClave.getText().toString();

        if (usuario.length() == 0 || clave.length() == 0) {
            aviso("Escribe tu usuario y tu contraseña.");
            return;
        }

        botonEntrar.setEnabled(false);
        estado.setText("Verificando cuenta en el servidor…");

        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    JSONObject r = new JSONObject(postForm(URL_BASE + "/api/login.php",
                            "usuario=" + codificar(usuario) + "&contrasena=" + codificar(clave)));
                    if (r.optBoolean("ok", false) && r.optString("token", "").length() > 0) {
                        String nombreUsuario = r.getJSONObject("jugador").optString("usuario", usuario);
                        guardarSesion(act, r.getString("token"), nombreUsuario);
                        entrar(act);
                        return;
                    }
                    aviso(r.optString("error", "Cuenta rechazada por el servidor."));
                    return;
                } catch (Exception e) {
                    aviso("No se pudo conectar con el servidor.\nRevisa tu conexión e inténtalo de nuevo.");
                }
            }
        }).start();
    }

    /**
     * Login correcto: comprobar si el servidor anuncia datos más nuevos
     * (solo aviso en esta base: el contenido va dentro de la OBB) y arrancar.
     */
    private static void entrar(final Activity act) {
        logueado = true;
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText("Bienvenido. Preparando el juego…");
                botonEntrar.setEnabled(false);
                campoUsuario.setEnabled(false);
                campoClave.setEnabled(false);
                new Thread(new Runnable() {
                    @Override
                    public void run() {
                        try {
                            comprobarActualizacion(act);
                        } catch (Throwable t) {
                            // nunca impedir jugar por un fallo del aviso
                        }
                        manejador.post(new Runnable() {
                            @Override
                            public void run() {
                                progreso("");
                                reanudarJuego();
                            }
                        });
                    }
                }).start();
            }
        });
    }

    /* ── Aviso de versión de datos (sin descarga en esta base) ─────────── */

    /** Consulta /api/version.php y avisa si hay datos más nuevos en el servidor. */
    private static void comprobarActualizacion(Activity act) {
        String local = prefs(act).getString("datos_version", DATOS_DE_LA_APK);
        JSONObject v;
        try {
            v = new JSONObject(getURL(URL_BASE + "/api/version.php"));
        } catch (Exception e) {
            return;   // sin respuesta: arrancar con lo que hay
        }
        if (!v.optBoolean("ok", false)) {
            return;
        }
        String remota = v.optString("version", "").trim();
        if (remota.length() == 0 || !versionNueva(local, remota)) {
            return;   // los datos ya están al día
        }
        progreso("El servidor tiene datos v" + remota + " (tienes " + local + ").");
    }

    /** ¿La cadena b es una versión mayor que a? (números separados por punto) */
    private static boolean versionNueva(String a, String b) {
        try {
            String[] pa = a.split("\\.");
            String[] pb = b.split("\\.");
            int n = Math.max(pa.length, pb.length);
            for (int i = 0; i < n; i++) {
                int xa = i < pa.length ? Integer.parseInt(pa[i].trim()) : 0;
                int xb = i < pb.length ? Integer.parseInt(pb[i].trim()) : 0;
                if (xb != xa) {
                    return xb > xa;
                }
            }
            return false;
        } catch (Exception e) {
            return false;
        }
    }

    /* ── HTTP básico ───────────────────────────────────────────────────── */

    private static String codificar(String s) {
        try {
            return java.net.URLEncoder.encode(s, "UTF-8");
        } catch (Exception e) {
            return s;
        }
    }

    private static String postForm(String url, String cuerpo) throws Exception {
        java.net.HttpURLConnection c = null;
        try {
            c = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            c.setRequestMethod("POST");
            c.setConnectTimeout(12000);
            c.setReadTimeout(20000);
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
            c.setRequestProperty("User-Agent", "MC4-APK/0.5");
            byte[] datos = cuerpo.getBytes("UTF-8");
            c.setFixedLengthStreamingMode(datos.length);
            java.io.OutputStream salida = c.getOutputStream();
            salida.write(datos);
            salida.flush();
            salida.close();
            int codigo = c.getResponseCode();
            java.io.InputStream entrada = (codigo >= 200 && codigo < 300)
                    ? c.getInputStream() : c.getErrorStream();
            return leerTodo(entrada);
        } finally {
            if (c != null) {
                c.disconnect();
            }
        }
    }

    private static String getURL(String url) throws Exception {
        java.net.HttpURLConnection c = null;
        try {
            c = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            c.setRequestMethod("GET");
            c.setConnectTimeout(12000);
            c.setReadTimeout(20000);
            c.setRequestProperty("User-Agent", "MC4-APK/0.5");
            int codigo = c.getResponseCode();
            java.io.InputStream entrada = (codigo >= 200 && codigo < 300)
                    ? c.getInputStream() : c.getErrorStream();
            return leerTodo(entrada);
        } finally {
            if (c != null) {
                c.disconnect();
            }
        }
    }

    private static String leerTodo(java.io.InputStream entrada) throws Exception {
        if (entrada == null) {
            return "";
        }
        java.io.ByteArrayOutputStream memoria = new java.io.ByteArrayOutputStream();
        byte[] b = new byte[8192];
        int n;
        while ((n = entrada.read(b)) > 0) {
            memoria.write(b, 0, n);
        }
        entrada.close();
        return new String(memoria.toByteArray(), "UTF-8");
    }
}
