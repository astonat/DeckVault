import Foundation
import SwiftUI
import UIKit

enum AccentPaletteIOS: String, CaseIterable, Codable, Identifiable {
    case cobalt = "COBALT"
    case emerald = "EMERALD"
    case amethyst = "AMETHYST"
    case crimson = "CRIMSON"
    case amber = "AMBER"
    case cyberTeal = "CYBER_TEAL"
    case matteSlate = "MATTE_SLATE"
    case matteSage = "MATTE_SAGE"
    case matteClay = "MATTE_CLAY"
    case plainBlack = "PLAIN_BLACK"
    case synthwave = "SYNTHWAVE"
    case sakura = "SAKURA"
    case solarOrange = "SOLAR_ORANGE"
    case toxicLime = "TOXIC_LIME"
    case glacier = "GLACIER"
    case ultraviolet = "ULTRAVIOLET"
    case rubyFire = "RUBY_FIRE"
    case goldLuxe = "GOLD_LUXE"
    case ayuMirage = "AYU_MIRAGE"
    case ayuDark = "AYU_DARK"
    case catppuccin = "CATPPUCCIN"
    case tokyoNight = "TOKYO_NIGHT"
    case nord = "NORD"
    case dracula = "DRACULA"
    case gruvbox = "GRUVBOX"
    case monochromeIce = "MONOCHROME_ICE"

    var id: String { rawValue }

    var label: String {
        switch self {
        case .cobalt: return "Electric Cobalt"
        case .emerald: return "Emerald Forest"
        case .amethyst: return "Royal Amethyst"
        case .crimson: return "Crimson Velvet"
        case .amber: return "Amber Sunburst"
        case .cyberTeal: return "Cyber Teal"
        case .matteSlate: return "Matte Slate"
        case .matteSage: return "Matte Sage"
        case .matteClay: return "Matte Clay"
        case .plainBlack: return "Plain Black"
        case .synthwave: return "Synthwave Neon"
        case .sakura: return "Sakura Blossom"
        case .solarOrange: return "Solar Flare"
        case .toxicLime: return "Acid Lime"
        case .glacier: return "Glacier Ice"
        case .ultraviolet: return "Ultraviolet"
        case .rubyFire: return "Ruby Ember"
        case .goldLuxe: return "Champagne Gold"
        case .ayuMirage: return "Ayu Mirage"
        case .ayuDark: return "Ayu Dark"
        case .catppuccin: return "Catppuccin"
        case .tokyoNight: return "Tokyo Night"
        case .nord: return "Nord Frost"
        case .dracula: return "Dracula"
        case .gruvbox: return "Gruvbox Warm"
        case .monochromeIce: return "Silver Ice"
        }
    }

    var swatchColor: Color {
        Color(rgbHex: spec.primary)
    }

    var swatchBg: Color {
        self == .plainBlack ? .black : Color(rgbHex: spec.tonalPanel)
    }

