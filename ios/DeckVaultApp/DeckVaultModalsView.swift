import AVFoundation
import AVKit
import PDFKit
import SwiftUI
import UniformTypeIdentifiers

struct AllDrivesTabView: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @State private var showPairSheet = false
    @State private var showMountFolderPicker = false

    private var allDrives: [DriveInfoIOS] {
        store.allSnapshots.filter { $0.online }.flatMap { $0.drives }
    }
    private var totalCapacity: Int64 {
        allDrives.reduce(0) { $0 + max(0, $1.totalBytes) }
    }
    private var totalFree: Int64 {
        allDrives.reduce(0) { $0 + max(0, $1.freeBytes) }
    }
    private var totalUsed: Int64 {
        max(0, totalCapacity - totalFree)
    }
    private var onlineCount: Int {
        store.allSnapshots.filter { $0.online }.count
    }

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            ScrollView {
                LazyVStack(spacing: 12) {
                    if totalCapacity > 0 {
                        VStack(alignment: .leading, spacing: 8) {
                            HStack {
                                Text("Combined Connected Storage")
                                    .font(.subheadline.weight(.bold))
                                    .foregroundStyle(theme.textPrimary)
                                Spacer()
                                Text("\(DeckVaultFormatters.formatBytes(totalFree)) Available")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(theme.primary)
                            }
                            let usedFrac = min(1.0, max(0.0, Double(totalUsed) / Double(totalCapacity)))
                            ProgressView(value: usedFrac)
                                .tint(theme.primary)
                            Text("\(DeckVaultFormatters.formatBytes(totalUsed)) used • \(DeckVaultFormatters.formatBytes(totalCapacity)) total across \(allDrives.count) volume(s)")
                                .font(.caption2)
                                .foregroundStyle(theme.textSecondary)
                        }
                        .padding(16)
                        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 18))
                        .overlay(RoundedRectangle(cornerRadius: 18).stroke(theme.hairlineBorder, lineWidth: 1))
                    }

                    if let peer = store.peerServer {
                        IPhoneStorageBreakdownCard(
                            peer: peer,
                            store: store,
                            theme: theme,
                            showMountFolderPicker: $showMountFolderPicker
                        )
                    }

                    ForEach(store.allSnapshots) { snap in
                        deviceSnapshotCard(snap, theme: theme)
                    }
                }
                .padding(.horizontal, 14)
                .padding(.vertical, 12)
            }
            .background(theme.background.ignoresSafeArea())
            .refreshable {
                await store.refreshAllDrives()
            }
            .navigationTitle("All Devices & Drives")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Text("\(onlineCount)/\(store.allSnapshots.count) online")
                        .font(.caption)
                        .foregroundStyle(theme.textSecondary)
                }
                ToolbarItemGroup(placement: .topBarTrailing) {
                    Button {
                        showPairSheet = true
                    } label: {
                        Image(systemName: "plus")
                    }
                    Button {
                        Task { await store.refreshAllDrives() }
                    } label: {
                        if store.isRefreshingAllDrives {
                            ProgressView()
                        } else {
                            Image(systemName: "arrow.clockwise")
                        }
                    }
                }
            }
            .onAppear {
                Task { await store.refreshAllDrives() }
            }
            .sheet(isPresented: $showPairSheet) {
                PairDeviceSheet(store: store)
            }
            .fileImporter(isPresented: $showMountFolderPicker, allowedContentTypes: [.folder]) { result in
                if case .success(let url) = result {
                    if store.peerServer?.addMountedFolder(url: url) == true {
                        store.showToast("Mounted \(url.lastPathComponent)")
                        Task { await store.refreshAllDrives() }
                    } else {
                        store.showToast("Could not mount folder")
                    }
                }
            }
        }
    }

    private func deviceSnapshotCard(_ snap: DriveSnapshotIOS, theme: DeckThemeTokens) -> some View {
        let isActive = snap.host?.hostId != nil && snap.host?.hostId == store.activeHost?.hostId
        return VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 10) {
                ZStack {
                    RoundedRectangle(cornerRadius: 12)
                        .fill(snap.online ? theme.primaryContainer : theme.elevatedSurface)
                        .frame(width: 40, height: 40)
                    Image(systemName: snap.host?.deviceSymbolName ?? "desktopcomputer")
                        .foregroundStyle(snap.online ? theme.onPrimaryContainer : theme.textSecondary)
                }

                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 6) {
                        Text(snap.hostName)
                            .font(.subheadline.weight(.bold))
                            .foregroundStyle(theme.textPrimary)
                            .lineLimit(1)
                        if snap.isLocalDevice {
                            Text("This iPhone")
                                .font(.caption2.weight(.semibold))
                                .foregroundStyle(theme.onTertiaryContainer)
                                .padding(.horizontal, 7)
                                .padding(.vertical, 2)
                                .background(theme.tertiaryContainer, in: Capsule())
                        }
                    }
                    Text("\(snap.os)\(snap.host != nil && !snap.isLocalDevice ? " • \(snap.host!.ip):\(snap.host!.port)" : "")")
                        .font(.caption2)
                        .foregroundStyle(theme.textSecondary)
                        .lineLimit(1)
                }

                Spacer()

                Image(systemName: snap.online ? "checkmark.circle.fill" : "exclamationmark.circle.fill")
                    .foregroundStyle(snap.online ? theme.successMuted : theme.dangerMuted)
            }

            if !snap.online {
                Text(snap.error ?? "Offline or unreachable on current Wi-Fi")
                    .font(.caption)
                    .foregroundStyle(theme.dangerMuted)
            } else {
                Divider().overlay(theme.hairlineBorder)

                ForEach(snap.drives) { dr in
                    let total = max(Int64(1), dr.totalBytes)
                    let used = max(Int64(0), dr.totalBytes - dr.freeBytes)
                    let usedPct = min(1.0, max(0.0, Double(used) / Double(total)))
                    let barColor: Color = usedPct > 0.90 ? theme.dangerMuted : (usedPct > 0.78 ? theme.warningMuted : theme.primary)

                    Button {
                        store.openDriveFromDashboard(snapshot: snap, path: dr.path)
                    } label: {
                        VStack(alignment: .leading, spacing: 6) {
                            HStack {
                                Text("\(dr.name) (\(dr.path))")
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(theme.textPrimary)
                                    .lineLimit(1)
                                Spacer()
                                Text("\(DeckVaultFormatters.formatBytes(dr.freeBytes)) free / \(DeckVaultFormatters.formatBytes(dr.totalBytes))")
                                    .font(.caption2.weight(.semibold))
                                    .foregroundStyle(theme.primary)
                            }
                            ProgressView(value: usedPct)
                                .tint(barColor)
                            HStack {
                                Text("Used: \(DeckVaultFormatters.formatBytes(used)) (\(Int(usedPct * 100))%)")
                                Spacer()
                                Text("Tap to open")
                            }
                            .font(.caption2)
                            .foregroundStyle(theme.textSecondary)
                        }
                        .padding(11)
                        .background(theme.panelSurface, in: RoundedRectangle(cornerRadius: 13))
                        .overlay(RoundedRectangle(cornerRadius: 13).stroke(theme.hairlineBorder, lineWidth: 1))
                    }
                }

                if !snap.quickFolders.isEmpty {
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 6) {
                            ForEach(snap.quickFolders.prefix(6)) { qf in
                                Button {
                                    store.openDriveFromDashboard(snapshot: snap, path: qf.path)
                                } label: {
                                    Label(qf.name, systemImage: "folder")
                                        .font(.caption2.weight(.semibold))
                                        .foregroundStyle(theme.textPrimary)
                                        .padding(.horizontal, 10)
                                        .padding(.vertical, 6)
                                        .background(theme.elevatedSurface, in: Capsule())
                                        .overlay(Capsule().stroke(theme.hairlineBorder, lineWidth: 1))
                                }
                            }
                        }
                    }
                }
            }
        }
        .padding(15)
        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 18))
        .overlay(RoundedRectangle(cornerRadius: 18).stroke(isActive ? theme.primary.opacity(0.75) : theme.hairlineBorder, lineWidth: isActive ? 1.5 : 1))
    }
}

