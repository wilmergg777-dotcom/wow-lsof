package io.github.ts3mobile.desktop

import io.github.ts3mobile.protocol.ConnectionPhase
import io.github.ts3mobile.protocol.ConnectionStatus
import io.github.ts3mobile.protocol.OwnPresence
import io.github.ts3mobile.protocol.ServerConfig
import io.github.ts3mobile.protocol.SessionSnapshot
import io.github.ts3mobile.protocol.Ts3IdentityCodec
import io.github.ts3mobile.protocol.Ts3jSessionClient
import io.github.ts3mobile.protocol.Ts3SessionListener
import io.github.ts3mobile.protocol.Ts3TextEvent
import io.github.ts3mobile.protocol.TextTarget
import io.github.ts3mobile.protocol.VoiceFrame
import java.io.BufferedReader
import java.io.File
import java.io.InputStreamReader
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArrayBuilder
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.add
import kotlinx.serialization.json.buildJsonArray
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.put

/**
 * TeamSpeakX desktop engine: JSON-over-stdio bridge that drives the same pure-JVM
 * TeamSpeak protocol stack used by the Android app (ts3-protocol + ts3j).
 *
 * stdin  -> one JSON command per line  (connect / disconnect / sendText / join / exit)
 * stdout -> one JSON event per line    (status / snapshot / text / log / ready)
 */
class DesktopBridge(private val identityFile: File) {
    private val json = Json { ignoreUnknownKeys = true }
    private val lock = Any()
    private var client: Ts3jSessionClient? = null
    @Volatile private var lastSnapshot: SessionSnapshot? = null
    @Volatile private var connectionGeneration = 0

    private fun emit(payload: JsonObject) {
        synchronized(lock) {
            println(payload.toString())
            System.out.flush()
        }
    }

    private fun log(line: String) {
        emit(buildJsonObject {
            put("event", "log")
            put("line", line)
        })
    }

    private fun identityMaterial(): String {
        return if (identityFile.isFile) {
            val stored = identityFile.readText().trim()
            if (stored.isNotEmpty()) {
                log("identidad cargada (${identityFile.name})")
                stored
            } else {
                freshIdentity()
            }
        } else {
            freshIdentity()
        }
    }

    private fun freshIdentity(): String {
        val material = Ts3IdentityCodec.generate()
        runCatching { identityFile.writeText(material) }
        log("identidad nueva generada")
        return material
    }

    private fun snapshotJson(snapshot: SessionSnapshot): JsonObject = buildJsonObject {
        put("event", "snapshot")
        put("ownClientId", snapshot.ownClientId)
        put(
            "channels",
            buildJsonArray {
                snapshot.channels.forEach { channel ->
                    add(buildJsonObject {
                        put("id", channel.id)
                        put("parentId", channel.parentId)
                        put("orderAfterId", channel.orderAfterId)
                        put("name", channel.name)
                        put("clientCount", channel.clientCount)
                        put("hasPassword", channel.hasPassword)
                        put("isDefault", channel.isDefault)
                        channel.topic?.let { put("topic", it) }
                        channel.maxClients?.let { put("maxClients", it) }
                        channel.unlimitedClients?.let { put("unlimitedClients", it) }
                        put("neededTalkPower", channel.neededTalkPower)
                    })
                }
            },
        )
        put(
            "participants",
            buildJsonArray {
                snapshot.participants.forEach { participant ->
                    add(buildJsonObject {
                        put("id", participant.id)
                        put("channelId", participant.channelId)
                        put("nickname", participant.nickname)
                        put("isInputMuted", participant.isInputMuted)
                        put("isOutputMuted", participant.isOutputMuted)
                        put("isAway", participant.isAway)
                        put("uniqueIdentifier", participant.uniqueIdentifier)
                        put("talkPower", participant.talkPower)
                        put("isTalker", participant.isTalker)
                        put("serverGroupIds", buildJsonArray { participant.serverGroupIds.forEach { add(it) } })
                        participant.channelGroupId?.let { put("channelGroupId", it) }
                    })
                }
            },
        )
    }

    private val listener =
        object : Ts3SessionListener {
            override fun onStatusChanged(status: ConnectionStatus) {
                emit(buildJsonObject {
                    put("event", "status")
                    put("phase", status.phase.name)
                    status.detail?.let { put("detail", it) }
                    put("retryable", status.retryable)
                })
            }

            override fun onSnapshotChanged(snapshot: SessionSnapshot) {
                lastSnapshot = snapshot
                emit(snapshotJson(snapshot))
            }

            override fun onVoiceFrame(frame: VoiceFrame) {}

            override fun onTextMessage(event: Ts3TextEvent) {
                emit(buildJsonObject {
                    put("event", "text")
                    put("mode", event.mode.name)
                    event.invokerId?.let { put("invokerId", it) }
                    event.invokerName?.let { put("invokerName", it) }
                    event.invokerUid?.let { put("invokerUid", it) }
                    put("body", event.body)
                })
            }
        }

