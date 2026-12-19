package com.deckvault.app.ui.theme

import android.os.Build
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.ExperimentalMaterial3ExpressiveApi
import androidx.compose.material3.MaterialExpressiveTheme
import androidx.compose.material3.MotionScheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalContext
import androidx.core.graphics.ColorUtils
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.deckvault.app.R
import com.deckvault.app.model.AccentPalette
import com.deckvault.app.model.ThemeSurfaceStyle

@Immutable
data class DeckSurfaceTokens(
    val background: Color,
    val panelSurface: Color,
    val cardSurface: Color,
    val elevatedSurface: Color,
    val highestSurface: Color,
    val hairlineBorder: Color,
    val textPrimary: Color,
    val textSecondary: Color,
    val successMuted: Color,
    val warningMuted: Color,
    val dangerMuted: Color,
    val isLumen: Boolean = false,
    val isLumenCreator: Boolean = false,
)

@Immutable
private data class PalettePresetSpec(
    val primary: Color,
    val onPrimary: Color,
    val primaryContainer: Color,
    val onPrimaryContainer: Color,
    val secondary: Color,
    val onSecondary: Color,
    val secondaryContainer: Color,
    val onSecondaryContainer: Color,
    val tertiary: Color,
    val onTertiary: Color,
    val tertiaryContainer: Color,
    val onTertiaryContainer: Color,
    val tonalBg: Color,
    val tonalPanel: Color,
    val tonalCard: Color,
    val tonalElevated: Color,
    val tonalHighest: Color,
    val tonalBorder: Color,
    val textPrimary: Color = Color(0xFFF0F2F8),
    val textSecondary: Color = Color(0xFFA2A8BC),
)

private val PureBlackFallbackTokens = DeckSurfaceTokens(
    background = Color(0xFF000000),
    panelSurface = Color(0xFF0A0A0D),
    cardSurface = Color(0xFF121218),
    elevatedSurface = Color(0xFF1A1B23),
    highestSurface = Color(0xFF242530),
    hairlineBorder = Color(0xFF2A2B36),
    textPrimary = Color(0xFFECECF1),
    textSecondary = Color(0xFF9C9CA8),
    successMuted = Color(0xFF7AD6A2),
    warningMuted = Color(0xFFF0C674),
    dangerMuted = Color(0xFFF28B96),
)

val LocalDeckSurfaces = staticCompositionLocalOf { PureBlackFallbackTokens }

/** Backwards-compatible accessor that reads current Material/OLED surface tokens. */
object OledColors {
    val PitchBlack: Color @Composable get() = LocalDeckSurfaces.current.background
    val PanelSurface: Color @Composable get() = LocalDeckSurfaces.current.panelSurface
    val CardSurface: Color @Composable get() = LocalDeckSurfaces.current.cardSurface
    val ElevatedSurface: Color @Composable get() = LocalDeckSurfaces.current.elevatedSurface
    val HighestSurface: Color @Composable get() = LocalDeckSurfaces.current.highestSurface
    val HairlineBorder: Color @Composable get() = LocalDeckSurfaces.current.hairlineBorder
    val TextPrimary: Color @Composable get() = LocalDeckSurfaces.current.textPrimary
    val TextSecondary: Color @Composable get() = LocalDeckSurfaces.current.textSecondary
    val SuccessGreen: Color @Composable get() = LocalDeckSurfaces.current.successMuted
    val WarningAmber: Color @Composable get() = LocalDeckSurfaces.current.warningMuted
    val DangerRed: Color @Composable get() = LocalDeckSurfaces.current.dangerMuted
}

