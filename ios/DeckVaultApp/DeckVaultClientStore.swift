import AVFoundation
import Foundation
import Photos
import SwiftUI

@MainActor
final class DeckVaultClientStore: ObservableObject {
    @Published var selectedTab: Int = 0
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
    @Published var currentFolderName: String = ""
    @Published var currentFolderSizeBytes: Int64 = -1
    @Published var isSpaceHogsMode: Bool = false
    @Published var isGalleryMode: Bool = false
    @Published var recursiveSearch: Bool = false
    @Published var searchQuery: String = ""

    @Published var isLoading = false
    @Published var loadingStatusText: String = "Loading..."
    @Published var connectionError: String? = nil
    @Published var uploadProgressText: String = ""
    @Published var transferProgressFraction: Double = 0
    @Published var toastMessage: String = ""
    @Published var allSnapshots: [DriveSnapshotIOS] = []
    @Published var isRefreshingAllDrives = false

    @Published var isSelectMode = false
    @Published var selectedPaths: Set<String> = []
    @Published var jobs: [QueueJobItemIOS] = []

    weak var peerServer: DeckVaultPeerServer?
    weak var prefs: DeckVaultPrefsIOS?

    private var activeJobTask: Task<Void, Never>?
    private var activeJobId: UUID?

    var activeJobsCount: Int {
        jobs.filter { $0.status.isActive }.count
    }

    private let hostsKey = "dv_saved_hosts_v1"
    private let activeHostKey = "dv_active_host_id_v1"
    private var hasBootstrapped = false
    private var hostGen: Int = 0
    private var browseGen: Int = 0
    private var treeGen: Int = 0
    private var activeLoadTask: Task<Void, Never>?
    private var activeTreeTask: Task<Void, Never>?

    private lazy var apiSession: URLSession = {
        let cfg = URLSessionConfiguration.default
        cfg.timeoutIntervalForRequest = 6
        cfg.timeoutIntervalForResource = 12
        cfg.waitsForConnectivity = false
        cfg.requestCachePolicy = .reloadIgnoringLocalCacheData
        return URLSession(configuration: cfg)
    }()

    func attach(peerServer: DeckVaultPeerServer, prefs: DeckVaultPrefsIOS) {
        self.peerServer = peerServer
        self.prefs = prefs
        ensureLocalDeviceHost()
    }

    func ensureLocalDeviceHost() {
        let localName = peerServer?.deviceName ?? DeckVaultPeerServer.currentDeviceName()
        let local = SavedHostIOS.localDevice(name: "\(localName) (This iPhone)")
        var updated = savedHosts.filter { !$0.isLocalDevice && !($0.ip == "127.0.0.1" && !$0.isLocalDevice) }
        updated.insert(local, at: 0)
        savedHosts = updated
        if let cur = activeHost, cur.isLocalDevice {
            activeHost = local
        }
    }

    func loadSavedHosts() {
        guard !hasBootstrapped else { return }
        hasBootstrapped = true
        var loaded: [SavedHostIOS] = []
        if let raw = UserDefaults.standard.data(forKey: hostsKey),
           let list = try? JSONDecoder().decode([SavedHostIOS].self, from: raw) {
            loaded = list.filter { !$0.isLocalDevice && $0.ip != "127.0.0.1" }
        }
        let localName = peerServer?.deviceName ?? DeckVaultPeerServer.currentDeviceName()
        let local = SavedHostIOS.localDevice(name: "\(localName) (This iPhone)")
        savedHosts = [local] + loaded

        let savedActiveId = UserDefaults.standard.string(forKey: activeHostKey)
        if let target = savedHosts.first(where: { $0.hostId == savedActiveId }) ?? savedHosts.dropFirst().first ?? savedHosts.first {
            selectHost(target)
        }
    }

    private func persistHosts() {
        let remotes = savedHosts.filter { !$0.isLocalDevice }
        if let encoded = try? JSONEncoder().encode(remotes) {
            UserDefaults.standard.set(encoded, forKey: hostsKey)
        }
        if let activeId = activeHost?.hostId {
            UserDefaults.standard.set(activeId, forKey: activeHostKey)
        }
    }

    func showToast(_ msg: String) {
        toastMessage = msg
        Task {
            try? await Task.sleep(nanoseconds: 3_200_000_000)
            if self.toastMessage == msg {
                self.toastMessage = ""
            }
        }
    }

    func scanLanDevices() async {
        isScanningLAN = true
        let selfId = peerServer?.hostId ?? ""
        let found = await LanDiscoveryIOS.discover()
        discoveredDevices = found.filter { $0.hostId != selfId }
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
            let extraIps = discoveredDevices.first(where: { $0.hostId == obj.hostId || $0.ips.contains(cleanIP) })?
                .ips.filter { $0 != cleanIP && !$0.isEmpty && $0 != "127.0.0.1" } ?? []
            let host = SavedHostIOS(
                hostId: obj.hostId ?? UUID().uuidString,
                name: obj.deviceName ?? cleanIP,
                ip: cleanIP,
                port: port,
                token: obj.token,
                os: obj.os ?? "Windows",
                ffmpeg: obj.ffmpeg ?? false,
                alternateIps: extraIps
            )
            savedHosts.removeAll { $0.hostId == host.hostId || (!$0.isLocalDevice && $0.ip == cleanIP && $0.port == port) }
            let insertIdx = savedHosts.first?.isLocalDevice == true ? 1 : 0
            savedHosts.insert(host, at: insertIdx)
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
        guard !host.isLocalDevice else { return 0 }
        guard let (data, resp) = try? await authedDataWithHeal(host: host, route: "/api/fleet/sync", timeout: 8),
              resp.statusCode == 200,
              let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let arr = obj["fleetHosts"] as? [[String: Any]] else { return 0 }

        let selfPeerId = peerServer?.hostId ?? ""
        var addedOrUpdated = 0
        for item in arr {
            guard let hid = item["hostId"] as? String, !hid.isEmpty,
                  hid != selfPeerId, hid != SavedHostIOS.localDeviceId,
                  let ip = item["ip"] as? String, !ip.isEmpty, ip != "127.0.0.1",
                  let token = item["token"] as? String, !token.isEmpty else { continue }
            let osStr = (item["os"] as? String) ?? "Device"
            let altIps = (item["alternateIps"] as? [String]) ?? []
            let synced = SavedHostIOS(
                hostId: hid,
                name: (item["label"] as? String) ?? (item["name"] as? String) ?? ip,
                ip: ip,
                port: (item["port"] as? Int) ?? 48720,
                token: token,
                os: osStr,
                ffmpeg: osStr.lowercased() == "windows",
                alternateIps: altIps
            )
            savedHosts.removeAll { $0.hostId == hid }
            savedHosts.append(synced)
            addedOrUpdated += 1
        }
        if addedOrUpdated > 0 {
            ensureLocalDeviceHost()
            persistHosts()
        }
        return addedOrUpdated
    }

    func removeHost(_ host: SavedHostIOS) {
        guard !host.isLocalDevice else { return }
        savedHosts.removeAll { $0.hostId == host.hostId }
        if activeHost?.hostId == host.hostId {
            let next = savedHosts.dropFirst().first ?? savedHosts.first
            if let next = next {
                selectHost(next)
            }
        }
        persistHosts()
    }

    func selectHost(_ host: SavedHostIOS, initialPath: String? = nil) {
        hostGen += 1
        let myHostGen = hostGen
        activeLoadTask?.cancel()
        activeTreeTask?.cancel()
        activeHost = host
        UserDefaults.standard.set(host.hostId, forKey: activeHostKey)
        drives = []
        quickFolders = []
        treeFolders = []
        listFolders = []
        files = []
        currentPath = ""
        parentPath = ""
        currentFolderName = host.isLocalDevice ? "This iPhone" : host.name
        currentFolderSizeBytes = -1
        isSpaceHogsMode = false
        isSelectMode = false
        selectedPaths = []
        connectionError = nil
        isLoading = true
        loadingStatusText = host.isLocalDevice
            ? "Loading iPhone storage..."
            : "Connecting to \(host.name) (\(host.ip))..."
        activeLoadTask = Task { [weak self] in
            await self?.loadRoots(for: host, initialPath: initialPath, gen: myHostGen)
        }
    }

    func retryActiveHost() {
        guard let host = activeHost else { return }
        selectHost(host, initialPath: currentPath.isEmpty ? nil : currentPath)
    }

