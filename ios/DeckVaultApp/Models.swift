import Foundation
import SwiftUI
import UniformTypeIdentifiers

struct SavedHostIOS: Codable, Identifiable, Hashable {
    static let localDeviceId = "local_ios_device"

    var id: String { hostId }
    let hostId: String
    var name: String
    var ip: String
    var port: Int
    var token: String
    var os: String
    var ffmpeg: Bool
    var alternateIps: [String]

    var isLocalDevice: Bool { hostId == Self.localDeviceId }

    var deviceSymbolName: String {
        let o = os.lowercased()
        let n = name.lowercased()
        if isLocalDevice || o.contains("ios") || n.contains("iphone") {
            return n.contains("ipad") ? "ipad" : "iphone"
        }
        if o.contains("android") {
            return (n.contains("tab") || n.contains("pad") || n.contains("ultra")) ? "ipad.landscape" : "smartphone"
        }
        if n.contains("laptop") || n.contains("book") {
            return "laptopcomputer"
        }
        return "desktopcomputer"
    }

    init(
        hostId: String,
        name: String,
        ip: String,
        port: Int,
        token: String,
        os: String,
        ffmpeg: Bool = false,
        alternateIps: [String] = []
    ) {
        self.hostId = hostId
        self.name = name
        self.ip = ip
        self.port = port
        self.token = token
        self.os = os
        self.ffmpeg = ffmpeg
        self.alternateIps = alternateIps
    }

    static func localDevice(name: String) -> SavedHostIOS {
        SavedHostIOS(
            hostId: localDeviceId,
            name: name.isEmpty ? "This iPhone" : name,
            ip: "127.0.0.1",
            port: 48720,
            token: "local_direct",
            os: "iOS",
            ffmpeg: false
        )
    }

    func candidateIps() -> [String] {
        var seen = Set<String>()
        var out: [String] = []
        for raw in ([ip] + alternateIps) where !raw.isEmpty && raw != "127.0.0.1" {
            if seen.insert(raw).inserted {
                out.append(raw)
            }
        }
        return out
    }

    func withPrimaryIp(_ newIp: String, extraIps: [String] = []) -> SavedHostIOS {
        var seen = Set<String>()
        var merged: [String] = []
        for raw in ([newIp] + extraIps + [ip] + alternateIps) where !raw.isEmpty && raw != "127.0.0.1" {
            if seen.insert(raw).inserted {
                merged.append(raw)
            }
        }
        var copy = self
        copy.ip = merged.first ?? ip
        copy.alternateIps = Array(merged.dropFirst())
        return copy
    }

    enum CodingKeys: String, CodingKey {
        case hostId, name, ip, port, token, os, ffmpeg, alternateIps
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        hostId = try c.decode(String.self, forKey: .hostId)
        name = try c.decodeIfPresent(String.self, forKey: .name) ?? "Device"
        ip = try c.decode(String.self, forKey: .ip)
        port = try c.decodeIfPresent(Int.self, forKey: .port) ?? 48720
        token = try c.decode(String.self, forKey: .token)
        os = try c.decodeIfPresent(String.self, forKey: .os) ?? "Device"
        ffmpeg = try c.decodeIfPresent(Bool.self, forKey: .ffmpeg) ?? false
        alternateIps = try c.decodeIfPresent([String].self, forKey: .alternateIps) ?? []
    }
}

struct DiscoveredDeviceIOS: Identifiable, Hashable {
    var id: String { hostId }
    let hostId: String
    let deviceName: String
    let os: String
    let port: Int
    let ips: [String]
    let freeBytes: Int64

    var primaryIP: String { ips.first ?? "" }
}

struct DriveInfoIOS: Codable, Identifiable, Hashable {
    var id: String { path }
    let name: String
    let path: String
    let totalBytes: Int64
    let usedBytes: Int64
    let freeBytes: Int64
    let indexedSizeBytes: Int64
    let fileCount: Int
    let mediaCount: Int

    enum CodingKeys: String, CodingKey {
        case name, path, totalBytes, usedBytes, freeBytes, indexedSizeBytes, fileCount, mediaCount
    }

    init(
        name: String,
        path: String,
        totalBytes: Int64,
        usedBytes: Int64,
        freeBytes: Int64,
        indexedSizeBytes: Int64 = -1,
        fileCount: Int = -1,
        mediaCount: Int = -1
    ) {
        self.name = name
        self.path = path
        self.totalBytes = totalBytes
        self.usedBytes = usedBytes
        self.freeBytes = freeBytes
        self.indexedSizeBytes = indexedSizeBytes
        self.fileCount = fileCount
        self.mediaCount = mediaCount
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        name = try c.decodeIfPresent(String.self, forKey: .name) ?? "Drive"
        path = try c.decode(String.self, forKey: .path)
        totalBytes = try c.decodeIfPresent(Int64.self, forKey: .totalBytes) ?? 0
        usedBytes = try c.decodeIfPresent(Int64.self, forKey: .usedBytes) ?? 0
        freeBytes = try c.decodeIfPresent(Int64.self, forKey: .freeBytes) ?? 0
        indexedSizeBytes = try c.decodeIfPresent(Int64.self, forKey: .indexedSizeBytes) ?? -1
        fileCount = try c.decodeIfPresent(Int.self, forKey: .fileCount) ?? -1
        mediaCount = try c.decodeIfPresent(Int.self, forKey: .mediaCount) ?? -1
    }
}

