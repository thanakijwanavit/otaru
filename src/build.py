# -*- coding: utf-8 -*-
"""Builds the Otaru Akaiwa static site from src/data.py, src/web/ and src/coast/ into docs/."""
import hashlib, html, json, os, re, shutil
from PIL import Image
from data import ZONES, PAGES, TIMELINE, GLOSSARY, PARKING
from mapjs import MAP_JS
from protection import annotate, PRO_LABEL, PRO_ORDER
import pwa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC  = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(ROOT, "docs")           # the published site
IMG  = os.path.join(OUT, "img")             # page scans: committed, never regenerated
KEEP = ("img", "topo", "design-book", ".nojekyll", "CNAME")  # topo diagrams come from `make topos`
SITE = "https://otaru-climbing.tenxor.sh/"
WEST_TO_EAST = ["towers", "west", "naka", "koganto", "bigwall", "ridges"]

FREE_SCALE = ["5a","5b","5c","6a","6a+","6b","6b+","6c","6c+","7a","7a+","7b","7b+","7c","7c+","8a","8a+","8b","8b+","8c"]
ALP_SCALE  = ["II","III","III+","IV−","IV","IV+","V−","V","V+","VI−","VI","VI+"]

read = lambda *p: open(os.path.join(SRC, *p), encoding="utf-8").read()
plain = lambda s: re.sub(r"<[^>]+>", "", s).replace("&amp;", "&")
plural = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")

def band(r):
    """The bar a route stands in: a several-pitch route counts at its hardest pitch."""
    best = None
    for pitch in re.split(r" / ", r["grade"]):
        g = pitch.split(" ")[0].split("/")[0].strip("~ ")
        for scale in (FREE_SCALE, ALP_SCALE):
            if g in scale and (best is None or scale.index(g) / len(scale) > best[0]):
                best = (scale.index(g) / len(scale), g)
    return best[1] if best else ""

def histogram(routes, link=False):
    """Bars per grade, split by protection. Buttons that filter, or links to the filtered list."""
    count = {}
    for r in routes: count.setdefault(band(r), {}).setdefault(r["pro"], []).append(r)
    top = max(sum(len(v) for v in c.values()) for g, c in count.items() if g)
    out = []
    for scale, name in ((FREE_SCALE, "French sport grades"), (ALP_SCALE, "Alpine grades")):
        used = [g for g in scale if g in count]
        if not used: continue
        bars = labels = ""
        for g in scale[scale.index(used[0]):scale.index(used[-1]) + 1]:
            c = count.get(g, {}); n = sum(len(v) for v in c.values())
            inner = (f'<span class="c">{n}</span>' if n else "") + "".join(f'<i class="p-{p}" style="--n:{len(c[p])}"></i>' for p in PRO_ORDER if p in c)
            say = f'{plural(n, "route")} at {g}'
            bars += f'<a href="routes.html#g={g}" aria-label="{say}">{inner}</a>' if link and n else f'<button data-b="{g}" aria-pressed="false" aria-label="{say}"{"" if n else " disabled"}>{inner}</button>' if not link else "<span></span>"
            labels += f"<span>{g}</span>"
        out.append(f'<div><div class="bars" style="--u:calc((var(--h,210px) - 26px)/{top})">{bars}</div><div class="scale" aria-hidden="true">{labels}</div><h4>{name}</h4></div>')
    return f'<div class="hist{" one" if len(out) == 1 else ""}">{"".join(out)}</div>'

def pro(p, text=None): return f'<span class="pro p-{p}">{text or PRO_LABEL[p][0]}</span>'

ICONS = """<svg hidden><symbol id="i-x" viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19"/></symbol><symbol id="i-search" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></symbol><symbol id="i-menu" viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18"/></symbol><symbol id="i-coast" viewBox="0 0 24 24"><path d="M2 20h20M4 20l5-13 3 6 3-9 5 16"/></symbol><symbol id="i-list" viewBox="0 0 24 24"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></symbol><symbol id="i-left" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></symbol><symbol id="i-right" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></symbol><symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 4v16M4 12h16"/></symbol><symbol id="i-minus" viewBox="0 0 24 24"><path d="M4 12h16"/></symbol><symbol id="i-moon" viewBox="0 0 24 24"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/></symbol></svg>"""
icon = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'

# The guide moved to otaru-climbing.tenxor.sh on 23 Dec 2026; the old github.io address forwards there.
# Not for a reader who has the offline copy or the home-screen app: with no signal at the crag a forward opens nothing.
MOVED = r'''<script>if (location.hostname.endsWith("github.io") && !navigator.serviceWorker?.controller && !navigator.standalone && !matchMedia("(display-mode: standalone)").matches) location.replace("https://otaru-climbing.tenxor.sh" + (location.pathname.replace(/^\/otaru(?=\/|$)/, "") || "/") + location.search + location.hash)</script>'''
THEME = """<script>(function(){var t;try{t=localStorage.getItem("akaiwa-theme")}catch(e){}document.documentElement.dataset.theme=t||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")})()</script>"""

MENU = [("index.html", "The coast", "All walls in 3D, with the sun by the hour"), ("routes.html", "Routes", "Every route, by grade, protection and zone"),
        ("map.html", "Map", "Contours, aerial photo and directions"), ("access.html", "Access and safety", "Getting there, hazards, seasons"),
        ("history.html", "History and words", "1926 to 2014, and a glossary"), ("pages.html", "The original book", "88 scanned pages")]

def head(title, desc, page, extra="", cls=""):
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
{MOVED}
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{'' if page == 'index.html' else page}">
<meta property="og:image" content="{SITE}coast/share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{THEME}
<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{pwa.HEAD_TAGS}{extra}<script src="appearance/config.js" defer></script><script src="appearance/launcher.js" defer></script>
</head><body class="{cls}"><a class="skip" href="#main">Skip to the page</a>{ICONS}"""

def bars(cur):
    here = lambda h: ' aria-current="page"' if h == cur else ""
    zone = ' aria-current="page"' if cur.startswith("zone") or cur == "index.html" else ""
    top = f"""<header class="top"><div class="wrap"><a class="mark" href="index.html">Akaiwa <span class="ja" lang="ja">赤岩</span></a>
