import Darwin
import Foundation

enum LanDiscoveryIOS {
    static let discoveryPort: UInt16 = 48721
    static let httpPort: Int = 48720
    static let discoveryMagic = "DECKVAULT_DISCOVER_V1"

    static func discover(timeoutSeconds: TimeInterval = 1.6) async -> [DiscoveredDeviceIOS] {
        let localIPs = DeckVaultPeerServer.localIPv4Addresses()
        let subnetPrefixes: [String] = Array(Set(localIPs.compactMap { ip -> String? in
            let parts = ip.split(separator: ".")
            guard parts.count == 4 else { return nil }
            return "\(parts[0]).\(parts[1]).\(parts[2])"
        }))

        async let udpDevices = udpBroadcastDiscover(prefixes: subnetPrefixes, timeoutSeconds: timeoutSeconds)
        async let httpDevices = httpSubnetSweep(prefixes: subnetPrefixes, localIPs: Set(localIPs))

        let (uList, hList) = await (udpDevices, httpDevices)
        var merged: [String: DiscoveredDeviceIOS] = [:]
        for d in hList {
            merged[d.hostId] = d
        }
        for d in uList {
            if let existing = merged[d.hostId] {
                var ips = existing.ips
                for ip in d.ips where !ips.contains(ip) {
                    ips.append(ip)
                }
                merged[d.hostId] = DiscoveredDeviceIOS(
                    hostId: d.hostId,
                    deviceName: d.deviceName,
                    os: d.os,
                    port: d.port,
                    ips: ips,
                    freeBytes: max(d.freeBytes, existing.freeBytes)
                )
            } else {
                merged[d.hostId] = d
            }
        }
        return Array(merged.values).sorted { $0.deviceName.localizedCaseInsensitiveCompare($1.deviceName) == .orderedAscending }
    }

    static func resolveHostIPs(hostId: String, timeoutSeconds: TimeInterval = 1.0) async -> [String] {
        guard !hostId.isEmpty else { return [] }
        let localIPs = DeckVaultPeerServer.localIPv4Addresses()
        let subnetPrefixes: [String] = Array(Set(localIPs.compactMap { ip -> String? in
            let parts = ip.split(separator: ".")
            guard parts.count == 4 else { return nil }
            return "\(parts[0]).\(parts[1]).\(parts[2])"
        }))
        let found = await udpBroadcastDiscover(prefixes: subnetPrefixes, timeoutSeconds: timeoutSeconds)
        if let ips = found.first(where: { $0.hostId == hostId })?.ips, !ips.isEmpty {
            return ips
        }
        let swept = await httpSubnetSweep(prefixes: subnetPrefixes, localIPs: Set(localIPs))
        return swept.first(where: { $0.hostId == hostId })?.ips ?? []
    }

    private static func udpBroadcastDiscover(prefixes: [String], timeoutSeconds: TimeInterval) async -> [DiscoveredDeviceIOS] {
        await Task.detached(priority: .userInitiated) {
            var found: [String: DiscoveredDeviceIOS] = [:]

            let sock = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)
            guard sock >= 0 else { return [] }
            defer { close(sock) }

            var broadcast: Int32 = 1
            setsockopt(sock, SOL_SOCKET, SO_BROADCAST, &broadcast, socklen_t(MemoryLayout<Int32>.size))

            var tv = timeval(tv_sec: 0, tv_usec: 280_000)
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

            var targets = ["255.255.255.255"]
            for p in prefixes {
                targets.append("\(p).255")
            }

            let payload = Array(discoveryMagic.utf8)
            for tgt in targets {
                var targetAddr = sockaddr_in()
                targetAddr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
                targetAddr.sin_family = sa_family_t(AF_INET)
                targetAddr.sin_port = discoveryPort.bigEndian
                targetAddr.sin_addr.s_addr = inet_addr(tgt)
                _ = payload.withUnsafeBytes { rawBuf in
                    withUnsafePointer(to: &targetAddr) {
                        $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                            sendto(sock, rawBuf.baseAddress, rawBuf.count, 0, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
                        }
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

                found[hostId] = DiscoveredDeviceIOS(
                    hostId: hostId,
                    deviceName: (obj["deviceName"] as? String) ?? "DeckVault Device",
                    os: (obj["os"] as? String) ?? "Device",
                    port: (obj["port"] as? Int) ?? httpPort,
                    ips: ips,
                    freeBytes: (obj["freeBytes"] as? NSNumber)?.int64Value ?? 0
                )
            }

            return Array(found.values)
        }.value
    }

    private static func httpSubnetSweep(prefixes: [String], localIPs: Set<String>) async -> [DiscoveredDeviceIOS] {
        guard let prefix = prefixes.first else { return [] }
        let candidates = (1...254).map { "\(prefix).\($0)" }.filter { !localIPs.contains($0) }

        let config = URLSessionConfiguration.ephemeral
        config.timeoutIntervalForRequest = 0.65
        config.timeoutIntervalForResource = 0.85
        let session = URLSession(configuration: config)

        return await withTaskGroup(of: DiscoveredDeviceIOS?.self) { group in
            var results: [String: DiscoveredDeviceIOS] = [:]
            var idx = 0
            let maxConcurrent = 32

            func enqueueNext() {
                guard idx < candidates.count else { return }
                let ip = candidates[idx]
                idx += 1
                group.addTask {
                    await pingHost(session: session, ip: ip, port: httpPort)
                }
            }

            for _ in 0..<min(maxConcurrent, candidates.count) {
                enqueueNext()
            }

            while let dev = await group.next() {
                if let dev = dev {
                    results[dev.hostId] = dev
                }
                enqueueNext()
            }
            return Array(results.values)
        }
    }

    private static func pingHost(session: URLSession, ip: String, port: Int) async -> DiscoveredDeviceIOS? {
        guard let url = URL(string: "http://\(ip):\(port)/api/ping") else { return nil }
        var req = URLRequest(url: url)
        req.timeoutInterval = 0.65
        guard let (data, resp) = try? await session.data(for: req),
              (resp as? HTTPURLResponse)?.statusCode == 200,
              let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              (obj["service"] as? String) == "DeckVault",
              let hostId = obj["hostId"] as? String,
              !hostId.isEmpty else { return nil }
        return DiscoveredDeviceIOS(
            hostId: hostId,
            deviceName: (obj["deviceName"] as? String) ?? ip,
            os: (obj["os"] as? String) ?? "Device",
            port: port,
            ips: [ip],
            freeBytes: 0
        )
    }
}
