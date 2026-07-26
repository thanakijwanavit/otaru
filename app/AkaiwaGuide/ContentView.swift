import SwiftUI
import MapKit

// MARK: - App entry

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
                .tabItem { Label("Guide", systemImage: "mountain.2") }
            RouteIndexView()
                .tabItem { Label("Routes", systemImage: "list.bullet") }
            CragMapView()
                .tabItem { Label("Map", systemImage: "map") }
            SafetyView()
                .tabItem { Label("Safety", systemImage: "exclamationmark.triangle") }
        }
        .tint(Color(hex: "#06272E"))
    }
}

// MARK: - Zones

struct AreaView: View {
    @EnvironmentObject var store: GuideStore

    var body: some View {
        NavigationStack {
            List {
                ForEach(store.allZones) { zone in
                    NavigationLink(destination: ZoneView(zone: zone)) {
                        HStack(spacing: 12) {
                            RoundedRectangle(cornerRadius: 2)
                                .fill(zone.uiColor)
                                .frame(width: 5, height: 42)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(zone.name).font(.headline)
                                Text(zone.nameJa).font(.subheadline).foregroundStyle(.secondary)
                                Text("\(zone.crags.count) crags · \(zone.routeCount) routes")
                                    .font(.caption).foregroundStyle(.tertiary)
                            }
                        }
                        .padding(.vertical, 3)
                    }
                }
            }
            .navigationTitle("Akaiwa 赤岩")
        }
    }
}

struct ZoneView: View {
    let zone: Zone

    var body: some View {
        List {
            ForEach(zone.crags) { crag in
                NavigationLink(destination: CragView(crag: crag, zone: zone)) {
                    VStack(alignment: .leading, spacing: 2) {
                        HStack(spacing: 6) {
                            Text(crag.name).font(.headline)
                            Text(crag.nameJa).font(.caption).foregroundStyle(.secondary)
                        }
                        Text(crag.protectionSummary)
                            .font(.caption).foregroundStyle(.tertiary)
                    }
                    .padding(.vertical, 2)
                }
            }
        }
        .navigationTitle(zone.name)
        .navigationBarTitleDisplayMode(.inline)
    }
}

// MARK: - Crag and routes

struct CragView: View {
    let crag: Crag
    let zone: Zone
    @State private var selected: String?

