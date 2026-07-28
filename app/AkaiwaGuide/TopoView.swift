import SwiftUI
import UIKit

// MARK: - Loading
//
// The 75 topo files live in a folder reference at the bundle root, refilled by
// `make app-data` from docs/topo. They are small (average 45 KB) but decoding
// one on every scroll tick is still visible, so decoded images are cached.

enum TopoImages {
    private static let cache = NSCache<NSString, UIImage>()

    static func load(_ filename: String?) -> UIImage? {
        guard let filename else { return nil }
        if let hit = cache.object(forKey: filename as NSString) { return hit }
        let name = (filename as NSString).deletingPathExtension
        let ext = (filename as NSString).pathExtension
        guard let url = Bundle.main.url(forResource: name, withExtension: ext,
                                        subdirectory: "topo"),
              let image = UIImage(contentsOfFile: url.path) else { return nil }
        cache.setObject(image, forKey: filename as NSString)
        return image
    }
}

// MARK: - The stage
//
// A SwiftUI port of the website's linked topo viewer (src/topoui.py): the scan
// underneath, one transparent overlay per protection family on top, and a glow
// on whichever family is highlighted while the scan behind it desaturates.
//
// The highlight is per *family*, never per route. Route lines merge where lines
// share a start and fragment where the printed number circles cross them, so a
// per-route highlight would be wrong often enough to be dangerous. The printed
// number in the circle is what identifies an individual line.

struct TopoStage: View {
    let topo: TopoLayers
    /// Which family to glow. nil shows the plain scan.
    let highlight: ProtectionFamily?

    var body: some View {
        if let base = TopoImages.load(topo.base) {
            ZStack {
                Image(uiImage: base)
                    .resizable()
                    .aspectRatio(contentMode: .fit)
                    .saturation(highlight == nil ? 1 : 0.4)
                    .brightness(highlight == nil ? 0 : 0.05)
                    .animation(.easeOut(duration: 0.2), value: highlight)

                ForEach(topo.families) { family in
                    if let layer = TopoImages.load(family == .trad ? topo.trad : topo.sport) {
                        Image(uiImage: layer)
                            .resizable()
                            .aspectRatio(contentMode: .fit)
                            .shadow(color: family.color.opacity(0.95), radius: 2.5)
                            .shadow(color: family.color.opacity(0.65), radius: 6)
                            .opacity(highlight == family ? 1 : 0)
                            .animation(.easeOut(duration: 0.2), value: highlight)
                    }
                }
            }
            .background(Color.white)   // the scans are white-paper crops
        } else {
            // A crag whose diagram is missing shouldn't look like a bug.
            Text("No topo diagram for this crag")
                .font(.footnote)
                .foregroundStyle(.secondary)
                .frame(maxWidth: .infinity, minHeight: 90)
                .background(Color.primary.opacity(0.04))
        }
    }
}

// MARK: - Inline viewer

/// The topo as it appears at the top of a crag page: the stage, a caption, and
/// a toggle per family the crag actually has.
struct TopoPanel: View {
    let crag: Crag
    /// Highlight driven by the selected route; the toggles can override it.
    @Binding var highlight: ProtectionFamily?
    @State private var fullscreen = false

    var body: some View {
        VStack(spacing: 10) {
            Button { fullscreen = true } label: {
                ZStack(alignment: .topTrailing) {
                    TopoStage(topo: crag.topo, highlight: highlight)
                    Image(systemName: "arrow.up.left.and.arrow.down.right")
                        .font(.system(size: 12, weight: .bold))
                        .foregroundStyle(.white)
                        .padding(7)
                        .background(Circle().fill(.black.opacity(0.45)))
                        .padding(8)
                }
                .clipShape(RoundedRectangle(cornerRadius: 10, style: .continuous))
                .overlay(
                    RoundedRectangle(cornerRadius: 10, style: .continuous)
                        .strokeBorder(Palette.cardStroke, lineWidth: 0.5)
                )
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Topo diagram for \(crag.name). Opens full screen.")

            if !crag.topo.families.isEmpty {
                HStack(spacing: 8) {
                    ForEach(crag.topo.families) { family in
                        TogglePill(title: family.label,
                                   tint: family.color,
                                   isOn: highlight == family) {
                            highlight = (highlight == family) ? nil : family
                        }
                    }
                    Spacer(minLength: 0)
                }
            }

            Text("Numbers on the diagram are the route numbers below. "
                 + "Highlighting shows a whole trad or sport family, not one line.")
                .font(.caption)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
                .frame(maxWidth: .infinity, alignment: .leading)
        }
        .fullScreenCover(isPresented: $fullscreen) {
            TopoFullScreen(crag: crag, highlight: $highlight)
        }
    }
}

// MARK: - Full screen

struct TopoFullScreen: View {
    let crag: Crag
    @Binding var highlight: ProtectionFamily?
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ZStack {
                Color.black.ignoresSafeArea()
                ZoomableScrollView {
                    TopoStage(topo: crag.topo, highlight: highlight)
                }
            }
            .safeAreaInset(edge: .bottom) {
                if !crag.topo.families.isEmpty {
                    HStack(spacing: 8) {
                        ForEach(crag.topo.families) { family in
                            TogglePill(title: family.label,
                                       tint: family.color,
                                       isOn: highlight == family) {
                                highlight = (highlight == family) ? nil : family
                            }
                        }
                    }
                    .padding(.horizontal)
                    .padding(.vertical, 10)
                    .frame(maxWidth: .infinity)
                    .background(.ultraThinMaterial)
                }
            }
            .navigationTitle(crag.name)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") { dismiss() }.fontWeight(.semibold)
                }
            }
        }
    }
}

