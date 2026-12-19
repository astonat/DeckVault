import AVKit
import PhotosUI
import SwiftUI
import UniformTypeIdentifiers

struct DeckVaultRootView: View {
    @ObservedObject var peerServer: DeckVaultPeerServer
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS

    var body: some View {
        let theme = prefs.theme
        ZStack(alignment: .bottom) {
            TabView(selection: $store.selectedTab) {
                BrowseTabView(store: store)
                    .tabItem { Label("Browse", systemImage: "folder.fill") }
                    .tag(0)

                AllDrivesTabView(store: store)
                    .tabItem { Label("All Drives", systemImage: "internaldrive.fill") }
                    .tag(1)

                ShareTabView(peerServer: peerServer, store: store)
                    .tabItem { Label("Share", systemImage: "antenna.radiowaves.left.and.right") }
                    .tag(2)

                JobsTabView(store: store)
                    .tabItem { Label("Jobs", systemImage: "list.bullet.rectangle.portrait") }
                    .badge(store.activeJobsCount)
                    .tag(3)
            }
            .tint(theme.primary)

            if !store.uploadProgressText.isEmpty || !store.toastMessage.isEmpty {
                VStack(spacing: 6) {
                    if !store.uploadProgressText.isEmpty {
                        VStack(alignment: .leading, spacing: 6) {
                            HStack(spacing: 6) {
                                Text(store.uploadProgressText)
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(theme.textPrimary)
                                    .lineLimit(2)
                                Spacer(minLength: 4)
                                if store.activeJobsCount > 0 && store.selectedTab != 3 {
                                    Text("Jobs (\(store.activeJobsCount)) →")
                                        .font(.caption2.weight(.bold))
                                        .foregroundStyle(theme.primary)
                                }
                            }
                            if store.transferProgressFraction > 0 {
                                ProgressView(value: store.transferProgressFraction)
                                    .tint(theme.primary)
                            } else {
                                ProgressView()
                                    .tint(theme.primary)
                            }
                        }
                        .padding(.horizontal, 14)
                        .padding(.vertical, 10)
                        .frame(maxWidth: 360)
                        .background(theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 16))
                        .overlay(RoundedRectangle(cornerRadius: 16).stroke(theme.primary.opacity(0.65), lineWidth: 1))
                        .contentShape(RoundedRectangle(cornerRadius: 16))
                        .onTapGesture {
                            if store.activeJobsCount > 0 {
                                store.selectedTab = 3
                            }
                        }
                    } else if !store.toastMessage.isEmpty {
                        Text(store.toastMessage)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(theme.textPrimary)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 16)
                            .padding(.vertical, 10)
                            .background(theme.elevatedSurface, in: Capsule())
                            .overlay(Capsule().stroke(theme.primary.opacity(0.6), lineWidth: 1))
                    }
                }
                .padding(.horizontal, 16)
                .padding(.bottom, 62)
                .transition(.move(edge: .bottom).combined(with: .opacity))
            }
        }
        .background(theme.background.ignoresSafeArea())
    }
}

