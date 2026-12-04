import SwiftUI

@main
struct DeckVaultApp: App {
    @StateObject private var peerServer = DeckVaultPeerServer()
    @StateObject private var clientStore = DeckVaultClientStore()
    @StateObject private var prefs = DeckVaultPrefsIOS()

    var body: some Scene {
        WindowGroup {
            DeckVaultRootView(peerServer: peerServer, store: clientStore)
                .environmentObject(prefs)
                .tint(prefs.theme.primary)
                .preferredColorScheme(.dark)
                .onAppear {
                    clientStore.attach(peerServer: peerServer, prefs: prefs)
                    peerServer.start()
                    clientStore.loadSavedHosts()
                    UIApplication.shared.isIdleTimerDisabled = prefs.keepAwake
                }
        }
    }
}
