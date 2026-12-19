import SwiftUI
import UIKit
import AVFoundation
import AVKit
import CoreImage
import CoreImage.CIFilterBuiltins
import ImageIO
import UniformTypeIdentifiers
import Photos

// MARK: - Helpers & Models

enum DeckVaultVideoEditorHelpers {
    static func parentFolderName(_ path: String) -> String {
        if path.hasPrefix("ph://") { return "Photos Library" }
        let normalized = path.replacingOccurrences(of: "\\", with: "/")
        let comps = normalized.split(separator: "/")
        guard comps.count >= 2 else { return "" }
        return String(comps[comps.count - 2])
    }

    static func formatTimePrecise(_ sec: Double) -> String {
        guard sec.isFinite && sec >= 0 else { return "0:00.0" }
        let totalTenths = Int((sec * 10.0).rounded())
        let tenths = totalTenths % 10
        let totalSec = totalTenths / 10
        let h = totalSec / 3600
        let m = (totalSec % 3600) / 60
        let s = totalSec % 60
        if h > 0 {
            return String(format: "%d:%02d:%02d.%d", h, m, s, tenths)
        }
        return String(format: "%d:%02d.%d", m, s, tenths)
    }

    static func evenInt(_ v: CGFloat) -> Int {
        let r = max(2, Int(v.rounded()))
        return (r % 2 == 0) ? r : r + 1
    }

    static func normalizedOrientationTransform(for track: AVAssetTrack) -> (transform: CGAffineTransform, size: CGSize) {
        let nat = track.naturalSize
        let pref = track.preferredTransform
        let rect = CGRect(origin: .zero, size: nat).applying(pref)
        let norm = pref.concatenating(CGAffineTransform(translationX: -rect.origin.x, y: -rect.origin.y))
        return (norm, CGSize(width: abs(rect.width), height: abs(rect.height)))
    }
}

struct VideoEditSegmentIOS: Identifiable, Equatable {
    let id: UUID
    var startSec: Double
    var endSec: Double

    init(id: UUID = UUID(), startSec: Double, endSec: Double) {
        self.id = id
        self.startSec = startSec
        self.endSec = endSec
    }

    var durationSec: Double {
        max(0, endSec - startSec)
    }
}

struct NormalizedCropRectIOS: Equatable {
    var x: Double = 0.0
    var y: Double = 0.0
    var w: Double = 1.0
    var h: Double = 1.0

    var isFullFrame: Bool {
        x <= 0.002 && y <= 0.002 && w >= 0.996 && h >= 0.996
    }

    mutating func clamp() {
        w = max(0.08, min(1.0, w))
        h = max(0.08, min(1.0, h))
        x = max(0.0, min(1.0 - w, x))
        y = max(0.0, min(1.0 - h, y))
    }
}

enum VideoTextStyleIOS: String, CaseIterable, Identifiable {
    case classic = "Classic"
    case pill = "Pill"
    case outline = "Outline"
    case neon = "Neon"
    var id: String { rawValue }
}

struct VideoTextOverlayIOS: Identifiable, Equatable {
    let id: UUID
    var text: String
    var normX: Double // 0..1 center X
    var normY: Double // 0..1 center Y (top=0, bottom=1)
    var fontSize: Double // 18..64 relative to 720p canvas
    var style: VideoTextStyleIOS
    var colorHex: UInt32

    init(
        id: UUID = UUID(),
        text: String,
        normX: Double = 0.5,
        normY: Double = 0.78,
        fontSize: Double = 38,
        style: VideoTextStyleIOS = .pill,
        colorHex: UInt32 = 0xFFFFFF
    ) {
        self.id = id
        self.text = text
        self.normX = normX
        self.normY = normY
        self.fontSize = fontSize
        self.style = style
        self.colorHex = colorHex
    }
}

struct VideoEditorSnapshotIOS: Equatable {
    var segments: [VideoEditSegmentIOS]
    var selectedSegmentIndex: Int
    var cropEnabled: Bool
    var cropRect: NormalizedCropRectIOS
    var rotationDegrees: Int
    var flipH: Bool
    var flipV: Bool
    var speed: Double
    var muteAudio: Bool
    var volume: Float
    var colorGrade: LiveColorGradeIOS
    var filterName: String
    var textOverlays: [VideoTextOverlayIOS]
}

enum VideoExportPresetIOS: String, CaseIterable, Identifiable {
    case highQuality = "High Quality (MP4)"
    case hevcSmaller = "HEVC / Smaller (H.265)"
    case balanced1080 = "Balanced 1080p"
    case compact720 = "Compact 720p"
    case passthrough = "Fast Copy (Trim Only)"
    var id: String { rawValue }

    var avPreset: String {
        switch self {
        case .highQuality: return AVAssetExportPresetHighestQuality
        case .hevcSmaller: return AVAssetExportPresetHEVCHighestQuality
        case .balanced1080: return AVAssetExportPreset1920x1080
        case .compact720: return AVAssetExportPreset1280x720
        case .passthrough: return AVAssetExportPresetPassthrough
        }
    }

    var pcMode: String {
        switch self {
        case .passthrough: return "lossless"
        default: return "reencode"
        }
    }
}

enum VideoEditorSaveDestIOS: String, CaseIterable, Identifiable {
    case photos = "Save to iPhone Photos"
    case filesEdits = "Save to Files → Edits"
    case share = "Export & Share Sheet"
    var id: String { rawValue }
}

enum VideoExportEngineIOS: String, CaseIterable, Identifiable {
    case localIOS = "This iPhone"
    case remotePC = "Paired PC (FFmpeg)"
    var id: String { rawValue }
}

enum CapCutToolIOS: String, CaseIterable, Identifiable {
    case edit = "Edit"
    case speed = "Speed"
    case audio = "Audio"
    case adjust = "Adjust"
    case filters = "Filters"
    case crop = "Crop"
    case text = "Text"
    case turn = "Turn"
    case gif = "GIF"
    case frame = "Frame"

    var id: String { rawValue }

    var icon: String {
        switch self {
        case .edit: return "scissors"
        case .speed: return "gauge.with.needle"
        case .audio: return "waveform"
        case .adjust: return "slider.horizontal.3"
        case .filters: return "camera.filters"
        case .crop: return "crop"
        case .text: return "textformat"
        case .turn: return "rotate.right"
        case .gif: return "photo.on.rectangle.angled"
        case .frame: return "camera.fill"
        }
    }
}

struct CapCutFilterPresetIOS: Identifiable {
    let name: String
    let grade: LiveColorGradeIOS
    var id: String { name }

    static let all: [CapCutFilterPresetIOS] = [
        CapCutFilterPresetIOS(name: "Original", grade: LiveColorGradeIOS()),
        CapCutFilterPresetIOS(name: "Vivid", grade: LiveColorGradeIOS(brightness: 0.03, exposure: 0.05, contrast: 1.16, saturation: 1.38, sharpen: 0.2)),
        CapCutFilterPresetIOS(name: "Bright", grade: LiveColorGradeIOS(brightness: 0.16, exposure: 0.12, contrast: 1.05, saturation: 1.08)),
        CapCutFilterPresetIOS(name: "Warm", grade: LiveColorGradeIOS(brightness: 0.04, contrast: 1.08, saturation: 1.16, warmth: 0.45)),
        CapCutFilterPresetIOS(name: "Cool", grade: LiveColorGradeIOS(brightness: 0.0, contrast: 1.10, saturation: 1.08, warmth: -0.45)),
        CapCutFilterPresetIOS(name: "Cinema", grade: LiveColorGradeIOS(brightness: -0.04, contrast: 1.24, saturation: 0.88, warmth: 0.18, sharpen: 0.25, vignette: 0.45)),
        CapCutFilterPresetIOS(name: "Moody", grade: LiveColorGradeIOS(brightness: -0.14, contrast: 1.22, saturation: 0.72, vignette: 0.55)),
        CapCutFilterPresetIOS(name: "Vintage", grade: LiveColorGradeIOS(brightness: 0.05, contrast: 0.94, saturation: 0.68, warmth: 0.52, vignette: 0.4)),
        CapCutFilterPresetIOS(name: "B&W", grade: LiveColorGradeIOS(brightness: 0.0, contrast: 1.20, saturation: 0.0, sharpen: 0.15)),
        CapCutFilterPresetIOS(name: "Noir", grade: LiveColorGradeIOS(brightness: -0.08, contrast: 1.48, saturation: 0.0, vignette: 0.7)),
        CapCutFilterPresetIOS(name: "Pop", grade: LiveColorGradeIOS(brightness: 0.05, contrast: 1.28, saturation: 1.45, sharpen: 0.35)),
    ]
}

// MARK: - Single Source of Truth CoreImage Pipeline (100% Preview == Render Parity)