<nav aria-label="Main">{"" if cur == "index.html" else f'<a href="routes.html"{here("routes.html")}>Routes</a><a href="map.html"{here("map.html")}>Map</a><a href="access.html"{here("access.html")}>Access</a>'}
<button class="searchbtn">{icon("search")}Search <kbd>/</kbd></button><button class="menubtn">{icon("menu")}Menu</button></nav></div></header>"""
    low = f"""<nav class="bar" aria-label="Thumb bar"><a href="index.html"{zone}>{icon("coast")}Coast</a><a href="routes.html"{here("routes.html")}>{icon("list")}Routes</a><button class="searchbtn">{icon("search")}Search</button><button class="menubtn">{icon("menu")}Menu</button></nav>"""
    links = "".join(f'<a href="{h}"><b>{t}</b><span>{d}</span></a>' for h, t, d in MENU)
    return top + low + f"""<dialog id="menu" aria-label="Menu"><button class="x" aria-label="Close menu">{icon("x")}</button><nav>{links}</nav><button class="daynight">{icon("moon")}<span></span></button></dialog>
<div id="sr" role="dialog" aria-modal="true" aria-label="Search"><div class="sbox"><div class="sfield"><input type="search" placeholder="Route, crag or grade" aria-label="Search in English, Japanese or by grade" autocomplete="off" spellcheck="false" enterkeyhint="go"><button class="x" aria-label="Close search">{icon("x")}</button></div><div class="sres"></div></div></div>
<dialog id="route" aria-label="Route"></dialog>
<dialog id="lb" aria-label="Scan"><div class="stage"><img alt=""></div><p class="wait" role="status"></p><div class="lt"><p></p><button aria-label="Close scan">{icon("x")}</button></div><div class="lb"><button data-go="-1" aria-label="Scan before">{icon("left")}</button><button data-z="-1" aria-label="Zoom out">{icon("minus")}</button><button data-z="1" aria-label="Zoom in">{icon("plus")}</button><button data-go="1" aria-label="Next scan">{icon("right")}</button></div></dialog>"""

GSI = '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院 / GSI Japan</a>'
FOOT = f"""</main><footer><div class="wrap">
<div><h2>Source</h2><p>Translated from the <em>Akaiwa Climbing Guidebook</em> (<span lang="ja">赤岩クライミングガイドブック</span>), published 31 July 2014 by the Akaiwa Guidebook Council, representative Atsuhiko Tonohira. ISBN 978-4-89391-720-1.</p></div>
<div><h2>Rights</h2><p>The Council released the guidebook as free PDF data in March 2026 and has given permission for this English edition. Copyright remains with the original authors. Commercial use requires their permission: <a href="mailto:tonohira@hotmail.com">tonohira@hotmail.com</a>.</p></div>
<div><h2>Warning</h2><p>Climbing at Akaiwa is dangerous. Much fixed protection is decades-old rusted iron, several walls are actively collapsing, and the guidebook records seven fatalities. Neither the original authors nor this translation accept any liability. Carry a rack, test everything, wear a helmet.</p></div>
<div><h2>Relief</h2><p>Made from elevation and aerial photo tiles of {GSI}, processed for this guide. Steep rock is coloured by rule, not photographed. Do not navigate by it.</p></div>
</div></footer><script src="app.js"></script></body></html>"""

def still(name, alt="", lazy=True, tall_only=False):
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    if tall_only: return f'<img src="coast/{name}-tall.webp" alt="{alt}" width="900" height="1400"{load}>'
    return f'<picture><source media="(max-width:800px)" srcset="coast/{name}-tall.webp" width="900" height="1400"><img src="coast/{name}.webp" alt="{alt}" width="1920" height="1080"{load}></picture>'

def figs(imgs):
    return '<div class="figs">' + "".join(f'<figure class="fig"><img src="img/web/{f}" data-full="img/full/{f}" alt="{c}" loading="lazy"><figcaption>{c}</figcaption></figure>' for f, c in imgs) + "</div>" if imgs else ""

def opener(z):
    """The book opens each zone on a right-hand page; the left half of the scan is empty paper. Shown is the page, the full scan stays one click away."""
    f = z["hero"].replace(".jpg", "-page.jpg"); scan = Image.open(os.path.join(IMG, "full", z["hero"])).convert("RGB"); w, h = scan.size
    scan.crop((round(w * .507), 5, w - 5, h - 3)).save(os.path.join(IMG, "web", f), quality=86)
    c = plain(z["en"]) + ", from the book"
    return f'<figure class="fig opener"><img src="img/web/{f}" data-full="img/full/{z["hero"]}" alt="{c}" loading="lazy"><figcaption>{c}</figcaption></figure>'

def route_rows(crag, zone, with_zone=False):
    out = []
    for i, r in enumerate(crag["routes"], 1):
        p, k = r["pro"], "alpine" if r["kind"] == "alpine" else r["kind"]
        find = html.escape(plain(f'{r["n"]} {r["en"]} {r["ja"]} {r["grade"]} {r["orig"]}'), quote=True)
        where = f'<span class="rzone"><a href="zone-{zone["id"]}.html#{crag["id"]}">{crag["en"]}, {zone["en"]}</a></span>' if with_zone else ""
        stars = f' <span class="stars" role="img" aria-label="{r["stars"]} of 3 stars">{"★" * r["stars"]}</span>' if r["stars"] else ""
        out.append(f'<tr class="rt-row p-{p}" data-i="{i}" data-n="{r["n"]}" data-c="{crag["id"]}" data-k="{k}" data-p="{p}" data-b="{band(r)}" data-z="{zone["id"]}" data-s="{find}">'
            f'<td class="rnum"><span class="numlink" role="button" tabindex="0" aria-label="Open route {r["n"]}, {html.escape(plain(r["en"]), quote=True)}">{r["n"]}</span></td>'
            f'<td class="rname">{r["en"]}{f"""<span class="ja" lang="ja">{r["ja"]}</span>""" if r["ja"] else ""}{stars}</td>'
            f'<td class="rgrade">{r["grade"]}{f"""<span class="orig">{r["orig"]}</span>""" if r["orig"] else ""}</td>'
            f'<td class="rmeta">{pro(p)}{pro("aid", "Aid") if r.get("aid") else ""}{f"<span>{r["length"]}</span>" if r["length"] else ""}{where}</td>'
            f'<td class="rnote">{r["note"]}</td></tr>')
    return "".join(out)

def route_table(rows, ident=""):
    return f'<table class="rt"{ident}><thead><tr><th>Number</th><th>Route</th><th>Grade</th><th>Protection, length</th><th>Notes</th></tr></thead><tbody>{rows}</tbody></table>'

def topo_pane(c, meta):
    keys = "".join(f'<li class="p-{r["pro"]}" data-i="{i}" data-n="{r["n"]}" data-p="{r["pro"]}"><button aria-label="{r["n"]}, {html.escape(plain(r["en"]), quote=True)}, {r["grade"]}">{r["n"]}</button></li>' for i, r in enumerate(c["routes"], 1))
    key = f'<div class="topokey"><ol>{keys}</ol></div><div class="picked" aria-live="polite"></div>'
    m = meta.get(c["id"])
    if not m: return f'<figure class="topofig">{key}</figure>', False
    layers = btns = ""
    for f in ("trad", "sport"):
        if m[f]:
            layers += f'<img class="layer l-{f}" src="topo/{c["id"]}-{f}.png" alt="" loading="lazy">'
            btns += f'<button class="p-{f}" data-g="{f}" aria-pressed="false">Light {f} lines</button>'
    return (f'<figure class="topofig"><div class="topostage"><img class="base" src="topo/{m["img"]}" data-full="img/full/{m["src"]}" alt="Topo of {plain(c["en"])}, drawn in the guidebook" loading="lazy" width="{m["w"]}" height="{m["h"]}">{layers}</div>'
            f'<div class="topobar">{btns}<button class="zoom" data-full="img/full/{m["src"]}">Full scan</button></div>{key}</figure>'), bool(btns) or "photo"

def topo_hint(has):
    if has == "photo": return '<p class="quiet">This page is a photograph of the whole slope. The book prints names on it and no route lines.</p>'
    if has: return '<p class="quiet">The circles on the drawing carry the same numbers as the list. Tap a number: the guidebook’s own red trad or blue sport lines light up, all of that family together, and the printed number tells you which one is yours. No single line is guessed.</p>'
    return '<p class="quiet">This topo is a photograph, so its lines cannot be lit. The numbers on the picture match the list.</p>'

def map_points(crags, base=""):
    """Pins from crags that share a point; the parking joins them."""
    pts = {}
    for z, c in crags:
        if not c["map"]: continue
        lat, lng = map(float, c["map"].split(","))
        p = pts.setdefault(c["map"], {"lat": lat, "lng": lng, "c": z["color"], "a": "near", "z": plain(z["en"]), "items": [], "pro": {k: 0 for k in PRO_LABEL}})
        if c["acc"] == "exact": p["a"] = "exact"
        p["items"].append({"n": plain(c["en"]), "u": f'{base and base.format(z["id"])}#{c["id"]}', "r": plural(len(c["routes"]), "route"), "pro": c["pro_tally"]})
        for k, v in c["pro_tally"].items(): p["pro"][k] += v
    lat, lng = map(float, PARKING.split(","))
    park = {"lat": lat, "lng": lng, "c": "#0C1F2A", "a": "exact", "park": True, "n": "Akaiwa Pass parking", "z": "Start here, about 20 spaces", "items": []}
    if PARKING in pts: park.update(items=pts.pop(PARKING)["items"], z="Start here. The crags below are close to this point")
    for p in pts.values(): p["n"] = p["items"][0]["n"] if len(p["items"]) == 1 else f'{len(p["items"])} crags, {p["z"]}'
    return [park, *pts.values()]

def map_block(points, mini=False):
    return f'<div class="mapbox"><div id="map"{" class=mini" if mini else ""}></div><div id="mapinfo" aria-live="polite"><h3>Tap a pin</h3><p>Its crags, their routes and the way there appear here.</p></div></div><script src="vendor/leaflet.js"></script><script>window.MAPPTS={json.dumps(points, ensure_ascii=False)};</script><script>{MAP_JS}</script>'

def map_filter(boulder=False):
    return '<div class="mapfilter"><span class="lbl">Show crags with</span>' + "".join(f'<button class="chip p-{v}" data-v="{v}" aria-pressed="false">{t}</button>' for v, t in [("sport", "Sport routes"), ("trad", "Trad routes")] + [("boulder", "Boulders")] * boulder) + "</div>"

MONTHS = "January February March April May June July August September October November December".split()
SEASON = range(4, 12)
SUN_NOTE = "Worked out from a 2.8 m relief for the steep ground within 60 m of the pin. It knows the hills and the big shapes, not trees, corners or roofs."

def sun_box(z, sun):
    """Month by hour for each verified pin of the zone."""
    pins = [c for c in z["crags"] if c["acc"] == "exact" and c["map"] in sun]
    seen = {}; [seen.setdefault(c["map"], c) for c in pins]; pins = list(seen.values())
    if not pins: return ""
    tabs = '<div class="tabs">' + "".join(f'<button data-p="{c["id"]}" aria-pressed="{str(not i).lower()}">{c["en"]}</button>' for i, c in enumerate(pins)) + "</div>" if len(pins) > 1 else f'<p style="margin:0 0 14px">{pins[0]["en"]}</p>'
    tables = ""
    for i, c in enumerate(pins):
        rows = ""
        for m in SEASON:
            line = sun[c["map"]]["months"][m - 1][16:80]     # 04:00 to 20:00
            rows += f'<b>{MONTHS[m - 1][:3]}</b><div class="cells">' + "".join('<i class="n"></i>' if v == "." else f'<i style="--v:{v}"></i>' for v in line) + "</div>"
        tables += f'<div class="suntable" data-p="{c["id"]}"{" hidden" if i else ""} role="img" aria-label="Sun on {plain(c["en"])} by month and hour">{rows}<span></span><div class="hours"><span>4:00</span><span>8:00</span><span>12:00</span><span>16:00</span><span>20:00</span></div></div>'
    book = " The book says the 44 Face stays cool and shaded even in midsummer: that shade is trees." if z["id"] == "west" else ""
    return f'<div class="sunbox"><h3>When the sun is on the wall</h3>{tabs}{tables}<p>{SUN_NOTE}{book}</p></div>'

def write(name, text): open(os.path.join(OUT, name), "w", encoding="utf-8").write(text)

# ------------------------------------------------------------------ pages
def build():
    n_pro = annotate(ZONES)
    if not os.path.isdir(os.path.join(IMG, "full")): raise SystemExit("docs/img/full missing - the page scans are required")
    if not os.path.isdir(os.path.join(OUT, "topo")): raise SystemExit("docs/topo missing - run `make topos`")
    for f in os.listdir(OUT):
        if f in KEEP: continue
        p = os.path.join(OUT, f)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    write(".nojekyll", "")
    write("style.css", read("web", "site.css"))
    write("app.js", read("web", "app.js") + pwa.REGISTER_JS)
    write("home.js", read("web", "home.js"))
    shutil.copy(os.path.join(SRC, "web", "dist", "coast.js"), OUT)
    for a, b in (("vendor", "vendor"), ("coast", "coast"), ("appearance", "appearance"), ("web/fonts", "fonts"), ("tiles", "tiles")): shutil.copytree(os.path.join(SRC, a), os.path.join(OUT, b))
    meta, sun = json.loads(read("topo_meta.json")), json.loads(read("coast", "sun.json"))
    sun = {k: v for k, v in sun.items() if k != PARKING}
    stills = json.loads(read("coast", "stills.json"))

    crags = [(z, c) for z in ZONES for c in z["crags"]]
    routes = [r for _, c in crags for r in c["routes"]]
    count = lambda z: sum(len(c["routes"]) for c in z["crags"])
    byid = {z["id"]: z for z in ZONES}

    # ---- the guide as data, for the relief and the route sheet
    places = []
    for c in dict.fromkeys(c["map"] for _, c in crags if c["map"]):
        lat, lng = map(float, c.split(","))
        places.append({"id": f"p{len(places) + 1}", "lat": lat, "lng": lng, "crags": [k["id"] for _, k in crags if k["map"] == c], **({"park": True} if c == PARKING else {})})
    days = []
    for m in range(12):
        line = next(iter(sun.values()))["months"][m]
        up = [i for i, v in enumerate(line) if v != "."]
        days.append([up[0] / 4, up[-1] / 4])
    guide = {"places": places, "day": days, "sun": sun, "zones": [{**{k: z[k] for k in ("id", "en", "ja", "color", "tag", "lede", "intro")}, "crags": [
        {**{k: c[k] for k in ("id", "en", "ja", "gloss", "map", "acc", "blurb")}, "scans": c["imgs"], "topo": meta.get(c["id"]),
         "routes": [dict(n=r["n"], en=r["en"], ja=r["ja"], g=r["grade"], o=r["orig"], l=r["length"], s=r["stars"], p=r["pro"], a=int(bool(r.get("aid"))), t=r["note"]) for r in c["routes"]]}
        for c in z["crags"]]} for z in ZONES]}
    write("guide.json", json.dumps(guide, ensure_ascii=False, separators=(",", ":")))

    # ---- first page
    picker = [
      ("First day at Akaiwa","zone-naka.html","Naka-Akaiwa — Oku-Risu and Tobira","Beginner-friendly, flat base area, short approach"),
      ("Hard sport clipping","zone-west.html#face44","44 Face","Bell Bottom 6c+, Magnitude 7c+, shaded in summer"),
      ("The single most famous route","zone-naka.html#tobira","Orange, 6c","Hokkaido's first 5.11, led in 1983"),
      ("The hardest thing here","zone-west.html#crystal","The Winged One, 8b+/8c","Yoshida, 1998, Crystal Face"),
      ("Splitter cracks","zone-west.html#nishi-oku","Red Wall Crack into The Fore Play","The crack apprenticeship ladder"),
      ("Beginner multi-pitch","zone-ridges.html#table","Table Ridge, 4 pitches","Sea views, moderate, popular"),
      ("A serious alpine day","zone-bigwall.html","East Big Wall — Satō or Kobayashi","The area's benchmark"),
      ("The longest route","zone-ridges.html#mado","Mado-iwa Ridge, 7 pitches","Finishes through a hole in the rock"),
      ("Best sport route on a tower","zone-ridges.html#daikoku","Soldier Blue, 7c+","11 bolts, long and magnificent"),
      ("Bouldering","zone-naka.html#kani-iwa","Kani-iwa","Gravel landing, many eliminates"),
      ("Winter training","zone-towers.html#winter","Sōhyō Gully and Sky Ridge","Mixed ground and crampon practice"),
      ("A quick after-work session","zone-koganto.html","Eastern Small Towers","Five to fifteen minute approaches"),
    ]
    go = "".join(f'<li><a href="{b}"><span>{a}</span><b>{c}<small>{d}</small></b></a></li>' for a, b, c, d in picker)
    months = "".join(f'<option value="{m}">{MONTHS[m - 1]}</option>' for m in SEASON)
    walls = []
    for z in [byid[i] for i in WEST_TO_EAST]:
        done = set()
        for c in z["crags"]:
            if c["acc"] == "exact" and c["map"] in sun and c["map"] not in done:
                done.add(c["map"]); walls.append((z, c))
    chart = "".join(f'<a href="zone-{z["id"]}.html#{c["id"]}">{c["en"].split(" &amp;")[0]}</a><div class="cells" data-m="{c["map"]}"></div>' for z, c in walls)
    strip = "".join(f'<a href="zone-{i}.html">{still(i, tall_only=True)}<div><b>{byid[i]["en"]}</b><span>{plural(count(byid[i]), "route")}<br>{byid[i]["tag"]}</span></div></a>' for i in WEST_TO_EAST)
    p = head("Akaiwa climbing guide: 194 routes above the Sea of Japan", "English guide to Otaru Akaiwa, Hokkaido's largest climbing area: 194 routes across six zones, translated from the 2014 Japanese guidebook with French grades.", "index.html",
        '<link rel="preload" as="image" href="coast/home.webp" media="(min-width:801px)" fetchpriority="high"><link rel="preload" as="image" href="coast/home-tall.webp" media="(max-width:800px)" fetchpriority="high"><script type="module" src="home.js"></script>', "over") + bars("index.html")
    p += f"""<main id="main"><div class="hold"></div>
