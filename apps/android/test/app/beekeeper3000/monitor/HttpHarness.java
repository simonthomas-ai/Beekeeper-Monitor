// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Map;

/**
 * TESTSTAND: stellt den ECHTEN AssetServer (mit der echten Nutzlast und der echten Brücke) über HTTP auf 127.0.0.1 bereit,
 * damit ein Browser-Test (apps/android/test/bridge.e2e.cjs) dieselbe Auslieferung sieht wie der Android-WebView.
 * Aufruf: java -cp <Klassen> app.beekeeper3000.monitor.HttpHarness <Nutzlast-Ordner> <android-bridge.js> <Port>
 */
public final class HttpHarness {
    private HttpHarness() {
    }

    public static void main(String[] args) throws Exception {
        final Path payload = Paths.get(args[0]).toAbsolutePath();
        final Path bridge = Paths.get(args[1]).toAbsolutePath();
        final AssetServer server = new AssetServer(new AssetServer.Source() {
            @Override
            public InputStream payload(String relativePath) throws IOException {
                Path file = payload.resolve(relativePath).normalize();
                if (!file.startsWith(payload) || !Files.isRegularFile(file)) {
                    throw new java.io.FileNotFoundException(relativePath);
                }
                return Files.newInputStream(file);
            }

            @Override
            public InputStream bridge() throws IOException {
                return Files.newInputStream(bridge);
            }
        });
        HttpServer http = HttpServer.create(new InetSocketAddress(InetAddress.getByName("127.0.0.1"), Integer.parseInt(args[2])), 0);
        http.createContext("/", new com.sun.net.httpserver.HttpHandler() {
            @Override
            public void handle(HttpExchange exchange) throws IOException {
                String raw = exchange.getRequestURI().getRawPath();
                String query = exchange.getRequestURI().getRawQuery();
                String url = AssetServer.ORIGIN + raw + (query == null ? "" : "?" + query);
                AssetServer.Result result = server.handle(exchange.getRequestMethod(), url);
                for (Map.Entry<String, String> header : result.headers.entrySet()) {
                    exchange.getResponseHeaders().add(header.getKey(), header.getValue());
                }
                exchange.getResponseHeaders().add("Content-Type", result.mime + (result.encoding != null ? "; charset=" + result.encoding : ""));
                exchange.sendResponseHeaders(result.status, result.body.length == 0 ? -1 : result.body.length);
                if (result.body.length > 0) {
                    OutputStream out = exchange.getResponseBody();
                    out.write(result.body);
                    out.close();
                }
                exchange.close();
            }
        });
        http.start();
        System.out.println("BEREIT " + http.getAddress().getPort());
    }
}
