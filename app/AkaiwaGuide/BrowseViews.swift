import SwiftUI
import MapKit

// MARK: - Home

struct AreaView: View {
    @EnvironmentObject var store: GuideStore

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 22) {
                    if let error = store.loadError {
                        LoadFailureNotice(message: error)
                    }
                    ForEach(store.areas) { area in
                        AreaHero(area: area)
                        VStack(alignment: .leading, spacing: 10) {
                            SectionHeader(title: "Zones",
                                          trailing: "\(area.zones.count)")
                            ForEach(area.zones) { zone in
                                NavigationLink { ZoneView(zone: zone) } label: {
                                    ZoneCard(zone: zone)
                                }
                                .buttonStyle(.plain)
                            }
                        }
                    }
                    Attribution()
                }
                .padding(.horizontal, 16)
                .padding(.bottom, 24)
            }
            .background(Palette.canvas)
            .navigationTitle("Akaiwa")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

/// The masthead: what this place is, how big it is, and how to drive to it.
struct AreaHero: View {
    let area: Area

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            VStack(alignment: .leading, spacing: 3) {
                Text(area.nameJa)
                    .font(.system(size: 13, weight: .medium))
                    .foregroundStyle(.white.opacity(0.65))
                Text(area.name)
                    .font(.system(size: 30, weight: .bold))
                    .tracking(-0.5)
                    .foregroundStyle(.white)
                Text("Otaru, Hokkaidō · climbed since 1926")
                    .font(.system(size: 12))
                    .foregroundStyle(.white.opacity(0.6))
            }

            HStack(spacing: 22) {
                heroStat("\(area.zones.count)", "zones")
                heroStat("\(area.cragCount)", "crags")
                heroStat("\(area.routeCount)", "routes")
                Spacer(minLength: 0)
            }

            if let p = area.parkingCoordinate {
                Button {
                    openInMaps(p, name: "Akaiwa parking")
                } label: {
                    Label("Directions to the car park", systemImage: "car.fill")
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(Palette.ink)
                        .frame(maxWidth: .infinity)
                        .frame(height: 44)
                        .background(.white)
                        .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
                }
                .buttonStyle(.plain)
            }
        }
        .padding(18)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(
            LinearGradient(colors: [Palette.ink, Palette.sea],
                           startPoint: .topLeading, endPoint: .bottomTrailing)
        )
        .clipShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
        .shadow(color: .black.opacity(0.12), radius: 10, y: 4)
    }

    private func heroStat(_ value: String, _ label: String) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(value).font(.data(20, .bold)).foregroundStyle(.white)
            Text(label.uppercased())
                .font(.system(size: 9, weight: .semibold))
                .tracking(0.8)
                .foregroundStyle(.white.opacity(0.55))
        }
    }
}

struct ZoneCard: View {
    let zone: Zone

    var body: some View {
        HStack(spacing: 13) {
            AccentBar(color: zone.uiColor, height: 52)
            VStack(alignment: .leading, spacing: 3) {
                HStack(spacing: 7) {
                    Text(zone.name).font(.cragTitle).foregroundStyle(.primary)
                    Text(zone.nameJa).font(.ja).foregroundStyle(.secondary)
                }
                if !zone.tag.isEmpty {
                    Text(zone.tag)
                        .font(.system(size: 12.5))
                        .foregroundStyle(zone.uiColor)
                        .lineLimit(1)
                }
                Text("\(zone.crags.count) crags · \(zone.routeCount) routes")
                    .font(.data(11, .medium))
                    .foregroundStyle(.secondary)
            }
            Spacer(minLength: 4)
            Image(systemName: "chevron.right")
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(.secondary)
        }
        .card()
    }
}

// MARK: - Zone

struct ZoneView: View {
    let zone: Zone
    @State private var approachExpanded = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                VStack(alignment: .leading, spacing: 10) {
                    HStack(spacing: 8) {
                        AccentBar(color: zone.uiColor, height: 30)
                        VStack(alignment: .leading, spacing: 1) {
                            Text(zone.nameJa).font(.ja).foregroundStyle(.secondary)
                            Text(zone.tag)
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundStyle(zone.uiColor)
                        }
                    }
                    if !zone.lede.isEmpty {
                        Text(zone.lede)
                            .font(.system(size: 14.5))
                            .foregroundStyle(.primary)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    if !zone.intro.isEmpty {
                        DisclosureGroup(isExpanded: $approachExpanded) {
                            Text(zone.intro)
                                .font(.system(size: 13.5))
                                .foregroundStyle(.secondary)
                                .fixedSize(horizontal: false, vertical: true)
                                .padding(.top, 6)
                        } label: {
                            Label("Approach and access", systemImage: "figure.hiking")
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundStyle(Palette.brand)
                        }
                        .tint(Palette.brand)
                    }
                }
                .card(padding: 16)

                VStack(alignment: .leading, spacing: 10) {
                    SectionHeader(title: "Crags", trailing: "\(zone.crags.count)")
                    ForEach(zone.crags) { crag in
                        NavigationLink { CragView(crag: crag, zone: zone) } label: {
                            CragCard(crag: crag, zone: zone)
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 24)
        }
        .background(Palette.canvas)
        .navigationTitle(zone.name)
        .navigationBarTitleDisplayMode(.inline)
    }
}

struct CragCard: View {
    let crag: Crag
    let zone: Zone

