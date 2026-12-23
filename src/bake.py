"""Bake the relief of the Akaiwa coast from the open tiles of GSI Japan into src/coast/.

Run once, on a machine with numpy and Pillow, in an empty scratch folder:  python3 bake.py <out-dir>
Source: Geospatial Information Authority of Japan (国土地理院), dem1a/dem5b/dem elevation tiles, seamlessphoto.
Heights are stored as decimetres in two channels (red * 256 + green) of a lossless picture.
"""
import json, math, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "coast"); OUT.mkdir(exist_ok=True)
CACHE = Path("tiles"); CACHE.mkdir(exist_ok=True)

def tile(layer, z, x, y):
    p = CACHE / f"{layer}-{z}-{x}-{y}"
    if not p.exists():
        ext = "jpg" if layer == "seamlessphoto" else "png"
        try:
            data = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}", timeout=30).read()
        except urllib.error.HTTPError:
            data = b""
        p.write_bytes(data)
    return Image.open(p).convert("RGB") if p.stat().st_size else None

def mosaic(layer, z, x0, y0, w, h, fill):
    im = Image.new("RGB", (w * 256, h * 256), fill)
    todo = [(x, y) for y in range(h) for x in range(w)]
    with ThreadPoolExecutor(8) as pool:
        for (x, y), t in zip(todo, pool.map(lambda c: tile(layer, z, x0 + c[0], y0 + c[1]), todo)):
            if t: im.paste(t, (x * 256, y * 256))
    return im

def height(layer, z, x0, y0, w, h):
    a = np.asarray(mosaic(layer, z, x0, y0, w, h, (128, 0, 0)), dtype=np.int64) @ np.array([65536, 256, 1])
    return np.where(a == 1 << 23, np.nan, np.where(a > 1 << 23, a - (1 << 24), a) * .01).astype("f4")

def resize(a, size):
    ok = np.isfinite(a)
    f = Image.Resampling.BOX if size[0] < a.shape[1] else Image.Resampling.BILINEAR
    v = np.asarray(Image.fromarray(np.where(ok, a, 0).astype("f4")).resize(size, f))
    w = np.asarray(Image.fromarray(ok.astype("f4")).resize(size, f))
    return np.where(w > .4, v / np.maximum(w, .01), np.nan)

def save(name, h, w):
    d = np.clip(np.round(np.where(np.isfinite(h), h + 0, -4) * 5) * 2 + 40, 0, 65535).astype(int)   # 20 cm steps, sea floor at -4 m
    Image.fromarray(np.dstack([d >> 8, d & 255, d * 0]).astype("u1")).resize(d.shape[::-1]).save(OUT / f"{name}.webp", lossless=True, method=6)

def bake(name, z, x0, y0, w, h, layers, photo_z, sizes, photos):
    size = (w * 256, h * 256)
    full = np.full(size[::-1], np.nan, "f4")
    for layer, lz in layers:
        k = 2 ** (z - lz)
        ax, ay = x0 // k, y0 // k
        aw, ah = (x0 + w - 1) // k - ax + 1, (y0 + h - 1) // k - ay + 1
        a = height(layer, lz, ax, ay, aw, ah)
        s = 256 // k
        a = a[(y0 - ay * k) * s:][:h * s, (x0 - ax * k) * s:][:, :w * s]
        full = np.where(np.isfinite(full), full, resize(a, size))
        print(name, layer, f"{np.isfinite(full).mean():.2f} filled", np.nanmax(full))
    for tag, s in sizes: save(f"{name}-height{tag}", resize(full, s), w)
    k = 2 ** (photo_z - z)
    pic = mosaic("seamlessphoto", photo_z, x0 * k, y0 * k, w * k, h * k, (20, 50, 66))
    for tag, s, q in photos: pic.resize(s, Image.Resampling.LANCZOS).save(OUT / f"{name}-photo{tag}.webp", quality=q, method=6)
    return dict(z=z, x=x0, y=y0, w=w, h=h, heights={t or "full": s for t, s in sizes})

near = bake("near", 17, 116861, 48039, 14, 9, [("dem1a_png", 17), ("dem5b_png", 15), ("dem_png", 14)], 18,
            [("", (1120, 720)), ("-s", (560, 360))], [("", (3584, 2304), 78), ("-s", (1792, 1152), 76)])
far = bake("far", 14, 14605, 6002, 7, 6, [("dem_png", 14)], 14, [("", (280, 240))], [("", (1120, 960), 74)])
(OUT / "coast.json").write_text(json.dumps(dict(near=near, far=far)))
for p in sorted(OUT.iterdir()): print(p.name, p.stat().st_size // 1024, "KB")
