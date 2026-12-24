// The first screen: the relief, the pins, the sun and the list of walls. Works on a still picture where 3D is off.
const $ = (s, r = document) => r.querySelector(s), { load, openRoute, PRO } = window.AKAIWA
const hero = $('.coast'), canvas = $('.coast canvas'), layer = $('.pins'), panel = $('.panel'), body = $('.pbody'), title = $('.phead h2'), back = $('.phead .back')
const month = $('.sunbar select'), hour = $('.sunbar input'), clock = $('.sunbar output'), stills = JSON.parse($('#stills').textContent)
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, phone = () => innerWidth <= 800
const hhmm = h => `${Math.floor(h)}:${String(Math.round(h % 1 * 60)).padStart(2, '0')}`
const guide = await load(), zones = guide.zones, pins = []
let coast = null, shot = 'home', zone = null

const now = new Date().getMonth() + 1
month.value = now >= 4 && now <= 11 ? now : 6

/* ---- pins ---- */
const places = guide.places
const zonePins = [['west', 'nishi-oku', 120, 0], ['naka', 'tobira', 62, 0], ['koganto', 'neko', 60, 0], ['bigwall', 'east-chimney', 118, 0], ['ridges', 'table', 60, 0]]
const spot = id => places.find(p => p.crags.includes(id))
function pin(html, place, stem, click, name) {
  const b = document.createElement('button'); b.className = 'pin off'; b.innerHTML = `<span>${html}</span>`; b.style.setProperty('--stem', stem + 'px'); b.setAttribute('aria-label', name); b.onclick = click; layer.append(b)
  const p = { el: b, place, on: false }; pins.push(p); return p
}
for (const [z, crag, stem] of zonePins) { const q = zones.find(o => o.id === z), n = q.crags.reduce((a, c) => a + c.routes.length, 0); Object.assign(pin(`${q.en}<small>${n} routes</small>`, spot(crag).id, stem, () => openZone(z), `${q.en}, ${n} routes`), { zone: z, level: 'home' }) }
places.filter(p => !p.park).forEach(p => {
  const zs = [...new Set(p.crags.map(c => guide.crags[c].zone.id))]
  for (const z of zs) { const cs = p.crags.map(c => guide.crags[c]).filter(c => c.zone.id === z), lead = cs.find(c => c.acc === 'exact') || cs[0]
    const rank = zones.find(o => o.id === z).crags.filter(c => c.map).map(c => c.map).filter((m, i, a) => a.indexOf(m) === i).indexOf(lead.map)
    Object.assign(pin(`${lead.en}${cs.length > 1 ? `<small>and ${cs.length - 1} more nearby</small>` : ''}`, p.id, 46 + rank * 52, () => openCrag(lead.id), lead.en), { zone: z, level: 'zone' }) }
})
Object.assign(pin('Parking<small>start here</small>', places.find(p => p.park).id, 40, () => { location.href = 'access.html' }, 'Parking, how to get there'), { level: 'all' }).el.classList.add('car')