<section class="coast" aria-label="The coast in 3D">{still("home", "Relief of the Akaiwa sea cliffs, seen from the water", lazy=False)}<canvas aria-label="3D relief of the coast. The list of walls holds the same places."></canvas>
<div class="pins"></div>
<div class="say"><h1>194 routes above the Sea of Japan</h1><p>Red andesite cliffs, four kilometres north of Otaru. The whole 2014 guidebook, in English.</p><button class="btn sun choose">Choose a wall</button></div>
<div class="sunbar"><output>17:30</output><select aria-label="Month">{months}</select><label><input type="range" min="4" max="20" step="0.25" value="17.5" aria-label="Hour of the day: moves the sun"></label></div>
<p class="src">Relief: {GSI}</p>
<aside class="panel" aria-label="Walls and routes"><button class="grab" aria-label="Make the list taller or shorter"></button><div class="phead"><button class="x back" aria-label="Back" hidden>{icon("left")}</button><h2>Choose a wall</h2><button class="x shut" aria-label="Close the list">{icon("x")}</button></div><div class="pbody"></div></aside>
</section><script type="application/json" id="stills">{json.dumps(stills, separators=(",", ":"))}</script>

<section class="sunny-day"><div class="wrap"><div><h2>Which wall, at what hour?</h2><p style="margin-top:22px">These cliffs face north to the sea. In June the evening sun comes round to them; in October it hardly does. Pick a month.</p><div class="months">{"".join(f'<button data-m="{m}" aria-pressed="false" aria-label="{MONTHS[m - 1]}">{MONTHS[m - 1][:3]}</button>' for m in SEASON)}</div></div>
<div><div class="suntable">{chart}<span></span><div class="hours"></div></div><p class="quiet" style="color:#BFD0D6;margin:22px 0 0">{SUN_NOTE} The book says the 44 Face stays shaded even in midsummer: that shade is trees.</p></div></div></section>

