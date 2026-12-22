package io.github.ts3mobile.app.service

import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import io.github.ts3mobile.app.settings.FeedbackEvent
import io.github.ts3mobile.app.Compat21
import androidx.annotation.RequiresApi

internal class HapticFeedbackPlayer(context: Context) {
    private val vibrator: Vibrator? =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            Compat21.systemService(context, VibratorManager::class.java)?.defaultVibrator
        } else {
            @Suppress("DEPRECATION")
            Compat21.systemService(context, Vibrator::class.java)
        }

    fun vibrate(event: FeedbackEvent) {
        val target = vibrator?.takeIf { it.hasVibrator() } ?: return
        try {
            // TeamSpeakX: VibrationEffect needs API 26; Android 5.x/6.x/7.x use the
            // deprecated but functionally identical vibrate(long[], int[]) overload.
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                target.vibrate(effect(event))
            } else {
                @Suppress("DEPRECATION")
                when (event) {
                    FeedbackEvent.PTT_START -> target.vibrate(18L)
                    FeedbackEvent.PTT_STOP -> target.vibrate(12L)
                    FeedbackEvent.SAFETY_MUTE -> target.vibrate(longArrayOf(0L, 45L, 55L, 65L), -1)
                    FeedbackEvent.CONNECTED -> target.vibrate(20L)
                    FeedbackEvent.RECONNECT_LOST -> target.vibrate(35L)
                    FeedbackEvent.RECONNECT_RESTORED -> target.vibrate(longArrayOf(0L, 16L, 35L, 24L), -1)
                    FeedbackEvent.CHANNEL_SWITCHED,
                    FeedbackEvent.CHANNEL_MEMBER_JOIN,
                    FeedbackEvent.CHANNEL_MEMBER_LEAVE,
                    -> target.vibrate(14L)
                    FeedbackEvent.POKE_RECEIVED -> target.vibrate(longArrayOf(0L, 28L, 45L, 36L), -1)
                }
            }
        } catch (_: RuntimeException) {
            // Device policy or hardware rejected vibration.
        }
    }

    @RequiresApi(Build.VERSION_CODES.O)
    private fun effect(event: FeedbackEvent): VibrationEffect =
        when (event) {
            FeedbackEvent.PTT_START -> VibrationEffect.createOneShot(18L, 110)
            FeedbackEvent.PTT_STOP -> VibrationEffect.createOneShot(12L, 70)
            FeedbackEvent.SAFETY_MUTE -> VibrationEffect.createWaveform(longArrayOf(0L, 45L, 55L, 65L), intArrayOf(0, 180, 0, 210), -1)
            FeedbackEvent.CONNECTED -> VibrationEffect.createOneShot(20L, 110)
            FeedbackEvent.RECONNECT_LOST -> VibrationEffect.createOneShot(35L, 140)
            FeedbackEvent.RECONNECT_RESTORED ->
                VibrationEffect.createWaveform(
                    longArrayOf(0L, 16L, 35L, 24L),
                    intArrayOf(0, 100, 0, 140),
                    -1,
                )
            FeedbackEvent.CHANNEL_SWITCHED,
            FeedbackEvent.CHANNEL_MEMBER_JOIN,
            FeedbackEvent.CHANNEL_MEMBER_LEAVE,
            -> VibrationEffect.createOneShot(14L, 80)
            FeedbackEvent.POKE_RECEIVED ->
                VibrationEffect.createWaveform(
                    longArrayOf(0L, 28L, 45L, 36L),
                    intArrayOf(0, 150, 0, 185),
                    -1,
                )
        }
}