/* the headline, the sun controls and other labels keep their place: a label that would cover them shows its dot only */
let taken = []
function measure() {
  const o = hero.getBoundingClientRect(), box = (r, m = 10) => [r.left - o.left - m, r.top - o.top - m, r.right - o.left + m, r.bottom - o.top + m]
  const lines = e => { const g = document.createRange(); g.selectNodeContents(e); return [...g.getClientRects()] }
  taken = document.body.classList.contains('exploring') ? (phone() ? [[0, 0, hero.clientWidth, 64], [hero.clientWidth - 64, 0, hero.clientWidth, 116]] : []) : [...document.querySelectorAll('.say h1,.say p')].flatMap(lines).concat($('.choose').getBoundingClientRect()).map(r => box(r))
  for (const p of pins) p.wide = p.el.firstChild.offsetWidth, p.tall = p.el.firstChild.offsetHeight, p.stem ??= parseFloat(p.el.style.getPropertyValue('--stem'))
}
const hits = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]
function draw() {
  const full = taken.slice()
  for (const p of pins) {
    const show = p.level === 'all' ? !zone || zone.id === 'koganto' : zone ? p.level === 'zone' && p.zone === zone.id : p.level === 'home'
    let at = null
    if (show && coast && hero.classList.contains('live')) at = coast.project(p.place)
    else if (show) {
      const s = stills[shot + (phone() && !open() ? '-tall' : '')], q = s?.pins[p.place], w = hero.clientWidth, h = $('.coast picture').offsetHeight
      if (q) { const k = Math.max(w / s.w, h / s.h); at = { x: (q[0] - .5) * s.w * k + w / 2, y: (q[1] - .5) * s.h * k + h / 2, on: true } }
    }
    const free = document.body.classList.contains('exploring'), wide = p.wide || 0, room = (free && !phone() ? hero.clientWidth - panel.offsetWidth : hero.clientWidth) - 12
    const on = !!at && at.on && !taken.some(t => hits([at.x - 8, at.y - 8, at.x + 8, at.y + 8], t)) && at.x > 8 && at.x < room - 20 && at.y > 90 && at.y < hero.clientHeight * (free && phone() ? .42 : .9)
    if (on !== p.on) { p.on = on; p.el.classList.toggle('off', !on); p.el.tabIndex = on ? 0 : -1 }
    if (on) { p.el.style.transform = `translate3d(${at.x.toFixed(1)}px,${at.y.toFixed(1)}px,0)`; p.at = at; p.dx = Math.min(0, room - at.x - wide); p.dot = [at.x - 7, at.y - 7, at.x + 7, at.y + 7] }
  }
  // the chosen pin gets its label first, then the others where there is room
  for (const p of pins.filter(p => p.on).sort((a, b) => b.el.classList.contains('on') - a.el.classList.contains('on'))) {
    const place = k => [p.at.x + p.dx, p.at.y - k - p.tall, p.at.x + p.dx + p.wide, p.at.y - k], bad = r => r[1] < 6 || full.some(t => hits(r, t)) || pins.some(o => o !== p && o.on && hits(r, o.dot))
    const stem = bad(place(p.stem)) ? 20 : p.stem, r = place(stem), bare = bad(r) && !p.el.classList.contains('on')
    if (stem !== p.now) { p.now = stem; p.el.style.setProperty('--stem', stem + 'px') }
    p.el.firstChild.style.translate = `${p.dx.toFixed(0)}px`; if (bare !== p.bare) { p.bare = bare; p.el.classList.toggle('bare', bare) }
    if (!bare) full.push([r[0] - 6, r[1] - 6, r[2] + 6, r[3] + 6])
  }
}

/* ---- sun ---- */
function day() { const a = guide.day[month.value - 1]; hour.min = a[0] - .5; hour.max = a[1] + .75 // from first light to the blue hour
   $('.sunbar').style.setProperty('--dawn', a[0]) }
const lit = m => { const s = guide.sun[m]; return s ? +(s.months[month.value - 1][Math.round(hour.value * 4)] || 0) || 0 : null }
const litText = m => { const v = lit(m), [a, b] = guide.day[month.value - 1]; if (v !== null && (+hour.value < a || +hour.value > b)) return `<small class="sunny no">${+hour.value < a ? 'Before sunrise' : 'After sunset'}</small>`; return v === null ? '' : `<small class="sunny${v < 4 ? ' no' : ''}">${v >= 7 ? 'In the sun' : v >= 4 ? 'Partly in the sun' : v >= 1 ? 'Mostly in shade' : 'In shade'} at ${hhmm(+hour.value)}</small>` }
function sun() {
  clock.textContent = hhmm(+hour.value); hour.setAttribute('aria-valuetext', clock.textContent)
  if (coast) coast.setSun(+month.value, +hour.value); else if (!open()) picture('home')
  document.querySelectorAll('[data-sun]').forEach(e => { e.innerHTML = litText(e.dataset.sun) })
}
function chart() {
  const [a, b] = guide.day[month.value - 1], from = Math.floor(a), to = Math.ceil(b)
  document.querySelectorAll('.sunny-day .cells').forEach(c => { const m = guide.sun[c.dataset.m].months[month.value - 1]; c.innerHTML = Array.from({ length: (to - from) * 4 }, (_, i) => { const v = m[from * 4 + i]; return v === '.' ? '<i class="n"></i>' : `<i style="--v:${v}"></i>` }).join('') })
  $('.sunny-day .hours').innerHTML = Array.from({ length: 5 }, (_, i) => `<span>${hhmm(from + (to - from) * i / 4)}</span>`).join('')
  document.querySelectorAll('.sunny-day .months button').forEach(x => x.setAttribute('aria-pressed', x.dataset.m === month.value))
}
hour.addEventListener('input', sun)
month.addEventListener('change', () => { day(); sun(); chart() })
document.querySelectorAll('.sunny-day .months button').forEach(b => b.addEventListener('click', () => { month.value = b.dataset.m; day(); sun(); chart() }))
day(); hour.value = 17.5; sun(); chart()

