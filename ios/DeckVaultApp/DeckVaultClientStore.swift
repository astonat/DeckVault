import Foundation
import Photos
import SwiftUI

@MainActor
final class DeckVaultClientStore: ObservableObject {
    @Published var savedHosts: [SavedHostIOS] = []
    @Published var activeHost: SavedHostIOS?
    @Published var discoveredDevices: [DiscoveredDeviceIOS] = []
    @Published var isScanningLAN = false

    @Published var drives: [DriveInfoIOS] = []
    @Published var quickFolders: [QuickFolderIOS] = []
    @Published var treeFolders: [FolderItemIOS] = []
    @Published var listFolders: [FolderItemIOS] = []
    @Published var files: [FileItemIOS] = []

    @Published var currentPath: String = ""
    @Published var parentPath: String = ""
    @Published var treeSortMode: String = "size"
    @Published var mainSortMode: String = "size:desc"
    @Published var mediaFilter: String = "all"
    @Published var searchQuery: String = ""
    @Published var viewMode: String = "grid"

    @Published var isLoading = false
    @Published var uploadProgressText: String = ""
    @Published var toastMessage: String = ""
    @Published var allSnapshots: [DriveSnapshotIOS] = []

    @Published var isSelectMode = false
    @Published var selectedPaths: Set<String> = []

    private let hostsKey = "dv_saved_hosts_v1"
    private let treeSortKey = "dv_ios_tree_sort"
    private var browseGen: Int = 0
    private var treeGen: Int = 0

    init() {
        let savedSort = UserDefaults.standard.string(forKey: treeSortKey) ?? "size"
        self.treeSortMode = ["size", "date", "name"].contains(savedSort) ? savedSort : "size"
    }

    func loadSavedHosts() {
        guard let raw = UserDefaults.standard.data(forKey: hostsKey),
              let list = try? JSONDecoder().decode([SavedHostIOS].self, from: raw) else { return }
        savedHosts = list
        if activeHost == nil, let first = list.first {
            selectHost(first)
        }
    }

    private func persistHosts() {
        if let encoded = try? JSONEncoder().encode(savedHosts) {
            UserDefaults.standard.set(encoded, forKey: hostsKey)
        }
    }

    func showToast(_ msg: String) {
        toastMessage = msg
        Task {
            try? await Task.sleep(nanoseconds: 2_800_000_000)
            if self.toastMessage == msg {
                self.toastMessage = ""
            }
        }
    }

    func scanLanDevices() async {
        isScanningLAN = true
        let found = await LanDiscoveryIOS.discover()
        discoveredDevices = found
        isScanningLAN = false
    }

