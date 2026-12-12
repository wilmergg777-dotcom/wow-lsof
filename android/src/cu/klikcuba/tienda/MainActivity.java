package cu.klikcuba.tienda;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.DownloadManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.DownloadListener;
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

/** App oficial de la tienda KlikCuba: envuelve la web en un WebView.
 *  URL de la tienda: https://astroio.duckdns.org/violetero/index.php
 *
 *  Novedades v1.2:
 *  - Menú lateral deslizante (se abre deslizando desde el borde izquierdo
 *    o arrastrando la pestaña violeta; no son botones fijos).
 *  - Servicio en segundo plano que entrega las notificaciones de la tienda
 *    (NotifService): en tiempo real con internet y apenas vuelve la conexión
 *    entrega las que quedaron pendientes.
 *  - Caché agresiva de fotos: con la cabecera de cache del servidor + la
 *    caché del WebView, las fotos no se vuelven a bajar (ahorra datos) y sin
 *    internet se ven las que ya estaban guardadas. */
public class MainActivity extends Activity {

    private static final String BASE_URL = "https://astroio.duckdns.org/violetero/";
    private static final String START_URL = BASE_URL + "index.php";
    private static final String HOST = "astroio.duckdns.org";
    private static final int FILE_CHOOSER_REQ = 1001;
    private static final int PERM_NOTIF_REQ = 1002;

    private WebView web;
    private ProgressBar progress;
    private LinearLayout errorView;
    private ValueCallback<Uri[]> fileCallback;
    private boolean online = true;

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

        root = new FrameLayout(this);

