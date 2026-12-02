// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.Collections;
import java.util.Random;

/**
 * Tests der reinen Java-Kerne der Android-App (AssetServer, ExportBuffer, PhotoPaths, BuildInfo) in einer normalen Java-Umgebung.
 * Aufruf: java -cp <Klassen> app.beekeeper3000.monitor.CoreTest
 * Die Android-Klassen (MainActivity, Notifier, PhotoProvider) werden hier NICHT ausgeführt.
 */
public final class CoreTest {
    private static int passed;
    private static int failed;

    private static void check(boolean condition, String message) {
        if (condition) {
            passed++;
        } else {
            failed++;
            System.out.println("  ✘ " + message);
        }
    }

    private static void eq(Object actual, Object expected, String message) {
        check(expected == null ? actual == null : expected.equals(actual), message + " – erwartet <" + expected + ">, erhalten <" + actual + ">");
    }

    private static AssetServer server(final Path payload, final String bridge) {
        return new AssetServer(new AssetServer.Source() {
            @Override
            public InputStream payload(String relativePath) throws IOException {
                Path file = payload.resolve(relativePath);
                if (!Files.isRegularFile(file)) {
                    throw new FileNotFoundException(relativePath);
                }
                return Files.newInputStream(file);
            }

            @Override
            public InputStream bridge() {
                return new ByteArrayInputStream(bridge.getBytes(StandardCharsets.UTF_8));
            }
        });
    }

    private static String text(AssetServer.Result r) {
        return new String(r.body, StandardCharsets.UTF_8);
    }

    static void testResolve() {
        eq(AssetServer.resolve("/"), "index.html", "Wurzel");
        eq(AssetServer.resolve("/app.js"), "app.js", "Datei");
        eq(AssetServer.resolve("/wissen/"), "wissen/index.html", "Verzeichnis");
        eq(AssetServer.resolve("/models/candidates.json"), "models/candidates.json", "Unterordner");
        eq(AssetServer.resolve("/gr%C3%BC%C3%9Fe.html"), "grüße.html", "Umlaute");
        String[] bad = {"/../etc/passwd", "/a/../../etc/passwd", "/%2e%2e/etc/passwd", "/%2E%2E%2Fetc%2Fpasswd", "/..%2f..%2fetc/passwd",
            "/a/%2e%2e/%2e%2e/x", "//etc/passwd", "/\\windows\\win.ini", "/a\\..\\b", "/x%00.html", "/%00", "/./app.js", "/a/./b",
            "/%5c..%5c..%5cwindows", "/%E0%A4%A", "/%", "/%4", "app.js", "", null};
        for (String path : bad) {
            eq(AssetServer.resolve(path), null, "abgelehnt: " + path);
        }
    }

    static void testUrls() {
        check(AssetServer.isAppUrl("https://app.beekeeper.invalid"), "ohne Pfad");
        check(AssetServer.isAppUrl("https://app.beekeeper.invalid/"), "Wurzel");
        check(AssetServer.isAppUrl("HTTPS://APP.BEEKEEPER.INVALID/index.html?x=1#y"), "Groß-/Kleinschreibung, Abfrage, Anker");
        String[] bad = {"http://app.beekeeper.invalid/", "https://app.beekeeper.invalid.evil.com/", "https://app.beekeeper.invalid@evil.com/",
            "https://evil.com/https://app.beekeeper.invalid/", "https://app.beekeeper.invalid:8443/", "https://xapp.beekeeper.invalid/",
            "file:///etc/passwd", "javascript:alert(1)", "data:text/html,x", "", "nicht-url", null};
        for (String url : bad) {
            check(!AssetServer.isAppUrl(url), "keine App-Adresse: " + url);
        }
        eq(AssetServer.pathOf("https://app.beekeeper.invalid/a/b.html?q=1#z"), "/a/b.html", "Pfad ohne Abfrage/Anker");
        eq(AssetServer.pathOf("https://app.beekeeper.invalid"), "/", "leerer Pfad");
        eq(AssetServer.pathOf("https://app.beekeeper.invalid?x=1"), "/", "nur Abfrage");
    }

