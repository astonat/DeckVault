import SwiftUI
import UIKit
import AVKit
import AVFoundation
import CoreImage
import Photos

// MARK: - Playback Resume Store

enum VideoResumeStoreIOS {
    private static let key = "dv_ios_resume_positions_v1"

    private static func mapKey(hostId: String, path: String) -> String {
        "\(hostId)|\(path)"
    }

    static func load(hostId: String, path: String) -> Double {
        guard let dict = UserDefaults.standard.dictionary(forKey: key) as? [String: Double] else { return 0 }
        return dict[mapKey(hostId: hostId, path: path)] ?? 0
    }

    static func save(hostId: String, path: String, seconds: Double, duration: Double) {
        var dict = (UserDefaults.standard.dictionary(forKey: key) as? [String: Double]) ?? [:]
        let k = mapKey(hostId: hostId, path: path)
        if duration > 5 && seconds > 2 && seconds < duration - 5 {
            dict[k] = seconds
            if dict.count > 250 {
                // Keep store bounded
                let keysToDrop = Array(dict.keys.prefix(dict.count - 200))
                for dk in keysToDrop { dict.removeValue(forKey: dk) }
            }
        } else {
            dict.removeValue(forKey: k)
        }
        UserDefaults.standard.set(dict, forKey: key)
    }
}

// MARK: - Shared Color Grade & Video Fit Types

enum VideoFitModeIOS: String, CaseIterable, Identifiable {
    case fit = "Fit"
    case fill = "Fill"
    case stretch = "Stretch"
    var id: String { rawValue }

    var gravity: AVLayerVideoGravity {
        switch self {
        case .fit: return .resizeAspect
        case .fill: return .resizeAspectFill
        case .stretch: return .resize
        }
    }
}

enum VideoEndBehaviorIOS: String, CaseIterable, Identifiable {
    case pause = "Pause"
    case loop = "Loop"
    case next = "Next"
    var id: String { rawValue }
}

struct LiveColorGradeIOS: Equatable {
    var brightness: Double = 0.0   // -0.5 .. +0.5 (multiplicative RGB gain: 1 + bri)
    var exposure: Double = 0.0     // -1.5 .. +1.5 EV
    var contrast: Double = 1.0     // 0.5 .. 1.8
    var saturation: Double = 1.0   // 0.0 .. 2.0
    var warmth: Double = 0.0       // -1.0 .. +1.0
    var sharpen: Double = 0.0      // 0.0 .. 1.5
    var vignette: Double = 0.0     // 0.0 .. 1.5
    var fadeSec: Double = 0.0      // 0.0 .. 3.0

    var isNeutral: Bool {
        abs(brightness) < 0.005
            && abs(exposure) < 0.01
            && abs(contrast - 1.0) < 0.005
            && abs(saturation - 1.0) < 0.005
            && abs(warmth) < 0.01
            && sharpen < 0.02
            && vignette < 0.02
            && fadeSec < 0.05
    }
}

// MARK: - AVPlayerLayer UIKit Host with Fit, Rotate, Flip & PiP

final class PlayerLayerContainerView: UIView {
    override class var layerClass: AnyClass { AVPlayerLayer.self }
    var playerLayer: AVPlayerLayer { layer as! AVPlayerLayer }
}

struct DeckVaultPlayerSurfaceIOS: UIViewRepresentable {
    let player: AVPlayer?
    let fitMode: VideoFitModeIOS
    let rotationDegrees: Int
    let flipH: Bool
    let flipV: Bool
    @Binding var pipController: AVPictureInPictureController?

    func makeUIView(context: Context) -> PlayerLayerContainerView {
        let view = PlayerLayerContainerView()
        view.backgroundColor = .black
        view.playerLayer.videoGravity = fitMode.gravity
        view.playerLayer.player = player
        updateTransform(view)
        if AVPictureInPictureController.isPictureInPictureSupported() {
            let pip = AVPictureInPictureController(playerLayer: view.playerLayer)
            DispatchQueue.main.async {
                pipController = pip
            }
        }
        return view
    }

    func updateUIView(_ uiView: PlayerLayerContainerView, context: Context) {
        if uiView.playerLayer.player !== player {
            uiView.playerLayer.player = player
        }
        if uiView.playerLayer.videoGravity != fitMode.gravity {
            uiView.playerLayer.videoGravity = fitMode.gravity
        }
        updateTransform(uiView)
        if pipController == nil && AVPictureInPictureController.isPictureInPictureSupported(), player != nil {
            let pip = AVPictureInPictureController(playerLayer: uiView.playerLayer)
            DispatchQueue.main.async {
                pipController = pip
            }
        }
    }

    private func updateTransform(_ view: PlayerLayerContainerView) {
        var t = CGAffineTransform.identity
        let rad = CGFloat(rotationDegrees) * .pi / 180.0
        t = t.rotated(by: rad)
        t = t.scaledBy(x: flipH ? -1 : 1, y: flipV ? -1 : 1)
        view.transform = t
    }
}

// MARK: - Full-Featured Custom Video Player Sheet

struct DeckVaultVideoPlayerSheet: View {
    let item: VideoPlayerItem
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss

    @State private var currentIndex: Int = 0
    @State private var activeFile: FileItemIOS
    @State private var player: AVPlayer?
    @State private var playerItem: AVPlayerItem?
    @State private var timeObserver: Any?
    @State private var pipController: AVPictureInPictureController?

    @State private var isPlaying = false
    @State private var currentTime: Double = 0
    @State private var duration: Double = 0
    @State private var bufferedTime: Double = 0
    @State private var isScrubbing = false
    @State private var scrubValue: Double = 0

    @State private var speed: Double = 1.0
    @State private var isMuted = false
    @State private var fitMode: VideoFitModeIOS = .fit
    @State private var endBehavior: VideoEndBehaviorIOS = .pause
    @State private var rotationDegrees: Int = 0
    @State private var flipH = false
    @State private var flipV = false

    @State private var loopA: Double? = nil
    @State private var loopB: Double? = nil

    @State private var showHud = true
    @State private var hideHudTask: Task<Void, Never>?
    @State private var showColorPanel = false
    @State private var colorGrade = LiveColorGradeIOS()

    @State private var attemptTag = 0
    @State private var triedFallback = false
    @State private var errorMsg = ""
    @State private var isDownloadingLocal = false
    @State private var statusBannerText = ""
    @State private var statusBannerTask: Task<Void, Never>?
    @State private var gestureHudText = ""
    @State private var dragStartTime: Double? = nil
    @State private var dragStartBrightness: CGFloat? = nil
    @State private var dragStartVolume: Float? = nil

    @State private var showEditor = false
    @State private var shareItem: ShareURLItem? = nil

    private var playlist: [FileItemIOS] {
        item.playlist.isEmpty ? [item.file] : item.playlist
    }

    init(item: VideoPlayerItem, store: DeckVaultClientStore) {
        self.item = item
        self._store = ObservedObject(wrappedValue: store)
        self._activeFile = State(initialValue: item.file)
        self._currentIndex = State(initialValue: max(0, item.initialIndex))
    }