    fun connect(command: JsonObject) {
        disconnectInternal("nueva conexión")
        val host = (command["host"] as? JsonPrimitive)?.content?.trim().orEmpty()
        val port = (command["port"] as? JsonPrimitive)?.content?.toIntOrNull() ?: 9987
        val nickname = (command["nickname"] as? JsonPrimitive)?.content?.trim().orEmpty()
        val password = (command["password"] as? JsonPrimitive)?.content.orEmpty()
        val channelPassword = (command["channelPassword"] as? JsonPrimitive)?.content.orEmpty()
        val generation = ++connectionGeneration

        if (host.isEmpty() || nickname.length !in 3..30) {
            emit(buildJsonObject {
                put("event", "status")
                put("phase", "ERROR")
                put("detail", "Dirección o apodo inválido (apodo 3-30 caracteres)")
                put("retryable", false)
            })
            return
        }

        val material = identityMaterial()
        Thread {
            try {
                val session = Ts3jSessionClient()
                client = session
                session.connect(
                    ServerConfig(
                        host = host,
                        port = port,
                        nickname = nickname,
                        password = password,
                        channelPassword = channelPassword,
                    ),
                    material,
                    listener,
                )
            } catch (error: Throwable) {
                if (generation == connectionGeneration) {
                    runCatching { client?.close() }
                    client = null
                    emit(buildJsonObject {
                        put("event", "status")
                        put("phase", "ERROR")
                        put("detail", error.message?.take(200) ?: error.javaClass.simpleName)
                        put("retryable", true)
                    })
                }
            }
        }.apply { name = "tsx-connect" }.start()
    }

    private fun disconnectInternal(reason: String) {
        connectionGeneration++
        runCatching { client?.close() }
        client = null
        lastSnapshot = null
        emit(buildJsonObject {
            put("event", "status")
            put("phase", "DISCONNECTED")
            put("detail", reason)
            put("retryable", false)
        })
    }

    fun sendText(command: JsonObject) {
        val session = client ?: return log("no conectado")
        val body = (command["message"] as? JsonPrimitive)?.content.orEmpty()
        if (body.isEmpty()) return
        val target = TextTarget.Channel(lastSnapshot?.currentChannelId ?: 0)
        runBlocking {
            runCatching { session.sendTextMessage(target, body, 5_000) }
                .onFailure { log("mensaje no enviado: ${it.message?.take(120) ?: it.javaClass.simpleName}") }
        }
    }

    fun join(command: JsonObject) {
        val session = client ?: return log("no conectado")
        val channelId = (command["channelId"] as? JsonPrimitive)?.content?.toIntOrNull() ?: return
        val password = (command["password"] as? JsonPrimitive)?.content.orEmpty()
        runBlocking {
            runCatching { session.joinChannel(channelId, password) }
                .onFailure { log("canal no accesible: ${it.message?.take(120) ?: it.javaClass.simpleName}") }
        }
    }

    fun presence(command: JsonObject) {
        val session = client ?: return log("no conectado")
        fun flag(key: String): Boolean? = (command[key] as? JsonPrimitive)?.content?.toBooleanStrictOrNull()
        val presence = OwnPresence(
            away = flag("away") ?: false,
            awayMessage = (command["awayMessage"] as? JsonPrimitive)?.content.orEmpty(),
            inputMuted = flag("inputMuted") ?: false,
            outputMuted = flag("outputMuted") ?: false,
        )
        runBlocking {
            runCatching { session.updatePresence(presence, 5_000) }
                .onFailure { log("presencia no aplicada: ${it.message?.take(120) ?: it.javaClass.simpleName}") }
        }
    }

    fun disconnect() = disconnectInternal("desconectado por el usuario")

    fun close() {
        disconnectInternal("salida")
        runCatching { client?.close() }
    }
}

fun main(args: Array<String>) {
    val identityPath =
        args.firstOrNull()?.let { File(it) }
            ?: File(System.getProperty("user.home"), ".teamspeakx/identity.txt")

    runCatching { identityPath.parentFile?.mkdirs() }

    val bridge = DesktopBridge(identityPath)
    val lock = Any()

    emitReady()

    BufferedReader(InputStreamReader(System.`in`, Charsets.UTF_8)).useLines { lines ->
        lines.forEach { raw ->
            val line = raw.trim()
            if (line.isEmpty()) return@forEach
            val handled =
                runCatching {
                    val command = Json.parseToJsonElement(line).jsonObject
                    when (command["cmd"]?.let { (it as? JsonPrimitive)?.content }) {
                        "connect" -> bridge.connect(command)
                        "disconnect" -> bridge.disconnect()
                        "sendText" -> bridge.sendText(command)
                        "join" -> bridge.join(command)
                        "presence" -> bridge.presence(command)
                        "ping" -> Unit
                        "exit" -> {
                            bridge.close()
                            synchronized(lock) { System.exit(0) }
                        }
                        else -> Unit
                    }
                    true
                }.getOrElse { false }
            if (!handled) {
                synchronized(lock) {
                    println("{\"event\":\"log\",\"line\":\"comando no procesado\"}")
                    System.out.flush()
                }
            }
        }
    }
}

private fun emitReady() {
    println("{\"event\":\"ready\",\"engine\":\"ts3-protocol\",\"protocol\":\"TS3 UDP\"}")
    System.out.flush()
}
