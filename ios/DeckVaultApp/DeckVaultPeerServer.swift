import Foundation
import Network
import Photos
import UIKit

/// Native iOS HTTP + UDP discovery peer server compatible with DeckVault Android & Windows Companion.
/// Exposes:
/// - `/Photos Library` (iPhone Photos & Videos via PhotoKit)
/// - `/Files Documents` (app Documents folder visible in iOS Files app)
final class DeckVaultPeerServer: ObservableObject {
    static let httpPort: UInt16 = 48720
    static let udpPort: UInt16 = 48721
    static let videoExts: Set<String> = [".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".ts", ".m2ts"]
    static let imageExts: Set<String> = [".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".gif"]
    static let audioExts: Set<String> = [".mp3", ".m4a", ".wav", ".aac", ".flac", ".ogg"]

    @Published var isRunning = false
    @Published var pin: String
    @Published var ips: [String] = []
    @Published var photosAuthorized = false

    let hostId: String
    let deviceName: String

    private var tcpListener: NWListener?
    private var udpListener: NWListener?
    private var tokens: Set<String> = []
    private let queue = DispatchQueue(label: "com.deckvault.ios.peer", qos: .userInitiated)

    init() {
        let defaults = UserDefaults.standard
        if let saved = defaults.string(forKey: "dv_host_id") {
            self.hostId = saved
        } else {
            let fresh = UUID().uuidString.replacingOccurrences(of: "-", with: "").prefix(16).lowercased()
            defaults.set(String(fresh), forKey: "dv_host_id")
            self.hostId = String(fresh)
        }
        self.deviceName = UIDevice.current.name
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

    func rotatePin() {
        let freshPin = String(format: "%06d", Int.random(in: 0...999999))
        UserDefaults.standard.set(freshPin, forKey: "dv_pin")
        DispatchQueue.main.async { self.pin = freshPin }
    }

    func requestPhotosPermission() {
        PHPhotoLibrary.requestAuthorization(for: .readWrite) { status in
            DispatchQueue.main.async {
                self.photosAuthorized = (status == .authorized || status == .limited)
            }
        }
    }

    func start() {
        guard tcpListener == nil else { return }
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
                        "deviceName": self?.deviceName ?? "iPhone",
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
                let method = requestParts.count > 0 ? requestParts[0] : "GET"
                let target = requestParts.count > 1 ? requestParts[1] : "/"

                var headers: [String: String] = [:]
                for line in lines.dropFirst() {
                    if let idx = line.firstIndex(of: ":") {
                        let k = line[..<idx].trimmingCharacters(in: .whitespaces).lowercased()
                        let v = line[line.index(after: idx)...].trimmingCharacters(in: .whitespaces)
                        headers[k] = v
                    }
                }
                let contentLength = Int(headers["content-length"] ?? "0") ?? 0
                if bodyAlreadyRead.count < contentLength && !isEOF && error == nil {
                    self.receiveBody(
                        on: conn,
                        method: method,
                        target: target,
                        headers: headers,
                        body: Data(bodyAlreadyRead),
                        remaining: contentLength - bodyAlreadyRead.count
                    )
                } else {
                    self.dispatch(conn: conn, method: method, target: target, headers: headers, body: Data(bodyAlreadyRead))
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
                self.dispatch(conn: conn, method: method, target: target, headers: headers, body: next)
            }
        }
    }

    private func dispatch(conn: NWConnection, method: String, target: String, headers: [String: String], body: Data) {
        let components = URLComponents(string: "http://localhost" + target)
        let route = components?.path ?? "/"
        var qs: [String: String] = [:]
        for item in (components?.queryItems ?? []) {
            qs[item.name] = item.value ?? ""
        }

        if route == "/api/ping" {
            sendJSON(conn: conn, status: 200, obj: [
                "service": "DeckVault",
                "version": "1.5.10",
                "hostId": hostId,
                "deviceName": deviceName,
                "os": "iOS",
                "ffmpeg": false,
                "spaceSavedBytes": 0,
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0]
            ])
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
            sendJSON(conn: conn, status: 401, obj: ["error": "Unauthorized"])
            return
        }

        switch route {
        case "/api/roots":
            let docs = Self.documentsURL().path
            let free = Self.freeDiskBytes()
            let total = Self.totalDiskBytes()
            sendJSON(conn: conn, status: 200, obj: [
                "deviceName": deviceName,
                "hostId": hostId,
                "os": "iOS",
                "ffmpeg": false,
                "spaceSavedBytes": 0,
                "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
                "drives": [[
                    "name": "iPhone Storage",
                    "path": docs,
                    "totalBytes": total,
                    "usedBytes": max(0, total - free),
                    "freeBytes": free,
                    "indexedSizeBytes": -1,
                    "fileCount": -1,
                    "mediaCount": -1
                ]],
                "quickFolders": [
                    ["name": "Photos Library", "path": "/Photos Library"],
                    ["name": "Files Documents", "path": docs]
                ]
            ])

        case "/api/tree":
            let reqPath = qs["path"] ?? Self.documentsURL().path
            let sortBy = qs["sort"] ?? "size"
            if reqPath == "/Photos Library" {
                sendJSON(conn: conn, status: 200, obj: ["path": "/Photos Library", "sizeBytes": 0, "children": []])
            } else {
                handleTreeDocuments(conn: conn, path: reqPath, sortBy: sortBy)
            }

        case "/api/list":
            let reqPath = qs["path"] ?? "/Photos Library"
            let sortBy = qs["sort"] ?? "size"
            let order = qs["order"] ?? "desc"
            let filter = qs["filter"] ?? "all"
            let query = (qs["q"] ?? "").trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
            if reqPath == "/Photos Library" {
                listPhotosLibrary(conn: conn, sortBy: sortBy, order: order, filter: filter, query: query)
            } else {
                listDocumentsFolder(conn: conn, path: reqPath, sortBy: sortBy, order: order, filter: filter, query: query)
            }

        case "/api/image", "/api/video/thumbnail":
            let assetId = qs["path"] ?? ""
            if assetId.hasPrefix("ph://") {
                servePhotoAssetThumbnail(conn: conn, localIdentifier: String(assetId.dropFirst(5)), width: Int(qs["w"] ?? "480") ?? 480)
            } else if let safeURL = resolveSafeDocumentURL(assetId) {
                serveLocalFile(conn: conn, url: safeURL, rangeHeader: headers["range"])
            } else {
                sendJSON(conn: conn, status: 403, obj: ["error": "Invalid path"])
            }

        case "/api/stream":
            let reqPath = qs["path"] ?? ""
            if reqPath.hasPrefix("ph://") {
                servePhotoAssetOriginal(conn: conn, localIdentifier: String(reqPath.dropFirst(5)), rangeHeader: headers["range"])
            } else if let safeURL = resolveSafeDocumentURL(reqPath) {
                serveLocalFile(conn: conn, url: safeURL, rangeHeader: headers["range"])
            } else {
                sendJSON(conn: conn, status: 403, obj: ["error": "Invalid path"])
            }

        case "/api/file/upload":
            let rawName = (qs["name"] ?? "upload.bin").replacingOccurrences(of: "/", with: "_")
            let dirParam = qs["dir"] ?? Self.documentsURL().path
            if dirParam == "/Photos Library" {
                saveUploadToPhotos(conn: conn, data: body, filename: rawName)
            } else {
                let targetDir = resolveSafeDocumentURL(dirParam) ?? Self.documentsURL()
                try? FileManager.default.createDirectory(at: targetDir, withIntermediateDirectories: true)
                let targetURL = uniqueDestinationURL(in: targetDir, filename: rawName, conflict: qs["conflict"] ?? "rename")
                do {
                    try body.write(to: targetURL)
                    sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": targetURL.path, "name": targetURL.lastPathComponent, "sizeBytes": body.count])
                } catch {
                    sendJSON(conn: conn, status: 500, obj: ["error": error.localizedDescription])
                }
            }

        case "/api/folder/create":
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

        case "/api/file/delete":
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

        default:
            sendJSON(conn: conn, status: 404, obj: ["error": "Unsupported route"])
        }
    }

    private func resolveSafeDocumentURL(_ rawPath: String) -> URL? {
        guard !rawPath.isEmpty else { return nil }
        let root = Self.documentsURL().standardizedFileURL
        let candidate = URL(fileURLWithPath: rawPath).standardizedFileURL
        if candidate.path == root.path || candidate.path.hasPrefix(root.path + "/") {
            return candidate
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
        let ext = "." + (filename as NSString).pathExtension.lowercased()
        let isVideo = Self.videoExts.contains(ext)
        PHPhotoLibrary.shared().performChanges({
            if isVideo {
                PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: temp)
            } else {
                PHAssetChangeRequest.creationRequestForAssetFromImage(atFileURL: temp)
            }
        }) { ok, err in
            try? FileManager.default.removeItem(at: temp)
            if ok {
                self.sendJSON(conn: conn, status: 200, obj: ["ok": true, "path": "/Photos Library", "name": filename, "sizeBytes": data.count])
            } else {
                self.sendJSON(conn: conn, status: 500, obj: ["error": err?.localizedDescription ?? "Failed saving to Photos"])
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

    private func handleTreeDocuments(conn: NWConnection, path: String, sortBy: String) {
        let rootURL = resolveSafeDocumentURL(path) ?? Self.documentsURL()
        let contents = (try? FileManager.default.contentsOfDirectory(at: rootURL, includingPropertiesForKeys: [.isDirectoryKey])) ?? []
        var rawChildren: [[String: Any]] = []
        var totalSize: Int64 = 0

        for item in contents {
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
        ])
    }

    private func matchesFilter(_ item: [String: Any], filter: String) -> Bool {
        let mtype = (item["mediaType"] as? String) ?? "other"
        let size = (item["sizeBytes"] as? Int64) ?? 0
        switch filter {
        case "video": return mtype == "video"
        case "image": return mtype == "image"
        case "audio": return mtype == "audio"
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
            let sA = (a["sizeBytes"] as? Int64) ?? 0
            let sB = (b["sizeBytes"] as? Int64) ?? 0
            if sA != sB { return desc ? (sA > sB) : (sA < sB) }
            return nameA.localizedCaseInsensitiveCompare(nameB) == .orderedAscending
        }
    }

    private func listPhotosLibrary(conn: NWConnection, sortBy: String, order: String, filter: String, query: String) {
        let fetchOpts = PHFetchOptions()
        fetchOpts.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]
        fetchOpts.fetchLimit = 300
        let assets = PHAsset.fetchAssets(with: fetchOpts)
        var items: [[String: Any]] = []
        assets.enumerateObjects { asset, _, _ in
            let isVideo = asset.mediaType == .video
            let resources = PHAssetResource.assetResources(for: asset)
            let name = resources.first?.originalFilename ?? "IMG_\(asset.localIdentifier.prefix(8)).\(isVideo ? "mov" : "jpg")"
            if !query.isEmpty && !name.lowercased().contains(query) { return }
            let size = (resources.first?.value(forKey: "fileSize") as? Int64) ?? 0
            let entry: [String: Any] = [
                "name": name,
                "path": "ph://\(asset.localIdentifier)",
                "mediaType": isVideo ? "video" : "image",
                "extension": (name as NSString).pathExtension.lowercased(),
                "sizeBytes": size,
                "modifiedMs": Int64(((asset.modificationDate ?? asset.creationDate)?.timeIntervalSince1970 ?? 0) * 1000),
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
        items = sortFileList(items, sortBy: sortBy, order: order)
        sendJSON(conn: conn, status: 200, obj: [
            "path": "/Photos Library",
            "name": "Photos Library",
            "parentPath": "",
            "totalSizeBytes": -1,
            "fileCount": items.count,
            "mediaCount": items.count,
            "diskFreeBytes": Self.freeDiskBytes(),
            "diskTotalBytes": Self.totalDiskBytes(),
            "indexer": ["scanning": false, "indexedDirs": 0, "lastScanEpoch": 0],
            "folders": [],
            "files": items
        ])
    }

    private func listDocumentsFolder(conn: NWConnection, path: String, sortBy: String, order: String, filter: String, query: String) {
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
        ])
    }

    private func servePhotoAssetThumbnail(conn: NWConnection, localIdentifier: String, width: Int) {
        let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localIdentifier], options: nil)
        guard let asset = fetch.firstObject else { sendJSON(conn: conn, status: 404, obj: ["error": "Not found"]); return }
        let opts = PHImageRequestOptions()
        opts.isSynchronous = false
        opts.isNetworkAccessAllowed = true
        opts.deliveryMode = .highQualityFormat
        PHImageManager.default().requestImage(for: asset, targetSize: CGSize(width: width, height: width), contentMode: .aspectFit, options: opts) { image, _ in
            guard let jpg = image?.jpegData(compressionQuality: 0.85) else {
                self.sendJSON(conn: conn, status: 404, obj: ["error": "Thumbnail unavailable"])
                return
            }
            self.sendData(conn: conn, status: 200, contentType: "image/jpeg", data: jpg)
        }
    }