private struct BrowseTabView: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS

    @State private var showPairSheet = false
    @State private var showFoldersSheet = false
    @State private var showCustomizeSheet = false
    @State private var showSettingsSheet = false
    @State private var showPhotosPicker = false
    @State private var showFilesImporter = false
    @State private var showNewFolderAlert = false
    @State private var newFolderName = ""

    @State private var renameTarget: FileItemIOS?
    @State private var renameText = ""
    @State private var detailsFile: FileItemIOS?
    @State private var deleteConfirmTargets: [FileItemIOS]?

    @State private var pickerItems: [PhotosPickerItem] = []
    @State private var activeVideoItem: VideoPlayerItem?
    @State private var activeImageContext: ImageGalleryContext?
    @State private var activePreviewFile: FileItemIOS?
    @State private var shareURLItem: ShareURLItem?
    @State private var showTransferSheet = false
    @State private var showFolderMountPicker = false
    @State private var showOffloadConfirm = false
    @State private var lumenHeroCollapsed = false

    private var gridColumns: [GridItem] {
        if prefs.gridColumns <= 0 {
            return [GridItem(.adaptive(minimum: 155), spacing: 10)]
        }
        return Array(repeating: GridItem(.flexible(), spacing: 10), count: max(1, min(6, prefs.gridColumns)))
    }

    @ViewBuilder
    private func browseRootZStack(theme: DeckThemeTokens) -> some View {
        ZStack {
            NavigationStack {
                VStack(spacing: 0) {
                    topHeaderBar(theme: theme)
                    deviceSwitcherStrip(theme: theme)
                    if prefs.surfaceStyle.isLumen && store.activeHost != nil {
                        lumenHeroOverview(theme: theme)
                    }
                    if store.activeHost != nil {
                        drivesAndQuickStrip(theme: theme)
                        controlsBar(theme: theme)
                    }
                    mainContent(theme: theme)
                    if store.isSelectMode && !store.selectedPaths.isEmpty {
                        selectionActionBar(theme: theme)
                    }
                }
                .background(theme.background.ignoresSafeArea())
                .navigationBarHidden(true)
            }
            AmbientParticlesOverlayIOS(
                effect: prefs.ambientEffect,
                densityPct: prefs.ambientDensity,
                speedPct: prefs.ambientSpeed,
                opacityPct: prefs.ambientOpacity,
                tintWithAccent: prefs.ambientTint,
                accentColor: theme.primary,
                isLightSurface: prefs.surfaceStyle == .daylightClean,
                paused: activeVideoItem != nil || prefs.surfaceStyle.isLumen
            )
        }
    }

    var body: some View {
        let theme = prefs.theme
        browseDialogs(
            browseRootZStack(theme: theme)
                .background(
                    Color.clear
                        .fileImporter(isPresented: $showFolderMountPicker, allowedContentTypes: [.folder]) { result in
                            if case .success(let url) = result {
                                if store.peerServer?.addMountedFolder(url: url) == true {
                                    store.showToast("Mounted \(url.lastPathComponent)")
                                    if let localHost = store.savedHosts.first(where: { $0.isLocalDevice }) {
                                        store.selectHost(localHost, initialPath: url.path)
                                    }
                                } else {
                                    store.showToast("Could not mount folder")
                                }
                            }
                        }
                )
        )
    }

    private func browseDialogs<Content: View>(_ content: Content) -> some View {
        browseSheets(browseAlerts(content))
    }

    private func browseSheets<Content: View>(_ content: Content) -> some View {
        content
        .sheet(isPresented: $showPairSheet) {
            PairDeviceSheet(store: store)
        }
        .sheet(isPresented: $showFoldersSheet) {
            FoldersDrawerSheet(store: store)
        }
        .sheet(isPresented: $showCustomizeSheet) {
            QuickCustomizeSheet(onOpenAllSettings: {
                showCustomizeSheet = false
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) {
                    showSettingsSheet = true
                }
            })
        }
        .sheet(isPresented: $showSettingsSheet) {
            SettingsSheetView(
                store: store,
                onOpenPairSheet: {
                    showSettingsSheet = false
                    DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) {
                        showPairSheet = true
                    }
                }
            )
        }
        .sheet(isPresented: $showTransferSheet) {
            TransferDestinationSheet(store: store)
        }
        .fullScreenCover(item: $activeVideoItem) { item in
            DeckVaultVideoPlayerSheet(item: item, store: store)
                .environmentObject(prefs)
        }
        .sheet(item: $activeImageContext) { ctx in
            ImageViewerSheet(store: store, images: ctx.images, initialIndex: ctx.initialIndex)
        }
        .sheet(item: $activePreviewFile) { file in
            FilePreviewSheet(store: store, file: file)
        }
        .sheet(item: $detailsFile) { file in
            FileDetailsSheet(file: file)
        }
        .sheet(item: $shareURLItem) { item in
            ActivityShareSheet(activityItems: [item.url])
        }
    }

    private func browseAlerts<Content: View>(_ content: Content) -> some View {
        content
        .onChange(of: pickerItems) { items in
            guard !items.isEmpty else { return }
            Task {
                for item in items {
                    if let movie = try? await item.loadTransferable(type: PickedMovieTransferable.self) {
                        let name = movie.url.lastPathComponent
                        await store.uploadFileURL(movie.url, filename: name)
                        try? FileManager.default.removeItem(at: movie.url)
                    } else if let data = try? await item.loadTransferable(type: Data.self) {
                        await store.uploadData(data, filename: "IMG_\(Int(Date().timeIntervalSince1970)).jpg")
                    }
                }
                pickerItems.removeAll()
            }
        }
        .fileImporter(isPresented: $showFilesImporter, allowedContentTypes: [.item], allowsMultipleSelection: true) { result in
            if case .success(let urls) = result {
                Task {
                    for url in urls {
                        let accessed = url.startAccessingSecurityScopedResource()
                        defer { if accessed { url.stopAccessingSecurityScopedResource() } }
                        await store.uploadFileURL(url, filename: url.lastPathComponent)
                    }
                }
            }
        }
        .alert("New Folder", isPresented: $showNewFolderAlert) {
            TextField("Folder name", text: $newFolderName)
            Button("Create") {
                let name = newFolderName
                newFolderName = ""
                Task { await store.createFolder(name: name) }
            }
            Button("Cancel", role: .cancel) { newFolderName = "" }
        }
        .alert("Rename File", isPresented: Binding(get: { renameTarget != nil }, set: { if !$0 { renameTarget = nil } })) {
            TextField("New name", text: $renameText)
            Button("Rename") {
                if let target = renameTarget {
                    let n = renameText
                    renameTarget = nil
                    Task { await store.renameItem(path: target.path, newName: n) }
                }
            }
            Button("Cancel", role: .cancel) { renameTarget = nil }
        }
        .confirmationDialog(
            "Delete \(deleteConfirmTargets?.count ?? 0) item(s)?",
            isPresented: Binding(get: { deleteConfirmTargets != nil }, set: { if !$0 { deleteConfirmTargets = nil } }),
            titleVisibility: .visible
        ) {
            if store.activeHost?.isLocalDevice != true {
                Button("Move to Recycle Bin") {
                    if let targets = deleteConfirmTargets {
                        deleteConfirmTargets = nil
                        Task { await store.deleteItems(paths: targets.map { $0.path }, permanent: false) }
                    }
                }
            }
            Button("Permanently Delete", role: .destructive) {
                if let targets = deleteConfirmTargets {
                    deleteConfirmTargets = nil
                    Task { await store.deleteItems(paths: targets.map { $0.path }, permanent: true) }
                }
            }
            Button("Cancel", role: .cancel) { deleteConfirmTargets = nil }
        }
        .alert(
            "Offload & Free Space?",
            isPresented: $showOffloadConfirm
        ) {
            if let remote = store.firstRemoteHost {
                Button("Move to \(remote.name) & Delete", role: .destructive) {
                    Task { await store.offloadSelectedToHostAndFreeSpace(toHost: remote) }
                }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            if let remote = store.firstRemoteHost {
                Text("Uploads \(store.selectedPaths.count) selected item(s) to \(remote.name) and deletes them from your iPhone after each upload succeeds.")
            }
        }
        .photosPicker(isPresented: $showPhotosPicker, selection: $pickerItems, matching: .any(of: [.images, .videos]))
    }

    private func lumenHeroOverview(theme: DeckThemeTokens) -> some View {
        let isCreator = prefs.surfaceStyle == .lumenCreator
        let btnRad = prefs.surfaceStyle.controlCornerRadius
        let totalFree = store.drives.reduce(Int64(0)) { $0 + max(0, $1.freeBytes) }
        let totalCap = store.drives.reduce(Int64(0)) { $0 + max(0, $1.totalBytes) }
        let hostName = store.activeHost?.name ?? "DeckVault"
        return VStack(spacing: 8) {
            ZStack(alignment: .topLeading) {
                LinearGradient(
                    colors: [Color(red: 0.09, green: 0.094, blue: 0.118), Color(red: 0.05, green: 0.055, blue: 0.07), Color(red: 0.075, green: 0.075, blue: 0.098)],
                    startPoint: .topLeading,
                    endPoint: .bottomTrailing
                )
                if !lumenHeroCollapsed {
                    LumenHeroArtworkIOS(isCreator: isCreator)
                }
                VStack(alignment: .leading, spacing: lumenHeroCollapsed ? 2 : 6) {
                    HStack {
                        Text("\(hostName.uppercased()) · \(isCreator ? "CREATOR" : "STUDIO")")
                            .font(.lumenMono(10, weight: .medium))
                            .foregroundStyle(theme.secondary)
                            .lineLimit(1)
                        Spacer()
                        Button(lumenHeroCollapsed ? "Show" : "Hide") {
                            withAnimation(.easeInOut(duration: 0.18)) {
                                lumenHeroCollapsed.toggle()
                            }
                        }
                        .font(.lumenMono(10, weight: .medium))
                        .foregroundStyle(theme.textPrimary)
                        .padding(.horizontal, 9)
                        .padding(.vertical, 4)
                        .background(theme.elevatedSurface.opacity(0.85), in: RoundedRectangle(cornerRadius: btnRad))
                        .overlay(RoundedRectangle(cornerRadius: btnRad).stroke(theme.hairlineBorder, lineWidth: 1))
                    }
                    if !lumenHeroCollapsed {
                        Text(totalCap > 0 ? "\(DeckVaultFormatters.formatBytes(totalFree)) Free" : hostName)
                            .font(.lumen(26, weight: .semibold))
                            .foregroundStyle(theme.textPrimary)
                            .lineLimit(1)
                            .minimumScaleFactor(0.75)
                        Text(totalCap > 0
                             ? "\(DeckVaultFormatters.formatBytes(totalCap)) total · \(store.drives.count) drive(s)"
                             : "\(store.files.count) item(s) loaded")
                            .font(.lumen(11.5))
                            .foregroundStyle(theme.textSecondary)
                            .lineLimit(1)
                        HStack(spacing: 8) {
                            Button {
                                store.selectedTab = 1
                            } label: {
                                Text("All Drives")
                                    .font(.lumen(12, weight: .semibold))
                                    .foregroundStyle(theme.onPrimary)
                                    .padding(.horizontal, 14)
                                    .padding(.vertical, 7)
                                    .background(theme.primary, in: RoundedRectangle(cornerRadius: btnRad))
                            }
                            .buttonStyle(.plain)

                            Button {
                                showFoldersSheet = true
                            } label: {
                                Text("Folders")
                                    .font(.lumen(12, weight: .medium))
                                    .foregroundStyle(theme.textPrimary)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 7)
                                    .background(theme.elevatedSurface.opacity(0.9), in: RoundedRectangle(cornerRadius: btnRad))
                                    .overlay(RoundedRectangle(cornerRadius: btnRad).stroke(Color(red: 0.247, green: 0.247, blue: 0.282), lineWidth: 1))
                            }
                            .buttonStyle(.plain)

                            Button {
                                prefs.surfaceStyle = isCreator ? .lumenStudio : .lumenCreator
                            } label: {
                                Text(isCreator ? "Studio" : "Creator")
                                    .font(.lumen(12, weight: .medium))
                                    .foregroundStyle(theme.textPrimary)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 7)
                                    .background(theme.elevatedSurface.opacity(0.9), in: RoundedRectangle(cornerRadius: btnRad))
                                    .overlay(RoundedRectangle(cornerRadius: btnRad).stroke(Color(red: 0.247, green: 0.247, blue: 0.282), lineWidth: 1))
                            }
                            .buttonStyle(.plain)
                        }
                        .padding(.top, 2)
                    }
                }
                .padding(.horizontal, 14)
                .padding(.vertical, lumenHeroCollapsed ? 8 : 13)
            }
            .clipShape(RoundedRectangle(cornerRadius: isCreator ? 16 : 18))
            .overlay(RoundedRectangle(cornerRadius: isCreator ? 16 : 18).stroke(theme.hairlineBorder, lineWidth: 1))
        }
        .padding(.horizontal, 12)
        .padding(.top, 6)
        .padding(.bottom, 4)
    }

    private func topHeaderBar(theme: DeckThemeTokens) -> some View {
        HStack(spacing: 8) {
            if store.activeHost != nil {
                Button {
                    showFoldersSheet = true
                } label: {
                    HStack(spacing: 5) {
                        Image(systemName: "folder.fill")
                        Text("Folders")
                            .lineLimit(1)
                    }
                    .font(.caption.weight(.bold))
                    .foregroundStyle(theme.onPrimaryContainer)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 8)
                    .background(theme.primaryContainer, in: RoundedRectangle(cornerRadius: 12))
                    .overlay(RoundedRectangle(cornerRadius: 12).stroke(theme.primary.opacity(0.45), lineWidth: 1))
                }
            }

            VStack(alignment: .leading, spacing: 1) {
                HStack(spacing: 6) {
                    Text(store.isGalleryMode ? "All Files Gallery" : (store.isSpaceHogsMode ? "Largest Space Hogs" : (store.currentFolderName.isEmpty ? (store.activeHost?.name ?? "DeckVault") : store.currentFolderName)))
                        .font(prefs.surfaceStyle.isLumen ? .lumen(15, weight: .semibold) : .subheadline.weight(.bold))
                        .foregroundStyle(theme.textPrimary)
                        .lineLimit(1)

                    if store.isGalleryMode {
                        Button("Exit") {
                            store.exitAllFilesGallery()
                        }
                        .font(.caption2.weight(.bold))
                        .padding(.horizontal, 8)
                        .padding(.vertical, 3)
                        .background(theme.tertiaryContainer, in: Capsule())
                        .foregroundStyle(theme.onTertiaryContainer)
                    } else if store.isSpaceHogsMode {
                        Button("Exit") {
                            store.exitSpaceHogs()
                        }
                        .font(.caption2.weight(.bold))
                        .padding(.horizontal, 8)
                        .padding(.vertical, 3)
                        .background(theme.tertiaryContainer, in: Capsule())
                        .foregroundStyle(theme.onTertiaryContainer)
                    }
                }
                Text(headerSubtitle)
                    .font(.caption2)
                    .foregroundStyle(theme.textSecondary)
                    .lineLimit(1)
            }

            Spacer(minLength: 4)

            if store.activeHost != nil {
                Button {
                    if store.isGalleryMode {
                        store.exitAllFilesGallery()
                    } else {
                        Task { await store.loadAllFilesGallery(resetSortToNewest: true) }
                    }
                } label: {
                    Image(systemName: "photo.on.rectangle.angled")
                        .font(.subheadline)
                        .foregroundStyle(store.isGalleryMode ? theme.onPrimaryContainer : theme.primary)
                        .padding(8)
                        .background(store.isGalleryMode ? theme.primaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                        .overlay(RoundedRectangle(cornerRadius: 11).stroke(store.isGalleryMode ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                }
            }

            Button {
                store.selectedTab = 1
            } label: {
                Image(systemName: "internaldrive.fill")
                    .font(.subheadline)
                    .foregroundStyle(theme.primary)
                    .padding(8)
                    .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                    .overlay(RoundedRectangle(cornerRadius: 11).stroke(theme.hairlineBorder, lineWidth: 1))
            }

            Button {
                showSettingsSheet = true
            } label: {
                Image(systemName: "gearshape.fill")
                    .font(.subheadline)
                    .foregroundStyle(theme.textSecondary)
                    .padding(8)
                    .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                    .overlay(RoundedRectangle(cornerRadius: 11).stroke(theme.hairlineBorder, lineWidth: 1))
            }
        }
        .padding(.horizontal, 12)
        .padding(.top, 8)
        .padding(.bottom, 6)
    }

    private var headerSubtitle: String {
        var parts: [String] = []
        if store.currentFolderSizeBytes >= 0 && !store.isSpaceHogsMode {
            parts.append(DeckVaultFormatters.formatBytes(store.currentFolderSizeBytes))
        } else if !store.currentPath.isEmpty {
            parts.append(store.currentPath)
        }
        if !store.files.isEmpty {
            parts.append("\(store.files.count) items")
        }
        return parts.isEmpty ? (store.activeHost?.name ?? "Select a device") : parts.joined(separator: " • ")
    }

    private func deviceSwitcherStrip(theme: DeckThemeTokens) -> some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(store.savedHosts) { host in
                    let active = host.hostId == store.activeHost?.hostId
                    Button {
                        store.selectHost(host)
                    } label: {
                        HStack(spacing: 5) {
                            Image(systemName: host.deviceSymbolName)
                                .font(.caption)
                                .foregroundStyle(active ? theme.onPrimaryContainer : theme.textSecondary)
                            Text(host.isLocalDevice ? "This iPhone" : host.name)
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(active ? theme.onPrimaryContainer : theme.textPrimary)
                                .lineLimit(1)
                        }
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(active ? theme.primaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                        .overlay(RoundedRectangle(cornerRadius: 10).stroke(active ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                    }
                    .contextMenu {
                        if !host.isLocalDevice {
                            Button {
                                Task {
                                    let count = await store.syncFleet(from: host)
                                    store.showToast(count > 0 ? "Synced \(count) device(s)" : "No extra paired devices found")
                                }
                            } label: {
                                Label("Sync Paired Devices", systemImage: "arrow.triangle.2.circlepath")
                            }
                            Button(role: .destructive) {
                                store.removeHost(host)
                            } label: {
                                Label("Remove \(host.name)", systemImage: "trash")
                            }
                        }
                    }
                }

                Button {
                    showPairSheet = true
                } label: {
                    HStack(spacing: 4) {
                        Image(systemName: "plus.circle.fill")
                        Text("Pair")
                    }
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(theme.primary)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 6)
                    .background(theme.elevatedSurface, in: RoundedRectangle(cornerRadius: 10))
                    .overlay(RoundedRectangle(cornerRadius: 10).stroke(theme.primary.opacity(0.45), lineWidth: 1))
                }
            }
            .padding(.horizontal, 12)
            .padding(.bottom, 6)
        }
    }

    @ViewBuilder
    private func drivesAndQuickStrip(theme: DeckThemeTokens) -> some View {
        let showDrives = prefs.showDriveGauges && !store.drives.isEmpty
        let showQuick = prefs.showQuickFolders && !store.quickFolders.isEmpty
        if showDrives || showQuick {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 7) {
                    if showDrives {
                        ForEach(store.drives) { dr in
                            let isSelected = store.currentPath.lowercased().hasPrefix(dr.path.lowercased())
                            let usedFrac = dr.totalBytes > 0 ? min(1.0, max(0.0, Double(dr.usedBytes) / Double(dr.totalBytes))) : 0.0
                            Button {
                                Task { await store.loadFolder(path: dr.path) }
                            } label: {
                                VStack(alignment: .leading, spacing: 3) {
                                    HStack(spacing: 4) {
                                        Image(systemName: "internaldrive")
                                            .font(.caption2)
                                            .foregroundStyle(isSelected ? theme.primary : theme.textSecondary)
                                        Text(dr.name)
                                            .font(.caption.weight(.semibold))
                                            .foregroundStyle(theme.textPrimary)
                                        Text("\(DeckVaultFormatters.formatBytes(dr.freeBytes)) free")
                                            .font(.caption2)
                                            .foregroundStyle(theme.textSecondary)
                                    }
                                    ZStack(alignment: .leading) {
                                        Capsule()
                                            .fill(theme.elevatedSurface)
                                            .frame(width: 96, height: 3)
                                        Capsule()
                                            .fill(usedFrac > 0.90 ? theme.dangerMuted : theme.primary)
                                            .frame(width: max(2, 96 * usedFrac), height: 3)
                                    }
                                }
                                .padding(.horizontal, 10)
                                .padding(.vertical, 6)
                                .background(isSelected ? theme.primaryContainer.opacity(0.65) : theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                                .overlay(RoundedRectangle(cornerRadius: 11).stroke(isSelected ? theme.primary.opacity(0.7) : theme.hairlineBorder, lineWidth: 1))
                            }
                        }
                    }

                    if showQuick {
                        ForEach(store.quickFolders) { qf in
                            let isSelected = store.currentPath.caseInsensitiveCompare(qf.path) == .orderedSame
                            Button {
                                Task { await store.loadFolder(path: qf.path) }
                            } label: {
                                HStack(spacing: 4) {
                                    Image(systemName: "bolt.fill")
                                        .font(.caption2)
                                        .foregroundStyle(theme.secondary)
                                    Text(qf.name)
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(isSelected ? theme.onSecondaryContainer : theme.textPrimary)
                                }
                                .padding(.horizontal, 10)
                                .padding(.vertical, 7)
                                .background(isSelected ? theme.secondaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                                .overlay(RoundedRectangle(cornerRadius: 11).stroke(isSelected ? theme.secondary.opacity(0.6) : theme.hairlineBorder, lineWidth: 1))
                            }
                        }
                    }

                    if store.activeHost?.isLocalDevice == true {
                        Button {
                            showFolderMountPicker = true
                        } label: {
                            HStack(spacing: 4) {
                                Image(systemName: "folder.badge.plus")
                                    .font(.caption2)
                                Text("Mount Folder")
                                    .font(.caption.weight(.semibold))
                            }
                            .padding(.horizontal, 10)
                            .padding(.vertical, 7)
                            .foregroundStyle(theme.primary)
                            .background(theme.primaryContainer.opacity(0.45), in: RoundedRectangle(cornerRadius: 11))
                            .overlay(RoundedRectangle(cornerRadius: 11).stroke(theme.primary.opacity(0.55), lineWidth: 1))
                        }
                    }
                }
                .padding(.horizontal, 12)
                .padding(.bottom, 6)
            }
        }
    }

    private func controlsBar(theme: DeckThemeTokens) -> some View {
        VStack(spacing: 6) {
            HStack(spacing: 8) {
                Button {
                    store.goUp()
                } label: {
                    Image(systemName: "arrow.up")
                        .font(.caption.weight(.bold))
                        .padding(8)
                        .background(theme.cardSurface, in: Circle())
                        .overlay(Circle().stroke(theme.hairlineBorder, lineWidth: 1))
                }
                .disabled(store.parentPath.isEmpty)
                .foregroundStyle(store.parentPath.isEmpty ? theme.textSecondary.opacity(0.4) : theme.textPrimary)

                Text(store.currentPath.isEmpty ? "Select a drive" : store.currentPath)
                    .font(.caption)
                    .foregroundStyle(theme.textSecondary)
                    .lineLimit(1)
                    .truncationMode(.head)

                Spacer()

                Menu {
                    Button {
                        showPhotosPicker = true
                    } label: {
                        Label("Upload Photos & Videos", systemImage: "photo.on.rectangle.angled")
                    }
                    Button {
                        showFilesImporter = true
                    } label: {
                        Label("Upload from Files App", systemImage: "doc.badge.plus")
                    }
                    Button {
                        showNewFolderAlert = true
                    } label: {
                        Label("New Folder", systemImage: "folder.badge.plus")
                    }
                } label: {
                    Label("Upload", systemImage: "arrow.up.circle.fill")
                        .font(.caption.weight(.bold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(theme.primary, in: Capsule())
                        .foregroundStyle(theme.onPrimary)
                }
            }
            .padding(.horizontal, 12)

            HStack(spacing: 6) {
                HStack(spacing: 6) {
                    Image(systemName: "magnifyingglass")
                        .foregroundStyle(theme.textSecondary)
                    TextField(store.recursiveSearch ? "Search subfolders..." : "Filter folder...", text: $store.searchQuery)
                        .textFieldStyle(.plain)
                        .font(.caption)
                        .foregroundStyle(theme.textPrimary)
                        .onSubmit {
                            if store.isGalleryMode {
                                Task { await store.loadAllFilesGallery(resetSortToNewest: false) }
                            } else if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        }
                    if !store.searchQuery.isEmpty {
                        Button {
                            store.searchQuery = ""
                            if store.isGalleryMode {
                                Task { await store.loadAllFilesGallery(resetSortToNewest: false) }
                            } else if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        } label: {
                            Image(systemName: "xmark.circle.fill")
                                .font(.caption)
                                .foregroundStyle(theme.textSecondary)
                        }
                    }
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 8)
                .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 11))
                .overlay(RoundedRectangle(cornerRadius: 11).stroke(theme.hairlineBorder, lineWidth: 1))

                // View mode pill switcher
                HStack(spacing: 2) {
                    Button {
                        prefs.viewMode = "grid"
                    } label: {
                        Image(systemName: "square.grid.2x2")
                            .font(.caption.weight(.semibold))
                            .padding(.horizontal, 7)
                            .padding(.vertical, 6)
                            .background(prefs.viewMode == "grid" ? theme.primaryContainer : .clear, in: RoundedRectangle(cornerRadius: 8))
                            .foregroundStyle(prefs.viewMode == "grid" ? theme.onPrimaryContainer : theme.textSecondary)
                    }
                    Button {
                        prefs.viewMode = "list"
                    } label: {
                        Image(systemName: "list.bullet")
                            .font(.caption.weight(.semibold))
                            .padding(.horizontal, 7)
                            .padding(.vertical, 6)
                            .background(prefs.viewMode == "list" ? theme.primaryContainer : .clear, in: RoundedRectangle(cornerRadius: 8))
                            .foregroundStyle(prefs.viewMode == "list" ? theme.onPrimaryContainer : theme.textSecondary)
                    }
                }
                .padding(2)
                .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                .overlay(RoundedRectangle(cornerRadius: 10).stroke(theme.hairlineBorder, lineWidth: 1))

                Menu {
                    ForEach([
                        ("size", "Size"),
                        ("date", "Modified"),
                        ("name", "Name"),
                        ("duration", "Duration"),
                        ("type", "Type")
                    ], id: \.0) { key, label in
                        let curParts = prefs.mainSortMode.split(separator: ":").map(String.init)
                        let curKey = curParts.first ?? "size"
                        let curOrder = curParts.count > 1 ? curParts[1] : "desc"
                        Button {
                            if curKey == key {
                                prefs.mainSortMode = "\(key):\(curOrder == "desc" ? "asc" : "desc")"
                            } else {
                                prefs.mainSortMode = "\(key):\(key == "name" ? "asc" : "desc")"
                            }
                            if store.isGalleryMode {
                                Task { await store.loadAllFilesGallery(resetSortToNewest: false) }
                            } else if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        } label: {
                            if curKey == key {
                                Label("\(label) (\(curOrder == "desc" ? "↓" : "↑"))", systemImage: "checkmark")
                            } else {
                                Text(label)
                            }
                        }
                    }
                } label: {
                    Image(systemName: "arrow.up.arrow.down")
                        .font(.caption.weight(.semibold))
                        .padding(8)
                        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                        .overlay(RoundedRectangle(cornerRadius: 10).stroke(theme.hairlineBorder, lineWidth: 1))
                        .foregroundStyle(theme.secondary)
                }

                Button {
                    showCustomizeSheet = true
                } label: {
                    Image(systemName: "slider.horizontal.3")
                        .font(.caption.weight(.semibold))
                        .padding(8)
                        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                        .overlay(RoundedRectangle(cornerRadius: 10).stroke(theme.hairlineBorder, lineWidth: 1))
                        .foregroundStyle(theme.primary)
                }

                Button {
                    store.toggleSelectMode()
                } label: {
                    Text(store.isSelectMode ? "Done" : "Select")
                        .font(.caption.weight(.bold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 8)
                        .background(store.isSelectMode ? theme.primary : theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                        .overlay(RoundedRectangle(cornerRadius: 10).stroke(store.isSelectMode ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                        .foregroundStyle(store.isSelectMode ? theme.onPrimary : theme.textPrimary)
                }
            }
            .padding(.horizontal, 12)

            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 6) {
                    if store.activeHost?.isLocalDevice != true {
                        Button {
                            store.toggleRecursiveSearch()
                        } label: {
                            HStack(spacing: 4) {
                                Image(systemName: "arrow.turn.down.right")
                                    .font(.caption2)
                                Text(store.recursiveSearch ? "Include Subfolders: On" : "Include Subfolders")
                            }
                            .font(.caption2.weight(.semibold))
                            .padding(.horizontal, 9)
                            .padding(.vertical, 5)
                            .background(store.recursiveSearch ? theme.secondaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 9))
                            .overlay(RoundedRectangle(cornerRadius: 9).stroke(theme.hairlineBorder, lineWidth: 1))
                            .foregroundStyle(store.recursiveSearch ? theme.onSecondaryContainer : theme.textSecondary)
                        }
                    }

                    ForEach([
                        ("all", "All"),
                        ("video", "Videos"),
                        ("image", "Photos"),
                        ("audio", "Audio"),
                        ("media", "Media"),
                        ("large", ">100 MB")
                    ], id: \.0) { key, label in
                        let sel = prefs.mediaFilter == key
                        Button {
                            prefs.mediaFilter = key
                            if store.isGalleryMode {
                                Task { await store.loadAllFilesGallery(resetSortToNewest: false) }
                            } else if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        } label: {
                            Text(label)
                                .font(.caption2.weight(.semibold))
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(sel ? theme.primaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 9))
                                .overlay(RoundedRectangle(cornerRadius: 9).stroke(sel ? theme.primary.opacity(0.6) : theme.hairlineBorder, lineWidth: 1))
                                .foregroundStyle(sel ? theme.onPrimaryContainer : theme.textSecondary)
                        }
                    }
                }
                .padding(.horizontal, 12)
                .padding(.bottom, 6)
            }
        }
    }

    @ViewBuilder
    private func mainContent(theme: DeckThemeTokens) -> some View {
        if store.activeHost == nil {
            VStack(spacing: 14) {
                Spacer()
                Image(systemName: "ipad.and.iphone")
                    .font(.system(size: 46))
                    .foregroundStyle(theme.primary)
                Text("Pair Your PC, Fold or Tablet")
                    .font(.headline)
                    .foregroundStyle(theme.textPrimary)
                Text("Scan your local Wi-Fi or enter your 6-digit PIN to browse drives, stream videos, and transfer iPhone photos.")
                    .font(.caption)
                    .foregroundStyle(theme.textSecondary)
                    .multilineTextAlignment(.center)
                    .padding(.horizontal, 28)
                Button("Pair Device") { showPairSheet = true }
                    .buttonStyle(.borderedProminent)
                    .tint(theme.primary)
                Spacer()
            }
        } else if let err = store.connectionError, store.files.isEmpty && store.listFolders.isEmpty {
            VStack(spacing: 14) {
                Spacer()
                Image(systemName: "wifi.exclamationmark")
                    .font(.system(size: 42))
                    .foregroundStyle(theme.warningMuted)
                Text("Couldn't connect to \(store.activeHost?.name ?? "Device")")
                    .font(.headline)
                    .foregroundStyle(theme.textPrimary)
                Text(err)
                    .font(.caption)
                    .foregroundStyle(theme.textSecondary)
                    .multilineTextAlignment(.center)
                    .padding(.horizontal, 28)
                HStack(spacing: 10) {
                    Button("Retry") {
                        store.retryActiveHost()
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(theme.primary)

                    if store.activeHost?.isLocalDevice != true {
                        Button("Find New IP") {
                            Task { await store.healAndRetryActiveHost() }
                        }
                        .buttonStyle(.bordered)
                        .tint(theme.secondary)

                        Button("Re-Pair") {
                            showPairSheet = true
                        }
                        .buttonStyle(.bordered)
                        .tint(theme.textPrimary)
                    }
                }
                Spacer()
            }
        } else if store.isLoading && store.files.isEmpty && store.listFolders.isEmpty {
            VStack(spacing: 12) {
                Spacer()
                ProgressView(store.loadingStatusText)
                    .tint(theme.primary)
                    .foregroundStyle(theme.textSecondary)
                if let host = store.activeHost, !host.isLocalDevice {
                    Text("\(host.ip):\(host.port)")
                        .font(.caption2)
                        .foregroundStyle(theme.textSecondary)
                }
                Button("Retry") {
                    store.retryActiveHost()
                }
                .font(.caption.weight(.semibold))
                .buttonStyle(.bordered)
                .tint(theme.primary)
                Spacer()
            }
        } else if store.files.isEmpty && store.listFolders.isEmpty {
            VStack(spacing: 12) {
                Spacer()
                Image(systemName: "folder")
                    .font(.system(size: 38))
                    .foregroundStyle(theme.textSecondary)
                Text("No items in this folder")
                    .font(.headline)
                    .foregroundStyle(theme.textPrimary)
                if prefs.mediaFilter != "all" || !store.searchQuery.isEmpty {
                    Button("Clear Filters") {
                        prefs.mediaFilter = "all"
                        store.searchQuery = ""
                        if !store.currentPath.isEmpty {
                            Task { await store.loadFolder(path: store.currentPath) }
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(theme.primary)
                }
                Spacer()
            }
        } else {
            let maxFileBytes = max(Int64(1), store.files.map { $0.sizeBytes }.max() ?? 1)
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 10) {
                    if !store.listFolders.isEmpty {
                        ForEach(store.listFolders) { folder in
                            Button {
                                Task { await store.loadFolder(path: folder.path) }
                            } label: {
                                HStack(spacing: 10) {
                                    Image(systemName: "folder.fill")
                                        .foregroundStyle(theme.primary)
                                    Text(folder.name)
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(theme.textPrimary)
                                        .lineLimit(1)
                                    Spacer()
                                    Text(folder.sizeBytes >= 0
                                         ? DeckVaultFormatters.formatBytes(folder.sizeBytes)
                                         : (folder.fileCount >= 0 ? "\(folder.fileCount) items" : "—"))
                                        .font(.caption)
                                        .foregroundStyle(theme.textSecondary)
                                    Image(systemName: "chevron.right")
                                        .font(.caption2)
                                        .foregroundStyle(theme.textSecondary)
                                }
                                .padding(12)
                                .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 14))
                                .overlay(RoundedRectangle(cornerRadius: 14).stroke(theme.hairlineBorder, lineWidth: 1))
                            }
                        }
                    }

                    if prefs.viewMode == "grid" {
                        LazyVGrid(columns: gridColumns, spacing: 10) {
                            ForEach(store.files) { file in
                                fileGridCard(file, theme: theme)
                            }
                        }
                    } else {
                        ForEach(store.files) { file in
                            fileListRow(file, maxFileBytes: maxFileBytes, theme: theme)
                        }
                    }
                }
                .padding(.horizontal, 12)
                .padding(.vertical, 8)
            }
            .refreshable {
                if !store.currentPath.isEmpty {
                    await store.loadFolder(path: store.currentPath)
                }
            }
        }
    }

    private func openFile(_ file: FileItemIOS) {
        if store.isSelectMode {
            store.toggleSelection(file.path)
            return
        }
        if file.isImage {
            let imgs = store.files.filter { $0.isImage }
            let idx = imgs.firstIndex(where: { $0.path == file.path }) ?? 0
            activeImageContext = ImageGalleryContext(images: imgs.isEmpty ? [file] : imgs, initialIndex: idx)
        } else if file.isVideo || file.isAudio {
            openVideo(file, openEditor: false)
        } else if file.isPdf || file.isText {
            activePreviewFile = file
        } else {
            Task {
                if let local = await store.downloadToTemp(file: file) {
                    shareURLItem = ShareURLItem(url: local)
                }
            }
        }
    }

    private func openVideo(_ file: FileItemIOS, openEditor: Bool) {
        let playlist = store.files.filter { $0.isVideo || $0.isAudio }
        let idx = playlist.firstIndex(where: { $0.path == file.path }) ?? 0
        if store.activeHost?.isLocalDevice == true && file.path.hasPrefix("ph://") {
            activeVideoItem = VideoPlayerItem(
                file: file,
                url: nil,
                fallbackURL: nil,
                token: "",
                isLocalPhotoAsset: true,
                playlist: playlist.isEmpty ? [file] : playlist,
                initialIndex: idx,
                openEditorInitially: openEditor
            )
        } else if let url = store.streamURL(for: file) {
            activeVideoItem = VideoPlayerItem(
                file: file,
                url: url,
                fallbackURL: store.playableFallbackURL(for: file),
                token: store.activeHost?.token ?? "",
                isLocalPhotoAsset: false,
                playlist: playlist.isEmpty ? [file] : playlist,
                initialIndex: idx,
                openEditorInitially: openEditor
            )
        }
    }

    private func selectionActionBar(theme: DeckThemeTokens) -> some View {
        HStack(spacing: 10) {
            Text("\(store.selectedPaths.count) selected")
                .font(.caption.weight(.bold))
                .foregroundStyle(theme.textPrimary)
                .lineLimit(1)

            Button("All") {
                store.selectAllFiles()
            }
            .font(.caption.weight(.semibold))
            .foregroundStyle(theme.primary)

            Spacer()

            if store.activeHost?.isLocalDevice == true, store.firstRemoteHost != nil {
                Button {
                    showOffloadConfirm = true
                } label: {
                    Label("Offload & Free", systemImage: "icloud.and.arrow.up")
                        .font(.caption.weight(.bold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 7)
                        .background(theme.secondaryContainer, in: Capsule())
                        .foregroundStyle(theme.onSecondaryContainer)
                }
            }

            Button {
                showTransferSheet = true
            } label: {
                Label("Move / Copy", systemImage: "folder.badge.plus")
                    .font(.caption.weight(.bold))
                    .padding(.horizontal, 11)
                    .padding(.vertical, 7)
                    .background(theme.primary, in: Capsule())
                    .foregroundStyle(theme.onPrimary)
            }

            Button {
                Task { await store.saveSelectedToPhotos() }
            } label: {
                Image(systemName: "square.and.arrow.down")
                    .font(.caption.weight(.bold))
                    .padding(8)
                    .background(theme.elevatedSurface, in: Circle())
                    .foregroundStyle(theme.textPrimary)
            }

            Button {
                let targets = store.files.filter { store.selectedPaths.contains($0.path) }
                if !targets.isEmpty {
                    deleteConfirmTargets = targets
                }
            } label: {
                Image(systemName: "trash")
                    .font(.caption.weight(.bold))
                    .padding(8)
                    .background(theme.dangerMuted.opacity(0.22), in: Circle())
                    .foregroundStyle(theme.dangerMuted)
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 10)
        .background(theme.panelSurface)
        .overlay(Rectangle().frame(height: 1).foregroundStyle(theme.hairlineBorder), alignment: .top)
    }

    @ViewBuilder
    private func fileContextMenu(_ file: FileItemIOS) -> some View {
        Button {
            openFile(file)
        } label: {
            Label("Open", systemImage: "play.circle")
        }
        if file.isVideo {
            Button {
                openVideo(file, openEditor: true)
            } label: {
                Label("Edit Video / Studio", systemImage: "slider.horizontal.3")
            }
        }
        Button {
            store.isSelectMode = true
            store.selectedPaths = [file.path]
            showTransferSheet = true
        } label: {
            Label("Move / Copy...", systemImage: "folder.badge.plus")
        }
        if file.isImage || file.isVideo {
            Button {
                Task { await store.saveFileToPhotos(file: file) }
            } label: {
                Label("Save to iPhone Photos", systemImage: "square.and.arrow.down")
            }
        }
        if file.isVideo && !file.path.hasPrefix("ph://") {
            Button {
                Task { await store.convertAndSaveToPhotos(file: file) }
            } label: {
                Label("Convert to Gallery-Ready MP4 & Save", systemImage: "wand.and.stars")
            }
        }
        Button {
            Task {
                if let local = await store.downloadToTemp(file: file) {
                    shareURLItem = ShareURLItem(url: local)
                }
            }
        } label: {
            Label("Share / Save to Files", systemImage: "square.and.arrow.up")
        }
        Button {
            detailsFile = file
        } label: {
            Label("File Details", systemImage: "info.circle")
        }
        if !file.path.hasPrefix("ph://") {
            Button {
                renameText = file.name
                renameTarget = file
            } label: {
                Label("Rename", systemImage: "pencil")
            }
        }
        if store.activeHost?.isLocalDevice != true {
            Button {
                Task { await store.deleteItem(path: file.path, permanent: false) }
            } label: {
                Label("Move to Recycle Bin", systemImage: "trash")
            }
        }
        Button(role: .destructive) {
            deleteConfirmTargets = [file]
        } label: {
            Label("Permanently Delete", systemImage: "trash.fill")
        }
    }

    private func fileGridCard(_ file: FileItemIOS, theme: DeckThemeTokens) -> some View {
        let isSel = store.selectedPaths.contains(file.path)
        return Button {
            openFile(file)
        } label: {
            VStack(alignment: .leading, spacing: 0) {
                ZStack {
                    if file.isVideo, let host = store.activeHost, !host.isLocalDevice, let sbUrl = store.storyboardURL(for: file) {
                        VideoScrubThumbIOS(
                            host: host,
                            file: file,
                            storyboardURL: sbUrl,
                            accent: theme.primary
                        )
                    } else if (file.isVideo || file.isImage), let host = store.activeHost {
                        CachedThumbView(host: host, file: file, width: 420)
                            .frame(maxWidth: .infinity, maxHeight: .infinity)
                            .clipped()
                    } else {
                        ZStack {
                            Color.black
                            VStack(spacing: 4) {
                                Image(systemName: file.isAudio ? "music.note" : (file.isPdf ? "doc.richtext" : "doc.fill"))
                                    .font(.title2)
                                    .foregroundStyle(theme.secondary)
                                if !file.extension.isEmpty {
                                    Text(file.extension.uppercased())
                                        .font(.caption2.weight(.semibold))
                                        .foregroundStyle(theme.textSecondary)
                                }
                            }
                        }
                    }

                    VStack {
                        HStack {
                            if prefs.showFileSize {
                                Text(DeckVaultFormatters.formatBytes(file.sizeBytes))
                                    .font(.caption2.weight(.bold))
                                    .foregroundStyle(file.sizeBytes > 500 * 1024 * 1024 ? theme.tertiary : .white)
                                    .padding(.horizontal, 7)
                                    .padding(.vertical, 3)
                                    .background(Color.black.opacity(0.76), in: Capsule())
                            }
                            Spacer()
                            if store.isSelectMode || isSel {
                                Image(systemName: isSel ? "checkmark.circle.fill" : "circle")
                                    .font(.title3)
                                    .foregroundStyle(isSel ? theme.primary : .white.opacity(0.75))
                                    .background(Color.black.opacity(0.45), in: Circle())
                            }
                        }
                        .padding(6)

                        Spacer()

                        HStack(spacing: 4) {
                            Spacer()
                            if prefs.showResolutionBadge && !file.resolutionLabel.isEmpty {
                                Text(file.resolutionLabel)
                                    .font(.caption2.weight(.semibold))
                                    .foregroundStyle(theme.onPrimaryContainer)
                                    .padding(.horizontal, 5)
                                    .padding(.vertical, 2)
                                    .background(theme.primaryContainer.opacity(0.92), in: RoundedRectangle(cornerRadius: 6))
                            }
                            if prefs.showDuration, let dur = file.meta?.durationMs, dur > 0 {
                                Text(DeckVaultFormatters.formatDuration(dur))
                                    .font(.caption2.weight(.bold))
                                    .foregroundStyle(.white)
                                    .padding(.horizontal, 6)
                                    .padding(.vertical, 2)
                                    .background(Color.black.opacity(0.8), in: RoundedRectangle(cornerRadius: 6))
                            }
                        }
                        .padding(6)
                    }
                }
                .aspectRatio(prefs.cardAspect.ratio, contentMode: .fit)
                .background(Color.black)
                .clipped()

                if prefs.showFileName {
                    HStack(spacing: 4) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(file.name)
                                .font(.caption.weight(.semibold))
                                .foregroundStyle(theme.textPrimary)
                                .lineLimit(1)
                            let metaLine = cardSubtitle(file)
                            if !metaLine.isEmpty {
                                Text(metaLine)
                                    .font(.caption2)
                                    .foregroundStyle(theme.textSecondary)
                                    .lineLimit(1)
                            }
                        }
                        Spacer(minLength: 0)
                        Menu {
                            fileContextMenu(file)
                        } label: {
                            Image(systemName: "ellipsis")
                                .rotationEffect(.degrees(90))
                                .font(.caption)
                                .foregroundStyle(theme.textSecondary)
                                .padding(6)
                        }
                    }
                    .padding(.horizontal, 8)
                    .padding(.vertical, 7)
                }
            }
            .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 15))
            .clipShape(RoundedRectangle(cornerRadius: 15))
            .overlay(RoundedRectangle(cornerRadius: 15).stroke(isSel ? theme.primary : theme.hairlineBorder, lineWidth: isSel ? 2 : 1))
        }
        .contextMenu { fileContextMenu(file) }
    }

    private func cardSubtitle(_ file: FileItemIOS) -> String {
        var parts: [String] = []
        if let m = file.meta, !m.videoCodec.isEmpty {
            var s = m.videoCodec.uppercased()
            if m.fps > 0 { s += " • \(Int(m.fps.rounded()))fps" }
            parts.append(s)
        } else if !file.extension.isEmpty {
            parts.append(file.extension.uppercased())
        }
        if prefs.showModifiedDate && file.modifiedMs > 0 {
            parts.append(DeckVaultFormatters.formatDateTime(file.modifiedMs))
        }
        return parts.joined(separator: " • ")
    }

    private func fileListRow(_ file: FileItemIOS, maxFileBytes: Int64, theme: DeckThemeTokens) -> some View {
        let isSel = store.selectedPaths.contains(file.path)
        let compact = prefs.compactListMode
        let sizeFrac = min(1.0, max(0.02, Double(file.sizeBytes) / Double(maxFileBytes)))
        return Button {
            openFile(file)
        } label: {
            HStack(spacing: compact ? 8 : 11) {
                if store.isSelectMode {
                    Image(systemName: isSel ? "checkmark.circle.fill" : "circle")
                        .font(.title3)
                        .foregroundStyle(isSel ? theme.primary : theme.textSecondary)
                }
                if (file.isVideo || file.isImage), let host = store.activeHost {
                    CachedThumbView(host: host, file: file, width: 240)
                        .frame(width: compact ? 74 : 102, height: compact ? 44 : 58)
                        .clipShape(RoundedRectangle(cornerRadius: compact ? 8 : 10))
                } else {
                    ZStack {
                        Color.black
                        Image(systemName: file.isAudio ? "music.note" : (file.isPdf ? "doc.richtext" : "doc.fill"))
                            .foregroundStyle(theme.secondary)
                    }
                    .frame(width: compact ? 74 : 102, height: compact ? 44 : 58)
                    .clipShape(RoundedRectangle(cornerRadius: compact ? 8 : 10))
                }

                VStack(alignment: .leading, spacing: compact ? 2 : 4) {
                    Text(file.name)
                        .font(compact ? .caption.weight(.semibold) : .subheadline.weight(.semibold))
                        .foregroundStyle(theme.textPrimary)
                        .lineLimit(1)

                    HStack(spacing: 6) {
                        Text(DeckVaultFormatters.formatBytes(file.sizeBytes))
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(theme.primary)
                        if let dur = file.meta?.durationMs, dur > 0 {
                            Text(DeckVaultFormatters.formatDuration(dur))
                                .font(.caption2)
                                .foregroundStyle(theme.secondary)
                        }
                        if !file.resolutionLabel.isEmpty {
                            Text(file.resolutionLabel)
                                .font(.caption2)
                                .foregroundStyle(theme.textSecondary)
                        }
                        if prefs.showModifiedDate && file.modifiedMs > 0 {
                            Text(DeckVaultFormatters.formatDateTime(file.modifiedMs))
                                .font(.caption2)
                                .foregroundStyle(theme.textSecondary)
                                .lineLimit(1)
                        }
                    }

                    GeometryReader { geo in
                        ZStack(alignment: .leading) {
                            Capsule().fill(theme.elevatedSurface)
                            Capsule()
                                .fill(sizeFrac > 0.65 ? theme.tertiary : theme.primary)
                                .frame(width: max(3, geo.size.width * sizeFrac))
                        }
                    }
                    .frame(height: compact ? 3 : 4)
                }

                Menu {
                    fileContextMenu(file)
                } label: {
                    Image(systemName: "ellipsis")
                        .rotationEffect(.degrees(90))
                        .font(.caption)
                        .foregroundStyle(theme.textSecondary)
                        .padding(8)
                }
            }
            .padding(compact ? 7 : 10)
            .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: compact ? 12 : 14))
            .overlay(RoundedRectangle(cornerRadius: compact ? 12 : 14).stroke(isSel ? theme.primary : theme.hairlineBorder, lineWidth: isSel ? 2 : 1))
        }
        .contextMenu { fileContextMenu(file) }
    }
}

