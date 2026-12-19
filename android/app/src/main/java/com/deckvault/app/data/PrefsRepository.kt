package com.deckvault.app.data

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.deckvault.app.model.SavedHost
import com.deckvault.app.model.ThemeSurfaceStyle
import com.deckvault.app.model.UserPreferences
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlinx.serialization.json.Json

private val Context.dataStore by preferencesDataStore(name = "deckvault_prefs")

class PrefsRepository(private val context: Context) {

    private val json = Json {
        ignoreUnknownKeys = true
        encodeDefaults = true
        coerceInputValues = true
    }

    private val prefsKey = stringPreferencesKey("user_preferences_v1")

    private fun migrateLegacyEnums(raw: String): String = raw
        .replace("\"COSMIC_VIOLET\"", "\"MATTE_SLATE\"")
        .replace("\"AMOLED_CYAN\"", "\"MATTE_SAGE\"")
        .replace("\"SAMSUNG_CORAL\"", "\"MATTE_CLAY\"")
        .replace("\"EMERALD_VOLT\"", "\"PLAIN_BLACK\"")

    private fun decodeAndMigrate(raw: String): UserPreferences {
        val decoded = runCatching { json.decodeFromString<UserPreferences>(migrateLegacyEnums(raw)) }
            .getOrDefault(UserPreferences())
        return if (!decoded.lumenDefaultV180) {
            decoded.copy(
                surfaceStyle = ThemeSurfaceStyle.LUMEN_STUDIO,
                pureBlackBackground = true,
                lumenDefaultV180 = true,
            )
        } else {
            decoded
        }
    }

    val preferencesFlow: Flow<UserPreferences> = context.dataStore.data.map { store ->
        val raw = store[prefsKey]
        if (raw.isNullOrBlank()) {
            UserPreferences(lumenDefaultV180 = true)
        } else {
            decodeAndMigrate(raw)
        }
    }

    suspend fun update(transform: (UserPreferences) -> UserPreferences) {
        context.dataStore.edit { store ->
            val current = store[prefsKey]?.let { decodeAndMigrate(it) }
                ?: UserPreferences(lumenDefaultV180 = true)
            val updated = transform(current).copy(lumenDefaultV180 = true)
            store[prefsKey] = json.encodeToString(UserPreferences.serializer(), updated)
        }
    }

    suspend fun upsertHost(host: SavedHost, makeActive: Boolean = true) {
        update { prefs ->
            val filtered = prefs.hosts.filterNot { it.hostId == host.hostId || (it.ip == host.ip && it.port == host.port) }
            prefs.copy(
                hosts = listOf(host) + filtered,
                activeHostId = if (makeActive) host.hostId else prefs.activeHostId ?: host.hostId,
            )
        }
    }

    suspend fun removeHost(hostId: String) {
        update { prefs ->
            val remaining = prefs.hosts.filterNot { it.hostId == hostId }
            val nextActive = if (prefs.activeHostId == hostId) remaining.firstOrNull()?.hostId else prefs.activeHostId
            prefs.copy(hosts = remaining, activeHostId = nextActive)
        }
    }

    suspend fun saveVideoResumePosition(pathKey: String, positionMs: Long) {
        if (pathKey.isBlank()) return
        update { prefs ->
            val next = prefs.videoResumePositionsMs.toMutableMap()
            if (positionMs <= 2000L) {
                next.remove(pathKey)
            } else {
                next.remove(pathKey)
                next[pathKey] = positionMs
                while (next.size > 80) {
                    val oldest = next.keys.firstOrNull() ?: break
                    next.remove(oldest)
                }
            }
            prefs.copy(videoResumePositionsMs = next)
        }
    }

    suspend fun saveSafTreeUri(volumeRoot: String, treeUri: String) {
        if (volumeRoot.isBlank() || treeUri.isBlank()) return
        update { prefs ->
            val next = prefs.safSdTreeUris.toMutableMap()
            next[volumeRoot] = treeUri
            prefs.copy(safSdTreeUris = next)
        }
    }
}
