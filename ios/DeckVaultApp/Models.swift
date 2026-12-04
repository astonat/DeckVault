import Foundation
import SwiftUI
import UniformTypeIdentifiers

struct SavedHostIOS: Codable, Identifiable, Hashable {
    var id: String { hostId }
    let hostId: String
    var name: String
    var ip: String
    var port: Int
    var token: String
    var os: String
    var ffmpeg: Bool

    init(hostId: String, name: String, ip: String, port: Int, token: String, os: String, ffmpeg: Bool = false) {
        self.hostId = hostId
        self.name = name
        self.ip = ip
        self.port = port
        self.token = token
        self.os = os
        self.ffmpeg = ffmpeg
    }

    enum CodingKeys: String, CodingKey {
        case hostId, name, ip, port, token, os, ffmpeg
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

    enum CodingKeys: String, CodingKey {
        case durationMs, width, height
    }

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        durationMs = try c.decodeIfPresent(Int64.self, forKey: .durationMs) ?? 0
        width = try c.decodeIfPresent(Int.self, forKey: .width) ?? 0
        height = try c.decodeIfPresent(Int.self, forKey: .height) ?? 0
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

struct PairResponseIOS: Codable {
    let token: String
    let hostId: String?
    let deviceName: String?
    let os: String?
    let ffmpeg: Bool?
}

struct DriveSnapshotIOS: Identifiable {
    let id = UUID()
    let hostName: String
    let os: String
    let drives: [DriveInfoIOS]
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
}
