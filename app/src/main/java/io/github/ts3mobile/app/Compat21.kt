package io.github.ts3mobile.app

import android.animation.ValueAnimator
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.os.Build
import android.os.Vibrator
import android.os.VibrationEffect
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat

/**
 * TeamSpeakX compatibility helpers (minSdk 21 / Android 5.0+).
 *
 * The upstream project shipped with minSdk 26, so several post-26 framework APIs
 * were used unguarded. These helpers centralise the guarded fallbacks so every
 * call site stays crash-free on Android 5.0-7.x.
 */
object Compat21 {
    val supportsNotificationChannels: Boolean
        get() = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
    val supportsOverlayPermissionCheck: Boolean
        get() = Build.VERSION.SDK_INT >= Build.VERSION_CODES.M

    /** [Context.getSystemService(Class)] needs API 23; ContextCompat handles all versions.
     *  Platform services are always present on stock Android, so this is non-null like
     *  the API 23+ overload the upstream code relied on. */
    fun <T> systemService(context: Context, klass: Class<T>): T =
        requireNotNull(ContextCompat.getSystemService(context, klass)) { "Missing system service ${klass.simpleName}" }

    /** [Context.checkSelfPermission] needs API 23; ContextCompat handles all versions. */
    fun selfPermissionGranted(context: Context, permission: String): Int =
        ContextCompat.checkSelfPermission(context, permission)

    /** [Settings.canDrawOverlays] needs API 23. Below 23 overlays were granted at install. */
    fun canDrawOverlays(context: Context): Boolean =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            android.provider.Settings.canDrawOverlays(context)
        } else {
            true
        }

    /** [ValueAnimator.areAnimatorsEnabled] needs API 26. Older platforms always animate. */
    fun areAnimatorsEnabled(): Boolean =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) ValueAnimator.areAnimatorsEnabled() else true

    /** [NotificationManager.areNotificationsEnabled] needs API 24; compat covers everything. */
    fun areNotificationsEnabled(context: Context): Boolean =
        NotificationManagerCompat.from(context).areNotificationsEnabled()

    /** Channel lookup that returns null below Android 8.0 (channels did not exist). */
    fun notificationChannel(manager: NotificationManager, id: String): NotificationChannel? =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) manager.getNotificationChannel(id) else null

    fun notificationImportance(manager: NotificationManager, id: String): Int {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            return manager.getNotificationChannel(id)?.importance ?: NotificationManager.IMPORTANCE_DEFAULT
        }
        return NotificationManager.IMPORTANCE_DEFAULT
    }

    /** For UI state reporting: below Android 8.0 channels did not exist, so report ENABLED. */
    fun notificationImportanceOrEnabled(manager: NotificationManager?, id: String): Int? =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) manager?.getNotificationChannel(id)?.importance
        else NotificationManager.IMPORTANCE_DEFAULT

    /** True when notifications can actually be delivered through this channel, on every version. */
    fun channelDeliverable(manager: NotificationManager, id: String): Boolean =
        Build.VERSION.SDK_INT < Build.VERSION_CODES.O ||
            manager.getNotificationChannel(id)?.let { it.importance != NotificationManager.IMPORTANCE_NONE } == true

    /** [Vibrator.vibrate(VibrationEffect)] needs API 26; falls back to the deprecated overload. */
    fun vibrate(vibrator: Vibrator, timings: LongArray, repeat: Int) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            vibrator.vibrate(VibrationEffect.createWaveform(timings, repeat))
        } else {
            @Suppress("DEPRECATION")
            vibrator.vibrate(timings, repeat)
        }
    }

    /** [Service.stopForeground(int)] needs API 24; boolean overload works everywhere. */
    fun stopForeground(service: android.app.Service, removeNotification: Boolean) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
            service.stopForeground(if (removeNotification) android.app.Service.STOP_FOREGROUND_REMOVE else android.app.Service.STOP_FOREGROUND_DETACH)
        } else {
            @Suppress("DEPRECATION")
            service.stopForeground(removeNotification)
        }
    }
}