private fun presetSpecFor(palette: AccentPalette): PalettePresetSpec = when (palette) {
    AccentPalette.COBALT -> PalettePresetSpec(
        primary = Color(0xFF60A5FA),
        onPrimary = Color(0xFF051C3D),
        primaryContainer = Color(0xFF1A438A),
        onPrimaryContainer = Color(0xFFDBEAFE),
        secondary = Color(0xFF38BDF8),
        onSecondary = Color(0xFF042233),
        secondaryContainer = Color(0xFF123B59),
        onSecondaryContainer = Color(0xFFD6F0FF),
        tertiary = Color(0xFFA5B4FC),
        onTertiary = Color(0xFF1A1F4B),
        tertiaryContainer = Color(0xFF2B316E),
        onTertiaryContainer = Color(0xFFE6EAFF),
        tonalBg = Color(0xFF091324),
        tonalPanel = Color(0xFF0F1D35),
        tonalCard = Color(0xFF142544),
        tonalElevated = Color(0xFF1B3157),
        tonalHighest = Color(0xFF243F6E),
        tonalBorder = Color(0xFF2B4B80),
        textPrimary = Color(0xFFEFF6FF),
        textSecondary = Color(0xFF93B7EA),
    )
    AccentPalette.EMERALD -> PalettePresetSpec(
        primary = Color(0xFF34D399),
        onPrimary = Color(0xFF02291A),
        primaryContainer = Color(0xFF0A5C41),
        onPrimaryContainer = Color(0xFFD1FAE5),
        secondary = Color(0xFF2DD4BF),
        onSecondary = Color(0xFF032924),
        secondaryContainer = Color(0xFF0F4C45),
        onSecondaryContainer = Color(0xFFCCFBF1),
        tertiary = Color(0xFFA7F3D0),
        onTertiary = Color(0xFF082E1E),
        tertiaryContainer = Color(0xFF184A35),
        onTertiaryContainer = Color(0xFFE6FFF2),
        tonalBg = Color(0xFF071712),
        tonalPanel = Color(0xFF0C221A),
        tonalCard = Color(0xFF112E24),
        tonalElevated = Color(0xFF173C2F),
        tonalHighest = Color(0xFF1E4D3C),
        tonalBorder = Color(0xFF25614C),
        textPrimary = Color(0xFFECFDF5),
        textSecondary = Color(0xFF8CD9B5),
    )
    AccentPalette.AMETHYST -> PalettePresetSpec(
        primary = Color(0xFFC084FC),
        onPrimary = Color(0xFF2B094F),
        primaryContainer = Color(0xFF561FA6),
        onPrimaryContainer = Color(0xFFF3E8FF),
        secondary = Color(0xFFF472B6),
        onSecondary = Color(0xFF3B0825),
        secondaryContainer = Color(0xFF661A45),
        onSecondaryContainer = Color(0xFFFCE7F3),
        tertiary = Color(0xFF93C5FD),
        onTertiary = Color(0xFF0C2245),
        tertiaryContainer = Color(0xFF1E3766),
        onTertiaryContainer = Color(0xFFDBEAFE),
        tonalBg = Color(0xFF120C20),
        tonalPanel = Color(0xFF1B132E),
        tonalCard = Color(0xFF23183C),
        tonalElevated = Color(0xFF2E204E),
        tonalHighest = Color(0xFF3B2963),
        tonalBorder = Color(0xFF4A347B),
        textPrimary = Color(0xFFF5F3FF),
        textSecondary = Color(0xFFC4B5FD),
    )
    AccentPalette.CRIMSON -> PalettePresetSpec(
        primary = Color(0xFFFB7185),
        onPrimary = Color(0xFF450614),
        primaryContainer = Color(0xFF9F1239),
        onPrimaryContainer = Color(0xFFFFE4E6),
        secondary = Color(0xFFFBBF24),
        onSecondary = Color(0xFF382002),
        secondaryContainer = Color(0xFF633A08),
        onSecondaryContainer = Color(0xFFFEF3C7),
        tertiary = Color(0xFFFDA4AF),
        onTertiary = Color(0xFF450E19),
        tertiaryContainer = Color(0xFF661A29),
        onTertiaryContainer = Color(0xFFFFF1F2),
        tonalBg = Color(0xFF1B0A10),
        tonalPanel = Color(0xFF280F17),
        tonalCard = Color(0xFF33141D),
        tonalElevated = Color(0xFF421A26),
        tonalHighest = Color(0xFF542231),
        tonalBorder = Color(0xFF6A2A3D),
        textPrimary = Color(0xFFFFF1F2),
        textSecondary = Color(0xFFF9A8B8),
    )
    AccentPalette.AMBER -> PalettePresetSpec(
        primary = Color(0xFFFBBF24),
        onPrimary = Color(0xFF362002),
        primaryContainer = Color(0xFF8C4808),
        onPrimaryContainer = Color(0xFFFEF3C7),
        secondary = Color(0xFFFB923C),
        onSecondary = Color(0xFF3B1904),
        secondaryContainer = Color(0xFF6E2F0A),
        onSecondaryContainer = Color(0xFFFFEDD5),
        tertiary = Color(0xFFFDE68A),
        onTertiary = Color(0xFF332904),
        tertiaryContainer = Color(0xFF52410C),
        onTertiaryContainer = Color(0xFFFEF9C3),
        tonalBg = Color(0xFF191207),
        tonalPanel = Color(0xFF241A0B),
        tonalCard = Color(0xFF2E220E),
        tonalElevated = Color(0xFF3C2C13),
        tonalHighest = Color(0xFF4C3818),
        tonalBorder = Color(0xFF63481F),
        textPrimary = Color(0xFFFFFBEB),
        textSecondary = Color(0xFFF6C768),
    )
    AccentPalette.CYBER_TEAL -> PalettePresetSpec(
        primary = Color(0xFF2DD4BF),
        onPrimary = Color(0xFF022923),
        primaryContainer = Color(0xFF0D5E57),
        onPrimaryContainer = Color(0xFFCCFBF1),
        secondary = Color(0xFFF472B6),
        onSecondary = Color(0xFF3B0825),
        secondaryContainer = Color(0xFF661A45),
        onSecondaryContainer = Color(0xFFFCE7F3),
        tertiary = Color(0xFF38BDF8),
        onTertiary = Color(0xFF032333),
        tertiaryContainer = Color(0xFF0C3E57),
        onTertiaryContainer = Color(0xFFE0F2FE),
        tonalBg = Color(0xFF071619),
        tonalPanel = Color(0xFF0D2024),
        tonalCard = Color(0xFF122B30),
        tonalElevated = Color(0xFF18393F),
        tonalHighest = Color(0xFF204A52),
        tonalBorder = Color(0xFF265A64),
        textPrimary = Color(0xFFF0FDFA),
        textSecondary = Color(0xFF7BE3D4),
    )
    AccentPalette.MATTE_SLATE -> PalettePresetSpec(
        primary = Color(0xFFB9C3DE),
        onPrimary = Color(0xFF1C2233),
        primaryContainer = Color(0xFF2B344B),
        onPrimaryContainer = Color(0xFFE1E6F5),
        secondary = Color(0xFFA0BAC2),
        onSecondary = Color(0xFF15252B),
        secondaryContainer = Color(0xFF202E34),
        onSecondaryContainer = Color(0xFFD5E4E9),
        tertiary = Color(0xFFCBB6BF),
        onTertiary = Color(0xFF2E1E25),
        tertiaryContainer = Color(0xFF382930),
        onTertiaryContainer = Color(0xFFEBDEE3),
        tonalBg = Color(0xFF0D1017),
        tonalPanel = Color(0xFF141822),
        tonalCard = Color(0xFF1A1F2C),
        tonalElevated = Color(0xFF222838),
        tonalHighest = Color(0xFF2B3245),
        tonalBorder = Color(0xFF353D54),
        textPrimary = Color(0xFFEDF0F7),
        textSecondary = Color(0xFF9EA6BA),
    )
    AccentPalette.MATTE_SAGE -> PalettePresetSpec(
        primary = Color(0xFFA8C2B2),
        onPrimary = Color(0xFF13261B),
        primaryContainer = Color(0xFF23382C),
        onPrimaryContainer = Color(0xFFD6E6DC),
        secondary = Color(0xFFACBDC7),
        onSecondary = Color(0xFF17252C),
        secondaryContainer = Color(0xFF212E35),
        onSecondaryContainer = Color(0xFFD8E3EA),
        tertiary = Color(0xFFC7BEA8),
        onTertiary = Color(0xFF292316),
        tertiaryContainer = Color(0xFF342E21),
        onTertiaryContainer = Color(0xFFE8E2D4),
        tonalBg = Color(0xFF0C120E),
        tonalPanel = Color(0xFF131B16),
        tonalCard = Color(0xFF19231D),
        tonalElevated = Color(0xFF202D25),
        tonalHighest = Color(0xFF28382F),
        tonalBorder = Color(0xFF31443A),
        textPrimary = Color(0xFFEDF2EE),
        textSecondary = Color(0xFF9BAEA1),
    )
    AccentPalette.MATTE_CLAY -> PalettePresetSpec(
        primary = Color(0xFFD1B3A7),
        onPrimary = Color(0xFF2F1D17),
        primaryContainer = Color(0xFF3F2B23),
        onPrimaryContainer = Color(0xFFF0DDD6),
        secondary = Color(0xFFB5BCC7),
        onSecondary = Color(0xFF1B2028),
        secondaryContainer = Color(0xFF252A34),
        onSecondaryContainer = Color(0xFFDCE1E9),
        tertiary = Color(0xFFBEBFA7),
        onTertiary = Color(0xFF232417),
        tertiaryContainer = Color(0xFF2F3022),
        onTertiaryContainer = Color(0xFFE2E3D4),
        tonalBg = Color(0xFF130E0D),
        tonalPanel = Color(0xFF1B1513),
        tonalCard = Color(0xFF231B18),
        tonalElevated = Color(0xFF2D231F),
        tonalHighest = Color(0xFF382C27),
        tonalBorder = Color(0xFF473731),
        textPrimary = Color(0xFFF3EFEA),
        textSecondary = Color(0xFFB3A29B),
    )
    AccentPalette.PLAIN_BLACK,
    AccentPalette.DYNAMIC_YOU,
    -> PalettePresetSpec(
        primary = Color(0xFFE2E2E7),
        onPrimary = Color(0xFF141418),
        primaryContainer = Color(0xFF282830),
        onPrimaryContainer = Color(0xFFF2F2F5),
        secondary = Color(0xFFB3B3BC),
        onSecondary = Color(0xFF17171C),
        secondaryContainer = Color(0xFF1F1F26),
        onSecondaryContainer = Color(0xFFDFDFE5),
        tertiary = Color(0xFFC8C8D0),
        onTertiary = Color(0xFF1A1A20),
        tertiaryContainer = Color(0xFF24242C),
        onTertiaryContainer = Color(0xFFE6E6EC),
        tonalBg = Color(0xFF0E0E12),
        tonalPanel = Color(0xFF14151A),
        tonalCard = Color(0xFF1A1B21),
        tonalElevated = Color(0xFF22232B),
        tonalHighest = Color(0xFF2B2C36),
        tonalBorder = Color(0xFF2E303A),
        textPrimary = Color(0xFFEDEDEF),
        textSecondary = Color(0xFFA0A1AC),
    )
    AccentPalette.SYNTHWAVE -> quickSpec(0xFFFF4FD8, 0xFF22D3EE, 0xFFFACC15, 0xFF12081C)
    AccentPalette.SAKURA -> quickSpec(0xFFF9A8D4, 0xFFFDA4AF, 0xFFF5D0FE, 0xFF180D14)
    AccentPalette.SOLAR_ORANGE -> quickSpec(0xFFFB923C, 0xFFFACC15, 0xFFF87171, 0xFF190E07)
    AccentPalette.TOXIC_LIME -> quickSpec(0xFFA3E635, 0xFF34D399, 0xFFBEF264, 0xFF0B1407)
    AccentPalette.GLACIER -> quickSpec(0xFF38BDF8, 0xFF67E8F9, 0xFFBAE6FD, 0xFF07131A)
    AccentPalette.ULTRAVIOLET -> quickSpec(0xFF818CF8, 0xFFC084FC, 0xFF60A5FA, 0xFF0C0D1F)
    AccentPalette.RUBY_FIRE -> quickSpec(0xFFF43F5E, 0xFFFB923C, 0xFFFDA4AF, 0xFF1A080D)
    AccentPalette.GOLD_LUXE -> quickSpec(0xFFEAB308, 0xFFFDE047, 0xFFF59E0B, 0xFF141108)
    AccentPalette.AYU_MIRAGE -> quickSpec(0xFFFFCC66, 0xFF73D0FF, 0xFFD4BFFF, 0xFF1F2430, textP = 0xFFCBCCC6, textS = 0xFF8A919E)
    AccentPalette.AYU_DARK -> quickSpec(0xFFFFB454, 0xFF59C2FF, 0xFFD2A6FF, 0xFF0B0E14, textP = 0xFFBFBDB6, textS = 0xFF7D8594)
    AccentPalette.CATPPUCCIN -> quickSpec(0xFFCBA6F7, 0xFFF5C2E7, 0xFF89B4FA, 0xFF1E1E2E, textP = 0xFFCDD6F4, textS = 0xFFA6ADC8)
    AccentPalette.TOKYO_NIGHT -> quickSpec(0xFF7AA2F7, 0xFFBB9AF7, 0xFF7DCFFF, 0xFF16161E, textP = 0xFFC0CAF5, textS = 0xFF8994C2)
    AccentPalette.NORD -> quickSpec(0xFF88C0D0, 0xFF81A1C1, 0xFFB48EAD, 0xFF242933, textP = 0xFFECEFF4, textS = 0xFFAEB8CC)
    AccentPalette.DRACULA -> quickSpec(0xFFBD93F9, 0xFFFF79C6, 0xFF8BE9FD, 0xFF1E1F29, textP = 0xFFF8F8F2, textS = 0xFFA4ADC9)
    AccentPalette.GRUVBOX -> quickSpec(0xFFFABD2F, 0xFFFE8019, 0xFFB8BB26, 0xFF1D2021, textP = 0xFFEBDBB2, textS = 0xFFBDAE93)
    AccentPalette.MONOCHROME_ICE -> quickSpec(0xFFF4F4F5, 0xFFA1A1AA, 0xFFD4D4D8, 0xFF0A0A0C, textP = 0xFFFAFAFA, textS = 0xFFA1A1AA)
}