<section><div class="wrap striphead"><h2>Six zones, west to east</h2><p>Parking is in the middle. Five minutes to the first tower, thirty to the last ridge.</p></div><div class="strip">{strip}</div></section>

<section class="bygrade"><div class="wrap"><div class="intro"><h2>What can you climb here?</h2><p>Tap a bar to see its routes. A route with several pitches stands at its hardest one.</p></div>{histogram(routes, link=True)}
<div class="key">{"".join(pro(k, f"{PRO_LABEL[k][0]}, {n_pro[k]}") for k in PRO_ORDER)}</div>
<div class="gradenotes"><p>The guidebook grades free routes in <strong>YDS</strong> and alpine pitches in Japanese <strong lang="ja">級</strong>. This edition leads with <strong>French sport grades</strong> and keeps the original underneath.</p><p><strong>Alpine grades here are rated considerably stiffer than the free grades</strong>, the guidebook says so itself. A “IV” pitch on a rotten ridge is not a sport 6a.</p><p>Sport or trad is derived from the guidebook's own protection notes, not assumed. All of its alpine routes need a rack, and so do the free routes it marks <b>NP</b>, even where the grade looks like a sport grade.</p><p><a class="btn" href="routes.html">See all {len(routes)} entries</a></p></div></div></section>

<section class="go"><div class="wrap"><h2>Where should I go?</h2><ul>{go}</ul></div></section>

