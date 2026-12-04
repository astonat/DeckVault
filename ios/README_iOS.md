# DeckVault for iPhone / iPad

Apple requires macOS + Xcode to compile a native `.ipa` for iOS. DeckVault includes a GitHub Actions workflow (`.github/workflows/build-ios.yml`) that builds `DeckVault-iOS.ipa` in the cloud on `macos-15`, and you can push it directly to your iPhone from Windows using **Sideloadly**.

## 1. Push `DeckVault-iOS.ipa` to Your iPhone on Windows (Sideloadly)
1. Plug your iPhone into your Windows PC via USB and tap **Trust This Computer** on the iPhone.
2. Open **Sideloadly** (`%LOCALAPPDATA%\Sideloadly\sideloadly.exe`).
3. Drag & drop `C:\DeckVault\DeckVault-iOS.ipa` into Sideloadly.
4. Enter your Apple ID email and click **Start** (free Apple ID personal signing lasts 7 days, with automatic Wi-Fi refresh when Sideloadly is open).
5. On your iPhone, go to **Settings → General → VPN & Device Management**, tap your Apple ID profile, and tap **Trust**.
6. Launch **DeckVault** on your iPhone, allow **Local Network** and **Photos** permissions, and tap `+` to scan Wi-Fi and pair with your PC or Android devices.

## 2. Zero-Install iPhone Safari Web Companion (Alternative)
Every Windows PC running `DeckVault.exe` and every Android device running DeckVault also hosts a mobile Web Companion on port `48720` (`http://<PC-LAN-IP>:48720/`).

## 3. Native iOS Source (`C:\DeckVault\ios\DeckVaultApp`)
- `DeckVaultApp.swift` — SwiftUI app entry point
- `Models.swift` — Codable API models, formatters, and movie transferable
- `LanDiscoveryIOS.swift` — UDP `:48721` LAN device discovery
- `DeckVaultPeerServer.swift` — TCP `:48720` + UDP `:48721` peer server (`/Photos Library` + `/Files Documents`)
- `DeckVaultClientStore.swift` — Multi-host client, folder/tree sort, uploads, streaming, and downloads
- `DeckVaultBrowserView.swift` — OLED dark SwiftUI browser, All Drives dashboard, and iPhone Server tab
- `project.yml` — XcodeGen project definition (iOS 16.0+)