private fun quickSpec(
    pHex: Long,
    sHex: Long,
    tHex: Long,
    bgHex: Long,
    textP: Long = 0xFFF1F5F9,
    textS: Long = 0xFF94A3B8,
): PalettePresetSpec {
    val p = Color(pHex)
    val s = Color(sHex)
    val t = Color(tHex)
    val bg = Color(bgHex)
    return PalettePresetSpec(
        primary = p,
        onPrimary = if (ColorUtils.calculateLuminance(p.toArgb()) > 0.45) Color(0xFF0A0E17) else Color(0xFFF8FAFC),
        primaryContainer = lerp(bg, p, 0.30f),
        onPrimaryContainer = lerp(p, Color.White, 0.72f),
        secondary = s,
        onSecondary = Color(0xFF0A0E17),
        secondaryContainer = lerp(bg, s, 0.26f),
        onSecondaryContainer = lerp(s, Color.White, 0.72f),
        tertiary = t,
        onTertiary = Color(0xFF0A0E17),
        tertiaryContainer = lerp(bg, t, 0.24f),
        onTertiaryContainer = lerp(t, Color.White, 0.72f),
        tonalBg = bg,
        tonalPanel = lerp(bg, Color.White, 0.04f),
        tonalCard = lerp(bg, Color.White, 0.08f),
        tonalElevated = lerp(bg, Color.White, 0.13f),
        tonalHighest = lerp(bg, Color.White, 0.18f),
        tonalBorder = lerp(lerp(bg, Color.White, 0.16f), p, 0.18f),
        textPrimary = Color(textP),
        textSecondary = lerp(Color(textS), p, 0.14f),
    )
}

