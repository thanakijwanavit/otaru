(function () {
  var $ = function (s, r) { return (r || document).querySelector(s) }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)) }
  var root = document.documentElement, body = document.body
  var PRO = { trad: ['Trad', 'Rack required: cams, nuts, old pitons'], sport: ['Sport', 'Bolt-protected'], mixed: ['Mixed', 'Bolts or natural pro'], toprope: ['Top rope', 'Set up from above'], boulder: ['Boulder', 'Unroped'] }
  var family = function (p) { return p === 'trad' || p === 'mixed' ? 'trad' : p === 'sport' || p === 'toprope' ? 'sport' : null }
  function store(k, v) { try { return v === undefined ? localStorage.getItem(k) : localStorage.setItem(k, v) } catch (e) { return null } }

  /* ---- day and night ---- */
  function dayText() { $$('.daynight span').forEach(function (s) { s.textContent = root.dataset.theme === 'dark' ? 'Switch to day colours' : 'Switch to night colours' }) }
  function theme(t) { root.dataset.theme = t; store('akaiwa-theme', t); dayText() }
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function (e) { if (!store('akaiwa-theme')) { root.dataset.theme = e.matches ? 'dark' : 'light'; dayText() } })
  dayText()

  /* ---- the whole guide as data, fetched once ---- */
  var guide = null
  function load() {
    return guide || (guide = fetch('guide.json').then(function (r) { if (!r.ok) throw 0; return r.json() }).then(function (d) {
      d.crags = {}
      d.zones.forEach(function (z) { z.crags.forEach(function (c) { c.zone = z; d.crags[c.id] = c; c.routes.forEach(function (r, i) { r.i = i + 1; r.crag = c }) }) })
      return d
    }).catch(function (e) { guide = null; throw e }))
  }

  /* ---- one route ---- */
  function routeCard(r) {
    var p = PRO[r.p], long = r.g.length > 7
    return '<div class="route"><div class="big"><h3>' + r.en + (r.ja ? '<span class="ja" lang="ja">' + r.ja + '</span>' : '') + '</h3><div class="g' + (long ? ' long' : '') + '">' + (r.g === '—' ? '<small>No grade in the book</small>' : r.g) + (r.o ? '<small>' + r.o + '</small>' : '') + '</div></div>' +
      '<dl><dt>Protection</dt><dd><span class="pro p-' + r.p + '">' + p[0] + '</span><br>' + p[1] + (r.a ? '. Aid climbing' : '') + '</dd>' + (r.l ? '<dt>Length</dt><dd>' + r.l + '</dd>' : '') + (r.s ? '<dt>Stars</dt><dd><span class="stars" role="img" aria-label="' + r.s + ' of 3">' + '★'.repeat(r.s) + '</span></dd>' : '') + '</dl>' +
      '<p class="note">' + r.t + '</p></div>'
  }
  function topo(c, r) {
    if (!c.topo) return c.scans.length ? '<figure class="topofig"><a class="topostage" href="img/full/' + c.scans[0][0] + '"><img class="base" src="img/web/' + c.scans[0][0] + '" data-full="img/full/' + c.scans[0][0] + '" alt="' + c.scans[0][1] + '"></a></figure><p class="hint">This topo is a photograph, so its lines cannot be lit. Look for number ' + r.n + '.</p>' : ''
    var t = c.topo, f = family(r.p), lit = f && t[f]
    return '<figure class="topofig"><div class="topostage' + (lit ? ' dim hl-' + f : '') + '"><img class="base" src="topo/' + t.img + '" data-full="img/full/' + t.src + '" width="' + t.w + '" height="' + t.h + '" alt="Topo of ' + c.en + ', drawn in the guidebook. Tap to zoom.">' + (lit ? '<img class="layer l-' + f + '" src="topo/' + c.id + '-' + f + '.png" alt="">' : '') + '</div></figure>' +
      '<p class="hint">' + (!t.trad && !t.sport ? 'This page is a photograph of the whole slope. The book prints names on it and no route lines.</p>' : (lit ? 'Lit: all the book’s ' + (f === 'trad' ? 'red trad' : 'blue sport') + ' lines on this drawing. ' : '') + 'Find the circle with number <b>' + r.n + '</b>. That is this route.</p>')
  }
  var sheet = $('#route')
  function openRoute(crag, i, push) {
    return load().then(function (d) {
      var c = d.crags[crag], r = c && c.routes[i - 1]; if (!r) return
      var a = c.routes[i - 2], b = c.routes[i]
      function near(x, dir) { return x ? '<button data-r="' + x.i + '"><small>' + dir + (x.g === '—' ? '' : ', ' + x.g) + '</small><b>' + x.n + ' ' + x.en + '</b></button>' : '<button disabled><small>' + dir + '</small><b>' + (dir === 'Before' ? 'First route here' : 'Last route here') + '</b></button>' }
      sheet.innerHTML = '<div class="rtop"><p><b>' + c.en + '</b>, route ' + r.n + '<br>' + c.zone.en + '</p><button class="x" aria-label="Close route"><svg class="ic"><use href="#i-x"/></svg></button></div><div class="scroll">' + routeCard(r) + topo(c, r) +
        '<p class="hint"><a href="zone-' + c.zone.id + '.html#' + c.id + '">All ' + c.routes.length + ' routes on ' + c.en + '</a></p></div><div class="nextto">' + near(a, 'Before') + near(b, 'Next to it') + '</div>'
      sheet.dataset.c = crag
      if (!sheet.open) sheet.showModal()
      if (push !== false) history.replaceState(null, '', '#' + crag + '-r' + i)
    })
  }
  sheet.addEventListener('click', function (e) {
    var n = e.target.closest('.nextto button')
    if (n && !n.disabled) return openRoute(sheet.dataset.c, +n.dataset.r)
    if (e.target === sheet || e.target.closest('.x')) sheet.close()
    if (e.target.closest('a[href*="#"]')) sheet.close()
  })
  sheet.addEventListener('close', function () { if (/-r\d+$/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search) })

  /* ---- topo and route list on a zone page ---- */
  $$('.cragwrap').forEach(function (wrap) {
    var id = wrap.closest('.crag').id, stage = $('.topostage', wrap), rows = $$('.rt-row', wrap), keys = $$('.topokey li', wrap), btns = $$('.topobar button', wrap), picked = $('.picked', wrap), cur = null
    function clear() { cur = null; if (stage) stage.classList.remove('hl-trad', 'hl-sport', 'dim'); rows.concat(keys).forEach(function (x) { x.classList.remove('on') }); btns.forEach(function (b) { b.setAttribute('aria-pressed', 'false') }); picked.innerHTML = '' }
    function light(f) { if (stage && f && $('.l-' + f, stage)) stage.classList.add('hl-' + f, 'dim') }
    function show(i, pro) {
      if (cur === i) return clear()
      clear(); cur = i
      rows.concat(keys).forEach(function (x) { if (x.dataset.i === i) x.classList.add('on') })
      light(family(pro))
      load().then(function (d) { if (cur === i) picked.innerHTML = routeCard(d.crags[id].routes[i - 1]) }).catch(function () {})
      if (innerWidth <= 900) openRoute(id, +i)
      else history.replaceState(null, '', '#' + id + '-r' + i)
    }
    wrap.pick = function (i) { var r = rows[i - 1]; if (r && cur !== String(i)) { show(String(i), r.dataset.p); if (innerWidth > 900) r.scrollIntoView({ block: 'center' }) } }
    rows.forEach(function (r) { r.addEventListener('click', function (e) { if (!e.target.closest('a')) show(r.dataset.i, r.dataset.p) }) })
    keys.forEach(function (k) { k.addEventListener('click', function () { show(k.dataset.i, k.dataset.p); if (cur && innerWidth > 900) rows[k.dataset.i - 1].scrollIntoView({ block: 'nearest' }) }) })
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var g = b.dataset.g, on = b.getAttribute('aria-pressed') === 'true'; clear(); if (on) return
        b.setAttribute('aria-pressed', 'true'); light(g)
        rows.concat(keys).forEach(function (x) { if (family(x.dataset.p) === g) x.classList.add('on') })
      })
    })
  })
  function openHash() {
    var m = /^#([a-z0-9-]+?)(?:-r(\d+))?$/.exec(location.hash); if (!m) return
    var el = document.getElementById(m[1])
    if (el && el.tagName === 'DETAILS') { el.open = true; setTimeout(function () { m[2] ? $('.cragwrap', el).pick(+m[2]) : el.scrollIntoView({ block: 'start' }) }, 60) }
    else if (m[2]) openRoute(m[1], +m[2])
  }
  openHash(); addEventListener('hashchange', openHash)
  var idx = $('#idx')
  if (idx) idx.addEventListener('click', function (e) { var r = e.target.closest('.rt-row'); if (r && !e.target.closest('a')) openRoute(r.dataset.c, +r.dataset.i) })
  document.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('numlink')) { e.preventDefault(); e.target.click() } })

  /* ---- filters: words, protection, kind, zone, grade bars ---- */
  var count = $('#fcount')
  if (count) {
    var all = $$('.rt-row'), q = $('#q'), state = { pro: null, kind: null, zone: null }, grades = {}
    var chips = $$('.chip[data-g]'), bars = $$('.bars button'), start = /^#g=(.+)$/.exec(location.hash)
    var fold0 = function (s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '') }
    var apply = function () {
      var term = q ? fold0(q.value).trim() : '', n = 0, any = Object.keys(grades).length
      all.forEach(function (r) {
        var d = r.dataset, ok = (!term || fold0(d.s).indexOf(term) > -1) && (!state.pro || d.p === state.pro) && (!state.kind || d.k === state.kind) && (!state.zone || d.z === state.zone) && (!any || grades[d.b])
        r.classList.toggle('hid', !ok); if (ok) n++
      })
      var used = term || any || state.pro || state.kind || state.zone
      count.innerHTML = '<span>' + (used ? n + ' of ' + all.length + ' routes' : 'All ' + all.length + ' routes') + '</span>' + (used ? '<button>Show all</button>' : '')
      bars.forEach(function (b) { b.setAttribute('aria-pressed', !!grades[b.dataset.b]) }); $$('.bars').forEach(function (b) { b.classList.toggle('some', !!any) })
      $$('.crag').forEach(function (c) { var left = $$('.rt-row:not(.hid)', c).length; c.classList.toggle('dimmed', !left); if (used && left) c.open = true })
      if ($('.none')) $('.none').hidden = n > 0
    }
    chips.forEach(function (c) { c.addEventListener('click', function () { var g = c.dataset.g, on = c.getAttribute('aria-pressed') === 'true'; chips.forEach(function (o) { if (o.dataset.g === g) o.setAttribute('aria-pressed', 'false') }); state[g] = on ? null : c.dataset.v; if (!on) c.setAttribute('aria-pressed', 'true'); apply() }) })
    bars.forEach(function (b) { b.addEventListener('click', function () { var g = b.dataset.b; if (grades[g]) delete grades[g]; else grades[g] = 1; apply() }) })
    count.addEventListener('click', function (e) { if (!e.target.closest('button')) return; grades = {}; state = { pro: null, kind: null, zone: null }; if (q) q.value = ''; chips.forEach(function (c) { c.setAttribute('aria-pressed', 'false') }); apply() })
    if (q) q.addEventListener('input', apply)
    if (start) grades[decodeURIComponent(start[1])] = 1
    apply()
  }

  /* ---- sun charts: pick a pin ---- */
  $$('.sunbox .tabs button').forEach(function (b) { b.addEventListener('click', function () { var box = b.closest('.sunbox'); $$('.tabs button', box).forEach(function (o) { o.setAttribute('aria-pressed', o === b) }); $$('.suntable', box).forEach(function (t) { t.hidden = t.dataset.p !== b.dataset.p }) }) })

  /* ---- scans, with zoom ---- */
  var lb = $('#lb'), im = $('#lb img'), stage = $('#lb .stage'), wait = $('#lb .wait'), list = [], at = 0, z = { s: 1, x: 0, y: 0, min: 1 }, fingers = new Map(), pinch = 0, tapped = 0
  function put() {
    var w = im.naturalWidth * z.s, h = im.naturalHeight * z.s, W = stage.clientWidth, H = stage.clientHeight
    z.x = w <= W ? (W - w) / 2 : Math.min(0, Math.max(W - w, z.x)); z.y = h <= H - 150 ? (H - h) / 2 : Math.min(76, Math.max(H - h - 76, z.y))
    im.style.transform = 'translate(' + z.x + 'px,' + z.y + 'px) scale(' + z.s + ')'
    $('[data-z="-1"]', lb).disabled = z.s <= z.min * 1.01
  }
  function zoom(k, cx, cy) { var s = Math.min(3, Math.max(z.min, z.s * k)); if (cx === undefined) { cx = stage.clientWidth / 2; cy = stage.clientHeight / 2 } z.x = cx - (cx - z.x) * s / z.s; z.y = cy - (cy - z.y) * s / z.s; z.s = s; put() }
  function fit() { z.min = Math.min(stage.clientWidth / im.naturalWidth, (stage.clientHeight - 150) / im.naturalHeight); z.s = innerWidth < 700 ? Math.max(z.min, stage.clientWidth * 1.7 / im.naturalWidth) : z.min; z.x = 0; z.y = 76; put() }
  function scan(i) {
    at = i; var s = list[i]; wait.textContent = 'Loading the scan…'; im.style.visibility = 'hidden'
    im.onload = function () { wait.textContent = ''; im.style.visibility = ''; fit() }; im.onerror = function () { wait.textContent = 'This scan is not saved on your phone yet. Open it once with signal.' }
    im.src = s.src; im.alt = s.alt; $('.lt p', lb).textContent = s.alt; $('[data-go="-1"]', lb).disabled = !i; $('[data-go="1"]', lb).disabled = i === list.length - 1
    if (!lb.open) lb.showModal()
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('.topobar .zoom,.arch a') || e.target.closest('.fig img,.topostage'); if (!t) return
    e.preventDefault(); var pic = t.matches('img') ? t : $('img[data-full]', t), src = pic ? pic.dataset.full : t.dataset.full
    var group = e.target.closest('.crag,#route,.arch,.figs') || body
    list = $$('img[data-full]', group).map(function (i) { return { src: i.dataset.full, alt: i.alt } }).filter(function (s, i, a) { return a.findIndex(function (o) { return o.src === s.src }) === i })
    scan(Math.max(0, list.findIndex(function (s) { return s.src === src })))
  })
  lb.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; if (b.dataset.z) zoom(b.dataset.z > 0 ? 1.5 : 1 / 1.5); else if (b.dataset.go) scan(at + +b.dataset.go); else lb.close() })
  lb.addEventListener('close', function () { im.removeAttribute('src') })
  lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' && at < list.length - 1) scan(at + 1); if (e.key === 'ArrowLeft' && at) scan(at - 1); if (e.key === '+' || e.key === '=') zoom(1.4); if (e.key === '-') zoom(1 / 1.4) })
  stage.addEventListener('wheel', function (e) { e.preventDefault(); zoom(Math.exp(-e.deltaY * .0022), e.clientX, e.clientY) }, { passive: false })
  stage.addEventListener('pointerdown', function (e) { stage.setPointerCapture(e.pointerId); fingers.set(e.pointerId, [e.clientX, e.clientY]); pinch = 0; if (fingers.size === 1) { if (e.timeStamp - tapped < 300) zoom(z.s > z.min * 1.8 ? .001 : 2.6, e.clientX, e.clientY); tapped = e.timeStamp } })
  stage.addEventListener('pointermove', function (e) {
    var p = fingers.get(e.pointerId); if (!p) return
    if (fingers.size === 1) { z.x += e.clientX - p[0]; z.y += e.clientY - p[1]; if (Math.abs(e.clientX - p[0]) + Math.abs(e.clientY - p[1]) > 3) tapped = 0; put() }
    fingers.set(e.pointerId, [e.clientX, e.clientY])
    if (fingers.size === 2) { var f = [...fingers.values()], d = Math.hypot(f[0][0] - f[1][0], f[0][1] - f[1][1]); if (pinch) zoom(d / pinch, (f[0][0] + f[1][0]) / 2, (f[0][1] + f[1][1]) / 2); pinch = d }
  })
  ;['pointerup', 'pointercancel'].forEach(function (n) { stage.addEventListener(n, function (e) { fingers.delete(e.pointerId); pinch = 0 }) })
  addEventListener('resize', function () { if (lb.open && im.naturalWidth) fit() })

  /* ---- menu ---- */
  var menu = $('#menu')
  document.addEventListener('click', function (e) {
    if (e.target.closest('.menubtn')) menu.showModal()
    else if (e.target === menu || e.target.closest('#menu .x')) menu.close()
    else if (e.target.closest('.daynight')) theme(root.dataset.theme === 'dark' ? 'light' : 'dark')
  })

  /* ---- search ---- */
  var wrap = $('#sr'), inp = $('#sr input'), out = $('.sres', wrap), index = null, sel = 0, back = null
  function fold(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC') }
  function ready(cb) { if (index) return cb(); fetch('search.json').then(function (r) { return r.json() }).then(function (d) { d.forEach(function (e) { e.ft = fold(e.t); e.fj = fold(e.j); e.fs = fold(e.s); e.fg = fold(e.g) }); index = d; cb() }).catch(function () { out.innerHTML = '<div class="sempty">The search list did not load. Check your signal and try again.</div>' }) }
  function open() { back = document.activeElement; wrap.classList.add('on'); body.style.overflow = 'hidden'; ready(function () { render(inp.value) }); setTimeout(function () { inp.focus(); inp.select() }, 30) }
  function close() { wrap.classList.remove('on'); body.style.overflow = ''; if (back) back.focus() }
  function score(e, q) { return e.ft === q ? 0 : e.fg === q ? 1 : e.ft.indexOf(q) === 0 ? 2 : e.fj.indexOf(q) === 0 ? 3 : e.fg.indexOf(q) === 0 ? 4 : e.ft.indexOf(q) > -1 ? 5 : e.fj.indexOf(q) > -1 ? 6 : e.fg.indexOf(q) > -1 ? 7 : e.fs.indexOf(q) > -1 ? 8 : -1 }
  function mark(t, q) { var i = fold(t).indexOf(q); return i < 0 || !q ? t : t.slice(0, i) + '<em>' + t.slice(i, i + q.length) + '</em>' + t.slice(i + q.length) }
  function render(raw) {
    if (!index) return
    var q = fold(raw).trim(), cur = q ? index.map(function (e, i) { return [score(e, q), i, e] }).filter(function (h) { return h[0] >= 0 }).sort(function (a, b) { return a[0] - b[0] || a[1] - b[1] }).slice(0, 40).map(function (h) { return h[2] }) : index.filter(function (e) { return e.k === 'zone' || e.k === 'page' })
    sel = 0
    if (!cur.length) { out.innerHTML = '<div class="sempty">Nothing matches “' + raw.replace(/</g, '&lt;') + '”. Try a route name, a Japanese name, or a grade like 6c.</div>'; return }
    out.innerHTML = cur.map(function (e, n) { return '<a href="' + e.u + '"' + (n ? '' : ' class="sel"') + '><span class="sg">' + (e.g ? e.g.split(' / ')[0] : e.k === 'zone' ? 'Zone' : e.k === 'crag' ? 'Crag' : e.k === 'page' ? 'Page' : '') + '</span><span class="st">' + mark(e.t, q) + (e.j ? '<span class="sj ja" lang="ja">' + e.j + '</span>' : '') + '</span><span class="ss">' + e.s + '</span></a>' }).join('')
    out.scrollTop = 0
  }
  function move(d) { var as = $$('a', out); if (!as.length) return; as[sel].classList.remove('sel'); sel = (sel + d + as.length) % as.length; as[sel].classList.add('sel'); as[sel].scrollIntoView({ block: 'nearest' }) }
  document.addEventListener('click', function (e) { if (e.target.closest('.searchbtn')) { e.preventDefault(); if (menu.open) menu.close(); open() } else if (e.target === wrap || e.target.closest('#sr .x') || e.target.closest('.sres a')) close() })
  document.addEventListener('keydown', function (e) {
    if (wrap.classList.contains('on')) {
      if (e.key === 'Escape') close()
      else if (e.key === 'ArrowDown') { e.preventDefault(); move(1) } else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1) }
      else if (e.key === 'Enter' && e.target === inp) { var a = $$('a', out)[sel]; if (a) { a.click() } }
      return
    }
    if (/^(input|textarea|select)$/i.test(e.target.tagName) && e.target.type !== 'range') return
    if (!document.querySelector('dialog[open]') && (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key === 'k'))) { e.preventDefault(); open() }
  })
  inp.addEventListener('input', function () { render(inp.value) })

  /* ---- Safari asks for a lazy picture only once it is on the screen: ask one and a half screens ahead ---- */
  var near = new IntersectionObserver(function (list) { list.forEach(function (x) { if (x.isIntersecting) { near.unobserve(x.target); x.target.loading = 'eager' } }) }, { rootMargin: '150% 0px' })
  $$('img[loading=lazy]').forEach(function (i) { near.observe(i) })

  window.AKAIWA = { load: load, openRoute: openRoute, PRO: PRO }
})();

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
        el.textContent = 'Offline \u2014 showing the saved guide';
        document.body.appendChild(el);
      }
    } else if (el) { el.remove(); }
  }
  window.addEventListener('online', flag);
  window.addEventListener('offline', flag);
  document.addEventListener('DOMContentLoaded', flag);
})();
