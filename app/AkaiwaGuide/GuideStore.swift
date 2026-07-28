import Foundation
import SwiftUI

@MainActor
final class GuideStore: ObservableObject {
    @Published private(set) var areas: [Area] = []
    @Published private(set) var bands: [Band] = []
    @Published private(set) var loadError: String?
    @Published var query: String = ""
    @Published var proFilter: String?
    @Published var bandFilter: String?

    init() { load() }

    var hasFilters: Bool { proFilter != nil || bandFilter != nil }

    func clearFilters() {
        proFilter = nil
        bandFilter = nil
    }

    func load() {
        guard let url = Bundle.main.url(forResource: "guide", withExtension: "json") else {
            loadError = "guide.json is missing from the app bundle. Run `make app-data`."
            return
        }
        do {
            let data = try Data(contentsOf: url)
            let guide = try JSONDecoder().decode(Guide.self, from: data)
            areas = guide.areas
            bands = guide.bands
            loadError = nil
        } catch {
            // Surfaced in the UI rather than only trapped in a debug build: a
            // guidebook that silently shows nothing at a crag with no signal is
            // worse than one that says what broke.
            loadError = "guide.json could not be read: \(error.localizedDescription)"
        }
    }

    var allZones: [Zone] { areas.flatMap(\.zones) }

    /// Flat route list with its crag and zone, for search and the index.
    var allRoutes: [RouteRef] {
        allZones.flatMap { z in
            z.crags.flatMap { c in c.routes.map { RouteRef(route: $0, crag: c, zone: z) } }
        }
    }

    /// Diacritic- and case-insensitive so "fudo" finds "Fudō", and matching
    /// Japanese names, grades, and the crag and zone a route sits in. Mirrors
    /// the website's search behaviour.
    var results: [RouteRef] {
        var items = allRoutes
        if let p = proFilter { items = items.filter { $0.route.pro == p } }
        if let b = bandFilter { items = items.filter { $0.route.band == b } }
        let q = query.trimmingCharacters(in: .whitespaces)
        guard !q.isEmpty else { return items }
        return items.filter { item in
            let hay = [item.route.name, item.route.nameJa, item.route.grade,
                       item.route.orig, item.route.note,
                       item.crag.name, item.crag.nameJa,
                       item.zone.name, item.zone.nameJa].joined(separator: " ")
            return hay.range(of: q, options: [.caseInsensitive, .diacriticInsensitive]) != nil
        }
    }

    /// Protection styles actually present in the data, so the filter chips can
    /// never offer an empty result. Ordered by how many routes each has.
    var availableFilters: [(pro: String, label: String, color: Color, count: Int)] {
        Dictionary(grouping: allRoutes, by: \.route.pro)
            .map { (pro: $0.key, label: $0.value[0].route.proLabel,
                    color: $0.value[0].route.proColor, count: $0.value.count) }
            .sorted { $0.count > $1.count }
    }

    /// How many routes each grade band holds *given the other filter*, so the
    /// counts on the chips always match what tapping one would show.
    func bandCount(_ band: String) -> Int {
        allRoutes.filter { $0.route.band == band
            && (proFilter == nil || $0.route.pro == proFilter) }.count
    }

    func proCount(_ pro: String) -> Int {
        allRoutes.filter { $0.route.pro == pro
            && (bandFilter == nil || $0.route.band == bandFilter) }.count
    }
}