private fun shiftColorHsl(color: Color, hueDeltaDeg: Float, satMult: Float, lightDeltaPct: Float): Color {
    if (hueDeltaDeg == 0f && satMult == 1f && lightDeltaPct == 0f) return color
    val hsl = FloatArray(3)
    ColorUtils.colorToHSL(color.toArgb(), hsl)
    hsl[0] = ((hsl[0] + hueDeltaDeg) % 360f + 360f) % 360f
    hsl[1] = (hsl[1] * satMult).coerceIn(0f, 1f)
    hsl[2] = (hsl[2] + lightDeltaPct / 100f).coerceIn(0.02f, 0.98f)
    return Color(ColorUtils.HSLToColor(hsl))
}

private fun surfacesForSpec(
    spec: PalettePresetSpec,
    surfaceStyle: ThemeSurfaceStyle,
): DeckSurfaceTokens = when (surfaceStyle) {
    ThemeSurfaceStyle.LUMEN_STUDIO -> DeckSurfaceTokens(
        background = Color(0xFF090A0D),
        panelSurface = Color(0xFF0A0B0E),
        cardSurface = Color(0xFF101116),
        elevatedSurface = Color(0xFF15161E),
        highestSurface = Color(0xFF262830),
        hairlineBorder = Color(0xFF23242C),
        textPrimary = Color(0xFFFAFAFD),
        textSecondary = Color(0xFF92949F),
        successMuted = Color(0xFF77D6AF),
        warningMuted = Color(0xFFFFB267),
        dangerMuted = Color(0xFFFF858C),
        isLumen = true,
        isLumenCreator = false,
    )
    ThemeSurfaceStyle.LUMEN_CREATOR -> DeckSurfaceTokens(
        background = Color(0xFF000000),
        panelSurface = Color(0xFF070709),
        cardSurface = Color(0xFF0E0E11),
        elevatedSurface = Color(0xFF17171C),
        highestSurface = Color(0xFF25252D),
        hairlineBorder = Color(0xFF222228),
        textPrimary = Color(0xFFFAFAFD),
        textSecondary = Color(0xFFA2A2AD),
        successMuted = Color(0xFF77D6AF),
        warningMuted = Color(0xFFFFB267),
        dangerMuted = Color(0xFFFF858C),
        isLumen = true,
        isLumenCreator = true,
    )
    ThemeSurfaceStyle.TONAL_DARK -> DeckSurfaceTokens(
        background = spec.tonalBg,
        panelSurface = spec.tonalPanel,
        cardSurface = spec.tonalCard,
        elevatedSurface = spec.tonalElevated,
        highestSurface = spec.tonalHighest,
        hairlineBorder = spec.tonalBorder,
        textPrimary = spec.textPrimary,
        textSecondary = spec.textSecondary,
        successMuted = Color(0xFF7AD6A2),
        warningMuted = Color(0xFFF0C674),
        dangerMuted = Color(0xFFF28B96),
    )
    ThemeSurfaceStyle.HYBRID_OLED -> DeckSurfaceTokens(
        background = Color(0xFF000000),
        panelSurface = lerp(Color(0xFF000000), spec.tonalPanel, 0.72f),
        cardSurface = spec.tonalCard,
        elevatedSurface = spec.tonalElevated,
        highestSurface = spec.tonalHighest,
        hairlineBorder = lerp(spec.tonalBorder, spec.primary, 0.24f),
        textPrimary = spec.textPrimary,
        textSecondary = spec.textSecondary,
        successMuted = Color(0xFF7AD6A2),
        warningMuted = Color(0xFFF0C674),
        dangerMuted = Color(0xFFF28B96),
    )
    ThemeSurfaceStyle.OLED_NEON -> DeckSurfaceTokens(
        background = Color(0xFF000000),
        panelSurface = lerp(Color(0xFF000000), spec.tonalPanel, 0.45f),
        cardSurface = lerp(Color(0xFF000000), spec.tonalCard, 0.62f),
        elevatedSurface = lerp(Color(0xFF000000), spec.tonalElevated, 0.72f),
        highestSurface = lerp(Color(0xFF000000), spec.tonalHighest, 0.80f),
        hairlineBorder = lerp(spec.tonalBorder, spec.primary, 0.56f),
        textPrimary = spec.textPrimary,
        textSecondary = lerp(spec.textSecondary, spec.primary, 0.14f),
        successMuted = Color(0xFF5EE89A),
        warningMuted = Color(0xFFFBBF24),
        dangerMuted = Color(0xFFFB7185),
    )
    ThemeSurfaceStyle.FROSTED_GLASS -> DeckSurfaceTokens(
        background = lerp(Color(0xFF04060B), spec.tonalBg, 0.75f),
        panelSurface = spec.tonalPanel.copy(alpha = 0.84f),
        cardSurface = spec.tonalCard.copy(alpha = 0.80f),
        elevatedSurface = spec.tonalElevated.copy(alpha = 0.86f),
        highestSurface = spec.tonalHighest.copy(alpha = 0.92f),
        hairlineBorder = lerp(spec.tonalBorder, spec.primary, 0.34f),
        textPrimary = spec.textPrimary,
        textSecondary = spec.textSecondary,
        successMuted = Color(0xFF7AD6A2),
        warningMuted = Color(0xFFF0C674),
        dangerMuted = Color(0xFFF28B96),
    )
    ThemeSurfaceStyle.MIDNIGHT_AURORA -> DeckSurfaceTokens(
        background = lerp(Color(0xFF030408), spec.tonalBg, 0.60f),
        panelSurface = lerp(Color(0xFF060810), spec.tonalPanel, 0.78f),
        cardSurface = spec.tonalCard,
        elevatedSurface = spec.tonalElevated,
        highestSurface = spec.tonalHighest,
        hairlineBorder = lerp(spec.tonalBorder, spec.primary, 0.30f),
        textPrimary = spec.textPrimary,
        textSecondary = spec.textSecondary,
        successMuted = Color(0xFF7AD6A2),
        warningMuted = Color(0xFFF0C674),
        dangerMuted = Color(0xFFF28B96),
    )
    ThemeSurfaceStyle.DAYLIGHT_CLEAN -> DeckSurfaceTokens(
        background = lerp(Color(0xFFF5F7FB), spec.primary, 0.05f),
        panelSurface = lerp(Color(0xFFFFFFFF), spec.primary, 0.03f),
        cardSurface = Color(0xFFFFFFFF),
        elevatedSurface = lerp(Color(0xFFEEF2F7), spec.primary, 0.06f),
        highestSurface = lerp(Color(0xFFDFE5EF), spec.primary, 0.10f),
        hairlineBorder = lerp(Color(0xFFD0D7E3), spec.primary, 0.18f),
        textPrimary = Color(0xFF111827),
        textSecondary = Color(0xFF4B5563),
        successMuted = Color(0xFF16A34A),
        warningMuted = Color(0xFFD97706),
        dangerMuted = Color(0xFFDC2626),
    )
}

