package io.github.ts3mobile.protocol

import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

/**
 * Real-server connectivity probe. Runs ONLY when the environment variable
 * TS3_PROBE_TARGETS is set (comma-separated host:port list); otherwise it is
 * skipped so the standard offline suite stays hermetic. Not part of CI.
 */
class RealServerConnectivityProbe {
    @Test(timeout = 300_000)
    fun connectsToRealServersWhenTargetsProvided() {
        val targets = System.getenv("TS3_PROBE_TARGETS")?.trim().orEmpty()
        assumeTrue("TS3_PROBE_TARGETS not set; skipping real-server probe", targets.isNotEmpty())

        val outcomes =
            targets.split(",").map { raw ->
                val host = raw.substringBeforeLast(":").trim()
                val port = raw.substringAfterLast(":").trim().toIntOrNull() ?: 9987
                val label = "$host:$port"
                val connected = CountDownLatch(1)
                val connectedFlag = AtomicBoolean(false)
                val snapshotReady = CountDownLatch(1)
                var channels = -1
                var participants = -1
                var failure: String? = null
                val listener =
                    object : Ts3SessionListener {
                        override fun onStatusChanged(status: ConnectionStatus) {
                            if (status.phase == ConnectionPhase.CONNECTED) {
                                connectedFlag.set(true)
                                connected.countDown()
                            }
                        }

                        override fun onSnapshotChanged(snapshot: SessionSnapshot) {
                            channels = snapshot.channels.size
                            participants = snapshot.participants.size
                            snapshotReady.countDown()
                        }

                        override fun onVoiceFrame(frame: VoiceFrame) {}
                    }
                try {
                    Ts3jSessionClient().use { client ->
                        client.connect(
                            ServerConfig(host = host, port = port, nickname = "TSX-Probe"),
                            Ts3IdentityCodec.generate(),
                            listener,
                        )
                        val reached = connected.await(20, TimeUnit.SECONDS)
                        val tree = reached && snapshotReady.await(15, TimeUnit.SECONDS)
                        client.close()
                        if (!reached) failure = "handshake no completo"
                        if (reached && !tree) failure = "sin arbol de canales"
                    }
                } catch (error: Throwable) {
                    failure = error.javaClass.simpleName + ": " + (error.message?.take(120) ?: "")
                }
                ProbeOutcome(label, connectedFlag.get(), channels, participants, failure)
            }

        outcomes.forEach { outcome ->
            println(
                "PROBE " + outcome.label +
                    " conectado=" + (outcome.connected && outcome.failure == null) +
                    " canales=" + outcome.channels +
                    " usuarios=" + outcome.participants +
                    (outcome.failure?.let { " fallo=" + it } ?: ""),
            )
        }
        val ok = outcomes.count { it.connected && it.failure == null }
        println("PROBE RESUMEN: $ok/${outcomes.size} servidores OK")
        runCatching {
            java.io.File("/tmp/ts3_probe_results.txt").writeText(
                outcomes.joinToString("\n") {
                    it.label + " conectado=" + (it.connected && it.failure == null) +
                        " canales=" + it.channels + " usuarios=" + it.participants +
                        (it.failure?.let { f -> " fallo=" + f } ?: "")
                } + "\nPROBE RESUMEN: $ok/${outcomes.size} servidores OK\n",
            )
        }
        assertTrue("Ningun servidor conecto", ok > 0)
    }

    private data class ProbeOutcome(
        val label: String,
        val connected: Boolean,
        val channels: Int,
        val participants: Int,
        val failure: String?,
    )
}
