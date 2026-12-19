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
    let id = UUID()
    var startSec: Double
    var endSec: Double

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

enum VideoEditorTabIOS: String, CaseIterable, Identifiable {
    case cut = "Cut & Audio"
    case crop = "Crop & Turn"
    case color = "Color & FX"
    case export = "Export"
    var id: String { rawValue }
}

enum VideoExportEngineIOS: String, CaseIterable, Identifiable {
    case localIOS = "This iPhone (AVFoundation)"
    case remotePC = "Paired PC (FFmpeg)"
    var id: String { rawValue }
}

// MARK: - Interactive Draggable Visual Crop Overlay

struct VisualCropOverlayIOS: View {
    @Binding var crop: NormalizedCropRectIOS
    let accent: Color
    let aspectConstraint: Double // 0 = free, >0 = width/height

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
                // Dimmed mask outside crop box
                Path { path in
                    path.addRect(CGRect(x: 0, y: 0, width: W, height: H))
                    path.addRect(CGRect(x: boxX, y: boxY, width: boxW, height: boxH))
                }
                .fill(Color.black.opacity(0.55), style: FillStyle(eoFill: true))
                .allowsHitTesting(false)

                // Crop rectangle + rule-of-thirds grid + move handle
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

                    // Rule of thirds lines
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

                // 4 Corner resize handles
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

// MARK: - Main Video Editor Studio View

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

    @State private var activeTab: VideoEditorTabIOS = .cut
    @State private var player: AVPlayer?
    @State private var playerItem: AVPlayerItem?
    @State private var sourceAsset: AVAsset?
    @State private var localTempSourceURL: URL? = nil
    @State private var timeObserver: Any?
    @State private var pipController: AVPictureInPictureController?

    @State private var isLoadingSource = true
    @State private var loadError = ""
    @State private var isPlaying = false
    @State private var currentTime: Double = 0
    @State private var duration: Double = 0

    // Trim & Multi-segment
    @State private var trimStart: Double = 0
    @State private var trimEnd: Double = 0
    @State private var segments: [VideoEditSegmentIOS] = []
    @State private var previewLoopSelection = true

    // Crop & Transform
    @State private var cropEnabled = false
    @State private var previewCropped = false
    @State private var cropRect = NormalizedCropRectIOS()
    @State private var aspectConstraint: Double = 0
    @State private var rotationDegrees: Int = 0
    @State private var flipH = false
    @State private var flipV = false

    // Speed, Audio & Color
    @State private var speed: Double = 1.0
    @State private var muteAudio = false
    @State private var normalizeAudioPC = false
    @State private var colorGrade = LiveColorGradeIOS()

