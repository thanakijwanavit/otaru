# AkaiwaGuide — native iOS app

SwiftUI source for a native iPhone app. **This cannot be built on Linux** — Xcode
and the iOS Simulator are macOS-only. Build it on a Mac.

## Build

1. Xcode → File → New → Project → iOS → App
   - Product Name: `AkaiwaGuide`
   - Interface: **SwiftUI**, Language: **Swift**
   - Minimum deployment: **iOS 17** (the Map API used here needs 17+)
2. Delete the generated `ContentView.swift` and `AkaiwaGuideApp.swift`.
3. Drag in `AkaiwaGuide/Models.swift` and `AkaiwaGuide/ContentView.swift`.
4. Drag in `AkaiwaGuide/Resources/guide.json` — tick **Copy items if needed** and
   make sure it lands in **Target Membership → AkaiwaGuide**, otherwise
   `Bundle.main.url(forResource:)` returns nil at launch.
5. ⌘R.

## Regenerating the data

`guide.json` is generated from the same source as the website, so the app and the
site can never disagree:

```bash
make app-data      # rewrites app/AkaiwaGuide/Resources/guide.json
```

Never hand-edit `guide.json`. Edit `src/data.py` and regenerate.

## What's implemented

- Zone → crag → route browsing, tap a route for its description
- Searchable route index, diacritic-insensitive (typing `fudo` finds Fudō) and
  matching Japanese names and grades, with trad/sport filter chips
- Map of every crag with verified coordinates, colour-coded by zone, plus
  "Directions" handing off to Apple Maps
- Safety tab carrying the fixed-gear, collapse and urushi warnings

## Not implemented

- **Topo images.** The website's linked topo viewer is the better experience and
  it already works offline as an installed PWA. Porting it means bundling
  `docs/topo/` (~3.5 MB) and reimplementing the highlight overlay in SwiftUI.
- Offline maps. MapKit needs a network connection for tiles; the PWA has the same
  limit. Screenshot the map before you lose signal.

## Honestly, use the PWA first

Open https://thanakijwanavit.github.io/otaru/ on the iPhone, then Share →
**Add to Home Screen**. You get an icon, no browser chrome, and the full guide
including every topo diagram cached for offline use — which is what matters at
Akaiwa, where there is no signal. This native app is only worth building if you
want features the web can't do.
