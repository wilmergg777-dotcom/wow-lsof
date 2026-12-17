package cu.klikcuba.tienda;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
import android.webkit.GeolocationPermissions;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.Charset;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** App oficial de la tienda KlikCuba: envuelve la web en un WebView.
 *  URL de la tienda: https://astroio.duckdns.org/violetero/index.php
 *
 *  Novedades v2.3 (versión ROBUSTA: la app NUNCA se cierra sola):
 *  - Todo el arranque está protegido: si un módulo falla (menú, avisos,
 *    red, versión…), la tienda se abre igual. Un fallo interno nunca
 *    vuelve a tumbar la app.
 *  - Capturador de crashes: si algo falla de verdad, el error se guarda
 *    dentro del teléfono y la próxima vez se muestra una pantalla con el
 *    detalle y botones «Copiar» y «Borrar e iniciar» (antes el reporte se
 *    perdía y la app parecía que "se cerraba sola" sin decir nada).
 *  - Vista SIEMPRE al ancho del teléfono (wide viewport apagado).
 *  - Barra de progreso real arriba mientras carga la página.
 *  - Aviso de nueva versión disponible (consulta api-version.php).
 *  - Ubicación: la web solo recibe la ubicación si el usuario acepta el
 *    permiso del sistema (diálogo de Android).
 *  - Avisos de la tienda: consulta cada minuto mientras la app está
 *    abierta (api-notificaciones.php con la cookie de sesión) y entrega
 *    también lo pendiente apenas vuelve el internet. */
public class MainActivity extends Activity {

    private static final String BASE_URL = "https://astroio.duckdns.org/violetero/";
    private static final String START_URL = BASE_URL + "index.php";
    private static final String HOST = "astroio.duckdns.org";
    private static final int FILE_CHOOSER_REQ = 1001;
    private static final int PERM_NOTIF_REQ = 1002;
    private static final int PERM_GEO_REQ = 1003;

    private WebView web;
    private ProgressBar progress;
    private LinearLayout errorView;
    private ValueCallback<Uri[]> fileCallback;
    private boolean online = true;
    private boolean cargada = false;
    /** Última página conocida: para reconstruir el WebView si su motor muere. */
    private String paginaActual = START_URL;
    /** Modo seguro: una sesión sin avisos/versiones/callbacks de red, para
     *  arrancar lo más liviano posible tras un error repetido. */
    private boolean modoSeguro = false;

    /* Menú lateral deslizante */
    private FrameLayout root;
    private LinearLayout drawer;
    private View scrim;
    private View handle;
    private int drawerW;
    private boolean drawerOpen = false;
    private boolean dragging = false;
    private float dragStartX = 0;
    private float dragStartTx = 0;

    /* Avisos de la tienda (consulta en segundo plano mientras la app abre) */
    private static final String API_AVISOS = BASE_URL + "api-notificaciones.php";
    private static final String API_VERSION = BASE_URL + "api-version.php";
    private static final String CANAL_AVISOS = "klikcuba_avisos";
    private static final long INTERVALO_MS = 60_000;
    private static final long INTERVALO_SIN_RED_MS = 5 * 60_000;
    private final Handler hilo = new Handler(Looper.getMainLooper());
    private Runnable ciclo;
    private boolean pollOn = false;
    private boolean consultando = false;
    private boolean versionYaComprobada = false;

    /* Permiso de ubicación pendiente de respuesta del sistema */
    private GeolocationPermissions.Callback geoPendiente;
    private String geoOrigenPendiente;

    /* Pantalla de "sin conexión": reintento programado */
    private Handler timeoutH;
    private Runnable timeoutR;

    /** Opciones del menú lateral: [emoji, nombre, página de la tienda] */
    private static final String[][] MENU = {
        {"\uD83C\uDFE0", "Inicio",                "index.php"},
        {"\uD83C\uDFEA", "Mi mini tienda",        "mi-tienda.php"},
        {"\uD83D\uDCE6", "Mis productos",         "mis-productos.php"},
        {"\u2795",       "Publicar oferta",       "publicar.php"},
        {"\uD83D\uDED2", "Ventas recibidas",      "ventas.php"},
        {"\uD83E\uDDFE", "Mis pedidos",           "pedidos.php"},
        {"\uD83D\uDCB0", "Inversiones y saldo",   "invertir.php"},
        {"\uD83D\uDD14", "Notificaciones",        "notificaciones.php"},
        {"\uD83D\uDD15", "Mis suscripciones",     "suscripciones.php"},
        {"\uD83D\uDEA2", "Mis entregas",          "mis-entregas.php"},
        {"\uD83D\uDEA7", "Soporte",               "soporte.php"},
        {"\uD83D\uDCE2", "Noticias de la tienda", "notificaciones.php"},
        {"\uD83D\uDCF2", "App Android",           "descargar-app.php"},
        {"\uD83D\uDEAA", "Salir",                 "logout.php"},
    };

