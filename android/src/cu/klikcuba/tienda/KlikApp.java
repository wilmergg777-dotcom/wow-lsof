package cu.klikcuba.tienda;

import android.content.Context;
import android.os.Build;

import java.io.BufferedReader;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.nio.charset.Charset;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Aplicación base de KlikCuba.
 *
 *  Su única tarea es instalar el capturador de errores LO MÁS TEMPRANO
 *  posible (attachBaseContext, antes de que exista cualquier pantalla).
 *  Así, si algo falla incluso durante el arranque de la actividad —algo
 *  que el capturador anterior de MainActivity no alcanzaba a ver—, el
 *  detalle queda guardado dentro del teléfono y en el próximo arranque la
 *  app muestra el reporte con «Copiar» y «Borrar e iniciar» en vez de
 *  simplemente "cerrarse sola" sin decir nada.
 *
 *  Este capturador solo atiende errores JAVA. Los crashes nativos del
 *  motor del WebView (Chromium) se atienden aparte en MainActivity con
 *  onRenderProcessGone (v2.4): ahí la app sobrevive y recarga la página. */
public class KlikApp extends android.app.Application {

    private static final String ARCHIVO_CRASH = "klikcuba_crash.txt";

    @Override
    protected void attachBaseContext(Context base) {
        super.attachBaseContext(base);
        try { instalarCapturador(); } catch (Throwable t) { /* nunca impedir el arranque */ }
    }

    private void instalarCapturador() {
        try {
            final Thread.UncaughtExceptionHandler prev = Thread.getDefaultUncaughtExceptionHandler();
            Thread.setDefaultUncaughtExceptionHandler(new Thread.UncaughtExceptionHandler() {
                @Override public void uncaughtException(Thread t, Throwable e) {
                    try {
                        FileOutputStream f = openFileOutput(ARCHIVO_CRASH, Context.MODE_PRIVATE);
                        OutputStreamWriter w = new OutputStreamWriter(f, Charset.forName("UTF-8"));
                        w.write(informe(e));
                        w.close();
                    } catch (Throwable ignorado) { /* último recurso: no podemos hacer más */ }
                    if (prev != null) {
                        try { prev.uncaughtException(t, e); } catch (Throwable ignorado) { }
                    }
                }
            });
        } catch (Throwable t) { }
    }

    private String informe(Throwable e) {
        StringBuilder sb = new StringBuilder();
        try {
            sb.append("La app KlikCuba se cerró por un error\n");
            sb.append("App: v").append(versionNombre()).append(" (código ").append(versionActual()).append(")\n");
            try {
                sb.append("Fecha: ").append(new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(new Date())).append('\n');
            } catch (Throwable t) { }
            sb.append("Android: ").append(Build.VERSION.RELEASE).append(" (API ").append(Build.VERSION.SDK_INT).append(")\n");
            sb.append("Modelo: ").append(Build.MANUFACTURER).append(' ').append(Build.MODEL).append("\n\n");
            apilar(sb, e, 0);
        } catch (Throwable t) { sb.append("(no se pudo armar el detalle)"); }
        return sb.toString();
    }

    private void apilar(StringBuilder sb, Throwable e, int nivel) {
        try {
            if (e == null) { sb.append("Excepción: (desconocida)\n"); return; }
            sb.append(nivel == 0 ? "Excepción: " : "\nCausado por: ")
              .append(e.getClass().getName());
            if (e.getMessage() != null) sb.append(": ").append(e.getMessage());
            sb.append('\n');
            StackTraceElement[] st = e.getStackTrace();
            if (st != null) for (int i = 0; i < st.length && i < 30; i++) sb.append("    at ").append(st[i].toString()).append('\n');
            Throwable c = e.getCause();
            if (c != null && c != e && nivel < 5) apilar(sb, c, nivel + 1);
        } catch (Throwable t) { }
    }

    private int versionActual() {
        try {
            return getPackageManager().getPackageInfo(getPackageName(), 0).versionCode;
        } catch (Throwable t) { return 0; }
    }

    private String versionNombre() {
        try {
            return getPackageManager().getPackageInfo(getPackageName(), 0).versionName;
        } catch (Throwable t) { return ""; }
    }

    /** Lee el último crash guardado (uso interno de esta clase; MainActivity
     *  usa openFileInput directamente). Se mantiene por claridad. */
    @SuppressWarnings("unused")
    private String leerCrash() {
        try {
            FileInputStream in = openFileInput(ARCHIVO_CRASH);
            BufferedReader br = new BufferedReader(new InputStreamReader(in, Charset.forName("UTF-8")));
            StringBuilder sb = new StringBuilder();
            String ln;
            while ((ln = br.readLine()) != null) sb.append(ln).append('\n');
            try { br.close(); } catch (Throwable t) { }
            return sb.toString();
        } catch (Throwable t) { return ""; }
    }
}
