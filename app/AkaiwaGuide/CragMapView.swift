import SwiftUI
import MapKit
import CoreLocation

/// Location is only ever drawn on this map. Nothing is stored and nothing is
/// transmitted — see PrivacyInfo.xcprivacy. GPS still fixes with no cell
/// signal, which is the situation at Akaiwa.
@MainActor
final class LocationPermission: NSObject, ObservableObject, CLLocationManagerDelegate {
    private let manager = CLLocationManager()
    @Published var status: CLAuthorizationStatus = .notDetermined

    override init() {
        super.init()
        manager.delegate = self
        status = manager.authorizationStatus
    }

    func request() {
        guard status == .notDetermined else { return }
        manager.requestWhenInUseAuthorization()
    }

    nonisolated func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        let new = manager.authorizationStatus
        Task { @MainActor in self.status = new }
    }
}

struct CragMapView: View {
    @EnvironmentObject var store: GuideStore
    @StateObject private var permission = LocationPermission()
    @State private var camera: MapCameraPosition = .automatic
    @State private var selection: String?
    @State private var satellite = true

    /// Framed from the crag coordinates themselves rather than a hardcoded
    /// box, so adding a crag — or a whole new area — reframes the map for free.
    private var homeRegion: MKCoordinateRegion {
        let coords = pins.map(\.coordinate)
        guard let first = coords.first else {
            return MKCoordinateRegion(
                center: .init(latitude: 43.2365, longitude: 140.9905),
                span: .init(latitudeDelta: 0.02, longitudeDelta: 0.02))
        }
        let lats = coords.map(\.lat), lons = coords.map(\.lon)
        let minLat = lats.min() ?? first.lat, maxLat = lats.max() ?? first.lat
        let minLon = lons.min() ?? first.lon, maxLon = lons.max() ?? first.lon
        return MKCoordinateRegion(
            center: .init(latitude: (minLat + maxLat) / 2,
                          longitude: (minLon + maxLon) / 2),
            // 40% margin so the outermost pins aren't against the bezel, and a
            // floor so a single-crag area doesn't zoom to the ground.
            span: .init(latitudeDelta: max((maxLat - minLat) * 1.4, 0.004),
                        longitudeDelta: max((maxLon - minLon) * 1.4, 0.004)))
    }

    private var pins: [RouteMapPin] {
        store.allZones.flatMap { z in
            z.crags.compactMap { c in
                guard let co = c.coordinate else { return nil }
                return RouteMapPin(crag: c, zone: z, coordinate: co)
            }
        }
    }

    private var selectedPin: RouteMapPin? {
        pins.first { $0.id == selection }
    }

    var body: some View {
        NavigationStack {
            Map(position: $camera, selection: $selection) {
                ForEach(pins) { pin in
                    Annotation(pin.crag.name,
                               coordinate: .init(latitude: pin.coordinate.lat,
                                                 longitude: pin.coordinate.lon),
                               anchor: .center) {
                        CragPin(zone: pin.zone,
                                approximate: pin.crag.isApproximate,
                                selected: selection == pin.id)
                    }
                    .tag(pin.id)
                }
                UserAnnotation()
            }
            .mapStyle(satellite
                      ? .hybrid(elevation: .realistic)
                      : .standard(elevation: .flat))
            .mapControls {
                MapUserLocationButton()
                MapCompass()
                MapScaleView()
            }
            .safeAreaInset(edge: .bottom) {
                if let pin = selectedPin {
                    MapCragCallout(pin: pin) { selection = nil }
                        .padding(.horizontal, 14)
                        .padding(.bottom, 8)
                        .transition(.move(edge: .bottom).combined(with: .opacity))
                }
            }
            .animation(.easeOut(duration: 0.2), value: selection)
            .navigationTitle("Crag map")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        satellite.toggle()
                    } label: {
                        Image(systemName: satellite ? "map.fill" : "globe.americas.fill")
                    }
                    .accessibilityLabel(satellite ? "Show standard map" : "Show satellite map")
                }
                ToolbarItem(placement: .topBarLeading) {
                    Button {
                        withAnimation { camera = .region(homeRegion) }
                    } label: {
                        Image(systemName: "arrow.counterclockwise")
                    }
                    .accessibilityLabel("Recentre on Akaiwa")
                }
            }
            .onAppear {
                camera = .region(homeRegion)
                permission.request()
            }
        }
    }
}

struct RouteMapPin: Identifiable {
    let crag: Crag
    let zone: Zone
    let coordinate: Coordinate
    var id: String { crag.id }
}

/// Colour-coded by zone, hollow when the pin is only approximate — the same
/// caveat the crag page spells out, carried onto the map where it matters most.
struct CragPin: View {
    let zone: Zone
    let approximate: Bool
    let selected: Bool

    var body: some View {
        ZStack {
            Circle()
                .fill(approximate ? Palette.card : zone.uiColor)
                .overlay(Circle().strokeBorder(zone.uiColor, lineWidth: approximate ? 3 : 0))
                .overlay(Circle().strokeBorder(.white, lineWidth: 1.5))
                .frame(width: selected ? 20 : 14, height: selected ? 20 : 14)
                .shadow(color: .black.opacity(0.35), radius: 2, y: 1)
        }
        .animation(.spring(response: 0.28, dampingFraction: 0.7), value: selected)
    }
}

struct MapCragCallout: View {
    let pin: RouteMapPin
    let onClose: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .top, spacing: 10) {
                AccentBar(color: pin.zone.uiColor, height: 38)
                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 6) {
                        Text(pin.crag.name).font(.cragTitle)
                        Text(pin.crag.nameJa).font(.ja).foregroundStyle(.secondary)
                    }
                    Text("\(pin.zone.name) · \(pin.crag.routes.count) routes")
                        .font(.system(size: 12))
                        .foregroundStyle(.secondary)
                    if pin.crag.isApproximate {
                        Label("Approximate pin", systemImage: "questionmark.circle")
                            .font(.system(size: 11, weight: .medium))
                            .foregroundStyle(Palette.rock)
                    }
                }
                Spacer(minLength: 0)
                Button(action: onClose) {
                    Image(systemName: "xmark.circle.fill")
                        .font(.system(size: 20))
                        .foregroundStyle(.tertiary)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Dismiss")
            }

            HStack(spacing: 8) {
                NavigationLink {
                    CragView(crag: pin.crag, zone: pin.zone)
                } label: {
                    Label("Routes", systemImage: "list.bullet")
                        .font(.system(size: 14, weight: .semibold))
                        .frame(maxWidth: .infinity).frame(height: 42)
                        .background(Palette.brand)
                        .foregroundStyle(.white)
                        .clipShape(RoundedRectangle(cornerRadius: 9, style: .continuous))
                }
                .buttonStyle(.plain)

                Button {
                    openInMaps(pin.coordinate, name: pin.crag.name)
                } label: {
                    Label("Directions", systemImage: "location.fill")
                        .font(.system(size: 14, weight: .semibold))
                        .frame(maxWidth: .infinity).frame(height: 42)
                        .background(Palette.brand.opacity(0.12))
                        .foregroundStyle(Palette.brand)
                        .clipShape(RoundedRectangle(cornerRadius: 9, style: .continuous))
                }
                .buttonStyle(.plain)
            }
        }
        .card(padding: 14)
    }
}