struct ShareTabView: View {
    @ObservedObject var peerServer: DeckVaultPeerServer
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @State private var deviceNameDraft = ""

    private var photosStatusText: String {
        switch peerServer.photosStatus {
        case .authorized:
            return "Full Access (\(peerServer.totalVideosCount) videos, \(peerServer.totalPhotosCount) photos)"
        case .limited:
            return "Limited Access (\(peerServer.totalVideosCount) videos visible)"
        default:
            return "Not Granted"
        }
    }

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            List {
                Section {
                    HStack {
                        TextField("iPhone Name", text: $deviceNameDraft)
                        Button("Save") {
                            peerServer.setDeviceName(deviceNameDraft)
                            deviceNameDraft = peerServer.deviceName
                            store.ensureLocalDeviceHost()
                            store.showToast("Saved device name: \(peerServer.deviceName)")
                        }
                        .fontWeight(.semibold)
                        .foregroundStyle(theme.primary)
                    }
                    LabeledContent("Detected Model", value: peerServer.detectedModelName)
                } header: {
                    Text("Device Identity")
                } footer: {
                    Text("Shown to your PC, Fold, and Tab so you can tell your iPhones apart.")
                }

                Section {
                    LabeledContent("Status", value: peerServer.isRunning ? "Online (:48720)" : "Starting...")
                    LabeledContent("LAN IP", value: peerServer.ips.first ?? "Wi-Fi IP unavailable")
                    LabeledContent("6-Digit PIN", value: peerServer.pin)
                    Button("Generate New PIN") {
                        peerServer.rotatePin()
                    }
                    .foregroundStyle(theme.primary)
                    Toggle("Keep Screen Awake While Sharing", isOn: $prefs.keepAwake)
                        .onChange(of: prefs.keepAwake) { val in
                            UIApplication.shared.isIdleTimerDisabled = val
                        }
                } header: {
                    Text("Share This iPhone With PC, Fold & Tab")
                } footer: {
                    Text("Your paired devices stay saved permanently. Keep DeckVault open on screen when browsing your iPhone from your PC.")
                }

                let pcHosts = store.savedHosts.filter { !$0.isLocalDevice && $0.os.lowercased() == "windows" }
                if !pcHosts.isEmpty {
                    Section("One-Tap Add iPhone to PC") {
                        ForEach(pcHosts) { host in
                            Button {
                                Task {
                                    await store.registerThisIPhoneOnHost(
                                        host,
                                        iphoneIP: peerServer.ips.first ?? "",
                                        iphonePin: peerServer.pin,
                                        deviceName: peerServer.deviceName
                                    )
                                }
                            } label: {
                                Label("Add \(peerServer.deviceName) to \(host.name)", systemImage: "desktopcomputer.and.arrow.down")
                                    .foregroundStyle(theme.primary)
                            }
                        }
                    }
                }

                Section {
                    LabeledContent("Photos Library", value: photosStatusText)
                    if peerServer.photosStatus == .limited {
                        Button("Open Settings → Allow Full Access") {
                            if let url = URL(string: UIApplication.openSettingsURLString) {
                                UIApplication.shared.open(url)
                            }
                        }
                        .foregroundStyle(theme.warningMuted)
                    } else if !peerServer.photosAuthorized {
                        Button("Grant Photos Access") {
                            peerServer.requestPhotosPermission()
                        }
                        .foregroundStyle(theme.primary)
                    }
                } header: {
                    Text("Permissions")
                } footer: {
                    if peerServer.photosStatus == .limited {
                        Text("iOS is currently hiding some photos and videos. Open Settings → Photos → Full Access so every video appears.")
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .background(theme.background.ignoresSafeArea())
            .navigationTitle("iPhone Server")
            .onAppear {
                UIApplication.shared.isIdleTimerDisabled = prefs.keepAwake
                deviceNameDraft = peerServer.deviceName
                peerServer.refreshPhotosStats()
            }
        }
    }
}

struct TransferDestinationSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss

    @State private var targetHost: SavedHostIOS?
    @State private var drives: [DriveInfoIOS] = []
    @State private var quickFolders: [QuickFolderIOS] = []
    @State private var folders: [FolderItemIOS] = []
    @State private var destPath: String = ""
    @State private var parentPath: String = ""
    @State private var moveMode = true
    @State private var isLoading = false
    @State private var showNewFolderAlert = false
    @State private var newFolderName = ""

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            VStack(spacing: 0) {
                VStack(alignment: .leading, spacing: 10) {
                    Picker("Action", selection: $moveMode) {
                        Text("Move (transfer & remove)").tag(true)
                        Text("Copy").tag(false)
                    }
                    .pickerStyle(.segmented)

                    Text("Destination Device")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(theme.textSecondary)

                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(store.savedHosts) { h in
                                let sel = targetHost?.hostId == h.hostId
                                Button {
                                    targetHost = h
                                    Task { await loadDest(host: h, path: nil) }
                                } label: {
                                    HStack(spacing: 5) {
                                        Image(systemName: h.deviceSymbolName)
                                            .font(.caption)
                                        Text(h.isLocalDevice ? "This iPhone" : (h.hostId == store.activeHost?.hostId ? "\(h.name) (Same)" : h.name))
                                            .font(.caption.weight(.semibold))
                                            .lineLimit(1)
                                    }
                                    .padding(.horizontal, 11)
                                    .padding(.vertical, 7)
                                    .background(sel ? theme.primaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                                    .overlay(RoundedRectangle(cornerRadius: 11).stroke(sel ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                                    .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textPrimary)
                                }
                            }
                        }
                    }

                    if !drives.isEmpty || !quickFolders.isEmpty {
                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack(spacing: 6) {
                                ForEach(drives) { dr in
                                    let active = destPath.lowercased().hasPrefix(dr.path.lowercased())
                                    Button {
                                        if let h = targetHost { Task { await loadDest(host: h, path: dr.path) } }
                                    } label: {
                                        HStack(spacing: 4) {
                                            Image(systemName: "internaldrive")
                                                .font(.caption2)
                                            Text(dr.name)
                                            Text("\(DeckVaultFormatters.formatBytes(dr.freeBytes)) free")
                                                .foregroundStyle(theme.textSecondary)
                                        }
                                        .font(.caption2.weight(.semibold))
                                        .padding(.horizontal, 9)
                                        .padding(.vertical, 6)
                                        .background(active ? theme.primaryContainer.opacity(0.65) : theme.cardSurface, in: RoundedRectangle(cornerRadius: 9))
                                        .overlay(RoundedRectangle(cornerRadius: 9).stroke(active ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                                        .foregroundStyle(theme.textPrimary)
                                    }
                                }
                                ForEach(quickFolders) { qf in
                                    let active = destPath.caseInsensitiveCompare(qf.path) == .orderedSame
                                    Button {
                                        if let h = targetHost { Task { await loadDest(host: h, path: qf.path) } }
                                    } label: {
                                        Text(qf.name)
                                            .font(.caption2.weight(.semibold))
                                            .padding(.horizontal, 9)
                                            .padding(.vertical, 6)
                                            .background(active ? theme.secondaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 9))
                                            .overlay(RoundedRectangle(cornerRadius: 9).stroke(theme.hairlineBorder, lineWidth: 1))
                                            .foregroundStyle(active ? theme.onSecondaryContainer : theme.textPrimary)
                                    }
                                }
                            }
                        }
                    }

                    HStack(spacing: 8) {
                        Button {
                            if let h = targetHost, !parentPath.isEmpty {
                                Task { await loadDest(host: h, path: parentPath) }
                            }
                        } label: {
                            Image(systemName: "arrow.up")
                                .font(.caption.weight(.bold))
                                .padding(7)
                                .background(theme.elevatedSurface, in: Circle())
                        }
                        .disabled(parentPath.isEmpty)
                        .foregroundStyle(parentPath.isEmpty ? theme.textSecondary.opacity(0.35) : theme.primary)

                        Text(destPath.isEmpty ? "Pick a folder" : destPath)
                            .font(.caption)
                            .foregroundStyle(theme.textPrimary)
                            .lineLimit(1)
                            .truncationMode(.head)

                        Spacer()

                        if !destPath.hasPrefix("/Photos Library") {
                            Button {
                                showNewFolderAlert = true
                            } label: {
                                Image(systemName: "folder.badge.plus")
                                    .font(.subheadline)
                                    .foregroundStyle(theme.primary)
                            }
                            .disabled(destPath.isEmpty)
                        }
                    }
                    .padding(.horizontal, 10)
                    .padding(.vertical, 7)
                    .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                    .overlay(RoundedRectangle(cornerRadius: 11).stroke(theme.hairlineBorder, lineWidth: 1))
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 12)
                .background(theme.panelSurface)

                Divider().overlay(theme.hairlineBorder)

                if isLoading {
                    Spacer()
                    ProgressView()
                        .tint(theme.primary)
                    Spacer()
                } else if destPath.hasPrefix("/Photos Library") && targetHost?.isLocalDevice == true {
                    VStack(spacing: 10) {
                        Spacer()
                        Image(systemName: "photo.on.rectangle.angled")
                            .font(.system(size: 36))
                            .foregroundStyle(theme.primary)
                        Text("Save to iPhone Photos Library")
                            .font(.headline)
                            .foregroundStyle(theme.textPrimary)
                        Text("Videos and photos will be saved straight to your iPhone Camera Roll (and automatically converted if needed).")
                            .font(.caption)
                            .foregroundStyle(theme.textSecondary)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 28)
                        Spacer()
                    }
                } else if folders.isEmpty {
                    VStack(spacing: 8) {
                        Spacer()
                        Text("No subfolders here")
                            .font(.subheadline.weight(.semibold))
                            .foregroundStyle(theme.textPrimary)
                        Text("Tap \(moveMode ? "Move Here" : "Copy Here") below to place files in this folder.")
                            .font(.caption)
                            .foregroundStyle(theme.textSecondary)
                        Spacer()
                    }
                } else {
                    List {
                        ForEach(folders) { f in
                            Button {
                                if let h = targetHost { Task { await loadDest(host: h, path: f.path) } }
                            } label: {
                                HStack {
                                    Image(systemName: "folder.fill")
                                        .foregroundStyle(theme.primary)
                                    Text(f.name)
                                        .foregroundStyle(theme.textPrimary)
                                        .lineLimit(1)
                                    Spacer()
                                    if f.sizeBytes >= 0 {
                                        Text(DeckVaultFormatters.formatBytes(f.sizeBytes))
                                            .font(.caption)
                                            .foregroundStyle(theme.textSecondary)
                                    }
                                    Image(systemName: "chevron.right")
                                        .font(.caption2)
                                        .foregroundStyle(theme.textSecondary)
                                }
                            }
                            .listRowBackground(theme.cardSurface)
                        }
                    }
                    .scrollContentBackground(.hidden)
                }
            }
            .background(theme.background.ignoresSafeArea())
            .navigationTitle("\(moveMode ? "Move" : "Copy") \(store.selectedPaths.count) File(s)")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button(moveMode ? "Move Here" : "Copy Here") {
                        guard let h = targetHost, !destPath.isEmpty else { return }
                        let paths = Array(store.selectedPaths)
                        let doMove = moveMode
                        let dest = destPath
                        dismiss()
                        Task { await store.transferFiles(paths: paths, toHost: h, destinationDir: dest, move: doMove) }
                    }
                    .disabled(targetHost == nil || destPath.isEmpty || isLoading)
                    .fontWeight(.bold)
                }
            }
            .alert("New Subfolder", isPresented: $showNewFolderAlert) {
                TextField("Folder name", text: $newFolderName)
                Button("Create") {
                    let name = newFolderName
                    newFolderName = ""
                    if let h = targetHost, !destPath.isEmpty {
                        Task {
                            if let created = try? await store.createFolderOnHost(host: h, parentDir: destPath, name: name) {
                                await loadDest(host: h, path: created)
                            }
                        }
                    }
                }
                Button("Cancel", role: .cancel) { newFolderName = "" }
            }
            .onAppear {
                let initial = store.activeHost ?? store.savedHosts.first
                targetHost = initial
                if let h = initial {
                    Task { await loadDest(host: h, path: h.hostId == store.activeHost?.hostId ? store.currentPath : nil) }
                }
            }
        }
        .preferredColorScheme(.dark)
    }

    private func loadDest(host: SavedHostIOS, path: String?) async {
        isLoading = true
        let res = await store.fetchRootsAndFolders(host: host, path: path)
        drives = res.drives
        quickFolders = res.quickFolders
        folders = res.folders
        destPath = res.currentPath
        parentPath = res.parentPath
        isLoading = false
    }
}

