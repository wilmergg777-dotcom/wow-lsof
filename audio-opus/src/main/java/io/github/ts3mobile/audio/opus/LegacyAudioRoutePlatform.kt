package io.github.ts3mobile.audio.opus

import android.media.AudioDeviceInfo

/**
 * TeamSpeakX (Android 5.0+): [AndroidAudioRoutePlatform] relies on
 * [android.media.AudioManager#getDevices] and [android.media.AudioDeviceCallback],
 * both introduced in API 23. On Android 5.x we keep voice working through the
 * platform default routing: the System route only, no explicit device selection,
 * and null preferred devices (the framework picks speaker/earpiece as usual).
 */
internal class LegacyAudioRoutePlatform : AudioRoutePlatform {
    override fun routes(): List<AudioRouteOption> = listOf(AudioRoutingState.SystemRoute)
    override fun inputRoutes(): List<AudioInputOption> = emptyList()

    override fun start(
        onDevicesChanged: () -> Unit,
        onBecomingNoisy: () -> Unit,
    ) {
        // No device callbacks exist below API 23; route changes (headset plug,
        // becoming noisy) are still delivered by the platform to the streams.
    }

    override fun isAvailable(routeId: Int): Boolean = routeId == AudioRoutingState.SystemRoute.id
    override fun canReuseBluetoothCall(routeId: Int): Boolean = false

    override fun selectBluetoothCall(routeId: Int): Boolean = false

    override fun clearBluetoothCall() {}

    override fun preferredOutput(routeId: Int): AudioDeviceInfo? = null

    override fun preferredInput(routeId: Int): AudioDeviceInfo? = null

    override fun inputDevice(id: Int): AudioDeviceInfo? = null

    override fun stop() {}
}
