// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import java.io.ByteArrayOutputStream;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;

/**
 * Liefert die App-Nutzlast (die geprüfte PWA) unter der reinen App-Adresse https://app.beekeeper.invalid/ aus – ohne
 * Netzwerk. Alles andere wird mit 403 abgewiesen, damit die Anzeige niemals ins Internet gelangt.
 * Diese Klasse kennt Android nicht und wird deshalb in einer normalen Java-Umgebung getestet (und dort auch über echtes
 * HTTP für den Browser-Test der Brücke).
 */
final class AssetServer {
    static final String HOST = "app.beekeeper.invalid";
    static final String ORIGIN = "https://" + HOST;
    static final String BRIDGE_PATH = "/android-bridge.js";
    /** Dieselbe strenge Inhaltsrichtlinie wie in der Desktop-App. */
    static final String CSP = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
            + "media-src 'self' blob:; font-src 'self'; connect-src 'self'; manifest-src 'self'; worker-src 'none'; object-src 'none'; "
            + "base-uri 'none'; form-action 'none'; frame-ancestors 'none'";
    private static final String BRIDGE_TAG = "<script src=\"" + BRIDGE_PATH + "\"></script>";

    /** Öffnet Dateien der Nutzlast (relativer Pfad mit „/“) bzw. die Brücke. Wirft FileNotFoundException, wenn es sie nicht gibt. */
    interface Source {
        InputStream payload(String relativePath) throws IOException;

        InputStream bridge() throws IOException;
    }

    static final class Result {
        final int status;
        final String reason;
        final String mime;
        final String encoding;
        final Map<String, String> headers;
        final byte[] body;

        Result(int status, String reason, String mime, String encoding, Map<String, String> headers, byte[] body) {
            this.status = status;
            this.reason = reason;
            this.mime = mime;
            this.encoding = encoding;
            this.headers = headers;
            this.body = body;
        }
    }

    private final Source source;

    AssetServer(Source source) {
        this.source = source;
    }

    static boolean isAppUrl(String url) {
        if (url == null) {
            return false;
        }
        String lower = url.toLowerCase(Locale.ROOT);
        if (!lower.startsWith("https://" + HOST)) {
            return false;
        }
        if (lower.length() == ("https://" + HOST).length()) {
            return true;
        }
        char next = lower.charAt(("https://" + HOST).length());
        return next == '/' || next == '?' || next == '#';
    }

    /** Pfad der Adresse (ohne Abfrage/Anker) oder null, wenn es nicht die App-Adresse ist bzw. etwas Verdächtiges enthält. */
    static String pathOf(String url) {
        if (!isAppUrl(url)) {
            return null;
        }
        String rest = url.substring(("https://" + HOST).length());
        int cut = rest.length();
        int q = rest.indexOf('?');
        int h = rest.indexOf('#');
        if (q >= 0) {
            cut = Math.min(cut, q);
        }
        if (h >= 0) {
            cut = Math.min(cut, h);
        }
        rest = rest.substring(0, cut);
        return rest.isEmpty() ? "/" : rest;
    }