    fileprivate var spec: PaletteSpecIOS {
        switch self {
        case .cobalt:
            return PaletteSpecIOS(
                primary: 0x60A5FA, onPrimary: 0x051C3D, primaryContainer: 0x1A438A, onPrimaryContainer: 0xDBEAFE,
                secondary: 0x38BDF8, secondaryContainer: 0x123B59, onSecondaryContainer: 0xD6F0FF,
                tertiary: 0xA5B4FC, tertiaryContainer: 0x2B316E, onTertiaryContainer: 0xE6EAFF,
                tonalBg: 0x091324, tonalPanel: 0x0F1D35, tonalCard: 0x142544, tonalElevated: 0x1B3157,
                tonalHighest: 0x243F6E, tonalBorder: 0x2B4B80, textPrimary: 0xEFF6FF, textSecondary: 0x93B7EA
            )
        case .emerald:
            return PaletteSpecIOS(
                primary: 0x34D399, onPrimary: 0x02291A, primaryContainer: 0x0A5C41, onPrimaryContainer: 0xD1FAE5,
                secondary: 0x2DD4BF, secondaryContainer: 0x0F4C45, onSecondaryContainer: 0xCCFBF1,
                tertiary: 0xA7F3D0, tertiaryContainer: 0x184A35, onTertiaryContainer: 0xE6FFF2,
                tonalBg: 0x071712, tonalPanel: 0x0C221A, tonalCard: 0x112E24, tonalElevated: 0x173C2F,
                tonalHighest: 0x1E4D3C, tonalBorder: 0x25614C, textPrimary: 0xECFDF5, textSecondary: 0x8CD9B5
            )
        case .amethyst:
            return PaletteSpecIOS(
                primary: 0xC084FC, onPrimary: 0x2B094F, primaryContainer: 0x561FA6, onPrimaryContainer: 0xF3E8FF,
                secondary: 0xF472B6, secondaryContainer: 0x661A45, onSecondaryContainer: 0xFCE7F3,
                tertiary: 0x93C5FD, tertiaryContainer: 0x1E3766, onTertiaryContainer: 0xDBEAFE,
                tonalBg: 0x120C20, tonalPanel: 0x1B132E, tonalCard: 0x23183C, tonalElevated: 0x2E204E,
                tonalHighest: 0x3B2963, tonalBorder: 0x4A347B, textPrimary: 0xF5F3FF, textSecondary: 0xC4B5FD
            )
        case .crimson:
            return PaletteSpecIOS(
                primary: 0xFB7185, onPrimary: 0x450614, primaryContainer: 0x9F1239, onPrimaryContainer: 0xFFE4E6,
                secondary: 0xFBBF24, secondaryContainer: 0x633A08, onSecondaryContainer: 0xFEF3C7,
                tertiary: 0xFDA4AF, tertiaryContainer: 0x661A29, onTertiaryContainer: 0xFFF1F2,
                tonalBg: 0x1B0A10, tonalPanel: 0x280F17, tonalCard: 0x33141D, tonalElevated: 0x421A26,
                tonalHighest: 0x542231, tonalBorder: 0x6A2A3D, textPrimary: 0xFFF1F2, textSecondary: 0xF9A8B8
            )
        case .amber:
            return PaletteSpecIOS(
                primary: 0xFBBF24, onPrimary: 0x362002, primaryContainer: 0x8C4808, onPrimaryContainer: 0xFEF3C7,
                secondary: 0xFB923C, secondaryContainer: 0x6E2F0A, onSecondaryContainer: 0xFFEDD5,
                tertiary: 0xFDE68A, tertiaryContainer: 0x52410C, onTertiaryContainer: 0xFEF9C3,
                tonalBg: 0x191207, tonalPanel: 0x241A0B, tonalCard: 0x2E220E, tonalElevated: 0x3C2C13,
                tonalHighest: 0x4C3818, tonalBorder: 0x63481F, textPrimary: 0xFFFBEB, textSecondary: 0xF6C768
            )
        case .cyberTeal:
            return PaletteSpecIOS(
                primary: 0x2DD4BF, onPrimary: 0x022923, primaryContainer: 0x0D5E57, onPrimaryContainer: 0xCCFBF1,
                secondary: 0xF472B6, secondaryContainer: 0x661A45, onSecondaryContainer: 0xFCE7F3,
                tertiary: 0x38BDF8, tertiaryContainer: 0x0C3E57, onTertiaryContainer: 0xE0F2FE,
                tonalBg: 0x071619, tonalPanel: 0x0D2024, tonalCard: 0x122B30, tonalElevated: 0x18393F,
                tonalHighest: 0x204A52, tonalBorder: 0x265A64, textPrimary: 0xF0FDFA, textSecondary: 0x7BE3D4
            )
        case .matteSlate:
            return PaletteSpecIOS(
                primary: 0xB9C3DE, onPrimary: 0x1C2233, primaryContainer: 0x2B344B, onPrimaryContainer: 0xE1E6F5,
                secondary: 0xA0BAC2, secondaryContainer: 0x202E34, onSecondaryContainer: 0xD5E4E9,
                tertiary: 0xCBB6BF, tertiaryContainer: 0x382930, onTertiaryContainer: 0xEBDEE3,
                tonalBg: 0x0D1017, tonalPanel: 0x141822, tonalCard: 0x1A1F2C, tonalElevated: 0x222838,
                tonalHighest: 0x2B3245, tonalBorder: 0x353D54, textPrimary: 0xEDF0F7, textSecondary: 0x9EA6BA
            )
        case .matteSage:
            return PaletteSpecIOS(
                primary: 0xA8C2B2, onPrimary: 0x13261B, primaryContainer: 0x23382C, onPrimaryContainer: 0xD6E6DC,
                secondary: 0xACBDC7, secondaryContainer: 0x212E35, onSecondaryContainer: 0xD8E3EA,
                tertiary: 0xC7BEA8, tertiaryContainer: 0x342E21, onTertiaryContainer: 0xE8E2D4,
                tonalBg: 0x0C120E, tonalPanel: 0x131B16, tonalCard: 0x19231D, tonalElevated: 0x202D25,
                tonalHighest: 0x28382F, tonalBorder: 0x31443A, textPrimary: 0xEDF2EE, textSecondary: 0x9BAEA1
            )
        case .matteClay:
            return PaletteSpecIOS(
                primary: 0xD1B3A7, onPrimary: 0x2F1D17, primaryContainer: 0x3F2B23, onPrimaryContainer: 0xF0DDD6,
                secondary: 0xB5BCC7, secondaryContainer: 0x252A34, onSecondaryContainer: 0xDCE1E9,
                tertiary: 0xBEBFA7, tertiaryContainer: 0x2F3022, onTertiaryContainer: 0xE2E3D4,
                tonalBg: 0x130E0D, tonalPanel: 0x1B1513, tonalCard: 0x231B18, tonalElevated: 0x2D231F,
                tonalHighest: 0x382C27, tonalBorder: 0x473731, textPrimary: 0xF3EFEA, textSecondary: 0xB3A29B
            )
        case .plainBlack:
            return PaletteSpecIOS(
                primary: 0xE2E2E7, onPrimary: 0x141418, primaryContainer: 0x282830, onPrimaryContainer: 0xF2F2F5,
                secondary: 0xB3B3BC, secondaryContainer: 0x1F1F26, onSecondaryContainer: 0xDFDFE5,
                tertiary: 0xC8C8D0, tertiaryContainer: 0x24242C, onTertiaryContainer: 0xE6E6EC,
                tonalBg: 0x0E0E12, tonalPanel: 0x14151A, tonalCard: 0x1A1B21, tonalElevated: 0x22232B,
                tonalHighest: 0x2B2C36, tonalBorder: 0x2E303A, textPrimary: 0xEDEDEF, textSecondary: 0xA0A1AC
            )
        case .synthwave: return .quick(0xFF4FD8, 0x22D3EE, 0xFACC15, 0x12081C)
        case .sakura: return .quick(0xF9A8D4, 0xFDA4AF, 0xF5D0FE, 0x180D14)
        case .solarOrange: return .quick(0xFB923C, 0xFACC15, 0xF87171, 0x190E07)
        case .toxicLime: return .quick(0xA3E635, 0x34D399, 0xBEF264, 0x0B1407)
        case .glacier: return .quick(0x38BDF8, 0x67E8F9, 0xBAE6FD, 0x07131A)
        case .ultraviolet: return .quick(0x818CF8, 0xC084FC, 0x60A5FA, 0x0C0D1F)
        case .rubyFire: return .quick(0xF43F5E, 0xFB923C, 0xFDA4AF, 0x1A080D)
        case .goldLuxe: return .quick(0xEAB308, 0xFDE047, 0xF59E0B, 0x141108)
        case .ayuMirage: return .quick(0xFFCC66, 0x73D0FF, 0xD4BFFF, 0x1F2430, textP: 0xCBCCC6, textS: 0x8A919E)
        case .ayuDark: return .quick(0xFFB454, 0x59C2FF, 0xD2A6FF, 0x0B0E14, textP: 0xBFBDB6, textS: 0x7D8594)
        case .catppuccin: return .quick(0xCBA6F7, 0xF5C2E7, 0x89B4FA, 0x1E1E2E, textP: 0xCDD6F4, textS: 0xA6ADC8)
        case .tokyoNight: return .quick(0x7AA2F7, 0xBB9AF7, 0x7DCFFF, 0x16161E, textP: 0xC0CAF5, textS: 0x8994C2)
        case .nord: return .quick(0x88C0D0, 0x81A1C1, 0xB48EAD, 0x242933, textP: 0xECEFF4, textS: 0xAEB8CC)
        case .dracula: return .quick(0xBD93F9, 0xFF79C6, 0x8BE9FD, 0x1E1F29, textP: 0xF8F8F2, textS: 0xA4ADC9)
        case .gruvbox: return .quick(0xFABD2F, 0xFE8019, 0xB8BB26, 0x1D2021, textP: 0xEBDBB2, textS: 0xBDAE93)
        case .monochromeIce: return .quick(0xF4F4F5, 0xA1A1AA, 0xD4D4D8, 0x0A0A0C, textP: 0xFAFAFA, textS: 0xA1A1AA)
        }
    }
}

