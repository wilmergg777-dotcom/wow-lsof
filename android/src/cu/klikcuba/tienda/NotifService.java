package cu.klikcuba.tienda;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.SharedPreferences;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.webkit.CookieManager;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.Charset;

/** Servicio en segundo plano de KlikCuba.
 *
 *  Mantiene la app "siempre al día con la tienda":
 *  - Consulta cada minuto un endpoint mínimo de la web
 *    (api-notificaciones.php) con la MISMA cookie de sesión del WebView,
 *    así que responde solo con los avisos que faltan (pocas decenas de bytes).
 *  - Cuando llega un aviso nuevo (pedido, venta, inversión o noticia), lo
 *    muestra como notificación del sistema AL MOMENTO (tiempo real).
 *  - Si no hay internet, no gasta datos: apenas vuelve la conexión (aviso del
 *    sistema o el siguiente ciclo) entrega TODAS las notificaciones que
 *    quedaron pendientes.
 *  - Al abrir la app o al volver a ella también consulta al instante.
 *
 *  Es un servicio en primer plano (foreground): Android lo mantiene vivo y
 *  muestra una notificación discreta y fija "KlikCuba conectada". */
public class NotifService extends Service {

    public static final String ACTION_POLL = "cu.klikcuba.tienda.POLL";

    private static final String BASE = "https://astroio.duckdns.org/violetero/";
    private static final String API = BASE + "api-notificaciones.php";
    private static final long INTERVALO_MS = 60_000;   // 1 minuto
    private static final long INTERVALO_SIN_RED_MS = 5 * 60_000; // sin internet: reintentar a los 5 min

    private static final String CANAL_ESTADO = "klikcuba_estado";
    private static final String CANAL_AVISOS = "klikcuba_avisos";
    private static final int ID_ESTADO = 42;

    private final Handler hilo = new Handler(Looper.getMainLooper());
    private Runnable ciclo;
    private BroadcastReceiver red;
    private boolean consultando = false;

    @Override
    public void onCreate() {
        super.onCreate();
        crearCanales();
        // Notificación fija discreta que mantiene vivo el servicio
        startForeground(ID_ESTADO, notificacionEstado());
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        // Consulta inmediata si lo piden (app abierta, internet de vuelta...)
        boolean inmediata = intent != null && ACTION_POLL.equals(intent.getAction());

        if (red == null) {
            // Aviso del sistema cuando cambia la conexión: se consulta al instante
            red = new BroadcastReceiver() {
                @Override public void onReceive(Context c, Intent i) { consultar(); }
            };
            try {
                registerReceiver(red, new IntentFilter(ConnectivityManager.CONNECTIVITY_ACTION));
            } catch (Exception e) { /* algunos aparatos no lo permiten */ }
        }

        if (ciclo == null) {
            ciclo = new Runnable() {
                @Override public void run() {
                    consultar();
                    hilo.postDelayed(this, siguienteIntervalo());
                }
            };
            hilo.post(ciclo);
        }
        if (inmediata) consultar();
        return START_STICKY; // si el sistema lo mata, vuelve a levantarse
    }

    @Override
    public void onDestroy() {
        if (ciclo != null) hilo.removeCallbacks(ciclo);
        if (red != null) { try { unregisterReceiver(red); } catch (Exception e) { } red = null; }
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) { return null; }

