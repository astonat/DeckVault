import Foundation
import SwiftUI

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
        }
    }
}

enum ThemeSurfaceStyleIOS: String, CaseIterable, Codable, Identifiable {
    case tonalDark = "TONAL_DARK"
    case hybridOled = "HYBRID_OLED"
    case oledNeon = "OLED_NEON"

    var id: String { rawValue }

    var label: String {
        switch self {
        case .tonalDark: return "Tonal Dark"
        case .hybridOled: return "OLED + Tonal"
        case .oledNeon: return "OLED Neon"
        }
    }

    var subtitle: String {
        switch self {
        case .tonalDark: return "Rich color-tinted dark surfaces"
        case .hybridOled: return "Pure #000000 backdrop with tinted cards"
        case .oledNeon: return "Pure #000000 backdrop with vivid glowing accents"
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

    static func build(palette: AccentPaletteIOS, surfaceStyle: ThemeSurfaceStyleIOS) -> DeckThemeTokens {
        let s = palette.spec
        let primaryRaw = (surfaceStyle == .oledNeon && palette != .plainBlack)
            ? Color.lerpHex(s.primary, 0xFFFFFF, fraction: 0.10)
            : Color(rgbHex: s.primary)

        switch surfaceStyle {
        case .tonalDark:
            return DeckThemeTokens(
                background: Color(rgbHex: s.tonalBg),
                panelSurface: Color(rgbHex: s.tonalPanel),
                cardSurface: Color(rgbHex: s.tonalCard),
                elevatedSurface: Color(rgbHex: s.tonalElevated),
                highestSurface: Color(rgbHex: s.tonalHighest),
                hairlineBorder: Color(rgbHex: s.tonalBorder),
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: Color(rgbHex: s.primaryContainer),
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: Color(rgbHex: s.secondary),
                secondaryContainer: Color(rgbHex: s.secondaryContainer),
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: Color(rgbHex: s.tertiary),
                tertiaryContainer: Color(rgbHex: s.tertiaryContainer),
                onTertiaryContainer: Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: s.textPrimary),
                textSecondary: Color(rgbHex: s.textSecondary),
                successMuted: Color(rgbHex: 0x7AD6A2),
                warningMuted: Color(rgbHex: 0xF0C674),
                dangerMuted: Color(rgbHex: 0xF28B96)
            )
        case .hybridOled:
            return DeckThemeTokens(
                background: .black,
                panelSurface: Color.lerpHex(0x000000, s.tonalPanel, fraction: 0.72),
                cardSurface: Color(rgbHex: s.tonalCard),
                elevatedSurface: Color(rgbHex: s.tonalElevated),
                highestSurface: Color(rgbHex: s.tonalHighest),
                hairlineBorder: Color.lerpHex(s.tonalBorder, s.primary, fraction: 0.24),
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: Color(rgbHex: s.primaryContainer),
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: Color(rgbHex: s.secondary),
                secondaryContainer: Color(rgbHex: s.secondaryContainer),
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: Color(rgbHex: s.tertiary),
                tertiaryContainer: Color(rgbHex: s.tertiaryContainer),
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
                panelSurface: Color.lerpHex(0x000000, s.tonalPanel, fraction: 0.45),
                cardSurface: Color.lerpHex(0x000000, s.tonalCard, fraction: 0.62),
                elevatedSurface: Color.lerpHex(0x000000, s.tonalElevated, fraction: 0.72),
                highestSurface: Color.lerpHex(0x000000, s.tonalHighest, fraction: 0.80),
                hairlineBorder: Color.lerpHex(s.tonalBorder, s.primary, fraction: 0.56),
                primary: primaryRaw,
                onPrimary: Color(rgbHex: s.onPrimary),
                primaryContainer: Color(rgbHex: s.primaryContainer),
                onPrimaryContainer: Color(rgbHex: s.onPrimaryContainer),
                secondary: Color(rgbHex: s.secondary),
                secondaryContainer: Color(rgbHex: s.secondaryContainer),
                onSecondaryContainer: Color(rgbHex: s.onSecondaryContainer),
                tertiary: Color(rgbHex: s.tertiary),
                tertiaryContainer: Color(rgbHex: s.tertiaryContainer),
                onTertiaryContainer: Color(rgbHex: s.onTertiaryContainer),
                textPrimary: Color(rgbHex: s.textPrimary),
                textSecondary: Color.lerpHex(s.textSecondary, s.primary, fraction: 0.14),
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

    static func lerpHex(_ a: UInt32, _ b: UInt32, fraction: Double) -> Color {
        let t = min(1.0, max(0.0, fraction))
        let ar = Double((a >> 16) & 0xFF) / 255.0
        let ag = Double((a >> 8) & 0xFF) / 255.0
        let ab = Double(a & 0xFF) / 255.0
        let br = Double((b >> 16) & 0xFF) / 255.0
        let bg = Double((b >> 8) & 0xFF) / 255.0
        let bb = Double(b & 0xFF) / 255.0
        return Color(
            .sRGB,
            red: ar + (br - ar) * t,
            green: ag + (bg - ag) * t,
            blue: ab + (bb - ab) * t,
            opacity: 1.0
        )
    }
}

private struct StoredPrefsPayload: Codable {
    var accentPalette: AccentPaletteIOS = .cobalt
    var surfaceStyle: ThemeSurfaceStyleIOS = .hybridOled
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
}

@MainActor
final class DeckVaultPrefsIOS: ObservableObject {
    private static let storageKey = "dv_ios_user_prefs_v1"

    @Published var accentPalette: AccentPaletteIOS { didSet { persist() } }
    @Published var surfaceStyle: ThemeSurfaceStyleIOS { didSet { persist() } }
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
        DeckThemeTokens.build(palette: accentPalette, surfaceStyle: surfaceStyle)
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
        self.surfaceStyle = p.surfaceStyle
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
    }

    private func persist() {
        guard !isBootstrapping else { return }
        let payload = StoredPrefsPayload(
            accentPalette: accentPalette,
            surfaceStyle: surfaceStyle,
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
            mediaFilter: mediaFilter
        )
        if let data = try? JSONEncoder().encode(payload) {
            UserDefaults.standard.set(data, forKey: Self.storageKey)
        }
    }
}