enum ThemeSurfaceStyleIOS: String, CaseIterable, Codable, Identifiable {
    case lumenStudio = "LUMEN_STUDIO"
    case lumenCreator = "LUMEN_CREATOR"
    case tonalDark = "TONAL_DARK"
    case hybridOled = "HYBRID_OLED"
    case oledNeon = "OLED_NEON"
    case frostedGlass = "FROSTED_GLASS"
    case midnightAurora = "MIDNIGHT_AURORA"
    case daylightClean = "DAYLIGHT_CLEAN"

    var id: String { rawValue }

    var isLumen: Bool {
        self == .lumenStudio || self == .lumenCreator
    }

    var controlCornerRadius: CGFloat {
        self == .lumenStudio ? 24 : 10
    }

    var label: String {
        switch self {
        case .lumenStudio: return "Lumen Studio"
        case .lumenCreator: return "Lumen Creator"
        case .tonalDark: return "Classic: Tonal Dark"
        case .hybridOled: return "Classic: OLED + Tonal"
        case .oledNeon: return "Classic: OLED Neon"
        case .frostedGlass: return "Classic: Frosted Glass"
        case .midnightAurora: return "Classic: Midnight Aurora"
        case .daylightClean: return "Classic: Daylight Clean"
        }
    }

    var subtitle: String {
        switch self {
        case .lumenStudio: return "Default · OLED graphite · pill controls · ribbons"
        case .lumenCreator: return "Dense OLED · crisp 10px controls · violet contours"
        case .tonalDark: return "Rich color-tinted dark surfaces"
        case .hybridOled: return "Pure #000000 backdrop with tinted cards"
        case .oledNeon: return "Pure #000000 backdrop with vivid glowing accents"
        case .frostedGlass: return "Translucent tinted surfaces over deep aurora"
        case .midnightAurora: return "Deep radial backdrop with crisp matte cards"
        case .daylightClean: return "Crisp light surfaces tinted with your palette"
        }
    }
}

enum AmbientEffectIOS: String, CaseIterable, Codable, Identifiable {
    case none = "NONE"
    case snow = "SNOW"
    case rain = "RAIN"
    case sakura = "SAKURA"
    case embers = "EMBERS"
    case fireflies = "FIREFLIES"
    case stars = "STARS"
    case matrix = "MATRIX"

    var id: String { rawValue }

    var label: String {
        switch self {
        case .none: return "Off"
        case .snow: return "Snow"
        case .rain: return "Rain"
        case .sakura: return "Sakura"
        case .embers: return "Embers"
        case .fireflies: return "Fireflies"
        case .stars: return "Stars"
        case .matrix: return "Matrix"
        }
    }
}

enum CardAspectIOS: String, CaseIterable, Codable, Identifiable {
    case widescreen = "16:9"
    case classic = "4:3"
    case square = "1:1"
    case portrait = "3:4"

    var id: String { rawValue }
    var label: String { rawValue }

    var ratio: CGFloat {
        switch self {
        case .widescreen: return 16.0 / 9.0
        case .classic: return 4.0 / 3.0
        case .square: return 1.0
        case .portrait: return 0.75
        }
    }
}

fileprivate struct PaletteSpecIOS {
    let primary: UInt32
    let onPrimary: UInt32
    let primaryContainer: UInt32
    let onPrimaryContainer: UInt32
    let secondary: UInt32
    let secondaryContainer: UInt32
    let onSecondaryContainer: UInt32
    let tertiary: UInt32
    let tertiaryContainer: UInt32
    let onTertiaryContainer: UInt32
    let tonalBg: UInt32
    let tonalPanel: UInt32
    let tonalCard: UInt32
    let tonalElevated: UInt32
    let tonalHighest: UInt32
    let tonalBorder: UInt32
    let textPrimary: UInt32
    let textSecondary: UInt32

    static func quick(_ p: UInt32, _ s: UInt32, _ t: UInt32, _ bg: UInt32, textP: UInt32 = 0xF1F5F9, textS: UInt32 = 0x94A3B8) -> PaletteSpecIOS {
        PaletteSpecIOS(
            primary: p,
            onPrimary: 0x0A0E17,
            primaryContainer: blendHex(bg, p, 0.30),
            onPrimaryContainer: blendHex(p, 0xFFFFFF, 0.72),
            secondary: s,
            secondaryContainer: blendHex(bg, s, 0.26),
            onSecondaryContainer: blendHex(s, 0xFFFFFF, 0.72),
            tertiary: t,
            tertiaryContainer: blendHex(bg, t, 0.24),
            onTertiaryContainer: blendHex(t, 0xFFFFFF, 0.72),
            tonalBg: bg,
            tonalPanel: blendHex(bg, 0xFFFFFF, 0.04),
            tonalCard: blendHex(bg, 0xFFFFFF, 0.08),
            tonalElevated: blendHex(bg, 0xFFFFFF, 0.13),
            tonalHighest: blendHex(bg, 0xFFFFFF, 0.18),
            tonalBorder: blendHex(blendHex(bg, 0xFFFFFF, 0.16), p, 0.18),
            textPrimary: textP,
            textSecondary: blendHex(textS, p, 0.14)
        )
    }

    private static func blendHex(_ a: UInt32, _ b: UInt32, _ f: Double) -> UInt32 {
        let t = min(1.0, max(0.0, f))
        let ar = Double((a >> 16) & 0xFF), ag = Double((a >> 8) & 0xFF), ab = Double(a & 0xFF)
        let br = Double((b >> 16) & 0xFF), bg = Double((b >> 8) & 0xFF), bb = Double(b & 0xFF)
        let r = UInt32((ar + (br - ar) * t).rounded()) & 0xFF
        let g = UInt32((ag + (bg - ag) * t).rounded()) & 0xFF
        let bl = UInt32((ab + (bb - ab) * t).rounded()) & 0xFF
        return (r << 16) | (g << 8) | bl
    }
}