struct QuickCustomizeSheet: View {
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss
    let onOpenAllSettings: () -> Void

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            List {
                Section("Grid & Card Layout") {
                    VStack(alignment: .leading, spacing: 6) {
                        Text("Gallery Columns: \(prefs.gridColumns <= 0 ? "Auto" : "\(prefs.gridColumns)")")
                            .font(.subheadline.weight(.semibold))
                        Slider(
                            value: Binding(
                                get: { Double(prefs.gridColumns) },
                                set: { prefs.gridColumns = Int($0.rounded()) }
                            ),
                            in: 0...6,
                            step: 1
                        )
                        .tint(theme.primary)
                    }

                    VStack(alignment: .leading, spacing: 8) {
                        Text("Thumbnail Aspect Ratio")
                            .font(.subheadline.weight(.semibold))
                        HStack(spacing: 8) {
                            ForEach(CardAspectIOS.allCases) { aspect in
                                let sel = prefs.cardAspect == aspect
                                Button(aspect.label) {
                                    prefs.cardAspect = aspect
                                }
                                .font(.caption.weight(.semibold))
                                .padding(.horizontal, 12)
                                .padding(.vertical, 7)
                                .background(sel ? theme.primaryContainer : theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 10))
                                .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textSecondary)
                            }
                        }
                    }
                    .padding(.vertical, 4)
                }

                Section("Theme & Surface") {
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(AccentPaletteIOS.allCases) { palette in
                                let sel = prefs.accentPalette == palette
                                Button {
                                    prefs.accentPalette = palette
                                } label: {
                                    HStack(spacing: 6) {
                                        Circle()
                                            .fill(palette.swatchColor)
                                            .frame(width: 12, height: 12)
                                        Text(palette.label)
                                            .font(.caption.weight(.semibold))
                                    }
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 7)
                                    .background(sel ? theme.primaryContainer : theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 10))
                                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(sel ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                                    .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textPrimary)
                                }
                                .buttonStyle(.plain)
                            }
                        }
                    }

                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(ThemeSurfaceStyleIOS.allCases) { style in
                                let sel = prefs.surfaceStyle == style
                                Button(style.label) {
                                    prefs.surfaceStyle = style
                                }
                                .buttonStyle(.plain)
                                .font(.caption.weight(.semibold))
                                .padding(.horizontal, 10)
                                .padding(.vertical, 7)
                                .background(sel ? theme.primaryContainer : theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 10))
                                .overlay(RoundedRectangle(cornerRadius: 10).stroke(sel ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                                .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textSecondary)
                            }
                        }
                    }
                }

                Section("Card Details") {
                    Toggle("Compact List Rows", isOn: $prefs.compactListMode)
                    Toggle("Show File Size Badge", isOn: $prefs.showFileSize)
                    Toggle("Show Duration & Resolution", isOn: Binding(
                        get: { prefs.showDuration },
                        set: { v in
                            prefs.showDuration = v
                            prefs.showResolutionBadge = v
                        }
                    ))
                    Toggle("Show Filenames Under Cards", isOn: $prefs.showFileName)
                    Toggle("Show Modified Date", isOn: $prefs.showModifiedDate)
                }
            }
            .scrollContentBackground(.hidden)
            .background(theme.background.ignoresSafeArea())
            .navigationTitle("Quick Customize")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("All Settings") {
                        onOpenAllSettings()
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
        }
        .preferredColorScheme(.dark)
    }
}