private struct FoldersDrawerSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS
    @Environment(\.dismiss) private var dismiss

    private var sortLabel: String {
        switch prefs.treeSortMode {
        case "date": return "Date ↓"
        case "name": return "A–Z"
        default: return "Size ↓"
        }
    }

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            VStack(spacing: 0) {
                HStack(spacing: 8) {
                    if !store.parentPath.isEmpty {
                        Button {
                            Task { await store.loadFolder(path: store.parentPath) }
                        } label: {
                            Image(systemName: "arrow.up")
                                .font(.caption.weight(.bold))
                                .padding(8)
                                .background(theme.elevatedSurface, in: Circle())
                                .foregroundStyle(theme.textPrimary)
                        }
                    }
                    VStack(alignment: .leading, spacing: 2) {
                        Text(store.currentPath.isEmpty ? "Select a folder" : store.currentPath)
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(theme.textPrimary)
                            .lineLimit(1)
                            .truncationMode(.head)
                        if store.currentFolderSizeBytes >= 0 {
                            Text("\(DeckVaultFormatters.formatBytes(store.currentFolderSizeBytes)) total")
                                .font(.caption2)
                                .foregroundStyle(theme.secondary)
                        }
                    }
                    Spacer()
                    Button {
                        Task { await store.rescanDisks() }
                    } label: {
                        Image(systemName: "arrow.clockwise")
                            .font(.subheadline)
                            .foregroundStyle(theme.textSecondary)
                    }
                }
                .padding(.horizontal, 16)
                .padding(.vertical, 10)
                .background(theme.panelSurface)

                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 8) {
                        Button(sortLabel) {
                            store.toggleTreeSort()
                        }
                        .font(.caption.weight(.semibold))
                        .padding(.horizontal, 11)
                        .padding(.vertical, 6)
                        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                        .overlay(RoundedRectangle(cornerRadius: 10).stroke(theme.hairlineBorder, lineWidth: 1))
                        .foregroundStyle(theme.textPrimary)

                        Button {
                            dismiss()
                            Task { await store.loadSpaceHogs() }
                        } label: {
                            Label("Space Hogs", systemImage: "sparkles")
                                .font(.caption.weight(.semibold))
                                .padding(.horizontal, 11)
                                .padding(.vertical, 6)
                                .background(theme.tertiaryContainer.opacity(0.75), in: RoundedRectangle(cornerRadius: 10))
                                .foregroundStyle(theme.onTertiaryContainer)
                        }

                        Button {
                            prefs.keepDrawerOpenOnNavigate.toggle()
                        } label: {
                            Text(prefs.keepDrawerOpenOnNavigate ? "Stay Open: On" : "Stay Open")
                                .font(.caption.weight(.semibold))
                                .padding(.horizontal, 11)
                                .padding(.vertical, 6)
                                .background(prefs.keepDrawerOpenOnNavigate ? theme.primaryContainer : theme.cardSurface, in: RoundedRectangle(cornerRadius: 10))
                                .overlay(RoundedRectangle(cornerRadius: 10).stroke(prefs.keepDrawerOpenOnNavigate ? theme.primary : theme.hairlineBorder, lineWidth: 1))
                                .foregroundStyle(prefs.keepDrawerOpenOnNavigate ? theme.onPrimaryContainer : theme.textPrimary)
                        }
                    }
                    .padding(.horizontal, 16)
                    .padding(.vertical, 8)
                }
                .background(theme.panelSurface)

                Divider().overlay(theme.hairlineBorder)

                List {
                    if !store.drives.isEmpty || !store.quickFolders.isEmpty {
                        Section("Drives & Quick Folders") {
                            ForEach(store.drives) { dr in
                                Button {
                                    if !prefs.keepDrawerOpenOnNavigate { dismiss() }
                                    Task { await store.loadFolder(path: dr.path) }
                                } label: {
                                    HStack {
                                        Image(systemName: "internaldrive.fill")
                                            .foregroundStyle(theme.primary)
                                        Text(dr.name)
                                            .foregroundStyle(theme.textPrimary)
                                        Spacer()
                                        Text("\(DeckVaultFormatters.formatBytes(dr.freeBytes)) free")
                                            .font(.caption)
                                            .foregroundStyle(theme.textSecondary)
                                    }
                                }
                                .listRowBackground(theme.cardSurface)
                            }
                            ForEach(store.quickFolders) { qf in
                                Button {
                                    if !prefs.keepDrawerOpenOnNavigate { dismiss() }
                                    Task { await store.loadFolder(path: qf.path) }
                                } label: {
                                    HStack {
                                        Image(systemName: "bolt.fill")
                                            .foregroundStyle(theme.secondary)
                                        Text(qf.name)
                                            .foregroundStyle(theme.textPrimary)
                                    }
                                }
                                .listRowBackground(theme.cardSurface)
                            }
                        }
                    }
                    Section("Subfolders") {
                        if store.treeFolders.isEmpty {
                            Text("No subfolders")
                                .foregroundStyle(theme.textSecondary)
                                .listRowBackground(theme.background)
                        } else {
                            ForEach(store.treeFolders) { folder in
                                Button {
                                    if !prefs.keepDrawerOpenOnNavigate {
                                        dismiss()
                                    }
                                    Task { await store.loadFolder(path: folder.path) }
                                } label: {
                                    VStack(alignment: .leading, spacing: 5) {
                                        HStack {
                                            Image(systemName: "folder.fill")
                                                .foregroundStyle(theme.primary)
                                            Text(folder.name)
                                                .foregroundStyle(theme.textPrimary)
                                                .lineLimit(1)
                                            Spacer()
                                            Text(prefs.treeSortMode == "date"
                                                 ? (folder.modifiedMs > 0 ? DeckVaultFormatters.formatDateTime(folder.modifiedMs) : "—")
                                                 : (folder.sizeBytes >= 0
                                                    ? DeckVaultFormatters.formatBytes(folder.sizeBytes)
                                                    : (folder.fileCount >= 0 ? "\(folder.fileCount) items" : "—")))
                                                .font(.caption)
                                                .foregroundStyle(theme.textSecondary)
                                        }
                                        if prefs.showSubfolderCounts && folder.fileCount >= 0 {
                                            Text("\(folder.fileCount) files")
                                                .font(.caption2)
                                                .foregroundStyle(theme.textSecondary)
                                        }
                                        if folder.percentOfParent > 0 {
                                            GeometryReader { geo in
                                                ZStack(alignment: .leading) {
                                                    Capsule().fill(theme.elevatedSurface)
                                                    Capsule()
                                                        .fill(theme.primary)
                                                        .frame(width: max(3, geo.size.width * min(1.0, folder.percentOfParent / 100.0)))
                                                }
                                            }
                                            .frame(height: 3)
                                        }
                                    }
                                    .padding(.vertical, 2)
                                }
                                .listRowBackground(theme.cardSurface)
                            }
                        }
                    }
                }
                .scrollContentBackground(.hidden)
                .background(theme.background)
            }
            .navigationTitle("Folders")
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