struct DeckThemeTokens {
    let background: Color
    let panelSurface: Color
    let cardSurface: Color
    let elevatedSurface: Color
    let highestSurface: Color
    let hairlineBorder: Color
    let primary: Color
    let onPrimary: Color
    let primaryContainer: Color
    let onPrimaryContainer: Color
    let secondary: Color
    let secondaryContainer: Color
    let onSecondaryContainer: Color
    let tertiary: Color
    let tertiaryContainer: Color
    let onTertiaryContainer: Color
    let textPrimary: Color
    let textSecondary: Color
    let successMuted: Color
    let warningMuted: Color
    let dangerMuted: Color

    static func build(
        palette: AccentPaletteIOS,
        surfaceStyle: ThemeSurfaceStyleIOS,
        hueShift: Double = 0,
        satBoost: Double = 100,
        shadeShift: Double = 0
    ) -> DeckThemeTokens {
        let s = palette.spec
        let satM = max(0.5, min(1.5, satBoost / 100.0))
        let txA = { (c: Color) in c.shiftedHsl(hueDelta: hueShift, satMult: satM, lightDelta: 0) }
        let txS = { (c: Color) in c.shiftedHsl(hueDelta: hueShift, satMult: satM, lightDelta: shadeShift * 0.45) }
        let primaryBase = (surfaceStyle == .oledNeon && palette != .plainBlack)
            ? Color.lerpHex(s.primary, 0xFFFFFF, fraction: 0.10)
            : Color(rgbHex: s.primary)
        let primaryRaw = txA(primaryBase)
        let secRaw = txA(Color(rgbHex: s.secondary))
        let terRaw = txA(Color(rgbHex: s.tertiary))
        let primCont = txS(Color(rgbHex: s.primaryContainer))
        let secCont = txS(Color(rgbHex: s.secondaryContainer))
        let terCont = txS(Color(rgbHex: s.tertiaryContainer))
        let tonalBg = txS(Color(rgbHex: s.tonalBg))
        let tonalPanel = txS(Color(rgbHex: s.tonalPanel))
        let tonalCard = txS(Color(rgbHex: s.tonalCard))
        let tonalElevated = txS(Color(rgbHex: s.tonalElevated))
        let tonalHighest = txS(Color(rgbHex: s.tonalHighest))
        let tonalBorder = txS(Color(rgbHex: s.tonalBorder))

        switch surfaceStyle {
        case .lumenStudio:
            let isMono = palette == .plainBlack || palette == .monochromeIce
            return DeckThemeTokens(
                background: Color(rgbHex: 0x090A0D),
                panelSurface: Color(rgbHex: 0x0A0B0E),
                cardSurface: Color(rgbHex: 0x101116),
                elevatedSurface: Color(rgbHex: 0x15161E),
                highestSurface: Color(rgbHex: 0x262830),
                hairlineBorder: isMono ? Color(rgbHex: 0x23242C) : Color.lerp(Color(rgbHex: 0x23242C), primaryRaw, 0.22),
                primary: isMono ? .white : primaryRaw,
                onPrimary: isMono ? .black : Color(rgbHex: s.onPrimary),
                primaryContainer: isMono ? Color(rgbHex: 0x262830) : primCont,
                onPrimaryContainer: isMono ? Color(rgbHex: 0xFAFAFD) : Color(rgbHex: s.onPrimaryContainer),
                secondary: isMono ? Color(rgbHex: 0xBBBCC7) : secRaw,
                secondaryContainer: isMono ? Color(rgbHex: 0x17171C) : secCont,
                onSecondaryContainer: isMono ? Color(rgbHex: 0xFAFAFD) : Color(rgbHex: s.onSecondaryContainer),
                tertiary: isMono ? Color(rgbHex: 0xB7CCFF) : terRaw,
                tertiaryContainer: isMono ? Color(rgbHex: 0x15161E) : terCont,
                onTertiaryContainer: isMono ? Color(rgbHex: 0xFAFAFD) : Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: 0xFAFAFD),
                textSecondary: Color(rgbHex: 0x92949F),
                successMuted: Color(rgbHex: 0x77D6AF),
                warningMuted: Color(rgbHex: 0xFFB267),
                dangerMuted: Color(rgbHex: 0xFF858C)
            )
        case .lumenCreator:
            let isMono = palette == .plainBlack || palette == .monochromeIce
            return DeckThemeTokens(
                background: .black,
                panelSurface: Color(rgbHex: 0x070709),
                cardSurface: Color(rgbHex: 0x0E0E11),
                elevatedSurface: Color(rgbHex: 0x17171C),
                highestSurface: Color(rgbHex: 0x25252D),
                hairlineBorder: isMono ? Color(rgbHex: 0x222228) : Color.lerp(Color(rgbHex: 0x222228), primaryRaw, 0.22),
                primary: isMono ? Color(rgbHex: 0xFAFAFD) : primaryRaw,
                onPrimary: isMono ? Color(rgbHex: 0x080809) : Color(rgbHex: s.onPrimary),
                primaryContainer: isMono ? Color(rgbHex: 0x25252D) : primCont,
                onPrimaryContainer: isMono ? Color(rgbHex: 0xFAFAFD) : Color(rgbHex: s.onPrimaryContainer),
                secondary: isMono ? Color(rgbHex: 0xD2D2DA) : secRaw,
                secondaryContainer: isMono ? Color(rgbHex: 0x16161B) : secCont,
                onSecondaryContainer: isMono ? Color(rgbHex: 0xFAFAFD) : Color(rgbHex: s.onSecondaryContainer),
                tertiary: isMono ? Color(rgbHex: 0xB7CCFF) : terRaw,
                tertiaryContainer: isMono ? Color(rgbHex: 0x17171C) : terCont,
                onTertiaryContainer: isMono ? Color(rgbHex: 0xFAFAFD) : Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: 0xFAFAFD),
                textSecondary: Color(rgbHex: 0xA2A2AD),
                successMuted: Color(rgbHex: 0x77D6AF),
                warningMuted: Color(rgbHex: 0xFFB267),
                dangerMuted: Color(rgbHex: 0xFF858C)
            )
        case .tonalDark, .midnightAurora:
            return DeckThemeTokens(
                background: surfaceStyle == .midnightAurora ? Color.lerp(Color(rgbHex: 0x030408), tonalBg, 0.60) : tonalBg,
                panelSurface: surfaceStyle == .midnightAurora ? Color.lerp(Color(rgbHex: 0x060810), tonalPanel, 0.78) : tonalPanel,
                cardSurface: tonalCard,
                elevatedSurface: tonalElevated,
                highestSurface: tonalHighest,
                hairlineBorder: tonalBorder,
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: primCont,
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: secRaw,
                secondaryContainer: secCont,
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: terRaw,
                tertiaryContainer: terCont,
                onTertiaryContainer: Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: s.textPrimary),
                textSecondary: Color(rgbHex: s.textSecondary),
                successMuted: Color(rgbHex: 0x7AD6A2),
                warningMuted: Color(rgbHex: 0xF0C674),
                dangerMuted: Color(rgbHex: 0xF28B96)
            )
        case .frostedGlass:
            return DeckThemeTokens(
                background: Color.lerp(Color(rgbHex: 0x04060B), tonalBg, 0.75),
                panelSurface: tonalPanel.opacity(0.84),
                cardSurface: tonalCard.opacity(0.80),
                elevatedSurface: tonalElevated.opacity(0.86),
                highestSurface: tonalHighest.opacity(0.92),
                hairlineBorder: Color.lerp(tonalBorder, primaryRaw, 0.34),
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: primCont,
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: secRaw,
                secondaryContainer: secCont,
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: terRaw,
                tertiaryContainer: terCont,
                onTertiaryContainer: Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: s.textPrimary),
                textSecondary: Color(rgbHex: s.textSecondary),
                successMuted: Color(rgbHex: 0x7AD6A2),
                warningMuted: Color(rgbHex: 0xF0C674),
                dangerMuted: Color(rgbHex: 0xF28B96)
            )
        case .daylightClean:
            let lightP = primaryRaw.shiftedHsl(hueDelta: 0, satMult: 1.05, lightDelta: -12)
            return DeckThemeTokens(
                background: Color.lerp(Color(rgbHex: 0xF5F7FB), lightP, 0.05),
                panelSurface: Color.lerp(.white, lightP, 0.03),
                cardSurface: .white,
                elevatedSurface: Color.lerp(Color(rgbHex: 0xEEF2F7), lightP, 0.06),
                highestSurface: Color.lerp(Color(rgbHex: 0xDFE5EF), lightP, 0.10),
                hairlineBorder: Color.lerp(Color(rgbHex: 0xD0D7E3), lightP, 0.18),
                primary: lightP,
                onPrimary: .white,
                primaryContainer: Color.lerp(.white, lightP, 0.16),
                onPrimaryContainer: Color(rgbHex: 0x0F172A),
                secondary: secRaw.shiftedHsl(hueDelta: 0, satMult: 1.05, lightDelta: -12),
                secondaryContainer: Color.lerp(.white, secRaw, 0.14),
                onSecondaryContainer: Color(rgbHex: 0x0F172A),
                tertiary: terRaw,
                tertiaryContainer: Color.lerp(.white, terRaw, 0.14),
                onTertiaryContainer: Color(rgbHex: 0x0F172A),
                textPrimary: Color(rgbHex: 0x111827),
                textSecondary: Color(rgbHex: 0x4B5563),
                successMuted: Color(rgbHex: 0x16A34A),
                warningMuted: Color(rgbHex: 0xD97706),
                dangerMuted: Color(rgbHex: 0xDC2626)
            )
        case .hybridOled:
            return DeckThemeTokens(
                background: .black,
                panelSurface: Color.lerp(.black, tonalPanel, 0.72),
                cardSurface: tonalCard,
                elevatedSurface: tonalElevated,
                highestSurface: tonalHighest,
                hairlineBorder: Color.lerp(tonalBorder, primaryRaw, 0.24),
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: primCont,
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: secRaw,
                secondaryContainer: secCont,
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: terRaw,
                tertiaryContainer: terCont,
                onTertiaryContainer: Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: s.textPrimary),
                textSecondary: Color(rgbHex: s.textSecondary),
                successMuted: Color(rgbHex: 0x7AD6A2),
                warningMuted: Color(rgbHex: 0xF0C674),
                dangerMuted: Color(rgbHex: 0xF28B96)
            )
        case .oledNeon:
            return DeckThemeTokens(
                background: .black,
                panelSurface: Color.lerp(.black, tonalPanel, 0.45),
                cardSurface: Color.lerp(.black, tonalCard, 0.62),
                elevatedSurface: Color.lerp(.black, tonalElevated, 0.72),
                highestSurface: Color.lerp(.black, tonalHighest, 0.80),
                hairlineBorder: Color.lerp(tonalBorder, primaryRaw, 0.56),
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: primCont,
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: secRaw,
                secondaryContainer: secCont,
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: terRaw,
                tertiaryContainer: terCont,
                onTertiaryContainer: Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: s.textPrimary),
                textSecondary: Color.lerp(Color(rgbHex: s.textSecondary), primaryRaw, 0.14),
                successMuted: Color(rgbHex: 0x5EE89A),
                warningMuted: Color(rgbHex: 0xFBBF24),
                dangerMuted: Color(rgbHex: 0xFB7185)
            )
        }
    }
}