    static void testHandle() throws IOException {
        Path dir = Files.createTempDirectory("bm-payload");
        Files.write(dir.resolve("index.html"), "<!doctype html><html><head><title>T</title></head><body>Hallo</body></html>".getBytes(StandardCharsets.UTF_8));
        Files.createDirectories(dir.resolve("wissen"));
        Files.write(dir.resolve("wissen/seite.html"), "<HEAD lang=de><meta charset=utf-8></HEAD><p>x</p>".getBytes(StandardCharsets.UTF_8));
        Files.write(dir.resolve("kopflos.html"), "<p>ohne Kopf</p>".getBytes(StandardCharsets.UTF_8));
        Files.write(dir.resolve("app.js"), "console.log(1)".getBytes(StandardCharsets.UTF_8));
        Files.write(dir.resolve("icon.png"), new byte[] {(byte) 0x89, 'P', 'N', 'G', 0, 1, 2});
        Files.write(dir.resolve("manifest.webmanifest"), "{}".getBytes(StandardCharsets.UTF_8));
        AssetServer s = server(dir, "/*bridge*/");
        String base = "https://app.beekeeper.invalid";

        AssetServer.Result root = s.handle("GET", base + "/");
        eq(root.status, 200, "Wurzel Status");
        eq(root.mime, "text/html", "Wurzel Typ");
        eq(root.encoding, "utf-8", "Wurzel Kodierung");
        check(text(root).startsWith("<!doctype html><html><head><script src=\"/android-bridge.js\"></script><title>"), "Brücke ist erstes Skript im Kopf");
        eq(root.headers.get("Content-Security-Policy"), AssetServer.CSP, "CSP");
        eq(root.headers.get("X-Content-Type-Options"), "nosniff", "nosniff");
        check(!root.headers.get("Content-Security-Policy").contains("unsafe-eval") && !root.headers.get("Content-Security-Policy").contains("script-src 'unsafe-inline'"),
              "CSP ohne eval/inline-Skripte");
        check(text(s.handle("GET", base + "/wissen/seite.html")).startsWith("<HEAD lang=de><script src=\"/android-bridge.js\"></script><meta"), "Kopf mit Attributen, Großschreibung");
        check(text(s.handle("GET", base + "/kopflos.html")).startsWith("<script src=\"/android-bridge.js\"></script><p>"), "ohne Kopf: vorangestellt");
        eq(text(s.handle("GET", base + "/android-bridge.js")), "/*bridge*/", "Brücke ausgeliefert");
        eq(s.handle("GET", base + "/android-bridge.js").mime, "text/javascript", "Brücke Typ");
        eq(text(s.handle("GET", base + "/app.js")), "console.log(1)", "Skript unverändert");
        AssetServer.Result png = s.handle("GET", base + "/icon.png");
        eq(png.mime, "image/png", "PNG Typ");
        eq(png.encoding, null, "PNG ohne Kodierung");
        check(Arrays.equals(png.body, new byte[] {(byte) 0x89, 'P', 'N', 'G', 0, 1, 2}), "PNG unverändert");
        eq(s.handle("GET", base + "/manifest.webmanifest").mime, "application/manifest+json", "Manifest Typ");
        eq(s.handle("HEAD", base + "/app.js").body.length, 0, "HEAD ohne Inhalt");
        eq(s.handle("HEAD", base + "/app.js").status, 200, "HEAD Status");
        eq(s.handle("POST", base + "/").status, 405, "POST");
        eq(s.handle("PUT", base + "/app.js").status, 405, "PUT");
        eq(s.handle("GET", "https://example.org/").status, 403, "fremder Host");
        eq(s.handle("GET", "http://app.beekeeper.invalid/").status, 403, "http statt https");
        eq(s.handle("GET", "https://app.beekeeper.invalid.evil.com/").status, 403, "Host mit Anhang");
        eq(s.handle("GET", "file:///etc/passwd").status, 403, "file:");
        eq(s.handle("GET", base + "/nicht-da.html").status, 404, "fehlend");
        eq(s.handle("GET", base + "/%2e%2e/secret").status, 404, "Ausbruch");
        eq(s.handle("GET", base + "/../secret").status, 404, "Ausbruch .. ");
        eq(s.handle("GET", base + "/wissen").status, 404, "Verzeichnis ohne Schrägstrich ist keine Datei");
        check(s.handle("GET", "https://example.org/").headers.containsKey("Content-Security-Policy"), "auch Fehlerseiten tragen die CSP");
        // Eine Nutzlast darf die Brücke nicht überschreiben
        Files.write(dir.resolve("android-bridge.js"), "EVIL".getBytes(StandardCharsets.UTF_8));
        eq(text(s.handle("GET", base + "/android-bridge.js")), "/*bridge*/", "Brücke hat Vorrang vor gleichnamiger Nutzlastdatei");
        // Gleichnamige Brücke auch bei Fehlern der Quelle: Lesefehler → 500
        AssetServer broken = new AssetServer(new AssetServer.Source() {
            @Override
            public InputStream payload(String p) throws IOException {
                throw new IOException("kaputt");
            }

            @Override
            public InputStream bridge() throws IOException {
                throw new IOException("kaputt");
            }
        });
        eq(broken.handle("GET", base + "/").status, 500, "Lesefehler");
    }