/* ---- list of walls ---- */
const X = '<svg class="ic"><use href="#i-x"/></svg>'
function head(name, ja, up) {
  panel.classList.toggle('tall', !!up)
  title.innerHTML = name + (ja ? `<span class="ja" lang="ja">${ja}</span>` : ''); back.hidden = !up; back.onclick = up; body.scrollTop = 0
}
function open() { return document.body.classList.contains('exploring') }
// without 3D the hour picks one of five pictures of the same coast
function light() { const [a, b] = guide.day[month.value - 1], h = +hour.value; return h < a + 1.75 ? '-dawn' : h > b + .3 ? '-blue' : h > b - .6 ? '-dusk' : h < b - 3.5 ? '-noon' : '' }
function picture(name) { if (name === 'home' && !open()) name += light(); if (name === shot && name !== 'home') return; shot = name; if (!coast) { const s = $('.coast picture source'), i = $('.coast picture img'); s.srcset = `coast/${name}${open() ? '' : '-tall'}.webp`; i.srcset = ''; i.src = `coast/${name}.webp`; draw() } }
function explore() {
  if (!document.body.classList.contains('exploring')) { document.body.classList.add('exploring'); coast?.explore(true); coast?.pause(false); history.pushState({ wall: 1 }, '') }
  phone() ? coast?.offset(0, .19) : coast?.offset(.16, 0); measure()
}
const rest = () => coast?.offset(0, phone() ? -.13 : 0) // on a phone the cliffs stand below the headline
function leave(fromBack) { document.body.classList.remove('exploring'); panel.classList.remove('tall'); zone = null; picture('home'); rest(); coast?.explore(false); measure(); draw(); if (fromBack !== true && history.state?.wall) history.back() }
addEventListener('popstate', () => { if (document.body.classList.contains('exploring')) leave(true) })
function allZones() {
  zone = null; explore(); picture('home'); head('Choose a wall')
  body.innerHTML = `<ul class="plist">${zones.map(z => `<li><button data-z="${z.id}"><b>${z.en}</b><small>${z.tag}</small><span class="num">${z.crags.reduce((a, c) => a + c.routes.length, 0)}</span></button></li>`).join('')}</ul>`
  coast?.look(phone() ? [-900, 330, -1500] : [-700, 300, -1250], [-60, 90, -40], 2.4); draw()
}
const VIEW = { west: [['west-wall', 'crystal', 'face44'], { side: -150, far: 430, up: 70 }], naka: [['tobira', 'oku-risu'], { side: -170, far: 380, up: 70 }], koganto: [['neko', 'east-chimney'], { side: -260, far: 420, up: 60 }], bigwall: [['east-chimney'], { side: 150, far: 420, up: 40 }], ridges: [['table'], { side: -190, far: 400, up: 60 }] }
function fly(z) { const v = VIEW[z]; if (v) coast?.go(v[0].map(c => spot(c).id), v[1]); else coast?.look([-1450, 260, -900], [-840, 110, -60], 3) }
function openZone(id) {
  zone = zones.find(z => z.id === id); explore(); picture(id); head(zone.en, zone.ja, allZones); fly(id)
  body.innerHTML = `<p>${zone.lede}</p>${zone.crags.some(c => c.map) ? '' : '<p class="quiet">The book has no coordinates for these towers, so there is no pin. The camera shows the coast west of the pass.</p>'}<ul class="plist">${zone.crags.map(c => `<li><button data-c="${c.id}"><b>${c.en}</b><small>${c.gloss || c.ja || ''}</small>${c.acc === 'exact' ? `<span data-sun="${c.map}"></span>` : ''}<span class="num">${c.routes.length}</span></button></li>`).join('')}</ul><h3 style="margin:28px 0 10px">Approach</h3>${zone.intro}<p><a class="btn" href="zone-${id}.html">Open the full page</a></p>`
  sun(); draw()
}
function openCrag(id) {
  const c = guide.crags[id]; zone = c.zone; explore(); head(c.en, c.ja, () => openZone(zone.id))
  if (c.map && spot(id) && !spot(id).park) coast?.go([spot(id).id], { side: c.zone.id === 'bigwall' ? 110 : -120, far: 270, up: 42 })
  body.innerHTML = `${c.blurb ? `<p>${c.blurb}</p>` : ''}${c.acc === 'exact' ? `<p data-sun="${c.map}"></p>` : c.map ? '<p class="quiet">The pin is the nearest verified point, not the rock itself.</p>' : ''}<ul class="plist">${c.routes.map(r => `<li><button data-r="${r.i}"><b>${r.n} ${r.en}</b><small><span class="pro p-${r.p}">${PRO[r.p][0]}</span>${r.l ? ' ' + r.l : ''} ${'★'.repeat(r.s)}</small><span class="num">${r.g.split(' / ')[0]}${r.g.includes(' / ') ? ' …' : ''}</span></button></li>`).join('')}</ul><p style="margin-top:24px"><a class="btn" href="zone-${zone.id}.html#${id}">Topo and all notes</a></p>`
  body.dataset.c = id; pins.forEach(p => p.el.classList.toggle('on', p.level === 'zone' && p.place === spot(id)?.id)); sun(); draw()
}
body.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.z) openZone(b.dataset.z); else if (b.dataset.c) openCrag(b.dataset.c); else if (b.dataset.r) openRoute(body.dataset.c, +b.dataset.r, false) })
$('.choose').addEventListener('click', allZones); $('.phead .x.shut').addEventListener('click', leave)
$('.grab').addEventListener('click', () => panel.classList.toggle('tall'))
addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('exploring') && !document.querySelector('dialog[open],#sr.on')) leave() })
addEventListener('resize', () => { measure(); draw() }); document.fonts.ready.then(() => { measure(); draw() }); measure(); draw()