private fun buildThemeTokensAndScheme(
    palette: AccentPalette,
    surfaceStyle: ThemeSurfaceStyle,
    dynamicBase: ColorScheme?,
    hueShift: Float = 0f,
    satBoost: Float = 100f,
    shadeShift: Float = 0f,
): Pair<DeckSurfaceTokens, ColorScheme> {
    if (surfaceStyle == ThemeSurfaceStyle.LUMEN_STUDIO || surfaceStyle == ThemeSurfaceStyle.LUMEN_CREATOR) {
        val isCreator = surfaceStyle == ThemeSurfaceStyle.LUMEN_CREATOR
        val isMono = palette == AccentPalette.PLAIN_BLACK || palette == AccentPalette.MONOCHROME_ICE
        val baseSurfaces = surfacesForSpec(presetSpecFor(AccentPalette.PLAIN_BLACK), surfaceStyle)
        if (isMono) {
            val monoScheme = darkColorScheme(
                primary = if (isCreator) Color(0xFFFAFAFD) else Color(0xFFFFFFFF),
                onPrimary = if (isCreator) Color(0xFF080809) else Color(0xFF000000),
                primaryContainer = baseSurfaces.highestSurface,
                onPrimaryContainer = baseSurfaces.textPrimary,
                secondary = if (isCreator) Color(0xFFD2D2DA) else Color(0xFFBBBCC7),
                onSecondary = Color(0xFF000000),
                secondaryContainer = baseSurfaces.elevatedSurface,
                onSecondaryContainer = baseSurfaces.textPrimary,
                tertiary = Color(0xFFB7CCFF),
                onTertiary = Color(0xFF000000),
                tertiaryContainer = baseSurfaces.elevatedSurface,
                onTertiaryContainer = baseSurfaces.textPrimary,
                background = baseSurfaces.background,
                onBackground = baseSurfaces.textPrimary,
                surface = baseSurfaces.background,
                onSurface = baseSurfaces.textPrimary,
                surfaceVariant = baseSurfaces.elevatedSurface,
                onSurfaceVariant = baseSurfaces.textSecondary,
                surfaceDim = baseSurfaces.background,
                surfaceBright = baseSurfaces.highestSurface,
                surfaceContainerLowest = baseSurfaces.background,
                surfaceContainerLow = baseSurfaces.panelSurface,
                surfaceContainer = baseSurfaces.cardSurface,
                surfaceContainerHigh = baseSurfaces.elevatedSurface,
                surfaceContainerHighest = baseSurfaces.highestSurface,
                outline = if (isCreator) Color(0xFF393941) else Color(0xFF3F3F48),
                outlineVariant = baseSurfaces.hairlineBorder,
                error = baseSurfaces.dangerMuted,
                onError = Color(0xFF281013),
                errorContainer = Color(0xFF3E1E22),
                onErrorContainer = Color(0xFFFFD8DA),
            )
            return baseSurfaces to monoScheme
        }
        val (_, accentScheme) = buildThemeTokensAndScheme(
            palette = palette,
            surfaceStyle = ThemeSurfaceStyle.HYBRID_OLED,
            dynamicBase = dynamicBase,
            hueShift = hueShift,
            satBoost = satBoost,
            shadeShift = shadeShift,
        )
        val tintedSurfaces = baseSurfaces.copy(
            hairlineBorder = lerp(baseSurfaces.hairlineBorder, accentScheme.primary, 0.22f),
        )
        val accentedScheme = accentScheme.copy(
            background = tintedSurfaces.background,
            onBackground = tintedSurfaces.textPrimary,
            surface = tintedSurfaces.background,
            onSurface = tintedSurfaces.textPrimary,
            surfaceVariant = tintedSurfaces.elevatedSurface,
            onSurfaceVariant = tintedSurfaces.textSecondary,
            surfaceDim = tintedSurfaces.background,
            surfaceBright = tintedSurfaces.highestSurface,
            surfaceContainerLowest = tintedSurfaces.background,
            surfaceContainerLow = tintedSurfaces.panelSurface,
            surfaceContainer = tintedSurfaces.cardSurface,
            surfaceContainerHigh = tintedSurfaces.elevatedSurface,
            surfaceContainerHighest = tintedSurfaces.highestSurface,
            outline = lerp(if (isCreator) Color(0xFF393941) else Color(0xFF3F3F48), accentScheme.primary, 0.40f),
            outlineVariant = tintedSurfaces.hairlineBorder,
            error = tintedSurfaces.dangerMuted,
        )
        return tintedSurfaces to accentedScheme
    }

    if (palette == AccentPalette.DYNAMIC_YOU) {
        if (dynamicBase != null) {
            val dynamicSurfaces = when (surfaceStyle) {
                ThemeSurfaceStyle.LUMEN_STUDIO, ThemeSurfaceStyle.LUMEN_CREATOR ->
                    surfacesForSpec(presetSpecFor(AccentPalette.PLAIN_BLACK), surfaceStyle)
                ThemeSurfaceStyle.TONAL_DARK, ThemeSurfaceStyle.FROSTED_GLASS, ThemeSurfaceStyle.MIDNIGHT_AURORA -> DeckSurfaceTokens(
                    background = dynamicBase.background,
                    panelSurface = dynamicBase.surfaceContainerLow,
                    cardSurface = dynamicBase.surfaceContainer,
                    elevatedSurface = dynamicBase.surfaceContainerHigh,
                    highestSurface = dynamicBase.surfaceContainerHighest,
                    hairlineBorder = dynamicBase.outlineVariant,
                    textPrimary = dynamicBase.onBackground,
                    textSecondary = dynamicBase.onSurfaceVariant,
                    successMuted = Color(0xFF7AD6A2),
                    warningMuted = Color(0xFFF0C674),
                    dangerMuted = dynamicBase.error,
                )
                ThemeSurfaceStyle.HYBRID_OLED -> DeckSurfaceTokens(
                    background = Color(0xFF000000),
                    panelSurface = lerp(Color(0xFF000000), dynamicBase.surfaceContainerLow, 0.78f),
                    cardSurface = dynamicBase.surfaceContainer,
                    elevatedSurface = dynamicBase.surfaceContainerHigh,
                    highestSurface = dynamicBase.surfaceContainerHighest,
                    hairlineBorder = lerp(dynamicBase.outlineVariant, dynamicBase.primary, 0.24f),
                    textPrimary = dynamicBase.onBackground,
                    textSecondary = dynamicBase.onSurfaceVariant,
                    successMuted = Color(0xFF7AD6A2),
                    warningMuted = Color(0xFFF0C674),
                    dangerMuted = dynamicBase.error,
                )
                ThemeSurfaceStyle.OLED_NEON -> DeckSurfaceTokens(
                    background = Color(0xFF000000),
                    panelSurface = lerp(Color(0xFF000000), dynamicBase.surfaceContainerLow, 0.45f),
                    cardSurface = lerp(Color(0xFF000000), dynamicBase.surfaceContainer, 0.65f),
                    elevatedSurface = lerp(Color(0xFF000000), dynamicBase.surfaceContainerHigh, 0.74f),
                    highestSurface = lerp(Color(0xFF000000), dynamicBase.surfaceContainerHighest, 0.82f),
                    hairlineBorder = lerp(dynamicBase.outlineVariant, dynamicBase.primary, 0.58f),
                    textPrimary = dynamicBase.onBackground,
                    textSecondary = lerp(dynamicBase.onSurfaceVariant, dynamicBase.primary, 0.14f),
                    successMuted = Color(0xFF5EE89A),
                    warningMuted = Color(0xFFFBBF24),
                    dangerMuted = dynamicBase.error,
                )
                ThemeSurfaceStyle.DAYLIGHT_CLEAN -> DeckSurfaceTokens(
                    background = lerp(Color(0xFFF5F7FB), dynamicBase.primary, 0.05f),
                    panelSurface = lerp(Color(0xFFFFFFFF), dynamicBase.primary, 0.03f),
                    cardSurface = Color(0xFFFFFFFF),
                    elevatedSurface = lerp(Color(0xFFEEF2F7), dynamicBase.primary, 0.06f),
                    highestSurface = lerp(Color(0xFFDFE5EF), dynamicBase.primary, 0.10f),
                    hairlineBorder = lerp(Color(0xFFD0D7E3), dynamicBase.primary, 0.18f),
                    textPrimary = Color(0xFF111827),
                    textSecondary = Color(0xFF4B5563),
                    successMuted = Color(0xFF16A34A),
                    warningMuted = Color(0xFFD97706),
                    dangerMuted = Color(0xFFDC2626),
                )
            }
            val dynamicScheme = dynamicBase.copy(
                background = dynamicSurfaces.background,
                surface = dynamicSurfaces.background,
                surfaceDim = dynamicSurfaces.background,
                surfaceBright = dynamicSurfaces.highestSurface,
                surfaceContainerLowest = dynamicSurfaces.background,
                surfaceContainerLow = dynamicSurfaces.panelSurface,
                surfaceContainer = dynamicSurfaces.cardSurface,
                surfaceContainerHigh = dynamicSurfaces.elevatedSurface,
                surfaceContainerHighest = dynamicSurfaces.highestSurface,
                outlineVariant = dynamicSurfaces.hairlineBorder,
            )
            return dynamicSurfaces to dynamicScheme
        }
        return buildThemeTokensAndScheme(AccentPalette.COBALT, surfaceStyle, null)
    }

    val baseSpec = presetSpecFor(palette)
    val satM = (satBoost / 100f).coerceIn(0.5f, 1.5f)
    val spec = baseSpec.copy(
        primary = shiftColorHsl(baseSpec.primary, hueShift, satM, 0f),
        secondary = shiftColorHsl(baseSpec.secondary, hueShift, satM, 0f),
        tertiary = shiftColorHsl(baseSpec.tertiary, hueShift, satM, 0f),
        primaryContainer = shiftColorHsl(baseSpec.primaryContainer, hueShift, satM, shadeShift * 0.45f),
        secondaryContainer = shiftColorHsl(baseSpec.secondaryContainer, hueShift, satM, shadeShift * 0.45f),
        tonalBg = shiftColorHsl(baseSpec.tonalBg, hueShift, satM, shadeShift * 0.45f),
        tonalPanel = shiftColorHsl(baseSpec.tonalPanel, hueShift, satM, shadeShift * 0.45f),
        tonalCard = shiftColorHsl(baseSpec.tonalCard, hueShift, satM, shadeShift * 0.45f),
        tonalElevated = shiftColorHsl(baseSpec.tonalElevated, hueShift, satM, shadeShift * 0.45f),
        tonalHighest = shiftColorHsl(baseSpec.tonalHighest, hueShift, satM, shadeShift * 0.45f),
        tonalBorder = shiftColorHsl(baseSpec.tonalBorder, hueShift, satM, shadeShift * 0.45f),
    )
    val surfaces = surfacesForSpec(spec, surfaceStyle)
    val scheme = if (surfaceStyle == ThemeSurfaceStyle.DAYLIGHT_CLEAN) {
        val lightPrimary = shiftColorHsl(spec.primary, 0f, 1.05f, -12f)
        lightColorScheme(
            primary = lightPrimary,
            onPrimary = Color.White,
            primaryContainer = lerp(Color.White, lightPrimary, 0.16f),
            onPrimaryContainer = Color(0xFF0F172A),
            secondary = shiftColorHsl(spec.secondary, 0f, 1.05f, -12f),
            onSecondary = Color.White,
            secondaryContainer = lerp(Color.White, spec.secondary, 0.14f),
            onSecondaryContainer = Color(0xFF0F172A),
            tertiary = spec.tertiary,
            onTertiary = Color.White,
            background = surfaces.background,
            onBackground = surfaces.textPrimary,
            surface = surfaces.background,
            onSurface = surfaces.textPrimary,
            surfaceVariant = surfaces.elevatedSurface,
            onSurfaceVariant = surfaces.textSecondary,
            surfaceDim = surfaces.elevatedSurface,
            surfaceBright = surfaces.cardSurface,
            surfaceContainerLowest = surfaces.cardSurface,
            surfaceContainerLow = surfaces.panelSurface,
            surfaceContainer = surfaces.cardSurface,
            surfaceContainerHigh = surfaces.elevatedSurface,
            surfaceContainerHighest = surfaces.highestSurface,
            outline = surfaces.hairlineBorder,
            outlineVariant = surfaces.hairlineBorder,
            error = surfaces.dangerMuted,
            onError = Color.White,
        )
    } else {
        darkColorScheme(
            primary = if (surfaceStyle == ThemeSurfaceStyle.OLED_NEON && palette != AccentPalette.PLAIN_BLACK) {
                lerp(spec.primary, Color.White, 0.10f)
            } else {
                spec.primary
            },
            onPrimary = spec.onPrimary,
            primaryContainer = spec.primaryContainer,
            onPrimaryContainer = spec.onPrimaryContainer,
            secondary = spec.secondary,
            onSecondary = spec.onSecondary,
            secondaryContainer = spec.secondaryContainer,
            onSecondaryContainer = spec.onSecondaryContainer,
            tertiary = spec.tertiary,
            onTertiary = spec.onTertiary,
            tertiaryContainer = spec.tertiaryContainer,
            onTertiaryContainer = spec.onTertiaryContainer,
            background = surfaces.background,
            onBackground = surfaces.textPrimary,
            surface = surfaces.background,
            onSurface = surfaces.textPrimary,
            surfaceVariant = surfaces.elevatedSurface,
            onSurfaceVariant = surfaces.textSecondary,
            surfaceDim = surfaces.background,
            surfaceBright = surfaces.highestSurface,
            surfaceContainerLowest = surfaces.background,
            surfaceContainerLow = surfaces.panelSurface,
            surfaceContainer = surfaces.cardSurface,
            surfaceContainerHigh = surfaces.elevatedSurface,
            surfaceContainerHighest = surfaces.highestSurface,
            outline = lerp(surfaces.hairlineBorder, spec.primary, 0.25f),
            outlineVariant = surfaces.hairlineBorder,
            error = surfaces.dangerMuted,
            onError = Color(0xFF281013),
            errorContainer = Color(0xFF3E1E22),
            onErrorContainer = Color(0xFFF3D5D8),
        )
    }
    return surfaces to scheme
}