struct QuickFolderIOS: Codable, Identifiable, Hashable {
    var id: String { path }
    let name: String
    let path: String
}

struct FolderItemIOS: Codable, Identifiable, Hashable {
    var id: String { path }
    let name: String
    let path: String
    let sizeBytes: Int64
    let modifiedMs: Int64
    let percentOfParent: Double
    let fileCount: Int
    let mediaCount: Int
    let hasSubfolders: Bool

    init(
        name: String,
        path: String,
        sizeBytes: Int64,
        modifiedMs: Int64,
        percentOfParent: Double,
        fileCount: Int,
        mediaCount: Int,
        hasSubfolders: Bool
    ) {
        self.name = name
        self.path = path
        self.sizeBytes = sizeBytes
        self.modifiedMs = modifiedMs
        self.percentOfParent = percentOfParent
        self.fileCount = fileCount
        self.mediaCount = mediaCount
        self.hasSubfolders = hasSubfolders
    }

    enum CodingKeys: String, CodingKey {
        case name, path, sizeBytes, modifiedMs, percentOfParent, fileCount, mediaCount, hasSubfolders
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        name = try c.decodeIfPresent(String.self, forKey: .name) ?? "Folder"
        path = try c.decode(String.self, forKey: .path)
        sizeBytes = try c.decodeIfPresent(Int64.self, forKey: .sizeBytes) ?? -1
        modifiedMs = try c.decodeIfPresent(Int64.self, forKey: .modifiedMs) ?? 0
        percentOfParent = try c.decodeIfPresent(Double.self, forKey: .percentOfParent) ?? 0
        fileCount = try c.decodeIfPresent(Int.self, forKey: .fileCount) ?? -1
        mediaCount = try c.decodeIfPresent(Int.self, forKey: .mediaCount) ?? -1
        hasSubfolders = try c.decodeIfPresent(Bool.self, forKey: .hasSubfolders) ?? true
    }
}

struct VideoMetaIOS: Codable, Hashable {
    let durationMs: Int64
    let width: Int
    let height: Int
    let fps: Double
    let videoCodec: String
    let audioCodec: String
    let bitrate: Int64

    init(
        durationMs: Int64,
        width: Int,
        height: Int,
        fps: Double = 0,
        videoCodec: String = "",
        audioCodec: String = "",
        bitrate: Int64 = 0
    ) {
        self.durationMs = durationMs
        self.width = width
        self.height = height
        self.fps = fps
        self.videoCodec = videoCodec
        self.audioCodec = audioCodec
        self.bitrate = bitrate
    }

    enum CodingKeys: String, CodingKey {
        case durationMs, width, height, fps, videoCodec, audioCodec, bitrate
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        durationMs = try c.decodeIfPresent(Int64.self, forKey: .durationMs) ?? 0
        width = try c.decodeIfPresent(Int.self, forKey: .width) ?? 0
        height = try c.decodeIfPresent(Int.self, forKey: .height) ?? 0
        fps = try c.decodeIfPresent(Double.self, forKey: .fps) ?? 0
        videoCodec = try c.decodeIfPresent(String.self, forKey: .videoCodec) ?? ""
        audioCodec = try c.decodeIfPresent(String.self, forKey: .audioCodec) ?? ""
        bitrate = try c.decodeIfPresent(Int64.self, forKey: .bitrate) ?? 0
    }
}

struct FileItemIOS: Codable, Identifiable, Hashable {
    var id: String { path }
    let name: String
    let path: String
    let sizeBytes: Int64
    let modifiedMs: Int64
    let mediaType: String
    let `extension`: String
    let meta: VideoMetaIOS?

    var isVideo: Bool { mediaType == "video" }
    var isImage: Bool { mediaType == "image" }
    var isAudio: Bool { mediaType == "audio" }
    var isPdf: Bool { `extension`.trimmingCharacters(in: CharacterSet(charactersIn: ".")).lowercased() == "pdf" }
    var isText: Bool {
        let clean = `extension`.trimmingCharacters(in: CharacterSet(charactersIn: ".")).lowercased()
        return Self.textExtensions.contains(clean)
    }

    var resolutionLabel: String {
        guard let m = meta else { return "" }
        return DeckVaultFormatters.formatResolution(width: m.width, height: m.height)
    }

