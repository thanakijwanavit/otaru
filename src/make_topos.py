#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the cropped topo diagrams and their route-line overlay layers.

Reads the committed page scans from docs/img/full and writes to build/topo.
Slow (OCR verification per crag), so it is a separate step from the site build.

    python src/make_topos.py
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
OUT = os.path.join(ROOT, "build", "topo")
META = os.path.join(ROOT, "build", "topo_meta.json")

# Crags whose first image is not the topo diagram (a photo or a rotated
# fold-out), so a better source page is named explicitly.
SOURCE_OVERRIDES = {
    "west-wall": "west-02.jpg",
    "bigwall-right": "east-wall-topo-right-1.jpg",
}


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
    meta = build_topos(IMG_FULL, OUT, jobs)
    with open(META, "w") as fh:
        json.dump(meta, fh, indent=0)
    print(f"topos: {len(meta)} of {len(jobs)} candidate crags")
    missing = [c for c, _ in jobs if c not in meta]
    if missing:
        print("no drawn diagram (photo topo or none):", ", ".join(missing))


if __name__ == "__main__":
    main()