struct SettingsSheetView: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss
    let onOpenPairSheet: () -> Void
    @State private var cacheBytes: Int64 = 0

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            List {
                Section("Appearance & Theme") {
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 10) {
                            ForEach(AccentPaletteIOS.allCases) { palette in
                                let sel = prefs.accentPalette == palette
                                Button {
                                    prefs.accentPalette = palette
                                } label: {
                                    VStack(alignment: .leading, spacing: 8) {
                                        HStack {
                                            Circle()
                                                .fill(palette.swatchColor)
                                                .frame(width: 14, height: 14)
                                            Spacer()
                                            if sel {
                                                Image(systemName: "checkmark")
                                                    .font(.caption2.weight(.bold))
                                                    .foregroundStyle(palette.swatchColor)
                                            }
                                        }
                                        .padding(8)
                                        .background(palette.swatchBg, in: RoundedRectangle(cornerRadius: 8))

                                        Text(palette.label)
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(sel ? theme.textPrimary : theme.textSecondary)
                                            .lineLimit(1)
                                    }
                                    .frame(width: 104)
                                    .padding(8)
                                    .background(sel ? theme.primaryContainer.opacity(0.55) : theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 13))
                                    .overlay(RoundedRectangle(cornerRadius: 13).stroke(sel ? theme.primary : theme.hairlineBorder, lineWidth: sel ? 1.5 : 1))
                                }
                                .buttonStyle(.plain)
                            }
                        }
                        .padding(.vertical, 4)
                    }

                    VStack(alignment: .leading, spacing: 6) {
                        Text("Dark Surface Style")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(theme.textSecondary)
                        ScrollView(.horizontal, showsIndicators: false) {
                            HStack(spacing: 8) {
                                ForEach(ThemeSurfaceStyleIOS.allCases) { style in
                                    let sel = prefs.surfaceStyle == style
                                    Button(style.label) {
                                        prefs.surfaceStyle = style
                                    }
                                    .buttonStyle(.plain)
                                    .font(.caption.weight(.semibold))
                                    .padding(.horizontal, 10)
                                    .padding(.vertical, 7)
                                    .background(sel ? theme.primaryContainer : theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 10))
                                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(sel ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                                    .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textSecondary)
                                }
                            }
                        }
                        Text(prefs.surfaceStyle.subtitle)
                            .font(.caption2)
                            .foregroundStyle(theme.textSecondary)
                    }

                    VStack(alignment: .leading, spacing: 6) {
                        HStack {
                            Text("Hue Shift (\(Int(prefs.hueShift))°)")
                                .font(.caption)
                                .foregroundStyle(theme.textPrimary)
                            Spacer()
                            Button("Reset") {
                                prefs.hueShift = 0
                                prefs.satBoost = 100
                                prefs.shadeShift = 0
                            }
                            .buttonStyle(.plain)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(theme.primary)
                        }
                        Slider(value: $prefs.hueShift, in: -180...180, step: 2)
                        Text("Color Vibrancy (\(Int(prefs.satBoost))%)")
                            .font(.caption)
                            .foregroundStyle(theme.textPrimary)
                        Slider(value: $prefs.satBoost, in: 50...150, step: 2)
                        Text("Surface Shade (\(Int(prefs.shadeShift)))")
                            .font(.caption)
                            .foregroundStyle(theme.textPrimary)
                        Slider(value: $prefs.shadeShift, in: -20...25, step: 1)
                    }
                }

                Section("Ambient Weather & Particles") {
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 8) {
                            ForEach(AmbientEffectIOS.allCases) { eff in
                                let sel = prefs.ambientEffect == eff
                                Button(eff.label) {
                                    prefs.ambientEffect = eff
                                }
                                .buttonStyle(.plain)
                                .font(.caption.weight(.semibold))
                                .padding(.horizontal, 10)
                                .padding(.vertical, 7)
                                .background(sel ? theme.primaryContainer : theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 10))
                                .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textSecondary)
                            }
                        }
                    }
                    Text("Density (\(Int(prefs.ambientDensity))%)").font(.caption)
                    Slider(value: $prefs.ambientDensity, in: 20...160, step: 5)
                    Text("Speed (\(Int(prefs.ambientSpeed))%)").font(.caption)
                    Slider(value: $prefs.ambientSpeed, in: 30...220, step: 5)
                    Text("Opacity (\(Int(prefs.ambientOpacity))%)").font(.caption)
                    Slider(value: $prefs.ambientOpacity, in: 15...100, step: 5)
                    Toggle("Tint Particles with Theme Accent", isOn: $prefs.ambientTint)
                }

                Section("Folders & Navigation") {
                    Toggle("Drive Space Strips", isOn: $prefs.showDriveGauges)
                    Toggle("Quick Folders Strip", isOn: $prefs.showQuickFolders)
                    Toggle("Show Subfolder Item Counts", isOn: $prefs.showSubfolderCounts)
                    Toggle("Keep Folders Sheet Open on Tap", isOn: $prefs.keepDrawerOpenOnNavigate)
                }

                Section("Gallery & List") {
                    Picker("Default View", selection: $prefs.viewMode) {
                        Text("Gallery").tag("grid")
                        Text("List").tag("list")
                    }
                    .pickerStyle(.segmented)

                    VStack(alignment: .leading, spacing: 4) {
                        Text("Gallery Columns: \(prefs.gridColumns <= 0 ? "Auto (Adaptive)" : "\(prefs.gridColumns) Columns")")
                            .font(.subheadline)
                        Slider(
                            value: Binding(
                                get: { Double(prefs.gridColumns) },
                                set: { prefs.gridColumns = Int($0.rounded()) }
                            ),
                            in: 0...6,
                            step: 1
                        )
                        .tint(theme.primary)
                    }

                    Picker("Thumbnail Aspect", selection: $prefs.cardAspect) {
                        ForEach(CardAspectIOS.allCases) { a in
                            Text(a.label).tag(a)
                        }
                    }

                    Toggle("Compact List Rows", isOn: $prefs.compactListMode)
                    Toggle("Show File Size Badge", isOn: $prefs.showFileSize)
                    Toggle("Show Duration & Resolution", isOn: Binding(
                        get: { prefs.showDuration },
                        set: { v in
                            prefs.showDuration = v
                            prefs.showResolutionBadge = v
                        }
                    ))
                    Toggle("Show Filenames & Modified Date", isOn: Binding(
                        get: { prefs.showFileName },
                        set: { v in
                            prefs.showFileName = v
                            prefs.showModifiedDate = v
                        }
                    ))
                }

                Section("Video Player & Transfers") {
                    Toggle("Auto-Play Videos on Open", isOn: $prefs.autoPlayVideos)
                    Picker("Default Speed", selection: $prefs.defaultPlaybackSpeed) {
                        ForEach([0.5, 1.0, 1.25, 1.5, 2.0], id: \.self) { spd in
                            Text(spd == 1.0 ? "1x" : "\(String(format: "%.2g", spd))x").tag(spd)
                        }
                    }
                    Picker("Skip / Seek Step", selection: $prefs.seekStepSeconds) {
                        ForEach([5, 10, 15, 30], id: \.self) { sec in
                            Text("\(sec)s").tag(sec)
                        }
                    }
                    Toggle("Send Deleted / Moved Files to Recycle Bin", isOn: $prefs.recycleByDefault)
                    Toggle("Keep Screen Awake", isOn: $prefs.keepAwake)
                        .onChange(of: prefs.keepAwake) { val in
                            UIApplication.shared.isIdleTimerDisabled = val
                        }
                }

                Section("Devices & Cache") {
                    Button {
                        onOpenPairSheet()
                    } label: {
                        Label("Manage Paired Devices", systemImage: "desktopcomputer")
                    }
                    Button {
                        Task { await store.rescanDisks() }
                    } label: {
                        Label("Rescan Drives on Active Host", systemImage: "arrow.clockwise")
                    }
                    HStack {
                        VStack(alignment: .leading) {
                            Text("Local Thumbnail Cache")
                            Text("Used \(DeckVaultFormatters.formatBytes(cacheBytes))")
                                .font(.caption2)
                                .foregroundStyle(theme.textSecondary)
                        }
                        Spacer()
                        Button("Clear Cache") {
                            ThumbnailCacheIOS.shared.clearCache()
                            cacheBytes = ThumbnailCacheIOS.shared.cacheSizeBytes()
                            store.showToast("Cleared thumbnail cache")
                        }
                        .foregroundStyle(theme.primary)
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .background(theme.background.ignoresSafeArea())
            .navigationTitle("Settings")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
            .onAppear {
                cacheBytes = ThumbnailCacheIOS.shared.cacheSizeBytes()
            }
        }
        .preferredColorScheme(.dark)
    }
}