    var body: some View {
        HStack(spacing: 12) {
            // The diagram is how climbers recognise a crag, so it leads the row.
            if let base = TopoImages.load(crag.topo.base) {
                Image(uiImage: base)
                    .resizable()
                    .aspectRatio(contentMode: .fill)
                    .frame(width: 62, height: 52)
                    .clipped()
                    .background(Color.white)
                    .clipShape(RoundedRectangle(cornerRadius: 7, style: .continuous))
                    .overlay(
                        RoundedRectangle(cornerRadius: 7, style: .continuous)
                            .strokeBorder(Palette.cardStroke, lineWidth: 0.5)
                    )
            } else {
                RoundedRectangle(cornerRadius: 7, style: .continuous)
                    .fill(zone.uiColor.opacity(0.12))
                    .frame(width: 62, height: 52)
                    .overlay(
                        Image(systemName: "mountain.2.fill")
                            .font(.system(size: 17))
                            .foregroundStyle(zone.uiColor.opacity(0.5))
                    )
            }

            VStack(alignment: .leading, spacing: 3) {
                HStack(spacing: 6) {
                    Text(crag.name).font(.rowTitle).foregroundStyle(.primary)
                    Text(crag.nameJa).font(.ja).foregroundStyle(.secondary).lineLimit(1)
                }
                if !crag.gloss.isEmpty {
                    Text(crag.gloss)
                        .font(.system(size: 12))
                        .foregroundStyle(.secondary)
                        .lineLimit(1)
                }
                ProtectionMix(routes: crag.routes)
            }
            Spacer(minLength: 4)
            Image(systemName: "chevron.right")
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(.secondary)
        }
        .card(padding: 12)
    }
}

/// The crag's protection breakdown as coloured counts — readable at a glance,
/// and colour-coded the same way as every route badge in the app.
struct ProtectionMix: View {
    let routes: [Route]

    private var counts: [(label: String, color: Color, n: Int)] {
        Dictionary(grouping: routes, by: \.pro)
            .map { (label: $0.value[0].proLabel, color: $0.value[0].proColor, n: $0.value.count) }
            .sorted { $0.n > $1.n }
    }

    var body: some View {
        HStack(spacing: 8) {
            ForEach(counts, id: \.label) { c in
                HStack(spacing: 3) {
                    Circle().fill(c.color).frame(width: 6, height: 6)
                    Text("\(c.n) \(c.label)")
                        .font(.system(size: 11, weight: .medium))
                        .foregroundStyle(.secondary)
                }
            }
        }
    }
}

// MARK: - Crag

struct CragView: View {
    let crag: Crag
    let zone: Zone
    @State private var selectedRoute: String?
    @State private var highlight: ProtectionFamily?

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                if crag.topo.hasTopo {
                    TopoPanel(crag: crag, highlight: $highlight).card(padding: 12)
                }

                if !crag.blurb.isEmpty || !crag.gloss.isEmpty {
                    VStack(alignment: .leading, spacing: 6) {
                        HStack(spacing: 7) {
                            Text(crag.nameJa).font(.ja).foregroundStyle(.secondary)
                            if !crag.gloss.isEmpty {
                                Text(crag.gloss)
                                    .font(.system(size: 12.5))
                                    .foregroundStyle(.secondary)
                            }
                        }
                        if !crag.blurb.isEmpty {
                            Text(crag.blurb)
                                .font(.system(size: 14.5))
                                .fixedSize(horizontal: false, vertical: true)
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .card(padding: 16)
                }

                if let c = crag.coordinate {
                    DirectionsCard(crag: crag, coordinate: c)
                }

                VStack(alignment: .leading, spacing: 10) {
                    SectionHeader(title: "Routes", trailing: "\(crag.routes.count)")
                    ForEach(crag.routes) { route in
                        RouteCard(route: route,
                                  expanded: selectedRoute == route.id,
                                  highlighted: selectedRoute == route.id)
                            .onTapGesture { select(route) }
                    }
                }
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 24)
        }
        .background(Palette.canvas)
        .navigationTitle(crag.name)
        .navigationBarTitleDisplayMode(.inline)
    }