/* ---- 3D, when the phone can and the visitor wants movement ---- */
const can = () => { try { const g = document.createElement('canvas').getContext('webgl2'); return g && !/swiftshader|llvmpipe/i.test(g.getParameter(g.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL || g.RENDERER)) } catch { return false } }
if (!calm && can()) {
  try {
    const { start } = await import('./coast.js')
    coast = await start(canvas, { small: phone(), places })
    sun(); rest(); measure(); coast.onpaint(draw)
    canvas.addEventListener('webglcontextlost', () => { hero.classList.remove('live'); coast.pause(true); coast = null; draw() })
    if (document.body.classList.contains('exploring')) { coast.explore(true); zone ? fly(zone.id) : 0 }
    coast.begin(); requestAnimationFrame(() => requestAnimationFrame(() => hero.classList.add('live')))
    new IntersectionObserver(([e]) => coast?.pause(!e.isIntersecting)).observe(hero)
    document.addEventListener('visibilitychange', () => coast?.pause(document.hidden || hero.getBoundingClientRect().bottom < 0))
    if (!phone()) hero.addEventListener('pointermove', e => { if (e.pointerType !== 'touch') coast?.hand(e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1) })
    let grab = null
    canvas.addEventListener('pointerdown', e => { grab = [e.clientX, e.clientY] })
    canvas.addEventListener('pointerup', e => { if (grab && !document.body.classList.contains('exploring') && Math.hypot(e.clientX - grab[0], e.clientY - grab[1]) > 40 && !phone()) allZones(); grab = null })
  } catch (e) { coast = null; draw() }
}