enum VideoColorFilterIOS {
    static func apply(
        to source: CIImage,
        grade: LiveColorGradeIOS,
        normTransform: CGAffineTransform?,
        rotationDegrees: Int,
        flipH: Bool,
        flipV: Bool,
        cropEnabled: Bool,
        cropRect: NormalizedCropRectIOS,
        rotSize: CGSize,
        renderSize: CGSize,
        compositionSec: Double,
        totalDurationSec: Double,
        renderedOverlays: [(image: CIImage, normX: Double, normY: Double)]
    ) -> CIImage {
        var img = source.clampedToExtent()

        if let nt = normTransform {
            img = img.transformed(by: nt)
            let ext = img.extent
            img = img.transformed(by: CGAffineTransform(translationX: -ext.origin.x, y: -ext.origin.y))
        }

        if rotationDegrees != 0 {
            let rad = -CGFloat(rotationDegrees) * .pi / 180.0
            img = img.transformed(by: CGAffineTransform(rotationAngle: rad))
            let ext = img.extent
            img = img.transformed(by: CGAffineTransform(translationX: -ext.origin.x, y: -ext.origin.y))
        }

        if flipH || flipV {
            img = img.transformed(by: CGAffineTransform(scaleX: flipH ? -1 : 1, y: flipV ? -1 : 1))
            let ext = img.extent
            img = img.transformed(by: CGAffineTransform(translationX: -ext.origin.x, y: -ext.origin.y))
        }

        if cropEnabled && !cropRect.isFullFrame {
            let pxX = CGFloat(cropRect.x) * rotSize.width
            let pxW = CGFloat(cropRect.w) * rotSize.width
            let pxH = CGFloat(cropRect.h) * rotSize.height
            let pxY = rotSize.height - (CGFloat(cropRect.y) * rotSize.height) - pxH
            img = img.cropped(to: CGRect(x: pxX, y: pxY, width: pxW, height: pxH))
            img = img.transformed(by: CGAffineTransform(translationX: -pxX, y: -pxY))
        }

        // Multiplicative brightness (matches standard video/CapCut exposure, keeps blacks deep & true!)
        if abs(grade.brightness) > 0.005 {
            let gain = CGFloat(max(0.05, 1.0 + grade.brightness))
            let m = CIFilter.colorMatrix()
            m.inputImage = img
            m.rVector = CIVector(x: gain, y: 0, z: 0, w: 0)
            m.gVector = CIVector(x: 0, y: gain, z: 0, w: 0)
            m.bVector = CIVector(x: 0, y: 0, z: gain, w: 0)
            if let out = m.outputImage { img = out }
        }

        if abs(grade.exposure) > 0.01 {
            let e = CIFilter.exposureAdjust()
            e.inputImage = img
            e.ev = Float(grade.exposure)
            if let out = e.outputImage { img = out }
        }

        if abs(grade.contrast - 1.0) > 0.005 || abs(grade.saturation - 1.0) > 0.005 {
            let c = CIFilter.colorControls()
            c.inputImage = img
            c.brightness = 0.0 // Never use linear additive brightness!
            c.contrast = Float(grade.contrast)
            c.saturation = Float(grade.saturation)
            if let out = c.outputImage { img = out }
        }

        if abs(grade.warmth) > 0.01 {
            let t = CIFilter.temperatureAndTint()
            t.inputImage = img
            t.neutral = CIVector(x: 6500, y: 0)
            t.targetNeutral = CIVector(x: CGFloat(6500 - grade.warmth * 2200), y: 0)
            if let out = t.outputImage { img = out }
        }

        if grade.sharpen > 0.02 {
            let s = CIFilter.sharpenLuminance()
            s.inputImage = img
            s.sharpness = Float(grade.sharpen)
            if let out = s.outputImage { img = out }
        }

        if grade.vignette > 0.02 {
            let v = CIFilter.vignette()
            v.inputImage = img
            v.intensity = Float(grade.vignette * 1.4)
            v.radius = Float(1.6)
            if let out = v.outputImage { img = out }
        }

        let targetRect = CGRect(origin: .zero, size: renderSize)
        img = img.cropped(to: targetRect)

        // Composite burned-in text overlays
        for ov in renderedOverlays {
            let ox = CGFloat(ov.normX) * renderSize.width - ov.image.extent.width / 2.0
            let oy = (1.0 - CGFloat(ov.normY)) * renderSize.height - ov.image.extent.height / 2.0
            let placed = ov.image.transformed(by: CGAffineTransform(translationX: ox, y: oy))
            img = placed.composited(over: img).cropped(to: targetRect)
        }

        // Fade in / out to black
        if grade.fadeSec > 0.05 && totalDurationSec > grade.fadeSec * 1.5 {
            var alpha: Double = 1.0
            if compositionSec < grade.fadeSec {
                alpha = max(0, min(1, compositionSec / grade.fadeSec))
            } else if compositionSec > totalDurationSec - grade.fadeSec {
                alpha = max(0, min(1, (totalDurationSec - compositionSec) / grade.fadeSec))
            }
            if alpha < 0.999 {
                let mult = CIFilter.colorMatrix()
                mult.inputImage = img
                let a = CGFloat(alpha)
                mult.rVector = CIVector(x: a, y: 0, z: 0, w: 0)
                mult.gVector = CIVector(x: 0, y: a, z: 0, w: 0)
                mult.bVector = CIVector(x: 0, y: 0, z: a, w: 0)
                if let out = mult.outputImage { img = out.cropped(to: targetRect) }
            }
        }

        return img
    }

    static func rasterizeTextOverlay(_ overlay: VideoTextOverlayIOS, canvasSize: CGSize) -> CIImage? {
        let trimmed = overlay.text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return nil }
        let scaleFactor = max(0.5, min(4.0, min(canvasSize.width, canvasSize.height) / 720.0))
        let pxFont = CGFloat(overlay.fontSize) * scaleFactor
        let font = UIFont.systemFont(ofSize: pxFont, weight: .heavy)
        let fg = UIColor(
            red: CGFloat((overlay.colorHex >> 16) & 0xFF) / 255.0,
            green: CGFloat((overlay.colorHex >> 8) & 0xFF) / 255.0,
            blue: CGFloat(overlay.colorHex & 0xFF) / 255.0,
            alpha: 1.0
        )

        var attrs: [NSAttributedString.Key: Any] = [
            .font: font,
            .foregroundColor: fg,
        ]
        if overlay.style == .outline {
            attrs[.strokeColor] = UIColor.black
            attrs[.strokeWidth] = -4.0
        } else if overlay.style == .neon {
            let shadow = NSShadow()
            shadow.shadowColor = fg
            shadow.shadowBlurRadius = pxFont * 0.45
            shadow.shadowOffset = .zero
            attrs[.shadow] = shadow
        } else if overlay.style == .classic {
            let shadow = NSShadow()
            shadow.shadowColor = UIColor.black.withAlphaComponent(0.75)
            shadow.shadowBlurRadius = pxFont * 0.14
            shadow.shadowOffset = CGSize(width: 0, height: 2)
            attrs[.shadow] = shadow
        }

        let str = NSAttributedString(string: trimmed, attributes: attrs)
        let maxW = max(120, canvasSize.width * 0.88)
        let bounds = str.boundingRect(with: CGSize(width: maxW, height: canvasSize.height * 0.5), options: [.usesLineFragmentOrigin, .usesFontLeading], context: nil)
        let padX = pxFont * (overlay.style == .pill ? 0.55 : 0.35)
        let padY = pxFont * (overlay.style == .pill ? 0.28 : 0.24)
        let imgSize = CGSize(width: ceil(bounds.width + padX * 2), height: ceil(bounds.height + padY * 2))

        let renderer = UIGraphicsImageRenderer(size: imgSize)
        let ui = renderer.image { ctx in
            if overlay.style == .pill {
                let rect = CGRect(origin: .zero, size: imgSize)
                let path = UIBezierPath(roundedRect: rect, cornerRadius: min(imgSize.height * 0.38, pxFont * 0.48))
                UIColor.black.withAlphaComponent(0.76).setFill()
                path.fill()
            }
            str.draw(in: CGRect(x: padX, y: padY, width: bounds.width + 2, height: bounds.height + 2))
        }
        return CIImage(image: ui)
    }
}

// MARK: - Interactive Draggable Visual Crop Overlay

struct VisualCropOverlayIOS: View {
    @Binding var crop: NormalizedCropRectIOS
    let accent: Color
    let aspectConstraint: Double

    @State private var dragStartCrop: NormalizedCropRectIOS? = nil

    var body: some View {
        GeometryReader { geo in
            let W = max(1, geo.size.width)
            let H = max(1, geo.size.height)
            let boxX = CGFloat(crop.x) * W
            let boxY = CGFloat(crop.y) * H
            let boxW = CGFloat(crop.w) * W
            let boxH = CGFloat(crop.h) * H

            ZStack {
                Path { path in
                    path.addRect(CGRect(x: 0, y: 0, width: W, height: H))
                    path.addRect(CGRect(x: boxX, y: boxY, width: boxW, height: boxH))
                }
                .fill(Color.black.opacity(0.55), style: FillStyle(eoFill: true))
                .allowsHitTesting(false)

                ZStack {
                    Rectangle()
                        .fill(Color.clear)
                        .contentShape(Rectangle())
                        .gesture(
                            DragGesture()
                                .onChanged { val in
                                    if dragStartCrop == nil { dragStartCrop = crop }
                                    guard let base = dragStartCrop else { return }
                                    var next = base
                                    next.x = base.x + Double(val.translation.width / W)
                                    next.y = base.y + Double(val.translation.height / H)
                                    next.clamp()
                                    crop = next
                                }
                                .onEnded { _ in dragStartCrop = nil }
                        )

                    Path { p in
                        p.move(to: CGPoint(x: boxW / 3, y: 0))
                        p.addLine(to: CGPoint(x: boxW / 3, y: boxH))
                        p.move(to: CGPoint(x: boxW * 2 / 3, y: 0))
                        p.addLine(to: CGPoint(x: boxW * 2 / 3, y: boxH))
                        p.move(to: CGPoint(x: 0, y: boxH / 3))
                        p.addLine(to: CGPoint(x: boxW, y: boxH / 3))
                        p.move(to: CGPoint(x: 0, y: boxH * 2 / 3))
                        p.addLine(to: CGPoint(x: boxW, y: boxH * 2 / 3))
                    }
                    .stroke(Color.white.opacity(0.35), lineWidth: 0.7)
                    .allowsHitTesting(false)

                    Rectangle()
                        .stroke(accent, lineWidth: 2)
                        .allowsHitTesting(false)
                }
                .frame(width: boxW, height: boxH)
                .position(x: boxX + boxW / 2, y: boxY + boxH / 2)

                cornerHandle(x: boxX, y: boxY, W: W, H: H, dxSign: -1, dySign: -1)
                cornerHandle(x: boxX + boxW, y: boxY, W: W, H: H, dxSign: 1, dySign: -1)
                cornerHandle(x: boxX, y: boxY + boxH, W: W, H: H, dxSign: -1, dySign: 1)
                cornerHandle(x: boxX + boxW, y: boxY + boxH, W: W, H: H, dxSign: 1, dySign: 1)
            }
        }
    }

    private func cornerHandle(x: CGFloat, y: CGFloat, W: CGFloat, H: CGFloat, dxSign: Double, dySign: Double) -> some View {
        Circle()
            .fill(accent)
            .frame(width: 24, height: 24)
            .overlay(Circle().stroke(Color.black, lineWidth: 2))
            .position(x: x, y: y)
            .gesture(
                DragGesture()
                    .onChanged { val in
                        if dragStartCrop == nil { dragStartCrop = crop }
                        guard let base = dragStartCrop else { return }
                        var next = base
                        let dx = Double(val.translation.width / W)
                        let dy = Double(val.translation.height / H)
                        if dxSign < 0 {
                            let newX = max(0, min(base.x + base.w - 0.1, base.x + dx))
                            next.w = base.w - (newX - base.x)
                            next.x = newX
                        } else {
                            next.w = max(0.1, min(1.0 - base.x, base.w + dx))
                        }
                        if dySign < 0 {
                            let newY = max(0, min(base.y + base.h - 0.1, base.y + dy))
                            next.h = base.h - (newY - base.y)
                            next.y = newY
                        } else {
                            next.h = max(0.1, min(1.0 - base.y, base.h + dy))
                        }
                        if aspectConstraint > 0 {
                            let targetH = (next.w * Double(W) / aspectConstraint) / Double(H)
                            if next.y + targetH <= 1.0 && targetH >= 0.08 {
                                next.h = targetH
                            }
                        }
                        next.clamp()
                        crop = next
                    }
                    .onEnded { _ in dragStartCrop = nil }
            )
    }
}

// MARK: - CapCut / TikTok iPhone Video Editor Studio

struct VideoEditorSheetIOS: View {
    let file: FileItemIOS
    let host: SavedHostIOS?
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss

    var initialStartSec: Double = 0
    var initialRotation: Int = 0
    var initialFlipH: Bool = false
    var initialFlipV: Bool = false
    var initialColorGrade: LiveColorGradeIOS = LiveColorGradeIOS()

    // Player & Source
    @State private var player: AVPlayer?
    @State private var playerItem: AVPlayerItem?
    @State private var sourceAsset: AVAsset?
    @State private var localTempSourceURL: URL? = nil
    @State private var timeObserver: Any?
    @State private var pipController: AVPictureInPictureController?
    @State private var filmstripFrames: [UIImage] = []

