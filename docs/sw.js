/* Akaiwa guide service worker.
   Precaches the guide itself so it works with no signal at the crag.
   Full-resolution scans (img/full/*) are cached on demand instead. */
const VERSION = 'akaiwa-v1';
const CORE = [
"access.html",
"app.js",
"history.html",
"icons/icon-180.png",
"icons/icon-192.png",
"icons/icon-32.png",
"icons/icon-512.png",
"icons/icon-96.png",
"img/web/east-ridges-01.jpg",
"img/web/east-ridges-02.jpg",
"img/web/east-ridges-03.jpg",
"img/web/east-ridges-04.jpg",
"img/web/east-ridges-05.jpg",
"img/web/east-ridges-06.jpg",
"img/web/east-ridges-07.jpg",
"img/web/east-ridges-08.jpg",
"img/web/east-ridges-09.jpg",
"img/web/east-ridges-10.jpg",
"img/web/east-ridges-11.jpg",
"img/web/east-ridges-12.jpg",
"img/web/east-ridges-13.jpg",
"img/web/east-ridges-14.jpg",
"img/web/east-ridges-15.jpg",
"img/web/east-ridges-16.jpg",
"img/web/east-small-01.jpg",
"img/web/east-small-02.jpg",
"img/web/east-small-03.jpg",
"img/web/east-small-04.jpg",
"img/web/east-small-05.jpg",
"img/web/east-small-06.jpg",
"img/web/east-small-07.jpg",
"img/web/east-small-08.jpg",
"img/web/east-small-09.jpg",
"img/web/east-small-10.jpg",
"img/web/east-small-11.jpg",
"img/web/east-small-12.jpg",
"img/web/east-small-13.jpg",
"img/web/east-wall-1.jpg",
"img/web/east-wall-2.jpg",
"img/web/east-wall-3.jpg",
"img/web/east-wall-4.jpg",
"img/web/east-wall-5.jpg",
"img/web/east-wall-6.jpg",
"img/web/east-wall-7.jpg",
"img/web/east-wall-8.jpg",
"img/web/east-wall-9.jpg",
"img/web/east-wall-topo-left-1.jpg",
"img/web/east-wall-topo-right-1.jpg",
"img/web/history-1.jpg",
"img/web/history-2.jpg",
"img/web/history-3.jpg",
"img/web/history-4.jpg",
"img/web/history-5.jpg",
"img/web/history-6.jpg",
"img/web/history-7.jpg",
"img/web/history-8.jpg",
"img/web/history-9.jpg",
"img/web/intro-1.jpg",
"img/web/intro-2.jpg",
"img/web/intro-3.jpg",
"img/web/intro-4.jpg",
"img/web/intro-5.jpg",
"img/web/intro-6.jpg",
"img/web/intro-7.jpg",
"img/web/naka-01.jpg",
"img/web/naka-02.jpg",
"img/web/naka-03.jpg",
"img/web/naka-04.jpg",
"img/web/naka-05.jpg",
"img/web/naka-06.jpg",
"img/web/naka-07.jpg",
"img/web/naka-08.jpg",
"img/web/naka-09.jpg",
"img/web/naka-10.jpg",
"img/web/naka-11.jpg",
"img/web/three-towers-1.jpg",
"img/web/three-towers-2.jpg",
"img/web/three-towers-3.jpg",
"img/web/three-towers-4.jpg",
"img/web/three-towers-5.jpg",
"img/web/three-towers-6.jpg",
"img/web/three-towers-7.jpg",
"img/web/three-towers-8.jpg",
"img/web/west-01.jpg",
"img/web/west-02.jpg",
"img/web/west-03.jpg",
"img/web/west-04.jpg",
"img/web/west-05.jpg",
"img/web/west-06.jpg",
"img/web/west-07.jpg",
"img/web/west-08.jpg",
"img/web/west-09.jpg",
"img/web/west-10.jpg",
"img/web/west-11.jpg",
"img/web/west-12.jpg",
"img/web/west-topo-1.jpg",
"index.html",
"manifest.webmanifest",
"map.html",
"pages.html",
"routes.html",
"search.json",
"style.css",
"topo/belgium-trad.png",
"topo/belgium.jpg",
"topo/bigwall-left-sport.png",
"topo/bigwall-left-trad.png",
"topo/bigwall-left.jpg",
"topo/bigwall-right-trad.png",
"topo/bigwall-right.jpg",
"topo/crystal-sport.png",
"topo/crystal-trad.png",
"topo/crystal.jpg",
"topo/daikoku-sport.png",
"topo/daikoku-trad.png",
"topo/daikoku.jpg",
"topo/doryoku-trad.png",
"topo/doryoku.jpg",
"topo/double-band-trad.png",
"topo/double-band.jpg",
"topo/east-chimney-sport.png",
"topo/east-chimney-trad.png",
"topo/east-chimney.jpg",
"topo/ebisu-trad.png",
"topo/ebisu.jpg",
"topo/face44-sport.png",
"topo/face44.jpg",
"topo/fireman-sport.png",
"topo/fireman.jpg",
"topo/fudo-sport.png",
"topo/fudo-trad.png",
"topo/fudo.jpg",
"topo/gakkari-trad.png",
"topo/gakkari.jpg",
"topo/kannon-trad.png",
"topo/kannon.jpg",
"topo/mado-trad.png",
"topo/mado.jpg",
"topo/maten-sport.png",
"topo/maten-trad.png",
"topo/maten.jpg",
"topo/minazuki-ridge-sport.png",
"topo/minazuki-ridge-trad.png",
"topo/minazuki-ridge.jpg",
"topo/naka-chimney-trad.png",
"topo/naka-chimney.jpg",
"topo/naka-risu-trad.png",
"topo/naka-risu.jpg",
"topo/neko-sport.png",
"topo/neko-trad.png",
"topo/neko.jpg",
"topo/nishi-oku-sport.png",
"topo/nishi-oku-trad.png",
"topo/nishi-oku.jpg",
"topo/oku-chimney-sport.png",
"topo/oku-chimney-trad.png",
"topo/oku-chimney.jpg",
"topo/oku-risu-sport.png",
"topo/oku-risu-trad.png",
"topo/oku-risu.jpg",
"topo/pinnacle-trad.png",
"topo/pinnacle.jpg",
"topo/table-sport.png",
"topo/table-trad.png",
"topo/table.jpg",
"topo/tobira-sport.png",
"topo/tobira-trad.png",
"topo/tobira.jpg",
"topo/tricouni-sport.png",
"topo/tricouni-trad.png",
"topo/tricouni.jpg",
"topo/uma-trad.png",
"topo/uma.jpg",
"topo/west-wall-sport.png",
"topo/west-wall-trad.png",
"topo/west-wall.jpg",
"topo/yondan-trad.png",
"topo/yondan.jpg",
"vendor/leaflet.css",
"vendor/leaflet.js",
"zone-bigwall.html",
"zone-koganto.html",
"zone-naka.html",
"zone-ridges.html",
"zone-towers.html",
"zone-west.html"
];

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
