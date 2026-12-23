#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the cropped topo diagrams and their route-line overlay layers.

Reads the committed page scans from docs/img/full and writes to docs/topo.
A separate step from the site build:

    uv run -q --with opencv-python-headless --with numpy python src/make_topos.py
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data import ZONES
from protection import annotate
from topo import build as build_topos

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_FULL = os.path.join(ROOT, "docs", "img", "full")
OUT = os.path.join(ROOT, "docs", "topo")
META = os.path.join(ROOT, "src", "topo_meta.json")

# Crags whose first image is not the topo diagram (a photo or a rotated
# fold-out), so a better source page is named explicitly.
SOURCE_OVERRIDES = {
    "west-wall": "west-02.jpg",
    "bigwall-right": "east-wall-topo-right-1.jpg",
}


# Where the drawing lies on its scan: left, top, right, bottom. None = found by its green ground.
BOXES = {
    "tobira": (None, 235, None, None), "naka-chimney": (None, 295, None, None), "naka-risu": (None, 204, None, None),
    "double-band": (None, 272, None, None), "oku-risu": (None, 295, None, None), "oku-chimney": (None, 278, None, None),
    "fireman": (60, 180, 640, 862), "kannon": (None, 228, None, None), "tricouni": (80, 110, 1440, 885),
    "yondan": (170, 262, 625, 915), "neko": (85, 252, 690, 905), "uma": (100, 235, 680, 870), "pinnacle": (85, 100, 640, 1010),
    "east-chimney": (60, 235, 1480, 850), "table": (50, 90, 1480, 1000), "ebisu": (60, 140, 705, 985), "daikoku": (60, 95, 1430, 985),
    "fudo": (None, 104, None, None), "minazuki-ridge": (80, 110, 725, 995), "maten": (None, 90, None, None), "mado": (75, 98, 650, 1000),
    "doryoku": (55, 85, 1465, 1015), "gakkari": (95, 140, 1430, 1015), "belgium": (75, 190, 680, 985),
    "bigwall-left": (85, 60, 1000, None), "bigwall-right": (60, 60, 1010, None), "nishi-oku": (None, 168, None, None),
    "crystal": (105, 148, 650, 815), "face44": (850, 230, 1425, 775),
}


# Photos on those scans. Brown rock and blue sky are not route lines.
PHOTOS = {"doryoku": [(0, 0, 1519, 1075)], "table": [(1060, 610, 1450, 990)], "maten": [(1060, 640, 1480, 1075)]}


def main():
    if not os.path.isdir(IMG_FULL):
        raise SystemExit(f"missing page scans: {IMG_FULL}")
    annotate(ZONES)
    jobs = [
        (c["id"], SOURCE_OVERRIDES.get(c["id"], c["imgs"][0][0]))
        for z in ZONES for c in z["crags"] if c["imgs"]
    ]
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    meta = build_topos(IMG_FULL, OUT, jobs, BOXES, PHOTOS)
    with open(META, "w") as fh:
        json.dump(meta, fh, indent=0)
    print(f"topos: {len(meta)} of {len(jobs)} candidate crags")
    missing = [c for c, _ in jobs if c not in meta]
    if missing:
        print("no drawn diagram (photo topo or none):", ", ".join(missing))


if __name__ == "__main__":
    main()
