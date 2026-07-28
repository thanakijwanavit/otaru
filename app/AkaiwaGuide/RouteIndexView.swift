import SwiftUI

/// Every route in one searchable, filterable list — the screen you use when
/// you know what you want to climb but not where it is.
struct RouteIndexView: View {
    @EnvironmentObject var store: GuideStore
    @State private var expanded: String?

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                FilterBar()
                Divider().opacity(0.5)

                if store.results.isEmpty {
                    ContentUnavailableView {
                        Label("No routes", systemImage: "magnifyingglass")
                    } description: {
                        Text("Nothing matches that search and filter.")
                    } actions: {
                        if store.hasFilters {
                            Button("Clear filters") { store.clearFilters() }
                                .buttonStyle(.borderedProminent)
                        }
                    }
                    .frame(maxHeight: .infinity)
                    .background(Palette.canvas)
                } else {
                    ScrollView {
                        LazyVStack(spacing: 8) {
                            ForEach(store.results) { ref in
                                RouteCard(route: ref.route,
                                          expanded: expanded == ref.id,
                                          subtitle: ref.whereText)
                                    .onTapGesture {
                                        withAnimation(.easeOut(duration: 0.18)) {
                                            expanded = expanded == ref.id ? nil : ref.id
                                        }
                                    }
                            }
                        }
                        .padding(.horizontal, 16)
                        .padding(.vertical, 12)
                    }
                    .background(Palette.canvas)
                }
            }
            .searchable(text: $store.query,
                        placement: .navigationBarDrawer(displayMode: .always),
                        prompt: "Route, 日本語, crag, or grade")
            .navigationTitle(title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                if store.hasFilters {
                    ToolbarItem(placement: .topBarTrailing) {
                        Button("Clear") { store.clearFilters() }
                    }
                }
            }
        }
    }

    private var title: String {
        let n = store.results.count
        return n == store.allRoutes.count
            ? "\(n) routes" : "\(n) of \(store.allRoutes.count)"
    }
}

/// Two independent axes: how it's protected, and how hard it is. Counts on
/// each chip update against the other axis so a chip never leads to an empty
/// list.
struct FilterBar: View {
    @EnvironmentObject var store: GuideStore

    var body: some View {
        VStack(spacing: 7) {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 7) {
                    ForEach(store.availableFilters, id: \.pro) { f in
                        TogglePill(title: f.label,
                                   count: store.proCount(f.pro),
                                   tint: f.color,
                                   isOn: store.proFilter == f.pro) {
                            store.proFilter = store.proFilter == f.pro ? nil : f.pro
                        }
                    }
                }
                .padding(.horizontal, 16)
            }
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 7) {
                    ForEach(store.bands) { band in
                        TogglePill(title: band.label,
                                   count: store.bandCount(band.id),
                                   tint: Palette.ink,
                                   isOn: store.bandFilter == band.id) {
                            store.bandFilter = store.bandFilter == band.id ? nil : band.id
                        }
                    }
                }
                .padding(.horizontal, 16)
            }
        }
        .padding(.vertical, 8)
        .background(Palette.card)
    }
}
