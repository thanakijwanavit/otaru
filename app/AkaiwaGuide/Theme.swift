import SwiftUI
import UIKit

// MARK: - Palette
//
// Every colour here comes from the printed guidebook: the page-edge tab colours
// for zones, and the red/blue the book inks its topo lines in. Nothing is
// decorative. See CLAUDE.md, "Conventions that carry meaning".

enum Palette {
    static let ink    = Color(hex: "#06272E")   // deep teal, the brand colour
    static let sea    = Color(hex: "#0C3A44")
    static let rock   = Color(hex: "#8C3A22")
    static let ember  = Color(hex: "#E85D4A")   // the route line on the icon

    static let trad    = Color(hex: "#C8202A")
    static let sport   = Color(hex: "#17629E")
    static let mixed   = Color(hex: "#7A4FA3")
    static let toprope = Color(hex: "#0F8C7A")
    static let boulder = Color(hex: "#8C3A22")

    /// Brand colour that stays legible on both appearances. The deep teal
    /// disappears against a dark background, so dark mode gets a light sage.
    static let brand = Color(light: Color(hex: "#06272E"), dark: Color(hex: "#5F8D9C"))

    static let card       = Color(light: .white, dark: Color(hex: "#161B1D"))
    static let cardStroke = Color(light: Color.black.opacity(0.07),
                                  dark: Color.white.opacity(0.10))
    static let canvas     = Color(light: Color(hex: "#F4F2EE"),   // warm paper
                                  dark: Color(hex: "#0E1214"))
}

extension Color {
    /// Appearance-aware colour without needing an asset catalog entry.
    init(light: Color, dark: Color) {
        self.init(uiColor: UIColor { $0.userInterfaceStyle == .dark
            ? UIColor(dark) : UIColor(light) })
    }
}

// MARK: - Type
//
// Grades, route numbers and lengths are *data* — climbers scan them in a
// column — so they are always monospaced. Prose is never monospaced.

extension Font {
    static func data(_ size: CGFloat, _ weight: Font.Weight = .semibold) -> Font {
        .system(size: size, weight: weight, design: .monospaced)
    }
    static let cragTitle = Font.system(size: 19, weight: .semibold)
    static let rowTitle  = Font.system(size: 16.5, weight: .semibold)
    static let ja        = Font.system(size: 12.5, weight: .regular)
}

// MARK: - Building blocks

/// The card every list row sits in. One shadow definition, used everywhere.
struct CardBackground: ViewModifier {
    var padding: CGFloat = 14
    var radius: CGFloat = 14

    func body(content: Content) -> some View {
        content
            .padding(padding)
            .background(Palette.card)
            .clipShape(RoundedRectangle(cornerRadius: radius, style: .continuous))
            .overlay(
                RoundedRectangle(cornerRadius: radius, style: .continuous)
                    .strokeBorder(Palette.cardStroke, lineWidth: 0.5)
            )
            .shadow(color: .black.opacity(0.05), radius: 6, x: 0, y: 2)
    }
}

extension View {
    func card(padding: CGFloat = 14, radius: CGFloat = 14) -> some View {
        modifier(CardBackground(padding: padding, radius: radius))
    }
}

/// The route's number as the guidebook prints it on the topo: a circled
/// numeral. Matching the diagram is the whole navigation model — the printed
/// circle is how you find the line on the rock.
struct RouteNumberBadge: View {
    let n: String
    let color: Color
    var highlighted: Bool = false
    var size: CGFloat = 30

    var body: some View {
        Text(n)
            .font(.data(size * 0.42, .bold))
            .foregroundStyle(highlighted ? .white : color)
            .frame(width: size, height: size)
            .background(
                Circle()
                    .fill(highlighted ? color : color.opacity(0.10))
            )
            .overlay(Circle().strokeBorder(color, lineWidth: highlighted ? 0 : 1.5))
            .animation(.easeOut(duration: 0.18), value: highlighted)
    }
}

