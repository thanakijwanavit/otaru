# -*- coding: utf-8 -*-
"""Progressive Web App support: installable on an iPhone home screen, and fully
usable offline.

This matters because there is no mobile signal at Akaiwa. The service worker
pre-caches the HTML, CSS, JS and every topo diagram on install, so the guide
works at the base of the wall with the phone in airplane mode. Full-resolution
page scans are cached lazily instead, since they are ~27 MB.
"""
import json
import os

APP_NAME = "Akaiwa Climbing Guide"
APP_SHORT = "Akaiwa"
THEME = "#071923"
BG = "#EBF0F1"



def manifest(icons):
    return json.dumps({
        "name": APP_NAME,
        "short_name": APP_SHORT,
        "description": "English guide to Otaru Akaiwa, Hokkaido's largest climbing area. "
                       "Works offline at the crag.",
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "orientation": "portrait-primary",
        "theme_color": THEME,
        "background_color": BG,
        "categories": ["sports", "travel", "navigation"],
        "icons": icons,
        "shortcuts": [
            {"name": "All routes", "url": "./routes.html"},
            {"name": "Map", "url": "./map.html"},
            {"name": "Access & safety", "url": "./access.html"},
        ],
    }, indent=2)


HEAD_TAGS = """<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="{theme}">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="{short}">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<link rel="icon" type="image/png" sizes="32x32" href="icons/icon-32.png">
""".format(theme=THEME, short=APP_SHORT)


def service_worker(precache, mark):
    """precache: list of URLs cached at install time."""
    return """/* Akaiwa guide service worker.
   Precaches the guide itself so it works with no signal at the crag.
   Full-resolution scans (img/full/*) are cached on demand instead. */
const VERSION = '%s';
const CORE = %s;

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(VERSION);
    // addAll rejects the whole batch on one failure, so add individually
    await Promise.all(CORE.map(u => c.add(u).catch(() => {})));
    self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('message', e => {
  if (e.data === 'skipWaiting') self.skipWaiting();
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // Map tiles and fonts: network first, fall back to cache, never block.
  if (url.origin !== location.origin) {
    e.respondWith(
      fetch(req).then(r => {
        const copy = r.clone();
        caches.open(VERSION + '-ext').then(c => c.put(req, copy)).catch(() => {});
        return r;
      }).catch(() => caches.match(req))
    );
    return;
  }

  // Same origin: cache first (the guide is static), then network, then a
  // cached page so a navigation offline still lands somewhere useful.
  e.respondWith((async () => {
    const hit = await caches.match(req, { ignoreSearch: true });
    if (hit) return hit;
    try {
      const res = await fetch(req);
      if (res && res.status === 200 && res.type === 'basic') {
        const copy = res.clone();
        caches.open(VERSION).then(c => c.put(req, copy)).catch(() => {});
      }
      return res;
    } catch (err) {
      if (req.mode === 'navigate') {
        return (await caches.match('index.html')) ||
               new Response('Offline and this page was never opened.',
                            { status: 503, headers: { 'Content-Type': 'text/plain' } });
      }
      throw err;
    }
  })());
});
""" % ("akaiwa-" + mark, json.dumps(precache, indent=0))


REGISTER_JS = """
/* PWA registration + a small offline indicator */
(function(){
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function(){
      setTimeout(function(){ navigator.serviceWorker.register('sw.js').catch(function(){}); }, 6000);
    });
  }
  function flag(){
    var el = document.getElementById('offbar');
    if (!navigator.onLine) {
      if (!el) {
        el = document.createElement('div');
        el.id = 'offbar';
        el.textContent = 'Offline \\u2014 showing the saved guide';
        document.body.appendChild(el);
      }
    } else if (el) { el.remove(); }
  }
  window.addEventListener('online', flag);
  window.addEventListener('offline', flag);
  document.addEventListener('DOMContentLoaded', flag);
})();
"""


def make_icons(out_dir, sizes=(32, 96, 180, 192, 512)):
    """The app icon: the towers of Akaiwa in front of a low sun. Drawn large, then scaled."""
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    big = Image.new("RGB", (1024, 1024), THEME)
    d = ImageDraw.Draw(big)
    d.ellipse([470, 190, 830, 550], fill="#FFC53A")
    d.polygon([(0, 1024), (0, 640), (120, 560), (205, 300), (290, 540), (360, 470), (470, 210), (590, 560), (700, 640), (800, 520), (900, 700), (1024, 760), (1024, 1024)], fill="#EBF0F1")
    d.polygon([(205, 300), (290, 540), (250, 760), (180, 1024), (0, 1024), (0, 900), (150, 640)], fill="#B9C8CE")
    d.polygon([(470, 210), (590, 560), (560, 1024), (380, 1024), (440, 700)], fill="#B9C8CE")
    d.rectangle([0, 860, 1024, 1024], fill="#155C96")
    icons = []
    for s in sizes:
        big.resize((s, s), Image.Resampling.LANCZOS).save(os.path.join(out_dir, f"icon-{s}.png"), "PNG", optimize=True)
        if s >= 96:
            icons.append({"src": f"icons/icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png", "purpose": "any maskable" if s in (192, 512) else "any"})
    return icons
