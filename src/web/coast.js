// The relief of the Akaiwa coast. Bundle: npx esbuild src/web/coast.js --bundle --minify --format=esm --outfile=src/web/dist/coast.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, BufferGeometry, BufferAttribute, Mesh, MeshStandardMaterial, ShaderMaterial, PlaneGeometry,
  SphereGeometry, DirectionalLight, HemisphereLight, Vector3, Color, Texture, DataTexture, RedFormat, UnsignedByteType, LinearFilter,
  LinearMipmapLinearFilter, SRGBColorSpace, NeutralToneMapping, PCFShadowMap, BackSide, Vector4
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
const SKY = `uniform float uLow;vec3 skyAt(vec3 d){float y=max(d.y,0.);float k=max(dot(d,uSun),0.);float az=dot(normalize(d.xz+1e-5),normalize(uSun.xz+1e-5))*.5+.5;
  vec3 c=mix(uFog,uTop,1.-exp(-y*4.6));c=mix(c,uGlow,clamp(pow(az,3.)*exp(-y*4.2)*.86,0.,1.)*uLow);return c+uGlow*(pow(k,14.)*.16+pow(k,120.)*.42);}`
const HAZE = `vec3 haze(vec3 col,vec3 at,vec3 eye){vec3 v=at-eye;float d=length(v);v/=d;float k=1.-exp(-pow(d/uFar,1.3));return mix(col,skyAt(normalize(vec3(v.x,.015,v.z))),clamp(k,0.,1.));}`