val ExpressiveShapes = Shapes(
    extraSmall = RoundedCornerShape(8.dp),
    small = RoundedCornerShape(12.dp),
    medium = RoundedCornerShape(18.dp),
    large = RoundedCornerShape(24.dp),
    extraLarge = RoundedCornerShape(30.dp),
)

val ExpressiveTypography = Typography(
    displaySmall = TextStyle(fontSize = 32.sp, lineHeight = 38.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-0.4).sp),
    headlineMedium = TextStyle(fontSize = 24.sp, lineHeight = 30.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-0.2).sp),
    headlineSmall = TextStyle(fontSize = 20.sp, lineHeight = 26.sp, fontWeight = FontWeight.SemiBold),
    titleLarge = TextStyle(fontSize = 18.sp, lineHeight = 23.sp, fontWeight = FontWeight.SemiBold),
    titleMedium = TextStyle(fontSize = 15.sp, lineHeight = 20.sp, fontWeight = FontWeight.Medium),
    titleSmall = TextStyle(fontSize = 13.5.sp, lineHeight = 18.sp, fontWeight = FontWeight.Medium),
    bodyLarge = TextStyle(fontSize = 15.sp, lineHeight = 21.sp, fontWeight = FontWeight.Normal),
    bodyMedium = TextStyle(fontSize = 13.sp, lineHeight = 18.sp, fontWeight = FontWeight.Normal),
    bodySmall = TextStyle(fontSize = 11.5.sp, lineHeight = 15.sp, fontWeight = FontWeight.Normal),
    labelLarge = TextStyle(fontSize = 13.sp, lineHeight = 17.sp, fontWeight = FontWeight.Medium),
    labelMedium = TextStyle(fontSize = 11.5.sp, lineHeight = 15.sp, fontWeight = FontWeight.Medium),
    labelSmall = TextStyle(fontSize = 10.5.sp, lineHeight = 13.sp, fontWeight = FontWeight.Medium, letterSpacing = 0.3.sp),
)