    var body: some View {
        List {
            if let c = crag.coordinate {
                Section {
                    Button {
                        let item = MKMapItem(placemark: .init(
                            coordinate: .init(latitude: c.lat, longitude: c.lon)))
                        item.name = crag.name
                        item.openInMaps()
                    } label: {
                        Label(crag.isApproximate ? "Directions (approximate pin)" : "Directions",
                              systemImage: "location.fill")
                    }
                    if crag.isApproximate {
                        Text("The guidebook has no coordinates. This pin is the nearest verified reference point — follow the approach description for the last stretch.")
                            .font(.caption).foregroundStyle(.secondary)
                    }
                }
            }
            Section("Routes") {
                ForEach(crag.routes) { r in
                    RouteRow(route: r, expanded: selected == r.id)
                        .contentShape(Rectangle())
                        .onTapGesture {
                            withAnimation(.easeOut(duration: 0.15)) {
                                selected = (selected == r.id) ? nil : r.id
                            }
                        }
                }
            }
        }
        .navigationTitle(crag.name)
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct RouteRow: View {
    let route: Route
    var expanded: Bool = false
    var subtitle: String? = nil

    var body: some View {
        HStack(alignment: .top, spacing: 10) {
            Rectangle().fill(route.proColor).frame(width: 3)
            VStack(alignment: .leading, spacing: 3) {
                HStack(spacing: 6) {
                    Text(route.n).font(.system(.caption, design: .monospaced))
                        .foregroundStyle(.secondary)
                    Text(route.name).font(.headline)
                    if route.stars > 0 {
                        Text(route.starText).font(.caption2).foregroundStyle(Color(hex: "#8C3A22"))
                    }
                }
                if !route.nameJa.isEmpty {
                    Text(route.nameJa).font(.caption).foregroundStyle(.secondary)
                }
                HStack(spacing: 8) {
                    Text(route.grade).font(.system(.subheadline, design: .monospaced)).bold()
                    if !route.orig.isEmpty {
                        Text(route.orig).font(.caption2).foregroundStyle(.tertiary)
                    }
                    Text(route.proLabel)
                        .font(.system(size: 9, weight: .medium, design: .monospaced))
                        .padding(.horizontal, 5).padding(.vertical, 1)
                        .background(route.proColor).foregroundStyle(.white)
                        .clipShape(RoundedRectangle(cornerRadius: 2))
                    if !route.length.isEmpty {
                        Text(route.length).font(.caption2).foregroundStyle(.secondary)
                    }
                }
                if let s = subtitle {
                    Text(s).font(.caption2).foregroundStyle(.tertiary)
                }
                if expanded && !route.note.isEmpty {
                    Text(route.note).font(.callout).foregroundStyle(.secondary)
                        .padding(.top, 2)
                }
            }
        }
        .padding(.vertical, 3)
    }
}

// MARK: - Searchable index

struct RouteIndexView: View {
    @EnvironmentObject var store: GuideStore
    private let filters = ["sport", "trad", "mixed", "toprope", "boulder"]

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 7) {
                        ForEach(filters, id: \.self) { f in
                            let on = store.proFilter == f
                            Button {
                                store.proFilter = on ? nil : f
                            } label: {
                                Text(f.capitalized)
                                    .font(.system(size: 12, design: .monospaced))
                                    .padding(.horizontal, 11).padding(.vertical, 6)
                                    .background(on ? Color(hex: "#C8202A") : Color(.secondarySystemBackground))
                                    .foregroundStyle(on ? .white : .primary)
                                    .clipShape(Capsule())
                            }
                        }
                    }
                    .padding(.horizontal).padding(.vertical, 8)
                }
                List(store.results, id: \.route.id) { item in
                    RouteRow(route: item.route,
                             subtitle: "\(item.crag.name) · \(item.zone.name)")
                }
                .listStyle(.plain)
            }
            .searchable(text: $store.query, prompt: "Route, 日本語 name, or grade")
            .navigationTitle("\(store.results.count) routes")
        }
    }
}

// MARK: - Map

struct CragMapView: View {
    @EnvironmentObject var store: GuideStore

    private var pins: [(crag: Crag, zone: Zone, lat: Double, lon: Double)] {
        store.allZones.flatMap { z in
            z.crags.compactMap { c in
                guard let co = c.coordinate else { return nil }
                return (crag: c, zone: z, lat: co.lat, lon: co.lon)
            }
        }
    }

    var body: some View {
        NavigationStack {
            Map {
                ForEach(pins, id: \.crag.id) { p in
                    Annotation(p.crag.name,
                               coordinate: .init(latitude: p.lat, longitude: p.lon)) {
                        Circle()
                            .fill(p.zone.uiColor)
                            .stroke(.white, lineWidth: 2)
                            .frame(width: 14, height: 14)
                    }
                }
            }
            .navigationTitle("Crags")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

// MARK: - Safety

struct SafetyView: View {
    var body: some View {
        NavigationStack {
            List {
                Section("Before you climb") {
                    Label("Much fixed protection is 40–60 year old rusted iron. Carry cams and nuts on everything, including routes that look bolted.", systemImage: "wrench.and.screwdriver")
                    Label("Several walls are actively collapsing: Crystal Face, Kannon Route, Gakkari crest, Fudō A-Face, the Central Band.", systemImage: "exclamationmark.triangle.fill")
                    Label("The guidebook records seven fatalities. Helmets are mandatory.", systemImage: "cross.case")
                }
                Section("Hazards") {
                    Label("Urushi (poison oak) is strong between Table Ridge and the East Big Wall.", systemImage: "leaf")
                    Label("Crows open pack zips. Hang food in a tree.", systemImage: "bird")
                    Label("No water and no bins anywhere. Carry everything in and out.", systemImage: "drop")
                }
                Section("Source") {
                    Text("Translated from the Akaiwa Climbing Guidebook (2014), published by the Akaiwa Guidebook Council, rep. Atsuhiko Tonohira. Released freely by the Council; copyright is not waived.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
            }
            .navigationTitle("Safety")
        }
    }
}