    /** Wie in der Desktop-App: Pfad → Dateiname innerhalb der Nutzlast, oder null bei Ausbruchsversuchen. */
    static String resolve(String path) {
        if (path == null || path.isEmpty() || path.charAt(0) != '/') {
            return null;
        }
        String decoded = percentDecode(path);
        if (decoded == null || decoded.indexOf('\0') >= 0 || decoded.indexOf('\\') >= 0) {
            return null;
        }
        String[] parts = decoded.substring(1).split("/", -1);
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < parts.length; i++) {
            String part = parts[i];
            if (part.equals("..") || part.equals(".")) {
                return null;
            }
            if (part.isEmpty() && i != parts.length - 1) {
                return null; // „//“ in der Mitte
            }
            if (i > 0) {
                out.append('/');
            }
            out.append(part);
        }
        String relative = out.toString();
        if (relative.isEmpty() || relative.endsWith("/")) {
            relative += "index.html";
        }
        return relative;
    }

    private static String percentDecode(String text) {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '%') {
                if (i + 2 >= text.length()) {
                    return null;
                }
                int hi = Character.digit(text.charAt(i + 1), 16);
                int lo = Character.digit(text.charAt(i + 2), 16);
                if (hi < 0 || lo < 0) {
                    return null;
                }
                bytes.write((hi << 4) | lo);
                i += 2;
            } else {
                byte[] encoded = String.valueOf(c).getBytes(StandardCharsets.UTF_8);
                if (Character.isHighSurrogate(c) && i + 1 < text.length()) {
                    encoded = text.substring(i, i + 2).getBytes(StandardCharsets.UTF_8);
                    i++;
                }
                bytes.write(encoded, 0, encoded.length);
            }
        }
        return new String(bytes.toByteArray(), StandardCharsets.UTF_8);
    }

    static String mimeFor(String name) {
        String lower = name.toLowerCase(Locale.ROOT);
        int dot = lower.lastIndexOf('.');
        String ext = dot < 0 ? "" : lower.substring(dot);
        switch (ext) {
            case ".html": return "text/html";
            case ".js": return "text/javascript";
            case ".css": return "text/css";
            case ".json": return "application/json";
            case ".webmanifest": return "application/manifest+json";
            case ".svg": return "image/svg+xml";
            case ".png": return "image/png";
            case ".jpg":
            case ".jpeg": return "image/jpeg";
            case ".webp": return "image/webp";
            case ".ico": return "image/x-icon";
            case ".txt": return "text/plain";
            default: return "application/octet-stream";
        }
    }

    private static boolean isText(String mime) {
        return mime.startsWith("text/") || mime.equals("application/json") || mime.equals("application/manifest+json")
                || mime.equals("image/svg+xml");
    }

    private static Map<String, String> securityHeaders() {
        Map<String, String> headers = new LinkedHashMap<String, String>();
        headers.put("Content-Security-Policy", CSP);
        headers.put("X-Content-Type-Options", "nosniff");
        headers.put("Referrer-Policy", "no-referrer");
        headers.put("Cache-Control", "no-store");
        return headers;
    }

    private static Result error(int status, String reason) {
        Map<String, String> headers = securityHeaders();
        return new Result(status, reason, "text/plain", "utf-8", headers, reason.getBytes(StandardCharsets.UTF_8));
    }

    static byte[] readAll(InputStream in) throws IOException {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[16384];
            int n;
            while ((n = in.read(buffer)) > 0) {
                out.write(buffer, 0, n);
            }
            return out.toByteArray();
        } finally {
            in.close();
        }
    }

    /** Fügt die Brücke als erstes Skript in <head> ein (absoluter Pfad, damit auch Unterseiten sie finden). */
    static String injectBridge(String html) {
        int head = indexOfIgnoreCase(html, "<head");
        if (head >= 0) {
            int close = html.indexOf('>', head);
            if (close >= 0) {
                return html.substring(0, close + 1) + BRIDGE_TAG + html.substring(close + 1);
            }
        }
        return BRIDGE_TAG + html;
    }

    private static int indexOfIgnoreCase(String text, String needle) {
        return text.toLowerCase(Locale.ROOT).indexOf(needle);
    }

    Result handle(String method, String url) {
        if (!"GET".equals(method) && !"HEAD".equals(method)) {
            return error(405, "Methode nicht erlaubt");
        }
        if (!isAppUrl(url)) {
            return error(403, "Fremde Adresse blockiert");
        }
        String path = pathOf(url);
        String relative = resolve(path);
        if (relative == null) {
            return error(404, "Nicht gefunden");
        }
        try {
            byte[] body;
            String name;
            if (BRIDGE_PATH.equals(path)) {
                body = readAll(source.bridge());
                name = "android-bridge.js";
            } else {
                body = readAll(source.payload(relative));
                name = relative;
            }
            String mime = mimeFor(name);
            if (mime.equals("text/html")) {
                body = injectBridge(new String(body, StandardCharsets.UTF_8)).getBytes(StandardCharsets.UTF_8);
            }
            if ("HEAD".equals(method)) {
                body = new byte[0];
            }
            return new Result(200, "OK", mime, isText(mime) ? "utf-8" : null, securityHeaders(), body);
        } catch (FileNotFoundException e) {
            return error(404, "Nicht gefunden");
        } catch (IOException e) {
            return error(500, "Lesefehler");
        }
    }
}