    @State private var isLoadingSource = true
    @State private var loadError = ""
    @State private var isPlaying = false
    @State private var currentTime: Double = 0
    @State private var duration: Double = 1.0
    @State private var timelineZoom: Double = 1.0
    @State private var isFullscreenPreview = false

    // Active CapCut Tool Drawer
    @State private var activeTool: CapCutToolIOS? = nil

    // Edit State + Undo/Redo History
    @State private var segments: [VideoEditSegmentIOS] = []
    @State private var selectedSegmentIndex: Int = 0
    @State private var previewLoopSelection = true
    @State private var cropEnabled = false
    @State private var previewCropped = false
    @State private var cropRect = NormalizedCropRectIOS()
    @State private var aspectConstraint: Double = 0
    @State private var rotationDegrees: Int = 0
    @State private var flipH = false
    @State private var flipV = false
    @State private var speed: Double = 1.0
    @State private var muteAudio = false
    @State private var volume: Float = 1.0
    @State private var normalizeAudioPC = false
    @State private var colorGrade = LiveColorGradeIOS()
    @State private var activeFilterName: String = "Original"
    @State private var textOverlays: [VideoTextOverlayIOS] = []
    @State private var selectedTextId: UUID? = nil
    @State private var newTextDraft = ""

    @State private var undoStack: [VideoEditorSnapshotIOS] = []
    @State private var redoStack: [VideoEditorSnapshotIOS] = []
    @State private var liveFilterRefreshTask: Task<Void, Never>?

    // Export Sheet State
    @State private var showExportSheet = false
    @State private var engine: VideoExportEngineIOS = .localIOS
    @State private var preset: VideoExportPresetIOS = .highQuality
    @State private var saveDest: VideoEditorSaveDestIOS = .photos
    @State private var pcSaveMode: String = "copy"
    @State private var recycleOriginal = false
    @State private var gifFps: Int = 10
    @State private var gifWidth: Int = 480

    @State private var isExporting = false
    @State private var exportProgress: Double = 0
    @State private var exportStatusText = ""
    @State private var exportError = ""
    @State private var activeExportSession: AVAssetExportSession?
    @State private var exportProgressTask: Task<Void, Never>?
    @State private var shareItem: ShareURLItem? = nil

    private var canUseRemotePC: Bool {
        guard let h = host else { return false }
        return !h.isLocalDevice && h.os.lowercased() == "windows" && h.ffmpeg
    }

    private var activeSegment: VideoEditSegmentIOS {
        if segments.indices.contains(selectedSegmentIndex) {
            return segments[selectedSegmentIndex]
        }
        return VideoEditSegmentIOS(startSec: 0, endSec: max(0.1, duration))
    }

    var body: some View {
        let theme = prefs.theme
        ZStack {
            Color.black.ignoresSafeArea()

            VStack(spacing: 0) {
                if !isFullscreenPreview {
                    capCutTopBar(theme: theme)
                }

                // Expansive Preview Canvas
                editorPreviewCanvas(theme: theme)
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                    .background(Color.black)

                // Compact Transport Bar right beneath preview
                transportBar(theme: theme)

                if !isFullscreenPreview {
                    if let tool = activeTool {
                        activeToolDrawer(tool: tool, theme: theme)
                            .transition(.move(edge: .bottom).combined(with: .opacity))
                    } else {
                        // Real Filmstrip Multi-Clip Timeline
                        filmstripTimelineArea(theme: theme)
                    }

                    // Pinned CapCut Icon Toolbar
                    capCutBottomToolbar(theme: theme)
                }
            }
        }
        .preferredColorScheme(.dark)
        .sheet(isPresented: $showExportSheet) {
            exportSheetView(theme: theme)
        }
        .sheet(item: $shareItem) { s in
            ActivityShareSheet(activityItems: [s.url])
        }
        .onAppear {
            rotationDegrees = initialRotation
            flipH = initialFlipH
            flipV = initialFlipV
            colorGrade = initialColorGrade
            recycleOriginal = prefs.recycleByDefault
            if canUseRemotePC {
                engine = .remotePC
            }
            Task { await loadVideoSource() }
        }
        .onDisappear {
            liveFilterRefreshTask?.cancel()
            cancelExport()
            cleanup()
        }
    }

    // MARK: - Top Bar (CapCut iOS)