    static void testBase64() {
        String[][] vectors = {{"", ""}, {"f", "Zg=="}, {"fo", "Zm8="}, {"foo", "Zm9v"}, {"foob", "Zm9vYg=="}, {"fooba", "Zm9vYmE="}, {"foobar", "Zm9vYmFy"}};
        for (String[] v : vectors) {
            byte[] decoded = ExportBuffer.decodeBase64(v[1]);
            check(decoded != null && new String(decoded, StandardCharsets.UTF_8).equals(v[0]), "Base64 " + v[1]);
        }
        String[] bad = {"Zg=", "Zg", "Z===", "=Zg=", "Zm9v!", "Zm 9v", "Zm9v\n", "Zg==Zg==", "Zm=v", "Zm9", "é", "Zg=a"};
        for (String text : bad) {
            check(ExportBuffer.decodeBase64(text) == null, "Base64 abgelehnt: " + text.replace("\n", "\\n"));
        }
        Random random = new Random(42);
        for (int size : new int[] {1, 2, 3, 4, 100, 1000, 65536, 393216, 393217}) {
            byte[] data = new byte[size];
            random.nextBytes(data);
            String encoded = java.util.Base64.getEncoder().encodeToString(data);
            check(Arrays.equals(ExportBuffer.decodeBase64(encoded), data), "Base64 Zufallsdaten " + size);
        }
    }

    static void testNames() {
        eq(ExportBuffer.safeName("beekeeper-beobachtungen.json"), "beekeeper-beobachtungen.json", "Name unverändert");
        eq(ExportBuffer.safeName("../../etc/passwd"), "passwd", "Pfadteile entfernt");
        eq(ExportBuffer.safeName("C:\\Users\\x\\bericht.csv"), "bericht.csv", "Windows-Pfad");
        eq(ExportBuffer.safeName(".hidden"), "hidden", "führende Punkte");
        eq(ExportBuffer.safeName(""), "download", "leer");
        eq(ExportBuffer.safeName(null), "download", "null");
        eq(ExportBuffer.safeName("a\u0000b\nc.txt"), "abc.txt", "Steuerzeichen");
        eq(ExportBuffer.safeName("a<b>:c\"|?*.txt"), "abc.txt", "verbotene Zeichen");
        eq(ExportBuffer.safeName(String.join("", Collections.nCopies(300, "x"))).length(), 120, "Länge begrenzt");
        eq(ExportBuffer.safeMime("application/json"), "application/json", "MIME");
        eq(ExportBuffer.safeMime("Text/CSV; charset=utf-8"), "text/csv", "MIME mit Parametern");
        eq(ExportBuffer.safeMime("etwas ungültiges"), "application/octet-stream", "MIME ungültig");
        eq(ExportBuffer.safeMime(null), "application/octet-stream", "MIME null");
        eq(ExportBuffer.safeMime("a/b\nX-Header: evil"), "application/octet-stream", "MIME mit Zeilenumbruch");
    }

