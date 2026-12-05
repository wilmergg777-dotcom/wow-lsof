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
 * MC4 · Puerta de acceso y actualizaciones del servidor privado.
 *
 * SetupActivity llama a LoginGate.bloquearInicio() justo antes de arrancar el juego.
 * Si el jugador no ha entrado todavía, se muestra la pantalla de acceso y no se
 * deja arrancar hasta que la web pública (82.29.53.143, base de datos MySQL
 * mc4_web) valide el usuario y la contraseña.
 *
 * La cuenta se crea en la web pública; aquí solo se entra con ella.
 *
 * v0.3 · Sistema de versiones de los DATOS: al entrar, la APK pregunta a
 * /api/version.php si hay datos del juego más nuevos (mapas, armas, ajustes)
 * y, si los hay, los descarga y los cambia en el sitio SIN reinstalar la APK.
 * Si no hay red o falla, el juego arranca igual con los datos que ya tiene.
 */
public class LoginGate {

    /**
     * Web pública del servidor (subcarpeta /MC4 del vhost astroio.duckdns.org).
     * ATENCIÓN: la IP sola (82.29.53.143) NO sirve la web PHP (ahí contesta una
     * app Express vieja); hay que usar el dominio con la subcarpeta. El
     * certificado es válido (Let's Encrypt) y Android 10+ lo acepta sin cambios.
     */
    private static final String URL_BASE = "https://astroio.duckdns.org/MC4";

    private static final String PREFS = "mc4_cuenta";

    /** Versión de los datos del juego incluidos en esta APK (res/raw/infoversion.txt). */
    private static final String DATOS_DE_LA_APK = "1.2.3";

    /** Nombre del paquete de actualización mientras se descarga. */
    private static final String PAQUETE = "actualizacion-mc4.zip";

    /** Marca que usa el cargador para saber que los datos están preparados. */
    private static final String MARCA = ".revived_data_v1";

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

