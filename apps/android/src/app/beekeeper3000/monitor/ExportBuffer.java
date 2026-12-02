// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Locale;

/**
 * Nimmt eine Exportdatei Stück für Stück (Base64) von der Seite entgegen und legt sie in den Zwischenspeicher der App.
 * Von dort schreibt die App sie über den Android-Speichern-Dialog an den vom Benutzer gewählten Ort. Kennt Android nicht
 * und wird deshalb in einer normalen Java-Umgebung getestet.
 */
final class ExportBuffer {
    static final long MAX_BYTES = 512L * 1024 * 1024;
    private final File dir;
    private File file;
    private FileOutputStream out;
    private String name;
    private String mime;
    private long size;

    ExportBuffer(File dir) {
        this.dir = dir;
    }

    /** Strikte Base64-Entschlüsselung (Standardalphabet, mit Auffüllzeichen). Gibt null bei jedem Formfehler zurück. */
    static byte[] decodeBase64(String text) {
        int len = text.length();
        if (len % 4 != 0) {
            return null;
        }
        int pad = 0;
        if (len > 0 && text.charAt(len - 1) == '=') {
            pad++;
        }
        if (len > 1 && text.charAt(len - 2) == '=') {
            pad++;
        }
        byte[] result = new byte[len / 4 * 3 - pad];
        int outPos = 0;
        for (int i = 0; i < len; i += 4) {
            int block = 0;
            int valid = 4;
            for (int j = 0; j < 4; j++) {
                char c = text.charAt(i + j);
                int v;
                if (c >= 'A' && c <= 'Z') {
                    v = c - 'A';
                } else if (c >= 'a' && c <= 'z') {
                    v = c - 'a' + 26;
                } else if (c >= '0' && c <= '9') {
                    v = c - '0' + 52;
                } else if (c == '+') {
                    v = 62;
                } else if (c == '/') {
                    v = 63;
                } else if (c == '=' && i + 4 == len && j >= 4 - pad) {
                    v = 0;
                    valid--;
                } else {
                    return null;
                }
                block = (block << 6) | v;
            }
            if (outPos < result.length) {
                result[outPos++] = (byte) (block >> 16);
            }
            if (valid > 2 && outPos < result.length) {
                result[outPos++] = (byte) (block >> 8);
            }
            if (valid > 3 && outPos < result.length) {
                result[outPos++] = (byte) block;
            }
        }
        return outPos == result.length ? result : null;
    }

    /** Dateiname ohne Pfad und Steuerzeichen, höchstens 120 Zeichen; nie leer. */
    static String safeName(String raw) {
        String text = raw == null ? "" : raw;
        text = text.replace('\\', '/');
        int slash = text.lastIndexOf('/');
        if (slash >= 0) {
            text = text.substring(slash + 1);
        }
        StringBuilder clean = new StringBuilder();
        for (int i = 0; i < text.length() && clean.length() < 120; i++) {
            char c = text.charAt(i);
            if (c >= 0x20 && c != 0x7f && "<>:\"|?*".indexOf(c) < 0) {
                clean.append(c);
            }
        }
        String result = clean.toString().trim();
        while (result.startsWith(".")) {
            result = result.substring(1);
        }
        return result.isEmpty() ? "download" : result;
    }

    static String safeMime(String raw) {
        String lower = raw == null ? "" : raw.toLowerCase(Locale.ROOT).trim();
        int semicolon = lower.indexOf(';');
        if (semicolon >= 0) {
            lower = lower.substring(0, semicolon).trim();
        }
        return lower.matches("[a-z0-9][a-z0-9.+-]{0,60}/[a-z0-9][a-z0-9.+-]{0,60}") ? lower : "application/octet-stream";
    }

    synchronized boolean begin(String rawName, String rawMime) {
        abort();
        try {
            if (!dir.isDirectory() && !dir.mkdirs()) {
                return false;
            }
            file = new File(dir, "export-" + Long.toHexString(System.nanoTime()) + ".part");
            out = new FileOutputStream(file);
            name = safeName(rawName);
            mime = safeMime(rawMime);
            size = 0;
            return true;
        } catch (IOException e) {
            abort();
            return false;
        }
    }

    synchronized boolean chunk(String base64) {
        if (out == null || base64 == null) {
            return false;
        }
        byte[] bytes = decodeBase64(base64);
        if (bytes == null || size + bytes.length > MAX_BYTES) {
            abort();
            return false;
        }
        try {
            out.write(bytes);
            size += bytes.length;
            return true;
        } catch (IOException e) {
            abort();
            return false;
        }
    }

    /** Schließt ab. Die Datei bleibt bis release()/abort() im Zwischenspeicher. */
    synchronized boolean end() {
        if (out == null) {
            return false;
        }
        try {
            out.close();
            out = null;
            return true;
        } catch (IOException e) {
            abort();
            return false;
        }
    }

    synchronized File file() {
        return out == null ? file : null;
    }

    synchronized String name() {
        return name;
    }

    synchronized String mime() {
        return mime;
    }

    synchronized long size() {
        return size;
    }

    synchronized void abort() {
        if (out != null) {
            try {
                out.close();
            } catch (IOException ignored) {
                // nichts zu tun
            }
            out = null;
        }
        if (file != null) {
            file.delete();
            file = null;
        }
        name = null;
        mime = null;
        size = 0;
    }

    /** Löscht alle übrig gebliebenen Zwischendateien (beim Start). */
    static void sweep(File dir) {
        File[] files = dir.listFiles();
        if (files != null) {
            for (File f : files) {
                if (f.getName().startsWith("export-")) {
                    f.delete();
                }
            }
        }
    }
}
