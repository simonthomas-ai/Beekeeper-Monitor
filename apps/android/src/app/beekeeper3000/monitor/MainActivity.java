// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import android.Manifest;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.MediaStore;
import android.view.Gravity;
import android.view.ViewGroup;
import android.webkit.GeolocationPermissions;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Hülle der Beekeeper-Monitor-PWA für Android: ein einziger Vollbild-WebView, der die mitgelieferte Nutzlast unter der
 * reinen App-Adresse ausliefert (AssetServer). Es wird nie etwas aus dem Netz geladen; fremde Adressen werden blockiert,
 * https-Links öffnen im Browser des Geräts. Kamera, Mikrofon, Standort, Fotoauswahl, Benachrichtigungen und Dateiexport
 * sind über Android-Berechtigungen und die Brücke (bridge/android-bridge.js) angebunden.
 */
public final class MainActivity extends Activity {
    private static final int REQ_PERMISSIONS = 100;
    private static final int REQ_FILE = 101;
    private static final int REQ_SAVE = 102;
    private static final String PAGE = AssetServer.ORIGIN + "/";

    private WebView web;
    private AssetServer server;
    private Notifier notifier;
    private ExportBuffer export;
    private String mode = "entwurf";
    private volatile String currentUrl = "";
    private final Handler ui = new Handler(Looper.getMainLooper());

    private interface PermissionResult {
        void done(Set<String> granted);
    }

    private PermissionResult permissionResult;
    private ValueCallback<Uri[]> chooserCallback;
    private File photoFile;