/// Pinch and double-tap zoom. SwiftUI has no scroll view that zooms, and a
/// topo you cannot magnify is not much use on a phone at the base of a route,
/// so this wraps the UIKit one.
struct ZoomableScrollView<Content: View>: UIViewRepresentable {
    private let content: Content

    init(@ViewBuilder content: () -> Content) { self.content = content() }

    func makeUIView(context: Context) -> UIScrollView {
        let scroll = UIScrollView()
        scroll.delegate = context.coordinator
        scroll.maximumZoomScale = 8
        scroll.minimumZoomScale = 1
        scroll.bouncesZoom = true
        scroll.showsHorizontalScrollIndicator = false
        scroll.showsVerticalScrollIndicator = false
        scroll.backgroundColor = .black

        let hosted = context.coordinator.hosting.view!
        hosted.translatesAutoresizingMaskIntoConstraints = false
        hosted.backgroundColor = .clear
        scroll.addSubview(hosted)
        NSLayoutConstraint.activate([
            hosted.leadingAnchor.constraint(equalTo: scroll.contentLayoutGuide.leadingAnchor),
            hosted.trailingAnchor.constraint(equalTo: scroll.contentLayoutGuide.trailingAnchor),
            hosted.topAnchor.constraint(equalTo: scroll.contentLayoutGuide.topAnchor),
            hosted.bottomAnchor.constraint(equalTo: scroll.contentLayoutGuide.bottomAnchor),
            hosted.widthAnchor.constraint(equalTo: scroll.frameLayoutGuide.widthAnchor),
            hosted.centerYAnchor.constraint(equalTo: scroll.frameLayoutGuide.centerYAnchor),
        ])

        let doubleTap = UITapGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handleDoubleTap(_:)))
        doubleTap.numberOfTapsRequired = 2
        scroll.addGestureRecognizer(doubleTap)
        return scroll
    }

    func updateUIView(_ uiView: UIScrollView, context: Context) {
        context.coordinator.hosting.rootView = content
    }

    func makeCoordinator() -> Coordinator { Coordinator(content: content) }

    final class Coordinator: NSObject, UIScrollViewDelegate {
        let hosting: UIHostingController<Content>

        init(content: Content) {
            hosting = UIHostingController(rootView: content)
            hosting.view.backgroundColor = .clear
        }

        func viewForZooming(in scrollView: UIScrollView) -> UIView? { hosting.view }

        @objc func handleDoubleTap(_ gesture: UITapGestureRecognizer) {
            guard let scroll = gesture.view as? UIScrollView else { return }
            if scroll.zoomScale > scroll.minimumZoomScale {
                scroll.setZoomScale(scroll.minimumZoomScale, animated: true)
            } else {
                // Zoom to a rect around the tap rather than the centre, so the
                // part of the wall you pointed at is what fills the screen.
                let point = gesture.location(in: hosting.view)
                let scale: CGFloat = 3
                let size = CGSize(width: scroll.bounds.width / scale,
                                  height: scroll.bounds.height / scale)
                scroll.zoom(to: CGRect(x: point.x - size.width / 2,
                                       y: point.y - size.height / 2,
                                       width: size.width, height: size.height),
                            animated: true)
            }
        }
    }
}
