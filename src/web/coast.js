// The relief of the Akaiwa coast. Bundle: npx esbuild src/web/coast.js --bundle --minify --format=esm --outfile=src/web/dist/coast.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, BufferGeometry, BufferAttribute, Mesh, MeshStandardMaterial, ShaderMaterial, PlaneGeometry,
  SphereGeometry, DirectionalLight, HemisphereLight, Vector3, Color, Texture, DataTexture, RedFormat, UnsignedByteType, LinearFilter,
  LinearMipmapLinearFilter, SRGBColorSpace, ACESFilmicToneMapping, PCFShadowMap, CatmullRomCurve3, BackSide, Vector4
} from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

const LAT = 43.237, LNG = 140.9925, TILE = 40075016.7 * Math.cos(LAT * Math.PI / 180) / 2 ** 17
const tileX = lng => (lng + 180) / 360 * 2 ** 17
const tileY = lat => (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) * 2 ** 16
const X0 = tileX(LNG), Y0 = tileY(LAT)
const picture = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src })

/** NOAA's short formula. Month 1-12 (its 15th day), hour in Japan time. Same as src/sun.py. */
export function sunAt(month, hour) {
  const day = Math.floor((Date.UTC(2026, month - 1, 15) - Date.UTC(2025, 11, 31)) / 864e5), { sin, cos } = Math
  const g = 2 * Math.PI / 365 * (day - 1 + (hour - 12) / 24)
  const eq = 229.18 * (.000075 + .001868 * cos(g) - .032077 * sin(g) - .014615 * cos(2 * g) - .040849 * sin(2 * g))
  const dec = .006918 - .399912 * cos(g) + .070257 * sin(g) - .006758 * cos(2 * g) + .000907 * sin(2 * g) - .002697 * cos(3 * g) + .00148 * sin(3 * g)
  const ha = ((hour * 60 + eq + 4 * LNG - 540) / 4 - 180) * Math.PI / 180, la = LAT * Math.PI / 180
  const alt = Math.asin(sin(la) * sin(dec) + cos(la) * cos(dec) * cos(ha))
  const az = Math.atan2(-sin(ha) * cos(dec), sin(dec) * cos(la) - cos(dec) * cos(ha) * sin(la))
  return { alt, az, dir: new Vector3(sin(az) * cos(alt), sin(alt), -cos(az) * cos(alt)) }
}

async function heights(src, [cols, rows]) {
  const img = await picture(src), c = document.createElement('canvas')
  c.width = cols; c.height = rows
  const g = c.getContext('2d', { willReadFrequently: true, colorSpace: 'srgb' }); g.drawImage(img, 0, 0)
  const d = g.getImageData(0, 0, cols, rows).data, h = new Float32Array(cols * rows)
  for (let i = 0; i < h.length; i++) h[i] = (d[i * 4] * 256 + d[i * 4 + 1] - 40) / 10
  return h
}

function land(h, cols, rows, box, change) {
  const [x0, z0, w, d] = box, sx = w / cols, sz = d / rows, pos = new Float32Array(h.length * 3), nor = new Float32Array(h.length * 3), uv = new Float32Array(h.length * 2), at = (x, y) => h[Math.min(rows - 1, Math.max(0, y)) * cols + Math.min(cols - 1, Math.max(0, x))]
  for (let y = 0, i = 0; y < rows; y++) for (let x = 0; x < cols; x++, i++) {
    const wx = x0 + (x + .5) * sx, wz = z0 + (y + .5) * sz
    pos[i * 3] = wx; pos[i * 3 + 1] = change ? change(h[i], wx, wz) : h[i]; pos[i * 3 + 2] = wz
    const nx = (at(x - 1, y) - at(x + 1, y)) / (2 * sx), nz = (at(x, y - 1) - at(x, y + 1)) / (2 * sz), l = Math.hypot(nx, 1, nz)
    nor[i * 3] = nx / l; nor[i * 3 + 1] = 1 / l; nor[i * 3 + 2] = nz / l
    uv[i * 2] = (x + .5) / cols; uv[i * 2 + 1] = 1 - (y + .5) / rows
  }
  const idx = new Uint32Array((cols - 1) * (rows - 1) * 6); let n = 0
  for (let y = 0; y < rows - 1; y++) for (let x = 0; x < cols - 1; x++) {
    const a = y * cols + x, b = a + 1, c = a + cols, e = c + 1
    if (h[a] < -1 && h[b] < -1 && h[c] < -1 && h[e] < -1) continue
    if (Math.abs(h[a] - h[e]) < Math.abs(h[b] - h[c])) { idx[n++] = a; idx[n++] = c; idx[n++] = e; idx[n++] = a; idx[n++] = e; idx[n++] = b }
    else { idx[n++] = a; idx[n++] = c; idx[n++] = b; idx[n++] = b; idx[n++] = c; idx[n++] = e }
  }
  const geo = new BufferGeometry()
  geo.setAttribute('position', new BufferAttribute(pos, 3)); geo.setAttribute('normal', new BufferAttribute(nor, 3)); geo.setAttribute('uv', new BufferAttribute(uv, 2))
  geo.setIndex(new BufferAttribute(idx.slice(0, n), 1))
  return geo
}