private extension Color {
    init(rgbHex: UInt32) {
        let r = Double((rgbHex >> 16) & 0xFF) / 255.0
        let g = Double((rgbHex >> 8) & 0xFF) / 255.0
        let b = Double(rgbHex & 0xFF) / 255.0
        self.init(.sRGB, red: r, green: g, blue: b, opacity: 1.0)
    }

    static func lerp(_ a: Color, _ b: Color, _ fraction: Double) -> Color {
        let t = min(1.0, max(0.0, fraction))
        var ar: CGFloat = 0, ag: CGFloat = 0, ab: CGFloat = 0, aa: CGFloat = 1
        var br: CGFloat = 0, bg: CGFloat = 0, bb: CGFloat = 0, ba: CGFloat = 1
        UIColor(a).getRed(&ar, green: &ag, blue: &ab, alpha: &aa)
        UIColor(b).getRed(&br, green: &bg, blue: &bb, alpha: &ba)
        return Color(.sRGB, red: Double(ar + (br - ar) * t), green: Double(ag + (bg - ag) * t), blue: Double(ab + (bb - ab) * t), opacity: 1.0)
    }

    func shiftedHsl(hueDelta: Double, satMult: Double, lightDelta: Double) -> Color {
        if hueDelta == 0 && satMult == 1 && lightDelta == 0 { return self }
        var h: CGFloat = 0, s: CGFloat = 0, b: CGFloat = 0, a: CGFloat = 1
        UIColor(self).getHue(&h, saturation: &s, brightness: &b, alpha: &a)
        let nh = (((Double(h) * 360.0 + hueDelta).truncatingRemainder(dividingBy: 360.0)) + 360.0).truncatingRemainder(dividingBy: 360.0) / 360.0
        let ns = max(0.0, min(1.0, Double(s) * satMult))
        let nb = max(0.02, min(0.98, Double(b) + lightDelta / 100.0))
        return Color(UIColor(hue: CGFloat(nh), saturation: CGFloat(ns), brightness: CGFloat(nb), alpha: a))
    }

