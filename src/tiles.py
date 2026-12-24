"""Fetch the GSI map tiles around the cliffs once, so the map is served from the site itself and works offline.
  uv run -q --with pillow python src/tiles.py     writes src/tiles/{std,pale,seamlessphoto}/z/x/y.webp"""
import io, math, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WEST, SOUTH, EAST, NORTH = 140.9760, 43.2285, 141.0085, 43.2435   # the same box as in mapjs.py

def tile(lat, lng, z):
    n = 2 ** z; r = math.radians(lat)
    return int((lng + 180) / 360 * n), int((1 - math.asinh(math.tan(r)) / math.pi) / 2 * n)

def jobs():
    for z in range(14, 18):
        x0, y0 = tile(NORTH, WEST, z); x1, y1 = tile(SOUTH, EAST, z)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                yield "std", "png", z, x, y
                yield "pale", "png", z, x, y
                yield "seamlessphoto", "jpg", z, x, y

def get(job):
    name, ext, z, x, y = job; out = os.path.join(HERE, "tiles", name, str(z), str(x), f"{y}.webp")
    if os.path.exists(out): return 0
    raw = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{name}/{z}/{x}/{y}.{ext}", timeout=20).read()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.save(out, "WEBP", quality=62 if name == "std" else 58, method=6); return os.path.getsize(out)

if __name__ == "__main__":
    todo = list(jobs())
    with ThreadPoolExecutor(8) as pool: print(len(todo), "tiles", sum(pool.map(get, todo)) // 1024, "KB new")
