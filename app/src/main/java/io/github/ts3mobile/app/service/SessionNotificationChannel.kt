package io.github.ts3mobile.app.service

import android.app.NotificationChannel
import android.app.NotificationManager
import android.os.Build
import io.github.ts3mobile.app.Compat21
import androidx.annotation.RequiresApi

internal object SessionNotificationChannel {
    const val ID = "ts3_connection_controls"
    const val LEGACY_ID = "ts3_connection"

    fun register(
        manager: NotificationManager,
        name: String,
    ): String {
        // TeamSpeakX (Android 5.0+): channels only exist on Android 8.0+. On older
        // platforms NotificationCompat ignores the channel id, so return it as-is.
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return ID

        val legacy = manager.getNotificationChannel(LEGACY_ID)
        if (preferredId(legacy) == LEGACY_ID) return LEGACY_ID

        val channel =
            NotificationChannel(ID, name, NotificationManager.IMPORTANCE_DEFAULT).apply {
                setSound(null, null)
                enableVibration(false)
            }
        manager.createNotificationChannel(channel)
        if (legacy != null) {
            if (manager.getNotificationChannel(ID) == null) return legacy.id
            if (manager.activeNotifications.none { it.notification.channelId == LEGACY_ID }) {
                manager.deleteNotificationChannel(LEGACY_ID)
            }
        }
        return ID
    }

    fun preferredId(manager: NotificationManager): String =
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) ID else preferredId(manager.getNotificationChannel(LEGACY_ID))

    @RequiresApi(Build.VERSION_CODES.O)
    private fun preferredId(legacy: NotificationChannel?): String = legacy?.takeUnless(::hasOriginalDefaults)?.id ?: ID

    @RequiresApi(Build.VERSION_CODES.O)
    fun hasOriginalDefaults(legacy: NotificationChannel): Boolean {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q || legacy.hasUserSetImportance()) return false
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R && legacy.hasUserSetSound()) return false
        val defaults = NotificationChannel(LEGACY_ID, legacy.name, NotificationManager.IMPORTANCE_LOW)
        return legacy.importance == defaults.importance &&
            legacy.sound == defaults.sound &&
            legacy.shouldVibrate() == defaults.shouldVibrate() &&
            legacy.shouldShowLights() == defaults.shouldShowLights() &&
            legacy.canShowBadge() == defaults.canShowBadge() &&
            legacy.canBypassDnd() == defaults.canBypassDnd() &&
            legacy.group == defaults.group &&
            legacy.lockscreenVisibility == defaults.lockscreenVisibility
    }
}