    private static void aviso(String texto) {
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText(texto);
                botonEntrar.setEnabled(true);
            }
        });
    }

    /** Mensaje de estado sin reactivar el botón (para fases automáticas). */
    private static void texto(String mensaje) {
        manejador.post(new Runnable() {
            @Override
            public void run() {
                estado.setText(mensaje);
            }
        });
    }

    /** Línea de progreso (descarga, descompresión, extracción). */
    private static void progreso(String mensaje) {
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
     * Login correcto: comprobar si el servidor tiene datos del juego más nuevos
     * (actualización sin reinstalar) y, al terminar, esperar el arranque.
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
                            // nunca impedir jugar por un fallo de actualización
                        }
                        manejador.post(new Runnable() {
                            @Override
                            public void run() {
                                esperarDatos(act, 0);
                            }
                        });
                    }
                }).start();
            }
        });
    }

    /* ── Sistema de versiones: datos del juego actualizables ───────────── */

    /** Pregunta al servidor si hay datos más nuevos y los aplica si se puede. */
    private static void comprobarActualizacion(Activity act) {
        String local = prefs(act).getString("datos_version", DATOS_DE_LA_APK);

        JSONObject v;
        try {
            v = new JSONObject(getURL(URL_BASE + "/api/version.php"));
        } catch (Exception e) {
            return;   // sin respuesta (o API aún sin publicar): arrancar con lo que hay
        }
        if (!v.optBoolean("ok", false)) {
            return;
        }
        String remota = v.optString("version", "").trim();
        if (remota.length() == 0 || !versionNueva(local, remota)) {
            return;   // los datos ya están al día
        }

        long tamano = v.optLong("tamano", -1);
        String sumaMd5 = v.optString("md5", "").trim();
        texto("Hay una actualización de datos (" + remota + ").\nPreparando…");

        if (!hayEspacio(act, tamano)) {
            texto("Hay actualización de datos pero no hay espacio libre suficiente\n"
                    + "(hacen falta unos 4 GB). El juego arrancará con los datos actuales.");
            return;
        }

        java.io.File dir = act.getExternalFilesDir(null);
        if (dir == null) {
            return;
        }

        // 1) descargar el paquete nuevo
        java.io.File paquete = new java.io.File(dir, PAQUETE);
        paquete.delete();
        try {
            progreso("Descargando actualización… 0%");
            descargar(v.optString("archivo", URL_BASE + "/api/datos.php"), paquete, tamano);
        } catch (Exception e) {
            paquete.delete();
            texto("La descarga de la actualización falló.\nEl juego arrancará con los datos actuales.");
            return;
        }

        // 2) comprobar la integridad si el servidor publicó la suma MD5
        if (sumaMd5.length() > 0) {
            try {
                if (!md5Archivo(paquete).equalsIgnoreCase(sumaMd5)) {
                    paquete.delete();
                    texto("La descarga llegó corrupta.\nEl juego arrancará con los datos actuales.");
                    return;
                }
            } catch (Exception e) {
                // sin MD5 local válido: seguir (el ZIP se validará al abrirlo)
            }
        }

        // 3) cambiar los datos (cada archivo se escribe a temporal y se mueve)
        try {
            texto("Instalando los datos nuevos…");
            cambiarDatos(act, dir, paquete);
            paquete.delete();
            new java.io.File(dir, MARCA).createNewFile();
            prefs(act).edit().putString("datos_version", remota).apply();
            texto("Datos actualizados a la versión " + remota + ".");
        } catch (Exception e) {
            paquete.delete();
            texto("No se pudo instalar la actualización.\nEl juego arrancará con los datos actuales.");
        }
    }

    /** Descarga el paquete a destino, mostrando el porcentaje. */
    private static void descargar(String url, java.io.File destino, long tamanoAnunciado) throws Exception {
        java.net.HttpURLConnection c = null;
        try {
            c = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            c.setRequestMethod("GET");
            c.setConnectTimeout(15000);
            c.setReadTimeout(30000);
            c.setRequestProperty("User-Agent", "MC4-APK/0.3");
            int codigo = c.getResponseCode();
            if (codigo < 200 || codigo >= 300) {
                throw new IllegalStateException("HTTP " + codigo);
            }
            long total = c.getContentLength() > 0 ? c.getContentLength() : tamanoAnunciado;
            java.io.InputStream entrada = new java.io.BufferedInputStream(c.getInputStream(), 65536);
            java.io.OutputStream salida = new java.io.FileOutputStream(destino);
            byte[] b = new byte[65536];
            long escritos = 0;
            int ultimoPorcentaje = -1;
            int n;
            while ((n = entrada.read(b)) > 0) {
                salida.write(b, 0, n);
                escritos += n;
                if (total > 0) {
                    int porcentaje = (int) (escritos * 100 / total);
                    if (porcentaje != ultimoPorcentaje && porcentaje % 5 == 0) {
                        ultimoPorcentaje = porcentaje;
                        progreso("Descargando actualización… " + porcentaje + "%");
                    }
                }
            }
            salida.flush();
            salida.close();
            entrada.close();
            if (total > 0 && escritos < total) {
                throw new IllegalStateException("Descarga incompleta");
            }
        } finally {
            if (c != null) {
                c.disconnect();
            }
        }
    }

    /** Extrae el paquete sobre los datos del juego, archivo a archivo. */
    private static void cambiarDatos(Activity act, java.io.File dir, java.io.File paquete) throws Exception {
        java.util.zip.ZipInputStream z = new java.util.zip.ZipInputStream(
                new java.io.BufferedInputStream(new java.io.FileInputStream(paquete), 65536));
        java.util.zip.ZipEntry e;
        java.io.File raiz = dir.getCanonicalFile();
        byte[] b = new byte[65536];
        while ((e = z.getNextEntry()) != null) {
            if (e.isDirectory()) {
                continue;
            }
            java.io.File destino = new java.io.File(dir, e.getName());
            if (!destino.getCanonicalFile().getPath().startsWith(raiz.getPath())) {
                continue;   // nunca escribir fuera del directorio del juego
            }
            java.io.File padre = destino.getParentFile();
            if (padre != null && !padre.isDirectory() && !padre.mkdirs()) {
                throw new IllegalStateException("Sin espacio o sin permisos para " + e.getName());
            }
            java.io.File temporal = new java.io.File(destino.getAbsolutePath() + ".mc4tmp");
            java.io.FileOutputStream salida = new java.io.FileOutputStream(temporal);
            int n;
            while ((n = z.read(b)) > 0) {
                salida.write(b, 0, n);
            }
            salida.flush();
            salida.close();
            z.closeEntry();
            destino.delete();
            if (!temporal.renameTo(destino)) {
                temporal.delete();
                throw new IllegalStateException("No se pudo colocar " + e.getName());
            }
        }
        z.close();
    }

    /** ¿Hay espacio para el paquete y para convivir con los datos viejos? */
    private static boolean hayEspacio(Activity act, long tamano) {
        try {
            java.io.File dir = act.getExternalFilesDir(null);
            android.os.StatFs espacio = new android.os.StatFs(dir.getAbsolutePath());
            long libre = espacio.getAvailableBytes();
            long necesarios = (tamano > 0 ? tamano : 1300000000L) + 2600000000L;
            return libre > necesarios;
        } catch (Exception e) {
            return true;   // si no se puede saber, no bloquear
        }
    }

    /** true solo si «remota» es estrictamente mayor que «actual» (1.2.4 > 1.2.3). */
    private static boolean versionNueva(String actual, String remota) {
        try {
            String[] a = actual.trim().split("\\.");
            String[] b = remota.trim().split("\\.");
            int n = Math.max(a.length, b.length);
            for (int i = 0; i < n; i++) {
                int x = i < a.length ? Integer.parseInt(a[i].trim()) : 0;
                int y = i < b.length ? Integer.parseInt(b[i].trim()) : 0;
                if (y != x) {
                    return y > x;
                }
            }
            return false;
        } catch (Exception e) {
            return false;
        }
    }

    private static String md5Archivo(java.io.File f) throws Exception {
        java.security.MessageDigest md = java.security.MessageDigest.getInstance("MD5");
        java.io.InputStream in = new java.io.FileInputStream(f);
        byte[] b = new byte[65536];
        int n;
        while ((n = in.read(b)) > 0) {
            md.update(b, 0, n);
        }
        in.close();
        StringBuilder s = new StringBuilder();
        for (byte x : md.digest()) {
            s.append(Character.forDigit((x >> 4) & 15, 16));
            s.append(Character.forDigit(x & 15, 16));
        }
        return s.toString();
    }

    /**
     * Espera a que SetupActivity termine de preparar los datos del juego
     * (marca .revived_data_v1 u OBB principal ya presente) y arranca.
     */
    private static void esperarDatos(final Activity act, final int intentos) {
        boolean listo;
        try {
            java.io.File dir = act.getExternalFilesDir(null);
            java.io.File marca = new java.io.File(dir, MARCA);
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
            c.setRequestProperty("User-Agent", "MC4-APK/0.3");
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

    private static String getURL(String url) throws Exception {
        java.net.HttpURLConnection c = null;
        try {
            c = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            c.setRequestMethod("GET");
            c.setConnectTimeout(12000);
            c.setReadTimeout(12000);
            c.setRequestProperty("User-Agent", "MC4-APK/0.3");
            int codigo = c.getResponseCode();
            if (codigo < 200 || codigo >= 300) {
                throw new IllegalStateException("HTTP " + codigo);
            }
            java.io.InputStream entrada = c.getInputStream();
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
