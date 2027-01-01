const LAT=43.237,LNG=140.9925
export function sunAt(month, hour) {
  const day = Math.floor((Date.UTC(2026, month - 1, 15) - Date.UTC(2025, 11, 31)) / 864e5), { sin, cos } = Math
  const g = 2 * Math.PI / 365 * (day - 1 + (hour - 12) / 24)
  const eq = 229.18 * (.000075 + .001868 * cos(g) - .032077 * sin(g) - .014615 * cos(2 * g) - .040849 * sin(2 * g))
  const dec = .006918 - .399912 * cos(g) + .070257 * sin(g) - .006758 * cos(2 * g) + .000907 * sin(2 * g) - .002697 * cos(3 * g) + .00148 * sin(3 * g)
  const ha = ((hour * 60 + eq + 4 * LNG - 540) / 4 - 180) * Math.PI / 180, la = LAT * Math.PI / 180
  const alt = Math.asin(sin(la) * sin(dec) + cos(la) * cos(dec) * cos(ha))
  const az = Math.atan2(-sin(ha) * cos(dec), sin(dec) * cos(la) - cos(dec) * cos(ha) * sin(la))
  return { alt, az, dir: Array.of(sin(az) * cos(alt), sin(alt), -cos(az) * cos(alt)) }
}

  const DAWN = [-1250, 105, -500, 92, -2.2], NOON = [-760, 270, -1080, 152, -8], GOLD = [-1270, 235, -790, 131, -4.4], DUSK = [640, 105, -600, 270, -1.2]
  const soft = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }, mix = (a, b, k) => a.map((q, i) => q + (b[i] - q) * k), hold = (x, a, b) => Math.min(b, Math.max(a, x))
  export function poseAt(s, deg, am, view) {
    const az = (s.az * 180 / Math.PI + 360) % 360
    if (am) return mix([...DAWN.slice(0, 3), hold(az + 26, 85, 108), DAWN[4]], NOON, soft(8, 30, deg))
    return mix(mix(GOLD, NOON, soft(26, 44, deg)), [...DUSK.slice(0, 3), view.portrait ? az - 5 : hold(az - 22, 252, 281), DUSK[4]], 1 - soft(1.5, 6, deg))
  }

export const VIEW = { west: [['west-wall', 'crystal', 'face44'], { side: -150, far: 430, up: 70 }], naka: [['tobira', 'oku-risu'], { side: -170, far: 380, up: 70 }], koganto: [['neko', 'east-chimney'], { side: -260, far: 420, up: 60 }], bigwall: [['east-chimney'], { side: 150, far: 420, up: 40 }], ridges: [['table'], { side: -190, far: 400, up: 60 }] }