<section class="before"><div class="wrap"><h2>Before you go</h2><div><p>Anchors on popular routes have been re-equipped with chemical anchors, but intermediate protection is largely original: rusted pitons and 6 mm bolts, described in the book as essentially scrap iron. Bring cams and nuts on everything, including routes that look bolted.</p><p>There is no water and no bins. Urushi, Japanese poison oak, is strong in the eastern zones. Crows will open your pack.</p><a class="btn line" href="access.html">Read access and safety</a></div></div></section>""" + FOOT
    write("index.html", p)

    # ---- zones
    for z in ZONES:
        name = f'zone-{z["id"]}.html'
        at = WEST_TO_EAST.index(z["id"])
        blocks = []
        for c in z["crags"]:
            pane, has = topo_pane(c, meta)
            tally = "".join(pro(k, f'{c["pro_tally"][k]} {PRO_LABEL[k][0].lower()}') for k in PRO_ORDER if c["pro_tally"].get(k))
            sub = ". ".join(x for x in (c["gloss"], plural(len(c["routes"]), "route")) if x)
            place = f'<a href="https://maps.google.com/?q={c["map"]}" target="_blank" rel="noopener">{"Directions" if c["acc"] == "exact" else "Directions to the nearest known point"}</a>' if c["map"] else "<span>On foot by the trail: no coordinates</span>"
            blocks.append(f"""<details class="crag" id="{c['id']}"><summary><span class="cname">{c['en']}{f'<span class="ja" lang="ja">{c["ja"]}</span>' if c['ja'] else ''}<span class="csub">{sub}</span></span><span class="cmeta">{tally}</span><i class="chev"></i></summary>
<div class="cbody">{f'<p class="cblurb">{c["blurb"]}</p>' if c['blurb'] else ''}<div class="clinks">{place}</div>
<div class="cragwrap"><div>{route_table(route_rows(c, z))}</div><div class="topopane">{pane}{topo_hint(has)}</div></div>{figs(c['imgs'][1:] if has else c['imgs'])}</div></details>""")
        here = [(z, c) for c in z["crags"]]
        points = map_points(here) if any(c["map"] for c in z["crags"]) else None
        box = sun_box(z, sun)
        cap = "" if points else "The book gives no coordinates for these towers. The picture shows the coast west of the pass."
        p = head(f"{z['en']} {z['ja']}, Akaiwa climbing guide", plain(z["lede"]), name, '<link rel="stylesheet" href="vendor/leaflet.css">' if points else "", "over") + bars(name)
        p += f"""<main id="main"><section class="zhero">{still(z["id"], f"Relief of the coast at {plain(z['en'])}", lazy=False)}<div class="wrap"><h1><span class="ja" lang="ja">{z['ja']}</span>{z['en']}</h1><p>{z['lede']}</p><p class="cap">{cap} Relief: {GSI}</p></div></section>
