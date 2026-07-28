import SwiftUI

/// Deliberately the first thing that is easy to reach and the last thing that
/// got softened. The guidebook records seven fatalities at Akaiwa; the wording
/// here stays as blunt as the source.
struct SafetyView: View {
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    SafetyBanner()

                    SafetyGroup(title: "Before you climb", items: [
                        .init(icon: "wrench.and.screwdriver.fill", tone: .critical,
                              title: "Assume the fixed gear is failed",
                              body: "Much of it is 40–60 year old rusted iron. Carry cams "
                                  + "and nuts on everything, including routes that look bolted."),
                        .init(icon: "exclamationmark.triangle.fill", tone: .critical,
                              title: "Actively collapsing rock",
                              body: "Crystal Face, Kannon Route, the Gakkari crest, Fudō "
                                  + "A-Face and the Central Band are all shedding rock."),
                        .init(icon: "cross.case.fill", tone: .critical,
                              title: "Helmets are mandatory",
                              body: "The guidebook records seven fatalities here."),
                    ])

                    SafetyGroup(title: "Hazards", items: [
                        .init(icon: "leaf.fill", tone: .caution,
                              title: "Urushi (poison oak)",
                              body: "Strong between Table Ridge and the East Big Wall."),
                        .init(icon: "bird.fill", tone: .caution,
                              title: "Crows open pack zips",
                              body: "Hang food in a tree."),
                        .init(icon: "drop.fill", tone: .caution,
                              title: "No water, no bins",
                              body: "Carry everything in and out."),
                    ])

                    SafetyGroup(title: "Grades and translation", items: [
                        .init(icon: "character.book.closed.fill", tone: .info,
                              title: "Two scales, kept apart",
                              body: "Free routes are French, alpine routes UIAA, each shown "
                                  + "with the guidebook's original grade in brackets. The "
                                  + "book never equates the two, so neither does this app."),
                        .init(icon: "map.fill", tone: .info,
                              title: "Some pins are approximate",
                              body: "The guidebook has no coordinates. Pins marked "
                                  + "approximate are the nearest verified reference point, "
                                  + "not the crag itself."),
                        .init(icon: "scribble.variable", tone: .info,
                              title: "Topo highlighting is per family",
                              body: "Highlighting shows every trad or every sport line at "
                                  + "once, never a single route. Use the printed number in "
                                  + "the circle to identify one line."),
                    ])

                    SourceCard()
                }
                .padding(.horizontal, 16)
                .padding(.bottom, 24)
            }
            .background(Palette.canvas)
            .navigationTitle("Safety")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

struct SafetyBanner: View {
    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: "exclamationmark.shield.fill")
                .font(.system(size: 26))
                .foregroundStyle(.white)
            VStack(alignment: .leading, spacing: 2) {
                Text("Akaiwa is not a sport crag")
                    .font(.system(size: 16, weight: .bold))
                    .foregroundStyle(.white)
                Text("Read this before your first visit.")
                    .font(.system(size: 12.5))
                    .foregroundStyle(.white.opacity(0.75))
            }
            Spacer(minLength: 0)
        }
        .padding(16)
        .background(
            LinearGradient(colors: [Palette.trad, Palette.rock],
                           startPoint: .leading, endPoint: .trailing)
        )
        .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
    }
}

struct SafetyItem: Identifiable {
    enum Tone { case critical, caution, info

        var color: Color {
            switch self {
            case .critical: return Palette.trad
            case .caution:  return Palette.rock
            case .info:     return Palette.sport
            }
        }
    }

    let icon: String
    let tone: Tone
    let title: String
    let body: String
    var id: String { title }
}

struct SafetyGroup: View {
    let title: String
    let items: [SafetyItem]

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            SectionHeader(title: title)
            VStack(spacing: 8) {
                ForEach(items) { item in
                    HStack(alignment: .top, spacing: 12) {
                        Image(systemName: item.icon)
                            .font(.system(size: 15, weight: .semibold))
                            .foregroundStyle(item.tone.color)
                            .frame(width: 26, height: 26)
                            .background(item.tone.color.opacity(0.12))
                            .clipShape(RoundedRectangle(cornerRadius: 7, style: .continuous))
                        VStack(alignment: .leading, spacing: 3) {
                            Text(item.title).font(.system(size: 15, weight: .semibold))
                            Text(item.body)
                                .font(.system(size: 13.5))
                                .foregroundStyle(.secondary)
                                .fixedSize(horizontal: false, vertical: true)
                        }
                        Spacer(minLength: 0)
                    }
                    .card(padding: 13)
                }
            }
        }
    }
}

struct SourceCard: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            SectionHeader(title: "Source and rights")
            VStack(alignment: .leading, spacing: 8) {
                Text("Translated from the Akaiwa Climbing Guidebook "
                     + "(赤岩クライミングガイドブック, 2014), published by the Akaiwa "
                     + "Guidebook Council, representative Atsuhiko Tonohira.")
                    .font(.system(size: 13))
                Text("The Council released the guidebook freely and permitted this "
                     + "English edition to be public. Copyright is not waived; "
                     + "commercial use needs their consent.")
                    .font(.system(size: 13))
                    .foregroundStyle(.secondary)
                Link(destination: URL(string: "https://thanakijwanavit.github.io/otaru/")!) {
                    Label("Full guide on the web", systemImage: "safari")
                        .font(.system(size: 13, weight: .semibold))
                }
            }
            .fixedSize(horizontal: false, vertical: true)
            .frame(maxWidth: .infinity, alignment: .leading)
            .card(padding: 14)
        }
    }
}