    private func servePhotoAssetOriginal(conn: NWConnection, localIdentifier: String, rangeHeader: String?) {
        let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localIdentifier], options: nil)
        guard let asset = fetch.firstObject, let resource = PHAssetResource.assetResources(for: asset).first else {
            sendJSON(conn: conn, status: 404, obj: ["error": "Not found"])
            return
        }
        let temp = FileManager.default.temporaryDirectory.appendingPathComponent("dv_ph_\(UUID().uuidString)_\(resource.originalFilename)")
        let opts = PHAssetResourceRequestOptions()
        opts.isNetworkAccessAllowed = true
        PHAssetResourceManager.default().writeData(for: resource, toFile: temp, options: opts) { err in
            if let err = err {
                self.sendJSON(conn: conn, status: 500, obj: ["error": err.localizedDescription])
                return
            }
            self.serveLocalFile(conn: conn, url: temp, rangeHeader: rangeHeader, deleteAfterSend: true)
        }
    }

    private func serveLocalFile(conn: NWConnection, url: URL, rangeHeader: String?, deleteAfterSend: Bool = false) {
        guard let attrs = try? FileManager.default.attributesOfItem(atPath: url.path),
              let total = (attrs[.size] as? NSNumber)?.int64Value,
              let fh = try? FileHandle(forReadingFrom: url) else {
            if deleteAfterSend { try? FileManager.default.removeItem(at: url) }
            sendJSON(conn: conn, status: 404, obj: ["error": "File not found"])
            return
        }
        defer { try? fh.close() }

        let maxOpenChunk: Int64 = 4 * 1024 * 1024
        if let rangeHeader = rangeHeader, rangeHeader.hasPrefix("bytes="), total > 0 {
            let spec = rangeHeader.dropFirst(6).split(separator: "-").map(String.init)
            let start = max(Int64(0), Int64(spec.first ?? "0") ?? 0)
            var end: Int64
            if spec.count > 1, !spec[1].isEmpty, let explicitEnd = Int64(spec[1]) {
                end = min(total - 1, explicitEnd)
            } else {
                end = total > 8 * 1024 * 1024 ? min(total - 1, start + maxOpenChunk - 1) : (total - 1)
            }
            let length = max(0, Int(end - start + 1))
            try? fh.seek(toOffset: UInt64(start))
            let slice = (try? fh.read(upToCount: length)) ?? Data()
            let hdr = "HTTP/1.1 206 Partial Content\r\nContent-Type: application/octet-stream\r\nAccept-Ranges: bytes\r\nContent-Range: bytes \(start)-\(end)/\(total)\r\nContent-Length: \(slice.count)\r\n\r\n"
            var full = Data(hdr.utf8)
            full.append(slice)
            conn.send(content: full, completion: .contentProcessed { _ in
                if deleteAfterSend { try? FileManager.default.removeItem(at: url) }
                conn.cancel()
            })
        } else {
            let readLen = Int(min(total, 64 * 1024 * 1024))
            let data = (try? fh.read(upToCount: readLen)) ?? Data()
            let header = "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: \(data.count)\r\nAccept-Ranges: bytes\r\nCache-Control: no-store\r\n\r\n"
            var full = Data(header.utf8)
            full.append(data)
            conn.send(content: full, completion: .contentProcessed { _ in
                if deleteAfterSend { try? FileManager.default.removeItem(at: url) }
                conn.cancel()
            })
        }
    }

    private func sendJSON(conn: NWConnection, status: Int, obj: Any) {
        let data = (try? JSONSerialization.data(withJSONObject: obj)) ?? Data("{}".utf8)
        sendData(conn: conn, status: status, contentType: "application/json; charset=utf-8", data: data)
    }

    private func sendData(conn: NWConnection, status: Int, contentType: String, data: Data) {
        let reason = status == 200 ? "OK" : (status == 401 ? "Unauthorized" : "Error")
        let header = "HTTP/1.1 \(status) \(reason)\r\nContent-Type: \(contentType)\r\nContent-Length: \(data.count)\r\nAccept-Ranges: bytes\r\nCache-Control: no-store\r\n\r\n"
        var full = Data(header.utf8)
        full.append(data)
        conn.send(content: full, completion: .contentProcessed { _ in conn.cancel() })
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
}