<section class="block"><div class="wrap two"><div>{z['intro']}</div>{box or opener(z)}</div></section>
<section class="block" style="padding-top:0"><div class="wrap"><h2>{plural(count(z), "route")} by grade</h2>{histogram([r for c in z["crags"] for r in c["routes"]])}<div class="key">{"".join(pro(k) for k in PRO_ORDER if any(c["pro_tally"][k] for c in z["crags"]))}</div><p class="fcount" id="fcount" aria-live="polite"></p></div></section>
<section class="block" style="padding-top:0"><div class="wrap">{''.join(blocks)}</div></section>"""
        if points: p += f'<section class="block"><div class="wrap"><h2>Where the crags are</h2>{map_filter()}{map_block(points, True)}<div class="maplegend"><span><i style="background:{z["color"]}"></i>{z["en"]}</span><span><i style="background:#0C1F2A"></i>Parking</span><span><i class="dash"></i>Nearest known point</span><a href="map.html">All zones on one map</a></div></div></section>'
        pn = "".join(f'<a href="zone-{WEST_TO_EAST[k]}.html">{still(WEST_TO_EAST[k])}<div>{w}<b>{byid[WEST_TO_EAST[k]]["en"]}</b></div></a>' for k, w in ((at - 1, "Next to the west"), (at + 1, "Next to the east")) if 0 <= k < 6)
        write(name, p + f'<nav class="pn" aria-label="Zones beside this one">{pn}</nav>' + FOOT)

    # ---- all routes
    chips = "".join(f'<button class="chip p-{k}" data-g="pro" data-v="{k}" aria-pressed="false" title="{PRO_LABEL[k][1]}">{PRO_LABEL[k][0]}</button>' for k in PRO_ORDER)
    chips += '<button class="chip" data-g="kind" data-v="alpine" aria-pressed="false" title="Multi-pitch, original-era routes">Alpine</button><button class="chip" data-g="kind" data-v="free" aria-pressed="false" title="Graded in YDS by the book">Free</button>'
    zchips = "".join(f'<button class="chip" data-g="zone" data-v="{i}" aria-pressed="false">{byid[i]["en"]}</button>' for i in WEST_TO_EAST)
    p = head("All routes, Akaiwa climbing guide", "Every route at Otaru Akaiwa by grade, protection and zone, with French grades.", "routes.html") + bars("routes.html")
    p += f"""<main id="main"><div class="wrap head" style="padding-bottom:36px"><h1>All routes</h1><p>{len(routes)} entries: the book's 194 routes, with long multi-pitch lines split by pitch.</p></div>
<div class="wrap">{histogram(routes)}<div class="filters" style="margin-top:44px"><input type="search" id="q" placeholder="Name, Japanese name or grade" aria-label="Filter the routes by name or grade"></div><div class="filters">{chips}</div><div class="filters">{zchips}</div>
<p class="quiet" style="margin-top:18px"><strong>Trad</strong> means you need a rack: every alpine route in the book, plus the free routes it marks <b>NP</b>. <strong>Sport</strong> means bolt-protected. <strong>Mixed</strong> takes either. Derived from the guidebook's own protection notes, not assumed from the grade.</p>
<p class="fcount" id="fcount" aria-live="polite"></p>{route_table("".join(route_rows(c, z, True) for z, c in crags), ' id="idx"')}<p class="none" hidden>No route fits all of that. Take one filter away.</p></div><div style="height:90px"></div>"""
    write("routes.html", p + FOOT)

    # ---- access
    seen, pins = set(), [("Akaiwa Pass parking 赤岩峠駐車場", "Start here. About 20 spaces, full on May, June and September weekends.", PARKING, "exact")]
    pins += [(f"{c['en']} {c['ja']}", z["en"], c["map"], c["acc"]) for z, c in crags if c["map"]]
    prow = "".join(f'<tr><td>{n}</td><td>{t}</td><td><a href="https://maps.google.com/?q={xy}" target="_blank" rel="noopener">Directions</a></td><td class="quiet">{"Verified" if a == "exact" else "Nearest known point"}</td></tr>' for n, t, xy, a in pins if not ((n, xy) in seen or seen.add((n, xy))))
    p = head("Access and safety, Akaiwa climbing guide", "How to reach Otaru Akaiwa by car or bus, approach times for each zone, and the hazards to plan for.", "access.html") + bars("access.html")
    p += f"""<main id="main"><div class="wrap head"><h1>Access and safety</h1><p>Everything starts at the Akaiwa Pass parking lot, four kilometres north of central Otaru.</p></div>