struct PairDeviceSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss

    @State private var pinInput = ""
    @State private var ipInput = ""
    @State private var isConnecting = false
    @State private var showManualIP = false

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            List {
                if !store.savedHosts.isEmpty {
                    Section("Paired Devices (Tap to Switch)") {
                        ForEach(store.savedHosts) { h in
                            let active = h.hostId == store.activeHost?.hostId
                            HStack {
                                Button {
                                    store.selectHost(h)
                                    dismiss()
                                } label: {
                                    HStack(spacing: 10) {
                                        Image(systemName: h.deviceSymbolName)
                                            .foregroundStyle(theme.primary)
                                        VStack(alignment: .leading, spacing: 2) {
                                            Text(h.isLocalDevice ? "This iPhone" : h.name)
                                                .font(.subheadline.weight(.semibold))
                                                .foregroundStyle(theme.textPrimary)
                                            Text(h.isLocalDevice ? "iOS • Local Photos & Files" : "\(h.os) • \(h.ip):\(h.port)")
                                                .font(.caption2)
                                                .foregroundStyle(theme.textSecondary)
                                        }
                                        Spacer()
                                        if active {
                                            Image(systemName: "checkmark.circle.fill")
                                                .foregroundStyle(theme.primary)
                                        }
                                    }
                                }
                                if !h.isLocalDevice {
                                    Button(role: .destructive) {
                                        store.removeHost(h)
                                    } label: {
                                        Image(systemName: "trash")
                                            .foregroundStyle(theme.dangerMuted)
                                    }
                                    .buttonStyle(.borderless)
                                }
                            }
                        }
                    }
                }

                Section {
                    TextField("6-Digit PIN (e.g. 287644)", text: $pinInput)
                        .keyboardType(.numberPad)
                    Button {
                        isConnecting = true
                        Task {
                            let ok = await store.pairWithPinOnly(pin: pinInput)
                            isConnecting = false
                            if ok { dismiss() }
                        }
                    } label: {
                        HStack {
                            if isConnecting {
                                ProgressView()
                                    .padding(.trailing, 4)
                            }
                            Text(isConnecting ? "Finding & Syncing Devices..." : "Auto-Find & Connect (PIN Only)")
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(theme.primary)
                    .disabled(isConnecting || pinInput.trimmingCharacters(in: .whitespaces).count < 6)
                } header: {
                    Text("Quick Connect (No IP Needed)")
                } footer: {
                    Text("Finds your PC on Wi-Fi automatically and syncs your paired Fold, Tab, and Laptop.")
                }

                Section {
                    if store.isScanningLAN {
                        HStack {
                            ProgressView()
                            Text("Scanning Wi-Fi for DeckVault devices...")
                                .font(.caption)
                                .foregroundStyle(theme.textSecondary)
                        }
                    } else if store.discoveredDevices.isEmpty {
                        Text("No devices found yet. Tap Scan Wi-Fi.")
                            .font(.caption)
                            .foregroundStyle(theme.textSecondary)
                    } else {
                        ForEach(store.discoveredDevices) { dev in
                            Button {
                                ipInput = dev.primaryIP
                                showManualIP = true
                            } label: {
                                HStack {
                                    VStack(alignment: .leading, spacing: 2) {
                                        Text(dev.deviceName)
                                            .font(.subheadline.weight(.semibold))
                                        Text("\(dev.os) • \(dev.primaryIP):\(dev.port)")
                                            .font(.caption2)
                                            .foregroundStyle(theme.textSecondary)
                                    }
                                    Spacer()
                                    Text("Select")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(theme.primary)
                                }
                            }
                        }
                    }
                    Button("Scan Wi-Fi Again") {
                        Task { await store.scanLanDevices() }
                    }
                } header: {
                    Text("Discovered on Wi-Fi")
                }

                Section {
                    DisclosureGroup("Manual IP (Advanced)", isExpanded: $showManualIP) {
                        TextField("Host IP (e.g. 192.168.0.22)", text: $ipInput)
                            .keyboardType(.decimalPad)
                        Button("Connect to \(ipInput.isEmpty ? "IP" : ipInput)") {
                            isConnecting = true
                            Task {
                                let ok = await store.pair(ip: ipInput, port: 48720, pin: pinInput)
                                isConnecting = false
                                if ok { dismiss() }
                            }
                        }
                        .disabled(isConnecting || ipInput.trimmingCharacters(in: .whitespaces).isEmpty || pinInput.trimmingCharacters(in: .whitespaces).count < 6)
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .background(theme.background.ignoresSafeArea())
            .navigationTitle("Pair & Sync Devices")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Close") { dismiss() }
                }
            }
            .onAppear {
                Task { await store.scanLanDevices() }
            }
        }
        .preferredColorScheme(.dark)
    }
}

struct VideoPlayerSheet: View {
    let item: VideoPlayerItem
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS

    @Environment(\.dismiss) private var dismiss
    @State private var player: AVPlayer?
    @State private var playerItem: AVPlayerItem?
    @State private var attemptTag = 0
    @State private var triedFallback = false
    @State private var errorMsg = ""
    @State private var isDownloadingLocal = false
    @State private var speed: Double = 1.0

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            ZStack {
                Color.black.ignoresSafeArea()
                if let player = player {
                    VideoPlayer(player: player)
                        .ignoresSafeArea()
                }
                if !errorMsg.isEmpty {
                    VStack(spacing: 12) {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .font(.largeTitle)
                            .foregroundStyle(theme.warningMuted)
                        Text(errorMsg)
                            .font(.caption)
                            .foregroundStyle(.white)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 24)
                        if isDownloadingLocal {
                            ProgressView("Downloading to iPhone...")
                                .tint(theme.primary)
                        } else {
                            if !triedFallback, let fb = item.fallbackURL {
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
                                    if let localURL = await store.downloadToTemp(file: item.file) {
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
                                Task { await store.convertAndSaveToPhotos(file: item.file) }
                            }
                            .buttonStyle(.bordered)
                            .tint(theme.secondary)
                        }
                    }
                    .padding()
                    .background(theme.cardSurface.opacity(0.95), in: RoundedRectangle(cornerRadius: 16))
                }
            }
            .navigationTitle(item.file.name)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItemGroup(placement: .topBarLeading) {
                    Button {
                        seekBy(-Double(prefs.seekStepSeconds))
                    } label: {
                        Image(systemName: "gobackward.\(prefs.seekStepSeconds)")
                    }
                    Button {
                        seekBy(Double(prefs.seekStepSeconds))
                    } label: {
                        Image(systemName: "goforward.\(prefs.seekStepSeconds)")
                    }
                    Menu("\(String(format: "%.2g", speed))x") {
                        ForEach([0.5, 1.0, 1.25, 1.5, 2.0], id: \.self) { spd in
                            Button("\(String(format: "%.2g", spd))x") {
                                speed = spd
                                player?.rate = Float(spd)
                            }
                        }
                    }
                }
                ToolbarItemGroup(placement: .topBarTrailing) {
                    if store.activeHost?.isLocalDevice != true {
                        Button {
                            Task { await store.saveFileToPhotos(file: item.file) }
                        } label: {
                            Image(systemName: "square.and.arrow.down")
                        }
                    }
                    Button("Done") {
                        player?.pause()
                        dismiss()
                    }
                }
            }
            .onAppear {
                speed = prefs.defaultPlaybackSpeed
                try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .moviePlayback)
                try? AVAudioSession.sharedInstance().setActive(true)
                if item.isLocalPhotoAsset {
                    Task {
                        if let pItem = await store.loadLocalVideoPlayerItem(for: item.file) {
                            attachPlayerItem(pItem)
                        } else {
                            errorMsg = "Could not load video from iPhone Photos."
                        }
                    }
                } else if let url = item.url {
                    startPlayer(with: url, isLocal: store.activeHost?.isLocalDevice == true)
                }
            }
            .task(id: attemptTag) {
                while !Task.isCancelled {
                    try? await Task.sleep(nanoseconds: 250_000_000)
                    guard let pItem = playerItem else { continue }
                    if pItem.status == .failed {
                        if !triedFallback, let fb = item.fallbackURL {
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
                        if prefs.autoPlayVideos {
                            player?.rate = Float(speed)
                        }
                        break
                    }
                }
            }
            .onDisappear {
                player?.pause()
                player?.replaceCurrentItem(with: nil)
            }
        }
        .preferredColorScheme(.dark)
    }

    private func seekBy(_ deltaSeconds: Double) {
        guard let p = player else { return }
        let cur = p.currentTime().seconds
        let next = max(0, cur + deltaSeconds)
        p.seek(to: CMTime(seconds: next, preferredTimescale: 600))
    }

    private func startPlayer(with targetURL: URL, isLocal: Bool) {
        let pItem: AVPlayerItem
        if isLocal || item.token.isEmpty {
            pItem = AVPlayerItem(url: targetURL)
        } else {
            var opts: [String: Any] = ["AVURLAssetHTTPHeaderFieldsKey": ["X-DeckVault-Token": item.token]]
            if !targetURL.path.hasSuffix(".m3u8") {
                if #available(iOS 17.0, *) {
                    let mime = DeckVaultPeerServer.mimeType(forFilename: item.file.name)
                    if mime != "application/octet-stream" {
                        opts[AVURLAssetOverrideMIMETypeKey] = mime
                    }
                }
            }
            let asset = AVURLAsset(url: targetURL, options: opts)
            pItem = AVPlayerItem(asset: asset)
        }
        attachPlayerItem(pItem)
    }

    private func attachPlayerItem(_ pItem: AVPlayerItem) {
        playerItem = pItem
        if let existing = player {
            existing.replaceCurrentItem(with: pItem)
            if prefs.autoPlayVideos {
                existing.play()
                existing.rate = Float(speed)
            }
        } else {
            let p = AVPlayer(playerItem: pItem)
            player = p
            if prefs.autoPlayVideos {
                p.play()
                p.rate = Float(speed)
            }
        }
        attemptTag += 1
    }
}

struct ImageViewerSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    let images: [FileItemIOS]
    @State var initialIndex: Int

    @Environment(\.dismiss) private var dismiss
    @State private var scale: CGFloat = 1.0
    @State private var shareURLItem: ShareURLItem?

    private var currentFile: FileItemIOS {
        images[min(max(0, initialIndex), max(0, images.count - 1))]
    }

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            ZStack {
                Color.black.ignoresSafeArea()
                if let host = store.activeHost, !images.isEmpty {
                    TabView(selection: $initialIndex) {
                        ForEach(Array(images.enumerated()), id: \.element.path) { idx, imgFile in
                            CachedThumbView(host: host, file: imgFile, width: 1600)
                                .aspectRatio(contentMode: .fit)
                                .scaleEffect(scale)
                                .gesture(
                                    MagnificationGesture()
                                        .onChanged { val in scale = max(1.0, min(5.0, val)) }
                                        .onEnded { _ in withAnimation { scale = 1.0 } }
                                )
                                .tag(idx)
                        }
                    }
                    .tabViewStyle(.page(indexDisplayMode: .never))
                }
            }
            .navigationTitle("\(currentFile.name) (\(initialIndex + 1)/\(max(1, images.count)))")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItemGroup(placement: .topBarLeading) {
                    Button {
                        Task { await store.saveFileToPhotos(file: currentFile) }
                    } label: {
                        Image(systemName: "square.and.arrow.down")
                    }
                    Button {
                        Task {
                            if let local = await store.downloadToTemp(file: currentFile) {
                                shareURLItem = ShareURLItem(url: local)
                            }
                        }
                    } label: {
                        Image(systemName: "square.and.arrow.up")
                    }
                    Button(role: .destructive) {
                        let target = currentFile
                        Task {
                            await store.deleteItem(path: target.path, permanent: !prefs.recycleByDefault)
                            dismiss()
                        }
                    } label: {
                        Image(systemName: "trash")
                            .foregroundStyle(theme.dangerMuted)
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
            .sheet(item: $shareURLItem) { item in
                ActivityShareSheet(activityItems: [item.url])
            }
        }
        .preferredColorScheme(.dark)
    }
}

