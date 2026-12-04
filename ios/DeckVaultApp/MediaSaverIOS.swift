import AVFoundation
import Foundation
import Photos
import UIKit

final class ThumbnailCacheIOS {
    static let shared = ThumbnailCacheIOS()

    private let memCache = NSCache<NSString, UIImage>()
    private let diskDir: URL

    private init() {
        memCache.countLimit = 400
        memCache.totalCostLimit = 80 * 1024 * 1024
        let caches = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask).first!
        diskDir = caches.appendingPathComponent("dv_thumbs_v1", isDirectory: true)
        try? FileManager.default.createDirectory(at: diskDir, withIntermediateDirectories: true)
    }

    private func cacheKey(host: SavedHostIOS, file: FileItemIOS, width: Int) -> String {
        let raw = "\(host.hostId)|\(file.mediaType)|\(file.path)|\(width)|\(file.sizeBytes)|\(file.modifiedMs)"
        var hash: UInt64 = 14695981039346656037
        for byte in raw.utf8 {
            hash ^= UInt64(byte)
            hash &*= 1099511628211
        }
        return String(format: "%016llx", hash)
    }

    func cacheSizeBytes() -> Int64 {
        guard let enumerator = FileManager.default.enumerator(
            at: diskDir,
            includingPropertiesForKeys: [.fileSizeKey],
            options: [.skipsHiddenFiles]
        ) else { return 0 }
        var total: Int64 = 0
        for case let url as URL in enumerator {
            if let sz = try? url.resourceValues(forKeys: [.fileSizeKey]).fileSize {
                total += Int64(sz)
            }
        }
        return total
    }

    func clearCache() {
        memCache.removeAllObjects()
        try? FileManager.default.removeItem(at: diskDir)
        try? FileManager.default.createDirectory(at: diskDir, withIntermediateDirectories: true)
    }

    func loadImage(host: SavedHostIOS, file: FileItemIOS, width: Int) async -> UIImage? {
        let key = cacheKey(host: host, file: file, width: width)
        if let mem = memCache.object(forKey: key as NSString) {
            return mem
        }
        let diskURL = diskDir.appendingPathComponent("\(key).jpg")
        if let data = try? Data(contentsOf: diskURL), let img = UIImage(data: data) {
            memCache.setObject(img, forKey: key as NSString, cost: data.count)
            return img
        }

        let loaded: UIImage?
        if host.isLocalDevice {
            if file.path.hasPrefix("ph://") {
                let localId = String(file.path.dropFirst(5))
                loaded = await loadPhotoKitThumbnail(localIdentifier: localId, width: width)
            } else {
                loaded = await loadLocalFileThumbnail(url: URL(fileURLWithPath: file.path), isVideo: file.isVideo, width: width)
            }
        } else {
            loaded = await loadRemoteThumbnail(host: host, file: file, width: width)
        }

        if let img = loaded {
            if let jpg = img.jpegData(compressionQuality: 0.85) {
                try? jpg.write(to: diskURL)
                memCache.setObject(img, forKey: key as NSString, cost: jpg.count)
            } else {
                memCache.setObject(img, forKey: key as NSString)
            }
        }
        return loaded
    }

    private func loadRemoteThumbnail(host: SavedHostIOS, file: FileItemIOS, width: Int) async -> UIImage? {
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
        guard let url = comps.url else { return nil }
        var req = URLRequest(url: url)
        req.setValue(host.token, forHTTPHeaderField: "X-DeckVault-Token")
        req.timeoutInterval = 14
        guard let (data, resp) = try? await URLSession.shared.data(for: req),
              (resp as? HTTPURLResponse)?.statusCode == 200,
              !data.isEmpty,
              let img = UIImage(data: data) else {
            return nil
        }
        return img
    }

    private func loadPhotoKitThumbnail(localIdentifier: String, width: Int) async -> UIImage? {
        await withCheckedContinuation { cont in
            let fetch = PHAsset.fetchAssets(withLocalIdentifiers: [localIdentifier], options: nil)
            guard let asset = fetch.firstObject else {
                cont.resume(returning: nil)
                return
            }
            let opts = PHImageRequestOptions()
            opts.isSynchronous = false
            opts.isNetworkAccessAllowed = true
            opts.deliveryMode = .highQualityFormat
            var resumed = false
            PHImageManager.default().requestImage(
                for: asset,
                targetSize: CGSize(width: width, height: width),
                contentMode: .aspectFill,
                options: opts
            ) { image, info in
                let isDegraded = (info?[PHImageResultIsDegradedKey] as? Bool) ?? false
                if isDegraded && image != nil { return }
                if !resumed {
                    resumed = true
                    cont.resume(returning: image)
                }
            }
        }
    }

    private func loadLocalFileThumbnail(url: URL, isVideo: Bool, width: Int) async -> UIImage? {
        await Task.detached(priority: .utility) {
            if !isVideo {
                guard let data = try? Data(contentsOf: url), let img = UIImage(data: data) else { return nil }
                return img
            }
            let asset = AVURLAsset(url: url)
            let gen = AVAssetImageGenerator(asset: asset)
            gen.appliesPreferredTrackTransform = true
            gen.maximumSize = CGSize(width: width, height: width)
            if let cg = try? gen.copyCGImage(at: CMTime(seconds: 0.5, preferredTimescale: 600), actualTime: nil) {
                return UIImage(cgImage: cg)
            }
            return nil
        }.value
    }
}