export async function start(canvas, { base = 'coast/', small = false, places = [], still = false } = {}) {
  const meta = await (await fetch(base + 'coast.json')).json(), tag = small ? '-s' : ''
  const [cols, rows] = meta.near.heights[small ? '-s' : 'full'], [fc, fr] = meta.far.heights.full
  const [h, photo, fh, fphoto] = await Promise.all([heights(`${base}near-height${tag}.webp`, [cols, rows]), picture(`${base}near-photo${tag}.webp`), heights(`${base}far-height.webp`, [fc, fr]), picture(`${base}far-photo.webp`)])
  const box = [(meta.near.x - X0) * TILE, (meta.near.y - Y0) * TILE, meta.near.w * TILE, meta.near.h * TILE]
  const F = TILE * 8, fbox = [(meta.far.x - X0 / 8) * F, (meta.far.y - Y0 / 8) * F, meta.far.w * F, meta.far.h * F]

  const gl = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: still })
  gl.toneMapping = NeutralToneMapping; gl.shadowMap.enabled = true; gl.shadowMap.type = PCFShadowMap; gl.shadowMap.autoUpdate = false
  const scene = new Scene(), cam = new PerspectiveCamera(38, 1, 4, 14000)
  const u = { uSun: { value: new Vector3() }, uFog: { value: new Color() }, uGlow: { value: new Color() }, uTop: { value: new Color() }, uSunCol: { value: new Color() }, uFar: { value: 5200 }, uTime: { value: 0 }, uDay: { value: 1 }, uLow: { value: 0 } }
  const tex = i => { const t = new Texture(i); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; t.minFilter = LinearMipmapLinearFilter; t.needsUpdate = true; return t }
  const map = tex(photo)

  const ground = (m, near) => {
    const mat = new MeshStandardMaterial({ map: m, roughness: 1, metalness: 0 })
    mat.onBeforeCompile = s => {
      Object.assign(s.uniforms, u)
      s.vertexShader = 'varying vec3 vAt;varying vec3 vUp;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt=position;vUp=normal;')
      s.fragmentShader = `varying vec3 vAt;varying vec3 vUp;uniform vec3 uSun,uFog,uGlow,uTop;uniform float uFar;${NOISE}${SKY}${HAZE}\n` + s.fragmentShader
        .replace('#include <map_fragment>', `#include <map_fragment>
          vec3 pc=diffuseColor.rgb;float lum=dot(pc,vec3(.3,.59,.11));
          pc=mix(vec3(lum),pc,1.02)*1.02;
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
    fragmentShader: `varying vec3 vAt;uniform vec3 uSun,uFog,uGlow,uTop,uSunCol;uniform float uFar,uTime,uDay;uniform sampler2D uShore,uPhoto;uniform vec4 uBox;${NOISE}${SKY}${HAZE}
      float wave(vec2 p){float b=fbm(p*.006+uTime*.01)*6.;
        return sin(dot(p,vec2(.031,.052))+uTime*.75+b)*.85+sin(dot(p,vec2(-.022,.083))+uTime*1.05+b*1.6)*.42+fbm(p*.05+vec2(-uTime*.10,uTime*.14))*1.5+fbm(p*.21+vec2(uTime*.3,-uTime*.22))*.42;}
      void main(){vec3 v=cameraPosition-vAt;float d=length(v);v/=d;float e=.7+d*.0014;vec2 p=vAt.xz;float w=wave(p);
      float calm=1./(1.+d*.0009);vec3 n=normalize(vec3((w-wave(p+vec2(e,0.)))*calm*.62,e,(w-wave(p+vec2(0.,e)))*calm*.62));
      float fr=.02+.98*pow(1.-max(dot(n,v),0.),5.);vec3 r=reflect(-v,n);r.y=abs(r.y)+.06;
      vec2 uv=(p-uBox.xy)/uBox.zw;float inb=step(0.,uv.x)*step(uv.x,1.)*step(0.,uv.y)*step(uv.y,1.);
      float s=texture2D(uShore,uv).r*inb;vec3 bed=texture2D(uPhoto,vec2(uv.x,1.-uv.y)).rgb;
      vec3 lit=mix(uTop*.6+.02,vec3(1.),uDay);
      vec3 col=mix(vec3(.004,.040,.066),vec3(.010,.105,.135),clamp(w*.18+.4,0.,1.))*(.18+.95*uDay)*lit;
      col=mix(col,(bed*vec3(.5,.95,.95)+vec3(.0,.05,.055))*(.10+.85*uDay)*lit,smoothstep(.08,.60,s)*.85);
      col=mix(col,skyAt(normalize(r)),clamp(fr*.92,0.,.86));
      vec3 hv=normalize(v+uSun);float nh=max(dot(n,hv),0.),far=clamp(d/3000.,0.,1.);
      float spark=smoothstep(.50,.86,noise(p*mix(1.1,.12,far)+vec2(uTime*1.3,-uTime*.9)))*2.2;
      float path=pow(nh,mix(260.,110.,far))*mix(.35+spark,1.25,far*far)+pow(nh,26.)*.07;
      col+=uSunCol*path*2.4*smoothstep(-.025,.03,uSun.y);
      float run=s*30.-uTime*.85+fbm(p*.035+uTime*.03)*7.,roll=pow(sin(run)*.5+.5,5.)*smoothstep(.17,.42,s)*smoothstep(.30,.58,fbm(p*.11+vec2(uTime*.10,0.)));
      float edge=smoothstep(.41,.50,s+(fbm(p*.13+uTime*.10)-.5)*.26+sin(uTime*.7+p.x*.03)*.025),lace=smoothstep(.36,.60,fbm(p*.46-uTime*.12));
      vec3 white=(uSunCol*.55*smoothstep(-.03,.2,uSun.y)+uFog*.55+.04);
      col=mix(col,white,clamp(roll*.75+edge*.85,0.,1.)*lace);
      gl_FragColor=vec4(haze(col,vAt,cameraPosition),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`
  })); sea.position.y = .5; scene.add(sea)

  const sky = new Mesh(new SphereGeometry(12000, 48, 24), new ShaderMaterial({
    side: BackSide, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 vD;void main(){vD=normalize(position);gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);}',
    fragmentShader: `varying vec3 vD;uniform vec3 uSun,uFog,uGlow,uTop,uSunCol;uniform float uTime,uDay;${NOISE}${SKY}
      float veil(vec2 p){p+=vec2(uTime*.006,uTime*.002);vec2 q=vec2(fbm(p*.7),fbm(p*.7+5.2));return fbm(p*vec2(.55,1.9)+q*2.4)*.72+fbm(p*vec2(2.3,6.)+q*5.)*.28;}
      void main(){vec3 d=normalize(vD);vec3 c=skyAt(d);float k=max(dot(d,uSun),0.);
      c+=uSunCol*(smoothstep(.99978,.99990,k)*5.+pow(k,900.)*.9)*smoothstep(-.03,.0,uSun.y);
      vec2 p=d.xz/(max(d.y,0.)+.13);float a=veil(p),b=veil(p+normalize(uSun.xz+1e-5)*.22);
      float cl=smoothstep(.45,.74,a)*smoothstep(.012,.13,d.y);
      float low=1.-smoothstep(.05,.40,uSun.y),edge=clamp(.5+(a-b)*4.5,0.,1.);
      vec3 shade=mix(uFog,uTop,.38)*mix(1.04,.80,low),bright=mix(vec3(1.),uGlow*1.02+.03,low)*mix(.98,.95,low)*smoothstep(-.14,.03,uSun.y);
      vec3 cc=mix(shade,mix(max(bright,shade),bright,low),edge*mix(.85,.45+.55*pow(k*.5+.5,2.),low));
      c=mix(c,cc,cl*.80);
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`
  })); sky.frustumCulled = false; scene.add(sky)

  const light = new DirectionalLight(0xffffff, 3), amb = new HemisphereLight(0xffffff, 0x223322, 1)
  light.castShadow = true; light.shadow.mapSize.set(small ? 2048 : 4096, small ? 2048 : 4096); light.shadow.bias = -.0004; light.shadow.normalBias = 2.2
  Object.assign(light.shadow.camera, { left: -1500, right: 1500, top: 620, bottom: -620, near: 100, far: 5200 }); scene.add(light, light.target, amb)

  const lerp = (stops, x) => { let i = 0; while (i < stops.length - 2 && x > stops[i + 1][0]) i++; const [a, ca] = stops[i], [b, cb] = stops[i + 1]; return new Color(ca).lerp(new Color(cb), Math.min(1, Math.max(0, (x - a) / (b - a)))) }
  function setSun(month, hour) {
    const s = sunAt(month, hour), deg = s.alt * 180 / Math.PI, am = s.az > 0, num = (stops, x) => { let i = 0; while (i < stops.length - 2 && x > stops[i + 1][0]) i++; const [a, p] = stops[i], [b, q] = stops[i + 1]; return p + (q - p) * Math.min(1, Math.max(0, (x - a) / (b - a))) }
    const cold = am ? 1 - Math.min(1, Math.max(0, (deg - 8) / 22)) : 0 // a morning is paler and bluer than an evening
    u.uSun.value.copy(s.dir); u.uDay.value = num([[-9, .03], [-2, .12], [3, .34], [12, .72], [30, 1]], deg); u.uLow.value = num([[-9, 0], [-5, .16], [-1, 1], [12, .62], [26, 0]], deg) * (am ? .72 : 1); u.uFar.value = num([[-6, 3000], [4, 3300], [16, 4800], [40, 7000]], deg)
    u.uTop.value.copy(lerp([[-9, '#071a3a'], [-4, '#0f3a78'], [0, '#2f5f9c'], [6, '#3f78b6'], [16, '#3f82c6'], [35, '#2a75c6'], [60, '#1f6cc2']], deg))
    u.uFog.value.copy(lerp([[-9, '#17355c'], [-4, '#477fb4'], [0, '#93a0ba'], [5, '#c4b3ac'], [12, '#d3c6b6'], [22, '#cbd8df'], [50, '#c3dcea']], deg)).lerp(new Color('#9db1c6'), cold * .85 * num([[-6, 0], [2, 1]], deg))
    u.uGlow.value.copy(lerp([[-9, '#2a3350'], [-4, '#d98a5c'], [0, '#ff7a2c'], [6, '#ffa04e'], [13, '#f2b06c'], [24, '#6b5a42'], [50, '#2c2c2c']], deg)).lerp(new Color('#f3c9a2'), cold * .75 * num([[-6, 0], [2, 1]], deg))
    u.uSunCol.value.copy(lerp([[-2, '#ff3512'], [2, '#ff5a22'], [6, '#ff8038'], [12, '#ffa558'], [20, '#ffcb8c'], [35, '#fff0da'], [60, '#ffffff']], deg)).lerp(new Color('#ffe2c8'), cold * .7)
    light.color.copy(u.uSunCol.value); light.intensity = num([[-1.2, 0], [.5, 3.2], [5, 6.4], [14, 7.4], [30, 6.4], [60, 5.6]], deg)
    amb.color.copy(lerp([[-9, '#3a55a0'], [0, '#7f93d0'], [12, '#8fb0e6'], [40, '#dcebf6']], deg)); amb.groundColor.set(deg > 20 ? '#4a4a3a' : '#2c2f3c'); amb.intensity = num([[-9, .42], [-3, .7], [2, .85], [14, .95], [35, 1.45], [60, 1.7]], deg)
    pose = poseAt(s, deg, am)
    light.target.position.set(0, 120, 60); light.position.copy(light.target.position).addScaledVector(s.dir.y < .02 ? new Vector3(s.dir.x, .02, s.dir.z).normalize() : s.dir, 2600)
    gl.shadowMap.needsUpdate = true; dirty = 3
    return s
  }

  // where things are
  const ground2 = (x, z) => { const c = Math.floor((x - box[0]) / box[2] * cols), r = Math.floor((z - box[1]) / box[3] * rows); return c < 0 || r < 0 || c >= cols || r >= rows ? 0 : Math.max(0, h[r * cols + c]) }
  const world = (lat, lng, lift = 6) => { const x = (tileX(lng) - X0) * TILE, z = (tileY(lat) - Y0) * TILE; let y = 0; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) y = Math.max(y, ground2(x + i * 4, z + j * 4)); return new Vector3(x, y + lift, z) }
  const spots = new Map(places.map(p => [p.id, world(p.lat, p.lng, p.lift)]))

  // the camera follows the hour: towards the sun over the sea at dawn and at sunset, with the sun behind it while the rock glows
  const DAWN = [-1250, 105, -500, 92, -2.2], NOON = [-760, 270, -1080, 152, -8], GOLD = [-1270, 235, -790, 131, -4.4], DUSK = [640, 105, -600, 270, -1.2]
  const soft = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }, mix = (a, b, k) => a.map((q, i) => q + (b[i] - q) * k), hold = (x, a, b) => Math.min(b, Math.max(a, x))
  function poseAt(s, deg, am) {
    const az = (s.az * 180 / Math.PI + 360) % 360
    if (am) return mix([...DAWN.slice(0, 3), hold(az + 26, 85, 108), DAWN[4]], NOON, soft(8, 30, deg))
    return mix(mix(GOLD, NOON, soft(26, 44, deg)), [...DUSK.slice(0, 3), view.portrait ? az - 5 : hold(az - 22, 252, 281), DUSK[4]], 1 - soft(1.5, 6, deg))
  }
  let pose = GOLD, now = null, arrive = 0; const hand = { x: 0, y: 0, tx: 0, ty: 0 }
  const view = { portrait: false, w: 1, h: 1, shift: 0 }
  const ctl = new OrbitControls(cam, canvas); Object.assign(ctl, { enabled: false, enableDamping: true, dampingFactor: .07, minDistance: 110, maxDistance: 1500, maxPolarAngle: 1.5, minPolarAngle: .5, zoomSpeed: .7, rotateSpeed: .55, screenSpacePanning: false })
  let mode = 'flight', clock = 0, fly = null, dirty = 3, last = 0, run = true
  const flight = dt => {
    now = now && dt ? now.map((q, i) => q + (pose[i] - q) * (1 - Math.exp(-dt * 1.7))) : [...pose]
    hand.x += (hand.tx - hand.x) * Math.min(1, dt * 5); hand.y += (hand.ty - hand.y) * Math.min(1, dt * 5)
    const far = (.5 + .5 * Math.cos(Math.PI * arrive)) ** 1.5, a = (now[3] + hand.x * 2.6 - far * 16) * Math.PI / 180, b = (now[4] - hand.y * 1.2 + far * 1.5) * Math.PI / 180
    const fx = Math.sin(a), fz = -Math.cos(a), side = Math.sin(clock * .11) * 42 + hand.x * 46, dist = -(view.portrait ? 270 : 0) - far * 1150
    const p = new Vector3(now[0] - fz * side + fx * dist, now[1] + (view.portrait ? 40 : 0) + Math.sin(clock * .083) * 7 - hand.y * 12, now[2] + fx * side + fz * dist)
    if (far) p.y += (46 - p.y) * far
    return [p, new Vector3(p.x + fx * 1000 * Math.cos(b), p.y + Math.sin(b) * 1000, p.z + fz * 1000 * Math.cos(b))]
  }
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
    } else if (mode === 'flight') { arrive = Math.min(1, arrive + dt / 2.6); const [p, a] = flight(dt); cam.position.copy(p); ctl.target.copy(a); cam.lookAt(a) }
    else if (ctl.enabled) { ctl.update(); cam.position.y = Math.max(cam.position.y, ground2(cam.position.x, cam.position.z) + 14, 8) }
    gl.render(scene, cam); paint()
  }
  size(); new ResizeObserver(size).observe(canvas); ctl.target.set(0, 150, 60)
  return {
    setSun, go, look, project, offset, sunAt, size,
    onpaint: f => { paint = f },
    explore(on) { ctl.enabled = on; if (on) mode = 'explore'; else { arrive = 1; now = null; const [p, a] = flight(0); aimAt(p, a, 2.2); mode = 'flight' } },
    pause(off) { if (off) run = false; else if (!run) { run = true; last = 0; requestAnimationFrame(frame) } },
    hand(x, y) { hand.tx = x; hand.ty = y },
    begin() { requestAnimationFrame(frame) },
    draw(time = 20) { u.uTime.value = time; if (mode === 'flight') { fly = null; arrive = 1; clock = 0; const [p, a] = flight(0); cam.position.copy(p); ctl.target.copy(a); cam.lookAt(a) } gl.shadowMap.needsUpdate = true; gl.render(scene, cam) }
  }
}