    static func lerpHex(_ a: UInt32, _ b: UInt32, fraction: Double) -> Color {
        lerp(Color(rgbHex: a), Color(rgbHex: b), fraction)
    }
}

private struct StoredPrefsPayload: Codable {
    var accentPalette: AccentPaletteIOS = .cobalt
    var surfaceStyle: ThemeSurfaceStyleIOS = .lumenStudio
    var lumenDefaultV180: Bool? = false
    var viewMode: String = "grid"
    var gridColumns: Int = 0
    var cardAspect: CardAspectIOS = .widescreen
    var compactListMode: Bool = false
    var showFileSize: Bool = true
    var showDuration: Bool = true
    var showResolutionBadge: Bool = true
    var showFileName: Bool = true
    var showModifiedDate: Bool = true
    var showDriveGauges: Bool = true
    var showQuickFolders: Bool = true
    var showSubfolderCounts: Bool = true
    var keepDrawerOpenOnNavigate: Bool = false
    var autoPlayVideos: Bool = true
    var defaultPlaybackSpeed: Double = 1.0
    var seekStepSeconds: Int = 10
    var recycleByDefault: Bool = true
    var keepAwake: Bool = false
    var mainSortMode: String = "size:desc"
    var treeSortMode: String = "size"
    var mediaFilter: String = "all"
    var hueShift: Double = 0
    var satBoost: Double = 100
    var shadeShift: Double = 0
    var ambientEffect: AmbientEffectIOS = .none
    var ambientDensity: Double = 70
    var ambientSpeed: Double = 100
    var ambientOpacity: Double = 65
    var ambientTint: Bool = false
}

@MainActor
final class DeckVaultPrefsIOS: ObservableObject {
    private static let storageKey = "dv_ios_user_prefs_v1"

    @Published var accentPalette: AccentPaletteIOS { didSet { persist() } }
    @Published var surfaceStyle: ThemeSurfaceStyleIOS { didSet { persist() } }
    @Published var hueShift: Double { didSet { persist() } }
    @Published var satBoost: Double { didSet { persist() } }
    @Published var shadeShift: Double { didSet { persist() } }
    @Published var ambientEffect: AmbientEffectIOS { didSet { persist() } }
    @Published var ambientDensity: Double { didSet { persist() } }
    @Published var ambientSpeed: Double { didSet { persist() } }
    @Published var ambientOpacity: Double { didSet { persist() } }
    @Published var ambientTint: Bool { didSet { persist() } }
    @Published var viewMode: String { didSet { persist() } }
    @Published var gridColumns: Int { didSet { persist() } }
    @Published var cardAspect: CardAspectIOS { didSet { persist() } }
    @Published var compactListMode: Bool { didSet { persist() } }
    @Published var showFileSize: Bool { didSet { persist() } }
    @Published var showDuration: Bool { didSet { persist() } }
    @Published var showResolutionBadge: Bool { didSet { persist() } }
    @Published var showFileName: Bool { didSet { persist() } }
    @Published var showModifiedDate: Bool { didSet { persist() } }
    @Published var showDriveGauges: Bool { didSet { persist() } }
    @Published var showQuickFolders: Bool { didSet { persist() } }
    @Published var showSubfolderCounts: Bool { didSet { persist() } }
    @Published var keepDrawerOpenOnNavigate: Bool { didSet { persist() } }
    @Published var autoPlayVideos: Bool { didSet { persist() } }
    @Published var defaultPlaybackSpeed: Double { didSet { persist() } }
    @Published var seekStepSeconds: Int { didSet { persist() } }
    @Published var recycleByDefault: Bool { didSet { persist() } }
    @Published var keepAwake: Bool { didSet { persist() } }
    @Published var mainSortMode: String { didSet { persist() } }
    @Published var treeSortMode: String { didSet { persist() } }
    @Published var mediaFilter: String { didSet { persist() } }

    var theme: DeckThemeTokens {
        DeckThemeTokens.build(
            palette: accentPalette,
            surfaceStyle: surfaceStyle,
            hueShift: hueShift,
            satBoost: satBoost,
            shadeShift: shadeShift
        )
    }

    private var isBootstrapping = true

