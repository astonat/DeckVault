import AVFoundation
import Foundation
import Network
import Photos
import UIKit

struct MountedFolderIOS: Codable, Identifiable, Equatable {
    var id: String { path }
    let name: String
    let path: String
    let bookmarkBase64: String
}

struct StorageBreakdownIOS: Equatable {
    var videosBytes: Int64 = 0
    var photosBytes: Int64 = 0
    var filesBytes: Int64 = 0
    var isScanning: Bool = false
}

/// Native iOS HTTP + UDP discovery peer server compatible with DeckVault Android & Windows Companion.
/// Exposes:
/// - `/Photos Library` (All iPhone Photos & Videos via PhotoKit, no 300-item cap)
/// - `/Photos Library/Videos` (All Videos on the iPhone)
/// - `/Photos Library/Albums` & `/Photos Library/Album/<id>` (Smart Albums & User Albums)
/// - `/Files Documents` (app Documents folder visible in iOS Files app)
final class DeckVaultPeerServer: ObservableObject {
    static let httpPort: UInt16 = 48720
    static let udpPort: UInt16 = 48721
    static let videoExts: Set<String> = [".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".ts", ".m2ts"]
    static let imageExts: Set<String> = [".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".gif"]
    static let audioExts: Set<String> = [".mp3", ".m4a", ".wav", ".aac", ".flac", ".ogg"]

    private static let customNameKey = "dv_custom_device_name"
    private static let mountedFoldersKey = "dv_ios_mounted_folders_v1"
    private static let maxExportCacheBytes: Int64 = 500 * 1024 * 1024

    @Published var isRunning = false
    @Published var pin: String
    @Published var ips: [String] = []
    @Published var photosAuthorized = false
    @Published var photosStatus: PHAuthorizationStatus = .notDetermined
    @Published var totalVideosCount: Int = 0
    @Published var totalPhotosCount: Int = 0
    @Published var deviceName: String
    @Published var mountedFolders: [MountedFolderIOS] = []
    @Published var storageBreakdown = StorageBreakdownIOS()
    private var activeSecurityScopedURLs: [String: URL] = [:]

    let hostId: String

    var detectedModelName: String {
        Self.hardwareModelName()
    }

    private var tcpListener: NWListener?
    private var udpListener: NWListener?
    private var tokens: Set<String> = []
    private let queue = DispatchQueue(label: "com.deckvault.ios.peer", qos: .userInitiated)
    private let exportQueue = DispatchQueue(label: "com.deckvault.ios.export", qos: .userInitiated)
    private let metaLock = NSLock()
    private var assetMetaCache: [String: (name: String, ext: String, sizeBytes: Int64)] = [:]
    private var inFlightExports: [String: [(Result<URL, Error>) -> Void]] = [:]

    init() {
        let defaults = UserDefaults.standard
        if let saved = defaults.string(forKey: "dv_host_id") {
            self.hostId = saved
        } else {
            let fresh = UUID().uuidString.replacingOccurrences(of: "-", with: "").prefix(16).lowercased()
            defaults.set(String(fresh), forKey: "dv_host_id")
            self.hostId = String(fresh)
        }
        self.deviceName = Self.currentDeviceName()
        if let savedPin = defaults.string(forKey: "dv_pin"), savedPin.count == 6 {
            self.pin = savedPin
        } else {
            let freshPin = String(format: "%06d", Int.random(in: 0...999999))
            defaults.set(freshPin, forKey: "dv_pin")
            self.pin = freshPin
        }
        if let arr = defaults.stringArray(forKey: "dv_tokens") {
            self.tokens = Set(arr)
        }
    }

    static func currentDeviceName() -> String {
        if let custom = UserDefaults.standard.string(forKey: customNameKey)?
            .trimmingCharacters(in: .whitespacesAndNewlines),
           !custom.isEmpty {
            return custom
        }
        return hardwareModelName()
    }

    func setDeviceName(_ newName: String) {
        let trimmed = newName.trimmingCharacters(in: .whitespacesAndNewlines)
        if trimmed.isEmpty {
            UserDefaults.standard.removeObject(forKey: Self.customNameKey)
            DispatchQueue.main.async { self.deviceName = Self.hardwareModelName() }
        } else {
            UserDefaults.standard.set(trimmed, forKey: Self.customNameKey)
            DispatchQueue.main.async { self.deviceName = trimmed }
        }
    }

    static func hardwareModelName() -> String {
        var uts = utsname()
        uname(&uts)
        let id = Mirror(reflecting: uts.machine).children.reduce(into: "") { acc, elem in
            if let val = elem.value as? Int8, val != 0 {
                acc.append(Character(UnicodeScalar(UInt8(val))))
            }
        }
        let map: [String: String] = [
            "iPhone12,1": "iPhone 11",
            "iPhone12,3": "iPhone 11 Pro",
            "iPhone12,5": "iPhone 11 Pro Max",
            "iPhone12,8": "iPhone SE (2nd gen)",
            "iPhone13,1": "iPhone 12 mini",
            "iPhone13,2": "iPhone 12",
            "iPhone13,3": "iPhone 12 Pro",
            "iPhone13,4": "iPhone 12 Pro Max",
            "iPhone14,2": "iPhone 13 Pro",
            "iPhone14,3": "iPhone 13 Pro Max",
            "iPhone14,4": "iPhone 13 mini",
            "iPhone14,5": "iPhone 13",
            "iPhone14,6": "iPhone SE (3rd gen)",
            "iPhone14,7": "iPhone 14",
            "iPhone14,8": "iPhone 14 Plus",
            "iPhone15,2": "iPhone 14 Pro",
            "iPhone15,3": "iPhone 14 Pro Max",
            "iPhone15,4": "iPhone 15",
            "iPhone15,5": "iPhone 15 Plus",
            "iPhone16,1": "iPhone 15 Pro",
            "iPhone16,2": "iPhone 15 Pro Max",
            "iPhone17,1": "iPhone 16 Pro",
            "iPhone17,2": "iPhone 16 Pro Max",
            "iPhone17,3": "iPhone 16",
            "iPhone17,4": "iPhone 16 Plus",
            "iPhone17,5": "iPhone 16e",
            "iPhone18,1": "iPhone 17 Pro",
            "iPhone18,2": "iPhone 17 Pro Max",
            "iPhone18,3": "iPhone 17",
            "iPhone18,4": "iPhone 17 Air",
            "iPad13,4": "iPad Pro 11 (3rd gen)",
            "iPad13,8": "iPad Pro 12.9 (5th gen)",
            "iPad14,3": "iPad Pro 11 (4th gen)",
            "iPad14,5": "iPad Pro 12.9 (6th gen)",
            "iPad16,3": "iPad Pro 11 (M4)",
            "iPad16,5": "iPad Pro 13 (M4)"
        ]
        if let known = map[id] { return known }
        if id == "x86_64" || id == "arm64" { return "iPhone Simulator" }
        if !id.isEmpty { return "iPhone (\(id))" }
        return UIDevice.current.model
    }

    func rotatePin() {
        let freshPin = String(format: "%06d", Int.random(in: 0...999999))
        UserDefaults.standard.set(freshPin, forKey: "dv_pin")
        DispatchQueue.main.async { self.pin = freshPin }
    }

    func refreshPhotosStats() {
        let st = PHPhotoLibrary.authorizationStatus(for: .readWrite)
        let allowed = (st == .authorized || st == .limited)
        let vCount = allowed ? PHAsset.fetchAssets(with: .video, options: nil).count : 0
        let pCount = allowed ? PHAsset.fetchAssets(with: .image, options: nil).count : 0
        DispatchQueue.main.async {
            self.photosStatus = st
            self.photosAuthorized = allowed
            self.totalVideosCount = vCount
            self.totalPhotosCount = pCount
        }
        loadMountedFolders()
        computeStorageBreakdownAsync(allowed: allowed)
    }

    func loadMountedFolders() {
        guard let data = UserDefaults.standard.data(forKey: Self.mountedFoldersKey),
              let saved = try? JSONDecoder().decode([MountedFolderIOS].self, from: data) else {
            return
        }
        var valid: [MountedFolderIOS] = []
        for item in saved {
            guard let bData = Data(base64Encoded: item.bookmarkBase64) else { continue }
            var stale = false
            if let url = try? URL(resolvingBookmarkData: bData, options: [], relativeTo: nil, bookmarkDataIsStale: &stale) {
                let std = url.standardizedFileURL
                if activeSecurityScopedURLs[std.path] == nil {
                    _ = std.startAccessingSecurityScopedResource()
                    activeSecurityScopedURLs[std.path] = std
                }
                let updatedBookmark: String
                if stale, let fresh = try? std.bookmarkData(options: [], includingResourceValuesForKeys: nil, relativeTo: nil) {
                    updatedBookmark = fresh.base64EncodedString()
                } else {
                    updatedBookmark = item.bookmarkBase64
                }
                valid.append(MountedFolderIOS(name: item.name, path: std.path, bookmarkBase64: updatedBookmark))
            }
        }
        DispatchQueue.main.async {
            self.mountedFolders = valid
        }
    }

    @discardableResult
    func addMountedFolder(url: URL) -> Bool {
        let accessed = url.startAccessingSecurityScopedResource()
        let std = url.standardizedFileURL
        guard let bookmark = try? std.bookmarkData(options: [], includingResourceValuesForKeys: nil, relativeTo: nil) else {
            if accessed { url.stopAccessingSecurityScopedResource() }
            return false
        }
        activeSecurityScopedURLs[std.path] = std
        let entry = MountedFolderIOS(
            name: std.lastPathComponent.isEmpty ? "Folder" : std.lastPathComponent,
            path: std.path,
            bookmarkBase64: bookmark.base64EncodedString()
        )
        var list = mountedFolders.filter { $0.path != entry.path }
        list.append(entry)
        mountedFolders = list
        if let encoded = try? JSONEncoder().encode(list) {
            UserDefaults.standard.set(encoded, forKey: Self.mountedFoldersKey)
        }
        computeStorageBreakdownAsync(allowed: photosAuthorized)
        return true
    }

    func removeMountedFolder(path: String) {
        if let url = activeSecurityScopedURLs.removeValue(forKey: path) {
            url.stopAccessingSecurityScopedResource()
        }
        mountedFolders.removeAll { $0.path == path }
        if let encoded = try? JSONEncoder().encode(mountedFolders) {
            UserDefaults.standard.set(encoded, forKey: Self.mountedFoldersKey)
        }
        computeStorageBreakdownAsync(allowed: photosAuthorized)
    }

    private func computeStorageBreakdownAsync(allowed: Bool) {
        DispatchQueue.main.async {
            self.storageBreakdown.isScanning = true
        }
        let mountedPaths = mountedFolders.map(\.path)
        DispatchQueue.global(qos: .utility).async {
            var vBytes: Int64 = 0
            var pBytes: Int64 = 0
            if allowed {
                let allAssets = PHAsset.fetchAssets(with: nil)
                allAssets.enumerateObjects { asset, _, _ in
                    let sz = self.cachedAssetMeta(for: asset).sizeBytes
                    if asset.mediaType == .video {
                        vBytes += sz
                    } else if asset.mediaType == .image {
                        pBytes += sz
                    }
                }
            }
            var fBytes = self.folderStats(at: Self.documentsURL()).sizeBytes
            for mp in mountedPaths {
                fBytes += self.folderStats(at: URL(fileURLWithPath: mp)).sizeBytes
            }
            DispatchQueue.main.async {
                self.storageBreakdown = StorageBreakdownIOS(
                    videosBytes: vBytes,
                    photosBytes: pBytes,
                    filesBytes: fBytes,
                    isScanning: false
                )
            }
        }
    }

    func requestPhotosPermission() {
        PHPhotoLibrary.requestAuthorization(for: .readWrite) { _ in
            self.refreshPhotosStats()
        }
    }

    func start() {
        guard tcpListener == nil else {
            refreshPhotosStats()
            return
        }
        requestPhotosPermission()
        ips = Self.localIPv4Addresses()

        do {
            let listener = try NWListener(using: .tcp, on: NWEndpoint.Port(rawValue: Self.httpPort)!)
            listener.newConnectionHandler = { [weak self] conn in
                self?.handleTCP(conn)
            }
            listener.stateUpdateHandler = { [weak self] state in
                DispatchQueue.main.async {
                    self?.isRunning = (state == .ready)
                }
            }
            listener.start(queue: queue)
            tcpListener = listener
        } catch {
            print("DeckVault HTTP listener failed: \(error)")
        }

        do {
            let udp = try NWListener(using: .udp, on: NWEndpoint.Port(rawValue: Self.udpPort)!)
            udp.newConnectionHandler = { [weak self] conn in
                conn.start(queue: self?.queue ?? .global())
                conn.receiveMessage { data, _, _, _ in
                    guard let data = data,
                          let msg = String(data: data, encoding: .utf8),
                          msg.hasPrefix("DECKVAULT_DISCOVER_V1") else { return }
                    let reply: [String: Any] = [
                        "service": "DeckVault",
                        "version": "1.5.10",
                        "hostId": self?.hostId ?? "",
                        "deviceName": self?.deviceName ?? Self.currentDeviceName(),
                        "os": "iOS",
                        "port": Int(Self.httpPort),
                        "ips": Self.localIPv4Addresses(),
                        "freeBytes": Self.freeDiskBytes()
                    ]
                    if let payload = try? JSONSerialization.data(withJSONObject: reply) {
                        conn.send(content: payload, completion: .contentProcessed { _ in conn.cancel() })
                    }
                }
            }
            udp.start(queue: queue)
            udpListener = udp
        } catch {
            print("DeckVault UDP listener failed: \(error)")
        }
    }

    func stop() {
        tcpListener?.cancel()
        tcpListener = nil
        udpListener?.cancel()
        udpListener = nil
        DispatchQueue.main.async { self.isRunning = false }
    }

    private func handleTCP(_ conn: NWConnection) {
        conn.start(queue: queue)
        receiveHTTPRequest(on: conn, buffer: Data())
    }

    private func receiveHTTPRequest(on conn: NWConnection, buffer: Data) {
        conn.receive(minimumIncompleteLength: 1, maximumLength: 65536) { [weak self] chunk, _, isEOF, error in
            guard let self = self else { conn.cancel(); return }
            var acc = buffer
            if let chunk = chunk { acc.append(chunk) }

            if let headerRange = acc.range(of: Data("\r\n\r\n".utf8)) {
                let headerData = acc[..<headerRange.lowerBound]
                let bodyAlreadyRead = acc[headerRange.upperBound...]
                guard let headerStr = String(data: headerData, encoding: .utf8) else {
                    conn.cancel()
                    return
                }
                let lines = headerStr.components(separatedBy: "\r\n")
                let requestParts = lines.first?.components(separatedBy: " ") ?? []
                let method = requestParts.count > 0 ? requestParts[0].uppercased() : "GET"
                let target = requestParts.count > 1 ? requestParts[1] : "/"

                var headers: [String: String] = [:]
                for line in lines.dropFirst() {
                    if let idx = line.firstIndex(of: ":") {
                        let k = line[..<idx].trimmingCharacters(in: .whitespaces).lowercased()
                        let v = line[line.index(after: idx)...].trimmingCharacters(in: .whitespaces)
                        headers[k] = v
                    }
                }
                let contentLength = Int64(headers["content-length"] ?? "0") ?? 0
                let routePath = URLComponents(string: "http://localhost" + target)?.path ?? "/"
                if method == "POST" && routePath == "/api/file/upload" && contentLength > 0 {
                    let tempURL = FileManager.default.temporaryDirectory.appendingPathComponent("dv_http_up_\(UUID().uuidString).bin")
                    FileManager.default.createFile(atPath: tempURL.path, contents: nil)
                    if let fh = try? FileHandle(forWritingTo: tempURL) {
                        let initialData = Data(bodyAlreadyRead)
                        if !initialData.isEmpty {
                            try? fh.write(contentsOf: initialData)
                        }
                        let remaining = max(Int64(0), contentLength - Int64(initialData.count))
                        if remaining > 0 && !isEOF && error == nil {
                            self.receiveUploadToFile(
                                on: conn,
                                target: target,
                                headers: headers,
                                fileHandle: fh,
                                tempURL: tempURL,
                                remaining: remaining
                            )
                        } else {
                            try? fh.close()
                            self.dispatch(conn: conn, method: method, target: target, headers: headers, body: Data(), uploadedFileURL: tempURL)
                        }
                        return
                    }
                }
                if bodyAlreadyRead.count < Int(contentLength) && !isEOF && error == nil {
                    self.receiveBody(
                        on: conn,
                        method: method,
                        target: target,
                        headers: headers,
                        body: Data(bodyAlreadyRead),
                        remaining: Int(contentLength) - bodyAlreadyRead.count
                    )
                } else {
                    self.dispatch(conn: conn, method: method, target: target, headers: headers, body: Data(bodyAlreadyRead), uploadedFileURL: nil)
                }
            } else if !isEOF && error == nil && acc.count < 65536 {
                self.receiveHTTPRequest(on: conn, buffer: acc)
            } else {
                conn.cancel()
            }
        }
    }

    private func receiveBody(on conn: NWConnection, method: String, target: String, headers: [String: String], body: Data, remaining: Int) {
        conn.receive(minimumIncompleteLength: 1, maximumLength: min(remaining, 131072)) { [weak self] chunk, _, isEOF, error in
            guard let self = self else { conn.cancel(); return }
            var next = body
            var rem = remaining
            if let chunk = chunk {
                next.append(chunk)
                rem = max(0, remaining - chunk.count)
            }
            if rem > 0 && !isEOF && error == nil {
                self.receiveBody(on: conn, method: method, target: target, headers: headers, body: next, remaining: rem)
            } else {
                self.dispatch(conn: conn, method: method, target: target, headers: headers, body: next, uploadedFileURL: nil)
            }
        }
    }

    private func receiveUploadToFile(
        on conn: NWConnection,
        target: String,
        headers: [String: String],
        fileHandle: FileHandle,
        tempURL: URL,
        remaining: Int64
    ) {
        let maxRead = Int(min(remaining, 262_144))
        conn.receive(minimumIncompleteLength: 1, maximumLength: maxRead) { [weak self] chunk, _, isEOF, error in
            guard let self = self else {
                try? fileHandle.close()
                try? FileManager.default.removeItem(at: tempURL)
                conn.cancel()
                return
            }
            var rem = remaining
            if let chunk = chunk, !chunk.isEmpty {
                do {
                    try fileHandle.write(contentsOf: chunk)
                } catch {
                    try? fileHandle.close()
                    try? FileManager.default.removeItem(at: tempURL)
                    self.sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
                    return
                }
                rem = max(Int64(0), remaining - Int64(chunk.count))
            }
            if rem > 0 && !isEOF && error == nil {
                self.receiveUploadToFile(
                    on: conn,
                    target: target,
                    headers: headers,
                    fileHandle: fileHandle,
                    tempURL: tempURL,
                    remaining: rem
                )
            } else {
                try? fileHandle.close()
                self.dispatch(conn: conn, method: "POST", target: target, headers: headers, body: Data(), uploadedFileURL: tempURL)
            }
        }
    }

    private func dispatch(conn: NWConnection, method: String, target: String, headers: [String: String], body: Data, uploadedFileURL: URL? = nil) {
        let components = URLComponents(string: "http://localhost" + target)
        let route = components?.path ?? "/"
        let headOnly = (method == "HEAD")
        var qs: [String: String] = [:]
        for item in (components?.queryItems ?? []) {
            qs[item.name] = item.value ?? ""
        }

        if route == "/api/ping" {
            let appVer = (Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String) ?? "1.7.2"
            let st = PHPhotoLibrary.authorizationStatus(for: .readWrite)
            let allowed = (st == .authorized || st == .limited)
            sendJSON(conn: conn, status: 200, obj: [
                "service": "DeckVault",
                "version": appVer,
                "hostId": hostId,
                "deviceName": deviceName,
                "os": "iOS",
                "ffmpeg": false,
                "photosAuthorized": allowed,
                "photosStatus": Self.photosStatusString(st),
                "spaceSavedBytes": 0,
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0]
            ], headOnly: headOnly)
            return
        }

        if route == "/api/pair" && method == "POST" {
            let req = (try? JSONSerialization.jsonObject(with: body) as? [String: Any]) ?? [:]
            guard (req["pin"] as? String) == pin else {
                sendJSON(conn: conn, status: 401, obj: ["error": "Invalid PIN"])
                return
            }
            let token = UUID().uuidString.replacingOccurrences(of: "-", with: "").lowercased()
            tokens.insert(token)
            UserDefaults.standard.set(Array(tokens), forKey: "dv_tokens")
            sendJSON(conn: conn, status: 200, obj: [
                "token": token,
                "hostId": hostId,
                "deviceName": deviceName,
                "os": "iOS",
                "ffmpeg": false,
                "spaceSavedBytes": 0
            ])
            return
        }

        let authToken = headers["x-deckvault-token"] ?? qs["token"] ?? ""
        guard tokens.contains(authToken) else {
            sendJSON(conn: conn, status: 401, obj: ["error": "Unauthorized"], headOnly: headOnly)
            return
        }

        if route == "/api/roots" {
            let st = PHPhotoLibrary.authorizationStatus(for: .readWrite)
            if st == .notDetermined {
                DispatchQueue.main.async { self.requestPhotosPermission() }
            }
            let allowed = (st == .authorized || st == .limited)
            let vCount = allowed ? PHAsset.fetchAssets(with: .video, options: nil).count : 0
            let pCount = allowed ? PHAsset.fetchAssets(with: .image, options: nil).count : 0
            let docs = Self.documentsURL().path
            let free = Self.freeDiskBytes()
            let total = Self.totalDiskBytes()
            var quick: [[String: String]] = [
                ["name": "All Photos & Videos", "path": "/Photos Library"],
                ["name": "All Videos", "path": "/Photos Library/Videos"],
                ["name": "Large Videos (50MB+)", "path": "/Photos Library/Smart/Large Videos"],
                ["name": "Screen Recordings", "path": "/Photos Library/Smart/Screen Recordings"],
                ["name": "Screenshots", "path": "/Photos Library/Smart/Screenshots"],
                ["name": "Live Photos", "path": "/Photos Library/Smart/Live Photos"],
                ["name": "Photo Albums", "path": "/Photos Library/Albums"],
                ["name": "Files Documents", "path": docs]
            ]
            for mf in mountedFolders {
                quick.append(["name": mf.name, "path": mf.path])
            }
            sendJSON(conn: conn, status: 200, obj: [
                "deviceName": deviceName,
                "hostId": hostId,
                "os": "iOS",
                "ffmpeg": false,
                "photosAuthorized": allowed,
                "photosStatus": Self.photosStatusString(st),
                "totalVideosCount": vCount,
                "totalPhotosCount": pCount,
                "spaceSavedBytes": 0,
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
                "drives": [[
                    "name": "\(deviceName) Storage",
                    "path": "/Photos Library",
                    "totalBytes": total,
                    "usedBytes": max(0, total - free),
                    "freeBytes": free,
                    "indexedSizeBytes": -1,
                    "fileCount": allowed ? (vCount + pCount) : -1,
                    "mediaCount": allowed ? (vCount + pCount) : -1
                ]],
                "quickFolders": quick
            ], headOnly: headOnly)
            return
        }

        if route == "/api/tree" {
            let reqPath = qs["path"] ?? Self.documentsURL().path
            let sortBy = qs["sort"] ?? "size"
            if reqPath == "/Photos Library" {
                var children: [[String: Any]] = [[
                    "name": "All Videos",
                    "path": "/Photos Library/Videos",
                    "sizeBytes": Int64(-1),
                    "modifiedMs": Int64(0),
                    "percentOfParent": 0.0,
                    "fileCount": totalVideosCount,
                    "mediaCount": totalVideosCount,
                    "hasSubfolders": false
                ]]
                children.append(contentsOf: fetchAlbumFolders(sortBy: sortBy))
                sendJSON(conn: conn, status: 200, obj: ["path": "/Photos Library", "sizeBytes": 0, "children": children], headOnly: headOnly)
            } else if reqPath == "/Photos Library/Albums" {
                let children = fetchAlbumFolders(sortBy: sortBy)
                sendJSON(conn: conn, status: 200, obj: ["path": "/Photos Library/Albums", "sizeBytes": 0, "children": children], headOnly: headOnly)
            } else if reqPath == "/Photos Library/Videos" || reqPath.hasPrefix("/Photos Library/Album/") {
                sendJSON(conn: conn, status: 200, obj: ["path": reqPath, "sizeBytes": 0, "children": []], headOnly: headOnly)
            } else {
                handleTreeDocuments(conn: conn, path: reqPath, sortBy: sortBy, headOnly: headOnly)
            }
            return
        }

        if route == "/api/gallery" {
            let sortBy = qs["sort"] ?? "date"
            let order = qs["order"] ?? "desc"
            let filter = qs["filter"] ?? "all"
            let query = (qs["q"] ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
            let limit = min(5000, max(50, Int(qs["limit"] ?? "1500") ?? 1500))
            let resp = localGallery(sortBy: sortBy, order: order, filter: filter, query: query, limit: limit)
            if let encoded = try? JSONEncoder().encode(resp),
               let obj = try? JSONSerialization.jsonObject(with: encoded) as? [String: Any] {
                sendJSON(conn: conn, status: 200, obj: obj, headOnly: headOnly)
            } else {
                sendJSON(conn: conn, status: 500, obj: ["error": "Failed to encode gallery"], headOnly: headOnly)
            }
            return
        }

        if route == "/api/list" {
            let reqPath = qs["path"] ?? "/Photos Library/Videos"
            let sortBy = qs["sort"] ?? "size"
            let order = qs["order"] ?? "desc"
            let filter = qs["filter"] ?? "all"
            let query = (qs["q"] ?? "").trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
            if reqPath == "/Photos Library" || reqPath == "/Photos Library/Videos" || reqPath == "/Photos Library/Albums" || reqPath.hasPrefix("/Photos Library/Album/") || reqPath.hasPrefix("/Photos Library/Smart/") {
                listPhotosPath(conn: conn, reqPath: reqPath, sortBy: sortBy, order: order, filter: filter, query: query, headOnly: headOnly)
            } else {
                listDocumentsFolder(conn: conn, path: reqPath, sortBy: sortBy, order: order, filter: filter, query: query, headOnly: headOnly)
            }
            return
        }

        if route == "/api/image" || route == "/api/video/thumbnail" {
            let assetId = qs["path"] ?? ""
            if assetId.hasPrefix("ph://") {
                servePhotoAssetThumbnail(conn: conn, localIdentifier: String(assetId.dropFirst(5)), width: Int(qs["w"] ?? "480") ?? 480, headOnly: headOnly)
            } else if let safeURL = resolveSafeDocumentURL(assetId) {
                serveLocalFile(conn: conn, url: safeURL, rangeHeader: headers["range"], headOnly: headOnly)
            } else {
                sendJSON(conn: conn, status: 403, obj: ["error": "Invalid path"], headOnly: headOnly)
            }
            return
        }

        if route == "/api/stream" || route.hasPrefix("/api/stream/") {
            let reqPath = qs["path"] ?? ""
            if reqPath.hasPrefix("ph://") {
                servePhotoAssetOriginal(conn: conn, localIdentifier: String(reqPath.dropFirst(5)), rangeHeader: headers["range"], headOnly: headOnly)
            } else if let safeURL = resolveSafeDocumentURL(reqPath) {
                serveLocalFile(conn: conn, url: safeURL, rangeHeader: headers["range"], headOnly: headOnly)
            } else {
                sendJSON(conn: conn, status: 403, obj: ["error": "Invalid path"], headOnly: headOnly)
            }
            return
        }

        if route == "/api/file/upload" {
            let rawName = MediaSaverIOS.sanitizeFilename(qs["name"] ?? "upload.bin")
            let dirParam = qs["dir"] ?? Self.documentsURL().path
            if dirParam.hasPrefix("/Photos Library") {
                if let upURL = uploadedFileURL {
                    let attrs = try? FileManager.default.attributesOfItem(atPath: upURL.path)
                    let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
                    saveUploadFileToPhotos(conn: conn, fileURL: upURL, filename: rawName, sizeBytes: sz)
                } else {
                    saveUploadToPhotos(conn: conn, data: body, filename: rawName)
                }
            } else {
                let targetDir = resolveSafeDocumentURL(dirParam) ?? Self.documentsURL()
                try? FileManager.default.createDirectory(at: targetDir, withIntermediateDirectories: true)
                let targetURL = uniqueDestinationURL(in: targetDir, filename: rawName, conflict: qs["conflict"] ?? "rename")
                do {
                    if let upURL = uploadedFileURL {
                        if FileManager.default.fileExists(atPath: targetURL.path) {
                            try? FileManager.default.removeItem(at: targetURL)
                        }
                        try FileManager.default.moveItem(at: upURL, to: targetURL)
                        let attrs = try? FileManager.default.attributesOfItem(atPath: targetURL.path)
                        let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
                        sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": targetURL.path, "name": targetURL.lastPathComponent, "sizeBytes": sz])
                    } else {
                        try body.write(to: targetURL)
                        sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": targetURL.path, "name": targetURL.lastPathComponent, "sizeBytes": body.count])
                    }
                } catch {
                    if let upURL = uploadedFileURL { try? FileManager.default.removeItem(at: upURL) }
                    sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
                }
            }
            return
        }

        if route == "/api/file/rename" {
            let req = (try? JSONSerialization.jsonObject(with: body) as? [String: Any]) ?? [:]
            let rawPath = (req["path"] as? String) ?? ""
            let newName = ((req["newName"] as? String) ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
            guard !newName.isEmpty, !newName.contains("/"), let srcURL = resolveSafeDocumentURL(rawPath) else {
                sendJSON(conn: conn, status: 400, obj: ["error": "Invalid path or new name"])
                return
            }
            let dstURL = srcURL.deletingLastPathComponent().appendingPathComponent(newName)
            do {
                try FileManager.default.moveItem(at: srcURL, to: dstURL)
                sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": dstURL.path, "name": newName])
            } catch {
                sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
            }
            return
        }

        if route == "/api/file/transfer" {
            let req = (try? JSONSerialization.jsonObject(with: body) as? [String: Any]) ?? [:]
            let paths = (req["paths"] as? [String]) ?? []
            let destDir = (req["destinationDir"] as? String) ?? ""
            let move = ((req["mode"] as? String) ?? "move") == "move"
            Task {
                do {
                    let count = try await self.localTransfer(paths: paths, destinationDir: destDir, move: move)
                    self.sendJSON(conn: conn, status: 200, obj: ["ok": true, "transferredCount": count, "transferredBytes": 0, "results": [], "errors": []])
                } catch {
                    self.sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
                }
            }
            return
        }

        if route == "/api/folder/create" {
            let req = (try? JSONSerialization.jsonObject(with: body) as? [String: Any]) ?? [:]
            let parentDir = (req["parentDir"] as? String) ?? Self.documentsURL().path
            let name = ((req["name"] as? String) ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
            guard !name.isEmpty, !name.contains("/"), let parentURL = resolveSafeDocumentURL(parentDir) else {
                sendJSON(conn: conn, status: 400, obj: ["error": "Invalid folder name or parent"])
                return
            }
            let target = parentURL.appendingPathComponent(name)
            do {
                try FileManager.default.createDirectory(at: target, withIntermediateDirectories: true)
                sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": target.path, "name": name])
            } catch {
                sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
            }
            return
        }

        if route == "/api/file/delete" {
            let req = (try? JSONSerialization.jsonObject(with: body) as? [String: Any]) ?? [:]
            let paths = (req["paths"] as? [String]) ?? []
            var deleted = 0
            for p in paths {
                if let url = resolveSafeDocumentURL(p), url.standardizedFileURL != Self.documentsURL().standardizedFileURL {
                    if (try? FileManager.default.removeItem(at: url)) != nil {
                        deleted += 1
                    }
                }
            }
            sendJSON(conn: conn, status: 200, obj: ["ok": true, "deletedCount": deleted])
            return
        }

        sendJSON(conn: conn, status: 404, obj: ["error": "Unsupported route"], headOnly: headOnly)
    }

    private func resolveSafeDocumentURL(_ rawPath: String) -> URL? {
        guard !rawPath.isEmpty else { return nil }
        let candidate = URL(fileURLWithPath: rawPath).standardizedFileURL
        let root = Self.documentsURL().standardizedFileURL
        if candidate.path == root.path || candidate.path.hasPrefix(root.path + "/") {
            return candidate
        }
        for mf in mountedFolders {
            let mRoot = URL(fileURLWithPath: mf.path).standardizedFileURL
            if candidate.path == mRoot.path || candidate.path.hasPrefix(mRoot.path + "/") {
                return candidate
            }
        }
        return nil
    }

    private func uniqueDestinationURL(in dir: URL, filename: String, conflict: String) -> URL {
        let base = dir.appendingPathComponent(filename)
        if conflict == "overwrite" || !FileManager.default.fileExists(atPath: base.path) {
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

    private func saveUploadToPhotos(conn: NWConnection, data: Data, filename: String) {
        let temp = FileManager.default.temporaryDirectory.appendingPathComponent("dv_up_\(UUID().uuidString)_\(filename)")
        do {
            try data.write(to: temp)
        } catch {
            sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
            return
        }
        saveUploadFileToPhotos(conn: conn, fileURL: temp, filename: filename, sizeBytes: Int64(data.count))
    }

    private func saveUploadFileToPhotos(conn: NWConnection, fileURL: URL, filename: String, sizeBytes: Int64) {
        let ext = "." + (filename as NSString).pathExtension.lowercased()
        let isVideo = Self.videoExts.contains(ext)
        Task {
            defer { try? FileManager.default.removeItem(at: fileURL) }
            do {
                if isVideo {
                    let outcome = try await MediaSaverIOS.saveVideoToPhotos(
                        localURL: fileURL,
                        filename: filename,
                        sourceHost: nil,
                        remotePath: nil
                    )
                    self.refreshPhotosStats()
                    switch outcome {
                    case .savedToPhotos:
                        self.sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": "/Photos Library", "name": filename, "sizeBytes": sizeBytes])
                    case .savedToFiles(let savedURL, _):
                        self.sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": savedURL.path, "name": savedURL.lastPathComponent, "sizeBytes": sizeBytes])
                    }
                } else {
                    try await MediaSaverIOS.saveImageToPhotos(localURL: fileURL)
                    self.refreshPhotosStats()
                    self.sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": "/Photos Library", "name": filename, "sizeBytes": sizeBytes])
                }
            } catch {
                self.sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
            }
        }
    }

    private func folderStats(at url: URL) -> (sizeBytes: Int64, fileCount: Int, mediaCount: Int, hasSubfolders: Bool, latestModMs: Int64) {
        var totalSize: Int64 = 0
        var filesCount = 0
        var mediaCount = 0
        var hasSub = false
        let ownVals = try? url.resourceValues(forKeys: [.contentModificationDateKey])
        var latestModMs = Int64((ownVals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000)

        let fm = FileManager.default
        if let direct = try? fm.contentsOfDirectory(at: url, includingPropertiesForKeys: [.isDirectoryKey]) {
            hasSub = direct.contains { (try? $0.resourceValues(forKeys: [.isDirectoryKey]).isDirectory) == true }
        }
        if let enumerator = fm.enumerator(
            at: url,
            includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey],
            options: [.skipsHiddenFiles]
        ) {
            for case let item as URL in enumerator {
                let vals = try? item.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])
                let mod = Int64((vals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000)
                if mod > latestModMs { latestModMs = mod }
                if vals?.isDirectory != true {
                    totalSize += Int64(vals?.fileSize ?? 0)
                    filesCount += 1
                    let ext = "." + item.pathExtension.lowercased()
                    if Self.videoExts.contains(ext) || Self.imageExts.contains(ext) {
                        mediaCount += 1
                    }
                }
            }
        }
        return (totalSize, filesCount, mediaCount, hasSub, latestModMs)
    }

    private func handleTreeDocuments(conn: NWConnection, path: String, sortBy: String, headOnly: Bool) {
        let rootURL = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        let contents = (try? FileManager.default.contentsOfDirectory(at: rootURL, includingPropertiesForKeys: [.isDirectoryKey])) ?? []
        var rawChildren: [[String: Any]] = []
        var totalSize: Int64 = 0

        for item in contents where !item.lastPathComponent.hasPrefix(".") {
            let isDir = (try? item.resourceValues(forKeys: [.isDirectoryKey]).isDirectory) == true
            guard isDir else { continue }
            let st = folderStats(at: item)
            totalSize += st.sizeBytes
            rawChildren.append([
                "name": item.lastPathComponent,
                "path": item.path,
                "sizeBytes": st.sizeBytes,
                "modifiedMs": st.latestModMs,
                "fileCount": st.fileCount,
                "mediaCount": st.mediaCount,
                "hasSubfolders": st.hasSubfolders
            ])
        }

        let denom = max(Int64(1), totalSize)
        var children = rawChildren.map { ch -> [String: Any] in
            var copy = ch
            let sz = (ch["sizeBytes"] as? Int64) ?? 0
            copy["percentOfParent"] = min(100.0, Double(sz) * 100.0 / Double(denom))
            return copy
        }

        children.sort { a, b in
            let nameA = (a["name"] as? String) ?? ""
            let nameB = (b["name"] as? String) ?? ""
            if sortBy == "name" {
                return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
            }
            if sortBy == "date" {
                let mA = (a["modifiedMs"] as? Int64) ?? 0
                let mB = (b["modifiedMs"] as? Int64) ?? 0
                if mA != mB { return mA > mB }
                return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
            }
            let sA = (a["sizeBytes"] as? Int64) ?? 0
            let sB = (b["sizeBytes"] as? Int64) ?? 0
            if sA != sB { return sA > sB }
            return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
        }

        sendJSON(conn: conn, status: 200, obj: [
            "path": rootURL.path,
            "sizeBytes": totalSize,
            "children": children
        ], headOnly: headOnly)
    }

    private func matchesFilter(_ item: [String: Any], filter: String) -> Bool {
        let mtype = (item["mediaType"] as? String) ?? "other"
        let size = (item["sizeBytes"] as? Int64) ?? 0
        switch filter {
        case "video": return mtype == "video"
        case "image": return mtype == "image"
        case "audio": return mtype == "audio"
        case "media": return mtype == "video" || mtype == "image"
        case "large": return size >= 100 * 1024 * 1024
        default: return true
        }
    }

    private func sortFileList(_ items: [[String: Any]], sortBy: String, order: String) -> [[String: Any]] {
        let desc = order != "asc"
        return items.sorted { a, b in
            let nameA = (a["name"] as? String) ?? ""
            let nameB = (b["name"] as? String) ?? ""
            if sortBy == "name" {
                let cmp = nameA.localizedCaseInsensitiveCompare(nameB)
                return desc ? (cmp == .orderedDescending) : (cmp == .orderedAscending)
            }
            if sortBy == "date" {
                let mA = (a["modifiedMs"] as? Int64) ?? 0
                let mB = (b["modifiedMs"] as? Int64) ?? 0
                if mA != mB { return desc ? (mA > mB) : (mA < mB) }
                return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
            }
            if sortBy == "duration" {
                let dA = ((a["meta"] as? [String: Any])?["durationMs"] as? Int64) ?? 0
                let dB = ((b["meta"] as? [String: Any])?["durationMs"] as? Int64) ?? 0
                if dA != dB { return desc ? (dA > dB) : (dA < dB) }
                return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
            }
            if sortBy == "type" {
                let tA = (a["extension"] as? String) ?? ""
                let tB = (b["extension"] as? String) ?? ""
                let cmp = tA.localizedCaseInsensitiveCompare(tB)
                if cmp != .orderedSame {
                    return desc ? (cmp == .orderedDescending) : (cmp == .orderedAscending)
                }
                return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
            }
            let sA = (a["sizeBytes"] as? Int64) ?? 0
            let sB = (b["sizeBytes"] as? Int64) ?? 0
            if sA != sB { return desc ? (sA > sB) : (sA < sB) }
            return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
        }
    }

    private func preferredResource(for asset: PHAsset) -> PHAssetResource? {
        let resources = PHAssetResource.assetResources(for: asset)
        if asset.mediaType == .video {
            return resources.first(where: { $0.type == .fullSizeVideo })
                ?? resources.first(where: { $0.type == .video })
                ?? resources.first(where: { $0.type == .pairedVideo })
                ?? resources.first
        }
        if asset.mediaType == .image {
            return resources.first(where: { $0.type == .fullSizePhoto })
                ?? resources.first(where: { $0.type == .photo })
                ?? resources.first
        }
        return resources.first
    }

    private func cachedAssetMeta(for asset: PHAsset) -> (name: String, ext: String, sizeBytes: Int64) {
        let key = asset.localIdentifier
        metaLock.lock()
        let existing = assetMetaCache[key]
        metaLock.unlock()
        if let existing = existing {
            return existing
        }
        let isVideo = asset.mediaType == .video
        let resource = preferredResource(for: asset)
        let rawName = resource?.originalFilename ?? "IMG_\(asset.localIdentifier.prefix(8)).\(isVideo ? "mov" : "jpg")"
        let ext = (rawName as NSString).pathExtension.lowercased()
        let size = (resource?.value(forKey: "fileSize") as? Int64) ?? 0
        let val = (name: rawName, ext: ext, sizeBytes: size)
        metaLock.lock()
        assetMetaCache[key] = val
        metaLock.unlock()
        return val
    }

    private func encodeAlbumId(_ id: String) -> String {
        Data(id.utf8).base64EncodedString()
            .replacingOccurrences(of: "+", with: "-")
            .replacingOccurrences(of: "/", with: "_")
            .replacingOccurrences(of: "=", with: "")
    }

    private func decodeAlbumId(_ token: String) -> String? {
        var b64 = token
            .replacingOccurrences(of: "-", with: "+")
            .replacingOccurrences(of: "_", with: "/")
        let rem = b64.count % 4
        if rem > 0 {
            b64 += String(repeating: "=", count: 4 - rem)
        }
        guard let data = Data(base64Encoded: b64) else { return nil }
        return String(data: data, encoding: .utf8)
    }

    private func fetchAlbumFolders(sortBy: String) -> [[String: Any]] {
        var seenIds = Set<String>()
        var albums: [[String: Any]] = []
        let fetchOpts = PHFetchOptions()
        fetchOpts.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]

        func collect(_ collections: PHFetchResult<PHAssetCollection>, isSmart: Bool) {
            collections.enumerateObjects { col, _, _ in
                if seenIds.contains(col.localIdentifier) { return }
                if col.assetCollectionSubtype == .smartAlbumAllHidden || col.assetCollectionSubtype.rawValue == 1000000201 {
                    return
                }
                let assets = PHAsset.fetchAssets(in: col, options: fetchOpts)
                let count = assets.count
                guard count > 0 else { return }
                seenIds.insert(col.localIdentifier)
                let latestModMs = Int64(((assets.firstObject?.modificationDate ?? assets.firstObject?.creationDate)?.timeIntervalSince1970 ?? 0) * 1000)
                let title = col.localizedTitle ?? "Album"
                albums.append([
                    "name": title,
                    "path": "/Photos Library/Album/\(self.encodeAlbumId(col.localIdentifier))",
                    "sizeBytes": Int64(-1),
                    "modifiedMs": latestModMs,
                    "percentOfParent": 0.0,
                    "fileCount": count,
                    "mediaCount": count,
                    "hasSubfolders": false,
                    "_isSmart": isSmart
                ])
            }
        }

        collect(PHAssetCollection.fetchAssetCollections(with: .smartAlbum, subtype: .any, options: nil), isSmart: true)
        collect(PHAssetCollection.fetchAssetCollections(with: .album, subtype: .any, options: nil), isSmart: false)

        albums.sort { a, b in
            let nA = (a["name"] as? String) ?? ""
            let nB = (b["name"] as? String) ?? ""
            if sortBy == "name" {
                return nA.localizedCaseInsensitiveCompare(nB) == .orderedAscending
            }
            if sortBy == "date" {
                let mA = (a["modifiedMs"] as? Int64) ?? 0
                let mB = (b["modifiedMs"] as? Int64) ?? 0
                if mA != mB { return mA > mB }
                return nA.localizedCaseInsensitiveCompare(nB) == .orderedAscending
            }
            let cA = (a["fileCount"] as? Int) ?? 0
            let cB = (b["fileCount"] as? Int) ?? 0
            if cA != cB { return cA > cB }
            return nA.localizedCaseInsensitiveCompare(nB) == .orderedAscending
        }

        return albums.map { item in
            var copy = item
            copy.removeValue(forKey: "_isSmart")
            return copy
        }
    }

    private func fetchSmartCleanupEntries(name: String, sortBy: String, order: String, filter: String, query: String) -> [[String: Any]] {
        let fetchOpts = PHFetchOptions()
        fetchOpts.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]

        var items: [[String: Any]] = []
        switch name {
        case "Large Videos":
            let assets = PHAsset.fetchAssets(with: .video, options: fetchOpts)
            let all = buildAssetEntries(assets, filter: filter == "all" ? "video" : filter, query: query)
            items = all.filter { (($0["sizeBytes"] as? Int64) ?? 0) >= 50 * 1024 * 1024 }
        case "Screen Recordings":
            let cols = PHAssetCollection.fetchAssetCollections(with: .smartAlbum, subtype: .any, options: nil)
            cols.enumerateObjects { col, _, stop in
                if col.assetCollectionSubtype.rawValue == 1000000207
                    || (col.localizedTitle?.localizedCaseInsensitiveContains("Screen Recording") == true) {
                    let assets = PHAsset.fetchAssets(in: col, options: fetchOpts)
                    items = self.buildAssetEntries(assets, filter: filter, query: query)
                    stop.pointee = true
                }
            }
        case "Screenshots":
            let cols = PHAssetCollection.fetchAssetCollections(with: .smartAlbum, subtype: .smartAlbumScreenshots, options: nil)
            if let col = cols.firstObject {
                let assets = PHAsset.fetchAssets(in: col, options: fetchOpts)
                items = buildAssetEntries(assets, filter: filter, query: query)
            }
        case "Live Photos":
            let cols = PHAssetCollection.fetchAssetCollections(with: .smartAlbum, subtype: .smartAlbumLivePhotos, options: nil)
            if let col = cols.firstObject {
                let assets = PHAsset.fetchAssets(in: col, options: fetchOpts)
                items = buildAssetEntries(assets, filter: filter, query: query)
            }
        default:
            break
        }
        return sortFileList(items, sortBy: sortBy, order: order)
    }

    private func buildAssetEntries(_ assets: PHFetchResult<PHAsset>, filter: String, query: String) -> [[String: Any]] {
        var items: [[String: Any]] = []
        items.reserveCapacity(min(assets.count, 4096))
        assets.enumerateObjects { asset, _, _ in
            let isVideo = asset.mediaType == .video
            let isImage = asset.mediaType == .image
            if filter == "video" && !isVideo { return }
            if filter == "image" && !isImage { return }
            if filter == "audio" { return }

            let meta = self.cachedAssetMeta(for: asset)
            if !query.isEmpty && !meta.name.lowercased().contains(query) { return }

            let modMs = Int64(((asset.modificationDate ?? asset.creationDate)?.timeIntervalSince1970 ?? 0) * 1000)
            let entry: [String: Any] = [
                "name": meta.name,
                "path": "ph://\(asset.localIdentifier)",
                "mediaType": isVideo ? "video" : "image",
                "extension": meta.ext,
                "sizeBytes": meta.sizeBytes,
                "modifiedMs": modMs,
                "meta": isVideo ? [
                    "durationMs": Int64(asset.duration * 1000),
                    "width": asset.pixelWidth,
                    "height": asset.pixelHeight
                ] : NSNull()
            ]
            if self.matchesFilter(entry, filter: filter) {
                items.append(entry)
            }
        }
        return items
    }

    private func listPhotosPath(conn: NWConnection, reqPath: String, sortBy: String, order: String, filter: String, query: String, headOnly: Bool) {
        let st = PHPhotoLibrary.authorizationStatus(for: .readWrite)
        if st == .notDetermined {
            DispatchQueue.main.async { self.requestPhotosPermission() }
        }
        let allowed = (st == .authorized || st == .limited)
        let fetchOpts = PHFetchOptions()
        fetchOpts.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]

        if reqPath == "/Photos Library/Albums" {
            var folders = fetchAlbumFolders(sortBy: sortBy)
            if !query.isEmpty {
                folders = folders.filter { (($0["name"] as? String) ?? "").lowercased().contains(query) }
            }
            sendJSON(conn: conn, status: 200, obj: [
                "path": "/Photos Library/Albums",
                "name": "Photo Albums",
                "parentPath": "/Photos Library",
                "totalSizeBytes": -1,
                "fileCount": 0,
                "mediaCount": 0,
                "diskFreeBytes": Self.freeDiskBytes(),
                "diskTotalBytes": Self.totalDiskBytes(),
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
                "folders": folders,
                "files": []
            ], headOnly: headOnly)
            return
        }

        if reqPath == "/Photos Library/Videos" {
            let assets = PHAsset.fetchAssets(with: .video, options: fetchOpts)
            var items = buildAssetEntries(assets, filter: filter == "all" ? "video" : filter, query: query)
            items = sortFileList(items, sortBy: sortBy, order: order)
            sendJSON(conn: conn, status: 200, obj: [
                "path": "/Photos Library/Videos",
                "name": "All Videos",
                "parentPath": "/Photos Library",
                "totalSizeBytes": -1,
                "fileCount": items.count,
                "mediaCount": items.count,
                "diskFreeBytes": Self.freeDiskBytes(),
                "diskTotalBytes": Self.totalDiskBytes(),
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
                "folders": [],
                "files": items
            ], headOnly: headOnly)
            return
        }

        if reqPath.hasPrefix("/Photos Library/Smart/") {
            let smartName = String(reqPath.dropFirst("/Photos Library/Smart/".count))
            let items = fetchSmartCleanupEntries(name: smartName, sortBy: sortBy, order: order, filter: filter, query: query)
            sendJSON(conn: conn, status: 200, obj: [
                "path": reqPath,
                "name": smartName,
                "parentPath": "/Photos Library",
                "totalSizeBytes": -1,
                "fileCount": items.count,
                "mediaCount": items.count,
                "diskFreeBytes": Self.freeDiskBytes(),
                "diskTotalBytes": Self.totalDiskBytes(),
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
                "folders": [],
                "files": items
            ], headOnly: headOnly)
            return
        }

        if reqPath.hasPrefix("/Photos Library/Album/") {
            let token = String(reqPath.dropFirst("/Photos Library/Album/".count))
            guard let colId = decodeAlbumId(token),
                  let col = PHAssetCollection.fetchAssetCollections(withLocalIdentifiers: [colId], options: nil).firstObject else {
                sendJSON(conn: conn, status: 404, obj: ["error": "Album not found"], headOnly: headOnly)
                return
            }
            let assets = PHAsset.fetchAssets(in: col, options: fetchOpts)
            var items = buildAssetEntries(assets, filter: filter, query: query)
            items = sortFileList(items, sortBy: sortBy, order: order)
            sendJSON(conn: conn, status: 200, obj: [
                "path": reqPath,
                "name": col.localizedTitle ?? "Album",
                "parentPath": "/Photos Library/Albums",
                "totalSizeBytes": -1,
                "fileCount": items.count,
                "mediaCount": items.count,
                "diskFreeBytes": Self.freeDiskBytes(),
                "diskTotalBytes": Self.totalDiskBytes(),
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
                "folders": [],
                "files": items
            ], headOnly: headOnly)
            return
        }

        // "/Photos Library" — return ALL assets (no 300-item cap) plus quick album folders
        let assets: PHFetchResult<PHAsset>
        if filter == "video" {
            assets = PHAsset.fetchAssets(with: .video, options: fetchOpts)
        } else if filter == "image" {
            assets = PHAsset.fetchAssets(with: .image, options: fetchOpts)
        } else {
            assets = PHAsset.fetchAssets(with: fetchOpts)
        }
        var items = buildAssetEntries(assets, filter: filter, query: query)
        items = sortFileList(items, sortBy: sortBy, order: order)

        var folders: [[String: Any]] = []
        if query.isEmpty {
            folders.append([
                "name": "All Videos",
                "path": "/Photos Library/Videos",
                "sizeBytes": Int64(-1),
                "modifiedMs": Int64(0),
                "percentOfParent": 0.0,
                "fileCount": totalVideosCount,
                "mediaCount": totalVideosCount,
                "hasSubfolders": false
            ])
            folders.append([
                "name": "Photo Albums",
                "path": "/Photos Library/Albums",
                "sizeBytes": Int64(-1),
                "modifiedMs": Int64(0),
                "percentOfParent": 0.0,
                "fileCount": -1,
                "mediaCount": -1,
                "hasSubfolders": true
            ])
        }

        sendJSON(conn: conn, status: 200, obj: [
            "path": "/Photos Library",
            "name": "Photos Library",
            "parentPath": "",
            "photosAuthorized": allowed,
            "photosStatus": Self.photosStatusString(st),
            "totalSizeBytes": -1,
            "fileCount": items.count,
            "mediaCount": items.count,
            "diskFreeBytes": Self.freeDiskBytes(),
            "diskTotalBytes": Self.totalDiskBytes(),
            "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
            "folders": folders,
            "files": items
        ], headOnly: headOnly)
    }

    private func listDocumentsFolder(conn: NWConnection, path: String, sortBy: String, order: String, filter: String, query: String, headOnly: Bool) {
        let url = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        let contents = (try? FileManager.default.contentsOfDirectory(at: url, includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])) ?? []
        var folders: [[String: Any]] = []
        var files: [[String: Any]] = []
        var totalSize: Int64 = 0

        for item in contents {
            let name = item.lastPathComponent
            if name.hasPrefix(".") { continue }
            if !query.isEmpty && !name.lowercased().contains(query) { continue }
            let vals = try? item.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])
            if vals?.isDirectory == true {
                let st = folderStats(at: item)
                totalSize += st.sizeBytes
                folders.append([
                    "name": name,
                    "path": item.path,
                    "sizeBytes": st.sizeBytes,
                    "modifiedMs": st.latestModMs,
                    "percentOfParent": 0.0,
                    "fileCount": st.fileCount,
                    "mediaCount": st.mediaCount,
                    "hasSubfolders": st.hasSubfolders
                ])
            } else {
                let ext = "." + item.pathExtension.lowercased()
                let mtype = Self.videoExts.contains(ext) ? "video" :
                    (Self.imageExts.contains(ext) ? "image" :
                    (Self.audioExts.contains(ext) ? "audio" : "other"))
                let sz = Int64(vals?.fileSize ?? 0)
                totalSize += sz
                let entry: [String: Any] = [
                    "name": name,
                    "path": item.path,
                    "mediaType": mtype,
                    "extension": item.pathExtension.lowercased(),
                    "sizeBytes": sz,
                    "modifiedMs": Int64((vals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000)
                ]
                if matchesFilter(entry, filter: filter) {
                    files.append(entry)
                }
            }
        }

        let desc = order != "asc"
        folders.sort { a, b in
            let nameA = (a["name"] as? String) ?? ""
            let nameB = (b["name"] as? String) ?? ""
            if sortBy == "date" {
                let mA = (a["modifiedMs"] as? Int64) ?? 0
                let mB = (b["modifiedMs"] as? Int64) ?? 0
                if mA != mB { return desc ? (mA > mB) : (mA < mB) }
            } else if sortBy == "size" {
                let sA = (a["sizeBytes"] as? Int64) ?? 0
                let sB = (b["sizeBytes"] as? Int64) ?? 0
                if sA != sB { return desc ? (sA > sB) : (sA < sB) }
            }
            return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
        }
        files = sortFileList(files, sortBy: sortBy, order: order)

        let docsRoot = Self.documentsURL().standardizedFileURL.path
        let parentPath = url.standardizedFileURL.path == docsRoot ? "" : url.deletingLastPathComponent().path

        sendJSON(conn: conn, status: 200, obj: [
            "path": url.path,
            "name": url.lastPathComponent,
            "parentPath": parentPath,
            "totalSizeBytes": totalSize,
            "fileCount": files.count,
            "mediaCount": files.count,
            "diskFreeBytes": Self.freeDiskBytes(),
            "diskTotalBytes": Self.totalDiskBytes(),
            "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
            "folders": folders,
            "files": files
        ], headOnly: headOnly)
    }