enum SaveToPhotosOutcome {
    case savedToPhotos(converted: Bool)
    case savedToFiles(URL, reason: String)
}

enum MediaSaverError: LocalizedError {
    case photosPermissionDenied
    case emptyOrMissingFile
    case exportFailed(String)

    var errorDescription: String? {
        switch self {
        case .photosPermissionDenied:
            return "Photos permission denied. Enable Full Access in iPhone Settings → DeckVault → Photos."
        case .emptyOrMissingFile:
            return "Downloaded file is empty or missing."
        case .exportFailed(let msg):
            return msg
        }
    }
}

enum MediaSaverIOS {
    static let nonAppleContainers: Set<String> = [
        "avi", "mkv", "wmv", "flv", "webm", "ts", "m2ts", "mts", "vob", "mpg", "mpeg", "3gp", "ogv"
    ]

    static func isNonAppleContainer(_ filenameOrExt: String) -> Bool {
        let ext = filenameOrExt.contains(".")
            ? (filenameOrExt as NSString).pathExtension.lowercased()
            : filenameOrExt.lowercased()
        return nonAppleContainers.contains(ext)
    }

    static func ensurePhotosAuthorization() async throws {
        var status = PHPhotoLibrary.authorizationStatus(for: .readWrite)
        if status == .notDetermined {
            status = await withCheckedContinuation { cont in
                PHPhotoLibrary.requestAuthorization(for: .readWrite) { newStatus in
                    cont.resume(returning: newStatus)
                }
            }
        }
        guard status == .authorized || status == .limited else {
            throw MediaSaverError.photosPermissionDenied
        }
    }

    static func sanitizeFilename(_ raw: String, fallbackExt: String = "mp4") -> String {
        let base = raw
            .replacingOccurrences(of: "/", with: "_")
            .replacingOccurrences(of: "\\", with: "_")
            .replacingOccurrences(of: ":", with: "-")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        if base.isEmpty {
            return "DeckVault_\(Int(Date().timeIntervalSince1970)).\(fallbackExt)"
        }
        return base
    }

    static func saveImageToPhotos(localURL: URL) async throws {
        try await ensurePhotosAuthorization()
        let attrs = try? FileManager.default.attributesOfItem(atPath: localURL.path)
        let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
        guard sz > 0 else { throw MediaSaverError.emptyOrMissingFile }

        do {
            try await PHPhotoLibrary.shared().performChanges {
                PHAssetChangeRequest.creationRequestForAssetFromImage(atFileURL: localURL)
            }
        } catch {
            guard let img = UIImage(contentsOfFile: localURL.path) else {
                throw error
            }
            try await PHPhotoLibrary.shared().performChanges {
                PHAssetChangeRequest.creationRequestForAsset(from: img)
            }
        }
    }