    var body: some View {
        let theme = prefs.theme
        ZStack {
            Color.black.ignoresSafeArea()

            // Video surface with live color preview & transform
            DeckVaultPlayerSurfaceIOS(
                player: player,
                fitMode: fitMode,
                rotationDegrees: rotationDegrees,
                flipH: flipH,
                flipV: flipV,
                pipController: $pipController
            )
            .brightness(colorGrade.brightness)
            .contrast(colorGrade.contrast)
            .saturation(colorGrade.saturation)
            .ignoresSafeArea()

            // Gesture overlay (tap HUD, double-tap seek, swipe scrub / brightness / volume)
            gestureLayer
                .ignoresSafeArea()

            // Floating HUD Overlay
            if showHud {
                VStack(spacing: 0) {
                    topBar(theme: theme)
                    Spacer()
                    if showColorPanel {
                        quickColorPanel(theme: theme)
                            .padding(.horizontal, 14)
                            .padding(.bottom, 8)
                    }
                    bottomBar(theme: theme)
                }
                .transition(.opacity)
            }

            // Center gesture / seek feedback pill
            if !gestureHudText.isEmpty {
                Text(gestureHudText)
                    .font(.headline.monospacedDigit())
                    .foregroundStyle(.white)
                    .padding(.horizontal, 18)
                    .padding(.vertical, 10)
                    .background(Color.black.opacity(0.82), in: Capsule())
                    .overlay(Capsule().stroke(theme.primary.opacity(0.7), lineWidth: 1))
                    .allowsHitTesting(false)
            }

            // Status toast banner
            if !statusBannerText.isEmpty {
                VStack {
                    Spacer()
                    Text(statusBannerText)
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 14)
                        .padding(.vertical, 8)
                        .background(theme.highestSurface.opacity(0.95), in: Capsule())
                        .overlay(Capsule().stroke(theme.primary.opacity(0.55), lineWidth: 1))
                        .padding(.bottom, showHud ? 175 : 44)
                }
                .allowsHitTesting(false)
            }

            // Error / fallback card
            if !errorMsg.isEmpty {
                errorRecoveryCard(theme: theme)
            }
        }
        .preferredColorScheme(.dark)
        .statusBarHidden(!showHud)
        .fullScreenCover(isPresented: $showEditor) {
            VideoEditorSheetIOS(
                file: activeFile,
                host: store.activeHost,
                store: store,
                initialStartSec: currentTime,
                initialRotation: rotationDegrees,
                initialFlipH: flipH,
                initialFlipV: flipV,
                initialColorGrade: colorGrade
            )
            .environmentObject(prefs)
        }
        .sheet(item: $shareItem) { s in
            ActivityShareSheet(activityItems: [s.url])
        }
        .onAppear {
            speed = prefs.defaultPlaybackSpeed
            try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .moviePlayback)
            try? AVAudioSession.sharedInstance().setActive(true)
            loadVideo(file: activeFile, initialItem: item)
            if item.openEditorInitially {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) {
                    pausePlayback()
                    showEditor = true
                }
            }
            scheduleHudAutoHide()
        }
        .task(id: attemptTag) {
            await monitorPlayerItemStatus()
        }
        .onReceive(NotificationCenter.default.publisher(for: .AVPlayerItemDidPlayToEndTime)) { note in
            guard let ended = note.object as? AVPlayerItem, ended === playerItem else { return }
            handlePlaybackEnded()
        }
        .onDisappear {
            saveResumePosition()
            hideHudTask?.cancel()
            statusBannerTask?.cancel()
            cleanupPlayer()
        }
    }

    // MARK: - Gesture Layer

    private var gestureLayer: some View {
        GeometryReader { geo in
            Color.clear
                .contentShape(Rectangle())
                .onTapGesture(count: 2) { loc in
                    let step = Double(max(1, prefs.seekStepSeconds))
                    if loc.x < geo.size.width * 0.4 {
                        seekBy(-step)
                        flashGesture("⏪ -\(Int(step))s")
                    } else if loc.x > geo.size.width * 0.6 {
                        seekBy(step)
                        flashGesture("⏩ +\(Int(step))s")
                    } else {
                        togglePlayPause()
                    }
                    scheduleHudAutoHide()
                }
                .onTapGesture(count: 1) {
                    withAnimation(.easeInOut(duration: 0.18)) {
                        showHud.toggle()
                    }
                    if showHud {
                        scheduleHudAutoHide()
                    }
                }
                .gesture(
                    DragGesture(minimumDistance: 18)
                        .onChanged { val in
                            let dx = val.translation.width
                            let dy = val.translation.height
                            if abs(dx) > abs(dy) && duration > 0 {
                                if dragStartTime == nil {
                                    dragStartTime = currentTime
                                }
                                let deltaSec = Double(dx / max(1, geo.size.width)) * min(120.0, max(20.0, duration * 0.4))
                                let target = max(0, min(duration, (dragStartTime ?? currentTime) + deltaSec))
                                isScrubbing = true
                                scrubValue = target
                                gestureHudText = "\(formatTime(target)) / \(formatTime(duration))"
                            } else if abs(dy) > abs(dx) {
                                if val.startLocation.x < geo.size.width * 0.5 {
                                    if dragStartBrightness == nil {
                                        dragStartBrightness = UIScreen.main.brightness
                                    }
                                    let nextB = max(0.05, min(1.0, (dragStartBrightness ?? 0.5) - dy / 260.0))
                                    UIScreen.main.brightness = nextB
                                    gestureHudText = "☀ \(Int((nextB * 100).rounded()))%"
                                } else {
                                    guard let p = player else { return }
                                    if dragStartVolume == nil {
                                        dragStartVolume = p.volume
                                    }
                                    let nextV = max(0.0, min(1.0, (dragStartVolume ?? 1.0) - Float(dy / 260.0)))
                                    p.volume = nextV
                                    isMuted = nextV <= 0.01
                                    gestureHudText = "🔊 \(Int((nextV * 100).rounded()))%"
                                }
                            }
                        }
                        .onEnded { _ in
                            if isScrubbing {
                                seekTo(scrubValue)
                                isScrubbing = false
                            }
                            dragStartTime = nil
                            dragStartBrightness = nil
                            dragStartVolume = nil
                            withAnimation(.easeOut(duration: 0.25)) {
                                gestureHudText = ""
                            }
                            scheduleHudAutoHide()
                        }
                )
        }
    }

    // MARK: - Top HUD Bar

    private func topBar(theme: DeckThemeTokens) -> some View {
        let parentDir = DeckVaultVideoEditorHelpers.parentFolderName(activeFile.path)
        return HStack(spacing: 10) {
            Button {
                saveResumePosition()
                pausePlayback()
                dismiss()
            } label: {
                Image(systemName: "chevron.down")
                    .font(.headline.weight(.bold))
                    .foregroundStyle(.white)
                    .frame(width: 36, height: 36)
                    .background(Color.black.opacity(0.6), in: Circle())
            }

            VStack(alignment: .leading, spacing: 2) {
                Text(activeFile.name)
                    .font(.subheadline.weight(.bold))
                    .foregroundStyle(.white)
                    .lineLimit(1)
                HStack(spacing: 6) {
                    Text(DeckVaultFormatters.formatBytes(activeFile.sizeBytes))
                    if !activeFile.resolutionLabel.isEmpty {
                        Text("• \(activeFile.resolutionLabel)")
                    }
                    if !parentDir.isEmpty {
                        Text("• \(parentDir)")
                    }
                }
                .font(.caption2)
                .foregroundStyle(.white.opacity(0.75))
                .lineLimit(1)
            }

            Spacer(minLength: 4)

            if activeFile.isVideo {
                Button {
                    pausePlayback()
                    showEditor = true
                } label: {
                    Label("Edit", systemImage: "slider.horizontal.3")
                        .font(.caption.weight(.bold))
                        .foregroundStyle(theme.onPrimaryContainer)
                        .padding(.horizontal, 10)
                        .padding(.vertical, 7)
                        .background(theme.primary, in: Capsule())
                }
            }

            Button {
                Task { await captureSnapshot() }
            } label: {
                Image(systemName: "camera.fill")
                    .font(.subheadline)
                    .foregroundStyle(.white)
                    .frame(width: 34, height: 34)
                    .background(Color.black.opacity(0.6), in: Circle())
            }

            Menu {
                if activeFile.isVideo {
                    Button {
                        pausePlayback()
                        showEditor = true
                    } label: {
                        Label("Open Video Editor Studio", systemImage: "scissors")
                    }
                }
                Menu("Fit Mode (\(fitMode.rawValue))") {
                    ForEach(VideoFitModeIOS.allCases) { m in
                        Button {
                            fitMode = m
                        } label: {
                            Label(m.rawValue, systemImage: fitMode == m ? "checkmark" : "aspectratio")
                        }
                    }
                }
                Menu("End Behavior (\(endBehavior.rawValue))") {
                    ForEach(VideoEndBehaviorIOS.allCases) { b in
                        Button {
                            endBehavior = b
                        } label: {
                            Label(b.rawValue, systemImage: endBehavior == b ? "checkmark" : "repeat")
                        }
                    }
                }
                Button {
                    rotationDegrees = (rotationDegrees + 90) % 360
                } label: {
                    Label("Rotate 90° (\(rotationDegrees)°)", systemImage: "rotate.right")
                }
                Button {
                    flipH.toggle()
                } label: {
                    Label(flipH ? "Unflip Horizontal" : "Flip Horizontal", systemImage: "arrow.left.and.right.righttriangle.left.righttriangle.right")
                }
                Button {
                    flipV.toggle()
                } label: {
                    Label(flipV ? "Unflip Vertical" : "Flip Vertical", systemImage: "arrow.up.and.down.righttriangle.up.righttriangle.down")
                }
                Divider()
                if store.activeHost?.isLocalDevice != true {
                    Button {
                        Task { await store.saveFileToPhotos(file: activeFile) }
                    } label: {
                        Label("Save to iPhone Photos", systemImage: "square.and.arrow.down")
                    }
                    if let fb = store.playableFallbackURL(for: activeFile) {
                        Button {
                            triedFallback = true
                            errorMsg = ""
                            startPlayer(with: fb, isLocal: false)
                            flashBanner("Switched to Transcoded HLS")
                        } label: {
                            Label("Try Transcoded HLS", systemImage: "waveform.path.ecg")
                        }
                    }
                    Button {
                        Task {
                            flashBanner("Downloading locally...")
                            if let localURL = await store.downloadToTemp(file: activeFile) {
                                errorMsg = ""
                                startPlayer(with: localURL, isLocal: true)
                                flashBanner("Playing downloaded copy")
                            }
                        }
                    } label: {
                        Label("Download & Play Locally", systemImage: "icloud.and.arrow.down")
                    }
                }
                Button {
                    Task {
                        if let localURL = await store.downloadToTemp(file: activeFile) {
                            shareItem = ShareURLItem(url: localURL)
                        }
                    }
                } label: {
                    Label("Share Video", systemImage: "square.and.arrow.up")
                }
            } label: {
                Image(systemName: "ellipsis.circle.fill")
                    .font(.title3)
                    .foregroundStyle(.white)
                    .frame(width: 34, height: 34)
                    .background(Color.black.opacity(0.6), in: Circle())
            }
        }
        .padding(.horizontal, 12)
        .padding(.top, 10)
        .padding(.bottom, 18)
        .background(
            LinearGradient(
                colors: [Color.black.opacity(0.88), Color.black.opacity(0.45), .clear],
                startPoint: .top,
                endPoint: .bottom
            )
        )
    }

    // MARK: - Quick Live Color Adjust Panel

    private func quickColorPanel(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 8) {
            HStack {
                Text("Live Color Preview")
                    .font(.caption.weight(.bold))
                    .foregroundStyle(.white)
                Spacer()
                Button("Reset") {
                    colorGrade = LiveColorGradeIOS()
                }
                .font(.caption2.weight(.bold))
                .foregroundStyle(theme.primary)
                Button("Close") {
                    showColorPanel = false
                }
                .font(.caption2)
                .foregroundStyle(.white.opacity(0.7))
            }
            sliderRow("Brightness", value: $colorGrade.brightness, range: -0.5...0.5, format: "%+.2f", tint: theme.primary)
            sliderRow("Contrast", value: $colorGrade.contrast, range: 0.5...1.8, format: "%.2f", tint: theme.primary)
            sliderRow("Saturation", value: $colorGrade.saturation, range: 0.0...2.0, format: "%.2f", tint: theme.primary)
        }
        .padding(12)
        .background(Color.black.opacity(0.82), in: RoundedRectangle(cornerRadius: 14))
        .overlay(RoundedRectangle(cornerRadius: 14).stroke(theme.hairlineBorder, lineWidth: 1))
    }

    private func sliderRow(_ label: String, value: Binding<Double>, range: ClosedRange<Double>, format: String, tint: Color) -> some View {
        HStack(spacing: 8) {
            Text(label)
                .font(.caption2.weight(.semibold))
                .foregroundStyle(.white.opacity(0.85))
                .frame(width: 68, alignment: .leading)
            Slider(value: value, in: range)
                .tint(tint)
            Text(String(format: format, value.wrappedValue))
                .font(.caption2.monospacedDigit())
                .foregroundStyle(.white.opacity(0.85))
                .frame(width: 40, alignment: .trailing)
        }
    }

    // MARK: - Bottom HUD Bar

    private func bottomBar(theme: DeckThemeTokens) -> some View {
        let displayTime = isScrubbing ? scrubValue : currentTime
        let safeDur = max(0.01, duration)
        return VStack(spacing: 10) {
            // Timeline with buffer + A–B loop visual highlight
            VStack(spacing: 4) {
                GeometryReader { geo in
                    let w = geo.size.width
                    ZStack(alignment: .leading) {
                        Capsule()
                            .fill(Color.white.opacity(0.22))
                            .frame(height: 5)
                        if duration > 0 {
                            Capsule()
                                .fill(Color.white.opacity(0.45))
                                .frame(width: max(0, min(w, w * CGFloat(bufferedTime / safeDur))), height: 5)
                            if let a = loopA, let b = loopB, b > a {
                                Capsule()
                                    .fill(theme.secondary.opacity(0.85))
                                    .frame(width: max(4, w * CGFloat((b - a) / safeDur)), height: 7)
                                    .offset(x: w * CGFloat(a / safeDur))
                            }
                            Capsule()
                                .fill(theme.primary)
                                .frame(width: max(0, min(w, w * CGFloat(displayTime / safeDur))), height: 5)
                        }
                        Slider(
                            value: Binding(
                                get: { isScrubbing ? scrubValue : currentTime },
                                set: { val in
                                    isScrubbing = true
                                    scrubValue = val
                                }
                            ),
                            in: 0...max(1.0, duration),
                            onEditingChanged: { editing in
                                if !editing {
                                    seekTo(scrubValue)
                                    isScrubbing = false
                                    scheduleHudAutoHide()
                                } else {
                                    hideHudTask?.cancel()
                                }
                            }
                        )
                        .tint(.clear)
                        .opacity(0.9)
                    }
                    .frame(height: 28)
                }
                .frame(height: 28)

                HStack {
                    Text(formatTime(displayTime))
                        .font(.caption2.monospacedDigit().weight(.semibold))
                        .foregroundStyle(.white)
                    if let a = loopA {
                        Text(loopB != nil ? "A:\(formatTime(a))–B:\(formatTime(loopB!))" : "A:\(formatTime(a))")
                            .font(.caption2.monospacedDigit().weight(.bold))
                            .foregroundStyle(theme.secondary)
                            .padding(.horizontal, 6)
                            .padding(.vertical, 1)
                            .background(Color.black.opacity(0.5), in: Capsule())
                    }
                    Spacer()
                    Text(duration > 0 ? formatTime(duration) : "--:--")
                        .font(.caption2.monospacedDigit())
                        .foregroundStyle(.white.opacity(0.75))
                }
            }

            // Primary transport row
            HStack(spacing: 16) {
                if playlist.count > 1 {
                    Button {
                        stepPlaylist(-1)
                    } label: {
                        Image(systemName: "backward.end.fill")
                            .font(.body)
                            .foregroundStyle(currentIndex > 0 ? .white : .white.opacity(0.35))
                    }
                    .disabled(currentIndex <= 0)
                }

                Button {
                    stepFrames(-1)
                } label: {
                    Text("-1f")
                        .font(.caption2.weight(.bold).monospacedDigit())
                        .foregroundStyle(.white)
                        .padding(.horizontal, 7)
                        .padding(.vertical, 5)
                        .background(Color.white.opacity(0.14), in: Capsule())
                }

                Button {
                    seekBy(-Double(prefs.seekStepSeconds))
                } label: {
                    Image(systemName: "gobackward.\(prefs.seekStepSeconds)")
                        .font(.title3)
                        .foregroundStyle(.white)
                }

                Button {
                    togglePlayPause()
                } label: {
                    Image(systemName: isPlaying ? "pause.circle.fill" : "play.circle.fill")
                        .font(.system(size: 46))
                        .foregroundStyle(theme.primary)
                }

                Button {
                    seekBy(Double(prefs.seekStepSeconds))
                } label: {
                    Image(systemName: "goforward.\(prefs.seekStepSeconds)")
                        .font(.title3)
                        .foregroundStyle(.white)
                }

                Button {
                    stepFrames(1)
                } label: {
                    Text("+1f")
                        .font(.caption2.weight(.bold).monospacedDigit())
                        .foregroundStyle(.white)
                        .padding(.horizontal, 7)
                        .padding(.vertical, 5)
                        .background(Color.white.opacity(0.14), in: Capsule())
                }

                if playlist.count > 1 {
                    Button {
                        stepPlaylist(1)
                    } label: {
                        Image(systemName: "forward.end.fill")
                            .font(.body)
                            .foregroundStyle(currentIndex < playlist.count - 1 ? .white : .white.opacity(0.35))
                    }
                    .disabled(currentIndex >= playlist.count - 1)
                }
            }

            // Utility chip row
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 8) {
                    Menu {
                        ForEach([0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0], id: \.self) { spd in
                            Button {
                                speed = spd
                                if isPlaying { player?.rate = Float(spd) }
                            } label: {
                                Label("\(String(format: "%.2g", spd))x", systemImage: abs(speed - spd) < 0.01 ? "checkmark" : "gauge")
                            }
                        }
                    } label: {
                        hudChip("\(String(format: "%.2g", speed))x", active: abs(speed - 1.0) > 0.01, theme: theme)
                    }

                    Button {
                        isMuted.toggle()
                        player?.isMuted = isMuted
                    } label: {
                        hudChip(isMuted ? "Muted" : "Audio", icon: isMuted ? "speaker.slash.fill" : "speaker.wave.2.fill", active: isMuted, theme: theme)
                    }

                    Button {
                        cycleABLoop()
                    } label: {
                        let label = loopA == nil ? "A-B Loop" : (loopB == nil ? "Set B" : "Clear A-B")
                        hudChip(label, icon: "repeat.1", active: loopA != nil, theme: theme)
                    }

                    Button {
                        let next: VideoEndBehaviorIOS
                        switch endBehavior {
                        case .pause: next = .loop
                        case .loop: next = .next
                        case .next: next = .pause
                        }
                        endBehavior = next
                    } label: {
                        hudChip(endBehavior.rawValue, icon: endBehavior == .loop ? "repeat" : (endBehavior == .next ? "forward.frame" : "pause"), active: endBehavior != .pause, theme: theme)
                    }

                    Button {
                        let all = VideoFitModeIOS.allCases
                        let idx = all.firstIndex(of: fitMode) ?? 0
                        fitMode = all[(idx + 1) % all.count]
                    } label: {
                        hudChip(fitMode.rawValue, icon: "aspectratio", active: fitMode != .fit, theme: theme)
                    }

                    Button {
                        showColorPanel.toggle()
                    } label: {
                        hudChip("Color", icon: "sun.max", active: !colorGrade.isNeutral || showColorPanel, theme: theme)
                    }

                    if let pip = pipController, AVPictureInPictureController.isPictureInPictureSupported() {
                        Button {
                            if pip.isPictureInPictureActive {
                                pip.stopPictureInPicture()
                            } else {
                                pip.startPictureInPicture()
                            }
                        } label: {
                            hudChip("PiP", icon: "pip.enter", active: pip.isPictureInPictureActive, theme: theme)
                        }
                    }
                }
                .padding(.horizontal, 14)
            }
        }
        .padding(.horizontal, 12)
        .padding(.top, 20)
        .padding(.bottom, 14)
        .background(
            LinearGradient(
                colors: [.clear, Color.black.opacity(0.65), Color.black.opacity(0.92)],
                startPoint: .top,
                endPoint: .bottom
            )
        )
    }

    private func hudChip(_ title: String, icon: String? = nil, active: Bool, theme: DeckThemeTokens) -> some View {
        HStack(spacing: 4) {
            if let icon = icon {
                Image(systemName: icon)
                    .font(.caption2)
            }
            Text(title)
                .font(.caption2.weight(.semibold))
        }
        .foregroundStyle(active ? theme.onPrimaryContainer : .white)
        .padding(.horizontal, 10)
        .padding(.vertical, 6)
        .background(active ? theme.primary : Color.white.opacity(0.14), in: Capsule())
    }

    // MARK: - Error Recovery Card

    private func errorRecoveryCard(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 12) {
            Image(systemName: "exclamationmark.triangle.fill")
                .font(.largeTitle)
                .foregroundStyle(theme.warningMuted)
            Text(errorMsg)
                .font(.caption)
                .foregroundStyle(.white)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 18)
            if isDownloadingLocal {
                ProgressView("Downloading to iPhone...")
                    .tint(theme.primary)
            } else {
                if !triedFallback, let fb = store.playableFallbackURL(for: activeFile) {
                    Button("Try Transcoded HLS") {
                        triedFallback = true
                        errorMsg = ""
                        startPlayer(with: fb, isLocal: false)
                    }
                    .buttonStyle(.bordered)
                    .tint(theme.primary)
                }
                Button("Download & Play Locally") {
                    isDownloadingLocal = true
                    Task {
                        if let localURL = await store.downloadToTemp(file: activeFile) {
                            errorMsg = ""
                            startPlayer(with: localURL, isLocal: true)
                        }
                        isDownloadingLocal = false
                    }
                }
                .buttonStyle(.borderedProminent)
                .tint(theme.primary)

                Button("Convert to Gallery-Ready MP4 & Save") {
                    dismiss()
                    Task { await store.convertAndSaveToPhotos(file: activeFile) }
                }
                .buttonStyle(.bordered)
                .tint(theme.secondary)
            }
        }
        .padding(18)
        .background(theme.cardSurface.opacity(0.96), in: RoundedRectangle(cornerRadius: 16))
        .padding(.horizontal, 24)
    }

    // MARK: - Playback Helpers

    private func loadVideo(file: FileItemIOS, initialItem: VideoPlayerItem? = nil) {
        saveResumePosition()
        cleanupPlayer()
        activeFile = file
        errorMsg = ""
        triedFallback = false
        currentTime = 0
        duration = Double(file.meta?.durationMs ?? 0) / 1000.0
        bufferedTime = 0
        loopA = nil
        loopB = nil

        let isLocalPhoto = (initialItem?.isLocalPhotoAsset ?? (store.activeHost?.isLocalDevice == true && file.path.hasPrefix("ph://")))
        if isLocalPhoto {
            Task {
                if let pItem = await store.loadLocalVideoPlayerItem(for: file) {
                    attachPlayerItem(pItem, file: file)
                } else {
                    errorMsg = "Could not load video from iPhone Photos."
                }
            }
        } else if let url = initialItem?.url ?? store.streamURL(for: file) {
            startPlayer(with: url, isLocal: store.activeHost?.isLocalDevice == true)
        } else {
            errorMsg = "Could not resolve video stream URL."
        }
    }

    private func startPlayer(with targetURL: URL, isLocal: Bool) {
        let token = store.activeHost?.token ?? item.token
        let pItem: AVPlayerItem
        if isLocal || token.isEmpty {
            pItem = AVPlayerItem(url: targetURL)
        } else {
            var opts: [String: Any] = ["AVURLAssetHTTPHeaderFieldsKey": ["X-DeckVault-Token": token]]
            if !targetURL.path.hasSuffix(".m3u8") {
                if #available(iOS 17.0, *) {
                    let mime = DeckVaultPeerServer.mimeType(forFilename: activeFile.name)
                    if mime != "application/octet-stream" {
                        opts[AVURLAssetOverrideMIMETypeKey] = mime
                    }
                }
            }
            pItem = AVPlayerItem(asset: AVURLAsset(url: targetURL, options: opts))
        }
        attachPlayerItem(pItem, file: activeFile)
    }

    private func attachPlayerItem(_ pItem: AVPlayerItem, file: FileItemIOS) {
        playerItem = pItem
        let p: AVPlayer
        if let existing = player {
            existing.replaceCurrentItem(with: pItem)
            p = existing
        } else {
            p = AVPlayer(playerItem: pItem)
            player = p
        }
        p.isMuted = isMuted
        installTimeObserver(on: p)
        if prefs.autoPlayVideos {
            p.play()
            p.rate = Float(speed)
            isPlaying = true
        } else {
            isPlaying = false
        }
        attemptTag += 1
    }

    private func installTimeObserver(on p: AVPlayer) {
        if let obs = timeObserver {
            p.removeTimeObserver(obs)
            timeObserver = nil
        }
        let interval = CMTime(seconds: 0.1, preferredTimescale: 600)
        timeObserver = p.addPeriodicTimeObserver(forInterval: interval, queue: .main) { time in
            guard !isScrubbing else { return }
            let sec = time.seconds
            if sec.isFinite && sec >= 0 {
                currentTime = sec
            }
            if let itemDur = p.currentItem?.duration.seconds, itemDur.isFinite && itemDur > 0.1 {
                duration = itemDur
            }
            if let range = p.currentItem?.loadedTimeRanges.last?.timeRangeValue {
                let end = CMTimeAdd(range.start, range.duration).seconds
                if end.isFinite && end > 0 { bufferedTime = end }
            }
            isPlaying = (p.timeControlStatus == .playing || p.rate > 0.001)
            if let a = loopA, let b = loopB, b > a + 0.1, sec >= b {
                p.seek(to: CMTime(seconds: a, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
            }
        }
    }

    private func monitorPlayerItemStatus() async {
        while !Task.isCancelled {
            try? await Task.sleep(nanoseconds: 250_000_000)
            guard let pItem = playerItem else { continue }
            if pItem.status == .failed {
                if !triedFallback, let fb = store.playableFallbackURL(for: activeFile) {
                    triedFallback = true
                    startPlayer(with: fb, isLocal: false)
                } else {
                    let extra = pItem.errorLog()?.events.last?.errorComment ?? ""
                    let base = pItem.error?.localizedDescription ?? "Unable to stream this video format."
                    errorMsg = extra.isEmpty ? base : "\(base)\n\(extra)"
                }
                break
            } else if pItem.status == .readyToPlay {
                errorMsg = ""
                let dur = pItem.duration.seconds
                if dur.isFinite && dur > 0.1 {
                    duration = dur
                }
                if let hostId = store.activeHost?.hostId {
                    let saved = VideoResumeStoreIOS.load(hostId: hostId, path: activeFile.path)
                    if saved > 3 && duration > 10 && saved < duration - 5 && currentTime < 1.0 {
                        seekTo(saved)
                        flashBanner("Resumed at \(formatTime(saved))")
                    }
                }
                if prefs.autoPlayVideos {
                    player?.rate = Float(speed)
                    isPlaying = true
                }
                break
            }
        }
    }

    private func cleanupPlayer() {
        if let obs = timeObserver, let p = player {
            p.removeTimeObserver(obs)
        }
        timeObserver = nil
        player?.pause()
        player?.replaceCurrentItem(with: nil)
    }

    private func saveResumePosition() {
        guard let hostId = store.activeHost?.hostId else { return }
        VideoResumeStoreIOS.save(hostId: hostId, path: activeFile.path, seconds: currentTime, duration: duration)
    }

    private func handlePlaybackEnded() {
        if let a = loopA, let b = loopB, b > a {
            seekTo(a)
            player?.play()
            player?.rate = Float(speed)
            return
        }
        switch endBehavior {
        case .loop:
            seekTo(0)
            player?.play()
            player?.rate = Float(speed)
        case .next:
            if currentIndex < playlist.count - 1 {
                stepPlaylist(1)
            } else {
                isPlaying = false
            }
        case .pause:
            isPlaying = false
        }
    }

    private func togglePlayPause() {
        guard let p = player else { return }
        if isPlaying {
            pausePlayback()
        } else {
            if duration > 0 && currentTime >= duration - 0.25 {
                seekTo(0)
            }
            p.play()
            p.rate = Float(speed)
            isPlaying = true
            scheduleHudAutoHide()
        }
    }

    private func pausePlayback() {
        player?.pause()
        isPlaying = false
        hideHudTask?.cancel()
    }

    private func seekBy(_ delta: Double) {
        seekTo(currentTime + delta)
    }

    private func seekTo(_ sec: Double) {
        guard let p = player else { return }
        let clamped = duration > 0 ? max(0, min(duration, sec)) : max(0, sec)
        currentTime = clamped
        p.seek(to: CMTime(seconds: clamped, preferredTimescale: 600), toleranceBefore: .zero, toleranceAfter: .zero)
    }

    private func stepFrames(_ count: Int) {
        pausePlayback()
        let fps = max(15.0, min(120.0, activeFile.meta?.fps ?? 30.0))
        seekBy(Double(count) / fps)
        flashGesture(count > 0 ? "+1f" : "-1f")
    }

    private func stepPlaylist(_ delta: Int) {
        let nextIdx = currentIndex + delta
        guard nextIdx >= 0 && nextIdx < playlist.count else { return }
        currentIndex = nextIdx
        loadVideo(file: playlist[nextIdx])
        flashBanner("\(nextIdx + 1)/\(playlist.count): \(playlist[nextIdx].name)")
    }

    private func cycleABLoop() {
        if loopA == nil {
            loopA = currentTime
            flashBanner("Loop A set at \(formatTime(currentTime))")
        } else if loopB == nil {
            let a = loopA ?? 0
            if currentTime > a + 0.2 {
                loopB = currentTime
                flashBanner("Looping \(formatTime(a)) → \(formatTime(currentTime))")
            } else {
                loopA = nil
                flashBanner("Loop B must be after A — cleared")
            }
        } else {
            loopA = nil
            loopB = nil
            flashBanner("A–B Loop cleared")
        }
    }

    private func captureSnapshot() async {
        guard let asset = playerItem?.asset else {
            flashBanner("Video not ready yet")
            return
        }
        let gen = AVAssetImageGenerator(asset: asset)
        gen.appliesPreferredTrackTransform = true
        gen.requestedTimeToleranceBefore = .zero
        gen.requestedTimeToleranceAfter = .zero
        do {
            let cgImg = try gen.copyCGImage(at: CMTime(seconds: currentTime, preferredTimescale: 600), actualTime: nil)
            let uiImg = UIImage(cgImage: cgImg)
            try await PHPhotoLibrary.shared().performChanges {
                PHAssetChangeRequest.creationRequestForAsset(from: uiImg)
            }
            flashBanner("Saved snapshot to iPhone Photos!")
        } catch {
            flashBanner("Snapshot failed: \(error.localizedDescription)")
        }
    }

    private func scheduleHudAutoHide() {
        hideHudTask?.cancel()
        guard showHud && !showColorPanel else { return }
        hideHudTask = Task {
            try? await Task.sleep(nanoseconds: 3_500_000_000)
            guard !Task.isCancelled else { return }
            if isPlaying && !isScrubbing {
                withAnimation(.easeOut(duration: 0.22)) {
                    showHud = false
                }
            }
        }
    }

    private func flashGesture(_ txt: String) {
        gestureHudText = txt
        Task {
            try? await Task.sleep(nanoseconds: 700_000_000)
            if gestureHudText == txt {
                withAnimation(.easeOut(duration: 0.2)) {
                    gestureHudText = ""
                }
            }
        }
    }

    private func flashBanner(_ txt: String) {
        statusBannerText = txt
        statusBannerTask?.cancel()
        statusBannerTask = Task {
            try? await Task.sleep(nanoseconds: 2_200_000_000)
            if statusBannerText == txt {
                withAnimation(.easeOut(duration: 0.2)) {
                    statusBannerText = ""
                }
            }
        }
    }

    private func formatTime(_ sec: Double) -> String {
        guard sec.isFinite && sec >= 0 else { return "0:00" }
        let total = Int(sec)
        let h = total / 3600
        let m = (total % 3600) / 60
        let s = total % 60
        if h > 0 {
            return String(format: "%d:%02d:%02d", h, m, s)
        }
        return String(format: "%d:%02d", m, s)
    }
}