    static void testBuffer() throws IOException {
        Path dir = Files.createTempDirectory("bm-export");
        ExportBuffer buffer = new ExportBuffer(dir.toFile());
        byte[] data = new byte[3 * 128 * 1024 * 2 + 5];
        new Random(7).nextBytes(data);
        check(buffer.begin("../x.zip", "application/zip"), "begin");
        eq(buffer.name(), "x.zip", "Name bereinigt");
        eq(buffer.mime(), "application/zip", "MIME");
        int step = 3 * 128 * 1024;
        for (int i = 0; i < data.length; i += step) {
            byte[] part = Arrays.copyOfRange(data, i, Math.min(i + step, data.length));
            check(buffer.chunk(java.util.Base64.getEncoder().encodeToString(part)), "Stück " + i);
        }
        check(buffer.file() == null, "während des Schreibens keine fertige Datei");
        check(buffer.end(), "end");
        check(buffer.file() != null && Arrays.equals(Files.readAllBytes(buffer.file().toPath()), data), "Inhalt identisch");
        eq(buffer.size(), (long) data.length, "Größe");
        File kept = buffer.file();
        check(buffer.begin("n.txt", "text/plain"), "zweites begin räumt auf");
        check(!kept.exists(), "alte Datei gelöscht");
        check(!buffer.chunk("***"), "ungültiges Base64 bricht ab");
        check(buffer.file() == null && buffer.name() == null, "nach Abbruch leer");
        check(!buffer.chunk("Zg=="), "chunk ohne begin");
        check(!buffer.end(), "end ohne begin");
        buffer.begin("a.txt", "text/plain");
        buffer.chunk("Zm9v");
        buffer.abort();
        File[] left = dir.toFile().listFiles();
        eq(left == null ? -1 : left.length, 0, "nach abort keine Dateien");
        Files.write(dir.resolve("export-alt.part"), new byte[] {1});
        Files.write(dir.resolve("fremd.txt"), new byte[] {1});
        ExportBuffer.sweep(dir.toFile());
        check(!Files.exists(dir.resolve("export-alt.part")) && Files.exists(dir.resolve("fremd.txt")), "sweep löscht nur eigene Zwischendateien");
    }

    static void testPhotoPaths() throws IOException {
        Path dir = Files.createTempDirectory("bm-photos");
        Path outside = Files.createTempDirectory("bm-outside");
        Files.write(outside.resolve("geheim.jpg"), new byte[] {1});
        Files.createSymbolicLink(dir.resolve("link.jpg"), outside.resolve("geheim.jpg"));
        File ok = PhotoPaths.resolve(dir.toFile(), Arrays.asList("photos", "aufnahme-1a2b.jpg"));
        check(ok != null && ok.getName().equals("aufnahme-1a2b.jpg"), "gültige Foto-Adresse");
        String[][] bad = {{"photos", "../geheim.jpg"}, {"photos", "..%2fgeheim.jpg"}, {"photos", "a/b.jpg"}, {"photos", "x.png"}, {"photos", ".jpg"},
            {"photos", "a..b.jpg"}, {"other", "x.jpg"}, {"photos"}, {"photos", "x.jpg", "y"}, {"photos", "link.jpg"}, {"photos", "x.jpg\u0000"}};
        for (String[] segments : bad) {
            check(PhotoPaths.resolve(dir.toFile(), Arrays.asList(segments)) == null, "abgelehnt: " + Arrays.toString(segments));
        }
        check(PhotoPaths.resolve(dir.toFile(), null) == null, "null");
    }

    static void testBuildInfo() {
        eq(BuildInfo.mode("{\"schema\":1,\"mode\": \"release\",\"files\":[]}"), "release", "release");
        eq(BuildInfo.mode("{\"mode\":\"entwurf\"}"), "entwurf", "entwurf");
        eq(BuildInfo.mode("{}"), "entwurf", "fehlt → Entwurf");
        eq(BuildInfo.mode(null), "entwurf", "null → Entwurf");
        eq(BuildInfo.mode("kaputt"), "entwurf", "kaputt → Entwurf");
        check(BuildInfo.isRelease("{\"mode\":\"release\"}") && !BuildInfo.isRelease("{\"mode\":\"vorschau\"}"), "isRelease");
    }

    public static void main(String[] args) throws Exception {
        testResolve();
        testUrls();
        testHandle();
        testBase64();
        testNames();
        testBuffer();
        testPhotoPaths();
        testBuildInfo();
        System.out.println(passed + " Prüfungen bestanden, " + failed + " fehlgeschlagen.");
        System.exit(failed == 0 ? 0 : 1);
    }
}