struct CachedThumbView: View {
    let host: SavedHostIOS
    let file: FileItemIOS
    let width: Int
    @State private var image: UIImage?

    var body: some View {
        Group {
            if let image = image {
                Image(uiImage: image)
                    .resizable()
                    .scaledToFill()
            } else {
                ZStack {
                    Color.black
                    ProgressView()
                        .scaleEffect(0.7)
                }
            }
        }
        .task(id: "\(host.hostId)|\(file.path)|\(file.modifiedMs)|\(width)") {
            self.image = await ThumbnailCacheIOS.shared.loadImage(host: host, file: file, width: width)
        }
    }
}

struct VideoPlayerItem: Identifiable {
    let id = UUID()
    let file: FileItemIOS
    let url: URL?
    let fallbackURL: URL?
    let token: String
    let isLocalPhotoAsset: Bool
    var playlist: [FileItemIOS] = []
    var initialIndex: Int = 0
    var openEditorInitially: Bool = false
}

struct ImageGalleryContext: Identifiable {
    let id = UUID()
    let images: [FileItemIOS]
    let initialIndex: Int
}

struct ShareURLItem: Identifiable {
    let id = UUID()
    let url: URL
}

struct VideoScrubThumbIOS: View {
    let host: SavedHostIOS
    let file: FileItemIOS
    let storyboardURL: URL
    let accent: Color