    /* ---------- Canales y notificaciones ---------- */
    private void crearCanales() {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm == null) return;
        NotificationChannel estado = new NotificationChannel(CANAL_ESTADO,
                getString(R.string.notif_canal_estado), NotificationManager.IMPORTANCE_MIN);
        estado.setDescription(getString(R.string.notif_canal_estado_desc));
        estado.setShowBadge(false);
        nm.createNotificationChannel(estado);
        NotificationChannel avisos = new NotificationChannel(CANAL_AVISOS,
                getString(R.string.notif_canal_avisos), NotificationManager.IMPORTANCE_HIGH);
        avisos.setDescription(getString(R.string.notif_canal_avisos_desc));
        nm.createNotificationChannel(avisos);
    }

    private Notification notificacionEstado() {
        Intent abrir = new Intent(this, MainActivity.class);
        abrir.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent pi = PendingIntent.getActivity(this, 1, abrir,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            b = new Notification.Builder(this, CANAL_ESTADO);
        } else {
            b = new Notification.Builder(this);
        }
        return b.setContentTitle(getString(R.string.notif_estado_titulo))
                .setContentText(getString(R.string.notif_estado_texto))
                .setSmallIcon(R.mipmap.ic_launcher)
                .setOngoing(true)
                .setContentIntent(pi)
                .build();
    }

    private void avisar(long id, String titulo, String cuerpo) {
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm == null) return;
        Intent abrir = new Intent(this, MainActivity.class);
        abrir.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        abrir.putExtra("goto", "notificaciones.php");
        PendingIntent pi = PendingIntent.getActivity(this, (int) id, abrir,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            b = new Notification.Builder(this, CANAL_AVISOS);
        } else {
            b = new Notification.Builder(this).setPriority(Notification.PRIORITY_HIGH);
        }
        Notification n = b.setContentTitle(titulo.length() > 0 ? titulo : "KlikCuba")
                .setContentText(cuerpo)
                .setStyle(new Notification.BigTextStyle().bigText(cuerpo))
                .setSmallIcon(R.mipmap.ic_launcher)
                .setAutoCancel(true)
                .setContentIntent(pi)
                .build();
        try { nm.notify((int) id, n); } catch (Exception e) { /* sin permiso aún */ }
    }

    /* ---------- Consulta a la tienda ---------- */
    private long siguienteIntervalo() {
        return hayInternet() ? INTERVALO_MS : INTERVALO_SIN_RED_MS;
    }

    private boolean hayInternet() {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE);
            if (cm == null) return false;
            Network n = cm.getActiveNetwork();
            if (n == null) return false;
            NetworkCapabilities c = cm.getNetworkCapabilities(n);
            return c != null && c.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET);
        } catch (Exception e) { return true; }
    }

    /** Consulta la API de notificaciones. La cookie se lee en el hilo
     *  principal (CookieManager lo exige) y la red corre en un hilo aparte. */
    private void consultar() {
        if (consultando || !hayInternet()) return;
        consultando = true;
        String ck = null;
        try { ck = CookieManager.getInstance().getCookie(BASE); } catch (Throwable t) { }
        final String cookie = ck;
        new Thread(new Runnable() {
            @Override public void run() {
                try { pedirAvisos(cookie); }
                catch (Throwable t) { /* la consulta nunca debe tumbar el servicio */ }
                finally { consultando = false; }
            }
        }).start();
    }

    private void pedirAvisos(String cookie) {
        // Sin sesión guardada no hay nada que consultar (no gastar datos)
        if (cookie == null || !cookie.contains("PHPSESSID")) return;
        HttpURLConnection cn = null;
        try {
            cn = (HttpURLConnection) new URL(API).openConnection();
            cn.setConnectTimeout(10_000);
            cn.setReadTimeout(10_000);
            cn.setRequestProperty("Cookie", cookie);
            cn.setRequestProperty("User-Agent", "KlikCubaApp/1.2 (+avisos)");
            int code = cn.getResponseCode();
            if (code != 200) return; // 401 = sesión vencida: esperará al próximo ciclo
            InputStream is = cn.getInputStream();
            BufferedReader br = new BufferedReader(new InputStreamReader(is, Charset.forName("UTF-8")));
            StringBuilder sb = new StringBuilder();
            String ln;
            while ((ln = br.readLine()) != null) sb.append(ln);
            br.close();

            JSONObject o = new JSONObject(sb.toString());
            if (!o.optBoolean("ok", false)) return;
            SharedPreferences sp = getSharedPreferences("klikcuba", MODE_PRIVATE);
            long ultimo = sp.getLong("ultimo_aviso", -1);
            long mayor = o.optLong("mayor", -1);

            // Primera vez: apunta al último aviso existente SIN disparar
            // notificaciones viejas (para no asustar con 50 avisos de golpe).
            if (ultimo < 0) {
                if (mayor >= 0) sp.edit().putLong("ultimo_aviso", mayor).apply();
                return;
            }

            JSONArray items = o.optJSONArray("items");
            if (items != null) {
                for (int i = 0; i < items.length(); i++) {
                    JSONObject it = items.getJSONObject(i);
                    long id = it.optLong("id", 0);
                    if (id <= ultimo) continue;
                    avisar(id, it.optString("titulo", ""), it.optString("cuerpo", ""));
                    if (id > ultimo) ultimo = id;
                }
                if (ultimo > sp.getLong("ultimo_aviso", -1)) {
                    sp.edit().putLong("ultimo_aviso", ultimo).apply();
                }
            }
        } catch (Exception e) {
            // sin internet o respuesta rara: se reintenta en el próximo ciclo
        } finally {
            if (cn != null) try { cn.disconnect(); } catch (Exception e) { }
        }
    }
}