    private static let textExtensions: Set<String> = [
        "txt", "md", "markdown", "json", "xml", "csv", "tsv", "log",
        "py", "kt", "kts", "java", "js", "ts", "tsx", "jsx", "html", "htm",
        "css", "scss", "ini", "cfg", "conf", "yaml", "yml", "toml",
        "bat", "cmd", "ps1", "sh", "bash", "sql", "c", "cpp", "h", "hpp", "rs", "go", "swift"
    ]

    init(
        name: String,
        path: String,
        sizeBytes: Int64,
        modifiedMs: Int64,
        mediaType: String,
        extension: String,
        meta: VideoMetaIOS? = nil
    ) {
        self.name = name
        self.path = path
        self.sizeBytes = sizeBytes
        self.modifiedMs = modifiedMs
        self.mediaType = mediaType
        self.extension = `extension`
        self.meta = meta
    }

    enum CodingKeys: String, CodingKey {
        case name, path, sizeBytes, modifiedMs, mediaType
        case `extension` = "extension"
        case meta
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        name = try c.decodeIfPresent(String.self, forKey: .name) ?? "File"
        path = try c.decode(String.self, forKey: .path)
        sizeBytes = try c.decodeIfPresent(Int64.self, forKey: .sizeBytes) ?? 0
        modifiedMs = try c.decodeIfPresent(Int64.self, forKey: .modifiedMs) ?? 0
        mediaType = try c.decodeIfPresent(String.self, forKey: .mediaType) ?? "other"
        `extension` = try c.decodeIfPresent(String.self, forKey: .extension) ?? ""
        meta = try c.decodeIfPresent(VideoMetaIOS.self, forKey: .meta)
    }
}

struct RootsResponseIOS: Codable {
    let deviceName: String?
    let hostId: String?
    let os: String?
    let ffmpeg: Bool?
    let drives: [DriveInfoIOS]
    let quickFolders: [QuickFolderIOS]

    init(
        deviceName: String?,
        hostId: String?,
        os: String?,
        ffmpeg: Bool?,
        drives: [DriveInfoIOS],
        quickFolders: [QuickFolderIOS]
    ) {
        self.deviceName = deviceName
        self.hostId = hostId
        self.os = os
        self.ffmpeg = ffmpeg
        self.drives = drives
        self.quickFolders = quickFolders
    }

    enum CodingKeys: String, CodingKey {
        case deviceName, hostId, os, ffmpeg, drives, quickFolders
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        deviceName = try c.decodeIfPresent(String.self, forKey: .deviceName)
        hostId = try c.decodeIfPresent(String.self, forKey: .hostId)
        os = try c.decodeIfPresent(String.self, forKey: .os)
        ffmpeg = try c.decodeIfPresent(Bool.self, forKey: .ffmpeg)
        drives = try c.decodeIfPresent([DriveInfoIOS].self, forKey: .drives) ?? []
        quickFolders = try c.decodeIfPresent([QuickFolderIOS].self, forKey: .quickFolders) ?? []
    }
}

struct TreeResponseIOS: Codable {
    let path: String
    let sizeBytes: Int64
    let children: [FolderItemIOS]

    init(path: String, sizeBytes: Int64, children: [FolderItemIOS]) {
        self.path = path
        self.sizeBytes = sizeBytes
        self.children = children
    }

    enum CodingKeys: String, CodingKey {
        case path, sizeBytes, children
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        path = try c.decodeIfPresent(String.self, forKey: .path) ?? ""
        sizeBytes = try c.decodeIfPresent(Int64.self, forKey: .sizeBytes) ?? 0
        children = try c.decodeIfPresent([FolderItemIOS].self, forKey: .children) ?? []
    }
}

struct ListResponseIOS: Codable {
    let path: String
    let name: String
    let parentPath: String
    let totalSizeBytes: Int64
    let folders: [FolderItemIOS]
    let files: [FileItemIOS]

    init(
        path: String,
        name: String,
        parentPath: String,
        totalSizeBytes: Int64,
        folders: [FolderItemIOS],
        files: [FileItemIOS]
    ) {
        self.path = path
        self.name = name
        self.parentPath = parentPath
        self.totalSizeBytes = totalSizeBytes
        self.folders = folders
        self.files = files
    }

    enum CodingKeys: String, CodingKey {
        case path, name, parentPath, totalSizeBytes, folders, files
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        path = try c.decodeIfPresent(String.self, forKey: .path) ?? ""
        name = try c.decodeIfPresent(String.self, forKey: .name) ?? ""
        parentPath = try c.decodeIfPresent(String.self, forKey: .parentPath) ?? ""
        totalSizeBytes = try c.decodeIfPresent(Int64.self, forKey: .totalSizeBytes) ?? 0
        folders = try c.decodeIfPresent([FolderItemIOS].self, forKey: .folders) ?? []
        files = try c.decodeIfPresent([FileItemIOS].self, forKey: .files) ?? []
    }
}

