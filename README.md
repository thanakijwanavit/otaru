# Otaru Akaiwa Climbing Guide · 小樽赤岩クライミングガイド

**Website → https://otaru-climbing.tenxor.sh/**

English translation and reorganisation of the *Akaiwa Climbing Guidebook* (赤岩クライミングガイドブック, 2014) — Hokkaido's largest climbing area, 194 routes across six zones, four kilometres north of Otaru.

- All grades converted from YDS to **French sport grades**, originals retained
- All 88 original guidebook pages included as scans, with the fold-out route topos
- **Site-wide search** — press `/` anywhere; matches English, Japanese and grades, and ignores macrons (`fudo` finds Fudō)
- **Topo diagrams paired with the routes** — each crag's diagram is auto-isolated from the scanned spread and shown beside its route table, with an English key replacing the Japanese legend; tapping a route highlights the guidebook's own red trad / blue sport lines
- **Trad / sport filter** on both the route list and the maps, derived from the guidebook's own protection notes (92 sport, 118 trad, 3 either, 10 top-rope, 9 boulder)
- **Interactive maps** — every crag on one map, plus a map on each zone page, with directions from each pin
- Filterable index of every route by grade, type and zone
- Works offline-ish: no CDN dependencies except map tiles and webfonts

## Contents

| Path | What |
|---|---|
| `docs/` | The website |
| `docs/img/` | Page scans (committed input, not generated) |
| `src/` | Python that builds the site |
| `tests/` | Browser tests |
| `guide/AKAIWA.md` | Single-file Markdown edition of the whole guide |
| `CLAUDE.md` | Working notes: conventions, dead ends, what's unfinished |
| `NOTICE.md` | Copyright terms and permissions |

## Building

```bash
make install    # deps (also needs tesseract-ocr + tesseract-ocr-jpn)
make topos      # regenerate topo diagrams — slow, only if scans/topo.py change
make site       # regenerate the site into docs/
make test       # browser tests
make serve      # preview on localhost:8000
```

Route content lives in `src/data.py`. Edit it, run `make site`, commit `docs/`.

Then publish it, on m128: `python3 -B ~/ai/scripts/demo-site/demo_site.py update otaru-climbing docs`. The old
github.io address still serves `docs/` from `main` and forwards new visitors; readers with the offline copy keep it.

## Source and rights

Published 31 July 2014 by the Akaiwa Guidebook Council (赤岩クライミングガイドブック作成協議会), representative **Atsuhiko Tonohira** (殿平厚彦). ISBN 978-4-89391-720-1.

The Council released the guidebook as free PDF data in March 2026 and has given permission for this English edition to be published. **Copyright is not waived** and remains with the original authors. Commercial use requires their written permission: tonohira@hotmail.com

## Warning

Climbing at Akaiwa is dangerous. Much of the fixed protection is decades-old rusted iron, several walls are actively collapsing, and the guidebook records seven fatalities. Neither the original authors nor this translation accept any liability. Carry a rack, test everything, wear a helmet.