    init() {
        let p: StoredPrefsPayload
        if let raw = UserDefaults.standard.data(forKey: Self.storageKey),
           let decoded = try? JSONDecoder().decode(StoredPrefsPayload.self, from: raw) {
            p = decoded
        } else {
            p = StoredPrefsPayload()
        }
        self.accentPalette = p.accentPalette
        let needsLumenMigration = !(p.lumenDefaultV180 ?? false)
        self.surfaceStyle = needsLumenMigration ? .lumenStudio : p.surfaceStyle
        self.hueShift = p.hueShift
        self.satBoost = p.satBoost
        self.shadeShift = p.shadeShift
        self.ambientEffect = p.ambientEffect
        self.ambientDensity = p.ambientDensity
        self.ambientSpeed = p.ambientSpeed
        self.ambientOpacity = p.ambientOpacity
        self.ambientTint = p.ambientTint
        self.viewMode = p.viewMode
        self.gridColumns = p.gridColumns
        self.cardAspect = p.cardAspect
        self.compactListMode = p.compactListMode
        self.showFileSize = p.showFileSize
        self.showDuration = p.showDuration
        self.showResolutionBadge = p.showResolutionBadge
        self.showFileName = p.showFileName
        self.showModifiedDate = p.showModifiedDate
        self.showDriveGauges = p.showDriveGauges
        self.showQuickFolders = p.showQuickFolders
        self.showSubfolderCounts = p.showSubfolderCounts
        self.keepDrawerOpenOnNavigate = p.keepDrawerOpenOnNavigate
        self.autoPlayVideos = p.autoPlayVideos
        self.defaultPlaybackSpeed = p.defaultPlaybackSpeed
        self.seekStepSeconds = p.seekStepSeconds
        self.recycleByDefault = p.recycleByDefault
        self.keepAwake = p.keepAwake
        self.mainSortMode = p.mainSortMode
        self.treeSortMode = p.treeSortMode
        self.mediaFilter = p.mediaFilter
        self.isBootstrapping = false
        if needsLumenMigration { persist() }
    }

    private func persist() {
        guard !isBootstrapping else { return }
        let payload = StoredPrefsPayload(
            accentPalette: accentPalette,
            surfaceStyle: surfaceStyle,
            lumenDefaultV180: true,
            viewMode: viewMode,
            gridColumns: gridColumns,
            cardAspect: cardAspect,
            compactListMode: compactListMode,
            showFileSize: showFileSize,
            showDuration: showDuration,
            showResolutionBadge: showResolutionBadge,
            showFileName: showFileName,
            showModifiedDate: showModifiedDate,
            showDriveGauges: showDriveGauges,
            showQuickFolders: showQuickFolders,
            showSubfolderCounts: showSubfolderCounts,
            keepDrawerOpenOnNavigate: keepDrawerOpenOnNavigate,
            autoPlayVideos: autoPlayVideos,
            defaultPlaybackSpeed: defaultPlaybackSpeed,
            seekStepSeconds: seekStepSeconds,
            recycleByDefault: recycleByDefault,
            keepAwake: keepAwake,
            mainSortMode: mainSortMode,
            treeSortMode: treeSortMode,
            mediaFilter: mediaFilter,
            hueShift: hueShift,
            satBoost: satBoost,
            shadeShift: shadeShift,
            ambientEffect: ambientEffect,
            ambientDensity: ambientDensity,
            ambientSpeed: ambientSpeed,
            ambientOpacity: ambientOpacity,
            ambientTint: ambientTint
        )
        if let data = try? JSONEncoder().encode(payload) {
            UserDefaults.standard.set(data, forKey: Self.storageKey)
        }
    }
}

extension Font {
    static func lumen(_ size: CGFloat, weight: Font.Weight = .regular) -> Font {
        Font.custom("Geist-Regular", size: size).weight(weight)
    }

    static func lumenMono(_ size: CGFloat, weight: Font.Weight = .regular) -> Font {
        Font.custom("GeistMono-Regular", size: size).weight(weight)
    }
}

struct LumenHeroArtworkIOS: View {
    let isCreator: Bool

    var body: some View {
        Canvas { ctx, size in
            let w = size.width
            let h = size.height
            let lines = 18
            for i in 0..<lines {
                let f = Double(i) / Double(lines - 1)
                var p = Path()
                if isCreator {
                    let sy = h * (0.90 + f * 0.42)
                    let c1y = h * (0.80 - f * 0.62)
                    let c2y = h * (-0.45 + f * 0.62)
                    let my = h * (0.21 + f * 0.60)
                    let ey = h * (-0.28 + f * 0.70)
                    p.move(to: CGPoint(x: -4, y: sy))
                    p.addCurve(to: CGPoint(x: w * 0.52, y: my), control1: CGPoint(x: w * 0.24, y: c1y), control2: CGPoint(x: w * 0.34, y: c2y))
                    p.addCurve(to: CGPoint(x: w + 12, y: ey), control1: CGPoint(x: w * 0.70, y: my + (my - c2y)), control2: CGPoint(x: w * 0.76, y: h * (1.0 - f * 0.4)))
                    let strokeColor = Color(rgbHex: i % 2 == 0 ? 0xD7D9EC : 0xA59BDE).opacity(0.32)
                    ctx.stroke(p, with: .color(strokeColor), lineWidth: 0.9)
                } else {
                    let sy = h * (0.84 + f * 0.20)
                    let c1y = h * (1.07 - f * 0.20)
                    let c2y = h * (0.10 + f * 0.82)
                    let my = h * (0.49 + f * 0.39)
                    let ey = h * (0.03 + f * 0.41)
                    p.move(to: CGPoint(x: 0, y: sy))
                    p.addCurve(to: CGPoint(x: w * 0.54, y: my), control1: CGPoint(x: w * 0.28, y: c1y), control2: CGPoint(x: w * 0.36, y: c2y))
                    p.addCurve(to: CGPoint(x: w * 1.05, y: ey), control1: CGPoint(x: w * 0.72, y: my + (my - c2y)), control2: CGPoint(x: w * 0.81, y: h * (1.3 - f * 1.62)))
                    ctx.stroke(p, with: .color(Color.white.opacity(0.28)), lineWidth: 0.75)
                }
            }
        }
        .allowsHitTesting(false)
    }
}

struct AmbientParticlesOverlayIOS: View {
    let effect: AmbientEffectIOS
    let densityPct: Double
    let speedPct: Double
    let opacityPct: Double
    let tintWithAccent: Bool
    let accentColor: Color
    let isLightSurface: Bool
    let paused: Bool

