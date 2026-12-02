// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;

import java.io.File;
import java.io.FileNotFoundException;

/**
 * Reicht der Kamera-App eine Zieldatei im Zwischenspeicher der App und liest das Foto danach wieder. Nicht exportiert:
 * Zugriff gibt es nur über die einzeln erteilte Berechtigung. Es sind nur Dateien direkt in photos/ erreichbar.
 */
public final class PhotoProvider extends ContentProvider {
    static final String AUTHORITY = "app.beekeeper3000.monitor.photos";

    static File photoDir(android.content.Context context) {
        return new File(context.getCacheDir(), "photos");
    }

    static Uri uriFor(File file) {
        return Uri.parse("content://" + AUTHORITY + "/photos/" + file.getName());
    }

    @Override
    public boolean onCreate() {
        return true;
    }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        File dir = photoDir(getContext());
        File file = PhotoPaths.resolve(dir, uri.getPathSegments());
        if (file == null) {
            throw new FileNotFoundException("nicht erlaubt");
        }
        boolean write = mode.contains("w");
        if (write) {
            dir.mkdirs();
        }
        int flags = write ? ParcelFileDescriptor.MODE_READ_WRITE | ParcelFileDescriptor.MODE_CREATE | ParcelFileDescriptor.MODE_TRUNCATE
                : ParcelFileDescriptor.MODE_READ_ONLY;
        return ParcelFileDescriptor.open(file, flags);
    }

    @Override
    public String getType(Uri uri) {
        return "image/jpeg";
    }

    @Override
    public Cursor query(Uri uri, String[] projection, String selection, String[] selectionArgs, String sortOrder) {
        return null;
    }

    @Override
    public Uri insert(Uri uri, ContentValues values) {
        throw new UnsupportedOperationException();
    }

    @Override
    public int delete(Uri uri, String selection, String[] selectionArgs) {
        throw new UnsupportedOperationException();
    }

    @Override
    public int update(Uri uri, ContentValues values, String selection, String[] selectionArgs) {
        throw new UnsupportedOperationException();
    }
}