    @State private var sheetImage: UIImage? = nil
    @State private var isLoadingSheet = false
    @State private var isScrubbing = false
    @State private var scrubFrac: Double = 0

    private func croppedFrame(from img: UIImage, index: Int) -> UIImage? {
        guard let cg = img.cgImage else { return nil }
        let cols = 4, rows = 4
        let idx = max(0, min(15, index))
        let c = idx % cols, r = idx / cols
        let cw = cg.width / cols, ch = cg.height / rows
        let rect = CGRect(x: c * cw, y: r * ch, width: cw, height: ch)
        guard let sub = cg.cropping(to: rect) else { return nil }
        return UIImage(cgImage: sub)
    }

    var body: some View {
        GeometryReader { geo in
            ZStack {
                CachedThumbView(host: host, file: file, width: 420)
                    .frame(width: geo.size.width, height: geo.size.height)
                    .clipped()

                if isScrubbing, let sheet = sheetImage,
                   let frame = croppedFrame(from: sheet, index: Int(scrubFrac * 16.0)) {
                    Image(uiImage: frame)
                        .resizable()
                        .scaledToFill()
                        .frame(width: geo.size.width, height: geo.size.height)
                        .clipped()
                }

                if isScrubbing {
                    VStack {
                        HStack {
                            Spacer()
                            if let dur = file.meta?.durationMs, dur > 0 {
                                let curMs = Int64(Double(dur) * scrubFrac)
                                Text("\(DeckVaultFormatters.formatDuration(curMs)) / \(DeckVaultFormatters.formatDuration(dur))")
                                    .font(.system(size: 10, weight: .bold, design: .monospaced))
                                    .padding(.horizontal, 6)
                                    .padding(.vertical, 2)
                                    .background(Color.black.opacity(0.84), in: RoundedRectangle(cornerRadius: 6))
                                    .foregroundStyle(.white)
                            }
                        }
                        .padding(6)
                        Spacer()
                        ZStack(alignment: .leading) {
                            Rectangle().fill(Color.black.opacity(0.55)).frame(height: 3.5)
                            Rectangle().fill(accent).frame(width: max(0, geo.size.width * scrubFrac), height: 3.5)
                        }
                    }
                }
            }
            .contentShape(Rectangle())
            .gesture(
                DragGesture(minimumDistance: 10)
                    .onChanged { val in
                        let w = max(1.0, geo.size.width)
                        scrubFrac = max(0.0, min(0.999, val.location.x / w))
                        isScrubbing = true
                        if sheetImage == nil && !isLoadingSheet {
                            isLoadingSheet = true
                            Task {
                                if let (data, resp) = try? await URLSession.shared.data(from: storyboardURL),
                                   (resp as? HTTPURLResponse)?.statusCode == 200,
                                   let ui = UIImage(data: data) {
                                    await MainActor.run {
                                        self.sheetImage = ui
                                        self.isLoadingSheet = false
                                    }
                                } else {
                                    await MainActor.run { self.isLoadingSheet = false }
                                }
                            }
                        }
                    }
                    .onEnded { _ in
                        isScrubbing = false
                    }
            )
        }
    }
}

