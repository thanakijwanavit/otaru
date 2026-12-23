# -*- coding: utf-8 -*-
"""Isolate each crag's topo diagram from the scanned spread and extract the
printed route lines as separate transparent layers.

The guidebook draws alpine routes in red and free routes in blue. Those lines
are the only reliable machine-readable link between a route and the picture, so
they are extracted by colour and used as highlight overlays. Nothing is
invented: if a line cannot be found, the crag simply shows the plain scan.
"""
import cv2, numpy as np, os, json

GREEN = ((35, 80, 80), (85, 255, 255))          # vegetation fill in the diagrams
RED   = [((0, 105, 65), (11, 255, 255)), ((167, 105, 65), (180, 255, 255))]
BLUE  = [((94, 80, 55), (132, 255, 255))]


def diagram_box(img, pad=0.012):
    """Bounding box of the illustrated diagram, found via its green fill."""
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, GREEN[0], GREEN[1])
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    big = [s for s in stats[1:] if s[4] > 0.0035 * w * h]
    if not big:
        return None
    x0 = min(s[0] for s in big); y0 = min(s[1] for s in big)
    x1 = max(s[0] + s[2] for s in big); y1 = max(s[1] + s[3] for s in big)
    x0 = max(0, x0 - int(pad * w)); y0 = max(0, y0 - int(pad * h))
    x1 = min(w, x1 + int(pad * w)); y1 = min(h, y1 + int(pad * h))
    if (x1 - x0) < 0.18 * w or (y1 - y0) < 0.18 * h:
        return None
    return x0, y0, x1, y1


def _mask(hsv, ranges):
    m = None
    for lo, hi in ranges:
        cur = cv2.inRange(hsv, lo, hi)
        m = cur if m is None else (m | cur)
    return m


def line_masks(diag, min_area=70):
    """Return (red_mask, blue_mask, stats) for the printed route lines."""
    hsv = cv2.cvtColor(diag, cv2.COLOR_BGR2HSV)
    out = {}
    for name, ranges in (("red", RED), ("blue", BLUE)):
        m = _mask(hsv, ranges)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((4, 4), np.uint8))
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
        clean = np.zeros_like(m)
        kept = 0
        for i in range(1, n):
            _, _, ww, hh, area = stats[i]
            # letters are small, a line of text is flat and dense, a label is a filled box: none is a route line
            fill = area / (ww * hh)
            if area >= min_area and max(ww, hh) >= 34 and not (min(ww, hh) >= 14 and fill > .5) and not (hh <= 26 and fill > .25):
                clean[lab == i] = 255
                kept += 1
        out[name] = (clean, kept, int(clean.sum() // 255))
    return out


def layer_png(mask, colour, path, thicken=2):
    """Write a transparent PNG containing just the coloured lines."""
    if thicken:
        mask = cv2.dilate(mask, np.ones((thicken, thicken), np.uint8))
    h, w = mask.shape
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 0] = colour[0]; rgba[..., 1] = colour[1]; rgba[..., 2] = colour[2]
    rgba[..., 3] = mask
    cv2.imwrite(path, rgba, [cv2.IMWRITE_PNG_COMPRESSION, 9])


def build(src_dir, out_dir, jobs, boxes, photos, max_w=1500):
    """jobs: list of (crag_id, image_file). Returns metadata dict."""
    os.makedirs(out_dir, exist_ok=True)
    meta = {}
    for crag_id, fn in jobs:
        p = os.path.join(src_dir, fn)
        if not os.path.exists(p):
            continue
        im = cv2.imread(p)
        box = diagram_box(im)
        if not box:
            continue
        # the whole drawing, set by eye for each crag: the tops carry the route numbers
        x0, y0, x1, y1 = (hand or found for hand, found in zip(boxes.get(crag_id, (None,) * 4), box))
        diag = im[y0:y1, x0:x1]
        plain = im.copy()
        for a, b, c, d in photos.get(crag_id, ()): plain[b:d, a:c] = 255   # a photo on the page has no printed lines
        plain = plain[y0:y1, x0:x1]
        if diag.shape[1] > max_w:
            s = max_w / diag.shape[1]
            diag = cv2.resize(diag, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            plain = cv2.resize(plain, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        masks = line_masks(plain)
        red_px = masks["red"][2]; blue_px = masks["blue"][2]
        if red_px + blue_px < 260 and crag_id not in photos:          # no usable printed lines
            continue
        base = f"{crag_id}"
        cv2.imwrite(os.path.join(out_dir, base + ".jpg"), diag,
                    [cv2.IMWRITE_JPEG_QUALITY, 80, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
        if red_px >= 130:
            layer_png(masks["red"][0], (40, 20, 255), os.path.join(out_dir, base + "-trad.png"))
        if blue_px >= 130:
            layer_png(masks["blue"][0], (255, 170, 20), os.path.join(out_dir, base + "-sport.png"))
        meta[crag_id] = {
            "img": base + ".jpg",
            "w": diag.shape[1], "h": diag.shape[0],
            "trad": red_px >= 130, "sport": blue_px >= 130,
            "src": fn,
        }
    return meta