        web = new WebView(this);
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
        // Caché HTTP estándar: con las cabeceras del servidor las fotos
        // quedan guardadas y no se vuelven a bajar (ahorra datos).
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        CookieManager ck = CookieManager.getInstance();
        ck.setAcceptCookie(true);
        ck.setAcceptThirdPartyCookies(web, true);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, String url) {
                Uri u = Uri.parse(url);
                String scheme = u.getScheme() == null ? "" : u.getScheme();
                if (scheme.equals("http") || scheme.equals("https")) {
                    if (HOST.equals(u.getHost())) return false; // la tienda, dentro de la app
                    try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { }
                    return true;
                }
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { }
                return true; // mailto:, tel:, whatsapp:, intent:, etc.
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                progress.setVisibility(View.GONE);
                if (online) errorView.setVisibility(View.GONE);
                CookieManager.getInstance().flush();
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest req, WebResourceError err) {
                if (req.isForMainFrame()) showError();
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = cb;
                try {
                    startActivityForResult(params.createIntent(), FILE_CHOOSER_REQ);
                } catch (Exception e) {
                    fileCallback = null;
                    return false;
                }
                return true;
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
                } catch (Exception e) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (Exception e2) { }
                }
            }
        });

        root.addView(web, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        root.addView(progress = new ProgressBar(this), new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.CENTER));

        // Pantalla de "sin conexión" con botón Reintentar
        errorView = new LinearLayout(this);
        errorView.setOrientation(LinearLayout.VERTICAL);
        errorView.setGravity(Gravity.CENTER);
        errorView.setBackgroundColor(Color.WHITE);
        errorView.setVisibility(View.GONE);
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
                errorView.setVisibility(View.GONE);
                progress.setVisibility(View.VISIBLE);
                web.reload();
            }
        });
        errorView.addView(t1);
        errorView.addView(t2);
        errorView.addView(retry, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        root.addView(errorView, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        /* ---------- Menú lateral deslizante ---------- */
        scrim = new View(this);
        scrim.setBackgroundColor(Color.parseColor("#99000000")); // negro 60 %
        scrim.setVisibility(View.GONE);
        scrim.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { closeDrawer(); }
        });
        root.addView(scrim, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        buildDrawer();
        root.addView(drawer, new FrameLayout.LayoutParams(
                drawerW, ViewGroup.LayoutParams.MATCH_PARENT));
        drawer.setTranslationX(-drawerW);

        // Borde izquierdo + pestaña violeta: arrastrar para abrir el menú
        View edge = new View(this);
        View.OnTouchListener swipe = new View.OnTouchListener() {
            @Override
            public boolean onTouch(View v, MotionEvent ev) {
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
                        scrim.setAlpha(openAmount);
                        if (scrim.getVisibility() != View.VISIBLE) {
                            scrim.setVisibility(View.VISIBLE);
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
        // La pestaña debe quedar pegada al borde aunque el menú esté cerrado
        handle.setTranslationX(0);

        setContentView(root);

        // Permiso de notificaciones (Android 13+ lo exige en pantalla)
        if (Build.VERSION.SDK_INT >= 33) {
            if (checkSelfPermission("android.permission.POST_NOTIFICATIONS")
                    != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, PERM_NOTIF_REQ);
            }
        }

        // Servicio de avisos en segundo plano (notificaciones de la tienda)
        try {
            Intent si = new Intent(this, NotifService.class);
            if (Build.VERSION.SDK_INT >= 26) startForegroundService(si); else startService(si);
        } catch (Exception e) { /* nunca romper la app por el servicio */ }

        // Estado de la red (API 24+): pantalla de error sin internet + caché offline
        ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
        if (cm != null) {
            cm.registerDefaultNetworkCallback(new ConnectivityManager.NetworkCallback() {
                @Override public void onAvailable(Network n) {
                    online = true;
                    web.getSettings().setCacheMode(WebSettings.LOAD_DEFAULT);
                    kickPoll();
                }
                @Override public void onLost(Network n) {
                    online = isConnectedNow();
                    if (!online) {
                        // Sin internet: muestra lo ya guardado (fotos incluidas)
                        web.getSettings().setCacheMode(WebSettings.LOAD_CACHE_ELSE_NETWORK);
                    }
                }
            });
        }
        online = isConnectedNow();
        web.getSettings().setCacheMode(online ? WebSettings.LOAD_DEFAULT : WebSettings.LOAD_CACHE_ELSE_NETWORK);

        boolean gotoHandled = handleIntent(getIntent());
        if (online) {
            if (!gotoHandled && (web.getUrl() == null || web.getUrl().length() == 0)) web.loadUrl(START_URL);
        } else {
            progress.setVisibility(View.GONE);
            showError();
        }
    }

    /* ---------- Construcción del menú lateral ---------- */
    private void buildDrawer() {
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
    }

    private void openDrawer() {
        drawerOpen = true;
        scrim.setVisibility(View.VISIBLE);
        scrim.animate().alpha(1f).setDuration(180).start();
        drawer.animate().translationX(0).setDuration(220).start();
    }

    private void closeDrawer() {
        if (!drawerOpen && drawer.getTranslationX() <= -drawerW + 1) {
            scrim.setVisibility(View.GONE);
            return;
        }
        drawerOpen = false;
        scrim.animate().alpha(0f).setDuration(180).withEndAction(new Runnable() {
            @Override public void run() { if (!drawerOpen) scrim.setVisibility(View.GONE); }
        }).start();
        drawer.animate().translationX(-drawerW).setDuration(220).start();
    }

    /* ---------- Páginas de la tienda ---------- */
    private void openPage(String page) {
        if (page.startsWith("logout")) {
            // Salir: la web cierra la sesión y muestra el acceso
            CookieManager.getInstance().flush();
        }
        online = isConnectedNow();
        if (online || page.startsWith("logout")) {
            errorView.setVisibility(View.GONE);
            progress.setVisibility(View.VISIBLE);
            web.loadUrl(BASE_URL + page);
        } else {
            showError();
        }
    }

    /** Abre una página pedida por una notificación (extra "goto").
     *  Devuelve true si la intención traía una página que abrir. */
    private boolean handleIntent(Intent in) {
        if (in == null) return false;
        String gotoPage = in.getStringExtra("goto");
        if (gotoPage != null && gotoPage.length() > 0) {
            openPage(gotoPage);
            return true;
        }
        return false;
    }

    private void kickPoll() {
        // Apenas vuelve el internet: pide las notificaciones pendientes
        try {
            Intent i = new Intent(this, NotifService.class);
            i.setAction(NotifService.ACTION_POLL);
            if (Build.VERSION.SDK_INT >= 26) startForegroundService(i); else startService(i);
        } catch (Exception e) { }
    }

    private boolean isConnectedNow() {
        try {
            ConnectivityManager cm = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (cm == null) return false;
            Network n = cm.getActiveNetwork();
            if (n == null) return false;
            NetworkCapabilities c = cm.getNetworkCapabilities(n);
            return c != null && c.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET);
        } catch (Exception e) { return true; }
    }

    private void showError() {
        progress.setVisibility(View.GONE);
        if (!online || !isConnectedNow()) errorView.setVisibility(View.VISIBLE);
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleIntent(intent);
    }

    @Override
    protected void onResume() {
        super.onResume();
        kickPoll(); // al volver a la app, trae los avisos que faltan
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == FILE_CHOOSER_REQ && fileCallback != null) {
            fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(resultCode, data));
            fileCallback = null;
        } else {
            super.onActivityResult(requestCode, resultCode, data);
        }
    }

    @Override
    public void onBackPressed() {
        if (drawerOpen || drawer.getTranslationX() > -drawerW + 1) {
            closeDrawer();
            return;
        }
        if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }

    @Override
    protected void onPause() {
        super.onPause();
        CookieManager.getInstance().flush();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        // El servicio sigue corriendo: los avisos llegan aunque la app esté cerrada
    }
}