private struct JobsTabView: View {
    @ObservedObject var store: DeckVaultClientStore
    @EnvironmentObject var prefs: DeckVaultPrefsIOS

    var body: some View {
        let theme = prefs.theme
        NavigationStack {
            ZStack {
                theme.background.ignoresSafeArea()

                if store.jobs.isEmpty {
                    VStack(spacing: 12) {
                        Image(systemName: "tray.full")
                            .font(.system(size: 40))
                            .foregroundStyle(theme.textSecondary)
                        Text("No Jobs Queued")
                            .font(.headline)
                            .foregroundStyle(theme.textPrimary)
                        Text("Videos you convert or save to iPhone Photos appear here and run one after another so nothing gets cancelled.")
                            .font(.caption)
                            .foregroundStyle(theme.textSecondary)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 32)
                    }
                } else {
                    ScrollView {
                        LazyVStack(spacing: 10) {
                            HStack {
                                let active = store.activeJobsCount
                                let done = store.jobs.filter { $0.status == .done }.count
                                Text("\(active) active • \(done) done • \(store.jobs.count) total")
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(theme.textSecondary)
                                Spacer()
                                if store.jobs.contains(where: { !$0.status.isActive }) {
                                    Button("Clear Done") {
                                        store.clearFinishedJobs()
                                    }
                                    .font(.caption.weight(.semibold))
                                    .foregroundStyle(theme.primary)
                                }
                            }
                            .padding(.horizontal, 4)

                            ForEach(store.jobs.reversed()) { job in
                                jobCard(job, theme: theme)
                            }
                        }
                        .padding(14)
                    }
                }
            }
            .navigationTitle("Jobs & Queue")
            .navigationBarTitleDisplayMode(.inline)
        }
    }

    @ViewBuilder
    private func jobCard(_ job: QueueJobItemIOS, theme: DeckThemeTokens) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .top, spacing: 10) {
                Image(systemName: job.file.isVideo ? "film" : "photo")
                    .font(.title3)
                    .foregroundStyle(theme.primary)
                    .frame(width: 28, height: 28)

                VStack(alignment: .leading, spacing: 3) {
                    Text(job.file.name)
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(theme.textPrimary)
                        .lineLimit(1)

                    HStack(spacing: 6) {
                        Text(job.kindLabel)
                            .font(.caption2.weight(.semibold))
                            .foregroundStyle(theme.primary)
                        Text("•")
                            .font(.caption2)
                            .foregroundStyle(theme.textSecondary)
                        Text(job.host.name)
                            .font(.caption2)
                            .foregroundStyle(theme.textSecondary)
                            .lineLimit(1)
                    }
                }

                Spacer(minLength: 6)

                statusBadge(job.status, theme: theme)
            }

            if job.status == .running {
                if let p = job.progress {
                    ProgressView(value: p)
                        .tint(theme.primary)
                } else {
                    ProgressView()
                        .tint(theme.primary)
                }
            }

            Text(job.statusMessage)
                .font(.caption)
                .foregroundStyle(job.status == .failed ? Color.red : theme.textSecondary)
                .lineLimit(2)

            if job.status.isActive || job.status == .failed || job.status == .cancelled {
                HStack(spacing: 10) {
                    Spacer()
                    if job.status.isActive {
                        Button(role: .destructive) {
                            store.cancelJob(id: job.id)
                        } label: {
                            Label("Cancel", systemImage: "xmark.circle")
                                .font(.caption.weight(.semibold))
                        }
                        .buttonStyle(.bordered)
                    } else if job.status == .failed || job.status == .cancelled {
                        Button {
                            store.retryJob(id: job.id)
                        } label: {
                            Label("Retry", systemImage: "arrow.clockwise")
                                .font(.caption.weight(.semibold))
                        }
                        .buttonStyle(.bordered)
                        .tint(theme.primary)
                    }
                }
            }
        }
        .padding(12)
        .background(theme.cardSurface, in: RoundedRectangle(cornerRadius: 14))
        .overlay(
            RoundedRectangle(cornerRadius: 14)
                .stroke(job.status == .running ? theme.primary.opacity(0.7) : theme.hairlineBorder, lineWidth: 1)
        )
    }

    @ViewBuilder
    private func statusBadge(_ status: JobStatusIOS, theme: DeckThemeTokens) -> some View {
        let color: Color = {
            switch status {
            case .queued: return .orange
            case .running: return theme.primary
            case .done: return .green
            case .failed: return .red
            case .cancelled: return theme.textSecondary
            }
        }()
        Text(status.label)
            .font(.caption2.weight(.bold))
            .foregroundStyle(color)
            .padding(.horizontal, 8)
            .padding(.vertical, 3)
            .background(color.opacity(0.16), in: Capsule())
    }
}