<section class="block" style="padding-top:20px"><div class="wrap two"><div><h3>By car</h3><p>Four kilometres north of central Otaru, fifteen minutes from Otaru Station and under an hour from Sapporo. The last stretch is rutted dirt but passable in a low rental car. About twenty spaces at the pass; effectively full on high-season weekends, so arrive by 07:00.</p><h3>By public transport</h3><p>Chūō Bus from JR Otaru Station to <em>Akaiwa 2-chōme</em> (<span lang="ja">赤岩2丁目</span>), then walk the paved lane uphill for about twenty minutes. A taxi from the station also works. Climbers from Honshū traditionally arrive on the Otaru ferry.</p><p><a class="btn" href="https://maps.google.com/?q={PARKING}" target="_blank" rel="noopener">Directions to the parking lot</a></p></div>
<table class="rows"><tbody><tr><td>East along the coastal trail</td><td><a href="zone-koganto.html">Eastern Small Towers</a>, <a href="zone-bigwall.html">East Big Wall</a>, <a href="zone-ridges.html">Eastern Towers &amp; Ridges</a><br>5 minutes to Kannon-iwa, 30 to Table Ridge</td></tr><tr><td>West, then the Numazaki-shindō branch</td><td><a href="zone-naka.html">Naka-Akaiwa</a>, <a href="zone-west.html">West Wall</a>, 44 Face<br>15 to 25 minutes</td></tr><tr><td>West to the Nishi-Akaiwa summit rest point</td><td><a href="zone-towers.html">Three Rock Towers</a><br>About 20 minutes, then a fixed-rope descent</td></tr></tbody></table></div>
<div class="wrap">{figs([("intro-5.jpg","Overall map and access, pp. 8–9"),("intro-6.jpg","Zone maps, pp. 10–11")])}</div></section>
<section class="block"><div class="wrap"><h2>Hazards</h2><div class="haz">
  <div><h3>Fixed gear</h3>
  <p>Start, finish and belay anchors on popular routes have been re-equipped with chemical anchors by the Akaiwa route maintenance council. Intermediate protection is largely original — rusted pitons and 6 mm bolts. Bring a rack on everything and test what you find. A topo marking a belay does not guarantee an anchor exists.</p>
  </div><div><h3>Rockfall and collapse</h3>
  <p>Off the trade routes the rock is genuinely rotten. Actively degrading: the Crystal Face to Crystal Right band, the Kannon Route and Double Crack on Oku-Risu, the Gakkari ridge crest, the Fudō A-Face, the Central Band of the East Big Wall, and much of Black Ridge's final wall.</p>
  </div><div><h3>Urushi</h3>
  <p>Japanese poison oak grows strongly between Table Ridge, Fudō Ridge and the East Big Wall, and on P2 of Minazuki Ridge. A careless brush costs a week. Long sleeves, gloves, and learn to identify it.</p>
  </div><div><h3>Crows and snakes</h3>
  <p>Crows open pack zips and raid food, especially at the Table Ridge drop-off — hang packs in a tree or weight the zip with a stone. In nesting season they will strike your helmet mid-route. Aoi-daishō, karasu-hebi and mamushi live here; meeting one mid-pitch is startling enough to make you fall.</p>
  </div><div><h3>Water, waste, camping</h3>
  <p>No water source anywhere and no bins: carry everything in and out. Camping is not developed — three to five tents fit beside the trail near the toilet, but not around the Hakuryū shrine hall.</p>
  </div><div><h3>Seasons</h3>
  <p>Rock season runs roughly April to November, and the 44 Face stays cool and shaded even in midsummer. Spring is club rescue and crampon training season. In January and February the Ishikari Bay low can dump half a metre to a metre of wind-driven snow; the guidebook describes the result as “a crag connected to Himalayan mountaineering”.</p>
  </div><div><h3>Etiquette</h3>
  <p>The trails are shared with hikers and with pilgrims visiting the Tainai-meguri passage and the Fudō Myōō statues. Akaiwa is a religious site as well as a crag. Don't knock rock down the pilgrimage path, and keep the noise down.</p></div>
</div>{figs([("intro-4.jpg","Responsibility, fixed gear and grade tables, pp. 6–7"),("intro-7.jpg","Backing up a rappel, p. 12")])}</div></section>
<section class="block"><div class="wrap"><h2>Every location</h2><p>The guidebook contains only hand-drawn maps, with no coordinates. Verified pins come from a crag database. The others point to the nearest confirmed reference, with the crag description carrying the last hundred metres. Nothing here is invented.</p><table class="rows"><tbody>{prow}</tbody></table></div></section>"""
    write("access.html", p + FOOT)

    # ---- map
    points = map_points(crags, "zone-{}.html")
    legend = "".join(f'<span><i style="background:{z["color"]}"></i>{z["en"]}</span>' for z in ZONES)
    p = head("Map, Akaiwa climbing guide", "Interactive map of every crag at Otaru Akaiwa, with directions.", "map.html", '<link rel="stylesheet" href="vendor/leaflet.css">') + bars("map.html")
    p += f"""<main id="main"><div class="wrap head" style="padding-bottom:30px"><h1>Map</h1><p>{len(points)} pins. Tap one for its routes and directions. For the walls in relief, <a href="index.html">open the coast</a>.</p></div>
<div class="wrap">{map_filter(True)}{map_block(points)}<div class="maplegend">{legend}<span><i class="dash"></i>Nearest known point</span></div></div>
<section class="block"><div class="wrap two"><h2>Getting to the pass</h2><div><p>Everything starts from the <a href="https://maps.google.com/?q={PARKING}" target="_blank" rel="noopener">Akaiwa Pass parking lot</a>, four kilometres north of central Otaru. From there the Otaru Nature Trail runs east to the small towers, the Big Wall and the ridges, and west to Naka-Akaiwa, the West Wall and the Three Towers.</p><p class="quiet">The guidebook contains only hand-drawn maps and no coordinates. Solid pins are verified crag coordinates; dashed pins mark the nearest confirmed reference point, with the crag description carrying the last hundred metres. Where several crags share one reference point they are grouped into a single pin. Nothing here is invented.</p><p><a class="btn" href="access.html">Read access and safety</a></p></div></div></section>"""
    write("map.html", p + FOOT)

    # ---- history
    p = head("History and glossary, Akaiwa climbing guide", "Ninety years of climbing at Otaru Akaiwa, from the 1926 reconnaissance to the last route added before the guidebook went to press.", "history.html") + bars("history.html")
    p += f"""<main id="main"><div class="wrap head"><h1>Ninety years on the red rock</h1><p>Essentially the whole arc of Hokkaido climbing was written on these sea cliffs, from aid-climbing expeditions in the 1930s to the island's first 8a in 1989.</p></div>
