// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
package app.beekeeper3000.monitor;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;

import java.lang.reflect.Constructor;
import java.lang.reflect.Method;

/** Systembenachrichtigungen für die Seite. Alles ab Android 8 (Kanäle) geschieht per Reflexion, damit gegen API 23 übersetzt werden kann. */
final class Notifier {
    static final String CHANNEL_ID = "hornet-alerts";
    private final Context context;
    private final NotificationManager manager;

    Notifier(Context context) {
        this.context = context;
        this.manager = (NotificationManager) context.getSystemService(Context.NOTIFICATION_SERVICE);
    }

    /** „granted“, wenn Benachrichtigungen für die App erlaubt sind, sonst „denied“. */
    String permission() {
        if (Build.VERSION.SDK_INT >= 24 && manager != null) {
            try {
                Boolean enabled = (Boolean) NotificationManager.class.getMethod("areNotificationsEnabled").invoke(manager);
                if (enabled != null && !enabled.booleanValue()) {
                    return "denied";
                }
            } catch (Exception e) {
                // Zustand unbekannt: wie erlaubt behandeln, die Seite zeigt ohnehin ein Banner
            }
        }
        return "granted";
    }

    /** Legt den Kanal an (ab Android 13 löst das die Systemabfrage aus). */
    void ensureChannel() {
        if (Build.VERSION.SDK_INT < 26 || manager == null) {
            return;
        }
        try {
            Class<?> channelClass = Class.forName("android.app.NotificationChannel");
            Constructor<?> constructor = channelClass.getConstructor(String.class, CharSequence.class, int.class);
            Object channel = constructor.newInstance(CHANNEL_ID, "Hornissen-Warnungen", Integer.valueOf(4)); // IMPORTANCE_HIGH
            channelClass.getMethod("setDescription", String.class)
                    .invoke(channel, "Unbestätigte Verdachtsmeldungen und Testwarnungen");
            Method create = NotificationManager.class.getMethod("createNotificationChannel", channelClass);
            create.invoke(manager, channel);
        } catch (Exception e) {
            // ohne Kanal erscheinen Benachrichtigungen nicht – das Banner in der Seite bleibt als Rückfall
        }
    }

    void openSystemSettings() {
        try {
            Intent intent;
            if (Build.VERSION.SDK_INT >= 26) {
                intent = new Intent("android.settings.APP_NOTIFICATION_SETTINGS");
                intent.putExtra("android.provider.extra.APP_PACKAGE", context.getPackageName());
            } else {
                intent = new Intent("android.settings.APPLICATION_DETAILS_SETTINGS", android.net.Uri.parse("package:" + context.getPackageName()));
            }
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            context.startActivity(intent);
        } catch (Exception e) {
            // keine Einstellungen-App: nichts zu tun
        }
    }

    void show(String title, String body, String tag) {
        if (manager == null || !"granted".equals(permission())) {
            return;
        }
        ensureChannel();
        try {
            Notification.Builder builder;
            if (Build.VERSION.SDK_INT >= 26) {
                Constructor<Notification.Builder> constructor = Notification.Builder.class.getConstructor(Context.class, String.class);
                builder = constructor.newInstance(context, CHANNEL_ID);
            } else {
                builder = new Notification.Builder(context);
            }
            int icon = context.getResources().getIdentifier("ic_stat", "drawable", context.getPackageName());
            if (icon == 0) {
                icon = context.getApplicationInfo().icon;
            }
            Intent open = new Intent(context, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
            builder.setSmallIcon(icon)
                    .setContentTitle(title)
                    .setContentText(body)
                    .setStyle(new Notification.BigTextStyle().bigText(body))
                    .setAutoCancel(true)
                    .setPriority(Notification.PRIORITY_HIGH)
                    .setDefaults(Notification.DEFAULT_ALL)
                    .setContentIntent(PendingIntent.getActivity(context, 0, open, flags));
            manager.notify(tag.isEmpty() ? null : tag, 1, builder.build());
        } catch (Exception e) {
            // Banner in der Seite bleibt als Rückfall
        }
    }
}