const NOISE = `
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return noise(p)*.5+noise(p*2.1+7.)*.27+noise(p*4.3+3.)*.15+noise(p*8.7)*.08;}`
const HAZE = `vec3 haze(vec3 col,vec3 at,vec3 eye){vec3 v=at-eye;float d=length(v);float k=1.-exp(-pow(d/uFar,1.35));float s=pow(max(dot(v/d,uSun),0.),6.);return mix(col,uFog+uGlow*s*.55,clamp(k,0.,1.));}`

export async function start(canvas, { base = 'coast/', small = false, places = [], still = false } = {}) {
  const meta = await (await fetch(base + 'coast.json')).json(), tag = small ? '-s' : ''
  const [cols, rows] = meta.near.heights[small ? '-s' : 'full'], [fc, fr] = meta.far.heights.full
  const [h, photo, fh, fphoto] = await Promise.all([heights(`${base}near-height${tag}.webp`, [cols, rows]), picture(`${base}near-photo${tag}.webp`), heights(`${base}far-height.webp`, [fc, fr]), picture(`${base}far-photo.webp`)])
  const box = [(meta.near.x - X0) * TILE, (meta.near.y - Y0) * TILE, meta.near.w * TILE, meta.near.h * TILE]
  const F = TILE * 8, fbox = [(meta.far.x - X0 / 8) * F, (meta.far.y - Y0 / 8) * F, meta.far.w * F, meta.far.h * F]

  const gl = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: still })
  gl.toneMapping = ACESFilmicToneMapping; gl.shadowMap.enabled = true; gl.shadowMap.type = PCFShadowMap; gl.shadowMap.autoUpdate = false
  const scene = new Scene(), cam = new PerspectiveCamera(38, 1, 4, 14000)
  const u = { uSun: { value: new Vector3() }, uFog: { value: new Color() }, uGlow: { value: new Color() }, uTop: { value: new Color() }, uSunCol: { value: new Color() }, uFar: { value: 5200 }, uTime: { value: 0 }, uDay: { value: 1 } }
  const tex = i => { const t = new Texture(i); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; t.minFilter = LinearMipmapLinearFilter; t.needsUpdate = true; return t }
  const map = tex(photo)

  const ground = (m, near) => {
    const mat = new MeshStandardMaterial({ map: m, roughness: 1, metalness: 0 })
    mat.onBeforeCompile = s => {
      Object.assign(s.uniforms, u)
      s.vertexShader = 'varying vec3 vAt;varying vec3 vUp;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt=position;vUp=normal;')
      s.fragmentShader = `varying vec3 vAt;varying vec3 vUp;uniform vec3 uSun,uFog,uGlow;uniform float uFar;${NOISE}${HAZE}\n` + s.fragmentShader
        .replace('#include <map_fragment>', `#include <map_fragment>
          vec3 pc=diffuseColor.rgb;float lum=dot(pc,vec3(.3,.59,.11));
          pc=mix(vec3(lum),pc,.82)*1.05;
          ${near ? `vec3 n0=normalize(vUp);float steep=smoothstep(.70,.46,n0.y);
          vec2 q=abs(n0.x)>abs(n0.z)?vAt.zy:vAt.xy;
          float big=fbm(q*.045),fine=fbm(q*vec2(.42,.34)+big*3.),crack=fbm(vec2(q.x*.62+big*5.,q.y*.24+fine*1.5));
          vec3 rock=mix(vec3(.13,.108,.10),vec3(.345,.275,.232),smoothstep(.22,.72,fine*.45+big*.65));rock=mix(rock,vec3(.30,.175,.125),smoothstep(.5,.75,fbm(q*.021+4.))*.55);
          rock*=mix(.5,1.1,smoothstep(.25,.52,crack));
          rock=mix(rock,pc*1.15,.28);
          float bush=smoothstep(.52,.66,fbm(vAt.xz*.12+q.y*.05))*smoothstep(.36,.62,n0.y);
          pc=mix(pc,mix(rock,pc*.9,bush),steep*.94);
          pc*=mix(.86,1.12,fbm(vAt.xz*.35));
          float wet=smoothstep(3.2,.4,vAt.y);pc*=mix(1.,.5,wet);` : ''}
          diffuseColor.rgb=pc;`)
        .replace('#include <normal_fragment_maps>', near ? `#include <normal_fragment_maps>
          {vec3 nn=normalize(vUp);vec2 q2=abs(nn.x)>abs(nn.z)?vAt.zy:vAt.xy;float st=smoothstep(.76,.5,nn.y);float e=.35;
          vec2 k=mix(vec2(.45),vec2(.34,.27),st);vec2 c=mix(vAt.xz,q2,step(.5,st));float a0=fbm(c*k),a1=fbm((c+vec2(e,0.))*k),a2=fbm((c+vec2(0.,e))*k);
          float fade=1.-smoothstep(300.,1500.,length(vViewPosition));
          vec3 bump=vec3((a0-a1),(a0-a2),0.)*mix(2.4,3.4,st)*fade;normal=normalize(normal+bump);}` : '#include <normal_fragment_maps>')
        .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb=haze(gl_FragColor.rgb,vAt,cameraPosition);\n#include <tonemapping_fragment>')
    }
    return mat
  }
  const near = new Mesh(land(h, cols, rows, box), ground(map, true)); near.castShadow = near.receiveShadow = true; near.frustumCulled = false
  const inside = (x, z) => Math.min(x - box[0], box[0] + box[2] - x, z - box[1], box[1] + box[3] - z)
  const far = new Mesh(land(fh, fc, fr, fbox, (y, x, z) => y - Math.max(0, Math.min(60, inside(x, z) * .6))), ground(tex(fphoto), false)); far.frustumCulled = false
  scene.add(near, far)

  // how close to land each bit of sea is, for the shallows and the white water
  const mw = 280, mh = 180, mask = new Float32Array(mw * mh)
  for (let y = 0; y < mh; y++) for (let x = 0; x < mw; x++) mask[y * mw + x] = h[Math.floor(y * rows / mh) * cols + Math.floor(x * cols / mw)] > .2 ? 1 : 0
  const blur = (a, r) => { for (const [n, m, s, t] of [[mh, mw, 1, mw], [mw, mh, mw, 1]]) for (let j = 0; j < n; j++) { const row = Array.from({ length: m }, (_, i) => a[j * t + i * s]); let sum = 0; for (let i = -r; i <= r; i++) sum += row[Math.min(m - 1, Math.max(0, i))]; for (let i = 0; i < m; i++) { a[j * t + i * s] = sum / (2 * r + 1); sum += row[Math.min(m - 1, i + r + 1)] - row[Math.max(0, i - r)] } } }
  blur(mask, 4); blur(mask, 4)
  const shore = new DataTexture(Uint8Array.from(mask, v => v * 255), mw, mh, RedFormat, UnsignedByteType); shore.minFilter = shore.magFilter = LinearFilter; shore.needsUpdate = true
  const sea = new Mesh(new PlaneGeometry(26000, 26000).rotateX(-Math.PI / 2), new ShaderMaterial({
    uniforms: { ...u, uShore: { value: shore }, uPhoto: { value: map }, uBox: { value: new Vector4(...box) } },
    vertexShader: 'varying vec3 vAt;void main(){vAt=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vAt,1.);}',
    fragmentShader: `varying vec3 vAt;uniform vec3 uSun,uFog,uGlow,uTop,uSunCol;uniform float uFar,uTime,uDay;uniform sampler2D uShore,uPhoto;uniform vec4 uBox;${NOISE}${HAZE}
      float wave(vec2 p){return fbm(p*.018+vec2(uTime*.05,uTime*.03))*2.4+fbm(p*.09+vec2(-uTime*.12,uTime*.16))*.7+fbm(p*.33+vec2(uTime*.3,-uTime*.2))*.16;}
      void main(){vec3 v=cameraPosition-vAt;float d=length(v);v/=d;float e=.8+d*.0016;vec2 p=vAt.xz;float w=wave(p);
      float calm=1./(1.+d*.0011);vec3 n=normalize(vec3((w-wave(p+vec2(e,0.)))*calm*.9,e,(w-wave(p+vec2(0.,e)))*calm*.9));
      float fr=.02+.98*pow(1.-max(dot(n,v),0.),5.);vec3 r=reflect(-v,n);
      vec3 sky=mix(uFog,uTop,pow(clamp(r.y,0.,1.),.55));
      vec2 uv=(p-uBox.xy)/uBox.zw;float inb=step(0.,uv.x)*step(uv.x,1.)*step(0.,uv.y)*step(uv.y,1.);
      float s=texture2D(uShore,uv).r*inb;vec3 bed=texture2D(uPhoto,vec2(uv.x,1.-uv.y)).rgb;
      vec3 deep=mix(vec3(.004,.016,.022),vec3(.006,.036,.050),uDay);
      vec3 col=mix(deep,bed*vec3(.42,.72,.74)*(.12+.75*uDay),smoothstep(.05,.62,s)*.85);
      col=mix(col,sky,fr*.8);
      float glint=pow(max(dot(normalize(v+uSun),n),0.),mix(420.,90.,clamp(d/3500.,0.,1.)));col+=uSunCol*glint*2.2*smoothstep(-.02,.06,uSun.y);
      float f=smoothstep(.40,.50,s+(fbm(p*.13+uTime*.12)-.5)*.30+sin(uTime*.6+p.x*.02)*.02)*smoothstep(.40,.62,fbm(p*.42-uTime*.1));
      col=mix(col,vec3(.62,.68,.70)*(.10+.9*uDay),f*.6);
      gl_FragColor=vec4(haze(col,vAt,cameraPosition),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`
  })); sea.position.y = .5; scene.add(sea)

  const sky = new Mesh(new SphereGeometry(12000, 48, 24), new ShaderMaterial({
    side: BackSide, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 vD;void main(){vD=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 vD;uniform vec3 uSun,uFog,uGlow,uTop,uSunCol;uniform float uTime,uDay;${NOISE}
      void main(){vec3 d=normalize(vD);float y=max(d.y,0.);vec3 c=mix(uFog,uTop,pow(clamp(y*1.7,0.,1.),.6));float k=max(dot(d,uSun),0.);
      c+=uGlow*(pow(k,6.)*.55+pow(k,60.)*.6)+uSunCol*smoothstep(.99985,.99994,k)*6.*step(0.,uSun.y);
      vec2 p=d.xz/(d.y+.12);float cl=smoothstep(.48,.86,fbm(p*vec2(.8,2.2)+uTime*.004))*smoothstep(.02,.2,d.y);
      c=mix(c,mix(uFog*1.1,uSunCol*.42+uGlow*.5,pow(k,3.)*.6+.12),cl*.42);
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`
  })); scene.add(sky)

  const light = new DirectionalLight(0xffffff, 3), amb = new HemisphereLight(0xffffff, 0x223322, 1)
  light.castShadow = true; light.shadow.mapSize.set(small ? 2048 : 4096, small ? 2048 : 4096); light.shadow.bias = -.0004; light.shadow.normalBias = 2.2
  Object.assign(light.shadow.camera, { left: -1500, right: 1500, top: 620, bottom: -620, near: 100, far: 5200 }); scene.add(light, light.target, amb)

  const lerp = (stops, x) => { let i = 0; while (i < stops.length - 2 && x > stops[i + 1][0]) i++; const [a, ca] = stops[i], [b, cb] = stops[i + 1]; return new Color(ca).lerp(new Color(cb), Math.min(1, Math.max(0, (x - a) / (b - a)))) }
  function setSun(month, hour) {
    const s = sunAt(month, hour), deg = s.alt * 180 / Math.PI, up = Math.max(0, Math.min(1, (deg + 4) / 16))
    u.uSun.value.copy(s.dir); u.uDay.value = Math.max(.05, Math.min(1, (deg + 5) / 24))
    u.uTop.value.copy(lerp([[-8, '#050f1a'], [0, '#132539'], [12, '#1d4262'], [30, '#2c6590'], [50, '#2d6da6']], deg)); u.uFog.value.copy(lerp([[-8, '#0c1c2a'], [-1, '#565b70'], [6, '#8f8a96'], [16, '#a3a2a6'], [26, '#aebdc4'], [50, '#a9c4d3']], deg))
    u.uGlow.value.copy(lerp([[-8, '#000000'], [-1, '#c0522e'], [6, '#ff9a4d'], [20, '#c9a070'], [50, '#5a5a50']], deg)); u.uSunCol.value.copy(lerp([[-2, '#ff5a24'], [5, '#ff9c52'], [18, '#ffd7a4'], [45, '#fff3e0']], deg))
    light.color.copy(u.uSunCol.value); light.intensity = deg < -1 ? 0 : 1.2 + 4.2 * Math.min(1, (deg + 1) / 14)
    amb.color.copy(u.uTop.value).lerp(new Color('#cfdde4'), .45); amb.groundColor.set('#26302a'); amb.intensity = .25 + 1.35 * up
    light.target.position.set(0, 120, 60); light.position.copy(light.target.position).addScaledVector(s.dir.y < .02 ? new Vector3(s.dir.x, .02, s.dir.z).normalize() : s.dir, 2600)
    gl.shadowMap.needsUpdate = true; dirty = 3
    return s
  }

  // where things are
  const ground2 = (x, z) => { const c = Math.floor((x - box[0]) / box[2] * cols), r = Math.floor((z - box[1]) / box[3] * rows); return c < 0 || r < 0 || c >= cols || r >= rows ? 0 : Math.max(0, h[r * cols + c]) }
  const world = (lat, lng, lift = 6) => { const x = (tileX(lng) - X0) * TILE, z = (tileY(lat) - Y0) * TILE; let y = 0; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) y = Math.max(y, ground2(x + i * 4, z + j * 4)); return new Vector3(x, y + lift, z) }
  const spots = new Map(places.map(p => [p.id, world(p.lat, p.lng, p.lift)]))

  const eye = new CatmullRomCurve3([[-1500, 250, -760], [-1050, 190, -800], [-620, 225, -860], [-150, 165, -900], [260, 215, -860], [640, 180, -800]].map(p => new Vector3(...p)))
  const aim = new CatmullRomCurve3([[-560, 120, -60], [-330, 118, -60], [-60, 122, -60], [330, 116, -40], [560, 118, -40], [900, 105, -60]].map(p => new Vector3(...p)))
  const view = { portrait: false, w: 1, h: 1, shift: 0 }
  const ctl = new OrbitControls(cam, canvas); Object.assign(ctl, { enabled: false, enableDamping: true, dampingFactor: .07, minDistance: 110, maxDistance: 1500, maxPolarAngle: 1.5, minPolarAngle: .5, zoomSpeed: .7, rotateSpeed: .55, screenSpacePanning: false })
  let mode = 'flight', t0 = 0, clock = 0, fly = null, dirty = 3, last = 0, run = true
  const flight = s => { const k = .5 - .5 * Math.cos((s / 95 + .235) * Math.PI * 2), p = eye.getPoint(k), a = aim.getPoint(k); if (view.portrait) { p.z -= 260; p.y += 40; a.y -= 25 } return [p, a] }
  function aimAt(p, a, sec = 2.6) {
    if (!sec) { cam.position.copy(p); ctl.target.copy(a); cam.lookAt(a); dirty = 3; return }
    fly = { p0: cam.position.clone(), a0: ctl.target.clone(), p, a, t: 0, sec, hop: Math.min(160, cam.position.distanceTo(p) * .12) }
  }
  /** Fly to one or several places. `side` moves the camera along the coast, `far` is the distance in metres. */
  function go(ids, { side = -210, far: dist = 470, up = 80, sec = 2.6 } = {}) {
    const all = ids.map(i => spots.get(i)).filter(Boolean); if (!all.length) return
    const a = all.reduce((s, p) => s.add(p), new Vector3()).divideScalar(all.length); a.y -= 18
    const k = view.portrait ? 1.35 : 1, p = new Vector3(a.x + side, Math.max(26, a.y + up), a.z - dist * k)
    p.y = Math.max(p.y, ground2(p.x, p.z) + 30); mode = 'explore'; aimAt(p, a, sec)
  }
  const look = (p, a, sec) => { mode = 'explore'; aimAt(new Vector3(...p), new Vector3(...a), sec) }
  function size() {
    const w = canvas.clientWidth, hh = canvas.clientHeight; if (!w || !hh) return
    view.w = w; view.h = hh; view.portrait = w < hh * .8
    gl.setPixelRatio(Math.min(devicePixelRatio, small ? 1.75 : 1.5)); gl.setSize(w, hh, false); cam.aspect = w / hh; cam.fov = view.portrait ? 46 : 36
    offset(view.shift, view.up || 0)
  }
  /** Move the middle of the picture away from the panel (fractions of the screen). */
  function offset(x = 0, y = 0) { view.shift = x; view.up = y; if (x || y) cam.setViewOffset(view.w, view.h, x * view.w, y * view.h, view.w, view.h); else cam.clearViewOffset(); cam.updateProjectionMatrix(); dirty = 3 }
  const v = new Vector3()
  function project(id) {
    const p = spots.get(id); v.copy(p).project(cam)
    return { x: (v.x * .5 + .5) * view.w, y: (-v.y * .5 + .5) * view.h, on: v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05, d: cam.position.distanceTo(p) }
  }
  let paint = () => {}
  function frame(ms) {
    if (!run) return
    requestAnimationFrame(frame)
    const dt = Math.min(.05, (ms - last) / 1000 || .016); last = ms; clock += dt; u.uTime.value = clock
    if (fly) {
      fly.t = Math.min(1, fly.t + dt / fly.sec); const e = fly.t < .5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2
      cam.position.lerpVectors(fly.p0, fly.p, e); cam.position.y += Math.sin(e * Math.PI) * fly.hop; ctl.target.lerpVectors(fly.a0, fly.a, e); cam.lookAt(ctl.target)
      if (fly.t >= 1) fly = null
    } else if (mode === 'flight') { t0 += dt; const [p, a] = flight(t0); cam.position.copy(p); ctl.target.copy(a); cam.lookAt(a) }
    else if (ctl.enabled) { ctl.update(); cam.position.y = Math.max(cam.position.y, ground2(cam.position.x, cam.position.z) + 14, 8) }
    gl.render(scene, cam); paint()
  }
  size(); new ResizeObserver(size).observe(canvas); ctl.target.set(0, 150, 60)
  return {
    setSun, go, look, project, offset, sunAt, size,
    onpaint: f => { paint = f },
    explore(on) { ctl.enabled = on; if (on) mode = 'explore'; else { const [p, a] = flight(t0); aimAt(p, a, 2.2); mode = 'flight' } },
    pause(off) { if (off) run = false; else if (!run) { run = true; last = 0; requestAnimationFrame(frame) } },
    begin() { requestAnimationFrame(frame) },
    draw(time = 20) { u.uTime.value = time; if (mode === 'flight' && !fly) { const [p, a] = flight(t0); cam.position.copy(p); ctl.target.copy(a); cam.lookAt(a) } gl.shadowMap.needsUpdate = true; gl.render(scene, cam) }
  }
}