    func healAndRetryActiveHost() async {
        guard let host = activeHost, !host.isLocalDevice else {
            retryActiveHost()
            return
        }
        connectionError = nil
        isLoading = true
        loadingStatusText = "Scanning Wi-Fi for \(host.name)..."
        let found = await LanDiscoveryIOS.discover()
        if let match = found.first(where: { $0.hostId == host.hostId || $0.deviceName.caseInsensitiveCompare(host.name) == .orderedSame }),
           let newIp = match.ips.first, !newIp.isEmpty {
            updateHostIp(host, goodIp: newIp, extraIps: match.ips)
            if let updated = activeHost {
                selectHost(updated)
                return
            }
        }
        isLoading = false
        connectionError = "Could not find \(host.name) on current Wi-Fi. Make sure DeckVault is running on that device or tap Re-Pair."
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

    private func authedRequest(
        host: SavedHostIOS,
        ipOverride: String? = nil,
        route: String,
        query: [URLQueryItem] = [],
        method: String = "GET",
        timeout: TimeInterval = 15
    ) -> URLRequest? {
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = ipOverride ?? host.ip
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

    private func updateHostIp(_ host: SavedHostIOS, goodIp: String, extraIps: [String] = []) {
        let healed = host.withPrimaryIp(goodIp, extraIps: extraIps)
        if let idx = savedHosts.firstIndex(where: { $0.hostId == host.hostId }) {
            savedHosts[idx] = healed
            persistHosts()
        }
        if activeHost?.hostId == host.hostId {
            activeHost = healed
        }
    }

    private func authedDataWithHeal(
        host: SavedHostIOS,
        route: String,
        query: [URLQueryItem] = [],
        method: String = "GET",
        body: Data? = nil,
        contentType: String? = nil,
        timeout: TimeInterval = 8,
        allowHeal: Bool = true
    ) async throws -> (Data, HTTPURLResponse) {
        try Task.checkCancellation()
        let candidates = host.candidateIps()
        var lastErr: Error = URLError(.cannotConnectToHost)

        for ip in candidates {
            try Task.checkCancellation()
            guard var req = authedRequest(host: host, ipOverride: ip, route: route, query: query, method: method, timeout: timeout) else { continue }
            if let ct = contentType { req.setValue(ct, forHTTPHeaderField: "Content-Type") }
            if let body = body { req.httpBody = body }
            do {
                let (data, resp) = try await apiSession.data(for: req)
                if let http = resp as? HTTPURLResponse {
                    if ip != host.ip {
                        updateHostIp(host, goodIp: ip)
                    }
                    return (data, http)
                }
            } catch {
                if error is CancellationError || (error as? URLError)?.code == .cancelled {
                    throw error
                }
                lastErr = error
            }
        }

        guard allowHeal else { throw lastErr }
        try Task.checkCancellation()

        // Try UDP + HTTP subnet sweep LAN re-discovery if all saved IPs failed
        let healedIps = await LanDiscoveryIOS.resolveHostIPs(hostId: host.hostId, timeoutSeconds: 1.0)
        for ip in healedIps where !candidates.contains(ip) {
            try Task.checkCancellation()
            guard var req = authedRequest(host: host, ipOverride: ip, route: route, query: query, method: method, timeout: timeout) else { continue }
            if let ct = contentType { req.setValue(ct, forHTTPHeaderField: "Content-Type") }
            if let body = body { req.httpBody = body }
            do {
                let (data, resp) = try await apiSession.data(for: req)
                if let http = resp as? HTTPURLResponse {
                    updateHostIp(host, goodIp: ip, extraIps: healedIps)
                    return (data, http)
                }
            } catch {
                if error is CancellationError || (error as? URLError)?.code == .cancelled {
                    throw error
                }
                lastErr = error
            }
        }
        throw lastErr
    }

    nonisolated static func sanitizeDrives(_ raw: [DriveInfoIOS]) -> [DriveInfoIOS] {
        var seen = Set<String>()
        var out: [DriveInfoIOS] = []
        let hasWindowsRoot = raw.contains { d in
            let p = d.path.trimmingCharacters(in: .whitespacesAndNewlines)
            return p.count == 3 && p.dropFirst().hasPrefix(":\\")
        }
        for d in raw {
            let p = d.path.trimmingCharacters(in: .whitespacesAndNewlines)
            if hasWindowsRoot && p.count > 3 && p.dropFirst().hasPrefix(":\\") {
                continue
            }
            let key = p.lowercased()
            if seen.insert(key).inserted {
                out.append(d)
            }
        }
        return out.sorted { $0.path.localizedCaseInsensitiveCompare($1.path) == .orderedAscending }
    }

    func loadRoots(for host: SavedHostIOS, initialPath: String? = nil, gen: Int? = nil) async {
        let activeGen = gen ?? hostGen
        if host.isLocalDevice {
            guard let peer = peerServer else {
                isLoading = false
                return
            }
            isLoading = true
            connectionError = nil
            loadingStatusText = "Loading iPhone storage..."
            if PHPhotoLibrary.authorizationStatus(for: .readWrite) == .notDetermined {
                _ = await withCheckedContinuation { cont in
                    PHPhotoLibrary.requestAuthorization(for: .readWrite) { status in
                        cont.resume(returning: status)
                    }
                }
            }
            peer.refreshPhotosStats()
            let roots = peer.localRoots()
            guard activeGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            self.drives = roots.drives
            self.quickFolders = roots.quickFolders
            if let target = initialPath ?? roots.quickFolders.first?.path ?? roots.drives.first?.path {
                self.currentPath = target
                await loadFolder(path: target)
            } else {
                isLoading = false
            }
            return
        }

        isLoading = true
        connectionError = nil
        loadingStatusText = "Connecting to \(host.name) (\(host.ip):\(host.port))..."
        do {
            let (data, resp) = try await authedDataWithHeal(host: host, route: "/api/roots", timeout: 7, allowHeal: true)
            guard activeGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            guard resp.statusCode == 200 else {
                isLoading = false
                if resp.statusCode == 401 {
                    connectionError = "Session expired or PIN changed on \(host.name) (HTTP 401). Tap Re-Pair to reconnect."
                } else {
                    connectionError = "Server error from \(host.name) (HTTP \(resp.statusCode))."
                }
                return
            }
            let roots = try JSONDecoder().decode(RootsResponseIOS.self, from: data)
            guard activeGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            let cleanDrives = Self.sanitizeDrives(roots.drives)
            self.drives = cleanDrives
            self.quickFolders = roots.quickFolders
            self.connectionError = nil
            if let ff = roots.ffmpeg, var cur = self.activeHost, cur.ffmpeg != ff {
                cur.ffmpeg = ff
                self.activeHost = cur
                if let idx = savedHosts.firstIndex(where: { $0.hostId == cur.hostId }) {
                    savedHosts[idx] = cur
                    persistHosts()
                }
            }
            if let firstPath = initialPath ?? roots.quickFolders.first?.path ?? cleanDrives.first?.path {
                self.currentPath = firstPath
                await loadFolder(path: firstPath)
            } else {
                isLoading = false
            }
        } catch {
            if error is CancellationError || (error as? URLError)?.code == .cancelled {
                return
            }
            guard activeGen == hostGen, activeHost?.hostId == host.hostId else { return }
            isLoading = false
            connectionError = "Could not reach \(host.name) at \(host.ip):\(host.port) — \(error.localizedDescription). Make sure DeckVault is running and Local Network access is enabled in iPhone Settings."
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
        activeTreeTask?.cancel()
        isSpaceHogsMode = false
        isGalleryMode = false
        connectionError = nil
        browseGen += 1
        let myGen = browseGen
        let myHostGen = hostGen
        let mainSort = prefs?.mainSortMode ?? "size:desc"
        let parts = mainSort.split(separator: ":").map(String.init)
        let sortBy = parts.first ?? "size"
        let order = parts.count > 1 ? parts[1] : "desc"
        let filter = prefs?.mediaFilter ?? "all"
        let trimmedQ = searchQuery.trimmingCharacters(in: .whitespacesAndNewlines)

        self.currentPath = path
        self.loadingStatusText = "Loading \(URL(fileURLWithPath: path).lastPathComponent.isEmpty ? path : URL(fileURLWithPath: path).lastPathComponent)..."

        if host.isLocalDevice {
            guard let peer = peerServer else {
                isLoading = false
                return
            }
            isLoading = true
            let treeSort = prefs?.treeSortMode ?? "size"
            let (list, tree) = await Task.detached(priority: .userInitiated) {
                let l = peer.localList(path: path, sortBy: sortBy, order: order, filter: filter, query: trimmedQ)
                let t = peer.localTree(path: path, sortBy: treeSort)
                return (l, t)
            }.value
            guard myGen == browseGen, myHostGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            self.currentPath = list.path.isEmpty ? path : list.path
            self.currentFolderName = list.name.isEmpty ? path : list.name
            self.parentPath = list.parentPath
            self.currentFolderSizeBytes = list.totalSizeBytes
            self.listFolders = list.folders
            self.files = list.files
            self.treeFolders = sortTreeFolders(tree.children, mode: treeSort)
            self.selectedPaths = self.selectedPaths.intersection(Set(list.files.map { $0.path }))
            self.isLoading = false
            return
        }

        if recursiveSearch {
            if !trimmedQ.isEmpty {
                await performRecursiveSearch(host: host, path: path, query: trimmedQ, gen: myGen)
                return
            }
        }

        var qItems = [
            URLQueryItem(name: "path", value: path),
            URLQueryItem(name: "sort", value: sortBy),
            URLQueryItem(name: "order", value: order),
            URLQueryItem(name: "filter", value: filter)
        ]
        if recursiveSearch {
            qItems.append(URLQueryItem(name: "recursive", value: "1"))
        }
        if !trimmedQ.isEmpty {
            qItems.append(URLQueryItem(name: "q", value: trimmedQ))
        }

        isLoading = true
        activeTreeTask = Task { [weak self] in
            await self?.loadTree(path: path)
        }
        do {
            let (data, resp) = try await authedDataWithHeal(host: host, route: "/api/list", query: qItems, timeout: 12, allowHeal: false)
            guard myGen == browseGen, myHostGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            guard resp.statusCode == 200 else {
                isLoading = false
                connectionError = resp.statusCode == 401
                    ? "Session expired on \(host.name) (HTTP 401). Tap Re-Pair to reconnect."
                    : "Failed to load folder (HTTP \(resp.statusCode))."
                return
            }
            let list = try JSONDecoder().decode(ListResponseIOS.self, from: data)
            guard myGen == browseGen, myHostGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            self.currentPath = list.path.isEmpty ? path : list.path
            self.currentFolderName = list.name.isEmpty ? URL(fileURLWithPath: path).lastPathComponent : list.name
            self.parentPath = list.parentPath
            self.currentFolderSizeBytes = list.totalSizeBytes
            self.listFolders = list.folders
            self.files = list.files
            self.selectedPaths = self.selectedPaths.intersection(Set(list.files.map { $0.path }))
            self.isLoading = false
        } catch {
            if error is CancellationError || (error as? URLError)?.code == .cancelled {
                return
            }
            if myGen == browseGen, myHostGen == hostGen {
                self.isLoading = false
                self.connectionError = "Load failed for \(host.name): \(error.localizedDescription)"
            }
        }
    }

    private func performRecursiveSearch(host: SavedHostIOS, path: String, query: String, gen: Int) async {
        isLoading = true
        do {
            let (data, resp) = try await authedDataWithHeal(
                host: host,
                route: "/api/search",
                query: [URLQueryItem(name: "path", value: path), URLQueryItem(name: "q", value: query)],
                timeout: 25
            )
            guard resp.statusCode == 200 else {
                if gen == browseGen { isLoading = false }
                return
            }
            let res = try JSONDecoder().decode(SearchResponseIOS.self, from: data)
            guard gen == browseGen, activeHost?.hostId == host.hostId else { return }
            self.listFolders = []
            self.files = res.files
            self.isLoading = false
        } catch {
            if gen == browseGen {
                self.isLoading = false
                showToast("Search failed: \(error.localizedDescription)")
            }
        }
    }

    func loadSpaceHogs() async {
        guard let host = activeHost, !currentPath.isEmpty else { return }
        isLoading = true
        if host.isLocalDevice {
            guard let peer = peerServer else { isLoading = false; return }
            let largest = peer.localLargestFiles(path: currentPath, limit: 80)
            self.isSpaceHogsMode = true
            self.isGalleryMode = false
            self.listFolders = []
            self.files = largest
            self.isLoading = false
            return
        }
        do {
            let (data, resp) = try await authedDataWithHeal(
                host: host,
                route: "/api/largest",
                query: [
                    URLQueryItem(name: "path", value: currentPath),
                    URLQueryItem(name: "filter", value: "all"),
                    URLQueryItem(name: "limit", value: "80")
                ],
                timeout: 30
            )
            guard resp.statusCode == 200 else {
                isLoading = false
                showToast("Space Hogs scan failed (HTTP \(resp.statusCode))")
                return
            }
            let largest = try JSONDecoder().decode(LargestResponseIOS.self, from: data)
            self.isSpaceHogsMode = true
            self.isGalleryMode = false
            self.listFolders = []
            self.files = largest.files
            self.isLoading = false
        } catch {
            isLoading = false
            showToast("Space Hogs scan failed: \(error.localizedDescription)")
        }
    }

    func exitSpaceHogs() {
        isSpaceHogsMode = false
        if !currentPath.isEmpty {
            Task { await loadFolder(path: currentPath) }
        }
    }

    func loadAllFilesGallery(resetSortToNewest: Bool = true) async {
        guard let host = activeHost else { return }
        activeTreeTask?.cancel()
        isSpaceHogsMode = false
        isGalleryMode = true
        connectionError = nil
        browseGen += 1
        let myGen = browseGen
        let myHostGen = hostGen

        if resetSortToNewest, let p = prefs {
            p.mainSortMode = "date:desc"
            p.viewMode = "grid"
        }
        let mainSort = prefs?.mainSortMode ?? "date:desc"
        let parts = mainSort.split(separator: ":").map(String.init)
        let sortBy = parts.first ?? "date"
        let order = parts.count > 1 ? parts[1] : "desc"
        let filter = prefs?.mediaFilter ?? "all"
        let trimmedQ = searchQuery.trimmingCharacters(in: .whitespacesAndNewlines)

        isLoading = true
        loadingStatusText = "Loading All Files Gallery..."

        if host.isLocalDevice {
            guard let peer = peerServer else { isLoading = false; return }
            let list = await Task.detached(priority: .userInitiated) {
                peer.localGallery(sortBy: sortBy, order: order, filter: filter, query: trimmedQ, limit: 1500)
            }.value
            guard myGen == browseGen, myHostGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            self.currentFolderName = "All Files Gallery"
            self.currentFolderSizeBytes = list.totalSizeBytes
            self.listFolders = []
            self.files = list.files
            self.selectedPaths = self.selectedPaths.intersection(Set(list.files.map { $0.path }))
            self.isLoading = false
            return
        }

        var qItems = [
            URLQueryItem(name: "sort", value: sortBy),
            URLQueryItem(name: "order", value: order),
            URLQueryItem(name: "filter", value: filter),
            URLQueryItem(name: "limit", value: "1500")
        ]
        if !trimmedQ.isEmpty {
            qItems.append(URLQueryItem(name: "q", value: trimmedQ))
        }
        do {
            var (data, resp) = try await authedDataWithHeal(host: host, route: "/api/gallery", query: qItems, timeout: 25, allowHeal: false)
            if resp.statusCode == 404, !currentPath.isEmpty {
                var fallbackQ = [
                    URLQueryItem(name: "path", value: currentPath),
                    URLQueryItem(name: "sort", value: sortBy),
                    URLQueryItem(name: "order", value: order),
                    URLQueryItem(name: "filter", value: filter),
                    URLQueryItem(name: "recursive", value: "1")
                ]
                if !trimmedQ.isEmpty {
                    fallbackQ.append(URLQueryItem(name: "q", value: trimmedQ))
                }
                (data, resp) = try await authedDataWithHeal(host: host, route: "/api/list", query: fallbackQ, timeout: 25, allowHeal: false)
            }
            guard myGen == browseGen, myHostGen == hostGen, activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
            guard resp.statusCode == 200 else {
                isLoading = false
                showToast("Gallery load failed (HTTP \(resp.statusCode))")
                return
            }
            let list = try JSONDecoder().decode(ListResponseIOS.self, from: data)
            self.currentFolderName = "All Files Gallery"
            self.currentFolderSizeBytes = list.totalSizeBytes
            self.listFolders = []
            self.files = list.files
            self.selectedPaths = self.selectedPaths.intersection(Set(list.files.map { $0.path }))
            self.isLoading = false
        } catch {
            if error is CancellationError || (error as? URLError)?.code == .cancelled { return }
            if myGen == browseGen, myHostGen == hostGen {
                isLoading = false
                showToast("Gallery load failed: \(error.localizedDescription)")
            }
        }
    }

    func exitAllFilesGallery() {
        isGalleryMode = false
        if !currentPath.isEmpty {
            Task { await loadFolder(path: currentPath) }
        }
    }

    func loadTree(path: String) async {
        guard let host = activeHost else { return }
        let reqSort = prefs?.treeSortMode ?? "size"
        if host.isLocalDevice {
            if let peer = peerServer {
                let tree = await Task.detached(priority: .userInitiated) {
                    peer.localTree(path: path, sortBy: reqSort)
                }.value
                guard activeHost?.hostId == host.hostId, !Task.isCancelled else { return }
                self.treeFolders = sortTreeFolders(tree.children, mode: reqSort)
            }
            return
        }
        treeGen += 1
        let myGen = treeGen
        if let (data, resp) = try? await authedDataWithHeal(
            host: host,
            route: "/api/tree",
            query: [URLQueryItem(name: "path", value: path), URLQueryItem(name: "sort", value: reqSort)],
            timeout: 10,
            allowHeal: false
        ), resp.statusCode == 200,
           let tree = try? JSONDecoder().decode(TreeResponseIOS.self, from: data) {
            guard myGen == treeGen, activeHost?.hostId == host.hostId else { return }
            self.treeFolders = sortTreeFolders(tree.children, mode: reqSort)
        }
    }

    func toggleTreeSort() {
        let cur = prefs?.treeSortMode ?? "size"
        let order = ["size", "date", "name"]
        let idx = order.firstIndex(of: cur) ?? 0
        let next = order[(idx + 1) % order.count]
        prefs?.treeSortMode = next
        treeFolders = sortTreeFolders(treeFolders, mode: next)
        if !currentPath.isEmpty {
            Task { await loadTree(path: currentPath) }
        }
    }

    func rescanDisks() async {
        guard let host = activeHost else { return }
        if host.isLocalDevice {
            peerServer?.refreshPhotosStats()
            await loadRoots(for: host, initialPath: currentPath.isEmpty ? nil : currentPath)
            showToast("Refreshed iPhone storage")
            return
        }
        if let (_, resp) = try? await authedDataWithHeal(host: host, route: "/api/rescan", method: "POST", timeout: 10),
           resp.statusCode == 200 {
            showToast("Rescanning drives on \(host.name)...")
            await loadRoots(for: host, initialPath: currentPath.isEmpty ? nil : currentPath)
        }
    }

    func goUp() {
        guard !parentPath.isEmpty else { return }
        Task { await loadFolder(path: parentPath) }
    }

    func createFolder(name: String) async {
        let clean = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, let host = activeHost, !currentPath.isEmpty else { return }
        _ = try? await createFolderOnHost(host: host, parentDir: currentPath, name: clean)
        await loadFolder(path: currentPath)
    }

    func createFolderOnHost(host: SavedHostIOS, parentDir: String, name: String) async throws -> String {
        let clean = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty else { throw NSError(domain: "DeckVault", code: 400, userInfo: [NSLocalizedDescriptionKey: "Folder name cannot be empty"]) }
        if host.isLocalDevice {
            guard let peer = peerServer else { throw NSError(domain: "DeckVault", code: 500, userInfo: [NSLocalizedDescriptionKey: "Local server unavailable"]) }
            return try peer.localCreateFolder(parentDir: parentDir, name: clean)
        }
        let body = try JSONSerialization.data(withJSONObject: ["parentDir": parentDir, "name": clean])
        let (data, resp) = try await authedDataWithHeal(
            host: host,
            route: "/api/folder/create",
            method: "POST",
            body: body,
            contentType: "application/json",
            timeout: 15
        )
        guard resp.statusCode == 200 else {
            throw NSError(domain: "DeckVault", code: resp.statusCode, userInfo: [NSLocalizedDescriptionKey: "Create folder failed (HTTP \(resp.statusCode))"])
        }
        let obj = (try? JSONSerialization.jsonObject(with: data) as? [String: Any]) ?? [:]
        return (obj["path"] as? String) ?? parentDir
    }

    func renameItem(path: String, newName: String) async {
        let clean = newName.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, let host = activeHost else { return }
        if host.isLocalDevice {
            do {
                try peerServer?.localRename(path: path, newName: clean)
                showToast("Renamed to \(clean)")
            } catch {
                showToast(error.localizedDescription)
            }
            await loadFolder(path: currentPath)
            return
        }
        let body = try? JSONSerialization.data(withJSONObject: ["path": path, "newName": clean])
        _ = try? await authedDataWithHeal(
            host: host,
            route: "/api/file/rename",
            method: "POST",
            body: body,
            contentType: "application/json",
            timeout: 15
        )
        await loadFolder(path: currentPath)
    }

    func deleteItem(path: String, permanent: Bool) async {
        await deleteItems(paths: [path], permanent: permanent)
    }

    func deleteItems(paths: [String], permanent: Bool) async {
        guard !paths.isEmpty, let host = activeHost else { return }
        if host.isLocalDevice {
            let deleted = (try? await peerServer?.localDelete(paths: paths)) ?? 0
            selectedPaths.subtract(paths)
            if selectedPaths.isEmpty { isSelectMode = false }
            showToast("Deleted \(deleted) item(s)")
            if !currentPath.isEmpty { await loadFolder(path: currentPath) }
            return
        }
        let body = try? JSONSerialization.data(withJSONObject: ["paths": paths, "recycle": !permanent])
        _ = try? await authedDataWithHeal(
            host: host,
            route: "/api/file/delete",
            method: "POST",
            body: body,
            contentType: "application/json",
            timeout: 30
        )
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

    var firstPairedPcWithFfmpeg: SavedHostIOS? {
        savedHosts.first { !$0.isLocalDevice && $0.ffmpeg }
    }

    var firstRemoteHost: SavedHostIOS? {
        savedHosts.first { !$0.isLocalDevice }
    }

    func offloadSelectedToHostAndFreeSpace(toHost: SavedHostIOS) async {
        let targets = Array(selectedPaths)
        guard !targets.isEmpty else {
            showToast("Select photos or videos to offload")
            return
        }
        uploadProgressText = "Preparing offload to \(toHost.name)..."
        do {
            let (data, _) = try await authedDataWithHeal(host: toHost, route: "/api/roots", timeout: 8, allowHeal: true)
            let roots = try JSONDecoder().decode(RootsResponseIOS.self, from: data)
            let videoQ = roots.quickFolders.first { $0.name.localizedCaseInsensitiveContains("Video") }?.path
            let dlQ = roots.quickFolders.first { $0.name.localizedCaseInsensitiveContains("Download") }?.path
            let destDir = videoQ ?? dlQ ?? roots.quickFolders.first?.path ?? roots.drives.first?.path ?? ""
            guard !destDir.isEmpty else {
                uploadProgressText = ""
                showToast("No writable folder found on \(toHost.name)")
                return
            }
            await transferFiles(paths: targets, toHost: toHost, destinationDir: destDir, move: true)
            peerServer?.refreshPhotosStats()
        } catch {
            uploadProgressText = ""
            showToast("Offload failed: \(error.localizedDescription)")
        }
    }

    func convertAndSaveToPhotos(file: FileItemIOS) async {
        enqueueSaveJob(file: file, forceConvert: true)
    }

    func saveFileToPhotos(file: FileItemIOS, forceConvert: Bool = false) async {
        enqueueSaveJob(file: file, forceConvert: forceConvert)
    }

    func enqueueSaveJob(file: FileItemIOS, host: SavedHostIOS? = nil, forceConvert: Bool = false) {
        guard let targetHost = host ?? activeHost else { return }
        if targetHost.isLocalDevice && file.path.hasPrefix("ph://") {
            showToast("Already in iPhone Photos")
            return
        }

        let kind = forceConvert ? "Convert & Save" : (file.isVideo ? "Save Video" : "Save Photo")
        let alreadyBusy = activeJobTask != nil || jobs.contains(where: { $0.status == .queued })
        let job = QueueJobItemIOS(
            file: file,
            host: targetHost,
            forceConvert: forceConvert,
            kindLabel: kind,
            status: .queued,
            statusMessage: alreadyBusy ? "Waiting in queue..." : "Starting..."
        )
        jobs.append(job)
        if alreadyBusy {
            showToast("Queued \(file.name) (#\(activeJobsCount))")
        }
        processNextJobIfNeeded()
    }

    func cancelJob(id: UUID) {
        guard let idx = jobs.firstIndex(where: { $0.id == id }) else { return }
        if jobs[idx].status == .queued {
            jobs[idx].status = .cancelled
            jobs[idx].statusMessage = "Cancelled"
            jobs[idx].completedAt = Date()
        } else if jobs[idx].status == .running && activeJobId == id {
            jobs[idx].status = .cancelled
            jobs[idx].statusMessage = "Cancelling..."
            activeJobTask?.cancel()
        }
    }

    func retryJob(id: UUID) {
        guard let idx = jobs.firstIndex(where: { $0.id == id }) else { return }
        guard jobs[idx].status == .failed || jobs[idx].status == .cancelled else { return }
        jobs[idx].status = .queued
        jobs[idx].statusMessage = "Waiting in queue..."
        jobs[idx].errorText = nil
        jobs[idx].progress = nil
        jobs[idx].completedAt = nil
        processNextJobIfNeeded()
    }

    func clearFinishedJobs() {
        jobs.removeAll { !$0.status.isActive }
    }

    private func updateJob(_ id: UUID, _ mutate: (inout QueueJobItemIOS) -> Void) {
        guard let idx = jobs.firstIndex(where: { $0.id == id }) else { return }
        mutate(&jobs[idx])
    }

    private func processNextJobIfNeeded() {
        guard activeJobTask == nil else { return }
        guard let nextIdx = jobs.firstIndex(where: { $0.status == .queued }) else {
            uploadProgressText = ""
            transferProgressFraction = 0
            return
        }
        let jobId = jobs[nextIdx].id
        activeJobId = jobId
        jobs[nextIdx].status = .running
        jobs[nextIdx].statusMessage = "Preparing \(jobs[nextIdx].file.name)..."

        activeJobTask = Task { [weak self] in
            guard let self else { return }
            await self.executeSaveJob(jobId: jobId)
            self.activeJobTask = nil
            self.activeJobId = nil
            self.processNextJobIfNeeded()
        }
    }

    private func executeSaveJob(jobId: UUID) async {
        guard let snapshot = jobs.first(where: { $0.id == jobId }) else { return }
        let file = snapshot.file
        let host = snapshot.host
        let forceConvert = snapshot.forceConvert

        func setStatus(_ text: String, progress: Double? = nil) {
            self.uploadProgressText = text
            if let p = progress {
                self.transferProgressFraction = p
            }
            self.updateJob(jobId) { job in
                guard job.status == .running else { return }
                job.statusMessage = text
                if let p = progress {
                    job.progress = p
                }
            }
        }

        do {
            try Task.checkCancellation()

            if file.isVideo, !host.isLocalDevice, host.ffmpeg,
               (forceConvert || MediaSaverIOS.isNonAppleContainer(file.name)) {
                setStatus("Converting \(file.name) on \(host.name)...")
                if let outcome = try await MediaSaverIOS.saveRemoteVideoDirectlyToPhotos(
                    host: host,
                    remotePath: file.path,
                    filename: file.name,
                    onStatus: { status in
                        Task { @MainActor in setStatus(status) }
                    }
                ) {
                    try Task.checkCancellation()
                    peerServer?.refreshPhotosStats()
                    let doneText: String
                    switch outcome {
                    case .savedToPhotos:
                        doneText = "Converted & saved to iPhone Photos"
                    case .savedToFiles(_, let reason):
                        doneText = reason
                    }
                    updateJob(jobId) {
                        $0.status = .done
                        $0.statusMessage = doneText
                        $0.progress = 1.0
                        $0.completedAt = Date()
                    }
                    showToast("\(file.name): \(doneText)")
                    return
                }
            }

            try Task.checkCancellation()
            let localURL: URL?
            if host.isLocalDevice {
                localURL = URL(fileURLWithPath: file.path)
            } else {
                setStatus("Downloading \(file.name)...")
                localURL = await downloadToTemp(file: file, host: host, showStatus: false)
            }
            try Task.checkCancellation()
            guard let url = localURL else {
                throw NSError(domain: "DeckVault", code: 1, userInfo: [NSLocalizedDescriptionKey: "Download failed for \(file.name)"])
            }
            defer { if !host.isLocalDevice { try? FileManager.default.removeItem(at: url) } }

            if file.isVideo {
                setStatus("Saving \(file.name) to Photos...")
                let outcome = try await MediaSaverIOS.saveVideoToPhotos(
                    localURL: url,
                    filename: file.name,
                    sourceHost: host,
                    remotePath: file.path,
                    fallbackPcHost: firstPairedPcWithFfmpeg,
                    forceConvert: forceConvert
                ) { status in
                    Task { @MainActor in setStatus(status) }
                }
                try Task.checkCancellation()
                let doneText: String
                switch outcome {
                case .savedToPhotos(let converted):
                    doneText = converted ? "Converted & saved to iPhone Photos" : "Saved to iPhone Photos"
                case .savedToFiles(_, let reason):
                    doneText = reason
                }
                updateJob(jobId) {
                    $0.status = .done
                    $0.statusMessage = doneText
                    $0.progress = 1.0
                    $0.completedAt = Date()
                }
                showToast("\(file.name): \(doneText)")
            } else {
                setStatus("Saving \(file.name) to Photos...")
                try await MediaSaverIOS.saveImageToPhotos(localURL: url)
                try Task.checkCancellation()
                updateJob(jobId) {
                    $0.status = .done
                    $0.statusMessage = "Saved to iPhone Photos"
                    $0.progress = 1.0
                    $0.completedAt = Date()
                }
                showToast("\(file.name): Saved to iPhone Photos")
            }
            peerServer?.refreshPhotosStats()
        } catch is CancellationError {
            updateJob(jobId) {
                $0.status = .cancelled
                $0.statusMessage = "Cancelled"
                $0.completedAt = Date()
            }
        } catch {
            let msg = error.localizedDescription
            updateJob(jobId) {
                $0.status = .failed
                $0.statusMessage = msg
                $0.errorText = msg
                $0.completedAt = Date()
            }
            showToast("\(file.name) failed: \(msg)")
        }
    }

    func saveSelectedToPhotos() async {
        let chosen = files.filter { selectedPaths.contains($0.path) && ($0.isImage || $0.isVideo) }
        guard !chosen.isEmpty else {
            showToast("Select photos or videos to save")
            return
        }
        guard let host = activeHost else { return }
        var queuedCount = 0
        for file in chosen {
            if host.isLocalDevice && file.path.hasPrefix("ph://") {
                continue
            }
            enqueueSaveJob(file: file, host: host, forceConvert: false)
            queuedCount += 1
        }
        clearSelection()
        isSelectMode = false
        if queuedCount > 0 {
            showToast("Queued \(queuedCount) item(s) — check Jobs tab")
        } else {
            showToast("Already in iPhone Photos")
        }
    }

    func transferFiles(paths: [String], toHost: SavedHostIOS, destinationDir: String, move: Bool) async {
        guard !paths.isEmpty, let srcHost = activeHost else { return }
        let useRecycle = prefs?.recycleByDefault ?? true
        let verb = move ? "Moving" : "Copying"

        // Case 1: Local iPhone -> Local iPhone
        if srcHost.isLocalDevice && toHost.isLocalDevice {
            guard let peer = peerServer else { return }
            uploadProgressText = "\(verb) \(paths.count) item(s)..."
            do {
                let count = try await peer.localTransfer(paths: paths, destinationDir: destinationDir, move: move)
                uploadProgressText = ""
                clearSelection()
                isSelectMode = false
                showToast("\(move ? "Moved" : "Copied") \(count) item(s)")
                if !currentPath.isEmpty { await loadFolder(path: currentPath) }
            } catch {
                uploadProgressText = ""
                showToast("Transfer failed: \(error.localizedDescription)")
            }
            return
        }

        // Case 4: Same Remote Host -> Same Remote Host
        if !srcHost.isLocalDevice && srcHost.hostId == toHost.hostId {
            uploadProgressText = "\(verb) \(paths.count) item(s)..."
            let body = try? JSONSerialization.data(withJSONObject: [
                "paths": paths,
                "destinationDir": destinationDir,
                "mode": move ? "move" : "copy",
                "conflict": "rename"
            ])
            do {
                let (_, resp) = try await authedDataWithHeal(
                    host: srcHost,
                    route: "/api/file/transfer",
                    method: "POST",
                    body: body,
                    contentType: "application/json",
                    timeout: 120
                )
                uploadProgressText = ""
                if resp.statusCode == 200 {
                    clearSelection()
                    isSelectMode = false
                    showToast("\(move ? "Moved" : "Copied") \(paths.count) item(s)")
                    if !currentPath.isEmpty { await loadFolder(path: currentPath) }
                } else {
                    showToast("Transfer failed (HTTP \(resp.statusCode))")
                }
            } catch {
                uploadProgressText = ""
                showToast("Transfer failed: \(error.localizedDescription)")
            }
            return
        }

        // Case 2: Local iPhone -> Remote Host
        if srcHost.isLocalDevice && !toHost.isLocalDevice {
            guard let peer = peerServer else { return }
            var okPaths: [String] = []
            for (idx, p) in paths.enumerated() {
                transferProgressFraction = Double(idx) / Double(max(1, paths.count))
                var tempToClean: URL?
                let fileURL: URL
                let fname: String
                if p.hasPrefix("ph://") {
                    let localId = String(p.dropFirst(5))
                    do {
                        let exp = try await peer.localExportAssetToTemp(localIdentifier: localId)
                        fileURL = exp.url
                        fname = exp.filename
                        tempToClean = exp.url
                    } catch {
                        continue
                    }
                } else {
                    fileURL = URL(fileURLWithPath: p)
                    fname = fileURL.lastPathComponent
                }
                defer { if let t = tempToClean { try? FileManager.default.removeItem(at: t) } }
                uploadProgressText = "Sending \(idx + 1)/\(paths.count): \(fname)"
                if await uploadFileDirect(toHost: toHost, fileURL: fileURL, filename: fname, destDir: destinationDir) {
                    okPaths.append(p)
                }
            }
            if move && !okPaths.isEmpty {
                _ = try? await peer.localDelete(paths: okPaths)
            }
            transferProgressFraction = 0
            uploadProgressText = ""
            clearSelection()
            isSelectMode = false
            showToast("\(move ? "Moved" : "Sent") \(okPaths.count)/\(paths.count) item(s) to \(toHost.name)")
            if !currentPath.isEmpty { await loadFolder(path: currentPath) }
            return
        }

        // Case 3: Remote Host -> Local iPhone
        if !srcHost.isLocalDevice && toHost.isLocalDevice {
            let destIsPhotos = destinationDir.hasPrefix("/Photos Library")
            let targetDir = DeckVaultPeerServer.documentsURL()
            let chosenDirURL = destIsPhotos ? targetDir : URL(fileURLWithPath: destinationDir)
            if !destIsPhotos {
                try? FileManager.default.createDirectory(at: chosenDirURL, withIntermediateDirectories: true)
            }
            var okPaths: [String] = []
            var convertedCount = 0
            var filesFallbackCount = 0

            for (idx, p) in paths.enumerated() {
                transferProgressFraction = Double(idx) / Double(max(1, paths.count))
                let fileObj = files.first(where: { $0.path == p })
                let fname = MediaSaverIOS.sanitizeFilename(fileObj?.name ?? URL(fileURLWithPath: p).lastPathComponent)
                let ext = "." + (fname as NSString).pathExtension.lowercased()
                let isVideo = fileObj?.isVideo ?? DeckVaultPeerServer.videoExts.contains(ext)
                if destIsPhotos && isVideo && srcHost.ffmpeg && MediaSaverIOS.isNonAppleContainer(fname) {
                    if let outcome = try? await MediaSaverIOS.saveRemoteVideoDirectlyToPhotos(
                        host: srcHost,
                        remotePath: p,
                        filename: fname,
                        onStatus: { status in self.uploadProgressText = "\(idx + 1)/\(paths.count): \(status)" }
                    ) {
                        switch outcome {
                        case .savedToPhotos(let converted):
                            if converted { convertedCount += 1 }
                        case .savedToFiles:
                            filesFallbackCount += 1
                        }
                        okPaths.append(p)
                        continue
                    }
                }

                uploadProgressText = "Downloading \(idx + 1)/\(paths.count): \(fname)"

                guard let dlReq = authedRequest(host: srcHost, route: "/api/stream", query: [URLQueryItem(name: "path", value: p)], timeout: 300),
                      let (tmpURL, dlResp) = try? await URLSession.shared.download(for: dlReq),
                      (dlResp as? HTTPURLResponse)?.statusCode == 200 else {
                    continue
                }
                let localTmp = FileManager.default.temporaryDirectory.appendingPathComponent("dv_pull_\(UUID().uuidString)_\(fname)")
                try? FileManager.default.removeItem(at: localTmp)
                do {
                    try FileManager.default.moveItem(at: tmpURL, to: localTmp)
                } catch {
                    try? FileManager.default.removeItem(at: tmpURL)
                    continue
                }
                defer { try? FileManager.default.removeItem(at: localTmp) }

                if destIsPhotos {
                    do {
                        if isVideo {
                            let outcome = try await MediaSaverIOS.saveVideoToPhotos(
                                localURL: localTmp,
                                filename: fname,
                                sourceHost: srcHost,
                                remotePath: p,
                                fallbackPcHost: firstPairedPcWithFfmpeg
                            ) { status in
                                self.uploadProgressText = "\(idx + 1)/\(paths.count): \(status)"
                            }
                            switch outcome {
                            case .savedToPhotos(let converted):
                                if converted { convertedCount += 1 }
                            case .savedToFiles:
                                filesFallbackCount += 1
                            }
                        } else {
                            try await MediaSaverIOS.saveImageToPhotos(localURL: localTmp)
                        }
                        okPaths.append(p)
                    } catch {}
                } else {
                    let destURL = uniqueLocalFileURL(in: chosenDirURL, filename: fname)
                    if (try? FileManager.default.moveItem(at: localTmp, to: destURL)) != nil {
                        okPaths.append(p)
                    }
                }
            }

            if move && !okPaths.isEmpty {
                let delBody = try? JSONSerialization.data(withJSONObject: ["paths": okPaths, "recycle": useRecycle])
                _ = try? await authedDataWithHeal(
                    host: srcHost,
                    route: "/api/file/delete",
                    method: "POST",
                    body: delBody,
                    contentType: "application/json",
                    timeout: 30
                )
            }
            peerServer?.refreshPhotosStats()
            transferProgressFraction = 0
            uploadProgressText = ""
            clearSelection()
            isSelectMode = false

            if filesFallbackCount > 0 {
                showToast("\(move ? "Moved" : "Saved") \(okPaths.count)/\(paths.count) (\(filesFallbackCount) to Files → Saved Videos)")
            } else if convertedCount > 0 {
                showToast("\(move ? "Moved" : "Saved") \(okPaths.count)/\(paths.count) to iPhone Photos (converted \(convertedCount))")
            } else {
                showToast("\(move ? "Moved" : "Saved") \(okPaths.count)/\(paths.count) item(s) to iPhone")
            }
            if !currentPath.isEmpty { await loadFolder(path: currentPath) }
            return
        }

        // Case 5: Remote Host A -> Remote Host B (try fast /api/file/pull first, relay fallback)
        var okPaths: [String] = []
        uploadProgressText = "\(verb) \(paths.count) item(s) to \(toHost.name)..."
        if let pullBody = try? JSONSerialization.data(withJSONObject: [
            "sourceBaseUrl": "http://\(srcHost.ip):\(srcHost.port)",
            "sourceToken": srcHost.token,
            "paths": paths,
            "destinationDir": destinationDir,
            "conflict": "rename"
        ]),
           let (pullData, pullResp) = try? await authedDataWithHeal(
            host: toHost,
            route: "/api/file/pull",
            method: "POST",
            body: pullBody,
            contentType: "application/json",
            timeout: 300
           ),
           pullResp.statusCode == 200,
           let parsed = try? JSONDecoder().decode(TransferResponseIOS.self, from: pullData) {
            for r in parsed.results ?? [] {
                if let s = r.src, !s.isEmpty { okPaths.append(s) }
            }
        }

        let remaining = paths.filter { !okPaths.contains($0) }
        for (idx, p) in remaining.enumerated() {
            transferProgressFraction = Double(idx) / Double(max(1, remaining.count))
            let fname = MediaSaverIOS.sanitizeFilename(files.first(where: { $0.path == p })?.name ?? URL(fileURLWithPath: p).lastPathComponent)
            uploadProgressText = "Relaying \(idx + 1)/\(remaining.count): \(fname)"
            guard let dlReq = authedRequest(host: srcHost, route: "/api/stream", query: [URLQueryItem(name: "path", value: p)], timeout: 300),
                  let (tmpURL, dlResp) = try? await URLSession.shared.download(for: dlReq),
                  (dlResp as? HTTPURLResponse)?.statusCode == 200 else { continue }
            defer { try? FileManager.default.removeItem(at: tmpURL) }
            if await uploadFileDirect(toHost: toHost, fileURL: tmpURL, filename: fname, destDir: destinationDir) {
                okPaths.append(p)
            }
        }

        if move && !okPaths.isEmpty {
            let delBody = try? JSONSerialization.data(withJSONObject: ["paths": okPaths, "recycle": useRecycle])
            _ = try? await authedDataWithHeal(
                host: srcHost,
                route: "/api/file/delete",
                method: "POST",
                body: delBody,
                contentType: "application/json",
                timeout: 30
            )
        }
        transferProgressFraction = 0
        uploadProgressText = ""
        clearSelection()
        isSelectMode = false
        showToast("\(move ? "Moved" : "Copied") \(okPaths.count)/\(paths.count) item(s) to \(toHost.name)")
        if !currentPath.isEmpty {
            await loadFolder(path: currentPath)
        }
    }

    private func uploadFileDirect(toHost: SavedHostIOS, fileURL: URL, filename: String, destDir: String) async -> Bool {
        guard var upReq = authedRequest(
            host: toHost,
            route: "/api/file/upload",
            query: [
                URLQueryItem(name: "dir", value: destDir),
                URLQueryItem(name: "name", value: filename),
                URLQueryItem(name: "conflict", value: "rename")
            ],
            method: "POST",
            timeout: 600
        ) else { return false }
        upReq.setValue("application/octet-stream", forHTTPHeaderField: "Content-Type")
        guard let (_, upResp) = try? await URLSession.shared.upload(for: upReq, fromFile: fileURL),
              (upResp as? HTTPURLResponse)?.statusCode == 200 else {
            return false
        }
        return true
    }

    private func uniqueLocalFileURL(in dir: URL, filename: String) -> URL {
        let base = dir.appendingPathComponent(filename)
        if !FileManager.default.fileExists(atPath: base.path) {
            return base
        }
        let stem = (filename as NSString).deletingPathExtension
        let ext = (filename as NSString).pathExtension
        for idx in 1...999 {
            let nextName = ext.isEmpty ? "\(stem) (\(idx))" : "\(stem) (\(idx)).\(ext)"
            let candidate = dir.appendingPathComponent(nextName)
            if !FileManager.default.fileExists(atPath: candidate.path) {
                return candidate
            }
        }
        return dir.appendingPathComponent("\(UUID().uuidString)_\(filename)")
    }

    func fetchRootsAndFolders(host: SavedHostIOS, path: String?) async -> (drives: [DriveInfoIOS], quickFolders: [QuickFolderIOS], folders: [FolderItemIOS], currentPath: String, parentPath: String) {
        if host.isLocalDevice {
            guard let peer = peerServer else { return ([], [], [], "", "") }
            let roots = peer.localRoots()
            let target = (path?.isEmpty == false) ? path! : "/Photos Library"
            let list = peer.localList(path: target, sortBy: "name", order: "asc", filter: "all", query: "")
            return (roots.drives, roots.quickFolders, list.folders, list.path.isEmpty ? target : list.path, list.parentPath)
        }

        var drivesOut: [DriveInfoIOS] = []
        var qfOut: [QuickFolderIOS] = []
        if let (rData, rResp) = try? await authedDataWithHeal(host: host, route: "/api/roots", timeout: 8),
           rResp.statusCode == 200,
           let roots = try? JSONDecoder().decode(RootsResponseIOS.self, from: rData) {
            drivesOut = Self.sanitizeDrives(roots.drives)
            qfOut = roots.quickFolders
        }
        let targetPath = (path?.isEmpty == false) ? path! : (qfOut.first?.path ?? drivesOut.first?.path ?? "")
        guard !targetPath.isEmpty,
              let (lData, lResp) = try? await authedDataWithHeal(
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
              lResp.statusCode == 200,
              let list = try? JSONDecoder().decode(ListResponseIOS.self, from: lData) else {
            return (drivesOut, qfOut, [], targetPath, "")
        }
        return (drivesOut, qfOut, list.folders, list.path.isEmpty ? targetPath : list.path, list.parentPath)
    }

    func registerThisIPhoneOnHost(_ host: SavedHostIOS, iphoneIP: String, iphonePin: String, deviceName: String? = nil) async {
        guard !host.isLocalDevice, !iphoneIP.isEmpty else {
            showToast("iPhone Wi-Fi IP unavailable")
            return
        }
        let label = (deviceName ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        let resolvedLabel = label.isEmpty ? DeckVaultPeerServer.currentDeviceName() : label
        let body = try? JSONSerialization.data(withJSONObject: [
            "ip": iphoneIP,
            "port": 48720,
            "pin": iphonePin,
            "label": resolvedLabel
        ])
        do {
            let (_, resp) = try await authedDataWithHeal(
                host: host,
                route: "/api/fleet/pair",
                method: "POST",
                body: body,
                contentType: "application/json",
                timeout: 8
            )
            if resp.statusCode == 200 {
                _ = await syncFleet(from: host)
                showToast("Added \(resolvedLabel) to \(host.name)")
            } else {
                showToast("Could not add iPhone to \(host.name) (HTTP \(resp.statusCode))")
            }
        } catch {
            showToast("Failed: \(error.localizedDescription)")
        }
    }

    func uploadFileURL(_ fileURL: URL, filename: String) async {
        guard let host = activeHost, !currentPath.isEmpty else { return }
        let safeName = MediaSaverIOS.sanitizeFilename(filename)
        if host.isLocalDevice {
            guard let peer = peerServer else { return }
            uploadProgressText = "Importing \(safeName)..."
            do {
                try await peer.localImportFile(from: fileURL, filename: safeName, destinationDir: currentPath)
                uploadProgressText = ""
                showToast("Saved \(safeName)")
                await loadFolder(path: currentPath)
            } catch {
                uploadProgressText = ""
                showToast("Import failed: \(error.localizedDescription)")
            }
            return
        }
        guard var req = authedRequest(
            host: host,
            route: "/api/file/upload",
            query: [
                URLQueryItem(name: "dir", value: currentPath),
                URLQueryItem(name: "name", value: safeName),
                URLQueryItem(name: "conflict", value: "rename")
            ],
            method: "POST",
            timeout: 600
        ) else { return }
        req.setValue("application/octet-stream", forHTTPHeaderField: "Content-Type")
        uploadProgressText = "Uploading \(safeName)..."
        do {
            let (_, resp) = try await URLSession.shared.upload(for: req, fromFile: fileURL)
            uploadProgressText = ""
            if (resp as? HTTPURLResponse)?.statusCode == 200 {
                showToast("Uploaded \(safeName)")
                await loadFolder(path: currentPath)
            } else {
                showToast("Upload failed")
            }
        } catch {
            uploadProgressText = ""
            showToast("Upload failed: \(error.localizedDescription)")
        }
    }

    func uploadData(_ data: Data, filename: String) async {
        let tmp = FileManager.default.temporaryDirectory.appendingPathComponent("dv_up_\(UUID().uuidString)_\(MediaSaverIOS.sanitizeFilename(filename))")
        do {
            try data.write(to: tmp)
            defer { try? FileManager.default.removeItem(at: tmp) }
            await uploadFileURL(tmp, filename: filename)
        } catch {
            showToast("Upload failed: \(error.localizedDescription)")
        }
    }

    func toggleRecursiveSearch() {
        recursiveSearch.toggle()
        if !currentPath.isEmpty {
            Task { await loadFolder(path: currentPath) }
        }
    }

    func thumbnailURL(for file: FileItemIOS, width: Int = 360) -> URL? {
        guard let host = activeHost, !host.isLocalDevice else { return nil }
        let route = file.isVideo ? "/api/video/thumbnail" : "/api/image"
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
            let safeName = MediaSaverIOS.sanitizeFilename(file.name, fallbackExt: file.extension.isEmpty ? "mp4" : file.extension)
            comps.path = "/api/stream/\(safeName)"
        }
        comps.queryItems = [
            URLQueryItem(name: "path", value: file.path),
            URLQueryItem(name: "token", value: host.token)
        ]
        return comps.url
    }

    func storyboardURL(for file: FileItemIOS, cols: Int = 4, rows: Int = 4) -> URL? {
        guard let host = activeHost, !host.isLocalDevice, file.isVideo else { return nil }
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = host.ip
        comps.port = host.port
        comps.path = "/api/video/storyboard"
        comps.queryItems = [
            URLQueryItem(name: "path", value: file.path),
            URLQueryItem(name: "cols", value: String(cols)),
            URLQueryItem(name: "rows", value: String(rows)),
            URLQueryItem(name: "token", value: host.token)
        ]
        return comps.url
    }

    func streamURL(for file: FileItemIOS) -> URL? {
        guard let host = activeHost else { return nil }
        if host.isLocalDevice {
            if file.path.hasPrefix("ph://") { return nil }
            return URL(fileURLWithPath: file.path)
        }
        let ext = file.extension.lowercased()
        let needsHls = file.isVideo && host.ffmpeg && ["mkv", "avi", "ts", "m2ts", "mts", "webm", "flv", "wmv", "mpg", "mpeg", "vob"].contains(ext)
        if needsHls {
            return hlsURL(for: file, host: host)
        }
        return directStreamURL(for: file, host: host)
    }

    func playableFallbackURL(for file: FileItemIOS) -> URL? {
        guard let host = activeHost, !host.isLocalDevice, host.ffmpeg, file.isVideo else { return nil }
        let ext = file.extension.lowercased()
        let alreadyHls = ["mkv", "avi", "ts", "m2ts", "mts", "webm", "flv", "wmv", "mpg", "mpeg", "vob"].contains(ext)
        if alreadyHls {
            return directStreamURL(for: file, host: host)
        }
        return hlsURL(for: file, host: host)
    }

    func loadLocalVideoPlayerItem(for file: FileItemIOS) async -> AVPlayerItem? {
        if file.path.hasPrefix("ph://") {
            let localId = String(file.path.dropFirst(5))
            let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localId], options: nil)
            guard let asset = fetch.firstObject else { return nil }
            let opts = PHVideoRequestOptions()
            opts.isNetworkAccessAllowed = true
            opts.deliveryMode = .automatic
            return await withCheckedContinuation { cont in
                PHImageManager.default().requestPlayerItem(forVideo: asset, options: opts) { item, _ in
                    cont.resume(returning: item)
                }
            }
        }
        return AVPlayerItem(url: URL(fileURLWithPath: file.path))
    }

    func downloadToTemp(file: FileItemIOS, host: SavedHostIOS? = nil, showStatus: Bool = true) async -> URL? {
        guard let host = host ?? activeHost else { return nil }
        if host.isLocalDevice {
            if file.path.hasPrefix("ph://"), let peer = peerServer {
                return try? await peer.localExportAssetToTemp(localIdentifier: String(file.path.dropFirst(5))).url
            }
            let local = URL(fileURLWithPath: file.path)
            return FileManager.default.fileExists(atPath: local.path) ? local : nil
        }

        guard let req = authedRequest(
            host: host,
            route: "/api/stream",
            query: [URLQueryItem(name: "path", value: file.path)],
            timeout: 300
        ) else { return nil }
        if showStatus {
            uploadProgressText = "Downloading \(file.name)..."
        }
        do {
            let (tmpURL, resp) = try await URLSession.shared.download(for: req)
            let code = (resp as? HTTPURLResponse)?.statusCode ?? 500
            guard code == 200 else {
                try? FileManager.default.removeItem(at: tmpURL)
                if showStatus {
                    uploadProgressText = ""
                    showToast("Download failed (HTTP \(code))")
                }
                return nil
            }
            let safeName = MediaSaverIOS.sanitizeFilename(file.name, fallbackExt: file.extension.isEmpty ? "bin" : file.extension)
            let dest = FileManager.default.temporaryDirectory.appendingPathComponent("dv_dl_\(UUID().uuidString)_\(safeName)")
            if FileManager.default.fileExists(atPath: dest.path) {
                try? FileManager.default.removeItem(at: dest)
            }
            try FileManager.default.moveItem(at: tmpURL, to: dest)
            let attrs = try? FileManager.default.attributesOfItem(atPath: dest.path)
            let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
            if sz == 0 {
                try? FileManager.default.removeItem(at: dest)
                if showStatus {
                    uploadProgressText = ""
                    showToast("Downloaded file was empty")
                }
                return nil
            }
            if showStatus { uploadProgressText = "" }
            return dest
        } catch {
            if showStatus {
                uploadProgressText = ""
                showToast("Download failed: \(error.localizedDescription)")
            }
            return nil
        }
    }

    func refreshAllDrives() async {
        isRefreshingAllDrives = true
        let localFree = DeckVaultPeerServer.freeDiskBytes()
        let localTotal = DeckVaultPeerServer.totalDiskBytes()
        let localRoots = peerServer?.localRoots()
        let localHost = savedHosts.first(where: { $0.isLocalDevice }) ?? SavedHostIOS.localDevice(name: DeckVaultPeerServer.currentDeviceName())

        let localSnap = DriveSnapshotIOS(
            host: localHost,
            isLocalDevice: true,
            hostName: peerServer?.deviceName ?? DeckVaultPeerServer.currentDeviceName(),
            os: "iOS",
            online: true,
            drives: localRoots?.drives ?? [
                DriveInfoIOS(
                    name: "iPhone Storage",
                    path: "/Photos Library/Videos",
                    totalBytes: localTotal,
                    usedBytes: max(0, localTotal - localFree),
                    freeBytes: localFree
                )
            ],
            quickFolders: localRoots?.quickFolders ?? [
                QuickFolderIOS(name: "All Videos", path: "/Photos Library/Videos"),
                QuickFolderIOS(name: "Photo Albums", path: "/Photos Library/Albums"),
                QuickFolderIOS(name: "All Photos & Videos", path: "/Photos Library"),
                QuickFolderIOS(name: "Files Documents", path: DeckVaultPeerServer.documentsURL().path)
            ],
            error: nil
        )

        let remotes = savedHosts.filter { !$0.isLocalDevice }
        let remoteSnaps: [DriveSnapshotIOS] = await withTaskGroup(of: (Int, DriveSnapshotIOS).self) { group in
            for (idx, host) in remotes.enumerated() {
                group.addTask {
                    do {
                        let (data, resp) = try await self.authedDataWithHeal(host: host, route: "/api/roots", timeout: 5, allowHeal: false)
                        guard resp.statusCode == 200 else {
                            return (idx, DriveSnapshotIOS(
                                host: host,
                                isLocalDevice: false,
                                hostName: host.name,
                                os: host.os,
                                online: false,
                                drives: [],
                                quickFolders: [],
                                error: "HTTP \(resp.statusCode)"
                            ))
                        }
                        let roots = try JSONDecoder().decode(RootsResponseIOS.self, from: data)
                        return (idx, DriveSnapshotIOS(
                            host: host,
                            isLocalDevice: false,
                            hostName: host.name,
                            os: roots.os ?? host.os,
                            online: true,
                            drives: Self.sanitizeDrives(roots.drives),
                            quickFolders: roots.quickFolders,
                            error: nil
                        ))
                    } catch {
                        return (idx, DriveSnapshotIOS(
                            host: host,
                            isLocalDevice: false,
                            hostName: host.name,
                            os: host.os,
                            online: false,
                            drives: [],
                            quickFolders: [],
                            error: "Offline or unreachable on current Wi-Fi"
                        ))
                    }
                }
            }
            var ordered = Array<(Int, DriveSnapshotIOS)>()
            for await item in group {
                ordered.append(item)
            }
            return ordered.sorted { $0.0 < $1.0 }.map { $0.1 }
        }

        self.allSnapshots = [localSnap] + remoteSnaps
        self.isRefreshingAllDrives = false
    }

    func openDriveFromDashboard(snapshot: DriveSnapshotIOS, path: String) {
        selectedTab = 0
        if let host = snapshot.host {
            if activeHost?.hostId == host.hostId {
                Task { await loadFolder(path: path) }
            } else {
                selectHost(host, initialPath: path)
            }
        }
    }

    func submitRemoteVideoEdit(host: SavedHostIOS, payload: [String: Any]) async throws -> Bool {
        guard var req = authedRequest(host: host, route: "/api/video/edit", method: "POST", timeout: 600) else {
            throw NSError(domain: "DeckVault", code: 10, userInfo: [NSLocalizedDescriptionKey: "Invalid host request"])
        }
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try JSONSerialization.data(withJSONObject: payload)
        let (data, resp) = try await URLSession.shared.data(for: req)
        let code = (resp as? HTTPURLResponse)?.statusCode ?? 0
        if code != 200 {
            let msg = (try? JSONSerialization.jsonObject(with: data) as? [String: Any])?["error"] as? String
                ?? "Server returned HTTP \(code)"
            throw NSError(domain: "DeckVault", code: code, userInfo: [NSLocalizedDescriptionKey: msg])
        }
        return true
    }
}