val GeistFontFamily = FontFamily(
    Font(R.font.lu_geist, FontWeight.Normal),
    Font(R.font.lu_geist, FontWeight.Medium),
    Font(R.font.lu_geist, FontWeight.SemiBold),
    Font(R.font.lu_geist, FontWeight.Bold),
)

val GeistMonoFontFamily = FontFamily(
    Font(R.font.lu_geistmono, FontWeight.Normal),
    Font(R.font.lu_geistmono, FontWeight.Medium),
)

val LumenStudioShapes = Shapes(
    extraSmall = RoundedCornerShape(6.dp),
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(14.dp),
    large = RoundedCornerShape(20.dp),
    extraLarge = RoundedCornerShape(24.dp),
)

val LumenCreatorShapes = Shapes(
    extraSmall = RoundedCornerShape(6.dp),
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(14.dp),
    large = RoundedCornerShape(16.dp),
    extraLarge = RoundedCornerShape(20.dp),
)

val LumenTypography = Typography(
    displaySmall = TextStyle(fontFamily = GeistFontFamily, fontSize = 32.sp, lineHeight = 38.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-0.8).sp),
    headlineMedium = TextStyle(fontFamily = GeistFontFamily, fontSize = 24.sp, lineHeight = 30.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-0.5).sp),
    headlineSmall = TextStyle(fontFamily = GeistFontFamily, fontSize = 20.sp, lineHeight = 26.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-0.3).sp),
    titleLarge = TextStyle(fontFamily = GeistFontFamily, fontSize = 18.sp, lineHeight = 23.sp, fontWeight = FontWeight.SemiBold, letterSpacing = (-0.2).sp),
    titleMedium = TextStyle(fontFamily = GeistFontFamily, fontSize = 15.sp, lineHeight = 20.sp, fontWeight = FontWeight.Medium),
    titleSmall = TextStyle(fontFamily = GeistFontFamily, fontSize = 13.5.sp, lineHeight = 18.sp, fontWeight = FontWeight.Medium),
    bodyLarge = TextStyle(fontFamily = GeistFontFamily, fontSize = 15.sp, lineHeight = 21.sp, fontWeight = FontWeight.Normal),
    bodyMedium = TextStyle(fontFamily = GeistFontFamily, fontSize = 13.sp, lineHeight = 18.sp, fontWeight = FontWeight.Normal),
    bodySmall = TextStyle(fontFamily = GeistFontFamily, fontSize = 11.5.sp, lineHeight = 15.sp, fontWeight = FontWeight.Normal),
    labelLarge = TextStyle(fontFamily = GeistFontFamily, fontSize = 13.sp, lineHeight = 17.sp, fontWeight = FontWeight.Medium),
    labelMedium = TextStyle(fontFamily = GeistFontFamily, fontSize = 11.5.sp, lineHeight = 15.sp, fontWeight = FontWeight.Medium),
    labelSmall = TextStyle(fontFamily = GeistMonoFontFamily, fontSize = 10.5.sp, lineHeight = 13.sp, fontWeight = FontWeight.Medium, letterSpacing = 0.2.sp),
)