struct LargestResponseIOS: Codable {
    let path: String?
    let files: [FileItemIOS]
}

struct SearchResponseIOS: Codable {
    let files: [FileItemIOS]
}

struct TransferResultItemIOS: Codable {
    let src: String?
    let dest: String?
    let sizeBytes: Int64?
}

struct TransferResponseIOS: Codable {
    let transferredCount: Int?
    let transferredBytes: Int64?
    let results: [TransferResultItemIOS]?
    let errors: [String]?
}

struct PairResponseIOS: Codable {
    let token: String
    let hostId: String?
    let deviceName: String?
    let os: String?
    let ffmpeg: Bool?
}

struct DriveSnapshotIOS: Identifiable {
    let id = UUID()
    let host: SavedHostIOS?
    let isLocalDevice: Bool
    let hostName: String
    let os: String
    let online: Bool
    let drives: [DriveInfoIOS]
    let quickFolders: [QuickFolderIOS]
    let error: String?
}

struct PickedMovieTransferable: Transferable {
    let url: URL

    static var transferRepresentation: some TransferRepresentation {
        FileRepresentation(contentType: .movie) { movie in
            SentTransferredFile(movie.url)
        } importing: { received in
            let ext = received.file.pathExtension.isEmpty ? "mov" : received.file.pathExtension
            let dest = FileManager.default.temporaryDirectory
                .appendingPathComponent("dv_pick_\(UUID().uuidString).\(ext)")
            if FileManager.default.fileExists(atPath: dest.path) {
                try? FileManager.default.removeItem(at: dest)
            }
            try FileManager.default.copyItem(at: received.file, to: dest)
            return Self(url: dest)
        }
    }
}

enum DeckVaultFormatters {
    private static let dateTimeFormatter: DateFormatter = {
        let df = DateFormatter()
        df.locale = Locale.current
        df.dateFormat = "M/d/yy h:mm a"
        return df
    }()

    static func formatBytes(_ bytes: Int64) -> String {
        if bytes < 0 { return "—" }
        return ByteCountFormatter.string(fromByteCount: bytes, countStyle: .file)
    }

    static func formatDateTime(_ ms: Int64) -> String {
        if ms <= 0 { return "—" }
        let date = Date(timeIntervalSince1970: TimeInterval(ms) / 1000.0)
        return dateTimeFormatter.string(from: date)
    }

    static func formatDuration(_ ms: Int64) -> String {
        if ms <= 0 { return "" }
        let totalSeconds = Int(ms / 1000)
        let h = totalSeconds / 3600
        let m = (totalSeconds % 3600) / 60
        let s = totalSeconds % 60
        if h > 0 {
            return String(format: "%d:%02d:%02d", h, m, s)
        }
        return String(format: "%d:%02d", m, s)
    }

    static func formatResolution(width: Int, height: Int) -> String {
        let h = min(width, height)
        if width <= 0 || height <= 0 { return "" }
        if max(width, height) >= 3800 || h >= 2100 { return "4K" }
        if h >= 1400 { return "1440p" }
        if h >= 1050 { return "1080p" }
        if h >= 700 { return "720p" }
        if h >= 460 { return "480p" }
        return "\(width)x\(height)"
    }
}

enum JobStatusIOS: String, Codable, Equatable {
    case queued
    case running
    case done
    case failed
    case cancelled

    var label: String {
        switch self {
        case .queued: return "Queued"
        case .running: return "Running"
        case .done: return "Done"
        case .failed: return "Failed"
        case .cancelled: return "Cancelled"
        }
    }

    var isActive: Bool {
        self == .queued || self == .running
    }
}

struct QueueJobItemIOS: Identifiable {
    let id: UUID
    let file: FileItemIOS
    let host: SavedHostIOS
    let forceConvert: Bool
    let kindLabel: String
    var status: JobStatusIOS
    var statusMessage: String
    var progress: Double?
    let createdAt: Date
    var completedAt: Date?
    var errorText: String?

    init(
        id: UUID = UUID(),
        file: FileItemIOS,
        host: SavedHostIOS,
        forceConvert: Bool,
        kindLabel: String,
        status: JobStatusIOS = .queued,
        statusMessage: String = "Waiting in queue...",
        progress: Double? = nil,
        createdAt: Date = Date(),
        completedAt: Date? = nil,
        errorText: String? = nil
    ) {
        self.id = id
        self.file = file
        self.host = host
        self.forceConvert = forceConvert
        self.kindLabel = kindLabel
        self.status = status
        self.statusMessage = statusMessage
        self.progress = progress
        self.createdAt = createdAt
        self.completedAt = completedAt
        self.errorText = errorText
    }
}
