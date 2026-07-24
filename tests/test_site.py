#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Browser tests for the built site.

    make test          (or: python tests/test_site.py)

Serves docs/ and drives it with headless Chromium. Every check here caught a
real bug at some point; keep them.
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
PORT = 8899
BASE = f"http://127.0.0.1:{PORT}/"

PAGES = [
    "index.html", "routes.html", "map.html", "access.html", "history.html",
    "pages.html", "zone-naka.html", "zone-west.html", "zone-towers.html",
    "zone-koganto.html", "zone-ridges.html", "zone-bigwall.html",
]

# Protection tallies are derived, not hand-written, so they are worth asserting.
EXPECTED_PRO = {"sport": 92, "trad": 118, "mixed": 3, "toprope": 10, "boulder": 9}

fails = []


def chk(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def run(pw):
    br = pw.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
    pg = br.new_page(viewport={"width": 1400, "height": 950})
    errs, bad_status = [], []
    pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
    pg.on("response", lambda r: bad_status.append(r.url.split("/")[-1])
          if r.status >= 400 and "127.0.0.1" in r.url else None)

    print("\n== pages load cleanly")
    for f in PAGES:
        errs.clear(); bad_status.clear()
        pg.goto(BASE + f); pg.wait_for_timeout(1300)
        chk(not errs and not bad_status, f"{f:20} js={errs or 0} http={bad_status or 0}")

    print("\n== trad/sport filtering")
    pg.goto(BASE + "routes.html"); pg.wait_for_timeout(700)
    total = pg.locator("#idx tbody tr").count()
    chk(total > 200, f"{total} route rows")
    for v, exp in EXPECTED_PRO.items():
        pg.click(f'.chip[data-v="{v}"]'); pg.wait_for_timeout(320)
        got = pg.locator("#idx tbody tr:not(.hid)").count()
        chk(got == exp, f"{v:8} -> {got} (expected {exp})")
        pg.click(f'.chip[data-v="{v}"]'); pg.wait_for_timeout(180)
    chk(pg.locator("#idx tbody tr:not(.hid)").count() == total, "filters clear")

    print("\n== search")
    pg.goto(BASE + "index.html"); pg.wait_for_timeout(500)
    pg.keyboard.press("/"); pg.wait_for_timeout(400)
    chk(pg.locator("#sr.on").count() == 1, "'/' opens search")
    # macron folding: typing plain ascii must still find the accented name
    for q, expect in [("magnitude", "Magnitude"), ("fudo", "Fud"),
                      ("sohyo", "S\u014dhy\u014d"), ("\u5929\u5b89\u9580", "Tiananmen"),
                      ("6c", ""), ("8a", "")]:
        pg.fill("#sr input", q); pg.wait_for_timeout(320)
        n = pg.locator(".sres a").count()
        top = pg.locator(".sres a").first.inner_text() if n else ""
        chk(n >= 1 and (not expect or expect.lower() in top.lower()),
            f"search '{q}' -> {n} hits")
    pg.keyboard.press("Escape")

    print("\n== map")
    pg.goto(BASE + "map.html"); pg.wait_for_timeout(2200)
    n = pg.locator(".leaflet-marker-icon").count()
    chk(n >= 10, f"{n} map pins")
    pos = pg.evaluate(
        "Array.from(document.querySelectorAll('.leaflet-marker-icon'))"
        ".map(e=>{var r=e.getBoundingClientRect();return Math.round(r.x)+','+Math.round(r.y)})")
    chk(len(pos) == len(set(pos)), "no two pins stack on the same spot")
    pg.evaluate("window.__err=null;addEventListener('error',e=>window.__err=e.message)")
    pg.click('.mapfilter .chip[data-v="sport"]'); pg.wait_for_timeout(700)
    chk(pg.evaluate("window.__err") is None, "map filter throws no error")

    print("\n== topo linking")
    pg.goto(BASE + "zone-naka.html#tobira"); pg.wait_for_timeout(1300)
    chk(pg.locator("#tobira").evaluate("e=>e.open"), "deep link opens the crag")
    chk(pg.locator("#tobira .topostage").count() == 1, "topo renders")
    pg.locator('#tobira tr.rt-row[data-n="4"]').click(); pg.wait_for_timeout(500)
    chk("hl-sport" in pg.locator("#tobira .topostage").get_attribute("class"),
        "sport route highlights the blue lines")
    chk(pg.locator('#tobira .topokey li[data-n="4"].on').count() == 1,
        "English key entry highlights")
    pg.locator('#tobira tr.rt-row[data-n="1"]').click(); pg.wait_for_timeout(400)
    chk("hl-trad" in pg.locator("#tobira .topostage").get_attribute("class"),
        "trad route highlights the red lines")

    print("\n== internal links resolve")
    bad = []
    for f in PAGES:
        pg.goto(BASE + f); pg.wait_for_timeout(350)
        for h in pg.evaluate(
                "Array.from(document.querySelectorAll('a[href]')).map(a=>a.getAttribute('href'))"):
            if not h or h.startswith(("http", "mailto:", "#")):
                continue
            if not os.path.exists(os.path.join(DOCS, h.split("#")[0])):
                bad.append(h)
    chk(not bad, f"broken links: {sorted(set(bad)) or 'none'}")

    print("\n== mobile 390px: no horizontal overflow")
    pg.set_viewport_size({"width": 390, "height": 844})
    for f in PAGES:
        errs.clear()
        pg.goto(BASE + f); pg.wait_for_timeout(1200)
        w = pg.evaluate("document.documentElement.scrollWidth")
        chk(w <= 395 and not errs, f"{f:20} scrollWidth {w}")

    br.close()


def main():
    if not os.path.exists(os.path.join(DOCS, "index.html")):
        raise SystemExit("docs/index.html missing - run `make site` first")
    from playwright.sync_api import sync_playwright
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)],
                           cwd=DOCS, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
    try:
        time.sleep(2)
        with sync_playwright() as pw:
            run(pw)
    finally:
        srv.terminate()
    print("\n" + ("FAILURES:\n  " + "\n  ".join(fails) if fails else "ALL PASSED"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