    static func saveRemoteVideoDirectlyToPhotos(
        host: SavedHostIOS,
        remotePath: String,
        filename: String,
        onStatus: (@MainActor (String) -> Void)? = nil
    ) async throws -> SaveToPhotosOutcome? {
        try await ensurePhotosAuthorization()
        guard !host.isLocalDevice, host.ffmpeg else { return nil }
        if let onStatus {
            await onStatus("Converting \(filename) on \(host.name) for iPhone Photos...")
        }
        guard let mp4URL = await downloadCompanionIosMp4(host: host, remotePath: remotePath, filename: filename) else {
            return nil
        }
        defer { try? FileManager.default.removeItem(at: mp4URL) }
        try await PHPhotoLibrary.shared().performChanges {
            PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: mp4URL)
        }
        return .savedToPhotos(converted: true)
    }

    static func saveVideoToPhotos(
        localURL: URL,
        filename: String,
        sourceHost: SavedHostIOS?,
        remotePath: String?,
        fallbackPcHost: SavedHostIOS? = nil,
        forceConvert: Bool = false,
        onStatus: (@MainActor (String) -> Void)? = nil
    ) async throws -> SaveToPhotosOutcome {
        try await ensurePhotosAuthorization()
        let attrs = try? FileManager.default.attributesOfItem(atPath: localURL.path)
        let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
        guard sz > 0 else { throw MediaSaverError.emptyOrMissingFile }

        let isUnsupportedContainer = isNonAppleContainer(filename)
        if !forceConvert && !isUnsupportedContainer && UIVideoAtPathIsCompatibleWithSavedPhotosAlbum(localURL.path) {
            do {
                try await PHPhotoLibrary.shared().performChanges {
                    PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: localURL)
                }
                return .savedToPhotos(converted: false)
            } catch {
                // Fall through to remux / transcode
            }
        }

        if !isUnsupportedContainer {
            // Fallback 1: On-device AVFoundation fast passthrough remux -> .mov
            if let onStatus {
                await onStatus("Remuxing video for iPhone Photos...")
            }
            if let passthroughURL = try? await exportWithAVFoundation(
                sourceURL: localURL,
                preset: AVAssetExportPresetPassthrough,
                fileType: .mov
            ) {
                defer { try? FileManager.default.removeItem(at: passthroughURL) }
                if UIVideoAtPathIsCompatibleWithSavedPhotosAlbum(passthroughURL.path) {
                    do {
                        try await PHPhotoLibrary.shared().performChanges {
                            PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: passthroughURL)
                        }
                        return .savedToPhotos(converted: true)
                    } catch {}
                }
            }

            // Fallback 2: On-device AVFoundation hardware re-encode -> .mp4
            if let onStatus {
                await onStatus("Optimizing video for iPhone Photos...")
            }
            if let reencodedURL = try? await exportWithAVFoundation(
                sourceURL: localURL,
                preset: AVAssetExportPresetHighestQuality,
                fileType: .mp4
            ) {
                defer { try? FileManager.default.removeItem(at: reencodedURL) }
                do {
                    try await PHPhotoLibrary.shared().performChanges {
                        PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: reencodedURL)
                    }
                    return .savedToPhotos(converted: true)
                } catch {}
            }
        }

        // Fallback 3: Companion server FFmpeg iOS-compatible MP4 export (/api/stream/ios-mp4 or /api/stream/playable)
        if let host = sourceHost, !host.isLocalDevice, host.ffmpeg, let rPath = remotePath, !rPath.isEmpty {
            if let onStatus {
                await onStatus("Converting on \(host.name) for iPhone Photos...")
            }
            if let companionMp4 = await downloadCompanionIosMp4(host: host, remotePath: rPath, filename: filename) {
                defer { try? FileManager.default.removeItem(at: companionMp4) }
                do {
                    try await PHPhotoLibrary.shared().performChanges {
                        PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: companionMp4)
                    }
                    return .savedToPhotos(converted: true)
                } catch {}
            }
        }

        // Fallback 3b: If file is local on iPhone (e.g. AVI in Saved Videos), offload conversion to any paired Windows PC
        if let pcHost = fallbackPcHost, !pcHost.isLocalDevice, pcHost.ffmpeg {
            if let onStatus {
                await onStatus("Converting \(filename) via \(pcHost.name)...")
            }
            if let offloadedMp4 = await convertLocalFileViaPcOffload(localURL: localURL, filename: filename, pcHost: pcHost) {
                defer { try? FileManager.default.removeItem(at: offloadedMp4) }
                do {
                    try await PHPhotoLibrary.shared().performChanges {
                        PHAssetChangeRequest.creationRequestForAssetFromVideo(atFileURL: offloadedMp4)
                    }
                    return .savedToPhotos(converted: true)
                } catch {}
            }
        }

        // Fallback 4: Save safely to DeckVault Files Documents so user never loses the video
        let savedDir = DeckVaultPeerServer.documentsURL().appendingPathComponent("Saved Videos", isDirectory: true)
        try? FileManager.default.createDirectory(at: savedDir, withIntermediateDirectories: true)
        let cleanName = sanitizeFilename(filename)
        let dest = uniqueURL(in: savedDir, filename: cleanName)
        if localURL.standardizedFileURL != dest.standardizedFileURL {
            try? FileManager.default.removeItem(at: dest)
            try FileManager.default.copyItem(at: localURL, to: dest)
        }
        return .savedToFiles(dest, reason: "Format incompatible with Apple Photos — saved to Files → DeckVault → Saved Videos")
    }

    private static func exportWithAVFoundation(
        sourceURL: URL,
        preset: String,
        fileType: AVFileType
    ) async throws -> URL {
        let asset = AVURLAsset(url: sourceURL)
        guard let session = AVAssetExportSession(asset: asset, presetName: preset) else {
            throw MediaSaverError.exportFailed("Export session unavailable")
        }
        let ext = (fileType == .mov) ? "mov" : "mp4"
        let outURL = FileManager.default.temporaryDirectory
            .appendingPathComponent("dv_ios_exp_\(UUID().uuidString).\(ext)")
        try? FileManager.default.removeItem(at: outURL)

        session.outputURL = outURL
        session.outputFileType = session.supportedFileTypes.contains(fileType)
            ? fileType
            : (session.supportedFileTypes.first ?? fileType)
        session.shouldOptimizeForNetworkUse = true

        return try await withCheckedThrowingContinuation { cont in
            session.exportAsynchronously {
                switch session.status {
                case .completed:
                    let attrs = try? FileManager.default.attributesOfItem(atPath: outURL.path)
                    let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
                    if sz > 0 {
                        cont.resume(returning: outURL)
                    } else {
                        try? FileManager.default.removeItem(at: outURL)
                        cont.resume(throwing: MediaSaverError.exportFailed("Exported file was empty"))
                    }
                case .failed, .cancelled:
                    try? FileManager.default.removeItem(at: outURL)
                    cont.resume(throwing: session.error ?? MediaSaverError.exportFailed("Video export failed"))
                default:
                    try? FileManager.default.removeItem(at: outURL)
                    cont.resume(throwing: MediaSaverError.exportFailed("Unexpected export status"))
                }
            }
        }
    }

    private static func downloadCompanionIosMp4(host: SavedHostIOS, remotePath: String, filename: String) async -> URL? {
        let stem = (sanitizeFilename(filename) as NSString).deletingPathExtension

        // 1. Try dedicated /api/stream/ios-mp4 (v1.5.11+ companion: non-fragmented faststart MP4)
        if let direct = await fetchTranscodedMp4(
            host: host,
            route: "/api/stream/ios-mp4",
            query: [URLQueryItem(name: "path", value: remotePath)],
            stem: stem
        ) {
            return direct
        }

        // 2. Fallback to /api/stream/playable?forceTranscode=1 (exists on v1.5.8+ companions, returns fragmented MP4)
        if let frag = await fetchTranscodedMp4(
            host: host,
            route: "/api/stream/playable",
            query: [URLQueryItem(name: "path", value: remotePath), URLQueryItem(name: "forceTranscode", value: "1")],
            stem: stem
        ) {
            if UIVideoAtPathIsCompatibleWithSavedPhotosAlbum(frag.path) {
                return frag
            }
            if let remuxed = try? await exportWithAVFoundation(
                sourceURL: frag,
                preset: AVAssetExportPresetPassthrough,
                fileType: .mp4
            ) {
                try? FileManager.default.removeItem(at: frag)
                return remuxed
            }
            return frag
        }
        return nil
    }

    private static func fetchTranscodedMp4(
        host: SavedHostIOS,
        route: String,
        query: [URLQueryItem],
        stem: String
    ) async -> URL? {
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = host.ip
        comps.port = host.port
        comps.path = route
        comps.queryItems = query
        guard let url = comps.url else { return nil }
        var req = URLRequest(url: url)
        req.timeoutInterval = 600
        req.setValue(host.token, forHTTPHeaderField: "X-DeckVault-Token")
        guard let (tmpURL, resp) = try? await URLSession.shared.download(for: req),
              (resp as? HTTPURLResponse)?.statusCode == 200 else {
            return nil
        }
        let dest = FileManager.default.temporaryDirectory.appendingPathComponent("dv_cmp_\(UUID().uuidString)_\(stem).mp4")
        try? FileManager.default.removeItem(at: dest)
        do {
            try FileManager.default.moveItem(at: tmpURL, to: dest)
            let attrs = try? FileManager.default.attributesOfItem(atPath: dest.path)
            let sz = (attrs?[.size] as? NSNumber)?.int64Value ?? 0
            if sz > 0 {
                return dest
            }
            try? FileManager.default.removeItem(at: dest)
            return nil
        } catch {
            try? FileManager.default.removeItem(at: tmpURL)
            return nil
        }
    }

    private static func convertLocalFileViaPcOffload(
        localURL: URL,
        filename: String,
        pcHost: SavedHostIOS
    ) async -> URL? {
        let stageId = "iosconv_\(UUID().uuidString.prefix(8))"
        var comps = URLComponents()
        comps.scheme = "http"
        comps.host = pcHost.ip
        comps.port = pcHost.port
        comps.path = "/api/offload/stage"
        comps.queryItems = [
            URLQueryItem(name: "stageId", value: stageId),
            URLQueryItem(name: "name", value: sanitizeFilename(filename))
        ]
        guard let stageURL = comps.url else { return nil }
        var upReq = URLRequest(url: stageURL)
        upReq.httpMethod = "POST"
        upReq.timeoutInterval = 600
        upReq.setValue(pcHost.token, forHTTPHeaderField: "X-DeckVault-Token")
        upReq.setValue("application/octet-stream", forHTTPHeaderField: "Content-Type")

        guard let (stageData, stageResp) = try? await URLSession.shared.upload(for: upReq, fromFile: localURL),
              (stageResp as? HTTPURLResponse)?.statusCode == 200,
              let obj = try? JSONSerialization.jsonObject(with: stageData) as? [String: Any],
              let stagedPath = obj["path"] as? String, !stagedPath.isEmpty else {
            return nil
        }

        defer {
            Task.detached {
                var cleanComps = URLComponents()
                cleanComps.scheme = "http"
                cleanComps.host = pcHost.ip
                cleanComps.port = pcHost.port
                cleanComps.path = "/api/offload/cleanup"
                if let cleanURL = cleanComps.url {
                    var cReq = URLRequest(url: cleanURL)
                    cReq.httpMethod = "POST"
                    cReq.timeoutInterval = 10
                    cReq.setValue(pcHost.token, forHTTPHeaderField: "X-DeckVault-Token")
                    cReq.setValue("application/json", forHTTPHeaderField: "Content-Type")
                    cReq.httpBody = try? JSONSerialization.data(withJSONObject: ["stageId": stageId])
                    _ = try? await URLSession.shared.data(for: cReq)
                }
            }
        }

        return await downloadCompanionIosMp4(host: pcHost, remotePath: stagedPath, filename: filename)
    }

    private static func uniqueURL(in dir: URL, filename: String) -> URL {
        let base = dir.appendingPathComponent(filename)
        if !FileManager.default.fileExists(atPath: base.path) {
            return base
        }
        let stem = (filename as NSString).deletingPathExtension
        let ext = (filename as NSString).pathExtension
        for idx in 1...999 {
            let candidateName = ext.isEmpty ? "\(stem) (\(idx))" : "\(stem) (\(idx)).\(ext)"
            let candidate = dir.appendingPathComponent(candidateName)
            if !FileManager.default.fileExists(atPath: candidate.path) {
                return candidate
            }
        }
        return dir.appendingPathComponent("\(UUID().uuidString)_\(filename)")
    }
}