    private func servePhotoAssetThumbnail(conn: NWConnection, localIdentifier: String, width: Int, headOnly: Bool) {
        let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localIdentifier], options: nil)
        guard let asset = fetch.firstObject else { sendJSON(conn: conn, status: 404, obj: ["error": "Not found"], headOnly: headOnly); return }
        let opts = PHImageRequestOptions()
        opts.isSynchronous = false
        opts.isNetworkAccessAllowed = true
        opts.deliveryMode = .highQualityFormat
        PHImageManager.default().requestImage(for: asset, targetSize: CGSize(width: width, height: width), contentMode: .aspectFit, options: opts) { image, _ in
            guard let jpg = image?.jpegData(compressionQuality: 0.85) else {
                self.sendJSON(conn: conn, status: 404, obj: ["error": "Thumbnail unavailable"], headOnly: headOnly)
                return
            }
            self.sendData(conn: conn, status: 200, contentType: "image/jpeg", data: jpg, headOnly: headOnly)
        }
    }

    private func photoExportCacheDir() -> URL {
        let caches = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask).first!
        let dir = caches.appendingPathComponent("dv_photo_cache", isDirectory: true)
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir
    }

    private func pruneExportCache(preserving keepURL: URL) {
        let dir = photoExportCacheDir()
        guard let urls = try? FileManager.default.contentsOfDirectory(
            at: dir,
            includingPropertiesForKeys: [.fileSizeKey, .contentModificationDateKey],
            options: [.skipsHiddenFiles]
        ) else { return }

        var entries: [(url: URL, size: Int64, mod: Date)] = []
        var total: Int64 = 0
        for u in urls {
            let vals = try? u.resourceValues(forKeys: [.fileSizeKey, .contentModificationDateKey])
            let sz = Int64(vals?.fileSize ?? 0)
            let mod = vals?.contentModificationDate ?? Date.distantPast
            total += sz
            entries.append((u, sz, mod))
        }
        guard total > Self.maxExportCacheBytes else { return }
        entries.sort { $0.mod < $1.mod }
        for e in entries {
            if total <= Self.maxExportCacheBytes { break }
            if e.url.standardizedFileURL == keepURL.standardizedFileURL { continue }
            if (try? FileManager.default.removeItem(at: e.url)) != nil {
                total -= e.size
            }
        }
    }

    private func servePhotoAssetOriginal(conn: NWConnection, localIdentifier: String, rangeHeader: String?, headOnly: Bool) {
        let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localIdentifier], options: nil)
        guard let asset = fetch.firstObject, let resource = preferredResource(for: asset) else {
            sendJSON(conn: conn, status: 404, obj: ["error": "Not found"], headOnly: headOnly)
            return
        }

        let safeKey = localIdentifier.replacingOccurrences(of: "/", with: "_")
        let ext = (resource.originalFilename as NSString).pathExtension
        let cacheName = ext.isEmpty ? safeKey : "\(safeKey).\(ext)"
        let cacheURL = photoExportCacheDir().appendingPathComponent(cacheName)

        exportQueue.async {
            if FileManager.default.fileExists(atPath: cacheURL.path),
               let attrs = try? FileManager.default.attributesOfItem(atPath: cacheURL.path),
               let sz = (attrs[.size] as? NSNumber)?.int64Value,
               sz > 0 {
                try? FileManager.default.setAttributes([.modificationDate: Date()], ofItemAtPath: cacheURL.path)
                self.serveLocalFile(conn: conn, url: cacheURL, rangeHeader: rangeHeader, headOnly: headOnly)
                return
            }

            let completion: (Result<URL, Error>) -> Void = { result in
                switch result {
                case .success(let exportedURL):
                    self.serveLocalFile(conn: conn, url: exportedURL, rangeHeader: rangeHeader, headOnly: headOnly)
                case .failure(let err):
                    self.sendJSON(conn: conn, status: 500, obj: ["error": err.localizedDescription], headOnly: headOnly)
                }
            }

            if self.inFlightExports[cacheName] != nil {
                self.inFlightExports[cacheName]?.append(completion)
                return
            }
            self.inFlightExports[cacheName] = [completion]

            let finishExport: (Result<URL, Error>) -> Void = { result in
                self.exportQueue.async {
                    let callbacks = self.inFlightExports.removeValue(forKey: cacheName) ?? []
                    if case .success(let url) = result {
                        self.pruneExportCache(preserving: url)
                    }
                    for cb in callbacks {
                        cb(result)
                    }
                }
            }

            let tmpURL = FileManager.default.temporaryDirectory.appendingPathComponent("dv_exp_\(UUID().uuidString)_\(resource.originalFilename)")
            let opts = PHAssetResourceRequestOptions()
            opts.isNetworkAccessAllowed = true
            PHAssetResourceManager.default().writeData(for: resource, toFile: tmpURL, options: opts) { err in
                if let err = err {
                    try? FileManager.default.removeItem(at: tmpURL)
                    if asset.mediaType == .video {
                        let vOpts = PHVideoRequestOptions()
                        vOpts.isNetworkAccessAllowed = true
                        vOpts.deliveryMode = .highQualityFormat
                        PHImageManager.default().requestAVAsset(forVideo: asset, options: vOpts) { avAsset, _, _ in
                            if let urlAsset = avAsset as? AVURLAsset {
                                do {
                                    try? FileManager.default.removeItem(at: cacheURL)
                                    try FileManager.default.copyItem(at: urlAsset.url, to: cacheURL)
                                    finishExport(.success(cacheURL))
                                } catch {
                                    finishExport(.failure(error))
                                }
                            } else {
                                finishExport(.failure(err))
                            }
                        }
                    } else {
                        finishExport(.failure(err))
                    }
                    return
                }
                do {
                    try? FileManager.default.removeItem(at: cacheURL)
                    try FileManager.default.moveItem(at: tmpURL, to: cacheURL)
                    finishExport(.success(cacheURL))
                } catch {
                    try? FileManager.default.removeItem(at: tmpURL)
                    finishExport(.failure(error))
                }
            }
        }
    }

    static func mimeType(forFilename name: String) -> String {
        let ext = (name as NSString).pathExtension.lowercased()
        switch ext {
        case "mp4": return "video/mp4"
        case "m4v": return "video/x-m4v"
        case "mov": return "video/quicktime"
        case "mkv": return "video/x-matroska"
        case "webm": return "video/webm"
        case "avi": return "video/x-msvideo"
        case "ts", "m2ts", "mts": return "video/mp2t"
        case "jpg", "jpeg": return "image/jpeg"
        case "png": return "image/png"
        case "heic": return "image/heic"
        case "heif": return "image/heif"
        case "webp": return "image/webp"
        case "gif": return "image/gif"
        case "mp3": return "audio/mpeg"
        case "m4a": return "audio/mp4"
        case "aac": return "audio/aac"
        case "wav": return "audio/wav"
        case "flac": return "audio/flac"
        case "ogg": return "audio/ogg"
        case "pdf": return "application/pdf"
        default: return "application/octet-stream"
        }
    }

    private func serveLocalFile(conn: NWConnection, url: URL, rangeHeader: String?, headOnly: Bool = false) {
        guard let attrs = try? FileManager.default.attributesOfItem(atPath: url.path),
              let total = (attrs[.size] as? NSNumber)?.int64Value,
              let fh = try? FileHandle(forReadingFrom: url) else {
            sendJSON(conn: conn, status: 404, obj: ["error": "File not found"], headOnly: headOnly)
            return
        }

        let contentType = Self.mimeType(forFilename: url.lastPathComponent)
        var start: Int64 = 0
        var end: Int64 = max(0, total - 1)
        var isPartial = false
        let maxOpenChunk: Int64 = 4 * 1024 * 1024

        if let rangeHeader = rangeHeader, rangeHeader.hasPrefix("bytes="), total > 0 {
            let spec = rangeHeader.dropFirst(6).split(separator: ",", maxSplits: 1).first.map(String.init) ?? ""
            let parts = spec.split(separator: "-", omittingEmptySubsequences: false).map(String.init)
            if parts.count == 2 {
                if !parts[0].isEmpty, let s = Int64(parts[0]) {
                    start = max(0, min(s, total - 1))
                    if !parts[1].isEmpty, let e = Int64(parts[1]) {
                        end = max(start, min(e, total - 1))
                    } else if (contentType.hasPrefix("video/") || contentType.hasPrefix("audio/")) && total > 8 * 1024 * 1024 {
                        end = min(total - 1, start + maxOpenChunk - 1)
                    } else {
                        end = total - 1
                    }
                    isPartial = true
                } else if !parts[1].isEmpty, let suffix = Int64(parts[1]) {
                    start = max(0, total - suffix)
                    end = total - 1
                    isPartial = true
                }
            }
        }

        let length: Int64 = total > 0 ? max(0, end - start + 1) : 0
        let header: String
        if isPartial {
            header = "HTTP/1.1 206 Partial Content\r\nContent-Type: \(contentType)\r\nAccept-Ranges: bytes\r\nContent-Range: bytes \(start)-\(end)/\(total)\r\nContent-Length: \(length)\r\nConnection: close\r\n\r\n"
        } else {
            header = "HTTP/1.1 200 OK\r\nContent-Type: \(contentType)\r\nAccept-Ranges: bytes\r\nContent-Length: \(length)\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
        }

        if headOnly || length == 0 {
            try? fh.close()
            conn.send(content: Data(header.utf8), completion: .contentProcessed { _ in conn.cancel() })
            return
        }

        try? fh.seek(toOffset: UInt64(start))
        conn.send(content: Data(header.utf8), completion: .contentProcessed { err in
            if err != nil {
                try? fh.close()
                conn.cancel()
                return
            }
            self.streamFileChunk(conn: conn, fh: fh, remaining: length)
        })
    }

    private func streamFileChunk(conn: NWConnection, fh: FileHandle, remaining: Int64) {
        if remaining <= 0 {
            try? fh.close()
            conn.cancel()
            return
        }
        let chunkLimit = Int(min(Int64(256 * 1024), remaining))
        let data = (try? fh.read(upToCount: chunkLimit)) ?? Data()
        if data.isEmpty {
            try? fh.close()
            conn.cancel()
            return
        }
        let nextRemaining = remaining - Int64(data.count)
        conn.send(content: data, completion: .contentProcessed { err in
            if err != nil || nextRemaining <= 0 {
                try? fh.close()
                conn.cancel()
            } else {
                self.streamFileChunk(conn: conn, fh: fh, remaining: nextRemaining)
            }
        })
    }

    private func sendJSON(conn: NWConnection, status: Int, obj: Any, headOnly: Bool = false) {
        let data = (try? JSONSerialization.data(withJSONObject: obj)) ?? Data("{}".utf8)
        sendData(conn: conn, status: status, contentType: "application/json; charset=utf-8", data: data, headOnly: headOnly)
    }

    private func sendData(conn: NWConnection, status: Int, contentType: String, data: Data, headOnly: Bool = false) {
        let reason = status == 200 ? "OK" : (status == 401 ? "Unauthorized" : "Error")
        let header = "HTTP/1.1 \(status) \(reason)\r\nContent-Type: \(contentType)\r\nContent-Length: \(data.count)\r\nAccept-Ranges: bytes\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
        var full = Data(header.utf8)
        if !headOnly {
            full.append(data)
        }
        conn.send(content: full, completion: .contentProcessed { _ in conn.cancel() })
    }

    static func photosStatusString(_ st: PHAuthorizationStatus) -> String {
        switch st {
        case .authorized: return "authorized"
        case .limited: return "limited"
        case .denied: return "denied"
        case .restricted: return "restricted"
        default: return "notDetermined"
        }
    }

    static func documentsURL() -> URL {
        FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first!
    }

    static func freeDiskBytes() -> Int64 {
        let vals = try? documentsURL().resourceValues(forKeys: [.volumeAvailableCapacityForImportantUsageKey])
        return vals?.volumeAvailableCapacityForImportantUsage ?? 0
    }

    static func totalDiskBytes() -> Int64 {
        let vals = try? documentsURL().resourceValues(forKeys: [.volumeTotalCapacityKey])
        return Int64(vals?.volumeTotalCapacity ?? 0)
    }

    static func localIPv4Addresses() -> [String] {
        var result: [String] = []
        var ifaddr: UnsafeMutablePointer<ifaddrs>?
        if getifaddrs(&ifaddr) == 0 {
            var ptr = ifaddr
            while ptr != nil {
                defer { ptr = ptr?.pointee.ifa_next }
                guard let interface = ptr?.pointee,
                      interface.ifa_addr.pointee.sa_family == UInt8(AF_INET) else { continue }
                var hostname = [CChar](repeating: 0, count: Int(NI_MAXHOST))
                if getnameinfo(interface.ifa_addr, socklen_t(interface.ifa_addr.pointee.sa_len), &hostname, socklen_t(hostname.count), nil, 0, NI_NUMERICHOST) == 0 {
                    let ip = String(cString: hostname)
                    if ip != "127.0.0.1" && !ip.hasPrefix("169.254.") { result.append(ip) }
                }
            }
            freeifaddrs(ifaddr)
        }
        return result
    }

    // MARK: - Direct In-Process Local iPhone Storage APIs

    func localRoots() -> RootsResponseIOS {
        let docs = Self.documentsURL().path
        let free = Self.freeDiskBytes()
        let total = Self.totalDiskBytes()
        var quick: [QuickFolderIOS] = [
            QuickFolderIOS(name: "All Videos", path: "/Photos Library/Videos"),
            QuickFolderIOS(name: "Large Videos (50MB+)", path: "/Photos Library/Smart/Large Videos"),
            QuickFolderIOS(name: "Screen Recordings", path: "/Photos Library/Smart/Screen Recordings"),
            QuickFolderIOS(name: "Screenshots", path: "/Photos Library/Smart/Screenshots"),
            QuickFolderIOS(name: "Live Photos", path: "/Photos Library/Smart/Live Photos"),
            QuickFolderIOS(name: "Photo Albums", path: "/Photos Library/Albums"),
            QuickFolderIOS(name: "All Photos & Videos", path: "/Photos Library"),
            QuickFolderIOS(name: "Files Documents", path: docs)
        ]
        for mf in mountedFolders {
            quick.append(QuickFolderIOS(name: mf.name, path: mf.path))
        }
        return RootsResponseIOS(
            deviceName: deviceName,
            hostId: SavedHostIOS.localDeviceId,
            os: "iOS",
            ffmpeg: false,
            drives: [
                DriveInfoIOS(
                    name: "iPhone Storage",
                    path: "/Photos Library/Videos",
                    totalBytes: total,
                    usedBytes: max(0, total - free),
                    freeBytes: free
                )
            ],
            quickFolders: quick
        )
    }

    private func makeFolderItem(from dict: [String: Any]) -> FolderItemIOS {
        FolderItemIOS(
            name: (dict["name"] as? String) ?? "Folder",
            path: (dict["path"] as? String) ?? "",
            sizeBytes: (dict["sizeBytes"] as? Int64) ?? -1,
            modifiedMs: (dict["modifiedMs"] as? Int64) ?? 0,
            percentOfParent: (dict["percentOfParent"] as? Double) ?? 0,
            fileCount: (dict["fileCount"] as? Int) ?? -1,
            mediaCount: (dict["mediaCount"] as? Int) ?? -1,
            hasSubfolders: (dict["hasSubfolders"] as? Bool) ?? true
        )
    }

    private func makeFileItem(from dict: [String: Any]) -> FileItemIOS {
        let metaDict = dict["meta"] as? [String: Any]
        let meta = metaDict.map {
            VideoMetaIOS(
                durationMs: ($0["durationMs"] as? Int64) ?? 0,
                width: ($0["width"] as? Int) ?? 0,
                height: ($0["height"] as? Int) ?? 0
            )
        }
        return FileItemIOS(
            name: (dict["name"] as? String) ?? "File",
            path: (dict["path"] as? String) ?? "",
            sizeBytes: (dict["sizeBytes"] as? Int64) ?? 0,
            modifiedMs: (dict["modifiedMs"] as? Int64) ?? 0,
            mediaType: (dict["mediaType"] as? String) ?? "other",
            extension: (dict["extension"] as? String) ?? "",
            meta: meta
        )
    }

    func localTree(path: String, sortBy: String) -> TreeResponseIOS {
        if path == "/Photos Library" {
            var children = [
                FolderItemIOS(
                    name: "All Videos",
                    path: "/Photos Library/Videos",
                    sizeBytes: -1,
                    modifiedMs: 0,
                    percentOfParent: 0,
                    fileCount: totalVideosCount,
                    mediaCount: totalVideosCount,
                    hasSubfolders: false
                )
            ]
            children.append(contentsOf: fetchAlbumFolders(sortBy: sortBy).map { makeFolderItem(from: $0) })
            return TreeResponseIOS(path: path, sizeBytes: 0, children: children)
        }
        if path == "/Photos Library/Albums" {
            return TreeResponseIOS(path: path, sizeBytes: 0, children: fetchAlbumFolders(sortBy: sortBy).map { makeFolderItem(from: $0) })
        }
        if path == "/Photos Library/Videos" || path.hasPrefix("/Photos Library/Album/") || path.hasPrefix("/Photos Library/Smart/") {
            return TreeResponseIOS(path: path, sizeBytes: 0, children: [])
        }

        let rootURL = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        let contents = (try? FileManager.default.contentsOfDirectory(at: rootURL, includingPropertiesForKeys: [.isDirectoryKey])) ?? []
        var rawChildren: [(url: URL, st: (sizeBytes: Int64, fileCount: Int, mediaCount: Int, hasSubfolders: Bool, latestModMs: Int64))] = []
        var totalSize: Int64 = 0
        for item in contents where !item.lastPathComponent.hasPrefix(".") {
            let isDir = (try? item.resourceValues(forKeys: [.isDirectoryKey]).isDirectory) == true
            guard isDir else { continue }
            let st = folderStats(at: item)
            totalSize += st.sizeBytes
            rawChildren.append((item, st))
        }
        let denom = max(Int64(1), totalSize)
        var children = rawChildren.map { entry -> FolderItemIOS in
            let pct = min(100.0, Double(entry.st.sizeBytes) * 100.0 / Double(denom))
            return FolderItemIOS(
                name: entry.url.lastPathComponent,
                path: entry.url.path,
                sizeBytes: entry.st.sizeBytes,
                modifiedMs: entry.st.latestModMs,
                percentOfParent: pct,
                fileCount: entry.st.fileCount,
                mediaCount: entry.st.mediaCount,
                hasSubfolders: entry.st.hasSubfolders
            )
        }
        children.sort { a, b in
            if sortBy == "name" { return a.name.localizedCaseInsensitiveCompare(b.name) == .orderedAscending }
            if sortBy == "date" {
                if a.modifiedMs != b.modifiedMs { return a.modifiedMs > b.modifiedMs }
                return a.name.localizedCaseInsensitiveCompare(b.name) == .orderedAscending
            }
            if a.sizeBytes != b.sizeBytes { return a.sizeBytes > b.sizeBytes }
            return a.name.localizedCaseInsensitiveCompare(b.name) == .orderedAscending
        }
        return TreeResponseIOS(path: rootURL.path, sizeBytes: totalSize, children: children)
    }

    func localList(path: String, sortBy: String, order: String, filter: String, query: String) -> ListResponseIOS {
        let q = query.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        let fetchOpts = PHFetchOptions()
        fetchOpts.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]

        if path == "/Photos Library/Albums" {
            var folders = fetchAlbumFolders(sortBy: sortBy).map { makeFolderItem(from: $0) }
            if !q.isEmpty {
                folders = folders.filter { $0.name.lowercased().contains(q) }
            }
            return ListResponseIOS(path: path, name: "Photo Albums", parentPath: "/Photos Library", totalSizeBytes: -1, folders: folders, files: [])
        }
        if path == "/Photos Library/Videos" {
            let assets = PHAsset.fetchAssets(with: .video, options: fetchOpts)
            let raw = buildAssetEntries(assets, filter: filter == "all" ? "video" : filter, query: q)
            let files = sortFileList(raw, sortBy: sortBy, order: order).map { makeFileItem(from: $0) }
            return ListResponseIOS(path: path, name: "All Videos", parentPath: "/Photos Library", totalSizeBytes: -1, folders: [], files: files)
        }
        if path.hasPrefix("/Photos Library/Smart/") {
            let smartName = String(path.dropFirst("/Photos Library/Smart/".count))
            let raw = fetchSmartCleanupEntries(name: smartName, sortBy: sortBy, order: order, filter: filter, query: q)
            let files = raw.map { makeFileItem(from: $0) }
            return ListResponseIOS(path: path, name: smartName, parentPath: "/Photos Library", totalSizeBytes: -1, folders: [], files: files)
        }
        if path.hasPrefix("/Photos Library/Album/") {
            let token = String(path.dropFirst("/Photos Library/Album/".count))
            guard let colId = decodeAlbumId(token),
                  let col = PHAssetCollection.fetchAssetCollections(withLocalIdentifiers: [colId], options: nil).firstObject else {
                return ListResponseIOS(path: path, name: "Album", parentPath: "/Photos Library/Albums", totalSizeBytes: -1, folders: [], files: [])
            }
            let assets = PHAsset.fetchAssets(in: col, options: fetchOpts)
            let raw = buildAssetEntries(assets, filter: filter, query: q)
            let files = sortFileList(raw, sortBy: sortBy, order: order).map { makeFileItem(from: $0) }
            return ListResponseIOS(path: path, name: col.localizedTitle ?? "Album", parentPath: "/Photos Library/Albums", totalSizeBytes: -1, folders: [], files: files)
        }
        if path == "/Photos Library" {
            let assets: PHFetchResult<PHAsset>
            if filter == "video" {
                assets = PHAsset.fetchAssets(with: .video, options: fetchOpts)
            } else if filter == "image" {
                assets = PHAsset.fetchAssets(with: .image, options: fetchOpts)
            } else {
                assets = PHAsset.fetchAssets(with: fetchOpts)
            }
            let raw = buildAssetEntries(assets, filter: filter, query: q)
            let files = sortFileList(raw, sortBy: sortBy, order: order).map { makeFileItem(from: $0) }
            var folders: [FolderItemIOS] = []
            if q.isEmpty {
                folders.append(FolderItemIOS(name: "All Videos", path: "/Photos Library/Videos", sizeBytes: -1, modifiedMs: 0, percentOfParent: 0, fileCount: totalVideosCount, mediaCount: totalVideosCount, hasSubfolders: false))
                folders.append(FolderItemIOS(name: "Photo Albums", path: "/Photos Library/Albums", sizeBytes: -1, modifiedMs: 0, percentOfParent: 0, fileCount: -1, mediaCount: -1, hasSubfolders: true))
            }
            return ListResponseIOS(path: path, name: "Photos Library", parentPath: "", totalSizeBytes: -1, folders: folders, files: files)
        }

        let url = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        let contents = (try? FileManager.default.contentsOfDirectory(at: url, includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])) ?? []
        var folders: [FolderItemIOS] = []
        var rawFiles: [[String: Any]] = []
        var totalSize: Int64 = 0

        for item in contents {
            let name = item.lastPathComponent
            if name.hasPrefix(".") { continue }
            if !q.isEmpty && !name.lowercased().contains(q) { continue }
            let vals = try? item.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])
            if vals?.isDirectory == true {
                let st = folderStats(at: item)
                totalSize += st.sizeBytes
                folders.append(FolderItemIOS(
                    name: name,
                    path: item.path,
                    sizeBytes: st.sizeBytes,
                    modifiedMs: st.latestModMs,
                    percentOfParent: 0,
                    fileCount: st.fileCount,
                    mediaCount: st.mediaCount,
                    hasSubfolders: st.hasSubfolders
                ))
            } else {
                let ext = "." + item.pathExtension.lowercased()
                let mtype = Self.videoExts.contains(ext) ? "video" :
                    (Self.imageExts.contains(ext) ? "image" :
                    (Self.audioExts.contains(ext) ? "audio" : "other"))
                let sz = Int64(vals?.fileSize ?? 0)
                totalSize += sz
                let entry: [String: Any] = [
                    "name": name,
                    "path": item.path,
                    "mediaType": mtype,
                    "extension": item.pathExtension.lowercased(),
                    "sizeBytes": sz,
                    "modifiedMs": Int64((vals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000)
                ]
                if matchesFilter(entry, filter: filter) {
                    rawFiles.append(entry)
                }
            }
        }
        let desc = order != "asc"
        folders.sort { a, b in
            if sortBy == "date" {
                if a.modifiedMs != b.modifiedMs { return desc ? (a.modifiedMs > b.modifiedMs) : (a.modifiedMs < b.modifiedMs) }
            } else if sortBy == "size" {
                if a.sizeBytes != b.sizeBytes { return desc ? (a.sizeBytes > b.sizeBytes) : (a.sizeBytes < b.sizeBytes) }
            }
            return a.name.localizedCaseInsensitiveCompare(b.name) == .orderedAscending
        }
        let files = sortFileList(rawFiles, sortBy: sortBy, order: order).map { makeFileItem(from: $0) }
        let docsRoot = Self.documentsURL().standardizedFileURL.path
        let parentPath = url.standardizedFileURL.path == docsRoot ? "" : url.deletingLastPathComponent().path
        return ListResponseIOS(path: url.path, name: url.lastPathComponent, parentPath: parentPath, totalSizeBytes: totalSize, folders: folders, files: files)
    }

    func localGallery(sortBy: String = "date", order: String = "desc", filter: String = "all", query: String = "", limit: Int = 1500) -> ListResponseIOS {
        let q = query.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        var combined: [[String: Any]] = []

        if filter != "audio" {
            let fetchOpts = PHFetchOptions()
            fetchOpts.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]
            let assets: PHFetchResult<PHAsset>
            if filter == "video" {
                assets = PHAsset.fetchAssets(with: .video, options: fetchOpts)
            } else if filter == "image" {
                assets = PHAsset.fetchAssets(with: .image, options: fetchOpts)
            } else {
                assets = PHAsset.fetchAssets(with: fetchOpts)
            }
            combined.append(contentsOf: buildAssetEntries(assets, filter: filter, query: q))
        }

        let docsURL = Self.documentsURL()
        if let enumerator = FileManager.default.enumerator(
            at: docsURL,
            includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey],
            options: [.skipsHiddenFiles]
        ) {
            for case let item as URL in enumerator {
                let vals = try? item.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])
                if vals?.isDirectory == true { continue }
                let name = item.lastPathComponent
                if !q.isEmpty && !name.lowercased().contains(q) { continue }
                let ext = "." + item.pathExtension.lowercased()
                let mtype = Self.videoExts.contains(ext) ? "video" :
                    (Self.imageExts.contains(ext) ? "image" :
                    (Self.audioExts.contains(ext) ? "audio" : "other"))
                let sz = Int64(vals?.fileSize ?? 0)
                if filter == "video" && mtype != "video" { continue }
                if filter == "image" && mtype != "image" { continue }
                if filter == "audio" && mtype != "audio" { continue }
                if filter == "media" && mtype != "video" && mtype != "image" { continue }
                if filter == "large" && sz < 100 * 1024 * 1024 { continue }
                let modMs = Int64((vals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000)
                combined.append([
                    "name": name,
                    "path": item.path,
                    "sizeBytes": sz,
                    "modifiedMs": modMs,
                    "mediaType": mtype,
                    "extension": item.pathExtension.lowercased(),
                ])
            }
        }

        let sorted = sortFileList(combined, sortBy: sortBy, order: order)
        let capped = Array(sorted.prefix(limit)).map { makeFileItem(from: $0) }
        let totalSize = capped.reduce(Int64(0)) { $0 + $1.sizeBytes }
        return ListResponseIOS(path: "__gallery__", name: "All Files Gallery", parentPath: "", totalSizeBytes: totalSize, folders: [], files: capped)
    }

    func localLargestFiles(path: String, limit: Int = 80) -> [FileItemIOS] {
        if path.hasPrefix("/Photos Library") {
            let list = localList(path: path, sortBy: "size", order: "desc", filter: "all", query: "")
            return Array(list.files.prefix(limit))
        }
        let rootURL = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        var found: [FileItemIOS] = []
        if let enumerator = FileManager.default.enumerator(
            at: rootURL,
            includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey],
            options: [.skipsHiddenFiles]
        ) {
            for case let item as URL in enumerator {
                let vals = try? item.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])
                if vals?.isDirectory == true { continue }
                let ext = "." + item.pathExtension.lowercased()
                let mtype = Self.videoExts.contains(ext) ? "video" :
                    (Self.imageExts.contains(ext) ? "image" :
                    (Self.audioExts.contains(ext) ? "audio" : "other"))
                found.append(FileItemIOS(
                    name: item.lastPathComponent,
                    path: item.path,
                    sizeBytes: Int64(vals?.fileSize ?? 0),
                    modifiedMs: Int64((vals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000),
                    mediaType: mtype,
                    extension: item.pathExtension.lowercased()
                ))
            }
        }
        found.sort { $0.sizeBytes > $1.sizeBytes }
        return Array(found.prefix(limit))
    }

    func localSearchRecursive(path: String, query: String) -> [FileItemIOS] {
        let q = query.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        guard !q.isEmpty else { return [] }
        if path.hasPrefix("/Photos Library") {
            return localList(path: path, sortBy: "size", order: "desc", filter: "all", query: q).files
        }
        let rootURL = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        var matches: [FileItemIOS] = []
        if let enumerator = FileManager.default.enumerator(
            at: rootURL,
            includingPropertiesForKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey],
            options: [.skipsHiddenFiles]
        ) {
            for case let item as URL in enumerator {
                let vals = try? item.resourceValues(forKeys: [.isDirectoryKey, .fileSizeKey, .contentModificationDateKey])
                if vals?.isDirectory == true { continue }
                let name = item.lastPathComponent
                if !name.lowercased().contains(q) { continue }
                let ext = "." + item.pathExtension.lowercased()
                let mtype = Self.videoExts.contains(ext) ? "video" :
                    (Self.imageExts.contains(ext) ? "image" :
                    (Self.audioExts.contains(ext) ? "audio" : "other"))
                matches.append(FileItemIOS(
                    name: name,
                    path: item.path,
                    sizeBytes: Int64(vals?.fileSize ?? 0),
                    modifiedMs: Int64((vals?.contentModificationDate?.timeIntervalSince1970 ?? 0) * 1000),
                    mediaType: mtype,
                    extension: item.pathExtension.lowercased()
                ))
                if matches.count >= 120 { break }
            }
        }
        matches.sort { $0.sizeBytes > $1.sizeBytes }
        return matches
    }

    func localCreateFolder(parentDir: String, name: String) throws -> String {
        let clean = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, !clean.contains("/"), let parentURL = resolveSafeDocumentURL(parentDir) else {
            throw NSError(domain: "DeckVault", code: 400, userInfo: [NSLocalizedDescriptionKey: "Select a folder inside Files Documents to create a subfolder"])
        }
        let target = parentURL.appendingPathComponent(clean)
        try FileManager.default.createDirectory(at: target, withIntermediateDirectories: true)
        return target.path
    }

    func localRename(path: String, newName: String) throws {
        let clean = newName.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, !clean.contains("/"), let srcURL = resolveSafeDocumentURL(path) else {
            throw NSError(domain: "DeckVault", code: 400, userInfo: [NSLocalizedDescriptionKey: "Only Files Documents items can be renamed"])
        }
        let dstURL = srcURL.deletingLastPathComponent().appendingPathComponent(clean)
        try FileManager.default.moveItem(at: srcURL, to: dstURL)
    }

    func localDelete(paths: [String]) async throws -> Int {
        var deleted = 0
        var photoIds: [String] = []
        for p in paths {
            if p.hasPrefix("ph://") {
                photoIds.append(String(p.dropFirst(5)))
            } else if let url = resolveSafeDocumentURL(p), url.standardizedFileURL != Self.documentsURL().standardizedFileURL {
                if (try? FileManager.default.removeItem(at: url)) != nil {
                    deleted += 1
                }
            }
        }
        if !photoIds.isEmpty {
            let assets = PHAsset.fetchAssets(withLocalIdentifiers: photoIds, options: nil)
            if assets.count > 0 {
                try await PHPhotoLibrary.shared().performChanges {
                    PHAssetChangeRequest.deleteAssets(assets)
                }
                deleted += assets.count
                refreshPhotosStats()
            }
        }
        return deleted
    }

    func localExportAssetToTemp(localIdentifier: String) async throws -> (url: URL, filename: String) {
        let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localIdentifier], options: nil)
        guard let asset = fetch.firstObject, let resource = preferredResource(for: asset) else {
            throw NSError(domain: "DeckVault", code: 404, userInfo: [NSLocalizedDescriptionKey: "Photo asset not found"])
        }
        let rawName = MediaSaverIOS.sanitizeFilename(resource.originalFilename)
        let tmpURL = FileManager.default.temporaryDirectory.appendingPathComponent("dv_loc_\(UUID().uuidString)_\(rawName)")
        try? FileManager.default.removeItem(at: tmpURL)

        let opts = PHAssetResourceRequestOptions()
        opts.isNetworkAccessAllowed = true
        do {
            try await withCheckedThrowingContinuation { (cont: CheckedContinuation<Void, Error>) in
                PHAssetResourceManager.default().writeData(for: resource, toFile: tmpURL, options: opts) { err in
                    if let err = err {
                        cont.resume(throwing: err)
                    } else {
                        cont.resume()
                    }
                }
            }
            return (tmpURL, rawName)
        } catch {
            if asset.mediaType == .video {
                let vOpts = PHVideoRequestOptions()
                vOpts.isNetworkAccessAllowed = true
                vOpts.deliveryMode = .highQualityFormat
                let avAsset: AVAsset? = await withCheckedContinuation { cont in
                    PHImageManager.default().requestAVAsset(forVideo: asset, options: vOpts) { av, _, _ in
                        cont.resume(returning: av)
                    }
                }
                if let urlAsset = avAsset as? AVURLAsset {
                    try FileManager.default.copyItem(at: urlAsset.url, to: tmpURL)
                    return (tmpURL, rawName)
                }
            }
            throw error
        }
    }

    func localTransfer(paths: [String], destinationDir: String, move: Bool) async throws -> Int {
        var count = 0
        var photoDeletes: [String] = []
        let destIsPhotos = destinationDir.hasPrefix("/Photos Library")

        for p in paths {
            if p.hasPrefix("ph://") {
                if destIsPhotos {
                    continue
                }
                let targetDir = resolveSafeDocumentURL(destinationDir) ?? Self.documentsURL()
                try? FileManager.default.createDirectory(at: targetDir, withIntermediateDirectories: true)
                let exported = try await localExportAssetToTemp(localIdentifier: String(p.dropFirst(5)))
                let destURL = uniqueDestinationURL(in: targetDir, filename: exported.filename, conflict: "rename")
                try FileManager.default.moveItem(at: exported.url, to: destURL)
                count += 1
                if move { photoDeletes.append(p) }
            } else if let srcURL = resolveSafeDocumentURL(p) {
                if destIsPhotos {
                    let ext = "." + srcURL.pathExtension.lowercased()
                    if Self.videoExts.contains(ext) {
                        _ = try await MediaSaverIOS.saveVideoToPhotos(localURL: srcURL, filename: srcURL.lastPathComponent, sourceHost: nil, remotePath: nil)
                    } else {
                        try await MediaSaverIOS.saveImageToPhotos(localURL: srcURL)
                    }
                    count += 1
                    if move { try? FileManager.default.removeItem(at: srcURL) }
                } else {
                    let targetDir = resolveSafeDocumentURL(destinationDir) ?? Self.documentsURL()
                    try? FileManager.default.createDirectory(at: targetDir, withIntermediateDirectories: true)
                    let destURL = uniqueDestinationURL(in: targetDir, filename: srcURL.lastPathComponent, conflict: "rename")
                    if move {
                        try FileManager.default.moveItem(at: srcURL, to: destURL)
                    } else {
                        try FileManager.default.copyItem(at: srcURL, to: destURL)
                    }
                    count += 1
                }
            }
        }
        if move && !photoDeletes.isEmpty {
            _ = try? await localDelete(paths: photoDeletes)
        }
        return count
    }

    func localImportFile(from sourceURL: URL, filename: String, destinationDir: String) async throws {
        let safeName = MediaSaverIOS.sanitizeFilename(filename)
        if destinationDir.hasPrefix("/Photos Library") {
            let ext = "." + (safeName as NSString).pathExtension.lowercased()
            if Self.videoExts.contains(ext) {
                _ = try await MediaSaverIOS.saveVideoToPhotos(
                    localURL: sourceURL,
                    filename: safeName,
                    sourceHost: nil,
                    remotePath: nil
                )
            } else {
                try await MediaSaverIOS.saveImageToPhotos(localURL: sourceURL)
            }
            refreshPhotosStats()
        } else {
            let targetDir = resolveSafeDocumentURL(destinationDir) ?? Self.documentsURL()
            try FileManager.default.createDirectory(at: targetDir, withIntermediateDirectories: true)
            let destURL = uniqueDestinationURL(in: targetDir, filename: safeName, conflict: "rename")
            try FileManager.default.copyItem(at: sourceURL, to: destURL)
        }
    }
}