    private func capCutTopBar(theme: DeckThemeTokens) -> some View {
        HStack(spacing: 10) {
            Button {
                cancelExport()
                cleanup()
                dismiss()
            } label: {
                Image(systemName: "xmark")
                    .font(.headline.weight(.semibold))
                    .foregroundStyle(.white)
                    .frame(width: 34, height: 34)
                    .background(Color.white.opacity(0.1), in: Circle())
            }

            // Undo / Redo
            HStack(spacing: 4) {
                Button { performUndo() } label: {
                    Image(systemName: "arrow.uturn.backward")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(undoStack.isEmpty ? .white.opacity(0.28) : .white)
                        .frame(width: 30, height: 30)
                }
                .disabled(undoStack.isEmpty)

                Button { performRedo() } label: {
                    Image(systemName: "arrow.uturn.forward")
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(redoStack.isEmpty ? .white.opacity(0.28) : .white)
                        .frame(width: 30, height: 30)
                }
                .disabled(redoStack.isEmpty)
            }

            Spacer()

            // Ratio quick badge
            Button {
                withAnimation(.easeInOut(duration: 0.18)) { activeTool = .crop }
            } label: {
                Text(cropEnabled && !cropRect.isFullFrame ? "Cropped" : "Ratio")
                    .font(.caption.weight(.bold))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(Color.white.opacity(0.14), in: Capsule())
            }

            // Bold Export button
            Button {
                showExportSheet = true
            } label: {
                HStack(spacing: 4) {
                    Text("Export")
                    Image(systemName: "arrow.up")
                }
                .font(.caption.weight(.heavy))
                .foregroundStyle(theme.onPrimaryContainer)
                .padding(.horizontal, 14)
                .padding(.vertical, 7)
                .background(theme.primary, in: Capsule())
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(Color.black)
    }

    // MARK: - Expansive Live Preview Canvas

    private func editorPreviewCanvas(theme: DeckThemeTokens) -> some View {
        GeometryReader { geo in
            ZStack {
                Color.black

                if isLoadingSource {
                    VStack(spacing: 10) {
                        ProgressView().tint(theme.primary)
                        Text("Loading studio preview...")
                            .font(.caption)
                            .foregroundStyle(.white.opacity(0.7))
                    }
                } else if !loadError.isEmpty {
                    Text(loadError)
                        .font(.caption)
                        .foregroundStyle(theme.warningMuted)
                        .padding()
                } else if let player = player {
                    let clipMask = previewCropped && cropEnabled
                    DeckVaultPlayerSurfaceIOS(
                        player: player,
                        fitMode: .fit,
                        rotationDegrees: 0, // Rotated & graded natively inside CoreImage videoComposition!
                        flipH: false,
                        flipV: false,
                        pipController: $pipController
                    )
                    .mask {
                        if clipMask {
                            Rectangle()
                                .frame(
                                    width: max(20, geo.size.width * CGFloat(cropRect.w)),
                                    height: max(20, geo.size.height * CGFloat(cropRect.h))
                                )
                                .position(
                                    x: geo.size.width * CGFloat(cropRect.x + cropRect.w / 2),
                                    y: geo.size.height * CGFloat(cropRect.y + cropRect.h / 2)
                                )
                        } else {
                            Rectangle()
                        }
                    }
                    .onTapGesture {
                        togglePlayPause()
                    }
                }

                // Visual draggable crop box
                if cropEnabled && !previewCropped && activeTool == .crop {
                    VisualCropOverlayIOS(
                        crop: $cropRect,
                        accent: theme.primary,
                        aspectConstraint: aspectConstraint
                    )
                }

                // Live draggable TikTok/CapCut Text Overlays
                ForEach($textOverlays) { $ov in
                    draggableTextOverlayView(ov: $ov, size: geo.size, theme: theme)
                }

                // Status overlay pill
                if !exportStatusText.isEmpty && !showExportSheet {
                    VStack {
                        Spacer()
                        Text(exportStatusText)
                            .font(.caption.weight(.bold))
                            .foregroundStyle(.white)
                            .padding(.horizontal, 12)
                            .padding(.vertical, 6)
                            .background(Color.black.opacity(0.82), in: Capsule())
                            .padding(.bottom, 10)
                    }
                    .allowsHitTesting(false)
                }
            }
        }
    }

    private func draggableTextOverlayView(ov: Binding<VideoTextOverlayIOS>, size: CGSize, theme: DeckThemeTokens) -> some View {
        let item = ov.wrappedValue
        let isSel = selectedTextId == item.id && activeTool == .text
        let fg = Color(
            red: Double((item.colorHex >> 16) & 0xFF) / 255.0,
            green: Double((item.colorHex >> 8) & 0xFF) / 255.0,
            blue: Double(item.colorHex & 0xFF) / 255.0
        )
        let scaledSize = CGFloat(item.fontSize) * max(0.35, min(1.0, size.height / 720.0))

        return Text(item.text)
            .font(.system(size: scaledSize, weight: .heavy))
            .foregroundStyle(fg)
            .padding(.horizontal, item.style == .pill ? 10 : 4)
            .padding(.vertical, item.style == .pill ? 5 : 2)
            .background(item.style == .pill ? Color.black.opacity(0.76) : Color.clear, in: RoundedRectangle(cornerRadius: 8))
            .shadow(color: item.style == .neon ? fg : (item.style == .classic || item.style == .outline ? .black.opacity(0.9) : .clear), radius: item.style == .neon ? 10 : 2)
            .overlay(
                RoundedRectangle(cornerRadius: 8)
                    .stroke(isSel ? theme.primary : Color.clear, style: StrokeStyle(lineWidth: 1.5, dash: [4, 3]))
            )
            .position(x: CGFloat(item.normX) * size.width, y: CGFloat(item.normY) * size.height)
            .onTapGesture {
                selectedTextId = item.id
                if activeTool != .text {
                    withAnimation(.easeInOut(duration: 0.16)) { activeTool = .text }
                }
            }
            .gesture(
                DragGesture()
                    .onChanged { val in
                        selectedTextId = item.id
                        ov.wrappedValue.normX = max(0.08, min(0.92, Double(val.location.x / max(1, size.width))))
                        ov.wrappedValue.normY = max(0.08, min(0.92, Double(val.location.y / max(1, size.height))))
                    }
            )
    }

    // MARK: - Transport Bar

    private func transportBar(theme: DeckThemeTokens) -> some View {
        HStack(spacing: 12) {
            Button { stepFrames(-1) } label: {
                Image(systemName: "backward.frame.fill")
                    .font(.caption)
                    .foregroundStyle(.white.opacity(0.85))
            }

            Button { togglePlayPause() } label: {
                Image(systemName: isPlaying ? "pause.fill" : "play.fill")
                    .font(.body.weight(.bold))
                    .foregroundStyle(theme.onPrimaryContainer)
                    .frame(width: 34, height: 34)
                    .background(theme.primary, in: Circle())
            }

            Button { stepFrames(1) } label: {
                Image(systemName: "forward.frame.fill")
                    .font(.caption)
                    .foregroundStyle(.white.opacity(0.85))
            }

            Text("\(DeckVaultVideoEditorHelpers.formatTimePrecise(currentTime)) / \(DeckVaultVideoEditorHelpers.formatTimePrecise(duration))")
                .font(.caption2.monospacedDigit().weight(.semibold))
                .foregroundStyle(.white.opacity(0.88))

            Spacer()

            Button {
                muteAudio.toggle()
                player?.isMuted = muteAudio
            } label: {
                Image(systemName: muteAudio ? "speaker.slash.fill" : "speaker.wave.2.fill")
                    .font(.subheadline)
                    .foregroundStyle(muteAudio ? theme.warningMuted : .white.opacity(0.85))
            }

            Button {
                previewLoopSelection.toggle()
            } label: {
                Image(systemName: "repeat")
                    .font(.subheadline)
                    .foregroundStyle(previewLoopSelection ? theme.primary : .white.opacity(0.5))
            }

            Button {
                withAnimation(.easeInOut(duration: 0.2)) {
                    isFullscreenPreview.toggle()
                }
            } label: {
                Image(systemName: isFullscreenPreview ? "arrow.down.right.and.arrow.up.left" : "arrow.up.left.and.arrow.down.right")
                    .font(.subheadline)
                    .foregroundStyle(.white.opacity(0.85))
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(Color(white: 0.06))
        .overlay(Rectangle().frame(height: 1).foregroundStyle(Color.white.opacity(0.08)), alignment: .bottom)
    }

    // MARK: - CapCut Filmstrip Multi-Clip Timeline

    private func filmstripTimelineArea(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 8) {
            // Quick timeline action row
            HStack(spacing: 8) {
                Button {
                    splitSelectedAtPlayhead()
                } label: {
                    Label("Split", systemImage: "scissors")
                        .font(.caption2.weight(.bold))
                }
                .buttonStyle(.bordered)
                .controlSize(.mini)
                .tint(theme.primary)

                Button {
                    setInAtPlayhead()
                } label: {
                    Text("Set In")
                        .font(.caption2.weight(.semibold))
                }
                .buttonStyle(.bordered)
                .controlSize(.mini)

                Button {
                    setOutAtPlayhead()
                } label: {
                    Text("Set Out")
                        .font(.caption2.weight(.semibold))
                }
                .buttonStyle(.bordered)
                .controlSize(.mini)

                Spacer()

                // Zoom selector
                Picker("Zoom", selection: $timelineZoom) {
                    Text("1×").tag(1.0)
                    Text("2×").tag(2.0)
                    Text("3×").tag(3.0)
                }
                .pickerStyle(.segmented)
                .frame(width: 112)
            }
            .padding(.horizontal, 12)

            // Real video thumbnail strip + playhead
            GeometryReader { geo in
                let totalW = max(geo.size.width - 24, geo.size.width * CGFloat(timelineZoom))
                let safeDur = max(0.1, duration)
                ScrollView(.horizontal, showsIndicators: false) {
                    ZStack(alignment: .leading) {
                        // Filmstrip thumbnails
                        HStack(spacing: 0) {
                            if filmstripFrames.isEmpty {
                                RoundedRectangle(cornerRadius: 8)
                                    .fill(Color.white.opacity(0.08))
                                    .frame(width: totalW, height: 54)
                            } else {
                                ForEach(Array(filmstripFrames.enumerated()), id: \.offset) { _, frame in
                                    Image(uiImage: frame)
                                        .resizable()
                                        .scaledToFill()
                                        .frame(width: totalW / CGFloat(filmstripFrames.count), height: 54)
                                        .clipped()
                                }
                            }
                        }
                        .clipShape(RoundedRectangle(cornerRadius: 8))
                        .opacity(0.5)

                        // Active kept segments overlaid brightly
                        ForEach(Array(segments.enumerated()), id: \.element.id) { idx, seg in
                            let x = CGFloat(seg.startSec / safeDur) * totalW
                            let w = max(14, CGFloat(seg.durationSec / safeDur) * totalW)
                            let isSel = idx == selectedSegmentIndex
                            RoundedRectangle(cornerRadius: 7)
                                .fill(isSel ? theme.primary.opacity(0.16) : Color.white.opacity(0.08))
                                .overlay(
                                    RoundedRectangle(cornerRadius: 7)
                                        .stroke(isSel ? theme.primary : Color.white.opacity(0.65), lineWidth: isSel ? 2.5 : 1.2)
                                )
                                .overlay(alignment: .topLeading) {
                                    Text("#\(idx + 1)")
                                        .font(.system(size: 9, weight: .heavy))
                                        .foregroundStyle(.black)
                                        .padding(.horizontal, 4)
                                        .padding(.vertical, 1)
                                        .background(isSel ? theme.primary : Color.white.opacity(0.85), in: RoundedRectangle(cornerRadius: 4))
                                        .padding(3)
                                }
                                .frame(width: w, height: 56)
                                .offset(x: x)
                                .onTapGesture {
                                    selectedSegmentIndex = idx
                                    seekTo(seg.startSec)
                                }
                        }

                        // Playhead
                        Rectangle()
                            .fill(Color.white)
                            .frame(width: 2.5, height: 64)
                            .shadow(color: .black, radius: 2)
                            .offset(x: max(0, min(totalW - 2, CGFloat(currentTime / safeDur) * totalW)))
                    }
                    .frame(width: totalW, height: 64)
                    .padding(.horizontal, 12)
                    .contentShape(Rectangle())
                    .gesture(
                        DragGesture(minimumDistance: 0)
                            .onChanged { val in
                                let frac = max(0, min(1, Double((val.location.x - 12) / max(1, totalW))))
                                seekTo(frac * safeDur)
                            }
                    )
                }
            }
            .frame(height: 68)

            // Compact Audio Track Pill
            HStack(spacing: 8) {
                Button {
                    withAnimation(.easeInOut(duration: 0.16)) { activeTool = .audio }
                } label: {
                    HStack(spacing: 6) {
                        Image(systemName: muteAudio ? "speaker.slash.fill" : "waveform")
                            .font(.caption2)
                        Text(muteAudio ? "Audio Muted (tap to edit)" : "Original Audio • \(Int(volume * 100))%")
                            .font(.caption2.weight(.semibold))
                        Spacer()
                        Text("\(segments.count) clip\(segments.count == 1 ? "" : "s")")
                            .font(.caption2.monospacedDigit())
                            .foregroundStyle(.white.opacity(0.65))
                    }
                    .foregroundStyle(muteAudio ? theme.warningMuted : .white.opacity(0.85))
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(Color.white.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
                }
            }
            .padding(.horizontal, 12)
            .padding(.bottom, 4)
        }
        .padding(.vertical, 8)
        .background(Color(white: 0.04))
    }

    // MARK: - CapCut Bottom Icon Toolbar

    private func capCutBottomToolbar(theme: DeckThemeTokens) -> some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 4) {
                ForEach(CapCutToolIOS.allCases) { tool in
                    let isSel = activeTool == tool
                    Button {
                        if tool == .frame {
                            Task { await saveSnapshotFrame() }
                        } else {
                            withAnimation(.easeInOut(duration: 0.18)) {
                                activeTool = isSel ? nil : tool
                                if tool == .crop {
                                    cropEnabled = true
                                }
                            }
                        }
                    } label: {
                        VStack(spacing: 4) {
                            Image(systemName: tool.icon)
                                .font(.system(size: 18, weight: .semibold))
                            Text(tool.rawValue)
                                .font(.system(size: 10, weight: .semibold))
                        }
                        .foregroundStyle(isSel ? theme.primary : .white.opacity(0.88))
                        .frame(width: 58, height: 52)
                        .background(isSel ? theme.primary.opacity(0.16) : Color.clear, in: RoundedRectangle(cornerRadius: 10))
                    }
                }
            }
            .padding(.horizontal, 8)
            .padding(.vertical, 6)
        }
        .background(Color(white: 0.08))
        .overlay(Rectangle().frame(height: 1).foregroundStyle(Color.white.opacity(0.1)), alignment: .top)
    }

    // MARK: - Slide-Up CapCut Tool Drawer

    @ViewBuilder
    private func activeToolDrawer(tool: CapCutToolIOS, theme: DeckThemeTokens) -> some View {
        VStack(spacing: 0) {
            HStack {
                Text(tool.rawValue)
                    .font(.subheadline.weight(.bold))
                    .foregroundStyle(.white)
                Spacer()
                Button {
                    withAnimation(.easeInOut(duration: 0.16)) { activeTool = nil }
                } label: {
                    Image(systemName: "checkmark.circle.fill")
                        .font(.title3)
                        .foregroundStyle(theme.primary)
                }
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 8)

            ScrollView {
                VStack(spacing: 10) {
                    switch tool {
                    case .edit: editDrawer(theme: theme)
                    case .speed: speedDrawer(theme: theme)
                    case .audio: audioDrawer(theme: theme)
                    case .adjust: adjustDrawer(theme: theme)
                    case .filters: filtersDrawer(theme: theme)
                    case .crop: cropDrawer(theme: theme)
                    case .text: textDrawer(theme: theme)
                    case .turn: turnDrawer(theme: theme)
                    case .gif: gifDrawer(theme: theme)
                    case .frame: EmptyView()
                    }
                }
                .padding(.horizontal, 14)
                .padding(.bottom, 12)
            }
            .frame(maxHeight: 205)
        }
        .background(Color(white: 0.07))
        .overlay(Rectangle().frame(height: 1).foregroundStyle(Color.white.opacity(0.1)), alignment: .top)
    }

    private func editDrawer(theme: DeckThemeTokens) -> some View {
        let seg = activeSegment
        return VStack(spacing: 10) {
            HStack(spacing: 8) {
                Button { splitSelectedAtPlayhead() } label: { Label("Split", systemImage: "scissors") }
                    .buttonStyle(.borderedProminent).controlSize(.small).tint(theme.primary)
                Button { duplicateSelectedSegment() } label: { Label("Dup", systemImage: "plus.square.on.square") }
                    .buttonStyle(.bordered).controlSize(.small)
                Button { moveSelectedSegment(-1) } label: { Image(systemName: "arrow.left") }
                    .buttonStyle(.bordered).controlSize(.small)
                    .disabled(selectedSegmentIndex <= 0)
                Button { moveSelectedSegment(1) } label: { Image(systemName: "arrow.right") }
                    .buttonStyle(.bordered).controlSize(.small)
                    .disabled(selectedSegmentIndex >= segments.count - 1)
                Button(role: .destructive) { deleteSelectedSegment() } label: { Image(systemName: "trash") }
                    .buttonStyle(.bordered).controlSize(.small)
                    .disabled(segments.count <= 1)
            }

            HStack {
                Text("Clip #\(selectedSegmentIndex + 1) Start: \(DeckVaultVideoEditorHelpers.formatTimePrecise(seg.startSec))")
                    .font(.caption2.monospacedDigit()).foregroundStyle(theme.primary)
                Spacer()
                Text("End: \(DeckVaultVideoEditorHelpers.formatTimePrecise(seg.endSec))")
                    .font(.caption2.monospacedDigit()).foregroundStyle(theme.secondary)
            }
            Slider(value: Binding(
                get: { seg.startSec },
                set: { v in
                    guard segments.indices.contains(selectedSegmentIndex) else { return }
                    let end = segments[selectedSegmentIndex].endSec
                    let clamped = max(0, min(max(0, end - 0.15), v))
                    segments[selectedSegmentIndex].startSec = clamped
                    seekTo(clamped)
                }
            ), in: 0...max(0.5, duration)).tint(theme.primary)

            Slider(value: Binding(
                get: { seg.endSec },
                set: { v in
                    guard segments.indices.contains(selectedSegmentIndex) else { return }
                    let start = segments[selectedSegmentIndex].startSec
                    let clamped = max(min(duration, start + 0.15), min(duration, v))
                    segments[selectedSegmentIndex].endSec = clamped
                    seekTo(clamped)
                }
            ), in: 0...max(0.5, duration)).tint(theme.secondary)
        }
    }

    private func speedDrawer(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 10) {
            Text("\(String(format: "%.2g", speed))× Speed")
                .font(.headline.monospacedDigit())
                .foregroundStyle(theme.primary)
            Slider(value: $speed, in: 0.25...4.0, step: 0.05)
                .tint(theme.primary)
                .onChange(of: speed) { val in
                    if isPlaying { player?.rate = Float(val) }
                }
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    ForEach([0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0], id: \.self) { s in
                        Button("\(String(format: "%.2g", s))×") {
                            pushUndo()
                            speed = s
                            if isPlaying { player?.rate = Float(s) }
                        }
                        .font(.caption.weight(.bold))
                        .buttonStyle(.bordered)
                        .controlSize(.small)
                        .tint(abs(speed - s) < 0.02 ? theme.primary : .white.opacity(0.7))
                    }
                }
            }
        }
    }

    private func audioDrawer(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 10) {
            HStack {
                Text("Volume")
                    .font(.caption.weight(.semibold))
                Spacer()
                Text(muteAudio ? "Muted" : "\(Int(volume * 100))%")
                    .font(.caption.monospacedDigit().weight(.bold))
                    .foregroundStyle(muteAudio ? theme.warningMuted : theme.primary)
            }
            Slider(value: Binding(
                get: { Double(volume) },
                set: { v in
                    volume = Float(v)
                    muteAudio = v < 0.01
                    player?.volume = volume
                    player?.isMuted = muteAudio
                }
            ), in: 0.0...2.0).tint(theme.primary)

            HStack(spacing: 8) {
                Toggle("Mute Audio", isOn: $muteAudio)
                    .toggleStyle(.button)
                    .controlSize(.small)
                    .tint(theme.warningMuted)
                    .onChange(of: muteAudio) { val in
                        player?.isMuted = val
                    }

                if canUseRemotePC && engine == .remotePC {
                    Toggle("Loudnorm", isOn: $normalizeAudioPC)
                        .toggleStyle(.button)
                        .controlSize(.small)
                        .tint(theme.primary)
                }

                Spacer()

                Button {
                    Task { await extractAudioM4A() }
                } label: {
                    Label("Extract .m4a", systemImage: "waveform")
                }
                .buttonStyle(.bordered)
                .controlSize(.small)
                .tint(theme.secondary)
            }
        }
    }

    private func adjustDrawer(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 8) {
            adjustSlider("Brightness", value: $colorGrade.brightness, range: -0.5...0.5, format: "%+.0f%%", scale: 100, tint: theme.primary)
            adjustSlider("Exposure", value: $colorGrade.exposure, range: -1.5...1.5, format: "%+.2f EV", tint: theme.primary)
            adjustSlider("Contrast", value: $colorGrade.contrast, range: 0.5...1.8, format: "%.2f×", tint: theme.primary)
            adjustSlider("Saturation", value: $colorGrade.saturation, range: 0.0...2.0, format: "%.2f×", tint: theme.primary)
            adjustSlider("Warmth", value: $colorGrade.warmth, range: -1.0...1.0, format: "%+.2f", tint: theme.secondary)
            adjustSlider("Sharpen", value: $colorGrade.sharpen, range: 0.0...1.5, format: "%.2f", tint: theme.secondary)
            adjustSlider("Vignette", value: $colorGrade.vignette, range: 0.0...1.5, format: "%.2f", tint: theme.secondary)
            adjustSlider("Fade In/Out", value: $colorGrade.fadeSec, range: 0.0...3.0, format: "%.1fs", tint: theme.secondary)
            HStack {
                Spacer()
                Button("Reset All") {
                    pushUndo()
                    colorGrade = LiveColorGradeIOS()
                    activeFilterName = "Original"
                    scheduleLiveFilterUpdate()
                }
                .font(.caption.weight(.bold))
                .buttonStyle(.bordered)
                .controlSize(.small)
            }
        }
    }

    private func adjustSlider(_ label: String, value: Binding<Double>, range: ClosedRange<Double>, format: String, scale: Double = 1.0, tint: Color) -> some View {
        VStack(spacing: 2) {
            HStack {
                Text(label).font(.caption2.weight(.semibold))
                Spacer()
                Text(String(format: format, value.wrappedValue * scale))
                    .font(.caption2.monospacedDigit().weight(.bold))
                    .foregroundStyle(tint)
            }
            Slider(value: value, in: range)
                .tint(tint)
                .onChange(of: value.wrappedValue) { _ in
                    scheduleLiveFilterUpdate()
                }
        }
    }

    private func filtersDrawer(theme: DeckThemeTokens) -> some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(CapCutFilterPresetIOS.all) { preset in
                    let isSel = activeFilterName == preset.name
                    Button {
                        pushUndo()
                        activeFilterName = preset.name
                        colorGrade = preset.grade
                        scheduleLiveFilterUpdate()
                    } label: {
                        VStack(spacing: 5) {
                            RoundedRectangle(cornerRadius: 10)
                                .fill(
                                    LinearGradient(
                                        colors: isSel ? [theme.primary, theme.secondary] : [Color.white.opacity(0.22), Color.white.opacity(0.08)],
                                        startPoint: .topLeading,
                                        endPoint: .bottomTrailing
                                    )
                                )
                                .frame(width: 64, height: 52)
                                .overlay(
                                    Image(systemName: preset.name == "B&W" || preset.name == "Noir" ? "circle.lefthalf.filled" : "camera.filters")
                                        .foregroundStyle(isSel ? .black : .white)
                                )
                                .overlay(RoundedRectangle(cornerRadius: 10).stroke(isSel ? theme.primary : .clear, lineWidth: 2))
                            Text(preset.name)
                                .font(.caption2.weight(.semibold))
                                .foregroundStyle(isSel ? theme.primary : .white.opacity(0.88))
                        }
                    }
                }
            }
            .padding(.vertical, 4)
        }
    }

    private func cropDrawer(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 10) {
            HStack(spacing: 8) {
                Toggle("Crop Box", isOn: $cropEnabled)
                    .toggleStyle(.button).controlSize(.small).tint(theme.primary)
                Toggle("Preview Cropped", isOn: $previewCropped)
                    .toggleStyle(.button).controlSize(.small).tint(theme.secondary)
                    .disabled(!cropEnabled)
                Spacer()
                Button("Reset") {
                    pushUndo()
                    cropRect = NormalizedCropRectIOS()
                    aspectConstraint = 0
                    cropEnabled = false
                    previewCropped = false
                }
                .font(.caption2).buttonStyle(.bordered).controlSize(.small)
            }
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    aspectBtn("Free", ratio: 0, theme: theme)
                    aspectBtn("9:16", ratio: 9.0 / 16.0, theme: theme)
                    aspectBtn("16:9", ratio: 16.0 / 9.0, theme: theme)
                    aspectBtn("1:1", ratio: 1.0, theme: theme)
                    aspectBtn("4:5", ratio: 4.0 / 5.0, theme: theme)
                    aspectBtn("4:3", ratio: 4.0 / 3.0, theme: theme)
                }
            }
            Text("Crop: \(Int(cropRect.w * 100))% × \(Int(cropRect.h * 100))% at (\(Int(cropRect.x * 100))%, \(Int(cropRect.y * 100))%)")
                .font(.caption2.monospacedDigit()).foregroundStyle(.white.opacity(0.7))
        }
    }

    private func aspectBtn(_ title: String, ratio: Double, theme: DeckThemeTokens) -> some View {
        Button(title) {
            pushUndo()
            cropEnabled = true
            aspectConstraint = ratio
            if ratio > 0 {
                let w = ratio >= 1.0 ? 0.92 : max(0.25, 0.92 * ratio)
                let h = ratio >= 1.0 ? max(0.25, 0.92 / ratio) : 0.92
                cropRect = NormalizedCropRectIOS(x: (1.0 - w) / 2.0, y: (1.0 - h) / 2.0, w: w, h: h)
            }
        }
        .font(.caption.weight(.bold))
        .buttonStyle(.bordered)
        .controlSize(.small)
        .tint(abs(aspectConstraint - ratio) < 0.01 ? theme.primary : .white.opacity(0.7))
    }

    private func textDrawer(theme: DeckThemeTokens) -> some View {
        let swatches: [UInt32] = [0xFFFFFF, 0x000000, 0xFF4D6D, 0xFFD166, 0x06D6A0, 0x4CC9F0, 0xC77DFF]
        return VStack(spacing: 10) {
            HStack(spacing: 8) {
                TextField("Type caption or watermark...", text: $newTextDraft)
                    .textFieldStyle(.roundedBorder)
                    .font(.caption)
                Button("Add") {
                    let clean = newTextDraft.trimmingCharacters(in: .whitespacesAndNewlines)
                    guard !clean.isEmpty else { return }
                    pushUndo()
                    let ov = VideoTextOverlayIOS(text: clean)
                    textOverlays.append(ov)
                    selectedTextId = ov.id
                    newTextDraft = ""
                }
                .buttonStyle(.borderedProminent)
                .controlSize(.small)
                .tint(theme.primary)
            }

            if let selId = selectedTextId, let idx = textOverlays.firstIndex(where: { $0.id == selId }) {
                VStack(spacing: 6) {
                    HStack {
                        Picker("Style", selection: $textOverlays[idx].style) {
                            ForEach(VideoTextStyleIOS.allCases) { st in
                                Text(st.rawValue).tag(st)
                            }
                        }
                        .pickerStyle(.segmented)

                        Button(role: .destructive) {
                            pushUndo()
                            textOverlays.remove(at: idx)
                            selectedTextId = textOverlays.last?.id
                        } label: {
                            Image(systemName: "trash")
                        }
                        .buttonStyle(.bordered)
                        .controlSize(.small)
                    }

                    HStack(spacing: 8) {
                        ForEach(swatches, id: \.self) { hex in
                            Circle()
                                .fill(Color(red: Double((hex >> 16) & 0xFF) / 255.0, green: Double((hex >> 8) & 0xFF) / 255.0, blue: Double(hex & 0xFF) / 255.0))
                                .frame(width: 24, height: 24)
                                .overlay(Circle().stroke(textOverlays[idx].colorHex == hex ? theme.primary : Color.white.opacity(0.35), lineWidth: textOverlays[idx].colorHex == hex ? 2.5 : 1))
                                .onTapGesture {
                                    textOverlays[idx].colorHex = hex
                                }
                        }
                        Spacer()
                    }

                    HStack {
                        Text("Size").font(.caption2)
                        Slider(value: $textOverlays[idx].fontSize, in: 18...64).tint(theme.primary)
                        Text("\(Int(textOverlays[idx].fontSize))").font(.caption2.monospacedDigit())
                    }
                    Text("Drag the text right on the preview canvas to reposition.")
                        .font(.caption2).foregroundStyle(.white.opacity(0.6))
                }
            }
        }
    }

    private func turnDrawer(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 10) {
            HStack(spacing: 8) {
                Button {
                    pushUndo()
                    rotationDegrees = (rotationDegrees + 270) % 360
                    scheduleLiveFilterUpdate()
                } label: { Label("90° Left", systemImage: "rotate.left") }
                .buttonStyle(.bordered).controlSize(.small)

                Button {
                    pushUndo()
                    rotationDegrees = (rotationDegrees + 90) % 360
                    scheduleLiveFilterUpdate()
                } label: { Label("90° Right", systemImage: "rotate.right") }
                .buttonStyle(.bordered).controlSize(.small)
            }
            HStack(spacing: 8) {
                Toggle("Flip H", isOn: $flipH).toggleStyle(.button).controlSize(.small).tint(theme.primary)
                    .onChange(of: flipH) { _ in scheduleLiveFilterUpdate() }
                Toggle("Flip V", isOn: $flipV).toggleStyle(.button).controlSize(.small).tint(theme.primary)
                    .onChange(of: flipV) { _ in scheduleLiveFilterUpdate() }
                Spacer()
                Button("Reset") {
                    pushUndo()
                    rotationDegrees = 0
                    flipH = false
                    flipV = false
                    scheduleLiveFilterUpdate()
                }
                .font(.caption2).buttonStyle(.bordered).controlSize(.small)
            }
        }
    }

    private func gifDrawer(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 10) {
            Text("Creates a looping animated GIF from selected Clip #\(selectedSegmentIndex + 1).")
                .font(.caption2).foregroundStyle(.white.opacity(0.7))
            HStack {
                Picker("FPS", selection: $gifFps) {
                    Text("8 fps").tag(8)
                    Text("10 fps").tag(10)
                    Text("15 fps").tag(15)
                }.pickerStyle(.segmented)
                Picker("Width", selection: $gifWidth) {
                    Text("320p").tag(320)
                    Text("480p").tag(480)
                    Text("640p").tag(640)
                }.pickerStyle(.segmented)
            }
            Button {
                Task { await exportSelectionAsGif() }
            } label: {
                Label("Generate & Share GIF", systemImage: "photo.on.rectangle.angled")
                    .frame(maxWidth: .infinity)
            }
            .buttonStyle(.borderedProminent).controlSize(.small).tint(theme.secondary)
            .disabled(isExporting || sourceAsset == nil)
        }
    }

    // MARK: - Export Modal Sheet

    private func exportSheetView(theme: DeckThemeTokens) -> some View {
        NavigationStack {
            Form {
                if canUseRemotePC {
                    Section("Render Engine") {
                        Picker("Engine", selection: $engine) {
                            ForEach(VideoExportEngineIOS.allCases) { e in
                                Text(e.rawValue).tag(e)
                            }
                        }
                        .pickerStyle(.segmented)
                        Text(engine == .remotePC
                             ? "Encodes on \(host?.name ?? "PC") using FFmpeg (exact RGB color parity, fast hardware)."
                             : "Encodes locally on iPhone using AVFoundation + CoreImage (preview = render).")
                            .font(.caption2).foregroundStyle(.secondary)
                    }
                }

                Section("Quality & Format") {
                    Picker("Preset", selection: $preset) {
                        ForEach(VideoExportPresetIOS.allCases) { p in
                            Text(p.rawValue).tag(p)
                        }
                    }
                }

                Section("Destination") {
                    if engine == .remotePC && canUseRemotePC {
                        Picker("Save Mode", selection: $pcSaveMode) {
                            Text("Save as Copy").tag("copy")
                            Text("Edits Subfolder").tag("edits")
                            Text("Overwrite Original").tag("overwrite")
                        }
                        .pickerStyle(.segmented)
                        if pcSaveMode == "overwrite" {
                            Toggle("Move Old File to Recycle Bin", isOn: $recycleOriginal)
                        }
                    } else {
                        Picker("Save To", selection: $saveDest) {
                            ForEach(VideoEditorSaveDestIOS.allCases) { d in
                                Text(d.rawValue).tag(d)
                            }
                        }
                    }
                }

                Section("Summary") {
                    LabeledContent("Clips", value: "\(segments.count)")
                    LabeledContent("Speed", value: "\(String(format: "%.2g", speed))×")
                    LabeledContent("Color / Filter", value: activeFilterName + (colorGrade.isNeutral ? "" : " (Adjusted)"))
                    LabeledContent("Text Overlays", value: "\(textOverlays.count)")
                    LabeledContent("Audio", value: muteAudio ? "Muted" : "\(Int(volume * 100))%")
                }

                if !exportError.isEmpty {
                    Section {
                        Text(exportError).foregroundStyle(.red).font(.caption)
                    }
                }

                Section {
                    if isExporting {
                        VStack(spacing: 8) {
                            ProgressView(value: max(0, min(1, exportProgress)))
                                .tint(theme.primary)
                            HStack {
                                Text(exportStatusText).font(.caption)
                                Spacer()
                                Button("Cancel", role: .destructive) { cancelExport() }
                            }
                        }
                    } else {
                        Button {
                            Task { await runExport() }
                        } label: {
                            HStack {
                                Spacer()
                                Label(
                                    engine == .remotePC && canUseRemotePC ? "Render on \(host?.name ?? "PC")" : "Render & Export Video",
                                    systemImage: "sparkles"
                                )
                                .font(.headline)
                                Spacer()
                            }
                        }
                        .tint(theme.primary)
                    }
                }
            }
            .navigationTitle("Export Video")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Done") { showExportSheet = false }
                }
            }
        }
        .preferredColorScheme(.dark)
        .presentationDetents([.medium, .large])
    }

    // MARK: - Edit History (Undo / Redo)

    private func captureSnapshot() -> VideoEditorSnapshotIOS {
        VideoEditorSnapshotIOS(
            segments: segments,
            selectedSegmentIndex: selectedSegmentIndex,
            cropEnabled: cropEnabled,
            cropRect: cropRect,
            rotationDegrees: rotationDegrees,
            flipH: flipH,
            flipV: flipV,
            speed: speed,
            muteAudio: muteAudio,
            volume: volume,
            colorGrade: colorGrade,
            filterName: activeFilterName,
            textOverlays: textOverlays
        )
    }

    private func restoreSnapshot(_ s: VideoEditorSnapshotIOS) {
        segments = s.segments
        selectedSegmentIndex = max(0, min(s.segments.count - 1, s.selectedSegmentIndex))
        cropEnabled = s.cropEnabled
        cropRect = s.cropRect
        rotationDegrees = s.rotationDegrees
        flipH = s.flipH
        flipV = s.flipV
        speed = s.speed
        muteAudio = s.muteAudio
        volume = s.volume
        colorGrade = s.colorGrade
        activeFilterName = s.filterName
        textOverlays = s.textOverlays
        player?.isMuted = muteAudio
        player?.volume = volume
        scheduleLiveFilterUpdate()
    }

    private func pushUndo() {
        undoStack.append(captureSnapshot())
        if undoStack.count > 25 { undoStack.removeFirst() }
        redoStack.removeAll()
    }

    private func performUndo() {
        guard let prev = undoStack.popLast() else { return }
        redoStack.append(captureSnapshot())
        restoreSnapshot(prev)
    }

    private func performRedo() {
        guard let next = redoStack.popLast() else { return }
        undoStack.append(captureSnapshot())
        restoreSnapshot(next)
    }

    // MARK: - Segment Editing Actions

    private func splitSelectedAtPlayhead() {
        guard segments.indices.contains(selectedSegmentIndex) else { return }
        let seg = segments[selectedSegmentIndex]
        guard currentTime > seg.startSec + 0.2 && currentTime < seg.endSec - 0.2 else {
            exportStatusText = "Move playhead inside Clip #\(selectedSegmentIndex + 1) to split"
            return
        }
        pushUndo()
        let left = VideoEditSegmentIOS(startSec: seg.startSec, endSec: currentTime)
        let right = VideoEditSegmentIOS(startSec: currentTime, endSec: seg.endSec)
        segments.replaceSubrange(selectedSegmentIndex...selectedSegmentIndex, with: [left, right])
        selectedSegmentIndex += 1
        flashStatus("Split into \(segments.count) clips")
    }

    private func setInAtPlayhead() {
        guard segments.indices.contains(selectedSegmentIndex) else { return }
        pushUndo()
        let end = segments[selectedSegmentIndex].endSec
        segments[selectedSegmentIndex].startSec = max(0, min(end - 0.15, currentTime))
    }

    private func setOutAtPlayhead() {
        guard segments.indices.contains(selectedSegmentIndex) else { return }
        pushUndo()
        let start = segments[selectedSegmentIndex].startSec
        segments[selectedSegmentIndex].endSec = max(start + 0.15, min(duration, currentTime))
    }

    private func duplicateSelectedSegment() {
        guard segments.indices.contains(selectedSegmentIndex) else { return }
        pushUndo()
        let copy = VideoEditSegmentIOS(startSec: segments[selectedSegmentIndex].startSec, endSec: segments[selectedSegmentIndex].endSec)
        segments.insert(copy, at: selectedSegmentIndex + 1)
        selectedSegmentIndex += 1
        flashStatus("Duplicated clip")
    }

    private func deleteSelectedSegment() {
        guard segments.count > 1, segments.indices.contains(selectedSegmentIndex) else { return }
        pushUndo()
        segments.remove(at: selectedSegmentIndex)
        selectedSegmentIndex = max(0, min(segments.count - 1, selectedSegmentIndex))
        flashStatus("Deleted clip (\(segments.count) left)")
    }

    private func moveSelectedSegment(_ delta: Int) {
        let next = selectedSegmentIndex + delta
        guard segments.indices.contains(selectedSegmentIndex), segments.indices.contains(next) else { return }
        pushUndo()
        segments.swapAt(selectedSegmentIndex, next)
        selectedSegmentIndex = next
    }

    private func flashStatus(_ text: String) {
        exportStatusText = text
        Task {
            try? await Task.sleep(nanoseconds: 1_800_000_000)
            if exportStatusText == text {
                exportStatusText = ""
            }
        }
    }

    // MARK: - Loading Source & Generating Real Filmstrip Thumbnails

    private func loadVideoSource() async {
        isLoadingSource = true
        loadError = ""
        defer { isLoadingSource = false }

        var resolvedAsset: AVAsset? = nil
        if host?.isLocalDevice == true || host == nil {
            if file.path.hasPrefix("ph://") {
                if let pItem = await store.loadLocalVideoPlayerItem(for: file) {
                    resolvedAsset = pItem.asset
                }
            } else {
                let url = URL(fileURLWithPath: file.path)
                if FileManager.default.fileExists(atPath: url.path) {
                    resolvedAsset = AVURLAsset(url: url)
                }
            }
        } else if let url = store.streamURL(for: file) {
            let token = host?.token ?? ""
            var opts: [String: Any] = [:]
            if !token.isEmpty {
                opts["AVURLAssetHTTPHeaderFieldsKey"] = ["X-DeckVault-Token": token]
            }
            resolvedAsset = AVURLAsset(url: url, options: opts)
        }

        guard let asset = resolvedAsset else {
            loadError = "Unable to open video source."
            return
        }

        sourceAsset = asset
        let d = (try? await asset.load(.duration)) ?? CMTime.zero
        let sec = d.seconds.isFinite && d.seconds > 0.1 ? d.seconds : max(0.5, Double(file.meta?.durationMs ?? 0) / 1000.0)
        duration = max(0.5, sec)
        segments = [VideoEditSegmentIOS(startSec: 0, endSec: duration)]
        selectedSegmentIndex = 0

        let pItem = AVPlayerItem(asset: asset)
        playerItem = pItem
        applyLiveVideoComposition(to: pItem, asset: asset)

        let p = AVPlayer(playerItem: pItem)
        p.isMuted = muteAudio
        p.volume = volume
        player = p

        if initialStartSec > 0.1 && initialStartSec < duration - 0.3 {
            seekTo(initialStartSec)
        }
        installTimeObserver(on: p)

        // Generate real thumbnail strip frames asynchronously
        Task.detached(priority: .userInitiated) {
            let gen = AVAssetImageGenerator(asset: asset)
            gen.appliesPreferredTrackTransform = true
            gen.maximumSize = CGSize(width: 140, height: 140)
            let count = 12
            var frames: [UIImage] = []
            for i in 0..<count {
                let t = (Double(i) / Double(max(1, count - 1))) * max(0.1, sec - 0.1)
                if let cg = try? gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) {
                    frames.append(UIImage(cgImage: cg))
                }
            }
            await MainActor.run {
                self.filmstripFrames = frames
            }
        }
    }

    private func scheduleLiveFilterUpdate() {
        liveFilterRefreshTask?.cancel()
        liveFilterRefreshTask = Task {
            try? await Task.sleep(nanoseconds: 60_000_000)
            guard !Task.isCancelled, let asset = sourceAsset, let pItem = playerItem else { return }
            applyLiveVideoComposition(to: pItem, asset: asset)
        }
    }

    private func applyLiveVideoComposition(to pItem: AVPlayerItem, asset: AVAsset) {
        let grade = colorGrade
        let rot = rotationDegrees
        let fH = flipH
        let fV = flipV
        let needsComp = !grade.isNeutral || rot != 0 || fH || fV
        guard needsComp else {
            pItem.videoComposition = nil
            return
        }
        Task {
            guard let track = try? await asset.loadTracks(withMediaType: .video).first else { return }
            let (normTransform, orientedSize) = DeckVaultVideoEditorHelpers.normalizedOrientationTransform(for: track)
            let swapped = (rot == 90 || rot == 270)
            let rotSize = CGSize(width: swapped ? orientedSize.height : orientedSize.width, height: swapped ? orientedSize.width : orientedSize.height)
            let renderSize = CGSize(width: CGFloat(DeckVaultVideoEditorHelpers.evenInt(rotSize.width)), height: CGFloat(DeckVaultVideoEditorHelpers.evenInt(rotSize.height)))
            let dur = duration

            let comp = AVMutableVideoComposition(asset: asset) { req in
                let out = VideoColorFilterIOS.apply(
                    to: req.sourceImage,
                    grade: grade,
                    normTransform: normTransform,
                    rotationDegrees: rot,
                    flipH: fH,
                    flipV: fV,
                    cropEnabled: false,
                    cropRect: NormalizedCropRectIOS(),
                    rotSize: rotSize,
                    renderSize: renderSize,
                    compositionSec: req.compositionTime.seconds,
                    totalDurationSec: dur,
                    renderedOverlays: []
                )
                req.finish(with: out, context: nil)
            }
            comp.renderSize = renderSize
            comp.frameDuration = CMTime(value: 1, timescale: 30)
            await MainActor.run {
                pItem.videoComposition = comp
            }
        }
    }

    private func installTimeObserver(on p: AVPlayer) {
        if let obs = timeObserver { p.removeTimeObserver(obs) }
        timeObserver = p.addPeriodicTimeObserver(forInterval: CMTime(seconds: 0.06, preferredTimescale: 600), queue: .main) { t in
            let sec = t.seconds
            if sec.isFinite && sec >= 0 { currentTime = sec }
            isPlaying = (p.timeControlStatus == .playing || p.rate > 0.001)
            let seg = activeSegment
            if previewLoopSelection && isPlaying && seg.durationSec > 0.15 && sec >= seg.endSec {
                p.seek(to: CMTime(seconds: seg.startSec, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
            }
        }
    }

    private func togglePlayPause() {
        guard let p = player else { return }
        if isPlaying {
            p.pause()
            isPlaying = false
        } else {
            let seg = activeSegment
            if currentTime < seg.startSec || currentTime >= seg.endSec - 0.1 {
                seekTo(seg.startSec)
            }
            p.play()
            p.rate = Float(speed)
            isPlaying = true
        }
    }

    private func seekTo(_ sec: Double) {
        guard let p = player else { return }
        let clamped = max(0, min(duration, sec))
        currentTime = clamped
        p.seek(to: CMTime(seconds: clamped, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
    }

    private func stepFrames(_ delta: Int) {
        player?.pause()
        isPlaying = false
        let fps = max(15.0, min(120.0, file.meta?.fps ?? 30.0))
        seekTo(currentTime + Double(delta) / fps)
    }

    private func cleanup() {
        if let obs = timeObserver, let p = player { p.removeTimeObserver(obs) }
        timeObserver = nil
        player?.pause()
        player?.replaceCurrentItem(with: nil)
        if let tmp = localTempSourceURL {
            try? FileManager.default.removeItem(at: tmp)
            localTempSourceURL = nil
        }
    }

    private func cancelExport() {
        exportProgressTask?.cancel()
        activeExportSession?.cancelExport()
        activeExportSession = nil
        isExporting = false
        exportStatusText = ""
    }

    // MARK: - Resolve Local Source Asset

    private func resolveLocalExportAsset() async throws -> AVAsset {
        if host?.isLocalDevice == true || host == nil {
            if file.path.hasPrefix("ph://"), let peer = store.peerServer {
                let res = try await peer.localExportAssetToTemp(localIdentifier: String(file.path.dropFirst(5)))
                return AVURLAsset(url: res.url)
            }
            return AVURLAsset(url: URL(fileURLWithPath: file.path))
        }
        exportStatusText = "Downloading source from \(host?.name ?? "device")..."
        if let existing = localTempSourceURL, FileManager.default.fileExists(atPath: existing.path) {
            return AVURLAsset(url: existing)
        }
        guard let downloaded = await store.downloadToTemp(file: file, host: host, showStatus: false) else {
            throw NSError(domain: "DeckVault", code: 2, userInfo: [NSLocalizedDescriptionKey: "Failed to download video from \(host?.name ?? "device")."])
        }
        localTempSourceURL = downloaded
        return AVURLAsset(url: downloaded)
    }

    // MARK: - Main Export Pipeline (100% Preview == Render Parity)

    private func runExport() async {
        exportError = ""
        isExporting = true
        exportProgress = 0.02
        defer {
            exportProgressTask?.cancel()
            isExporting = false
        }

        do {
            if engine == .remotePC, canUseRemotePC, let pcHost = host {
                exportStatusText = "Rendering on \(pcHost.name) (FFmpeg)..."
                exportProgress = 0.35
                let segPayload = segments.map { ["startMs": Int($0.startSec * 1000), "endMs": Int($0.endSec * 1000)] }
                let firstSeg = segments.first ?? VideoEditSegmentIOS(startSec: 0, endSec: duration)
                var body: [String: Any] = [
                    "path": file.path,
                    "startMs": Int(firstSeg.startSec * 1000),
                    "endMs": Int(firstSeg.endSec * 1000),
                    "rotate": rotationDegrees,
                    "flipH": flipH,
                    "flipV": flipV,
                    "speed": speed,
                    "muteAudio": muteAudio,
                    "mode": preset.pcMode,
                    "crf": 22,
                    "saveMode": pcSaveMode == "edits" ? "copy" : pcSaveMode,
                    "saveToEditsFolder": pcSaveMode == "edits",
                    "recycleOriginal": recycleOriginal,
                    "brightness": colorGrade.brightness,
                    "contrast": colorGrade.contrast,
                    "saturation": colorGrade.saturation,
                    "sharpen": colorGrade.sharpen,
                    "fadeSec": colorGrade.fadeSec,
                    "normalizeAudio": normalizeAudioPC,
                    "segments": segPayload
                ]
                if cropEnabled && !cropRect.isFullFrame {
                    body["crop"] = ["x": cropRect.x, "y": cropRect.y, "w": cropRect.w, "h": cropRect.h]
                }
                let ok = try await store.submitRemoteVideoEdit(host: pcHost, payload: body)
                exportProgress = 1.0
                showExportSheet = false
                store.showToast(ok ? "Rendered on \(pcHost.name)!" : "Edit submitted on \(pcHost.name)")
                await store.loadFolder(path: store.currentPath)
                dismiss()
                return
            }

            let asset = try await resolveLocalExportAsset()
            let activeSegs = segments.isEmpty ? [VideoEditSegmentIOS(startSec: 0, endSec: duration)] : segments

            let needsComp =
                !colorGrade.isNeutral
                || (cropEnabled && !cropRect.isFullFrame)
                || rotationDegrees != 0
                || flipH
                || flipV
                || !textOverlays.isEmpty

            let chosenPreset = (preset == .passthrough && (needsComp || abs(speed - 1.0) > 0.01 || muteAudio || abs(volume - 1.0) > 0.02))
                ? AVAssetExportPresetHighestQuality
                : preset.avPreset

            exportStatusText = "Building timeline..."
            let composition = AVMutableComposition()
            guard let srcVideo = try await asset.loadTracks(withMediaType: .video).first,
                  let dstVideo = composition.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) else {
                throw NSError(domain: "DeckVault", code: 3, userInfo: [NSLocalizedDescriptionKey: "Source video has no video track."])
            }
            let srcAudioTracks = (try? await asset.loadTracks(withMediaType: .audio)) ?? []
            let dstAudio = (!muteAudio && !srcAudioTracks.isEmpty)
                ? composition.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid)
                : nil

            let (normTransform, orientedSize) = DeckVaultVideoEditorHelpers.normalizedOrientationTransform(for: srcVideo)
            if !needsComp {
                dstVideo.preferredTransform = try await srcVideo.load(.preferredTransform)
            }

            var insertAt = CMTime.zero
            let assetDur = (try? await asset.load(.duration)) ?? CMTime(seconds: duration, preferredTimescale: 600)
            for seg in activeSegs {
                let s = CMTime(seconds: max(0, seg.startSec), preferredTimescale: 600)
                let e = CMTime(seconds: min(assetDur.seconds, max(seg.startSec + 0.05, seg.endSec)), preferredTimescale: 600)
                let range = CMTimeRange(start: s, end: e)
                guard range.duration.seconds > 0.04 else { continue }
                try dstVideo.insertTimeRange(range, of: srcVideo, at: insertAt)
                if let da = dstAudio, let sa = srcAudioTracks.first {
                    try? da.insertTimeRange(range, of: sa, at: insertAt)
                }
                if abs(speed - 1.0) > 0.01 {
                    let scaled = CMTime(seconds: range.duration.seconds / speed, preferredTimescale: 600)
                    let insertedRange = CMTimeRange(start: insertAt, duration: range.duration)
                    dstVideo.scaleTimeRange(insertedRange, toDuration: scaled)
                    dstAudio?.scaleTimeRange(insertedRange, toDuration: scaled)
                    insertAt = CMTimeAdd(insertAt, scaled)
                } else {
                    insertAt = CMTimeAdd(insertAt, range.duration)
                }
            }

            let totalOutSec = max(0.1, insertAt.seconds)
            let outURL = FileManager.default.temporaryDirectory
                .appendingPathComponent("dv_edit_\(UUID().uuidString).mp4")
            try? FileManager.default.removeItem(at: outURL)

            guard let session = AVAssetExportSession(asset: composition, presetName: chosenPreset) else {
                throw NSError(domain: "DeckVault", code: 4, userInfo: [NSLocalizedDescriptionKey: "Export preset unavailable."])
            }
            session.outputURL = outURL
            session.outputFileType = .mp4
            session.shouldOptimizeForNetworkUse = true

            if let da = dstAudio, abs(volume - 1.0) > 0.02 {
                let mix = AVMutableAudioMix()
                let params = AVMutableAudioMixInputParameters(track: da)
                params.setVolume(volume, at: .zero)
                mix.inputParameters = [params]
                session.audioMix = mix
            }

            if needsComp {
                let rot = rotationDegrees
                let fH = flipH
                let fV = flipV
                let cEnabled = cropEnabled && !cropRect.isFullFrame
                let cRect = cropRect
                let grade = colorGrade
                let swapped = (rot == 90 || rot == 270)
                let rotSize = CGSize(width: swapped ? orientedSize.height : orientedSize.width, height: swapped ? orientedSize.width : orientedSize.height)
                let cropW = cEnabled ? CGFloat(cRect.w) * rotSize.width : rotSize.width
                let cropH = cEnabled ? CGFloat(cRect.h) * rotSize.height : rotSize.height
                let renderSize = CGSize(width: CGFloat(DeckVaultVideoEditorHelpers.evenInt(cropW)), height: CGFloat(DeckVaultVideoEditorHelpers.evenInt(cropH)))

                let overlays: [(image: CIImage, normX: Double, normY: Double)] = textOverlays.compactMap { ov in
                    guard let ci = VideoColorFilterIOS.rasterizeTextOverlay(ov, canvasSize: renderSize) else { return nil }
                    return (ci, ov.normX, ov.normY)
                }

                let videoComp = AVMutableVideoComposition(asset: composition) { req in
                    let out = VideoColorFilterIOS.apply(
                        to: req.sourceImage,
                        grade: grade,
                        normTransform: normTransform,
                        rotationDegrees: rot,
                        flipH: fH,
                        flipV: fV,
                        cropEnabled: cEnabled,
                        cropRect: cRect,
                        rotSize: rotSize,
                        renderSize: renderSize,
                        compositionSec: req.compositionTime.seconds,
                        totalDurationSec: totalOutSec,
                        renderedOverlays: overlays
                    )
                    req.finish(with: out, context: nil)
                }
                videoComp.renderSize = renderSize
                videoComp.frameDuration = CMTime(value: 1, timescale: 30)
                session.videoComposition = videoComp
            }

            activeExportSession = session
            exportStatusText = "Rendering on iPhone..."
            exportProgressTask = Task {
                while !Task.isCancelled {
                    try? await Task.sleep(nanoseconds: 150_000_000)
                    await MainActor.run { exportProgress = Double(session.progress) }
                    if session.status != .exporting && session.status != .waiting { break }
                }
            }

            await withCheckedContinuation { cont in
                session.exportAsynchronously { cont.resume() }
            }
            guard session.status == .completed else {
                throw session.error ?? NSError(domain: "DeckVault", code: 5, userInfo: [NSLocalizedDescriptionKey: "Export cancelled or failed."])
            }
            exportProgress = 1.0
            try await handleCompletedOutput(outURL, suggestedExt: "mp4")
        } catch {
            exportError = error.localizedDescription
        }
    }

    private func extractAudioM4A() async {
        exportError = ""
        isExporting = true
        exportStatusText = "Extracting audio (.m4a)..."
        defer { isExporting = false }

        do {
            let asset = try await resolveLocalExportAsset()
            let seg = activeSegment
            let range = CMTimeRange(
                start: CMTime(seconds: seg.startSec, preferredTimescale: 600),
                end: CMTime(seconds: max(seg.startSec + 0.1, seg.endSec), preferredTimescale: 600)
            )
            let outURL = FileManager.default.temporaryDirectory
                .appendingPathComponent("dv_audio_\(UUID().uuidString).m4a")
            try? FileManager.default.removeItem(at: outURL)

            guard let session = AVAssetExportSession(asset: asset, presetName: AVAssetExportPresetAppleM4A) else {
                throw NSError(domain: "DeckVault", code: 6, userInfo: [NSLocalizedDescriptionKey: "Audio extraction unsupported."])
            }
            session.outputURL = outURL
            session.outputFileType = .m4a
            session.timeRange = range
            await withCheckedContinuation { cont in
                session.exportAsynchronously { cont.resume() }
            }
            guard session.status == .completed else {
                throw session.error ?? NSError(domain: "DeckVault", code: 7, userInfo: [NSLocalizedDescriptionKey: "Audio extraction failed."])
            }
            let stem = (file.name as NSString).deletingPathExtension
            let editsDir = DeckVaultPeerServer.documentsURL().appendingPathComponent("Edits", isDirectory: true)
            try? FileManager.default.createDirectory(at: editsDir, withIntermediateDirectories: true)
            let dest = editsDir.appendingPathComponent("\(stem)_audio.m4a")
            try? FileManager.default.removeItem(at: dest)
            try FileManager.default.moveItem(at: outURL, to: dest)
            flashStatus("Saved audio to Files → Edits")
            shareItem = ShareURLItem(url: dest)
        } catch {
            exportError = error.localizedDescription
            flashStatus("Audio extract failed")
        }
    }

    private func exportSelectionAsGif() async {
        exportError = ""
        isExporting = true
        exportStatusText = "Generating animated GIF..."
        defer { isExporting = false }

        do {
            let asset = try await resolveLocalExportAsset()
            let seg = activeSegment
            let segDur = max(0.3, min(15.0, seg.durationSec))
            let totalFrames = max(4, min(120, Int((segDur * Double(gifFps)).rounded())))
            let delay = segDur / Double(totalFrames)

            let gen = AVAssetImageGenerator(asset: asset)
            gen.appliesPreferredTrackTransform = true
            gen.maximumSize = CGSize(width: gifWidth, height: gifWidth)
            gen.requestedTimeToleranceBefore = CMTime(seconds: 0.05, preferredTimescale: 600)
            gen.requestedTimeToleranceAfter = CMTime(seconds: 0.05, preferredTimescale: 600)

            let outURL = FileManager.default.temporaryDirectory
                .appendingPathComponent("\((file.name as NSString).deletingPathExtension)_clip.gif")
            try? FileManager.default.removeItem(at: outURL)

            guard let dest = CGImageDestinationCreateWithURL(outURL as CFURL, UTType.gif.identifier as CFString, totalFrames, nil) else {
                throw NSError(domain: "DeckVault", code: 8, userInfo: [NSLocalizedDescriptionKey: "GIF init failed."])
            }
            CGImageDestinationSetProperties(dest, [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]] as CFDictionary)
            let frameProps = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: delay]] as CFDictionary

            for idx in 0..<totalFrames {
                try Task.checkCancellation()
                let t = seg.startSec + (Double(idx) * delay)
                if let cg = try? gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) {
                    CGImageDestinationAddImage(dest, cg, frameProps)
                }
            }
            guard CGImageDestinationFinalize(dest) else {
                throw NSError(domain: "DeckVault", code: 9, userInfo: [NSLocalizedDescriptionKey: "GIF finalize failed."])
            }
            flashStatus("GIF ready (\(totalFrames) frames)")
            shareItem = ShareURLItem(url: outURL)
        } catch {
            exportError = error.localizedDescription
            flashStatus("GIF failed")
        }
    }

    private func saveSnapshotFrame() async {
        guard let asset = sourceAsset else { return }
        let gen = AVAssetImageGenerator(asset: asset)
        gen.appliesPreferredTrackTransform = true
        gen.requestedTimeToleranceBefore = .zero
        gen.requestedTimeToleranceAfter = .zero
        do {
            let cg = try gen.copyCGImage(at: CMTime(seconds: currentTime, preferredTimescale: 600), actualTime: nil)
            let ui = UIImage(cgImage: cg)
            try await PHPhotoLibrary.shared().performChanges {
                PHAssetChangeRequest.creationRequestForAsset(from: ui)
            }
            flashStatus("Saved frame to iPhone Photos!")
        } catch {
            flashStatus("Snapshot failed")
        }
    }

    private func handleCompletedOutput(_ tempURL: URL, suggestedExt: String) async throws {
        let stem = (file.name as NSString).deletingPathExtension
        let outName = "\(stem)_edit.\(suggestedExt)"
        showExportSheet = false
        switch saveDest {
        case .photos:
            let outcome = try await MediaSaverIOS.saveVideoToPhotos(
                localURL: tempURL,
                filename: outName,
                sourceHost: host,
                remotePath: file.path
            )
            store.peerServer?.refreshPhotosStats()
            try? FileManager.default.removeItem(at: tempURL)
            switch outcome {
            case .savedToPhotos:
                store.showToast("Saved edited video to iPhone Photos!")
            case .savedToFiles(_, let reason):
                store.showToast(reason)
            }
            dismiss()
        case .filesEdits:
            let editsDir = DeckVaultPeerServer.documentsURL().appendingPathComponent("Edits", isDirectory: true)
            try? FileManager.default.createDirectory(at: editsDir, withIntermediateDirectories: true)
            let dest = editsDir.appendingPathComponent(outName)
            try? FileManager.default.removeItem(at: dest)
            try FileManager.default.moveItem(at: tempURL, to: dest)
            store.showToast("Saved to Files → DeckVault → Edits")
            if host?.isLocalDevice == true {
                await store.loadFolder(path: store.currentPath)
            }
            dismiss()
        case .share:
            shareItem = ShareURLItem(url: tempURL)
        }
    }
}
