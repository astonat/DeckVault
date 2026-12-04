import AVKit
import PhotosUI
import SwiftUI
import UniformTypeIdentifiers

private enum OledTheme {
    static let bg = Color(red: 5.0 / 255.0, green: 6.0 / 255.0, blue: 8.0 / 255.0)
    static let surface = Color(red: 17.0 / 255.0, green: 21.0 / 255.0, blue: 30.0 / 255.0)
    static let elevated = Color(red: 25.0 / 255.0, green: 31.0 / 255.0, blue: 44.0 / 255.0)
    static let border = Color.white.opacity(0.08)
    static let primary = Color(red: 59.0 / 255.0, green: 130.0 / 255.0, blue: 246.0 / 255.0)
}

struct DeckVaultRootView: View {
    @ObservedObject var peerServer: DeckVaultPeerServer
    @ObservedObject var store: DeckVaultClientStore

    var body: some View {
        ZStack(alignment: .top) {
            TabView {
                BrowseTabView(store: store)
                    .tabItem { Label("Browse", systemImage: "folder.fill") }

                AllDrivesTabView(store: store)
                    .tabItem { Label("All Drives", systemImage: "internaldrive.fill") }

                ShareTabView(peerServer: peerServer)
                    .tabItem { Label("Share", systemImage: "antenna.radiowaves.left.and.right") }
            }
            .tint(OledTheme.primary)

            if !store.uploadProgressText.isEmpty || !store.toastMessage.isEmpty {
                let text = !store.uploadProgressText.isEmpty ? store.uploadProgressText : store.toastMessage
                Text(text)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 14)
                    .padding(.vertical, 8)
                    .background(OledTheme.elevated, in: Capsule())
                    .overlay(Capsule().stroke(OledTheme.primary.opacity(0.6), lineWidth: 1))
                    .padding(.top, 8)
                    .transition(.opacity)
            }
        }
        .background(OledTheme.bg)
    }
}

private struct BrowseTabView: View {
    @ObservedObject var store: DeckVaultClientStore

    @State private var showPairSheet = false
    @State private var showFoldersSheet = false
    @State private var showPhotosPicker = false
    @State private var showFilesImporter = false
    @State private var showNewFolderAlert = false
    @State private var newFolderName = ""

    @State private var renameTarget: FileItemIOS?
    @State private var renameText = ""

    @State private var pickerItems: [PhotosPickerItem] = []
    @State private var activeVideoItem: VideoPlayerItem?
    @State private var activeImageItem: FileItemIOS?
    @State private var shareURLItem: ShareURLItem?