    func pair(ip: String, port: Int = 48720, pin: String) async -> Bool {
        let cleanIP = ip.trimmingCharacters(in: .whitespacesAndNewlines)
        let cleanPIN = pin.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !cleanIP.isEmpty, !cleanPIN.isEmpty,
              let url = URL(string: "http://\(cleanIP):\(port)/api/pair") else {
            showToast("Enter IP and 6-digit PIN")
            return false
        }
        var req = URLRequest(url: url)
        req.httpMethod = "POST"
        req.timeoutInterval = 6
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: ["pin": cleanPIN, "clientName": DeckVaultPeerServer.currentDeviceName()])
        do {
            let (data, resp) = try await URLSession.shared.data(for: req)
            let code = (resp as? HTTPURLResponse)?.statusCode ?? 500
            guard code == 200 else {
                showToast("Pairing rejected (check PIN)")
                return false
            }
            let obj = try JSONDecoder().decode(PairResponseIOS.self, from: data)
            let host = SavedHostIOS(
                hostId: obj.hostId ?? UUID().uuidString,
                name: obj.deviceName ?? cleanIP,
                ip: cleanIP,
                port: port,
                token: obj.token,
                os: obj.os ?? "Windows",
                ffmpeg: obj.ffmpeg ?? false
            )
            savedHosts.removeAll { $0.hostId == host.hostId }
            savedHosts.insert(host, at: 0)
            persistHosts()
            selectHost(host)
            let syncedCount = await syncFleet(from: host)
            if syncedCount > 0 {
                showToast("Connected to \(host.name) + synced \(syncedCount) device(s)")
            } else {
                showToast("Connected to \(host.name)")
            }
            return true
        } catch {
            showToast("Pair failed: \(error.localizedDescription)")
            return false
        }
    }

    func pairWithPinOnly(pin: String) async -> Bool {
        let cleanPIN = pin.trimmingCharacters(in: .whitespacesAndNewlines)
        guard cleanPIN.count == 6 else {
            showToast("Enter your 6-digit PIN")
            return false
        }
        await scanLanDevices()
        if discoveredDevices.isEmpty {
            showToast("No DeckVault devices found on Wi-Fi")
            return false
        }
        for dev in discoveredDevices {
            for ip in dev.ips where !ip.isEmpty {
                if await pair(ip: ip, port: dev.port, pin: cleanPIN) {
                    return true
                }
            }
        }
        showToast("No device matched PIN \(cleanPIN)")
        return false
    }

    @discardableResult
    func syncFleet(from host: SavedHostIOS) async -> Int {
        guard let req = authedRequest(host: host, route: "/api/fleet/sync", timeout: 8) else { return 0 }
        do {
            let (data, resp) = try await URLSession.shared.data(for: req)
            guard (resp as? HTTPURLResponse)?.statusCode == 200,
                  let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let arr = obj["fleetHosts"] as? [[String: Any]] else { return 0 }
            var addedOrUpdated = 0
            for item in arr {
                guard let hid = item["hostId"] as? String, !hid.isEmpty,
                      let ip = item["ip"] as? String, !ip.isEmpty,
                      let token = item["token"] as? String, !token.isEmpty else { continue }
                let osStr = (item["os"] as? String) ?? "Device"
                let synced = SavedHostIOS(
                    hostId: hid,
                    name: (item["label"] as? String) ?? (item["name"] as? String) ?? ip,
                    ip: ip,
                    port: (item["port"] as? Int) ?? 48720,
                    token: token,
                    os: osStr,
                    ffmpeg: osStr.lowercased() == "windows"
                )
                savedHosts.removeAll { $0.hostId == hid }
                savedHosts.append(synced)
                addedOrUpdated += 1
            }
            if addedOrUpdated > 0 {
                persistHosts()
            }
            return addedOrUpdated
        } catch {
            return 0
        }
    }

    func removeHost(_ host: SavedHostIOS) {
        savedHosts.removeAll { $0.hostId == host.hostId }
        persistHosts()
        if activeHost?.hostId == host.hostId {
            activeHost = savedHosts.first
            if let next = activeHost {
                selectHost(next)
            } else {
                drives = []
                quickFolders = []
                treeFolders = []
                listFolders = []
                files = []
                currentPath = ""
                parentPath = ""
            }
        }
    }

    func selectHost(_ host: SavedHostIOS) {
        activeHost = host
        drives = []
        quickFolders = []
        treeFolders = []
        listFolders = []
        files = []
        currentPath = ""
        parentPath = ""
        isSelectMode = false
        selectedPaths = []
        Task { await loadRoots(for: host) }
    }

    func toggleSelectMode() {
        isSelectMode.toggle()
        if !isSelectMode {
            selectedPaths.removeAll()
        }
    }

    func toggleSelection(_ path: String) {
        if selectedPaths.contains(path) {
            selectedPaths.remove(path)
        } else {
            selectedPaths.insert(path)
        }
    }

    func selectAllFiles() {
        selectedPaths = Set(files.map { $0.path })
    }

    func clearSelection() {
        selectedPaths.removeAll()
    }

    private func authedRequest(host: SavedHostIOS, route: String, query: [URLQueryItem] = [], method: String = "GET", timeout: TimeInterval = 15) -> URLRequest? {
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = host.ip
        comps.port = host.port
        comps.path = route
        if !query.isEmpty {
            comps.queryItems = query
        }
        guard let url = comps.url else { return nil }
        var req = URLRequest(url: url)
        req.httpMethod = method
        req.timeoutInterval = timeout
        req.setValue(host.token, forHTTPHeaderField: "X-DeckVault-Token")
        return req
    }

    func loadRoots(for host: SavedHostIOS) async {
        guard let req = authedRequest(host: host, route: "/api/roots", timeout: 10) else { return }
        isLoading = true
        do {
            let (data, _) = try await URLSession.shared.data(for: req)
            let roots = try JSONDecoder().decode(RootsResponseIOS.self, from: data)
            guard activeHost?.hostId == host.hostId else { return }
            self.drives = roots.drives
            self.quickFolders = roots.quickFolders
            if let ff = roots.ffmpeg, var cur = self.activeHost, cur.ffmpeg != ff {
                cur.ffmpeg = ff
                self.activeHost = cur
                if let idx = savedHosts.firstIndex(where: { $0.hostId == cur.hostId }) {
                    savedHosts[idx] = cur
                    persistHosts()
                }
            }
            if let firstPath = roots.quickFolders.first?.path ?? roots.drives.first?.path {
                await loadFolder(path: firstPath)
            } else {
                isLoading = false
            }
        } catch {
            isLoading = false
            showToast("Cannot reach \(host.name)")
        }
    }

    func sortTreeFolders(_ list: [FolderItemIOS], mode: String) -> [FolderItemIOS] {
        switch mode {
        case "name":
            return list.sorted { $0.name.localizedCaseInsensitiveCompare($1.name) == .orderedAscending }
        case "date":
            return list.sorted {
                if $0.modifiedMs != $1.modifiedMs { return $0.modifiedMs > $1.modifiedMs }
                return $0.name.localizedCaseInsensitiveCompare($1.name) == .orderedAscending
            }
        default:
            return list.sorted {
                if $0.sizeBytes != $1.sizeBytes { return $0.sizeBytes > $1.sizeBytes }
                return $0.name.localizedCaseInsensitiveCompare($1.name) == .orderedAscending
            }
        }
    }

    func loadFolder(path: String) async {
        guard let host = activeHost else { return }
        browseGen += 1
        let myGen = browseGen
        let parts = mainSortMode.split(separator: ":").map(String.init)
        let sortBy = parts.first ?? "size"
        let order = parts.count > 1 ? parts[1] : "desc"

        var qItems = [
            URLQueryItem(name: "path", value: path),
            URLQueryItem(name: "sort", value: sortBy),
            URLQueryItem(name: "order", value: order),
            URLQueryItem(name: "filter", value: mediaFilter)
        ]
        let trimmedQ = searchQuery.trimmingCharacters(in: .whitespacesAndNewlines)
        if !trimmedQ.isEmpty {
            qItems.append(URLQueryItem(name: "q", value: trimmedQ))
        }

        guard let listReq = authedRequest(host: host, route: "/api/list", query: qItems, timeout: 18) else { return }
        isLoading = true
        async let treeTask: Void = loadTree(path: path)
        do {
            let (data, _) = try await URLSession.shared.data(for: listReq)
            let list = try JSONDecoder().decode(ListResponseIOS.self, from: data)
            guard myGen == browseGen, activeHost?.hostId == host.hostId else { return }
            self.currentPath = list.path.isEmpty ? path : list.path
            self.parentPath = list.parentPath
            self.listFolders = list.folders
            self.files = list.files
            self.selectedPaths = self.selectedPaths.intersection(Set(list.files.map { $0.path }))
            self.isLoading = false
        } catch {
            if myGen == browseGen {
                self.isLoading = false
                showToast("Load failed: \(error.localizedDescription)")
            }
        }
        _ = await treeTask
    }

    func loadTree(path: String) async {
        guard let host = activeHost else { return }
        treeGen += 1
        let myGen = treeGen
        let reqSort = treeSortMode
        guard let req = authedRequest(
            host: host,
            route: "/api/tree",
            query: [URLQueryItem(name: "path", value: path), URLQueryItem(name: "sort", value: reqSort)],
            timeout: 18
        ) else { return }
        if let (data, _) = try? await URLSession.shared.data(for: req),
           let tree = try? JSONDecoder().decode(TreeResponseIOS.self, from: data) {
            guard myGen == treeGen, activeHost?.hostId == host.hostId, treeSortMode == reqSort else { return }
            self.treeFolders = sortTreeFolders(tree.children, mode: reqSort)
        }
    }

    func toggleTreeSort() {
        let order = ["size", "date", "name"]
        let idx = order.firstIndex(of: treeSortMode) ?? 0
        let next = order[(idx + 1) % order.count]
        treeSortMode = next
        UserDefaults.standard.set(next, forKey: treeSortKey)
        treeFolders = sortTreeFolders(treeFolders, mode: next)
        if !currentPath.isEmpty {
            Task { await loadTree(path: currentPath) }
        }
    }

    func goUp() {
        guard !parentPath.isEmpty else { return }
        Task { await loadFolder(path: parentPath) }
    }

    func createFolder(name: String) async {
        let clean = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, let host = activeHost, !currentPath.isEmpty,
              var req = authedRequest(host: host, route: "/api/folder/create", method: "POST") else { return }
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: ["parentDir": currentPath, "name": clean])
        _ = try? await URLSession.shared.data(for: req)
        await loadFolder(path: currentPath)
    }

    func renameItem(path: String, newName: String) async {
        let clean = newName.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, let host = activeHost,
              var req = authedRequest(host: host, route: "/api/file/rename", method: "POST") else { return }
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: ["path": path, "newName": clean])
        _ = try? await URLSession.shared.data(for: req)
        await loadFolder(path: currentPath)
    }

    func deleteItem(path: String, permanent: Bool) async {
        await deleteItems(paths: [path], permanent: permanent)
    }

    func deleteItems(paths: [String], permanent: Bool) async {
        guard !paths.isEmpty, let host = activeHost,
              var req = authedRequest(host: host, route: "/api/file/delete", method: "POST") else { return }
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: ["paths": paths, "recycle": !permanent])
        _ = try? await URLSession.shared.data(for: req)
        selectedPaths.subtract(paths)
        if selectedPaths.isEmpty { isSelectMode = false }
        showToast(permanent ? "Deleted \(paths.count) item(s)" : "Moved \(paths.count) item(s) to Recycle Bin")
        if !currentPath.isEmpty {
            await loadFolder(path: currentPath)
        }
    }

    func deleteSelected(permanent: Bool) async {
        let targets = Array(selectedPaths)
        await deleteItems(paths: targets, permanent: permanent)
    }

    func saveSelectedToPhotos() async {
        let chosen = files.filter { selectedPaths.contains($0.path) && ($0.mediaType == "image" || $0.mediaType == "video") }
        guard !chosen.isEmpty else {
            showToast("Select photos or videos to save")
            return
        }
        var savedCount = 0
        for (idx, file) in chosen.enumerated() {
            uploadProgressText = "Saving \(idx + 1)/\(chosen.count)..."
            if let localURL = await downloadToTemp(file: file) {
                let isVideo = file.mediaType == "video"
                do {
                    try await PHPhotoLibrary.shared().performChanges {
                        if isVideo {
                            PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: localURL)
                        } else {
                            PHAssetChangeRequest.creationRequestForAssetFromImage(atFileURL: localURL)
                        }
                    }
                    savedCount += 1
                } catch {}
                try? FileManager.default.removeItem(at: localURL)
            }
        }
        uploadProgressText = ""
        clearSelection()
        isSelectMode = false
        showToast("Saved \(savedCount) item(s) to iPhone Photos")
    }

    func transferFiles(paths: [String], toHost: SavedHostIOS, destinationDir: String, move: Bool) async {
        guard !paths.isEmpty, let srcHost = activeHost else { return }
        if toHost.hostId == srcHost.hostId {
            guard var req = authedRequest(host: srcHost, route: "/api/file/transfer", method: "POST", timeout: 120) else { return }
            req.setValue("application/json", forHTTPHeaderField: "Content-Type")
            req.httpBody = try? JSONSerialization.data(withJSONObject: [
                "paths": paths,
                "destinationDir": destinationDir,
                "mode": move ? "move" : "copy",
                "conflict": "rename"
            ])
            uploadProgressText = "\(move ? "Moving" : "Copying") \(paths.count) item(s)..."
            do {
                let (_, resp) = try await URLSession.shared.data(for: req)
                uploadProgressText = ""
                let code = (resp as? HTTPURLResponse)?.statusCode ?? 500
                if code == 200 {
                    clearSelection()
                    isSelectMode = false
                    showToast("\(move ? "Moved" : "Copied") \(paths.count) item(s)")
                    await loadFolder(path: currentPath)
                } else {
                    showToast("Transfer failed (HTTP \(code))")
                }
            } catch {
                uploadProgressText = ""
                showToast("Transfer failed: \(error.localizedDescription)")
            }
            return
        }

        var okPaths: [String] = []
        for (idx, p) in paths.enumerated() {
            let fname = files.first(where: { $0.path == p })?.name ?? URL(fileURLWithPath: p).lastPathComponent
            uploadProgressText = "\(move ? "Moving" : "Copying") \(idx + 1)/\(paths.count): \(fname)"
            guard let dlReq = authedRequest(host: srcHost, route: "/api/stream", query: [URLQueryItem(name: "path", value: p)], timeout: 300) else { continue }
            do {
                let (tmpURL, _) = try await URLSession.shared.download(for: dlReq)
                defer { try? FileManager.default.removeItem(at: tmpURL) }
                guard var upReq = authedRequest(
                    host: toHost,
                    route: "/api/file/upload",
                    query: [
                        URLQueryItem(name: "dir", value: destinationDir),
                        URLQueryItem(name: "name", value: fname),
                        URLQueryItem(name: "conflict", value: "rename")
                    ],
                    method: "POST",
                    timeout: 600
                ) else { continue }
                upReq.setValue("application/octet-stream", forHTTPHeaderField: "Content-Type")
                let (_, upResp) = try await URLSession.shared.upload(for: upReq, fromFile: tmpURL)
                if (upResp as? HTTPURLResponse)?.statusCode == 200 {
                    okPaths.append(p)
                }
            } catch {}
        }
        if move && !okPaths.isEmpty {
            if var delReq = authedRequest(host: srcHost, route: "/api/file/delete", method: "POST") {
                delReq.setValue("application/json", forHTTPHeaderField: "Content-Type")
                delReq.httpBody = try? JSONSerialization.data(withJSONObject: ["paths": okPaths, "recycle": false])
                _ = try? await URLSession.shared.data(for: delReq)
            }
        }
        uploadProgressText = ""
        clearSelection()
        isSelectMode = false
        showToast("\(move ? "Moved" : "Copied") \(okPaths.count)/\(paths.count) item(s) to \(toHost.name)")
        if !currentPath.isEmpty {
            await loadFolder(path: currentPath)
        }
    }

    func fetchRootsAndFolders(host: SavedHostIOS, path: String?) async -> (drives: [DriveInfoIOS], quickFolders: [QuickFolderIOS], folders: [FolderItemIOS], currentPath: String, parentPath: String) {
        var drivesOut: [DriveInfoIOS] = []
        var qfOut: [QuickFolderIOS] = []
        if let rReq = authedRequest(host: host, route: "/api/roots", timeout: 8),
           let (rData, _) = try? await URLSession.shared.data(for: rReq),
           let roots = try? JSONDecoder().decode(RootsResponseIOS.self, from: rData) {
            drivesOut = roots.drives
            qfOut = roots.quickFolders
        }
        let targetPath = path ?? qfOut.first?.path ?? drivesOut.first?.path ?? ""
        guard !targetPath.isEmpty,
              let lReq = authedRequest(
                host: host,
                route: "/api/list",
                query: [
                    URLQueryItem(name: "path", value: targetPath),
                    URLQueryItem(name: "sort", value: "name"),
                    URLQueryItem(name: "order", value: "asc"),
                    URLQueryItem(name: "filter", value: "all")
                ],
                timeout: 10
              ),
              let (lData, _) = try? await URLSession.shared.data(for: lReq),
              let list = try? JSONDecoder().decode(ListResponseIOS.self, from: lData) else {
            return (drivesOut, qfOut, [], targetPath, "")
        }
        return (drivesOut, qfOut, list.folders, list.path.isEmpty ? targetPath : list.path, list.parentPath)
    }

    func registerThisIPhoneOnHost(_ host: SavedHostIOS, iphoneIP: String, iphonePin: String, deviceName: String? = nil) async {
        guard !iphoneIP.isEmpty,
              var req = authedRequest(host: host, route: "/api/fleet/pair", method: "POST", timeout: 8) else {
            showToast("iPhone Wi-Fi IP unavailable")
            return
        }
        let label = (deviceName ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        let resolvedLabel = label.isEmpty ? DeckVaultPeerServer.currentDeviceName() : label
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONSerialization.data(withJSONObject: [
            "ip": iphoneIP,
            "port": 48720,
            "pin": iphonePin,
            "label": resolvedLabel
        ])
        do {
            let (_, resp) = try await URLSession.shared.data(for: req)
            let code = (resp as? HTTPURLResponse)?.statusCode ?? 500
            if code == 200 {
                _ = await syncFleet(from: host)
                showToast("Added \(resolvedLabel) to \(host.name)")
            } else {
                showToast("Could not add iPhone to \(host.name) (HTTP \(code))")
            }
        } catch {
            showToast("Failed: \(error.localizedDescription)")
        }
    }

    func uploadFileURL(_ fileURL: URL, filename: String) async {
        guard let host = activeHost, !currentPath.isEmpty,
              var req = authedRequest(
                host: host,
                route: "/api/file/upload",
                query: [
                    URLQueryItem(name: "dir", value: currentPath),
                    URLQueryItem(name: "name", value: filename),
                    URLQueryItem(name: "conflict", value: "rename")
                ],
                method: "POST",
                timeout: 600
              ) else { return }
        req.setValue("application/octet-stream", forHTTPHeaderField: "Content-Type")
        uploadProgressText = "Uploading \(filename)..."
        do {
            _ = try await URLSession.shared.upload(for: req, fromFile: fileURL)
            uploadProgressText = ""
            showToast("Uploaded \(filename)")
            await loadFolder(path: currentPath)
        } catch {
            uploadProgressText = ""
            showToast("Upload failed: \(error.localizedDescription)")
        }
    }

    func uploadData(_ data: Data, filename: String) async {
        let tmp = FileManager.default.temporaryDirectory.appendingPathComponent("dv_up_\(UUID().uuidString)_\(filename)")
        do {
            try data.write(to: tmp)
            defer { try? FileManager.default.removeItem(at: tmp) }
            await uploadFileURL(tmp, filename: filename)
        } catch {
            showToast("Upload failed: \(error.localizedDescription)")
        }
    }

    func thumbnailURL(for file: FileItemIOS, width: Int = 360) -> URL? {
        guard let host = activeHost else { return nil }
        let route = file.mediaType == "video" ? "/api/video/thumbnail" : "/api/image"
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = host.ip
        comps.port = host.port
        comps.path = route
        comps.queryItems = [
            URLQueryItem(name: "path", value: file.path),
            URLQueryItem(name: "w", value: String(width)),
            URLQueryItem(name: "token", value: host.token)
        ]
        return comps.url
    }

    private func stableStreamKey(for path: String) -> String {
        var hash: UInt64 = 14695981039346656037
        for byte in path.utf8 {
            hash ^= UInt64(byte)
            hash &*= 1099511628211
        }
        return String(format: "%016llx", hash)
    }

    private func hlsURL(for file: FileItemIOS, host: SavedHostIOS) -> URL? {
        let key = stableStreamKey(for: file.path)
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = host.ip
        comps.port = host.port
        comps.path = "/api/stream/hls/\(key)/index.m3u8"
        comps.queryItems = [
            URLQueryItem(name: "path", value: file.path),
            URLQueryItem(name: "token", value: host.token)
        ]
        return comps.url
    }

    private func directStreamURL(for file: FileItemIOS, host: SavedHostIOS) -> URL? {
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = host.ip
        comps.port = host.port
        if host.os.lowercased() == "android" {
            comps.path = "/api/stream"
        } else {
            let cleanName = file.name
                .replacingOccurrences(of: "/", with: "_")
                .replacingOccurrences(of: "\\", with: "_")
            let safeName = cleanName.isEmpty ? "media.\(file.extension.isEmpty ? "mp4" : file.extension)" : cleanName
            comps.path = "/api/stream/\(safeName)"
        }
        comps.queryItems = [
            URLQueryItem(name: "path", value: file.path),
            URLQueryItem(name: "token", value: host.token)
        ]
        return comps.url
    }

    func streamURL(for file: FileItemIOS) -> URL? {
        guard let host = activeHost else { return nil }
        let ext = file.extension.lowercased()
        let needsHls = file.mediaType == "video" && host.ffmpeg && ["mkv", "avi", "ts", "m2ts", "mts", "webm", "flv", "wmv", "mpg", "mpeg", "vob"].contains(ext)
        if needsHls {
            return hlsURL(for: file, host: host)
        }
        return directStreamURL(for: file, host: host)
    }

    func playableFallbackURL(for file: FileItemIOS) -> URL? {
        guard let host = activeHost, host.ffmpeg, file.mediaType == "video" else { return nil }
        let ext = file.extension.lowercased()
        let alreadyHls = ["mkv", "avi", "ts", "m2ts", "mts", "webm", "flv", "wmv", "mpg", "mpeg", "vob"].contains(ext)
        if alreadyHls {
            return directStreamURL(for: file, host: host)
        }
        return hlsURL(for: file, host: host)
    }

    func downloadToTemp(file: FileItemIOS) async -> URL? {
        guard let host = activeHost,
              let req = authedRequest(
                host: host,
                route: "/api/stream",
                query: [URLQueryItem(name: "path", value: file.path)],
                timeout: 300
              ) else { return nil }
        uploadProgressText = "Downloading \(file.name)..."
        do {
            let (tmpURL, _) = try await URLSession.shared.download(for: req)
            let dest = FileManager.default.temporaryDirectory.appendingPathComponent(file.name)
            if FileManager.default.fileExists(atPath: dest.path) {
                try? FileManager.default.removeItem(at: dest)
            }
            try FileManager.default.moveItem(at: tmpURL, to: dest)
            uploadProgressText = ""
            return dest
        } catch {
            uploadProgressText = ""
            showToast("Download failed: \(error.localizedDescription)")
            return nil
        }
    }

    func saveFileToPhotos(file: FileItemIOS) async {
        guard let localURL = await downloadToTemp(file: file) else { return }
        defer { try? FileManager.default.removeItem(at: localURL) }
        let isVideo = file.mediaType == "video"
        do {
            try await PHPhotoLibrary.shared().performChanges {
                if isVideo {
                    PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: localURL)
                } else {
                    PHAssetChangeRequest.creationRequestForAssetFromImage(atFileURL: localURL)
                }
            }
            showToast("Saved to iPhone Photos")
        } catch {
            showToast("Save to Photos failed: \(error.localizedDescription)")
        }
    }

    func refreshAllDrives(localFree: Int64, localTotal: Int64) async {
        var snaps: [DriveSnapshotIOS] = [
            DriveSnapshotIOS(
                hostName: "\(DeckVaultPeerServer.currentDeviceName()) (This iPhone)",
                os: "iOS",
                drives: [
                    DriveInfoIOS(
                        name: "iPhone Storage",
                        path: "/Photos Library/Videos",
                        totalBytes: localTotal,
                        usedBytes: max(0, localTotal - localFree),
                        freeBytes: localFree
                    )
                ]
            )
        ]
        for host in savedHosts {
            guard let req = authedRequest(host: host, route: "/api/roots", timeout: 6) else { continue }
            if let (data, _) = try? await URLSession.shared.data(for: req),
               let roots = try? JSONDecoder().decode(RootsResponseIOS.self, from: data) {
                snaps.append(DriveSnapshotIOS(hostName: host.name, os: roots.os ?? host.os, drives: roots.drives))
            }
        }
        self.allSnapshots = snaps
    }
}
