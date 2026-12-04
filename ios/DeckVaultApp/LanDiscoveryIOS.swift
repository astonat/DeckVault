import Darwin
import Foundation

enum LanDiscoveryIOS {
    static let discoveryPort: UInt16 = 48721
    static let discoveryMagic = "DECKVAULT_DISCOVER_V1"

    static func discover(timeoutSeconds: TimeInterval = 1.6) async -> [DiscoveredDeviceIOS] {
        await Task.detached(priority: .userInitiated) {
            var found: [String: DiscoveredDeviceIOS] = [:]

            let sock = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
            guard sock >= 0 else { return [] }
            defer { close(sock) }

            var broadcast: Int32 = 1
            setsockopt(sock, SOL_SOCKET, SO_BROADCAST, &broadcast, socklen_t(MemoryLayout<Int32>.size))

            var tv = timeval(tv_sec: 0, tv_usec: 300_000)
            setsockopt(sock, SOL_SOCKET, SO_RCVTIMEO, &tv, socklen_t(MemoryLayout<timeval>.size))

            var bindAddr = sockaddr_in()
            bindAddr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
            bindAddr.sin_family = sa_family_t(AF_INET)
            bindAddr.sin_port = 0
            bindAddr.sin_addr = in_addr(s_addr: INADDR_ANY)
            _ = withUnsafePointer(to: &bindAddr) {
                $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                    bind(sock, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
                }
            }

            var targetAddr = sockaddr_in()
            targetAddr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
            targetAddr.sin_family = sa_family_t(AF_INET)
            targetAddr.sin_port = discoveryPort.bigEndian
            targetAddr.sin_addr = in_addr(s_addr: INADDR_BROADCAST)

            let payload = Array(discoveryMagic.utf8)
            _ = payload.withUnsafeBytes { rawBuf in
                withUnsafePointer(to: &targetAddr) {
                    $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                        sendto(sock, rawBuf.baseAddress, rawBuf.count, 0, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
                    }
                }
            }

            let deadline = Date().addingTimeInterval(timeoutSeconds)
            var buffer = [UInt8](repeating: 0, count: 4096)

            while Date() < deadline {
                var senderAddr = sockaddr_in()
                var senderLen = socklen_t(MemoryLayout<sockaddr_in>.size)
                let bytesRead = withUnsafeMutablePointer(to: &senderAddr) {
                    $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                        recvfrom(sock, &buffer, buffer.count, 0, $0, &senderLen)
                    }
                }
                if bytesRead <= 0 { continue }

                let data = Data(bytes: buffer, count: bytesRead)
                guard let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                      (obj["service"] as? String) == "DeckVault",
                      let hostId = obj["hostId"] as? String,
                      !hostId.isEmpty else { continue }

                var senderIPBuf = [CChar](repeating: 0, count: Int(INET_ADDRSTRLEN))
                var addrCopy = senderAddr.sin_addr
                inet_ntop(AF_INET, &addrCopy, &senderIPBuf, socklen_t(INET_ADDRSTRLEN))
                let senderIP = String(cString: senderIPBuf)

                var ips = (obj["ips"] as? [String]) ?? []
                if !senderIP.isEmpty && !ips.contains(senderIP) {
                    ips.insert(senderIP, at: 0)
                }

                let device = DiscoveredDeviceIOS(
                    hostId: hostId,
                    deviceName: (obj["deviceName"] as? String) ?? "DeckVault Device",
                    os: (obj["os"] as? String) ?? "Device",
                    port: (obj["port"] as? Int) ?? 48720,
                    ips: ips,
                    freeBytes: (obj["freeBytes"] as? NSNumber)?.int64Value ?? 0
                )
                found[hostId] = device
            }

            return Array(found.values).sorted { $0.deviceName.localizedCaseInsensitiveCompare($1.deviceName) == .orderedAscending }
        }.value
    }
}