    // ───────────────────────────── Lebenszyklus ─────────────────────────────

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(0xFF20563A);
        notifier = new Notifier(this);
        File exportDir = new File(getCacheDir(), "export");
        ExportBuffer.sweep(exportDir);
        export = new ExportBuffer(exportDir);
        sweepPhotos();
        server = new AssetServer(new AssetServer.Source() {
            @Override
            public InputStream payload(String relativePath) throws IOException {
                return getAssets().open("payload/" + relativePath);
            }

            @Override
            public InputStream bridge() throws IOException {
                return getAssets().open("bridge/android-bridge.js");
            }
        });
        try {
            mode = BuildInfo.mode(new String(AssetServer.readAll(getAssets().open("payload/payload-manifest.json")), "UTF-8"));
        } catch (IOException e) {
            mode = "entwurf";
        }
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        if (!"release".equals(mode)) {
            TextView banner = new TextView(this);
            banner.setText("ENTWURF – Rechtstexte unvollständig, nicht weitergeben");
            banner.setTextColor(Color.WHITE);
            banner.setBackgroundColor(0xFFB3261E);
            banner.setGravity(Gravity.CENTER);
            banner.setTextSize(12);
            banner.setPadding(8, 6, 8, 6);
            root.addView(banner, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        }
        try {
            web = new WebView(this);
        } catch (Throwable t) {
            TextView problem = new TextView(this);
            problem.setPadding(32, 48, 32, 32);
            problem.setText("Der „Android System WebView“ fehlt oder ist deaktiviert. Bitte im Play Store bzw. in den Einstellungen "
                    + "aktivieren oder aktualisieren und die App neu starten.");
            root.addView(problem);
            setContentView(root);
            return;
        }
        configure(web);
        root.addView(web, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        setContentView(root);
        if (state != null) {
            web.restoreState(state);
        }
        if (web.getUrl() == null) {
            web.loadUrl(PAGE);
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        if (web != null) {
            web.saveState(state);
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) {
            web.onResume();
        }
    }

    @Override
    protected void onPause() {
        if (web != null) {
            web.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (export != null) {
            export.abort();
        }
        if (web != null) {
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) {
            web.goBack();
        } else {
            super.onBackPressed();
        }
    }

    // ───────────────────────────── WebView ─────────────────────────────

    private void configure(WebView view) {
        WebSettings settings = view.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setGeolocationEnabled(true);
        settings.setSupportMultipleWindows(false);
        settings.setSaveFormData(false);
        settings.setBuiltInZoomControls(false);
        settings.setUserAgentString(settings.getUserAgentString() + " BeekeeperMonitorAndroid");
        WebView.setWebContentsDebuggingEnabled(false);
        view.addJavascriptInterface(new Bridge(), "BeekeeperAndroid");
        view.setWebViewClient(new AppClient());
        view.setWebChromeClient(new AppChrome());
        view.setBackgroundColor(0xFFF5F8F3);
    }

    private final class AppClient extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            AssetServer.Result result = server.handle(request.getMethod(), request.getUrl().toString());
            InputStream body = new java.io.ByteArrayInputStream(result.body);
            Map<String, String> headers = new HashMap<String, String>(result.headers);
            WebResourceResponse response = new WebResourceResponse(result.mime, result.encoding, body);
            response.setStatusCodeAndReasonPhrase(result.status, result.reason);
            response.setResponseHeaders(headers);
            return response;
        }

        // Die Variante mit WebResourceRequest gibt es erst ab Android 7; ab dort ruft sie standardmäßig diese hier auf.
        @Override
        public boolean shouldOverrideUrlLoading(WebView view, String url) {
            if (AssetServer.isAppUrl(url)) {
                return false;
            }
            Uri target = Uri.parse(url == null ? "" : url);
            if ("https".equalsIgnoreCase(target.getScheme()) && target.getUserInfo() == null && target.getHost() != null) {
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, target));
                } catch (ActivityNotFoundException e) {
                    Toast.makeText(MainActivity.this, "Kein Browser zum Öffnen gefunden.", Toast.LENGTH_LONG).show();
                }
            }
            return true; // alles andere (http, file, intent, javascript …) wird nicht geöffnet
        }

        @Override
        public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
            currentUrl = url == null ? "" : url;
        }

        @Override
        public void doUpdateVisitedHistory(WebView view, String url, boolean isReload) {
            currentUrl = url == null ? "" : url;
        }
    }

    private boolean isOwnOrigin(Uri origin) {
        return origin != null && "https".equalsIgnoreCase(origin.getScheme()) && AssetServer.HOST.equalsIgnoreCase(origin.getHost());
    }

    private final class AppChrome extends WebChromeClient {
        @Override
        public void onPermissionRequest(final PermissionRequest request) {
            if (!isOwnOrigin(request.getOrigin())) {
                request.deny();
                return;
            }
            final List<String> web = new ArrayList<String>();
            final List<String> android = new ArrayList<String>();
            for (String resource : request.getResources()) {
                if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)) {
                    web.add(resource);
                    android.add(Manifest.permission.CAMERA);
                } else if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource)) {
                    web.add(resource);
                    android.add(Manifest.permission.RECORD_AUDIO);
                }
            }
            if (web.isEmpty()) {
                request.deny();
                return;
            }
            ask(android.toArray(new String[0]), new PermissionResult() {
                @Override
                public void done(Set<String> granted) {
                    List<String> allowed = new ArrayList<String>();
                    for (String resource : web) {
                        String need = PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource) ? Manifest.permission.CAMERA
                                : Manifest.permission.RECORD_AUDIO;
                        if (granted.contains(need)) {
                            allowed.add(resource);
                        }
                    }
                    if (allowed.isEmpty()) {
                        request.deny();
                    } else {
                        request.grant(allowed.toArray(new String[0]));
                    }
                }
            });
        }

        @Override
        public void onGeolocationPermissionsShowPrompt(final String origin, final GeolocationPermissions.Callback callback) {
            if (!isOwnOrigin(Uri.parse(origin))) {
                callback.invoke(origin, false, false);
                return;
            }
            ask(new String[] {Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, new PermissionResult() {
                @Override
                public void done(Set<String> granted) {
                    callback.invoke(origin, !granted.isEmpty(), false);
                }
            });
        }

        @Override
        public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, final FileChooserParams params) {
            if (chooserCallback != null) {
                chooserCallback.onReceiveValue(null);
            }
            chooserCallback = callback;
            final boolean wantsImage = acceptsImages(params.getAcceptTypes());
            if (wantsImage) {
                ask(new String[] {Manifest.permission.CAMERA}, new PermissionResult() {
                    @Override
                    public void done(Set<String> granted) {
                        launchChooser(params, granted.contains(Manifest.permission.CAMERA));
                    }
                });
            } else {
                launchChooser(params, false);
            }
            return true;
        }
    }

    // ───────────────────────────── Berechtigungen ─────────────────────────────

    private boolean has(String permission) {
        return getPackageManager().checkPermission(permission, getPackageName()) == PackageManager.PERMISSION_GRANTED;
    }

    private void ask(String[] permissions, PermissionResult result) {
        Set<String> granted = new HashSet<String>();
        List<String> missing = new ArrayList<String>();
        for (String permission : permissions) {
            if (has(permission)) {
                granted.add(permission);
            } else {
                missing.add(permission);
            }
        }
        if (missing.isEmpty() || Build.VERSION.SDK_INT < 23 || permissionResult != null) {
            result.done(granted);
            return;
        }
        permissionResult = result;
        requestPermissions(missing.toArray(new String[0]), REQ_PERMISSIONS);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] permissions, int[] results) {
        if (code != REQ_PERMISSIONS) {
            return;
        }
        PermissionResult callback = permissionResult;
        permissionResult = null;
        if (callback == null) {
            return;
        }
        Set<String> granted = new HashSet<String>();
        for (int i = 0; i < permissions.length; i++) {
            if (i < results.length && results[i] == PackageManager.PERMISSION_GRANTED) {
                granted.add(permissions[i]);
            }
        }
        callback.done(granted);
    }

    // ───────────────────────────── Fotoauswahl ─────────────────────────────

    private static boolean acceptsImages(String[] types) {
        if (types == null || types.length == 0) {
            return false;
        }
        for (String type : types) {
            String t = type == null ? "" : type.toLowerCase(java.util.Locale.ROOT);
            if (t.startsWith("image/") || t.equals(".jpg") || t.equals(".jpeg") || t.equals(".png") || t.equals(".webp")) {
                return true;
            }
        }
        return false;
    }

    private void sweepPhotos() {
        File[] old = PhotoProvider.photoDir(this).listFiles();
        if (old != null) {
            for (File file : old) {
                file.delete();
            }
        }
    }

    private Intent cameraIntent() {
        Intent intent = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
        if (intent.resolveActivity(getPackageManager()) == null) {
            return null;
        }
        File dir = PhotoProvider.photoDir(this);
        dir.mkdirs();
        photoFile = new File(dir, "aufnahme-" + Long.toHexString(System.nanoTime()) + ".jpg");
        Uri uri = PhotoProvider.uriFor(photoFile);
        intent.putExtra(MediaStore.EXTRA_OUTPUT, uri);
        intent.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
        intent.setClipData(ClipData.newRawUri("Foto", uri));
        return intent;
    }

    private void launchChooser(WebChromeClient.FileChooserParams params, boolean withCamera) {
        photoFile = null;
        Intent chooser = new Intent(Intent.ACTION_CHOOSER);
        chooser.putExtra(Intent.EXTRA_INTENT, params.createIntent());
        chooser.putExtra(Intent.EXTRA_TITLE, "Datei oder Foto wählen");
        if (withCamera) {
            Intent camera = cameraIntent();
            if (camera != null) {
                chooser.putExtra(Intent.EXTRA_INITIAL_INTENTS, new Intent[] {camera});
            }
        }
        try {
            startActivityForResult(chooser, REQ_FILE);
        } catch (ActivityNotFoundException e) {
            ValueCallback<Uri[]> callback = chooserCallback;
            chooserCallback = null;
            if (callback != null) {
                callback.onReceiveValue(null);
            }
            Toast.makeText(this, "Keine App zum Auswählen von Dateien gefunden.", Toast.LENGTH_LONG).show();
        }
    }

    @Override
    protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request == REQ_FILE) {
            ValueCallback<Uri[]> callback = chooserCallback;
            chooserCallback = null;
            if (callback == null) {
                return;
            }
            Uri[] uris = null;
            if (result == RESULT_OK) {
                boolean empty = data == null || (data.getData() == null && data.getClipData() == null);
                if (empty) {
                    if (photoFile != null && photoFile.length() > 0) {
                        uris = new Uri[] {PhotoProvider.uriFor(photoFile)};
                    }
                } else {
                    uris = WebChromeClient.FileChooserParams.parseResult(result, data);
                }
            }
            callback.onReceiveValue(uris);
        } else if (request == REQ_SAVE) {
            finishSave(result == RESULT_OK && data != null ? data.getData() : null);
        }
    }

    // ───────────────────────────── Dateiexport ─────────────────────────────

    private void startSaveDialog() {
        File file = export.file();
        if (file == null) {
            return;
        }
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.setType(export.mime());
        intent.putExtra(Intent.EXTRA_TITLE, export.name());
        try {
            startActivityForResult(intent, REQ_SAVE);
        } catch (ActivityNotFoundException e) {
            export.abort();
            Toast.makeText(this, "Keine App zum Speichern von Dateien gefunden.", Toast.LENGTH_LONG).show();
        }
    }

    private void finishSave(final Uri target) {
        final File file = export.file();
        final String name = export.name();
        if (target == null || file == null) {
            export.abort();
            Toast.makeText(this, "Speichern abgebrochen.", Toast.LENGTH_SHORT).show();
            return;
        }
        new Thread(new Runnable() {
            @Override
            public void run() {
                boolean ok = false;
                try {
                    OutputStream out = getContentResolver().openOutputStream(target, "w");
                    if (out != null) {
                        InputStream in = new FileInputStream(file);
                        try {
                            byte[] buffer = new byte[65536];
                            int n;
                            while ((n = in.read(buffer)) > 0) {
                                out.write(buffer, 0, n);
                            }
                            ok = true;
                        } finally {
                            in.close();
                            out.close();
                        }
                    }
                } catch (IOException e) {
                    ok = false;
                } catch (SecurityException e) {
                    ok = false;
                }
                final boolean success = ok;
                ui.post(new Runnable() {
                    @Override
                    public void run() {
                        export.abort();
                        Toast.makeText(MainActivity.this, success ? "Gespeichert: " + name : "Speichern fehlgeschlagen.",
                                Toast.LENGTH_LONG).show();
                    }
                });
            }
        }).start();
    }

    // ───────────────────────────── Brücke zur Seite ─────────────────────────────

    /** Wird von bridge/android-bridge.js aufgerufen. Läuft auf einem Hintergrund-Thread; nur die eigene App-Seite wird bedient. */
    public final class Bridge {
        private boolean trusted() {
            return AssetServer.isAppUrl(currentUrl);
        }

        @JavascriptInterface
        public String notificationPermission() {
            return trusted() ? notifier.permission() : "denied";
        }

        @JavascriptInterface
        public void requestNotificationPermission(final String id) {
            if (!trusted() || id == null || !id.matches("[a-z0-9]{1,40}")) {
                return;
            }
            ui.post(new Runnable() {
                @Override
                public void run() {
                    if ("denied".equals(notifier.permission())) {
                        notifier.openSystemSettings();
                    } else {
                        notifier.ensureChannel();
                    }
                    ui.postDelayed(new Runnable() {
                        @Override
                        public void run() {
                            resolve(id, notifier.permission());
                        }
                    }, 700);
                }
            });
        }

        @JavascriptInterface
        public void notify(String title, String body, String tag) {
            if (!trusted()) {
                return;
            }
            notifier.show(clip(title, 120), clip(body, 500), clip(tag, 60));
        }

        @JavascriptInterface
        public String saveBegin(String name, String mime) {
            return trusted() && export.begin(name, mime) ? "ok" : "error";
        }

        @JavascriptInterface
        public String saveChunk(String base64) {
            return trusted() && export.chunk(base64) ? "ok" : "error";
        }

        @JavascriptInterface
        public String saveEnd() {
            if (!trusted() || !export.end()) {
                return "error";
            }
            ui.post(new Runnable() {
                @Override
                public void run() {
                    startSaveDialog();
                }
            });
            return "ok";
        }

        @JavascriptInterface
        public void saveAbort() {
            export.abort();
        }

        @JavascriptInterface
        public String info() {
            return "{\"platform\":\"android\",\"sdk\":" + Build.VERSION.SDK_INT + ",\"mode\":\"" + mode + "\"}";
        }

        private String clip(String text, int max) {
            String value = text == null ? "" : text;
            return value.length() > max ? value.substring(0, max) : value;
        }

        private void resolve(String id, String value) {
            if (web != null) {
                web.evaluateJavascript("window.__bmResolve&&window.__bmResolve('" + id + "','" + value + "')", null);
            }
        }
    }
}
