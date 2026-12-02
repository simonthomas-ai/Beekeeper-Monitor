// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import java.io.File;
import java.io.IOException;
import java.util.List;

/** Wegprüfung für den Foto-Anbieter (ohne Android, damit sie in einer normalen Java-Umgebung getestet werden kann). */
final class PhotoPaths {
    private PhotoPaths() {
    }

    /** Löst die Adresse auf. null bei allem, was nicht genau photos/<Name>.jpg im Foto-Ordner ist. */
    static File resolve(File dir, List<String> segments) {
        if (segments == null || segments.size() != 2 || !"photos".equals(segments.get(0))) {
            return null;
        }
        String name = segments.get(1);
        if (!name.matches("[A-Za-z0-9._-]{1,80}\\.jpg") || name.contains("..")) {
            return null;
        }
        try {
            File file = new File(dir, name);
            String base = dir.getCanonicalPath() + File.separator;
            return file.getCanonicalPath().startsWith(base) ? file : null;
        } catch (IOException e) {
            return null;
        }
    }
}
