package com.apkvision.mc4av;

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
 * MC4 · Puerta de acceso del servidor privado.
 *
 * SetupActivity llama a LoginGate.bloquearInicio() justo antes de arrancar el juego.
 * Si el jugador no ha entrado todavía, se muestra la pantalla de acceso y no se
 * deja arrancar hasta que la web pública (82.29.53.143, base de datos MySQL
 * mc4_web) valide el usuario y la contraseña.
 *
 * La cuenta se crea en la web pública; aquí solo se entra con ella.
 */
public class LoginGate {

    /** IP del VPS (cambia aquí si el servidor cambia de dirección). */
    private static final String URL_BASE = "http://82.29.53.143";

    private static final String PREFS = "mc4_cuenta";

    private static SetupActivity actividad;
    private static boolean logueado = false;
    private static boolean uiMostrada = false;

    private static EditText campoUsuario;
    private static EditText campoClave;
    private static TextView estado;
    private static Button botonEntrar;
    private static TextView progresoDatos;

    private static final Handler manejador = new Handler(Looper.getMainLooper());

    /* ── Punto de enganche (lo llama SetupActivity.startGame) ──────────── */

    /** true = impedir el arranque y mostrar el acceso; false = continuar. */
    public static boolean bloquearInicio(SetupActivity act) {
        if (logueado) {
            return false;
        }
        if (actividad == null) {
            actividad = act;
            mostrarUi(act);
        }
        return true;
    }

    /* ── Interfaz de acceso (construida por código, sin recursos nuevos) ─ */

    private static void mostrarUi(final Activity act) {
        uiMostrada = true;
        act.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                act.setContentView(construirInterfaz(act));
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
                enviarLogin(actividad);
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
                    actividad.startActivity(new android.content.Intent(
                            android.content.Intent.ACTION_VIEW,
                            android.net.Uri.parse(URL_BASE + "/registro.php")));
                } catch (Exception e) {
                    aviso("No hay navegador para abrir la web.");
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

    private static void aviso(String texto) {
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText(texto);
                botonEntrar.setEnabled(true);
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

    /** Login correcto: esperar a que los datos del juego estén listos y arrancar. */
    private static void entrar(final Activity act) {
        logueado = true;
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText("Bienvenido. Preparando el juego…");
                botonEntrar.setEnabled(false);
                campoUsuario.setEnabled(false);
                campoClave.setEnabled(false);
                esperarDatos(act, 0);
            }
        });
    }

    /**
     * Espera a que SetupActivity termine de preparar los datos del juego
     * (marca .revived_data_v1 u OBB principal ya presente) y arranca.
     */
    private static void esperarDatos(final Activity act, final int intentos) {
        boolean listo;
        try {
            java.io.File dir = act.getExternalFilesDir(null);
            java.io.File marca = new java.io.File(dir, ".revived_data_v1");
            java.io.File obbPrincipal = new java.io.File(dir,
                    "main.1100.com.gameloft.android.ANMP.GloftM4HM.obb");
            listo = marca.exists() || obbPrincipal.exists();
        } catch (Exception e) {
            listo = false;
        }
        if (listo) {
            // mismo camino que usaría el juego: access$100 llama a startGame()
            // (en el hilo de UI: startGame hace startActivity + finish)
            manejador.post(new Runnable() {
                @Override
                public void run() {
                    try {
                        SetupActivity.access$100(actividad);
                    } catch (Throwable t) {
                        aviso("Error al abrir el juego: " + t.getClass().getSimpleName());
                    }
                }
            });
            return;
        }
        if (intentos > 1200) {   // ~20 min esperando la extracción
            aviso("La preparación de datos está tardando demasiado.\nCierra y abre el juego otra vez.");
            return;
        }
        if (intentos % 10 == 0) {
            manejador.post(new Runnable() {
                @Override
                public void run() {
                    progresoDatos.setText("Extrayendo datos del juego en segundo plano…");
                }
            });
        }
        manejador.postDelayed(new Runnable() {
            @Override
            public void run() {
                esperarDatos(act, intentos + 1);
            }
        }, 1000);
    }

    /* ── HTTP ──────────────────────────────────────────────────────────── */

    private static String codificar(String dato) {
        try {
            return java.net.URLEncoder.encode(dato, "UTF-8");
        } catch (Exception e) {
            return dato;
        }
    }

    private static String postForm(String url, String datos) throws Exception {
        java.net.HttpURLConnection c = null;
        try {
            c = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            c.setRequestMethod("POST");
            c.setConnectTimeout(12000);
            c.setReadTimeout(12000);
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded");
            c.setRequestProperty("User-Agent", "MC4-APK/0.2");
            byte[] cuerpo = datos.getBytes("UTF-8");
            c.setFixedLengthStreamingMode(cuerpo.length);
            java.io.OutputStream salida = c.getOutputStream();
            salida.write(cuerpo);
            salida.flush();
            salida.close();

            java.io.InputStream entrada;
            int codigo = c.getResponseCode();
            if (codigo >= 200 && codigo < 300) {
                entrada = c.getInputStream();
            } else {
                entrada = c.getErrorStream();
            }
            if (entrada == null) {
                throw new IllegalStateException("Sin respuesta (HTTP " + codigo + ")");
            }
            java.io.ByteArrayOutputStream memoria = new java.io.ByteArrayOutputStream();
            byte[] b = new byte[4096];
            int n;
            while ((n = entrada.read(b)) > 0) {
                memoria.write(b, 0, n);
            }
            entrada.close();
            return memoria.toString("UTF-8");
        } finally {
            if (c != null) {
                c.disconnect();
            }
        }
    }
}
