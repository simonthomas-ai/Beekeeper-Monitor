// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Liest den Baumodus („release“, „vorschau“, „entwurf“) aus payload-manifest.json. Alles Unbekannte gilt als Entwurf. */
final class BuildInfo {
    private static final Pattern MODE = Pattern.compile("\"mode\"\\s*:\\s*\"([a-z]+)\"");

    private BuildInfo() {
    }

    static String mode(String manifestJson) {
        if (manifestJson == null) {
            return "entwurf";
        }
        Matcher m = MODE.matcher(manifestJson);
        return m.find() ? m.group(1) : "entwurf";
    }

    static boolean isRelease(String manifestJson) {
        return "release".equals(mode(manifestJson));
    }
}