struct FilePreviewSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    let file: FileItemIOS
    @Environment(\.dismiss) private var dismiss

    @State private var localURL: URL?
    @State private var textContent: String?
    @State private var isLoading = true
    @State private var shareURLItem: ShareURLItem?

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            Group {
                if isLoading {
                    ProgressView("Loading...")
                        .tint(theme.primary)
                } else if file.isPdf, let url = localURL {
                    PDFKitView(url: url)
                } else if let txt = textContent {
                    ScrollView {
                        Text(txt)
                            .font(.system(.caption, design: .monospaced))
                            .foregroundStyle(theme.textPrimary)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding()
                    }
                } else {
                    Text("Preview unavailable")
                        .foregroundStyle(theme.textSecondary)
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(theme.background.ignoresSafeArea())
            .navigationTitle(file.name)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    if let url = localURL {
                        Button {
                            shareURLItem = ShareURLItem(url: url)
                        } label: {
                            Image(systemName: "square.and.arrow.up")
                        }
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
            .task {
                if let url = await store.downloadToTemp(file: file, showStatus: false) {
                    localURL = url
                    if file.isText, let data = try? Data(contentsOf: url) {
                        textContent = String(data: data.prefix(256 * 1024), encoding: .utf8) ?? String(decoding: data.prefix(256 * 1024), as: UTF8.self)
                    }
                }
                isLoading = false
            }
            .sheet(item: $shareURLItem) { item in
                ActivityShareSheet(activityItems: [item.url])
            }
        }
        .preferredColorScheme(.dark)
    }
}

private struct PDFKitView: UIViewRepresentable {
    let url: URL
    func makeUIView(context: Context) -> PDFView {
        let v = PDFView()
        v.autoScales = true
        v.document = PDFDocument(url: url)
        return v
    }
    func updateUIView(_ uiView: PDFView, context: Context) {}
}

struct FileDetailsSheet: View {
    let file: FileItemIOS
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            List {
                LabeledContent("Name", value: file.name)
                LabeledContent("Size", value: DeckVaultFormatters.formatBytes(file.sizeBytes))
                LabeledContent("Type", value: file.extension.isEmpty ? file.mediaType : file.extension.uppercased())
                if file.modifiedMs > 0 {
                    LabeledContent("Modified", value: DeckVaultFormatters.formatDateTime(file.modifiedMs))
                }
                LabeledContent("Path", value: file.path)
                if let m = file.meta {
                    if m.durationMs > 0 {
                        LabeledContent("Duration", value: DeckVaultFormatters.formatDuration(m.durationMs))
                    }
                    if m.width > 0 && m.height > 0 {
                        LabeledContent("Resolution", value: "\(m.width) × \(m.height)")
                    }
                    if !m.videoCodec.isEmpty {
                        LabeledContent("Video Codec", value: m.videoCodec.uppercased())
                    }
                    if !m.audioCodec.isEmpty {
                        LabeledContent("Audio Codec", value: m.audioCodec.uppercased())
                    }
                    if m.fps > 0 {
                        LabeledContent("Frame Rate", value: "\(Int(m.fps.rounded())) fps")
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .background(theme.background.ignoresSafeArea())
            .navigationTitle("File Details")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
        }
        .preferredColorScheme(.dark)
    }
}

struct ActivityShareSheet: UIViewControllerRepresentable {
    let activityItems: [Any]

    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: activityItems, applicationActivities: nil)
    }

    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}

private struct IPhoneStorageBreakdownCard: View {
    @ObservedObject var peer: DeckVaultPeerServer
    @ObservedObject var store: DeckVaultClientStore
    let theme: DeckThemeTokens
    @Binding var showMountFolderPicker: Bool

    var body: some View {
        let bd = peer.storageBreakdown
        let free = DeckVaultPeerServer.freeDiskBytes()
        let total = max(Int64(1), DeckVaultPeerServer.totalDiskBytes())
        let sumMedia = bd.videosBytes + bd.photosBytes + bd.filesBytes
        let denom = Double(max(total, sumMedia + free))

        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Label("iPhone Storage Breakdown", systemImage: "iphone")
                    .font(.subheadline.weight(.bold))
                    .foregroundStyle(theme.textPrimary)
                Spacer()
                if bd.isScanning {
                    ProgressView().scaleEffect(0.75)
                }
            }

            GeometryReader { geo in
                let w = max(1, geo.size.width)
                HStack(spacing: 2) {
                    if bd.videosBytes > 0 {
                        Rectangle()
                            .fill(theme.primary)
                            .frame(width: max(4, w * CGFloat(Double(bd.videosBytes) / denom)))
                    }
                    if bd.photosBytes > 0 {
                        Rectangle()
                            .fill(theme.secondary)
                            .frame(width: max(4, w * CGFloat(Double(bd.photosBytes) / denom)))
                    }
                    if bd.filesBytes > 0 {
                        Rectangle()
                            .fill(Color.orange)
                            .frame(width: max(4, w * CGFloat(Double(bd.filesBytes) / denom)))
                    }
                    Rectangle()
                        .fill(theme.elevatedSurface)
                }
                .clipShape(Capsule())
            }
            .frame(height: 10)

            HStack(spacing: 12) {
                legendDot(color: theme.primary, label: "Videos \(DeckVaultFormatters.formatBytes(bd.videosBytes))")
                legendDot(color: theme.secondary, label: "Photos \(DeckVaultFormatters.formatBytes(bd.photosBytes))")
                legendDot(color: .orange, label: "Files \(DeckVaultFormatters.formatBytes(bd.filesBytes))")
            }

            Divider().background(theme.hairlineBorder)

            HStack {
                Text("Mounted Files Folders (\(peer.mountedFolders.count))")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(theme.textSecondary)
                Spacer()
                Button {
                    showMountFolderPicker = true
                } label: {
                    Label("Add Folder", systemImage: "folder.badge.plus")
                        .font(.caption.weight(.bold))
                }
                .tint(theme.primary)
            }

            ForEach(peer.mountedFolders) { mf in
                HStack(spacing: 8) {
                    Image(systemName: "folder.fill")
                        .foregroundStyle(theme.primary)
                        .font(.caption)
                    Text(mf.name)
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(theme.textPrimary)
                        .lineLimit(1)
                    Spacer()
                    Button("Open") {
                        if let localHost = store.savedHosts.first(where: { $0.isLocalDevice }) {
                            store.selectHost(localHost, initialPath: mf.path)
                            store.selectedTab = 0
                        }
                    }
                    .font(.caption2.weight(.bold))
                    .tint(theme.primary)
                    Button(role: .destructive) {
                        peer.removeMountedFolder(path: mf.path)
                    } label: {
                        Image(systemName: "xmark.circle.fill")
                            .font(.caption)
                    }
                }
            }
        }
        .padding(16)
        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 18))
        .overlay(RoundedRectangle(cornerRadius: 18).stroke(theme.hairlineBorder, lineWidth: 1))
    }

    private func legendDot(color: Color, label: String) -> some View {
        HStack(spacing: 4) {
            Circle().fill(color).frame(width: 7, height: 7)
            Text(label)
                .font(.caption2)
                .foregroundStyle(theme.textSecondary)
                .lineLimit(1)
        }
    }
}
