"""Work out when the steep ground around each verified pin is in the sun, from the baked relief.

python3 src/sun.py   writes src/coast/sun.json: for the middle of each month, every 15 minutes, the share (0-9)
of the steep cells within 60 m of the pin that the sun reaches. A 2.8 m grid: big shapes only, no corners or roofs.
"""
import json, math
from datetime import date
from pathlib import Path
import numpy as np
from PIL import Image
from data import ZONES

HERE = Path(__file__).parent / "coast"
LAT, LNG, TZ = 43.2370, 140.9925, 9

def sun(day, hour):
    """Azimuth (from north, clockwise) and altitude in radians. NOAA's short formula; hour is Japan time."""
    g = 2 * math.pi / 365 * (day - 1 + (hour - 12) / 24)
    eq = 229.18 * (.000075 + .001868 * math.cos(g) - .032077 * math.sin(g) - .014615 * math.cos(2 * g) - .040849 * math.sin(2 * g))
    dec = .006918 - .399912 * math.cos(g) + .070257 * math.sin(g) - .006758 * math.cos(2 * g) + .000907 * math.sin(2 * g) - .002697 * math.cos(3 * g) + .00148 * math.sin(3 * g)
    ha = math.radians((hour * 60 + eq + 4 * LNG - 60 * TZ) / 4 - 180)
    la = math.radians(LAT)
    alt = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha))
    az = math.atan2(-math.sin(ha) * math.cos(dec), math.sin(dec) * math.cos(la) - math.cos(dec) * math.cos(ha) * math.sin(la))
    return az % (2 * math.pi), alt

def main():
    m = json.loads((HERE / "coast.json").read_text())["near"]
    a = np.asarray(Image.open(HERE / "near-height.webp").convert("RGB")).astype(int)
    h = np.maximum((a[..., 0] * 256 + a[..., 1] - 40) / 10, 0)
    rows, cols = h.shape
    cell = 40075016.7 * math.cos(math.radians(LAT)) / 2 ** m["z"] * m["w"] / cols
    gy, gx = np.gradient(h, cell)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    nx, ny, nz = -gx, gy, 1.0     # east, north, up
    out = {}
    for c in (c for z in ZONES for c in z["crags"]):
        if not c["map"] or c["map"] in out: continue
        lat, lng = map(float, c["map"].split(","))
        n = 2 ** m["z"]
        px = ((lng + 180) / 360 * n - m["x"]) / m["w"] * cols
        py = ((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) * n / 2 - m["y"]) / m["h"] * rows
        yy, xx = np.mgrid[0:rows, 0:cols]
        near = np.hypot(xx - px, yy - py) * cell < 60
        pick = near & (slope > min(50, np.percentile(slope[near], 80)))
        y, x = np.nonzero(pick)
        months = []
        for month in range(1, 13):
            day = date(2026, month, 15).timetuple().tm_yday
            line = ""
            for q in range(96):
                az, alt = sun(day, q / 4)
                if alt < .01: line += "."; continue
                e, no, up = math.sin(az) * math.cos(alt), math.cos(az) * math.cos(alt), math.sin(alt)
                lit = nx[y, x] * e + ny[y, x] * no + nz * up > 0
                t = np.concatenate([np.arange(2, 40, 1.0), np.geomspace(40, 420, 60)])   # cells along the ray
                k = math.cos(alt)
                xs = np.clip(np.round(x[:, None] + t * math.sin(az)), 0, cols - 1).astype(int)
                ys = np.clip(np.round(y[:, None] - t * math.cos(az)), 0, rows - 1).astype(int)
                lit &= (h[ys, xs] <= h[y, x][:, None] + 1 + t * cell * math.tan(alt)).all(1)
                line += str(min(9, int(lit.mean() * 10)))
            months.append(line)
        out[c["map"]] = dict(alt=round(float(h[int(py), int(px)])), cells=int(len(x)), months=months)
        print(c["id"], out[c["map"]]["alt"], "m", len(x), "cells;", "Jun", months[5].strip("."), "| Oct", months[9].strip("."))
    (HERE / "sun.json").write_text(json.dumps(out, separators=(",", ":")))

if __name__ == "__main__": main()