@Composable
fun LumenHeroBackground(
    isCreator: Boolean,
    modifier: androidx.compose.ui.Modifier = androidx.compose.ui.Modifier,
) {
    Canvas(modifier = modifier) {
        val w = size.width
        val h = size.height
        val bg = Brush.linearGradient(
            colors = listOf(Color(0xFF17181E), Color(0xFF0D0E12), Color(0xFF131319)),
            start = Offset.Zero,
            end = Offset(w, h),
        )
        drawRect(brush = bg)
        val lines = 22
        for (i in 0 until lines) {
            val f = i.toFloat() / (lines - 1).toFloat()
            val path = Path()
            if (isCreator) {
                val sy = h * (0.90f + f * 0.40f)
                val c1y = h * (0.80f - f * 0.62f)
                val c2y = h * (-0.45f + f * 0.62f)
                val my = h * (0.21f + f * 0.60f)
                val ey = h * (-0.28f + f * 0.70f)
                path.moveTo(-4f, sy)
                path.cubicTo(w * 0.24f, c1y, w * 0.34f, c2y, w * 0.52f, my)
                path.cubicTo(w * 0.70f, my + (my - c2y), w * 0.76f, h * (1.0f - f * 0.4f), w + 12f, ey)
                val color = if (i % 2 == 0) Color(0x52D7D9EC) else Color(0x5CA59BDE)
                drawPath(path = path, color = color, style = Stroke(width = 1.1f, cap = StrokeCap.Round, join = StrokeJoin.Round))
            } else {
                val sy = h * (0.84f + f * 0.20f)
                val c1y = h * (1.07f - f * 0.20f)
                val c2y = h * (0.10f + f * 0.82f)
                val my = h * (0.49f + f * 0.39f)
                val ey = h * (0.03f + f * 0.41f)
                path.moveTo(0f, sy)
                path.cubicTo(w * 0.28f, c1y, w * 0.36f, c2y, w * 0.54f, my)
                path.cubicTo(w * 0.72f, my + (my - c2y), w * 0.81f, h * (1.30f - f * 1.62f), w * 1.05f, ey)
                drawPath(path = path, color = Color(0x47FFFFFF), style = Stroke(width = 0.9f, cap = StrokeCap.Round, join = StrokeJoin.Round))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3ExpressiveApi::class)
@Composable
fun DeckVaultTheme(
    accentPalette: AccentPalette = AccentPalette.DYNAMIC_YOU,
    pureBlackBackground: Boolean = true,
    surfaceStyle: ThemeSurfaceStyle = ThemeSurfaceStyle.LUMEN_STUDIO,
    hueShift: Float = 0f,
    satBoost: Float = 100f,
    shadeShift: Float = 0f,
    content: @Composable () -> Unit,
) {
    val context = LocalContext.current
    val dynamicBase = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && accentPalette == AccentPalette.DYNAMIC_YOU) {
        dynamicDarkColorScheme(context)
    } else {
        null
    }

    val (surfaces, colorScheme) = buildThemeTokensAndScheme(
        palette = accentPalette,
        surfaceStyle = surfaceStyle,
        dynamicBase = dynamicBase,
        hueShift = hueShift,
        satBoost = satBoost,
        shadeShift = shadeShift,
    )

    val activeShapes = when (surfaceStyle) {
        ThemeSurfaceStyle.LUMEN_STUDIO -> LumenStudioShapes
        ThemeSurfaceStyle.LUMEN_CREATOR -> LumenCreatorShapes
        else -> ExpressiveShapes
    }
    val activeTypography = when (surfaceStyle) {
        ThemeSurfaceStyle.LUMEN_STUDIO, ThemeSurfaceStyle.LUMEN_CREATOR -> LumenTypography
        else -> ExpressiveTypography
    }

    CompositionLocalProvider(LocalDeckSurfaces provides surfaces) {
        MaterialExpressiveTheme(
            colorScheme = colorScheme,
            motionScheme = MotionScheme.expressive(),
            shapes = activeShapes,
            typography = activeTypography,
            content = content,
        )
    }
}
