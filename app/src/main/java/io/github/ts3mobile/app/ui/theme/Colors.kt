package io.github.ts3mobile.app.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

// TeamSpeakX dark modern palette: near-black stage, teal action accent, blue links.
internal fun tailSyncColors(dark: Boolean) = if (dark) DarkColors else LightColors

private val LightColors =
    lightColorScheme(
        primary = Color(0xFFB94D2B), onPrimary = Color(0xFFFFFDF7),
        primaryContainer = Color(0xFFF7E6DC), onPrimaryContainer = Color(0xFFA84023),
        secondary = Color(0xFF71665E), onSecondary = Color(0xFFFFFDF7),
        secondaryContainer = Color(0xFFEFE8D8), onSecondaryContainer = Color(0xFF4B4235),
        tertiary = Color(0xFF8D4F1A), onTertiary = Color(0xFFFFFDF7),
        tertiaryContainer = Color(0xFFF3E3CB), onTertiaryContainer = Color(0xFF754018),
        background = Color(0xFFFCF9F3), onBackground = Color(0xFF292520),
        surface = Color(0xFFFFFCF8), onSurface = Color(0xFF292520),
        surfaceVariant = Color(0xFFEFE9DC), onSurfaceVariant = Color(0xFF71665E),
        // Material 3 menus/dialogs use these roles instead of surface.
        surfaceDim = Color(0xFFE7DFCF), surfaceBright = Color(0xFFFFFCF8),
        surfaceContainerLowest = Color(0xFFFFFCF8), surfaceContainerLow = Color(0xFFFBF7EE),
        surfaceContainer = Color(0xFFFFFAF0), surfaceContainerHigh = Color(0xFFF8F1E4),
        surfaceContainerHighest = Color(0xFFEEE5D5),
        inverseSurface = Color(0xFF393127), inverseOnSurface = Color(0xFFF5EFE3), inversePrimary = Color(0xFFF2AB8A),
        outline = Color(0xFF847967), outlineVariant = Color(0xFFE3D9C6),
        surfaceTint = Color.Transparent,
        error = Color(0xFFA02D2E), onError = Color(0xFFFFFDF7),
        errorContainer = Color(0xFFF8E2DB), onErrorContainer = Color(0xFF8D2E27),
    )

private val DarkColors =
    darkColorScheme(
        primary = Color(0xFF00B8D4), onPrimary = Color(0xFF04252B),
        primaryContainer = Color(0xFF0E3A44), onPrimaryContainer = Color(0xFF7EE7F7),
        secondary = Color(0xFF5B9BD5), onSecondary = Color(0xFF0B1B2B),
        secondaryContainer = Color(0xFF1D3550), onSecondaryContainer = Color(0xFFBDD7F2),
        tertiary = Color(0xFF22C55E), onTertiary = Color(0xFF052E14),
        tertiaryContainer = Color(0xFF14532D), onTertiaryContainer = Color(0xFF8FF0B0),
        background = Color(0xFF0B0C0E), onBackground = Color(0xFFE6E8EB),
        surface = Color(0xFF14161A), onSurface = Color(0xFFE6E8EB),
        surfaceVariant = Color(0xFF1E2228), onSurfaceVariant = Color(0xFF9BA3AE),
        surfaceDim = Color(0xFF0B0C0E), surfaceBright = Color(0xFF2A2E35),
        surfaceContainerLowest = Color(0xFF08090B), surfaceContainerLow = Color(0xFF101215),
        surfaceContainer = Color(0xFF14161A), surfaceContainerHigh = Color(0xFF1B1E23),
        surfaceContainerHighest = Color(0xFF22262C),
        inverseSurface = Color(0xFFE6E8EB), inverseOnSurface = Color(0xFF14161A), inversePrimary = Color(0xFF00849B),
        outline = Color(0xFF5A6470), outlineVariant = Color(0xFF2A2E35),
        surfaceTint = Color.Transparent,
        error = Color(0xFFE53935), onError = Color(0xFF2B0B0A),
        errorContainer = Color(0xFF4C1A18), onErrorContainer = Color(0xFFFFB4AB),
    )