    private let gridColumns = [GridItem(.adaptive(minimum: 155), spacing: 10)]

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                hostHeaderBar
                if store.activeHost != nil {
                    drivesAndQuickStrip
                    controlsBar
                }
                mainContent
            }
            .background(OledTheme.bg)
            .navigationBarHidden(true)
        }
        .sheet(isPresented: $showPairSheet) {
            PairDeviceSheet(store: store)
        }
        .sheet(isPresented: $showFoldersSheet) {
            FoldersDrawerSheet(store: store)
        }
        .photosPicker(isPresented: $showPhotosPicker, selection: $pickerItems, matching: .any(of: [.images, .videos]))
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
        .sheet(item: $activeVideoItem) { item in
            VideoPlayerSheet(url: item.url, title: item.title)
        }
        .sheet(item: $activeImageItem) { file in
            ImageViewerSheet(store: store, file: file)
        }
        .sheet(item: $shareURLItem) { item in
            ActivityShareSheet(activityItems: [item.url])
        }
    }

    private var hostHeaderBar: some View {
        HStack(spacing: 8) {
            Menu {
                ForEach(store.savedHosts) { h in
                    Button {
                        store.selectHost(h)
                    } label: {
                        Label("\(h.name) (\(h.os))", systemImage: h.hostId == store.activeHost?.hostId ? "checkmark.circle.fill" : "desktopcomputer")
                    }
                }
                if let cur = store.activeHost {
                    Divider()
                    Button {
                        Task {
                            let count = await store.syncFleet(from: cur)
                            store.showToast(count > 0 ? "Synced \(count) device(s)" : "No extra paired devices found")
                        }
                    } label: {
                        Label("Sync All Devices from \(cur.name)", systemImage: "arrow.triangle.2.circlepath")
                    }
                    Button(role: .destructive) {
                        store.removeHost(cur)
                    } label: {
                        Label("Disconnect \(cur.name)", systemImage: "trash")
                    }
                }
            } label: {
                HStack(spacing: 6) {
                    Image(systemName: "desktopcomputer")
                        .foregroundStyle(OledTheme.primary)
                    Text(store.activeHost?.name ?? "No Device Paired")
                        .font(.subheadline.weight(.bold))
                        .foregroundStyle(.white)
                        .lineLimit(1)
                    Image(systemName: "chevron.down")
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                }
                .padding(.horizontal, 12)
                .padding(.vertical, 7)
                .background(OledTheme.surface, in: Capsule())
                .overlay(Capsule().stroke(OledTheme.border, lineWidth: 1))
            }

            Spacer()

            if store.activeHost != nil {
                Button {
                    showFoldersSheet = true
                } label: {
                    Label("Folders", systemImage: "sidebar.left")
                        .font(.caption.weight(.semibold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 7)
                        .background(OledTheme.surface, in: Capsule())
                        .overlay(Capsule().stroke(OledTheme.border, lineWidth: 1))
                }
            }

            Button {
                showPairSheet = true
            } label: {
                Image(systemName: "plus.circle.fill")
                    .font(.title3)
                    .foregroundStyle(OledTheme.primary)
            }
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
    }

    private var drivesAndQuickStrip: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(store.drives) { dr in
                    Button {
                        Task { await store.loadFolder(path: dr.path) }
                    } label: {
                        HStack(spacing: 5) {
                            Image(systemName: "internaldrive")
                            Text(dr.name)
                        }
                        .font(.caption.weight(.semibold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(store.currentPath == dr.path ? OledTheme.primary.opacity(0.25) : OledTheme.surface, in: Capsule())
                        .overlay(Capsule().stroke(store.currentPath == dr.path ? OledTheme.primary : OledTheme.border, lineWidth: 1))
                    }
                    .foregroundStyle(.white)
                }
                ForEach(store.quickFolders) { qf in
                    Button {
                        Task { await store.loadFolder(path: qf.path) }
                    } label: {
                        HStack(spacing: 5) {
                            Image(systemName: "bolt.fill")
                                .foregroundStyle(OledTheme.primary)
                            Text(qf.name)
                        }
                        .font(.caption.weight(.semibold))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                        .background(store.currentPath == qf.path ? OledTheme.primary.opacity(0.25) : OledTheme.surface, in: Capsule())
                        .overlay(Capsule().stroke(store.currentPath == qf.path ? OledTheme.primary : OledTheme.border, lineWidth: 1))
                    }
                    .foregroundStyle(.white)
                }
            }
            .padding(.horizontal, 12)
            .padding(.bottom, 6)
        }
    }

    private var controlsBar: some View {
        VStack(spacing: 6) {
            HStack(spacing: 8) {
                Button {
                    store.goUp()
                } label: {
                    Image(systemName: "arrow.up")
                        .font(.caption.weight(.bold))
                        .padding(8)
                        .background(OledTheme.surface, in: Circle())
                }
                .disabled(store.parentPath.isEmpty)
                .foregroundStyle(store.parentPath.isEmpty ? Color.gray : Color.white)

                Text(store.currentPath.isEmpty ? "Select a drive" : store.currentPath)
                    .font(.caption)
                    .foregroundStyle(.secondary)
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
                        .background(OledTheme.primary, in: Capsule())
                        .foregroundStyle(.white)
                }
            }
            .padding(.horizontal, 12)

            HStack(spacing: 8) {
                HStack(spacing: 6) {
                    Image(systemName: "magnifyingglass")
                        .foregroundStyle(.secondary)
                    TextField("Search folder...", text: $store.searchQuery)
                        .textFieldStyle(.plain)
                        .font(.caption)
                        .foregroundStyle(.white)
                        .onSubmit {
                            if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        }
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 7)
                .background(OledTheme.surface, in: RoundedRectangle(cornerRadius: 10))
                .overlay(RoundedRectangle(cornerRadius: 10).stroke(OledTheme.border, lineWidth: 1))

                Menu {
                    ForEach([("size:desc", "Size ↓"), ("date:desc", "Newest"), ("name:asc", "Name A–Z")], id: \.0) { key, label in
                        Button {
                            store.mainSortMode = key
                            if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        } label: {
                            Label(label, systemImage: store.mainSortMode == key ? "checkmark" : "")
                        }
                    }
                } label: {
                    Image(systemName: "arrow.up.arrow.down")
                        .font(.caption.weight(.semibold))
                        .padding(8)
                        .background(OledTheme.surface, in: RoundedRectangle(cornerRadius: 10))
                        .foregroundStyle(.white)
                }

                Button {
                    store.viewMode = store.viewMode == "grid" ? "list" : "grid"
                } label: {
                    Image(systemName: store.viewMode == "grid" ? "list.bullet" : "square.grid.2x2")
                        .font(.caption.weight(.semibold))
                        .padding(8)
                        .background(OledTheme.surface, in: RoundedRectangle(cornerRadius: 10))
                        .foregroundStyle(.white)
                }
            }
            .padding(.horizontal, 12)

            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 6) {
                    ForEach([("all", "All"), ("video", "Video"), ("image", "Images"), ("audio", "Audio"), ("large", "100MB+")], id: \.0) { key, label in
                        Button {
                            store.mediaFilter = key
                            if !store.currentPath.isEmpty {
                                Task { await store.loadFolder(path: store.currentPath) }
                            }
                        } label: {
                            Text(label)
                                .font(.caption2.weight(.semibold))
                                .padding(.horizontal, 10)
                                .padding(.vertical, 5)
                                .background(store.mediaFilter == key ? OledTheme.primary : OledTheme.surface, in: Capsule())
                                .foregroundStyle(.white)
                        }
                    }
                }
                .padding(.horizontal, 12)
                .padding(.bottom, 6)
            }
        }
    }

    @ViewBuilder
    private var mainContent: some View {
        if store.activeHost == nil {
            VStack(spacing: 14) {
                Spacer()
                Image(systemName: "ipad.and.iphone")
                    .font(.system(size: 46))
                    .foregroundStyle(OledTheme.primary)
                Text("Pair Your PC, Fold or Tablet")
                    .font(.headline)
                    .foregroundStyle(.white)
                Text("Scan your local Wi-Fi or enter your PC's IP and 6-digit PIN to browse drives, stream videos, and transfer iPhone photos.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                    .padding(.horizontal, 28)
                Button("Pair Device") { showPairSheet = true }
                    .buttonStyle(.borderedProminent)
                    .tint(OledTheme.primary)
                Spacer()
            }
        } else if store.isLoading && store.files.isEmpty && store.listFolders.isEmpty {
            VStack {
                Spacer()
                ProgressView("Loading...")
                    .tint(OledTheme.primary)
                    .foregroundStyle(.secondary)
                Spacer()
            }
        } else {
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 10) {
                    if !store.listFolders.isEmpty {
                        ForEach(store.listFolders) { folder in
                            Button {
                                Task { await store.loadFolder(path: folder.path) }
                            } label: {
                                HStack(spacing: 10) {
                                    Image(systemName: "folder.fill")
                                        .foregroundStyle(OledTheme.primary)
                                    Text(folder.name)
                                        .font(.subheadline.weight(.semibold))
                                        .foregroundStyle(.white)
                                        .lineLimit(1)
                                    Spacer()
                                    Text(DeckVaultFormatters.formatBytes(folder.sizeBytes))
                                        .font(.caption)
                                        .foregroundStyle(.secondary)
                                    Image(systemName: "chevron.right")
                                        .font(.caption2)
                                        .foregroundStyle(.secondary)
                                }
                                .padding(12)
                                .background(OledTheme.surface, in: RoundedRectangle(cornerRadius: 12))
                                .overlay(RoundedRectangle(cornerRadius: 12).stroke(OledTheme.border, lineWidth: 1))
                            }
                        }
                    }

                    if store.viewMode == "grid" {
                        LazyVGrid(columns: gridColumns, spacing: 10) {
                            ForEach(store.files) { file in
                                fileGridCard(file)
                            }
                        }
                    } else {
                        ForEach(store.files) { file in
                            fileListRow(file)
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
        if file.mediaType == "image" {
            activeImageItem = file
        } else if file.mediaType == "video" || file.mediaType == "audio" {
            if let url = store.streamURL(for: file) {
                activeVideoItem = VideoPlayerItem(url: url, title: file.name)
            }
        } else {
            Task {
                if let local = await store.downloadToTemp(file: file) {
                    shareURLItem = ShareURLItem(url: local)
                }
            }
        }
    }

    @ViewBuilder
    private func fileContextMenu(_ file: FileItemIOS) -> some View {
        Button {
            openFile(file)
        } label: {
            Label("Open", systemImage: "play.circle")
        }
        if file.mediaType == "image" || file.mediaType == "video" {
            Button {
                Task { await store.saveFileToPhotos(file: file) }
            } label: {
                Label("Save to iPhone Photos", systemImage: "square.and.arrow.down")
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
            renameText = file.name
            renameTarget = file
        } label: {
            Label("Rename", systemImage: "pencil")
        }
        Button(role: .destructive) {
            Task { await store.deleteItem(path: file.path, permanent: false) }
        } label: {
            Label("Move to Recycle Bin", systemImage: "trash")
        }
    }

    private func fileGridCard(_ file: FileItemIOS) -> some View {
        Button {
            openFile(file)
        } label: {
            VStack(alignment: .leading, spacing: 6) {
                ZStack(alignment: .bottomTrailing) {
                    if (file.mediaType == "video" || file.mediaType == "image"),
                       let thumbURL = store.thumbnailURL(for: file, width: 360) {
                        AuthedAsyncImage(url: thumbURL, token: store.activeHost?.token ?? "")
                            .frame(height: 104)
                            .frame(maxWidth: .infinity)
                            .clipped()
                    } else {
                        ZStack {
                            Color.black
                            Image(systemName: file.mediaType == "audio" ? "music.note" : "doc.fill")
                                .font(.title2)
                                .foregroundStyle(OledTheme.primary)
                        }
                        .frame(height: 104)
                    }

                    if let dur = file.meta?.durationMs, dur > 0 {
                        Text(DeckVaultFormatters.formatDuration(dur))
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(.white)
                            .padding(.horizontal, 6)
                            .padding(.vertical, 2)
                            .background(Color.black.opacity(0.75), in: RoundedRectangle(cornerRadius: 6))
                            .padding(5)
                    }
                }
                .background(Color.black)
                .clipShape(RoundedRectangle(cornerRadius: 10))

                Text(file.name)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(.white)
                    .lineLimit(1)

                HStack {
                    Text(DeckVaultFormatters.formatBytes(file.sizeBytes))
                    Spacer()
                    Text(DeckVaultFormatters.formatDateTime(file.modifiedMs))
                }
                .font(.caption2)
                .foregroundStyle(.secondary)
                .lineLimit(1)
            }
            .padding(8)
            .background(OledTheme.surface, in: RoundedRectangle(cornerRadius: 14))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(OledTheme.border, lineWidth: 1))
        }
        .contextMenu { fileContextMenu(file) }
    }

    private func fileListRow(_ file: FileItemIOS) -> some View {
        Button {
            openFile(file)
        } label: {
            HStack(spacing: 10) {
                if (file.mediaType == "video" || file.mediaType == "image"),
                   let thumbURL = store.thumbnailURL(for: file, width: 180) {
                    AuthedAsyncImage(url: thumbURL, token: store.activeHost?.token ?? "")
                        .frame(width: 64, height: 42)
                        .clipShape(RoundedRectangle(cornerRadius: 8))
                } else {
                    ZStack {
                        Color.black
                        Image(systemName: file.mediaType == "audio" ? "music.note" : "doc.fill")
                            .foregroundStyle(OledTheme.primary)
                    }
                    .frame(width: 64, height: 42)
                    .clipShape(RoundedRectangle(cornerRadius: 8))
                }

                VStack(alignment: .leading, spacing: 3) {
                    Text(file.name)
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(.white)
                        .lineLimit(1)
                    Text("\(DeckVaultFormatters.formatBytes(file.sizeBytes)) • \(DeckVaultFormatters.formatDateTime(file.modifiedMs))")
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }
                Spacer()
            }
            .padding(10)
            .background(OledTheme.surface, in: RoundedRectangle(cornerRadius: 12))
            .overlay(RoundedRectangle(cornerRadius: 12).stroke(OledTheme.border, lineWidth: 1))
        }
        .contextMenu { fileContextMenu(file) }
    }
}

private struct FoldersDrawerSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @Environment(\.dismiss) private var dismiss

    private var sortLabel: String {
        switch store.treeSortMode {
        case "date": return "Date ↓"
        case "name": return "A–Z"
        default: return "Size ↓"
        }
    }

    var body: some View {
        NavigationStack {
            List {
                if store.treeFolders.isEmpty {
                    Text("No subfolders")
                        .foregroundStyle(.secondary)
                } else {
                    ForEach(store.treeFolders) { folder in
                        Button {
                            dismiss()
                            Task { await store.loadFolder(path: folder.path) }
                        } label: {
                            HStack {
                                Image(systemName: "folder.fill")
                                    .foregroundStyle(OledTheme.primary)
                                Text(folder.name)
                                    .foregroundStyle(.white)
                                    .lineLimit(1)
                                Spacer()
                                Text(store.treeSortMode == "date"
                                     ? (folder.modifiedMs > 0 ? DeckVaultFormatters.formatDateTime(folder.modifiedMs) : "—")
                                     : DeckVaultFormatters.formatBytes(folder.sizeBytes))
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                        }
                    }
                }
            }
            .navigationTitle("Folders")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button(sortLabel) {
                        store.toggleTreeSort()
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

private struct PairDeviceSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    @Environment(\.dismiss) private var dismiss

    @State private var pinInput = ""
    @State private var ipInput = ""
    @State private var isConnecting = false
    @State private var showManualIP = false

    var body: some View {
        NavigationStack {
            List {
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
                    .tint(OledTheme.primary)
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
                                .foregroundStyle(.secondary)
                        }
                    } else if store.discoveredDevices.isEmpty {
                        Text("No devices found yet. Tap Scan Wi-Fi.")
                            .font(.caption)
                            .foregroundStyle(.secondary)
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
                                            .foregroundStyle(.secondary)
                                    }
                                    Spacer()
                                    Text("Select")
                                        .font(.caption.weight(.semibold))
                                        .foregroundStyle(OledTheme.primary)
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
            .navigationTitle("Pair & Sync Devices")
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

private struct AllDrivesTabView: View {
    @ObservedObject var store: DeckVaultClientStore

    var body: some View {
        NavigationStack {
            List(store.allSnapshots) { snap in
                Section("\(snap.hostName) (\(snap.os))") {
                    ForEach(snap.drives) { dr in
                        VStack(alignment: .leading, spacing: 6) {
                            HStack {
                                Text(dr.name)
                                    .font(.subheadline.weight(.semibold))
                                Spacer()
                                Text("\(DeckVaultFormatters.formatBytes(dr.freeBytes)) free / \(DeckVaultFormatters.formatBytes(dr.totalBytes))")
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                            if dr.totalBytes > 0 {
                                let ratio = min(1.0, max(0.0, Double(dr.usedBytes) / Double(dr.totalBytes)))
                                ProgressView(value: ratio)
                                    .tint(OledTheme.primary)
                            }
                        }
                        .padding(.vertical, 3)
                    }
                }
            }
            .navigationTitle("All Drives")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        Task {
                            await store.refreshAllDrives(
                                localFree: DeckVaultPeerServer.freeDiskBytes(),
                                localTotal: DeckVaultPeerServer.totalDiskBytes()
                            )
                        }
                    } label: {
                        Image(systemName: "arrow.clockwise")
                    }
                }
            }
            .onAppear {
                Task {
                    await store.refreshAllDrives(
                        localFree: DeckVaultPeerServer.freeDiskBytes(),
                        localTotal: DeckVaultPeerServer.totalDiskBytes()
                    )
                }
            }
        }
    }
}

private struct ShareTabView: View {
    @ObservedObject var peerServer: DeckVaultPeerServer

    var body: some View {
        NavigationStack {
            List {
                Section("Share This iPhone With PC, Fold & Tab") {
                    LabeledContent("Status", value: peerServer.isRunning ? "Online (:48720)" : "Starting...")
                    LabeledContent("LAN IP", value: peerServer.ips.first ?? "Wi-Fi IP unavailable")
                    LabeledContent("6-Digit PIN", value: peerServer.pin)
                    Button("Generate New PIN") {
                        peerServer.rotatePin()
                    }
                }

                Section("Permissions") {
                    LabeledContent("Photos Library", value: peerServer.photosAuthorized ? "Authorized" : "Not Granted")
                    if !peerServer.photosAuthorized {
                        Button("Grant Photos Access") {
                            peerServer.requestPhotosPermission()
                        }
                    }
                }
            }
            .navigationTitle("iPhone Server")
        }
    }
}

private struct AuthedAsyncImage: View {
    let url: URL
    let token: String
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
        .task(id: url) {
            var req = URLRequest(url: url)
            req.setValue(token, forHTTPHeaderField: "X-DeckVault-Token")
            req.timeoutInterval = 12
            if let (data, _) = try? await URLSession.shared.data(for: req),
               let img = UIImage(data: data) {
                await MainActor.run { self.image = img }
            }
        }
    }
}

private struct VideoPlayerSheet: View {
    let url: URL
    let title: String
    @Environment(\.dismiss) private var dismiss
    @State private var player: AVPlayer?

    var body: some View {
        NavigationStack {
            ZStack {
                Color.black.ignoresSafeArea()
                if let player = player {
                    VideoPlayer(player: player)
                        .ignoresSafeArea()
                }
            }
            .navigationTitle(title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") {
                        player?.pause()
                        dismiss()
                    }
                }
            }
            .onAppear {
                let p = AVPlayer(url: url)
                player = p
                p.play()
            }
            .onDisappear {
                player?.pause()
            }
        }
        .preferredColorScheme(.dark)
    }
}

private struct ImageViewerSheet: View {
    @ObservedObject var store: DeckVaultClientStore
    let file: FileItemIOS
    @Environment(\.dismiss) private var dismiss
    @State private var fullImage: UIImage?

    var body: some View {
        NavigationStack {
            ZStack {
                Color.black.ignoresSafeArea()
                if let img = fullImage {
                    Image(uiImage: img)
                        .resizable()
                        .scaledToFit()
                } else {
                    ProgressView("Loading image...")
                        .tint(OledTheme.primary)
                }
            }
            .navigationTitle(file.name)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button {
                        Task { await store.saveFileToPhotos(file: file) }
                    } label: {
                        Label("Save", systemImage: "square.and.arrow.down")
                    }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }
                }
            }
            .task {
                if let url = store.thumbnailURL(for: file, width: 1600),
                   let host = store.activeHost {
                    var req = URLRequest(url: url)
                    req.setValue(host.token, forHTTPHeaderField: "X-DeckVault-Token")
                    if let (data, _) = try? await URLSession.shared.data(for: req),
                       let img = UIImage(data: data) {
                        fullImage = img
                    }
                }
            }
        }
        .preferredColorScheme(.dark)
    }
}

private struct ActivityShareSheet: UIViewControllerRepresentable {
    let activityItems: [Any]

    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: activityItems, applicationActivities: nil)
    }

    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}

private struct VideoPlayerItem: Identifiable {
    let id = UUID()
    let url: URL
    let title: String
}

private struct ShareURLItem: Identifiable {
    let id = UUID()
    let url: URL
}