/// French grade leading, original YDS/級 trailing — the convention the whole
/// guide uses. Monospaced so a column of grades lines up.
struct GradePill: View {
    let grade: String
    var orig: String = ""

    var body: some View {
        HStack(spacing: 4) {
            Text(grade).font(.data(14, .bold)).foregroundStyle(.primary)
            if !orig.isEmpty {
                Text(orig).font(.data(11, .regular)).foregroundStyle(.secondary)
            }
        }
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .background(Color.primary.opacity(0.06))
        .clipShape(RoundedRectangle(cornerRadius: 6, style: .continuous))
    }
}

struct ProBadge: View {
    let label: String
    let color: Color

    var body: some View {
        Text(label.uppercased())
            .font(.system(size: 9.5, weight: .heavy, design: .monospaced))
            .tracking(0.5)
            .foregroundStyle(.white)
            .padding(.horizontal, 6)
            .padding(.vertical, 3)
            .background(color)
            .clipShape(RoundedRectangle(cornerRadius: 4, style: .continuous))
    }
}

struct StarRating: View {
    let stars: Int

    var body: some View {
        if stars > 0 {
            HStack(spacing: 1) {
                ForEach(0..<stars, id: \.self) { _ in
                    Image(systemName: "star.fill")
                        .font(.system(size: 9))
                        .foregroundStyle(Palette.ember)
                }
            }
            .accessibilityLabel("\(stars) star\(stars == 1 ? "" : "s")")
        }
    }
}

/// Small tinted stat, e.g. "41 crags". Used in headers.
struct StatChip: View {
    let value: String
    let label: String
    var tint: Color = Palette.brand

    var body: some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(value).font(.data(17, .bold)).foregroundStyle(tint)
            Text(label.uppercased())
                .font(.system(size: 9, weight: .semibold))
                .tracking(0.8)
                .foregroundStyle(.secondary)
        }
    }
}

/// A selectable pill, used for the protection filters and the topo toggles.
struct TogglePill: View {
    let title: String
    var count: Int?
    let tint: Color
    let isOn: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: 5) {
                Text(title).font(.system(size: 13, weight: .semibold))
                if let count {
                    Text("\(count)")
                        .font(.data(11, .semibold))
                        .foregroundStyle(isOn ? .white.opacity(0.75) : .secondary)
                }
            }
            .foregroundStyle(isOn ? .white : .primary)
            .padding(.horizontal, 12)
            .padding(.vertical, 8)
            .background(isOn ? tint : Palette.card)
            .overlay(
                Capsule().strokeBorder(isOn ? .clear : Palette.cardStroke, lineWidth: 1)
            )
            .clipShape(Capsule())
        }
        .buttonStyle(.plain)
        // 44pt is Apple's minimum, and this app gets used in gloves.
        .frame(minHeight: 44)
        .animation(.easeOut(duration: 0.15), value: isOn)
    }
}

/// A leading accent bar. The zone's own tab colour, carried down every screen
/// so you always know which zone you are in.
struct AccentBar: View {
    let color: Color
    var height: CGFloat = 40

    var body: some View {
        Capsule()
            .fill(LinearGradient(colors: [color, color.opacity(0.55)],
                                 startPoint: .top, endPoint: .bottom))
            .frame(width: 4, height: height)
    }
}

/// Section heading used inside scroll views, where List's own headers aren't
/// available.
struct SectionHeader: View {
    let title: String
    var trailing: String?

    var body: some View {
        HStack(alignment: .firstTextBaseline) {
            Text(title.uppercased())
                .font(.system(size: 11.5, weight: .bold))
                .tracking(1.1)
                .foregroundStyle(.secondary)
            Spacer()
            if let trailing {
                Text(trailing)
                    .font(.data(11, .medium))
                    .foregroundStyle(.tertiary)
            }
        }
    }
}