    var body: some View {
        if effect == .none || paused {
            EmptyView()
        } else {
            TimelineView(.animation(minimumInterval: 1.0 / 30.0)) { timeline in
                Canvas { ctx, size in
                    let t = timeline.date.timeIntervalSinceReferenceDate
                    let w = max(1.0, size.width)
                    let h = max(1.0, size.height)
                    let spd = max(0.25, min(2.5, speedPct / 100.0))
                    let op = max(0.08, min(1.0, opacityPct / 100.0))
                    let dens = max(0.15, min(1.8, densityPct / 100.0))
                    let baseCnt = effect == .rain ? 85 : (effect == .stars ? 95 : 55)
                    let count = max(10, Int(Double(baseCnt) * dens))
                    let baseSnow = isLightSurface ? Color(rgbHex: 0x475569) : Color(rgbHex: 0xF0F6FF)
                    let baseRain = isLightSurface ? Color(rgbHex: 0x3B82F6) : Color(rgbHex: 0xAAD2FF)

                    for i in 0..<count {
                        let fi = Double(i)
                        let s1 = (sin(fi * 12.9898) * 43758.5453).truncatingRemainder(dividingBy: 1.0).magnitude
                        let s2 = (sin(fi * 78.233) * 19341.123).truncatingRemainder(dividingBy: 1.0).magnitude
                        let s3 = (sin(fi * 39.425) * 31415.926).truncatingRemainder(dividingBy: 1.0).magnitude

                        switch effect {
                        case .snow:
                            let y = ((s2 * h + t * (28.0 + s3 * 36.0) * spd).truncatingRemainder(dividingBy: h + 20.0)) - 10.0
                            let x = ((s1 * w + sin(t * 1.1 + s3 * 6.28) * 16.0).truncatingRemainder(dividingBy: w + 20.0) + w + 20.0).truncatingRemainder(dividingBy: w + 20.0) - 10.0
                            let r = 1.4 + s3 * 2.6
                            let col = (tintWithAccent ? accentColor : baseSnow).opacity((0.35 + s1 * 0.55) * op)
                            ctx.fill(Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)), with: .color(col))
                        case .rain:
                            let y = ((s2 * h + t * (420.0 + s3 * 220.0) * spd).truncatingRemainder(dividingBy: h + 30.0)) - 15.0
                            let x = ((s1 * (w + 100.0) - t * 65.0 * spd).truncatingRemainder(dividingBy: w + 100.0) + w + 100.0).truncatingRemainder(dividingBy: w + 100.0) - 50.0
                            var p = Path()
                            p.move(to: CGPoint(x: x, y: y))
                            p.addLine(to: CGPoint(x: x + 4.5, y: y - (12.0 + s3 * 14.0)))
                            ctx.stroke(p, with: .color((tintWithAccent ? accentColor : baseRain).opacity((0.25 + s1 * 0.4) * op)), lineWidth: 1.0 + s3 * 0.7)
                        case .sakura:
                            let y = ((s2 * h + t * (30.0 + s3 * 28.0) * spd).truncatingRemainder(dividingBy: h + 24.0)) - 12.0
                            let x = ((s1 * w + t * 18.0 * spd + sin(t * 1.3 + s3 * 6.28) * 18.0).truncatingRemainder(dividingBy: w + 24.0) + w + 24.0).truncatingRemainder(dividingBy: w + 24.0) - 12.0
                            let r = 3.2 + s3 * 3.5
                            let col = (tintWithAccent ? accentColor : Color(rgbHex: 0xF9A8D4)).opacity((0.45 + s1 * 0.4) * op)
                            ctx.fill(Path(ellipseIn: CGRect(x: x - r, y: y - r * 0.55, width: r * 2, height: r * 1.1)), with: .color(col))
                        case .embers:
                            let rawY = (s2 * h - t * (34.0 + s3 * 48.0) * spd).truncatingRemainder(dividingBy: h + 20.0)
                            let y = rawY < 0 ? rawY + h + 20.0 : rawY
                            let x = ((s1 * w + sin(t * 2.0 + s3 * 6.28) * 14.0).truncatingRemainder(dividingBy: w + 20.0) + w + 20.0).truncatingRemainder(dividingBy: w + 20.0) - 10.0
                            let fade = max(0.1, min(1.0, y / (h * 0.85)))
                            let r = 1.2 + s3 * 2.2
                            let col = (tintWithAccent ? accentColor : Color(rgbHex: s3 > 0.5 ? 0xFB923C : 0xFACC15)).opacity(fade * 0.85 * op)
                            ctx.fill(Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)), with: .color(col))
                        case .fireflies:
                            let x = ((s1 * w + sin(t * 0.65 * spd + s3 * 6.28) * 45.0).truncatingRemainder(dividingBy: w) + w).truncatingRemainder(dividingBy: w)
                            let y = ((s2 * h + cos(t * 0.55 * spd + s1 * 6.28) * 40.0).truncatingRemainder(dividingBy: h) + h).truncatingRemainder(dividingBy: h)
                            let glow = 0.25 + 0.75 * (0.5 + 0.5 * sin(t * (1.2 + s3 * 1.5) + s1 * 6.28))
                            let r = 3.5 + s3 * 4.5
                            let col = (tintWithAccent ? accentColor : Color(rgbHex: 0xBEF264)).opacity(glow * op * 0.75)
                            ctx.fill(Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)), with: .color(col))
                        case .stars:
                            let x = s1 * w, y = s2 * h
                            let tw = 0.35 + 0.65 * (0.5 + 0.5 * sin(t * (0.8 + s3 * 2.0) + s1 * 6.28))
                            let r = 0.7 + s3 * 1.5
                            let col = (tintWithAccent ? accentColor : baseSnow).opacity((0.25 + s2 * 0.75) * tw * op)
                            ctx.fill(Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2)), with: .color(col))
                        case .matrix:
                            let colX = (fi.truncatingRemainder(dividingBy: max(10.0, floor(w / 22.0)))) * 22.0 + 10.0
                            let y = ((s2 * h + t * (95.0 + s3 * 60.0) * spd).truncatingRemainder(dividingBy: h + 40.0)) - 20.0
                            ctx.fill(Path(ellipseIn: CGRect(x: colX - 2.2, y: y - 2.2, width: 4.4, height: 4.4)), with: .color(accentColor.opacity(0.72 * op)))
                        case .none:
                            break
                        }
                    }
                }
            }
            .allowsHitTesting(false)
            .ignoresSafeArea()
        }
    }
}