    /// Tapping a route opens its description and lights up its family on the
    /// diagram, the same link the website makes between table and topo.
    private func select(_ route: Route) {
        withAnimation(.easeOut(duration: 0.18)) {
            if selectedRoute == route.id {
                selectedRoute = nil
                highlight = nil
            } else {
                selectedRoute = route.id
                highlight = route.family
            }
        }
    }
}

struct DirectionsCard: View {
    let crag: Crag
    let coordinate: Coordinate

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Button {
                openInMaps(coordinate, name: crag.name)
            } label: {
                HStack(spacing: 9) {
                    Image(systemName: "location.fill")
                        .font(.system(size: 14, weight: .semibold))
                    Text(crag.isApproximate ? "Directions — approximate pin" : "Directions")
                        .font(.system(size: 15, weight: .semibold))
                    Spacer()
                    Image(systemName: "arrow.up.right")
                        .font(.system(size: 12, weight: .semibold))
                        .foregroundStyle(.secondary)
                }
                .foregroundStyle(Palette.brand)
                .frame(minHeight: 32)
            }
            .buttonStyle(.plain)

            if crag.isApproximate {
                Text("The guidebook has no coordinates. This pin is the nearest "
                     + "verified reference point — follow the approach description "
                     + "for the last stretch.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .card(padding: 14)
    }
}

// MARK: - Route row

struct RouteCard: View {
    let route: Route
    var expanded: Bool = false
    var highlighted: Bool = false
    var subtitle: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(alignment: .top, spacing: 11) {
                RouteNumberBadge(n: route.n, color: route.proColor,
                                 highlighted: highlighted)

                VStack(alignment: .leading, spacing: 4) {
                    HStack(spacing: 6) {
                        Text(route.name)
                            .font(.rowTitle)
                            .foregroundStyle(.primary)
                            .fixedSize(horizontal: false, vertical: true)
                        StarRating(stars: route.stars)
                    }
                    if !route.nameJa.isEmpty {
                        Text(route.nameJa).font(.ja).foregroundStyle(.secondary)
                    }
                    HStack(spacing: 7) {
                        GradePill(grade: route.grade, orig: route.orig)
                        ProBadge(label: route.proLabel, color: route.proColor)
                        if !route.length.isEmpty {
                            Text(route.length)
                                .font(.data(11, .medium))
                                .foregroundStyle(.secondary)
                        }
                    }
                    if let subtitle {
                        Label(subtitle, systemImage: "mappin.and.ellipse")
                            .font(.system(size: 11.5))
                            .foregroundStyle(.secondary)
                            .padding(.top, 1)
                    }
                }
                Spacer(minLength: 0)

                if !route.note.isEmpty {
                    Image(systemName: "chevron.down")
                        .font(.system(size: 11, weight: .bold))
                        .foregroundStyle(.secondary)
                        .rotationEffect(.degrees(expanded ? 180 : 0))
                        .padding(.top, 8)
                }
            }

            if expanded && !route.note.isEmpty {
                Text(route.note)
                    .font(.system(size: 14))
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.top, 10)
                    .padding(.leading, 41)
            }
        }
        .card(padding: 13)
        .overlay(
            RoundedRectangle(cornerRadius: 14, style: .continuous)
                .strokeBorder(highlighted ? route.proColor.opacity(0.55) : .clear,
                              lineWidth: 1.5)
        )
        .contentShape(Rectangle())
    }
}

// MARK: - Odds and ends

struct LoadFailureNotice: View {
    let message: String

    var body: some View {
        Label(message, systemImage: "exclamationmark.triangle.fill")
            .font(.system(size: 13))
            .foregroundStyle(Palette.trad)
            .frame(maxWidth: .infinity, alignment: .leading)
            .card()
    }
}

struct Attribution: View {
    var body: some View {
        Text("Translated from the Akaiwa Climbing Guidebook (赤岩クライミングガイドブック, "
             + "2014), published by the Akaiwa Guidebook Council. Released freely by "
             + "the Council; copyright is not waived.")
            .font(.caption2)
            .foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
            .padding(.top, 4)
    }
}

/// Hand a coordinate to Apple Maps. Driving mode, because every Akaiwa
/// approach starts from the same car park.
func openInMaps(_ c: Coordinate, name: String) {
    let placemark = MKPlacemark(coordinate: .init(latitude: c.lat, longitude: c.lon))
    let item = MKMapItem(placemark: placemark)
    item.name = name
    item.openInMaps(launchOptions: [
        MKLaunchOptionsDirectionsModeKey: MKLaunchOptionsDirectionsModeDriving
    ])
}