    // Export
    @State private var engine: VideoExportEngineIOS = .localIOS
    @State private var preset: VideoExportPresetIOS = .highQuality
    @State private var saveDest: VideoEditorSaveDestIOS = .photos
    @State private var pcSaveMode: String = "copy" // overwrite | copy | edits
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

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            VStack(spacing: 0) {
                // Interactive preview stage
                editorPreviewStage(theme: theme)
                    .frame(maxWidth: .infinity)
                    .frame(height: 280)
                    .background(Color.black)

                // Compact transport bar
                previewTransportBar(theme: theme)

                // Tab switcher
                Picker("Studio Section", selection: $activeTab) {
                    ForEach(VideoEditorTabIOS.allCases) { tab in
                        Text(tab.rawValue).tag(tab)
                    }
                }
                .pickerStyle(.segmented)
                .padding(.horizontal, 12)
                .padding(.vertical, 8)
                .background(theme.panelSurface)

                // Tab body
                ScrollView {
                    VStack(spacing: 14) {
                        if isLoadingSource {
                            HStack(spacing: 10) {
                                ProgressView().tint(theme.primary)
                                Text("Loading video into Editor Studio...")
                                    .font(.caption)
                                    .foregroundStyle(theme.textSecondary)
                            }
                            .padding(.vertical, 24)
                        } else if !loadError.isEmpty {
                            Text(loadError)
                                .font(.caption)
                                .foregroundStyle(theme.warningMuted)
                                .padding()
                        } else {
                            switch activeTab {
                            case .cut:
                                cutAndAudioPanel(theme: theme)
                            case .crop:
                                cropAndTransformPanel(theme: theme)
                            case .color:
                                colorAndFxPanel(theme: theme)
                            case .export:
                                exportPanel(theme: theme)
                            }
                        }
                    }
                    .padding(14)
                }
                .background(theme.background)
            }
            .navigationTitle("Video Studio")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Close") {
                        cancelExport()
                        cleanup()
                        dismiss()
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        Task { await saveSnapshotFrame() }
                    } label: {
                        Image(systemName: "camera.fill")
                    }
                }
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
                cancelExport()
                cleanup()
            }
        }
        .preferredColorScheme(.dark)
    }

    // MARK: - Preview Stage

    private func editorPreviewStage(theme: DeckThemeTokens) -> some View {
        GeometryReader { geo in
            ZStack {
                Color.black

                if let player = player {
                    let clipMask = previewCropped && cropEnabled
                    DeckVaultPlayerSurfaceIOS(
                        player: player,
                        fitMode: .fit,
                        rotationDegrees: rotationDegrees,
                        flipH: flipH,
                        flipV: flipV,
                        pipController: $pipController
                    )
                    .brightness(colorGrade.brightness)
                    .contrast(colorGrade.contrast)
                    .saturation(colorGrade.saturation)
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
                } else {
                    ProgressView().tint(theme.primary)
                }

                if cropEnabled && !previewCropped {
                    VisualCropOverlayIOS(
                        crop: $cropRect,
                        accent: theme.primary,
                        aspectConstraint: aspectConstraint
                    )
                }

                VStack {
                    HStack {
                        Text(file.name)
                            .font(.caption2.weight(.semibold))
                            .foregroundStyle(.white)
                            .lineLimit(1)
                            .padding(.horizontal, 8)
                            .padding(.vertical, 4)
                            .background(Color.black.opacity(0.65), in: Capsule())
                        Spacer()
                        if !cropRect.isFullFrame && cropEnabled {
                            Text("Crop \(Int(cropRect.w * 100))%×\(Int(cropRect.h * 100))%")
                                .font(.caption2.weight(.bold))
                                .foregroundStyle(theme.onPrimaryContainer)
                                .padding(.horizontal, 8)
                                .padding(.vertical, 4)
                                .background(theme.primary.opacity(0.92), in: Capsule())
                        }
                    }
                    .padding(8)
                    Spacer()
                }
                .allowsHitTesting(false)
            }
        }
    }

    private func previewTransportBar(theme: DeckThemeTokens) -> some View {
        HStack(spacing: 10) {
            Button {
                togglePlayPause()
            } label: {
                Image(systemName: isPlaying ? "pause.fill" : "play.fill")
                    .font(.body)
                    .foregroundStyle(theme.onPrimaryContainer)
                    .frame(width: 32, height: 32)
                    .background(theme.primary, in: Circle())
            }

            Button("-1f") { stepFrames(-1) }
                .font(.caption2.weight(.bold))
                .buttonStyle(.bordered)
                .controlSize(.mini)

            Button("+1f") { stepFrames(1) }
                .font(.caption2.weight(.bold))
                .buttonStyle(.bordered)
                .controlSize(.mini)

            Spacer()

            Text("\(DeckVaultVideoEditorHelpers.formatTimePrecise(currentTime)) / \(DeckVaultVideoEditorHelpers.formatTimePrecise(duration))")
                .font(.caption.monospacedDigit().weight(.semibold))
                .foregroundStyle(theme.textPrimary)

            Spacer()

            Button {
                muteAudio.toggle()
                player?.isMuted = muteAudio
            } label: {
                Image(systemName: muteAudio ? "speaker.slash.fill" : "speaker.wave.2.fill")
                    .foregroundStyle(muteAudio ? theme.warningMuted : theme.textSecondary)
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(theme.panelSurface)
        .overlay(Rectangle().frame(height: 1).foregroundStyle(theme.hairlineBorder), alignment: .bottom)
    }

    // MARK: - Tab 1: Cut, Trim, Segments, Speed, Audio & GIF

    private func cutAndAudioPanel(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 12) {
            // Trim box
            studioCard(title: "Trim Range", theme: theme) {
                HStack {
                    Text("IN: \(DeckVaultVideoEditorHelpers.formatTimePrecise(trimStart))")
                        .font(.caption.monospacedDigit().weight(.bold))
                        .foregroundStyle(theme.primary)
                    Spacer()
                    Text("Selected: \(DeckVaultVideoEditorHelpers.formatTimePrecise(max(0, trimEnd - trimStart)))")
                        .font(.caption.monospacedDigit())
                        .foregroundStyle(theme.textSecondary)
                    Spacer()
                    Text("OUT: \(DeckVaultVideoEditorHelpers.formatTimePrecise(trimEnd))")
                        .font(.caption.monospacedDigit().weight(.bold))
                        .foregroundStyle(theme.secondary)
                }

                VStack(spacing: 6) {
                    HStack {
                        Text("Start").font(.caption2).frame(width: 36, alignment: .leading)
                        Slider(
                            value: Binding(
                                get: { trimStart },
                                set: { v in
                                    trimStart = max(0, min(max(0, trimEnd - 0.1), v))
                                    seekTo(trimStart)
                                }
                            ),
                            in: 0...max(0.5, duration)
                        )
                        .tint(theme.primary)
                    }
                    HStack {
                        Text("End").font(.caption2).frame(width: 36, alignment: .leading)
                        Slider(
                            value: Binding(
                                get: { trimEnd },
                                set: { v in
                                    trimEnd = max(min(duration, trimStart + 0.1), min(duration, v))
                                    seekTo(trimEnd)
                                }
                            ),
                            in: 0...max(0.5, duration)
                        )
                        .tint(theme.secondary)
                    }
                }

                HStack(spacing: 8) {
                    Button("Set In = Now") {
                        trimStart = min(currentTime, max(0, trimEnd - 0.1))
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)

                    Button("Set Out = Now") {
                        trimEnd = max(currentTime, min(duration, trimStart + 0.1))
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)

                    Spacer()

                    Toggle("Loop", isOn: $previewLoopSelection)
                        .toggleStyle(.button)
                        .controlSize(.small)
                        .tint(theme.primary)
                }

                HStack(spacing: 8) {
                    Button("Jump In") { seekTo(trimStart) }
                        .font(.caption2)
                        .buttonStyle(.bordered)
                        .controlSize(.mini)
                    Button("Jump Out") { seekTo(trimEnd) }
                        .font(.caption2)
                        .buttonStyle(.bordered)
                        .controlSize(.mini)
                    Button("Reset Trim") {
                        trimStart = 0
                        trimEnd = duration
                    }
                    .font(.caption2)
                    .buttonStyle(.bordered)
                    .controlSize(.mini)
                }
            }

            // Multi-segment cuts
            studioCard(title: "Keep Multiple Segments (\(segments.count))", theme: theme) {
                Text("Optional: add multiple IN→OUT ranges to cut out middle sections and stitch the rest together.")
                    .font(.caption2)
                    .foregroundStyle(theme.textSecondary)

                Button {
                    if trimEnd > trimStart + 0.1 {
                        segments.append(VideoEditSegmentIOS(startSec: trimStart, endSec: trimEnd))
                    }
                } label: {
                    Label("Add Current IN–OUT as Segment", systemImage: "plus.circle.fill")
                }
                .buttonStyle(.borderedProminent)
                .controlSize(.small)
                .tint(theme.primary)

                if !segments.isEmpty {
                    ForEach(Array(segments.enumerated()), id: \.element.id) { idx, seg in
                        HStack {
                            Text("#\(idx + 1)")
                                .font(.caption2.weight(.bold))
                                .foregroundStyle(theme.primary)
                            Text("\(DeckVaultVideoEditorHelpers.formatTimePrecise(seg.startSec)) → \(DeckVaultVideoEditorHelpers.formatTimePrecise(seg.endSec)) (\(DeckVaultVideoEditorHelpers.formatTimePrecise(seg.durationSec)))")
                                .font(.caption2.monospacedDigit())
                            Spacer()
                            Button {
                                trimStart = seg.startSec
                                trimEnd = seg.endSec
                                seekTo(seg.startSec)
                            } label: {
                                Image(systemName: "play.circle")
                            }
                            Button(role: .destructive) {
                                segments.remove(at: idx)
                            } label: {
                                Image(systemName: "trash")
                            }
                        }
                        .padding(.vertical, 2)
                    }
                }
            }

            // Playback speed & Audio
            studioCard(title: "Speed & Audio", theme: theme) {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        ForEach([0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0], id: \.self) { spd in
                            Button("\(String(format: "%.2g", spd))x") {
                                speed = spd
                                if isPlaying { player?.rate = Float(spd) }
                            }
                            .font(.caption.weight(.semibold))
                            .buttonStyle(.bordered)
                            .controlSize(.small)
                            .tint(abs(speed - spd) < 0.01 ? theme.primary : theme.textSecondary)
                        }
                    }
                }

                Toggle("Mute / Strip Audio Track", isOn: $muteAudio)
                    .font(.caption)
                    .onChange(of: muteAudio) { val in
                        player?.isMuted = val
                    }

                if canUseRemotePC && engine == .remotePC {
                    Toggle("Normalize Audio Volume (PC FFmpeg)", isOn: $normalizeAudioPC)
                        .font(.caption)
                }

                HStack(spacing: 8) {
                    Button {
                        Task { await extractAudioM4A() }
                    } label: {
                        Label("Extract Audio (.m4a)", systemImage: "waveform")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                    .disabled(isExporting || sourceAsset == nil)
                }
            }

            // GIF export
            studioCard(title: "Export Selection as Animated GIF", theme: theme) {
                HStack {
                    Picker("FPS", selection: $gifFps) {
                        Text("8 fps").tag(8)
                        Text("10 fps").tag(10)
                        Text("15 fps").tag(15)
                    }
                    .pickerStyle(.segmented)

                    Picker("Width", selection: $gifWidth) {
                        Text("320p").tag(320)
                        Text("480p").tag(480)
                        Text("640p").tag(640)
                    }
                    .pickerStyle(.segmented)
                }

                Button {
                    Task { await exportSelectionAsGif() }
                } label: {
                    Label("Create & Share GIF", systemImage: "photo.on.rectangle.angled")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.bordered)
                .controlSize(.small)
                .tint(theme.secondary)
                .disabled(isExporting || sourceAsset == nil)
            }
        }
    }

    // MARK: - Tab 2: Crop & Transform

    private func cropAndTransformPanel(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 12) {
            studioCard(title: "Visual Crop Box", theme: theme) {
                HStack(spacing: 8) {
                    Toggle("Enable Crop Box", isOn: $cropEnabled)
                        .toggleStyle(.button)
                        .controlSize(.small)
                        .tint(theme.primary)

                    Toggle("Preview Cropped", isOn: $previewCropped)
                        .toggleStyle(.button)
                        .controlSize(.small)
                        .tint(theme.secondary)
                        .disabled(!cropEnabled)

                    Spacer()

                    Button("Reset") {
                        cropRect = NormalizedCropRectIOS()
                        aspectConstraint = 0
                        previewCropped = false
                    }
                    .font(.caption2)
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                }

                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        aspectPresetButton("Free", ratio: 0, theme: theme)
                        aspectPresetButton("1:1", ratio: 1.0, theme: theme)
                        aspectPresetButton("16:9", ratio: 16.0 / 9.0, theme: theme)
                        aspectPresetButton("9:16", ratio: 9.0 / 16.0, theme: theme)
                        aspectPresetButton("4:5", ratio: 4.0 / 5.0, theme: theme)
                        aspectPresetButton("4:3", ratio: 4.0 / 3.0, theme: theme)
                    }
                }

                Text("X: \(Int(cropRect.x * 100))%  Y: \(Int(cropRect.y * 100))%  W: \(Int(cropRect.w * 100))%  H: \(Int(cropRect.h * 100))%")
                    .font(.caption2.monospacedDigit())
                    .foregroundStyle(theme.textSecondary)
            }

            studioCard(title: "Rotate & Flip", theme: theme) {
                HStack(spacing: 8) {
                    Button {
                        rotationDegrees = (rotationDegrees + 270) % 360
                    } label: {
                        Label("90° Left", systemImage: "rotate.left")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)

                    Button {
                        rotationDegrees = (rotationDegrees + 90) % 360
                    } label: {
                        Label("90° Right", systemImage: "rotate.right")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                }

                HStack(spacing: 8) {
                    Toggle("Flip Horizontal", isOn: $flipH)
                        .toggleStyle(.button)
                        .controlSize(.small)
                        .tint(theme.primary)

                    Toggle("Flip Vertical", isOn: $flipV)
                        .toggleStyle(.button)
                        .controlSize(.small)
                        .tint(theme.primary)

                    Spacer()

                    Button("Reset") {
                        rotationDegrees = 0
                        flipH = false
                        flipV = false
                    }
                    .font(.caption2)
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                }
            }
        }
    }

    private func aspectPresetButton(_ title: String, ratio: Double, theme: DeckThemeTokens) -> some View {
        Button(title) {
            cropEnabled = true
            aspectConstraint = ratio
            if ratio > 0 {
                // Center box matching aspect inside normalized frame
                let w = ratio >= 1.0 ? 0.9 : max(0.25, 0.9 * ratio)
                let h = ratio >= 1.0 ? max(0.25, 0.9 / ratio) : 0.9
                cropRect = NormalizedCropRectIOS(x: (1.0 - w) / 2.0, y: (1.0 - h) / 2.0, w: w, h: h)
            }
        }
        .font(.caption.weight(.semibold))
        .buttonStyle(.bordered)
        .controlSize(.small)
        .tint(abs(aspectConstraint - ratio) < 0.01 ? theme.primary : theme.textSecondary)
    }

    // MARK: - Tab 3: Color & FX

    private func colorAndFxPanel(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 12) {
            studioCard(title: "Color Studio (Live Preview = Rendered Output)", theme: theme) {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        colorPresetBtn("Natural", LiveColorGradeIOS(), theme: theme)
                        colorPresetBtn("Vivid", LiveColorGradeIOS(brightness: 0.03, contrast: 1.15, saturation: 1.35, sharpen: 0.25), theme: theme)
                        colorPresetBtn("Brighten", LiveColorGradeIOS(brightness: 0.14, contrast: 1.06, saturation: 1.08), theme: theme)
                        colorPresetBtn("B&W", LiveColorGradeIOS(brightness: 0.0, contrast: 1.18, saturation: 0.0), theme: theme)
                        colorPresetBtn("Punch", LiveColorGradeIOS(brightness: 0.02, contrast: 1.28, saturation: 1.18, sharpen: 0.35), theme: theme)
                    }
                }

                bigSlider("Brightness", value: $colorGrade.brightness, range: -0.5...0.5, format: "%+.2f", tint: theme.primary)
                bigSlider("Contrast", value: $colorGrade.contrast, range: 0.5...1.8, format: "%.2f", tint: theme.primary)
                bigSlider("Saturation", value: $colorGrade.saturation, range: 0.0...2.0, format: "%.2f", tint: theme.primary)
                bigSlider("Sharpen", value: $colorGrade.sharpen, range: 0.0...1.5, format: "%.2f", tint: theme.secondary)
                bigSlider("Fade In/Out (s)", value: $colorGrade.fadeSec, range: 0.0...3.0, format: "%.1fs", tint: theme.secondary)

                HStack {
                    Spacer()
                    Button("Reset All Color & FX") {
                        colorGrade = LiveColorGradeIOS()
                    }
                    .font(.caption.weight(.semibold))
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                }
            }
        }
    }

    private func colorPresetBtn(_ title: String, _ grade: LiveColorGradeIOS, theme: DeckThemeTokens) -> some View {
        Button(title) {
            colorGrade = grade
        }
        .font(.caption.weight(.semibold))
        .buttonStyle(.bordered)
        .controlSize(.small)
        .tint(theme.textPrimary)
    }

    private func bigSlider(_ label: String, value: Binding<Double>, range: ClosedRange<Double>, format: String, tint: Color) -> some View {
        VStack(spacing: 3) {
            HStack {
                Text(label)
                    .font(.caption.weight(.semibold))
                Spacer()
                Text(String(format: format, value.wrappedValue))
                    .font(.caption.monospacedDigit().weight(.bold))
                    .foregroundStyle(tint)
            }
            Slider(value: value, in: range)
                .tint(tint)
        }
        .padding(.vertical, 2)
    }

    // MARK: - Tab 4: Export & Optimize

    private func exportPanel(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 12) {
            if canUseRemotePC {
                studioCard(title: "Render Engine", theme: theme) {
                    Picker("Engine", selection: $engine) {
                        ForEach(VideoExportEngineIOS.allCases) { e in
                            Text(e.rawValue).tag(e)
                        }
                    }
                    .pickerStyle(.segmented)
                    Text(engine == .remotePC
                         ? "Renders directly on \(host?.name ?? "your PC") using FFmpeg (lossless trim copy, fast x264/HEVC, zero phone battery)."
                         : "Renders on your iPhone using Apple AVFoundation + CoreImage.")
                        .font(.caption2)
                        .foregroundStyle(theme.textSecondary)
                }
            }

            studioCard(title: "Quality Preset", theme: theme) {
                Picker("Preset", selection: $preset) {
                    ForEach(VideoExportPresetIOS.allCases) { p in
                        Text(p.rawValue).tag(p)
                    }
                }
                .pickerStyle(.menu)
            }

            studioCard(title: "Save Location", theme: theme) {
                if engine == .remotePC && canUseRemotePC {
                    Picker("Save Mode", selection: $pcSaveMode) {
                        Text("Save as Copy").tag("copy")
                        Text("Save to Edits Folder").tag("edits")
                        Text("Save Over Original").tag("overwrite")
                    }
                    .pickerStyle(.segmented)

                    if pcSaveMode == "overwrite" {
                        Toggle("Move Old File to Recycle Bin", isOn: $recycleOriginal)
                            .font(.caption)
                    }
                } else {
                    Picker("Save To", selection: $saveDest) {
                        ForEach(VideoEditorSaveDestIOS.allCases) { d in
                            Text(d.rawValue).tag(d)
                        }
                    }
                    .pickerStyle(.menu)
                }
            }

            // Active edit summary
            studioCard(title: "Edit Summary", theme: theme) {
                let segDesc = segments.isEmpty
                    ? "\(DeckVaultVideoEditorHelpers.formatTimePrecise(trimStart)) → \(DeckVaultVideoEditorHelpers.formatTimePrecise(trimEnd))"
                    : "\(segments.count) stitched segment(s)"
                Text("• Range: \(segDesc)")
                    .font(.caption2)
                Text("• Transform: \(rotationDegrees)° \(flipH ? "FlipH " : "")\(flipV ? "FlipV " : "")\(cropEnabled && !cropRect.isFullFrame ? "Cropped" : "Full Frame")")
                    .font(.caption2)
                Text("• Speed: \(String(format: "%.2g", speed))x • Audio: \(muteAudio ? "Muted" : "Kept") • Color: \(colorGrade.isNeutral ? "Original" : "Adjusted")")
                    .font(.caption2)
            }

            if !exportError.isEmpty {
                Text(exportError)
                    .font(.caption)
                    .foregroundStyle(.red)
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(Color.red.opacity(0.14), in: RoundedRectangle(cornerRadius: 10))
            }

            if isExporting {
                VStack(spacing: 8) {
                    ProgressView(value: max(0.0, min(1.0, exportProgress)))
                        .tint(theme.primary)
                    HStack {
                        Text(exportStatusText.isEmpty ? "Rendering..." : exportStatusText)
                            .font(.caption)
                            .foregroundStyle(theme.textSecondary)
                        Spacer()
                        Button("Cancel") {
                            cancelExport()
                        }
                        .font(.caption.weight(.bold))
                        .foregroundStyle(.red)
                    }
                }
                .padding(12)
                .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 12))
            } else {
                Button {
                    Task { await runExport() }
                } label: {
                    Label(
                        engine == .remotePC && canUseRemotePC ? "Render on \(host?.name ?? "PC")" : "Render & Save Video",
                        systemImage: "sparkles"
                    )
                    .font(.headline)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 6)
                }
                .buttonStyle(.borderedProminent)
                .tint(theme.primary)
            }
        }
    }

    private func studioCard<Content: View>(title: String, theme: DeckThemeTokens, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title)
                .font(.caption.weight(.bold))
                .foregroundStyle(theme.textSecondary)
            content()
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 14))
        .overlay(RoundedRectangle(cornerRadius: 14).stroke(theme.hairlineBorder, lineWidth: 1))
    }

    // MARK: - Loading & Playback

    private func loadVideoSource() async {
        isLoadingSource = true
        loadError = ""
        defer { isLoadingSource = false }

        if host?.isLocalDevice == true || host == nil {
            if file.path.hasPrefix("ph://") {
                if let pItem = await store.loadLocalVideoPlayerItem(for: file) {
                    attach(asset: pItem.asset, pItem: pItem)
                    return
                }
            } else {
                let url = URL(fileURLWithPath: file.path)
                if FileManager.default.fileExists(atPath: url.path) {
                    let asset = AVURLAsset(url: url)
                    attach(asset: asset, pItem: AVPlayerItem(asset: asset))
                    return
                }
            }
            loadError = "Unable to load local video."
            return
        }

        // Remote video: stream immediately for fast preview
        if let url = store.streamURL(for: file) {
            let token = host?.token ?? ""
            var opts: [String: Any] = [:]
            if !token.isEmpty {
                opts["AVURLAssetHTTPHeaderFieldsKey"] = ["X-DeckVault-Token": token]
            }
            let asset = AVURLAsset(url: url, options: opts)
            attach(asset: asset, pItem: AVPlayerItem(asset: asset))
            return
        }
        loadError = "Could not open stream for \(file.name)."
    }

    private func attach(asset: AVAsset, pItem: AVPlayerItem) {
        sourceAsset = asset
        playerItem = pItem
        let p = AVPlayer(playerItem: pItem)
        p.isMuted = muteAudio
        player = p

        Task {
            let d = (try? await asset.load(.duration)) ?? CMTime.zero
            let sec = d.seconds.isFinite && d.seconds > 0.1 ? d.seconds : Double(file.meta?.durationMs ?? 0) / 1000.0
            await MainActor.run {
                duration = max(0.1, sec)
                trimStart = max(0, min(initialStartSec, max(0, duration - 0.5)))
                trimEnd = duration
                if trimStart > 0.1 {
                    seekTo(trimStart)
                }
            }
        }

        if let obs = timeObserver { p.removeTimeObserver(obs) }
        timeObserver = p.addPeriodicTimeObserver(forInterval: CMTime(seconds: 0.08, preferredTimescale: 600), queue: .main) { t in
            let sec = t.seconds
            if sec.isFinite && sec >= 0 {
                currentTime = sec
            }
            isPlaying = (p.timeControlStatus == .playing || p.rate > 0.001)
            if previewLoopSelection && isPlaying && trimEnd > trimStart + 0.1 && sec >= trimEnd {
                p.seek(to: CMTime(seconds: trimStart, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
            }
        }
    }

    private func togglePlayPause() {
        guard let p = player else { return }
        if isPlaying {
            p.pause()
            isPlaying = false
        } else {
            if currentTime < trimStart || currentTime >= trimEnd - 0.1 {
                seekTo(trimStart)
            }
            p.play()
            p.rate = Float(speed)
            isPlaying = true
        }
    }

    private func seekTo(_ sec: Double) {
        guard let p = player else { return }
        let clamped = duration > 0 ? max(0, min(duration, sec)) : max(0, sec)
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
        if let obs = timeObserver, let p = player {
            p.removeTimeObserver(obs)
        }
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

    // MARK: - Ensure Local Asset For AVFoundation Export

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

    // MARK: - Main Export Pipeline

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
                let segPayload: [[String: Int]]? = segments.isEmpty ? nil : segments.map {
                    ["startMs": Int($0.startSec * 1000), "endMs": Int($0.endSec * 1000)]
                }
                let cropPayload: [String: Double]? = (cropEnabled && !cropRect.isFullFrame)
                    ? ["x": cropRect.x, "y": cropRect.y, "w": cropRect.w, "h": cropRect.h]
                    : nil
                var body: [String: Any] = [
                    "path": file.path,
                    "startMs": Int(trimStart * 1000),
                    "endMs": Int(trimEnd * 1000),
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
                    "normalizeAudio": normalizeAudioPC
                ]
                if let cp = cropPayload { body["crop"] = cp }
                if let sp = segPayload { body["segments"] = sp }

                let ok = try await store.submitRemoteVideoEdit(host: pcHost, payload: body)
                exportProgress = 1.0
                store.showToast(ok ? "Rendered on \(pcHost.name)!" : "Edit submitted on \(pcHost.name)")
                await store.loadFolder(path: store.currentPath)
                dismiss()
                return
            }

            // Native iOS AVFoundation + CoreImage render
            let asset = try await resolveLocalExportAsset()
            let activeSegs: [VideoEditSegmentIOS] = segments.isEmpty
                ? [VideoEditSegmentIOS(startSec: trimStart, endSec: trimEnd)]
                : segments

            let needsVideoComposition =
                !colorGrade.isNeutral
                || (cropEnabled && !cropRect.isFullFrame)
                || rotationDegrees != 0
                || flipH
                || flipV

            let chosenPreset = (preset == .passthrough && (needsVideoComposition || abs(speed - 1.0) > 0.01 || muteAudio))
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
            if !needsVideoComposition {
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
                throw NSError(domain: "DeckVault", code: 4, userInfo: [NSLocalizedDescriptionKey: "Export preset unavailable on this device."])
            }
            session.outputURL = outURL
            session.outputFileType = .mp4
            session.shouldOptimizeForNetworkUse = true

            if needsVideoComposition {
                let rot = rotationDegrees
                let fH = flipH
                let fV = flipV
                let cEnabled = cropEnabled && !cropRect.isFullFrame
                let cRect = cropRect
                let grade = colorGrade
                let swapped = (rot == 90 || rot == 270)
                let rotW = swapped ? orientedSize.height : orientedSize.width
                let rotH = swapped ? orientedSize.width : orientedSize.height
                let cropW = cEnabled ? CGFloat(cRect.w) * rotW : rotW
                let cropH = cEnabled ? CGFloat(cRect.h) * rotH : rotH
                let renderW = CGFloat(DeckVaultVideoEditorHelpers.evenInt(cropW))
                let renderH = CGFloat(DeckVaultVideoEditorHelpers.evenInt(cropH))

                let videoComp = AVMutableVideoComposition(asset: composition) { req in
                    var img = req.sourceImage.clampedToExtent()
                    // Normalize original track orientation
                    img = img.transformed(by: normTransform)
                    var ext = img.extent
                    img = img.transformed(by: CGAffineTransform(translationX: -ext.origin.x, y: -ext.origin.y))

                    // Apply user rotation
                    if rot != 0 {
                        let rad = -CGFloat(rot) * .pi / 180.0
                        img = img.transformed(by: CGAffineTransform(rotationAngle: rad))
                        ext = img.extent
                        img = img.transformed(by: CGAffineTransform(translationX: -ext.origin.x, y: -ext.origin.y))
                    }

                    // Apply flips
                    if fH || fV {
                        img = img.transformed(by: CGAffineTransform(scaleX: fH ? -1 : 1, y: fV ? -1 : 1))
                        ext = img.extent
                        img = img.transformed(by: CGAffineTransform(translationX: -ext.origin.x, y: -ext.origin.y))
                    }

                    // Apply visual crop (convert top-left UI normalized rect to CoreImage bottom-left)
                    if cEnabled {
                        let pxX = CGFloat(cRect.x) * rotW
                        let pxW = CGFloat(cRect.w) * rotW
                        let pxH = CGFloat(cRect.h) * rotH
                        let pxY = rotH - (CGFloat(cRect.y) * rotH) - pxH
                        img = img.cropped(to: CGRect(x: pxX, y: pxY, width: pxW, height: pxH))
                        img = img.transformed(by: CGAffineTransform(translationX: -pxX, y: -pxY))
                    }

                    // Apply color controls
                    if abs(grade.brightness) > 0.005 || abs(grade.contrast - 1.0) > 0.005 || abs(grade.saturation - 1.0) > 0.005 {
                        let f = CIFilter.colorControls()
                        f.inputImage = img
                        f.brightness = Float(grade.brightness * 0.5)
                        f.contrast = Float(grade.contrast)
                        f.saturation = Float(grade.saturation)
                        if let out = f.outputImage { img = out }
                    }

                    // Apply sharpen
                    if grade.sharpen > 0.02 {
                        let s = CIFilter.sharpenLuminance()
                        s.inputImage = img
                        s.sharpness = Float(grade.sharpen)
                        if let out = s.outputImage { img = out }
                    }

                    // Fade in / out to black
                    if grade.fadeSec > 0.05 {
                        let t = req.compositionTime.seconds
                        var alpha: Double = 1.0
                        if t < grade.fadeSec {
                            alpha = max(0, min(1, t / grade.fadeSec))
                        } else if t > totalOutSec - grade.fadeSec {
                            alpha = max(0, min(1, (totalOutSec - t) / grade.fadeSec))
                        }
                        if alpha < 0.999 {
                            let mult = CIFilter.colorMatrix()
                            mult.inputImage = img
                            let a = CGFloat(alpha)
                            mult.rVector = CIVector(x: a, y: 0, z: 0, w: 0)
                            mult.gVector = CIVector(x: 0, y: a, z: 0, w: 0)
                            mult.bVector = CIVector(x: 0, y: 0, z: a, w: 0)
                            if let out = mult.outputImage { img = out }
                        }
                    }

                    req.finish(with: img.cropped(to: CGRect(x: 0, y: 0, width: renderW, height: renderH)), context: nil)
                }
                videoComp.renderSize = CGSize(width: renderW, height: renderH)
                videoComp.frameDuration = CMTime(value: 1, timescale: 30)
                session.videoComposition = videoComp
            }

            activeExportSession = session
            exportStatusText = "Rendering on iPhone..."
            exportProgressTask = Task {
                while !Task.isCancelled {
                    try? await Task.sleep(nanoseconds: 150_000_000)
                    await MainActor.run {
                        exportProgress = Double(session.progress)
                    }
                    if session.status != .exporting && session.status != .waiting {
                        break
                    }
                }
            }

            await withCheckedContinuation { cont in
                session.exportAsynchronously {
                    cont.resume()
                }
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
        exportProgress = 0.2
        exportStatusText = "Extracting audio (.m4a)..."
        defer { isExporting = false }

        do {
            let asset = try await resolveLocalExportAsset()
            let range = CMTimeRange(
                start: CMTime(seconds: trimStart, preferredTimescale: 600),
                end: CMTime(seconds: max(trimStart + 0.1, trimEnd), preferredTimescale: 600)
            )
            let outURL = FileManager.default.temporaryDirectory
                .appendingPathComponent("dv_audio_\(UUID().uuidString).m4a")
            try? FileManager.default.removeItem(at: outURL)

            guard let session = AVAssetExportSession(asset: asset, presetName: AVAssetExportPresetAppleM4A) else {
                throw NSError(domain: "DeckVault", code: 6, userInfo: [NSLocalizedDescriptionKey: "Audio extraction not supported for this file."])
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
            exportProgress = 1.0
            store.showToast("Saved audio to Files → DeckVault → Edits")
            shareItem = ShareURLItem(url: dest)
        } catch {
            exportError = error.localizedDescription
        }
    }

    private func exportSelectionAsGif() async {
        exportError = ""
        isExporting = true
        exportProgress = 0.05
        exportStatusText = "Generating animated GIF..."
        defer { isExporting = false }

        do {
            let asset = try await resolveLocalExportAsset()
            let segDur = max(0.3, min(15.0, trimEnd - trimStart))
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
                throw NSError(domain: "DeckVault", code: 8, userInfo: [NSLocalizedDescriptionKey: "Could not initialize GIF encoder."])
            }
            let fileProps = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]] as CFDictionary
            CGImageDestinationSetProperties(dest, fileProps)
            let frameProps = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: delay]] as CFDictionary

            for idx in 0..<totalFrames {
                try Task.checkCancellation()
                let t = trimStart + (Double(idx) * delay)
                if let cg = try? gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) {
                    CGImageDestinationAddImage(dest, cg, frameProps)
                }
                exportProgress = Double(idx + 1) / Double(totalFrames)
            }
            guard CGImageDestinationFinalize(dest) else {
                throw NSError(domain: "DeckVault", code: 9, userInfo: [NSLocalizedDescriptionKey: "GIF finalization failed."])
            }
            store.showToast("GIF created (\(totalFrames) frames)!")
            shareItem = ShareURLItem(url: outURL)
        } catch {
            exportError = error.localizedDescription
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
            store.showToast("Saved snapshot to iPhone Photos!")
        } catch {
            exportError = "Snapshot failed: \(error.localizedDescription)"
        }
    }

    private func handleCompletedOutput(_ tempURL: URL, suggestedExt: String) async throws {
        let stem = (file.name as NSString).deletingPathExtension
        let outName = "\(stem)_edit.\(suggestedExt)"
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
