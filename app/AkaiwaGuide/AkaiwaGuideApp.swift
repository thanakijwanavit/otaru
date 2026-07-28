import SwiftUI

@main
struct AkaiwaGuideApp: App {
    @StateObject private var store = GuideStore()

    var body: some Scene {
        WindowGroup {
            RootView().environmentObject(store)
        }
    }
}

struct RootView: View {
    var body: some View {
        TabView {
            AreaView()
                .tabItem { Label("Guide", systemImage: "mountain.2.fill") }
            RouteIndexView()
                .tabItem { Label("Routes", systemImage: "list.bullet") }
            CragMapView()
                .tabItem { Label("Map", systemImage: "map.fill") }
            SafetyView()
                .tabItem { Label("Safety", systemImage: "exclamationmark.triangle.fill") }
        }
        .tint(Palette.brand)
    }
}