    @SuppressLint({"SetJavaScriptEnabled", "ClickableViewAccessibility"})
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // El capturador de crashes ya está instalado por KlikApp (Application)
        // desde ANTES de que esta pantalla existiera: cualquier error de Java,
        // incluso durante el arranque, queda guardado y se muestra aquí.

        // Si la última vez la app se cerró por un error, se muestra el
        // reporte con botones (el usuario decide qué hacer) y aquí termina:
        // al pulsar «Borrar e iniciar» la app arranca de nuevo limpia.
        if (mostrarCrashSiExiste()) return;

        construirPantallaPrincipal();

        // Permiso de notificaciones (Android 13+ lo exige en pantalla)
        try {
            if (!modoSeguro && Build.VERSION.SDK_INT >= 33
                    && checkSelfPermission("android.permission.POST_NOTIFICATIONS")
                        != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, PERM_NOTIF_REQ);
            }
        } catch (Throwable t) { /* sin permiso solo no habrá notificaciones */ }

        // Canal de avisos de la tienda
        try { if (!modoSeguro) crearCanalAvisos(); } catch (Throwable t) { }

        // Estado de la red: pantalla de error sin internet + caché offline
        try {
            if (!modoSeguro) {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm != null) {
                cm.registerDefaultNetworkCallback(new ConnectivityManager.NetworkCallback() {
                    @Override public void onAvailable(Network n) {
                        online = true;
                        try { web.getSettings().setCacheMode(WebSettings.LOAD_DEFAULT); } catch (Throwable t) { }
                        arrancarAvisos();
                    }
                    @Override public void onLost(Network n) {
                        online = isConnectedNow();
                        if (!online) {
                            // Sin internet: muestra lo ya guardado (fotos incluidas)
                            try { web.getSettings().setCacheMode(WebSettings.LOAD_CACHE_ELSE_NETWORK); } catch (Throwable t) { }
                        }
                    }
                });
            }
            }
        } catch (Throwable t) { /* la red no es imprescindible para abrir */ }

        online = isConnectedNow();
        try {
            if (web != null) web.getSettings().setCacheMode(online ? WebSettings.LOAD_DEFAULT : WebSettings.LOAD_CACHE_ELSE_NETWORK);
        } catch (Throwable t) { }

        boolean gotoHandled = false;
        try { gotoHandled = handleIntent(getIntent()); } catch (Throwable t) { }
        if (!gotoHandled) {
            String actual = null;
            try { if (web != null) actual = web.getUrl(); } catch (Throwable t) { }
            if (actual == null || actual.length() == 0) {
                paginaActual = START_URL;
                if (online) {
                    try { if (web != null) web.loadUrl(START_URL); } catch (Throwable t) { }
                    try { arrancarTimeoutError(); } catch (Throwable t) { }
                } else {
                    mostrarError();
                }
            }
        }
    }

    /** El motor del WebView (Chromium) murió de forma NATIVA: sin este
     *  método Android mata la app entera (“se cierra sola”). Con v2.4 la
     *  app SOBREVIVE: destruye el visor roto, crea uno nuevo y recarga
     *  la última página. Devolver true le dice a Android “yo me encargo”. */
    private void reconstruirWebView() {
        try {
            try { if (web != null && root != null) root.removeView(web); } catch (Throwable t) { }
            try { if (web != null) web.destroy(); } catch (Throwable t) { }
        } catch (Throwable t) { }
        web = null;
        try {
            web = new WebView(this);
            try { configurarWebView(); } catch (Throwable t) { }
            if (root != null) {
                root.addView(web, new FrameLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
            }
            String destino = (paginaActual == null || paginaActual.length() == 0) ? START_URL : paginaActual;
            try { web.loadUrl(destino); } catch (Throwable t) { }
            try { arrancarTimeoutError(); } catch (Throwable t) { }
        } catch (Throwable t) {
            pantallaWebViewRoto();
        }
    }

    /* ---------- Pantalla principal ---------- */
    private void construirPantallaPrincipal() {
        try {
            root = new FrameLayout(this);
            root.setBackgroundColor(Color.WHITE);

            // Barra de progreso real (horizontal, arriba) mientras carga la página
            try {
                progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
                progress.setMax(100);
                progress.setProgress(5);
                progress.setVisibility(View.GONE);
                FrameLayout.LayoutParams pp = new FrameLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, dp(3));
                pp.gravity = Gravity.TOP;
                progress.setLayoutParams(pp);
                root.addView(progress);
            } catch (Throwable t) { progress = null; /* sigue sin barra */ }

            try {
                web = new WebView(this);
            } catch (Throwable t) {
                // El WebView del teléfono está roto o desactivado: pantalla
                // clara en vez de "se cerró sola".
                pantallaWebViewRoto();
                return;
            }
            try { configurarWebView(); } catch (Throwable t) { /* aun así se intenta cargar */ }
            root.addView(web, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        } catch (Throwable t) {
            pantallaWebViewRoto();
            return;
        }

        buildDrawer(); // si falla, drawer queda null y el resto funciona igual
        if (drawer != null) {
            try {
                root.addView(drawer, new FrameLayout.LayoutParams(
                        drawerW, ViewGroup.LayoutParams.MATCH_PARENT));
                drawer.setTranslationX(-drawerW);
            } catch (Throwable t) { drawer = null; }
        }

        errorView = crearPantallaError();
        if (errorView != null) {
            root.addView(errorView, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        }

        // Borde izquierdo + pestaña violeta: arrastrar para abrir el menú
        try {
            View edge = new View(this);
            View.OnTouchListener swipe = new View.OnTouchListener() {
                @Override
                public boolean onTouch(View v, MotionEvent ev) {
                    if (drawer == null) return false;
                    switch (ev.getActionMasked()) {
                        case MotionEvent.ACTION_DOWN:
                            dragging = true;
                            dragStartX = ev.getRawX();
                            dragStartTx = drawer.getTranslationX();
                            return true;
                        case MotionEvent.ACTION_MOVE:
                            float dx = ev.getRawX() - dragStartX;
                            float tx = Math.max(-drawerW, Math.min(0, dragStartTx + dx));
                            drawer.setTranslationX(tx);
                            float openAmount = 1f + (tx / (float) drawerW); // 0..1
                            if (scrim != null) {
                                scrim.setAlpha(openAmount);
                                if (scrim.getVisibility() != View.VISIBLE) scrim.setVisibility(View.VISIBLE);
                            }
                            return true;
                        case MotionEvent.ACTION_UP:
                        case MotionEvent.ACTION_CANCEL:
                            dragging = false;
                            float moved = ev.getRawX() - dragStartX;
                            if (Math.abs(moved) < 24) { // fue un toque, no un arrastre
                                if (drawerOpen) closeDrawer(); else openDrawer();
                            } else {
                                float tx2 = drawer.getTranslationX();
                                if (tx2 > -drawerW * 0.5f) openDrawer(); else closeDrawer();
                            }
                            return true;
                    }
                    return false;
                }
            };
            edge.setOnTouchListener(swipe);
            root.addView(edge, new FrameLayout.LayoutParams(dp(26), ViewGroup.LayoutParams.MATCH_PARENT));

            handle = new View(this);
            handle.setBackgroundColor(Color.parseColor("#CC7C3AED")); // violeta
            handle.setOnTouchListener(swipe);
            FrameLayout.LayoutParams hp = new FrameLayout.LayoutParams(dp(10), dp(90), Gravity.START | Gravity.CENTER_VERTICAL);
            root.addView(handle, hp);
            handle.setTranslationX(0);
        } catch (Throwable t) { /* sin pestaña igual la app abre */ }

        setContentView(root);
    }

    /** Último recurso si el WebView del teléfono no puede crearse (provider
     *  roto o desactivado): una pantalla clara que explica qué hacer en vez
     *  de que la app "se cierre sola" sin más. */
    private void pantallaWebViewRoto() {
        try {
            LinearLayout box = new LinearLayout(this);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setGravity(Gravity.CENTER);
            box.setBackgroundColor(Color.WHITE);
            box.setPadding(dp(24), dp(24), dp(24), dp(24));
            TextView t = new TextView(this);
            t.setText("La tienda no pudo abrirse porque el visor web del teléfono (Android System WebView) está desactivado o desactualizado.\n\nVe a Play Store (o Ajustes → Aplicaciones) y busca «Android System WebView» para activarlo o actualizarlo. Después abre KlikCuba otra vez.");
            t.setTextSize(15);
            t.setTextColor(Color.parseColor("#374151"));
            t.setGravity(Gravity.CENTER);
            box.addView(t);
            setContentView(box);
        } catch (Throwable t2) {
            // nada más que hacer: sin WebView no hay interfaz posible
        }
    }

    private void configurarWebView() {
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        // Vista SIEMPRE al ancho del teléfono (modo "wide viewport" apagado).
        // Antes, algunas WebViews ignoraban el <meta viewport> de la web y
        // mostraban la página como de escritorio encogida: por eso en el móvil
        // "seguía viéndose igual" y ninguna regla móvil del CSS se aplicaba.
        s.setLoadWithOverviewMode(false);
        s.setUseWideViewPort(false);
        s.setSupportZoom(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setGeolocationEnabled(true);
        // Caché HTTP estándar: con las cabeceras del servidor las fotos
        // quedan guardadas y no se vuelven a bajar (ahorra datos).
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        CookieManager ck = CookieManager.getInstance();
        ck.setAcceptCookie(true);
        ck.setAcceptThirdPartyCookies(web, true);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, String url) {
                try {
                    Uri u = Uri.parse(url);
                    String scheme = u.getScheme() == null ? "" : u.getScheme();
                    if (scheme.equals("http") || scheme.equals("https")) {
                        if (HOST.equals(u.getHost())) return false; // la tienda, dentro de la app
                        abrirExterno(u);
                        return true;
                    }
                    abrirExterno(u);
                    return true; // mailto:, tel:, whatsapp:, intent:, etc.
                } catch (Throwable t) { return false; }
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                cargada = true;
                try { if (url != null && url.startsWith("http")) paginaActual = url; } catch (Throwable t) { }
                pararTimeoutError();
                try { if (progress != null) progress.setVisibility(View.GONE); } catch (Throwable t) { }
                if (online && errorView != null) errorView.setVisibility(View.GONE);
                try { CookieManager.getInstance().flush(); } catch (Throwable t) { }
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest req, WebResourceError err) {
                try { if (req != null && req.isForMainFrame()) mostrarError(); } catch (Throwable t) { }
            }

            // v2.4: rescate del crash NATIVO del motor del WebView. En los
            // teléfonos donde Chromium muere (memoria/versión vieja del visor),
            // antes la app entera se cerraba sola; ahora se reconstruye el
            // visor y la página vuelve a cargar. (API 26+; abajo nunca se
            // llama y no afecta a Android 5/6/7.)
            @Override
            public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail detail) {
                try {
                    reconstruirWebView();
                } catch (Throwable t) {
                    try { pantallaWebViewRoto(); } catch (Throwable t2) { }
                }
                return true; // el proceso de la app NO se mata
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView v, int newProgress) {
                try {
                    if (progress == null) return;
                    if (newProgress >= 100) {
                        progress.setVisibility(View.GONE);
                    } else {
                        progress.setProgress(Math.max(newProgress, 5));
                        progress.setVisibility(View.VISIBLE);
                    }
                } catch (Throwable t) { }
            }

            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params) {
                try {
                    if (fileCallback != null) fileCallback.onReceiveValue(null);
                    fileCallback = cb;
                    startActivityForResult(params.createIntent(), FILE_CHOOSER_REQ);
                    return true;
                } catch (Throwable t) {
                    fileCallback = null;
                    return false;
                }
            }

            // La web solo recibe la ubicación si el usuario acepta el permiso
            // del sistema (en versiones viejas se concedía sin permiso y la
            // app se cerraba sola al pedir el mapa la ubicación).
            @Override
            public void onGeolocationPermissionsShowPrompt(String origin, GeolocationPermissions.Callback cb) {
                try {
                    if (tengoPermisoUbicacion()) { cb.invoke(origin, true, false); return; }
                    geoPendiente = cb;
                    geoOrigenPendiente = origin;
                    requestPermissions(new String[]{
                            "android.permission.ACCESS_FINE_LOCATION",
                            "android.permission.ACCESS_COARSE_LOCATION"}, PERM_GEO_REQ);
                } catch (Throwable t) {
                    try { cb.invoke(origin, false, false); } catch (Throwable t2) { }
                }
            }
        });

        // Descargas (ej: la propia APK desde descargar-app.php) al gestor del sistema
        web.setDownloadListener(new DownloadListener() {
            @Override
            public void onDownloadStart(String url, String ua, String cd, String mime, long len) {
                try {
                    DownloadManager.Request r = new DownloadManager.Request(Uri.parse(url));
                    r.addRequestHeader("User-Agent", ua);
                    String cookies = CookieManager.getInstance().getCookie(url);
                    if (cookies != null) r.addRequestHeader("Cookie", cookies);
                    String name = Uri.parse(url).getLastPathSegment();
                    if (name == null || name.length() == 0) name = "klikcuba-descarga";
                    r.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, name);
                    r.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                    DownloadManager dm = (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                    if (dm != null) dm.enqueue(r);
                } catch (Throwable t) {
                    abrirExterno(Uri.parse(url));
                }
            }
        });
    }

    private void abrirExterno(Uri u) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Throwable t) { }
    }

    private boolean tengoPermisoUbicacion() {
        try {
            if (checkSelfPermission("android.permission.ACCESS_FINE_LOCATION") == PackageManager.PERMISSION_GRANTED
                    || checkSelfPermission("android.permission.ACCESS_COARSE_LOCATION") == PackageManager.PERMISSION_GRANTED) {
                return true;
            }
        } catch (Throwable t) { }
        return false;
    }

    /* ---------- Pantalla de error sin conexión ---------- */
    private LinearLayout crearPantallaError() {
        try {
            LinearLayout ev = new LinearLayout(this);
            ev.setOrientation(LinearLayout.VERTICAL);
            ev.setGravity(Gravity.CENTER);
            ev.setBackgroundColor(Color.WHITE);
            ev.setVisibility(View.GONE);
            TextView t1 = new TextView(this);
            t1.setText(getString(R.string.sin_conexion));
            t1.setTextSize(20);
            t1.setTextColor(Color.parseColor("#4C1D95"));
            t1.setGravity(Gravity.CENTER);
            TextView t2 = new TextView(this);
            t2.setText(getString(R.string.sin_conexion_msj));
            t2.setTextSize(15);
            t2.setTextColor(Color.parseColor("#6B7280"));
            t2.setGravity(Gravity.CENTER);
            t2.setPadding(40, 16, 40, 24);
            Button retry = new Button(this);
            retry.setText(getString(R.string.reintentar));
            retry.setTextColor(Color.WHITE);
            retry.setBackgroundColor(Color.parseColor("#7C3AED"));
            retry.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    try {
                        if (errorView != null) errorView.setVisibility(View.GONE);
                        if (progress != null) progress.setVisibility(View.VISIBLE);
                        cargada = false;
                        if (web != null) web.reload();
                        arrancarTimeoutError();
                    } catch (Throwable t) { }
                }
            });
            ev.addView(t1);
            ev.addView(t2);
            ev.addView(retry, new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            return ev;
        } catch (Throwable t) { return null; }
    }

    private void mostrarError() {
        try { if (progress != null) progress.setVisibility(View.GONE); } catch (Throwable t) { }
        try {
            if (errorView != null && (!online || !isConnectedNow())) errorView.setVisibility(View.VISIBLE);
        } catch (Throwable t) { }
    }

    /** Si la primera página no carga en 15 segundos se muestra el aviso de
     *  conexión (antes la app se quedaba en blanco sin decir nada). */
    private void arrancarTimeoutError() {
        try {
            pararTimeoutError();
            if (timeoutH == null) timeoutH = new Handler(Looper.getMainLooper());
            if (timeoutR == null) {
                timeoutR = new Runnable() {
                    @Override public void run() {
                        if (!cargada) mostrarError();
                    }
                };
            }
            timeoutH.postDelayed(timeoutR, 15000);
        } catch (Throwable t) { }
    }

    private void pararTimeoutError() {
        try { if (timeoutH != null && timeoutR != null) timeoutH.removeCallbacks(timeoutR); } catch (Throwable t) { }
    }

    /* ---------- Construcción del menú lateral ---------- */
    private void buildDrawer() {
        try {
            float den = getResources().getDisplayMetrics().density;
            drawerW = Math.min(dp(310), (int) (getResources().getDisplayMetrics().widthPixels * 0.85f));
            drawer = new LinearLayout(this);
            drawer.setOrientation(LinearLayout.VERTICAL);
            drawer.setBackgroundColor(Color.WHITE);
            drawer.setElevation(12 * den);

            // Cabecera violeta
            LinearLayout head = new LinearLayout(this);
            head.setOrientation(LinearLayout.VERTICAL);
            head.setBackgroundColor(Color.parseColor("#7C3AED"));
            head.setPadding(dp(20), dp(28), dp(20), dp(24));
            TextView brand = new TextView(this);
            brand.setText("KlikCuba");
            brand.setTextSize(24);
            brand.setTextColor(Color.WHITE);
            TextView sub = new TextView(this);
            sub.setText("Tu tienda, siempre contigo");
            sub.setTextSize(13);
            sub.setTextColor(Color.parseColor("#E9D5FF"));
            head.addView(brand);
            head.addView(sub);
            drawer.addView(head, new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

            // Opciones (deslizables con el dedo dentro del menú)
            ScrollView sc = new ScrollView(this);
            sc.setVerticalScrollBarEnabled(false);
            LinearLayout list = new LinearLayout(this);
            list.setOrientation(LinearLayout.VERTICAL);
            for (final String[] item : MENU) {
                LinearLayout row = new LinearLayout(this);
                row.setOrientation(LinearLayout.HORIZONTAL);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(18), dp(14), dp(12), dp(14));
                row.setClickable(true);
                TextView ic = new TextView(this);
                ic.setText(item[0]);
                ic.setTextSize(20);
                ic.setPadding(0, 0, dp(14), 0);
                TextView lb = new TextView(this);
                lb.setText(item[1]);
                lb.setTextSize(16);
                lb.setTextColor(Color.parseColor("#1F2937"));
                row.addView(ic);
                row.addView(lb);
                row.setOnClickListener(new View.OnClickListener() {
                    @Override public void onClick(View v) {
                        closeDrawer();
                        openPage(item[2]);
                    }
                });
                // Separador fino
                View sep = new View(this);
                sep.setBackgroundColor(Color.parseColor("#F1EDFB"));
                LinearLayout.LayoutParams sepp = new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, Math.max(1, dp(1)));
                list.addView(row, new LinearLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
                list.addView(sep, sepp);
            }
            sc.addView(list, new ScrollView.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            drawer.addView(sc, new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        } catch (Throwable t) {
            drawer = null; // la app funciona igual, solo sin menú lateral
        }
    }

    private void openDrawer() {
        if (drawer == null) return;
        try {
            drawerOpen = true;
            if (scrim != null) {
                scrim.setVisibility(View.VISIBLE);
                scrim.animate().alpha(1f).setDuration(180).start();
            }
            drawer.animate().translationX(0).setDuration(220).start();
        } catch (Throwable t) { }
    }

    private void closeDrawer() {
        if (drawer == null) return;
        try {
            if (!drawerOpen && drawer.getTranslationX() <= -drawerW + 1) {
                if (scrim != null) scrim.setVisibility(View.GONE);
                return;
            }
            drawerOpen = false;
            if (scrim != null) {
                scrim.animate().alpha(0f).setDuration(180).withEndAction(new Runnable() {
                    @Override public void run() {
                        try { if (!drawerOpen && scrim != null) scrim.setVisibility(View.GONE); } catch (Throwable t) { }
                    }
                }).start();
            }
            drawer.animate().translationX(-drawerW).setDuration(220).start();
        } catch (Throwable t) { }
    }

    /* ---------- Páginas de la tienda ---------- */
    private void openPage(String page) {
        if (page == null) return;
        if (page.startsWith("logout")) {
            // Salir: la web cierra la sesión y muestra el acceso
            try { CookieManager.getInstance().flush(); } catch (Throwable t) { }
        }
        online = isConnectedNow();
        if (online || page.startsWith("logout")) {
            try { errorViewHide(); } catch (Throwable t) { }
            try { if (progress != null) { progress.setProgress(5); progress.setVisibility(View.VISIBLE); } } catch (Throwable t) { }
            try { paginaActual = BASE_URL + page; } catch (Throwable t) { }
            try { if (web != null) web.loadUrl(BASE_URL + page); } catch (Throwable t) { }
            if (!page.startsWith("logout")) try { arrancarTimeoutError(); } catch (Throwable t) { }
        } else {
            mostrarError();
        }
    }

    private void errorViewHide() {
        try { if (errorView != null) errorView.setVisibility(View.GONE); } catch (Throwable t) { }
    }

    /** Abre una página pedida por una notificación (extra "goto").
     *  Devuelve true si la intención traía una página que abrir. */
    private boolean handleIntent(Intent in) {
        if (in == null) return false;
        try {
            String gotoPage = in.getStringExtra("goto");
            if (gotoPage != null && gotoPage.length() > 0) {
                openPage(gotoPage);
                return true;
            }
        } catch (Throwable t) { }
        return false;
    }

    private boolean isConnectedNow() {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm == null) return false;
            Network n = cm.getActiveNetwork();
            if (n == null) return false;
            NetworkCapabilities c = cm.getNetworkCapabilities(n);
            return c != null && c.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET);
        } catch (Throwable t) { return true; }
    }

    private int dp(int v) {
        try { return Math.round(v * getResources().getDisplayMetrics().density); }
        catch (Throwable t) { return v; }
    }

    private int versionActual() {
        try {
            return getPackageManager().getPackageInfo(getPackageName(), 0).versionCode;
        } catch (Throwable t) { return 0; }
    }

    /* ============================================================
     * Capturador de crashes: ahora vive en KlikApp (Application) y
     * se instala ANTES de que esta pantalla exista, de modo que
     * también cubre fallos del propio arranque. Aquí solo queda la
     * pantalla que MUESTRA el reporte del último error.
     * ============================================================ */

    /** Muestra el reporte del último crash (si lo hay). Devuelve true si
     *  se mostró y NO hay que abrir la tienda en esta arranque.
     *  Un crash guardado de una versión anterior de la app se ignora. */
    private boolean mostrarCrashSiExiste() {
        String texto = "";
        try {
            FileInputStream in = openFileInput("klikcuba_crash.txt");
            BufferedReader br = new BufferedReader(new InputStreamReader(in, Charset.forName("UTF-8")));
            StringBuilder sb = new StringBuilder();
            String ln;
            while ((ln = br.readLine()) != null) sb.append(ln).append('\n');
            br.close();
            texto = sb.toString();
        } catch (Throwable t) {
            return false; // no hay crash guardado: arranque normal
        }
        try {
            if (texto.trim().length() == 0) { deleteFile("klikcuba_crash.txt"); return false; }
            // El crash era de otra versión de la app: ya está viejo, se borra
            if (!texto.contains("(código " + versionActual() + ")")) {
                deleteFile("klikcuba_crash.txt");
                return false;
            }

            ScrollView sc = new ScrollView(this);
            sc.setBackgroundColor(Color.WHITE);
            LinearLayout box = new LinearLayout(this);
            box.setOrientation(LinearLayout.VERTICAL);
            box.setPadding(dp(20), dp(24), dp(20), dp(20));

            TextView titulo = new TextView(this);
            titulo.setText(getString(R.string.crash_titulo));
            titulo.setTextSize(19);
            titulo.setTextColor(Color.parseColor("#B91C1C"));
            TextView msj = new TextView(this);
            msj.setText(getString(R.string.crash_msj));
            msj.setTextSize(14);
            msj.setTextColor(Color.parseColor("#6B7280"));
            msj.setPadding(0, dp(10), 0, dp(12));

            TextView det = new TextView(this);
            det.setText(texto);
            det.setTextSize(11);
            det.setTypeface(android.graphics.Typeface.MONOSPACE);
            det.setTextColor(Color.parseColor("#374151"));
            det.setTextIsSelectable(true);

            Button copiar = new Button(this);
            copiar.setText(getString(R.string.crash_copiar));
            copiar.setTextColor(Color.WHITE);
            copiar.setBackgroundColor(Color.parseColor("#7C3AED"));
            copiar.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) { copiarCrash(); }
            });

            Button iniciar = new Button(this);
            iniciar.setText(getString(R.string.crash_borrar));
            iniciar.setTextColor(Color.WHITE);
            iniciar.setBackgroundColor(Color.parseColor("#374151"));
            iniciar.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) {
                    try { deleteFile("klikcuba_crash.txt"); } catch (Throwable t) { }
                    recreate(); // vuelve a onCreate ya sin el reporte
                }
            });

            // v2.4: modo seguro — arranque mínimo (sin avisos, sin versión,
            // sin callbacks de red). Sirve cuando el error parece repetirse:
            // la app abre y de ahí se ve si el problema venía de un módulo.
            Button seguro = new Button(this);
            seguro.setText(getString(R.string.crash_seguro));
            seguro.setTextColor(Color.WHITE);
            seguro.setBackgroundColor(Color.parseColor("#6B7280"));
            seguro.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) {
                    try { deleteFile("klikcuba_crash.txt"); } catch (Throwable t) { }
                    modoSeguro = true; // solo dura esta sesión (en memoria)
                    recreate();
                }
            });

            box.addView(titulo);
            box.addView(msj);
            box.addView(det);
            box.addView(copiar, new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            box.addView(iniciar, new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            box.addView(seguro, new LinearLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
            sc.addView(box);
            setContentView(sc);
            return true;
        } catch (Throwable t) {
            try { deleteFile("klikcuba_crash.txt"); } catch (Throwable t2) { }
            return false;
        }
    }

    private void copiarCrash() {
        try {
            FileInputStream in = openFileInput("klikcuba_crash.txt");
            BufferedReader br = new BufferedReader(new InputStreamReader(in, Charset.forName("UTF-8")));
            StringBuilder sb = new StringBuilder();
            String ln;
            while ((ln = br.readLine()) != null) sb.append(ln).append('\n');
            br.close();
            ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
            if (cm != null) cm.setPrimaryClip(ClipData.newPlainText("klikcuba_crash", sb.toString()));
        } catch (Throwable t) { }
    }

    /* ============================================================
     * Avisos de la tienda: consulta cada minuto mientras la app
     * está abierta, con la MISMA cookie de sesión del WebView.
     * Sin servicio en segundo plano (más simple y a prueba de
     * restricciones de Android 14+): apenas se abre la app o vuelve
     * el internet, consulta al instante y entrega las pendientes.
     * ============================================================ */
    private void crearCanalAvisos() {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (nm == null) return;
        NotificationChannel avisos = new NotificationChannel(CANAL_AVISOS,
                getString(R.string.notif_canal_avisos), NotificationManager.IMPORTANCE_HIGH);
        avisos.setDescription(getString(R.string.notif_canal_avisos_desc));
        nm.createNotificationChannel(avisos);
    }

    private void arrancarAvisos() {
        if (pollOn) { pedirAvisos(); return; } // ya corre: pedir ahora mismo
        pollOn = true;
        if (ciclo == null) {
            ciclo = new Runnable() {
                @Override public void run() {
                    if (!pollOn) return;
                    pedirAvisos();
                    hilo.postDelayed(this, siguienteIntervalo());
                }
            };
        }
        hilo.post(ciclo);
    }

    private void pararAvisos() {
        pollOn = false;
        try { hilo.removeCallbacks(ciclo); } catch (Throwable t) { }
    }

    private long siguienteIntervalo() {
        return isConnectedNow() ? INTERVALO_MS : INTERVALO_SIN_RED_MS;
    }

    private void pedirAvisos() {
        if (consultando || !isConnectedNow()) return;
        consultando = true;
        String ck = null;
        try { ck = CookieManager.getInstance().getCookie(BASE_URL); } catch (Throwable t) { }
        final String cookie = ck;
        new Thread(new Runnable() {
            @Override public void run() {
                try { pedirAvisosRed(cookie); }
                catch (Throwable t) { /* la consulta nunca debe tumbar la app */ }
                finally { consultando = false; }
            }
        }).start();
    }

    private void pedirAvisosRed(String cookie) {
        // Sin sesión guardada no hay nada que consultar (no gastar datos)
        if (cookie == null || !cookie.contains("PHPSESSID")) return;
        HttpURLConnection cn = null;
        try {
            cn = (HttpURLConnection) new URL(API_AVISOS).openConnection();
            cn.setConnectTimeout(10_000);
            cn.setReadTimeout(10_000);
            cn.setRequestProperty("Cookie", cookie);
            cn.setRequestProperty("User-Agent", "KlikCubaApp/2.4 (+avisos)");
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
        } catch (Throwable t) {
            // sin internet o respuesta rara: se reintenta en el próximo ciclo
        } finally {
            if (cn != null) try { cn.disconnect(); } catch (Throwable t) { }
        }
    }

    private void avisar(long id, String titulo, String cuerpo) {
        try {
            NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
            if (nm == null) return;
            if (!nm.areNotificationsEnabled()) return; // sin permiso: no molestar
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
            nm.notify((int) id, n);
        } catch (Throwable t) { /* sin permiso aún o canal raro: no pasa nada */ }
    }

    /* ============================================================
     * Aviso de nueva versión: consulta api-version.php una vez por
     * arranque; si el servidor publica un código MAYOR que el suyo,
     * muestra el diálogo «Actualizar ahora».
     * ============================================================ */
    private void comprobarVersion() {
        if (versionYaComprobada) return;
        versionYaComprobada = true;
        final int propia = versionActual();
        new Thread(new Runnable() {
            @Override public void run() {
                try {
                    HttpURLConnection cn = (HttpURLConnection) new URL(API_VERSION).openConnection();
                    cn.setConnectTimeout(8000);
                    cn.setReadTimeout(8000);
                    int code = cn.getResponseCode();
                    if (code != 200) return;
                    InputStream is = cn.getInputStream();
                    BufferedReader br = new BufferedReader(new InputStreamReader(is, Charset.forName("UTF-8")));
                    StringBuilder sb = new StringBuilder();
                    String ln;
                    while ((ln = br.readLine()) != null) sb.append(ln);
                    br.close();
                    JSONObject o = new JSONObject(sb.toString());
                    if (!o.optBoolean("ok", false)) return;
                    final int servidor = o.optInt("code", 0);
                    final String version = o.optString("version", "");
                    if (servidor <= propia || servidor <= 0) return;
                    runOnUiThread(new Runnable() {
                        @Override public void run() { dialogoNuevaVersion(version); }
                    });
                } catch (Throwable t) {
                    /* si falla la consulta no se molesta al usuario */
                }
            }
        }).start();
    }

    private void dialogoNuevaVersion(final String version) {
        try {
            if (isFinishing() || isDestroyed()) return;
            new AlertDialog.Builder(this)
                    .setTitle(getString(R.string.version_titulo) + " " + version)
                    .setMessage(getString(R.string.version_msj))
                    .setPositiveButton(getString(R.string.version_actualizar), new android.content.DialogInterface.OnClickListener() {
                        @Override public void onClick(android.content.DialogInterface d, int w) {
                            openPage("descargar-app.php");
                        }
                    })
                    .setNegativeButton(getString(R.string.version_luego), null)
                    .show();
        } catch (Throwable t) { /* nunca tumbar la app por el diálogo */ }
    }

    /* ---------- Ciclo de vida ---------- */
    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        try { setIntent(intent); } catch (Throwable t) { }
        try { handleIntent(intent); } catch (Throwable t) { }
    }

    @Override
    protected void onResume() {
        super.onResume();
        try { if (!modoSeguro) arrancarAvisos(); } catch (Throwable t) { }
        try { if (!modoSeguro) comprobarVersion(); } catch (Throwable t) { }
    }

    @Override
    protected void onPause() {
        super.onPause();
        try { CookieManager.getInstance().flush(); } catch (Throwable t) { }
    }

    @Override
    protected void onDestroy() {
        try { pararAvisos(); } catch (Throwable t) { }
        try { pararTimeoutError(); } catch (Throwable t) { }
        try { if (web != null) web.destroy(); } catch (Throwable t) { }
        super.onDestroy();
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == FILE_CHOOSER_REQ && fileCallback != null) {
            try {
                fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, data));
            } catch (Throwable t) { }
            fileCallback = null;
        } else {
            super.onActivityResult(requestCode, resultCode, data);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permisos, int[] resultados) {
        if (requestCode == PERM_GEO_REQ && geoPendiente != null) {
            try {
                boolean ok = false;
                if (resultados != null) {
                    for (int r : resultados) if (r == PackageManager.PERMISSION_GRANTED) { ok = true; break; }
                }
                geoPendiente.invoke(geoOrigenPendiente, ok, false);
            } catch (Throwable t) { }
            geoPendiente = null;
            geoOrigenPendiente = null;
        } else {
            super.onRequestPermissionsResult(requestCode, permisos, resultados);
        }
    }

    @Override
    public void onBackPressed() {
        try {
            if (drawer != null && (drawerOpen || drawer.getTranslationX() > -drawerW + 1)) {
                closeDrawer();
                return;
            }
        } catch (Throwable t) { }
        try {
            if (web != null && web.canGoBack()) { web.goBack(); return; }
        } catch (Throwable t) { }
        super.onBackPressed();
    }
}