<div class="wrap"><dl class="tl">{"".join(f"<dt>{y}</dt><dd>{t}</dd>" for y, t in TIMELINE)}</dl></div>
<section class="block"><div class="wrap"><div class="memory"><p><strong>In memoriam.</strong> The guidebook records seven fatalities between 1961 and 1996, most of them on the East Big Wall. Climb accordingly.</p></div></div></section>
<section class="block"><div class="wrap"><h2>The original records</h2><p>Chronology and free-ascent tables, pp. 142–155. The book also holds an old cataloguing system that split the crags into West (W1 Doryoku through W27 Naka-Chimney) and East (E1 Maten through E37 Ebisu) groups. The details are now lost, but the table survives in the book as a piece of Akaiwa history.</p>{figs([("history-2.jpg","Chronology 1926–1955, pp. 142–143"),("history-3.jpg","Chronology 1936–1963, pp. 144–145"),("history-4.jpg","Chronology 1963–1980, pp. 146–147"),("history-5.jpg","Chronology 1982–85, accident list and free ascents, pp. 148–149"),("history-6.jpg","Free ascents 1985–1994, pp. 150–151"),("history-7.jpg","Free ascents 1994–2005, pp. 152–153"),("history-8.jpg","Free ascents 2009–2014 and the E/W table, pp. 154–155")])}</div></section>
<section class="block"><div class="wrap two"><div><h2>Words</h2><p>The original book also carries columns on backing up a rappel, belaying the second, daisy-chain failure modes, sewn versus home-made slings, choosing shoes for Akaiwa, fixed versus equalised anchors, and fall factors. All are reproduced in the <a href="pages.html">page scans</a>.</p></div><table class="rows"><tbody>{"".join(f'<tr><td>{a}</td><td class="ja" lang="ja">{b}</td><td>{c}</td></tr>' for a, b, c in GLOSSARY)}</tbody></table></div></section>"""
    write("history.html", p + FOOT)

    # ---- the scans
    secs = "".join(f'<h2>{t}</h2><div class="arch">' + "".join(f'<a href="img/full/{f}"><img src="img/thumb/{f}" data-full="img/full/{f}" alt="{c}" loading="lazy"><span>{c}</span></a>' for f, c in items) + "</div>" for t, items in PAGES)
    p = head("The original book, Akaiwa climbing guide", "All 88 pages of the original 2014 Akaiwa guidebook, including the fold-out route topos.", "pages.html") + bars("pages.html")
    p += f'<main id="main"><div class="wrap head" style="padding-bottom:0"><h1>The original book</h1><p>Every page of the source guidebook, in book order. Use these when you want the original Japanese, the exact topo lines, or a photograph not reproduced elsewhere on the site. Tap a page, then zoom.</p></div><div class="wrap secs">{secs}</div><div style="height:90px"></div>'
    write("pages.html", p + FOOT)

    # ---- search list
    find = []
    for z in ZONES:
        find.append({"t": plain(z["en"]), "j": z["ja"], "u": f"zone-{z['id']}.html", "s": f"{plural(len(z['crags']), 'crag')}, {plural(count(z), 'route')}", "k": "zone"})
        for c in z["crags"]:
            find.append({"t": plain(c["en"]), "j": c["ja"], "u": f"zone-{z['id']}.html#{c['id']}", "s": f"{plural(len(c['routes']), 'route')}, {plain(z['en'])}", "k": "crag"})
            for i, r in enumerate(c["routes"], 1):
                find.append({"t": plain(r["en"]), "j": r["ja"], "u": f"zone-{z['id']}.html#{c['id']}-r{i}", "g": "" if r["grade"] == "—" else r["grade"], "s": f"{PRO_LABEL[r['pro']][0]}, {plain(c['en'])}, {plain(z['en'])}", "k": "route"})
    find += [{"t": t, "j": "", "u": u, "s": d, "k": "page"} for u, t, d in MENU]
    write("search.json", json.dumps(find, ensure_ascii=False, separators=(",", ":")))

    # ---- installable, works without signal
    icons = pwa.make_icons(os.path.join(OUT, "icons"))
    write("manifest.webmanifest", pwa.manifest(icons))
    save = [f for f in os.listdir(OUT) if f.endswith((".html", ".css", ".js", ".json", ".webmanifest"))]
    for d in ("icons", "topo", "img/web", "fonts", "coast", "vendor"): save += [f"{d}/{f}" for f in os.listdir(os.path.join(OUT, d)) if os.path.isfile(os.path.join(OUT, d, f)) and not f.startswith(".")]
    save += [os.path.relpath(os.path.join(d, f), OUT) for d, _, fs in os.walk(os.path.join(OUT, "tiles", "std")) for f in fs]
    save = sorted(set(save) - {"sw.js", "coast/share.jpg"})
    mark = hashlib.sha256()
    for f in save: mark.update(open(os.path.join(OUT, f), "rb").read())
    write("sw.js", pwa.service_worker(save, mark.hexdigest()[:10]))
    print(f"built: {len(routes)} routes, {len(crags)} crags, {len(ZONES)} zones, {len(find)} search entries, {len(points)} pins, {len(save)} files kept offline")

if __name__ == "__main__":
    build()


# ------------------------------------------------------------------ app data
def export_app_json(path=None):
    """Export the whole guide as one JSON file for the native app."""
    import json as _j
    from protection import PRO_LABEL
    path = path or os.path.join(ROOT, "app", "AkaiwaGuide", "Resources", "guide.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = {"areas": [{
        "id": "akaiwa", "name": "Otaru Akaiwa", "nameJa": "小樽赤岩",
        "parking": PARKING,
        "zones": [{
            "id": z["id"], "name": z["en"].replace("&amp;", "&"), "nameJa": z["ja"],
            "color": z["color"], "tag": z["tag"],
            "crags": [{
                "id": c["id"], "name": c["en"].replace("&amp;", "&"), "nameJa": c["ja"],
                "gloss": c["gloss"], "map": c["map"], "acc": c["acc"],
                "routes": [{
                    "n": str(r["n"]), "name": r["en"].replace("&amp;", "&"),
                    "nameJa": r["ja"], "grade": r["grade"], "orig": r["orig"],
                    "length": r["length"], "stars": r["stars"],
                    "pro": r.get("pro", "trad"), "proLabel": PRO_LABEL[r.get("pro", "trad")][0],
                    "note": re.sub(r"<[^>]+>", "", r["note"]),
                } for r in c["routes"]],
            } for c in z["crags"]],
        } for z in ZONES],
    }]}
    with open(path, "w") as fh:
        _j.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(c["routes"]) for z in ZONES for c in z["crags"])
    print(f"app data: {path} ({n} routes, {os.path.getsize(path)//1024} KB)")
