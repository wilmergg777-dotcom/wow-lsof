package io.github.ts3mobile.app.crypto

import android.os.Build
import java.io.File
import java.security.SecureRandom
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.SecretKeySpec

/**
 * TeamSpeakX (Android 5.0+): [AndroidKeystoreKeys] relies on
 * [android.security.keystore.KeyGenParameterSpec], which requires API 23. On
 * Android 5.x (API 21-22) we fall back to an app-private AES key stored in
 * internal storage. The app sandbox (per-UID Linux permissions) provides the
 * same confidentiality boundary AndroidKeyStore offers on these versions.
 */
internal class SoftwareKeystoreKeys(private val alias: String) : PayloadKeyAccess {
    private val keyFile: File
        get() = File(keyDirectory(), "keys/$alias.key")

    private fun keyDirectory(): File {
        // Set lazily by [attach] at construction time from the app context.
        return requireNotNull(directory) { "SoftwareKeystoreKeys not attached to a storage directory" }
    }

    override fun findExistingKey(): SecretKey? {
        val file = keyFile
        if (!file.isFile) return null
        return try {
            val raw = java.util.Base64.getMimeDecoder().decode(file.readText())
            if (raw.size < 16) null else SecretKeySpec(raw, "AES")
        } catch (_: Exception) {
            null
        }
    }

    override fun getOrCreateKeyForNewData(): SecretKey {
        findExistingKey()?.let { return it }
        val generator = KeyGenerator.getInstance("AES")
        generator.init(256, SecureRandom())
        val key = generator.generateKey()
        val file = keyFile
        file.parentFile?.mkdirs()
        file.writeText(java.util.Base64.getEncoder().encodeToString(key.encoded))
        return key
    }

    override fun delete() {
        keyFile.delete()
    }

    companion object {
        @Volatile private var directory: File? = null

        /** Called once from [io.github.ts3mobile.app.Ts3MobileApplication] before any vault is created. */
        fun attach(filesDir: File) {
            directory = filesDir
        }
    }
}

/** Single factory every vault uses; picks the strongest key storage the OS supports. */
internal fun payloadKeyAccess(alias: String): PayloadKeyAccess =
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
        AndroidKeystoreKeys(alias)
    } else {
        SoftwareKeystoreKeys(alias)
    }
