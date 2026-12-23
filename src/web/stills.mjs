// Renders the still pictures of the relief. Run through the picture tool: look <bake-folder> <out> --widths 1440 --script stills.mjs
import fs from 'node:fs'
const W = { home: ['6,17.75', null], 'home-dawn': ['6,5', null], 'home-noon': ['6,12', null], 'home-dusk': ['6,19', null], 'home-blue': ['6,19.6', null], west: ['6,17.25', "c.go([at('west-wall'),at('crystal'),at('face44')],{side:-190,far:470,up:70,sec:0})"], naka: ['6,17', "c.go([at('tobira'),at('oku-risu')],{side:-170,far:380,up:70,sec:0})"],
  koganto: ['6,16.5', "c.go([at('neko'),at('east-chimney')],{side:-260,far:420,up:60,sec:0})"], bigwall: ['6,17.5', "c.go([at('east-chimney')],{side:-60,far:560,up:-20,sec:0})"], ridges: ['6,17.75', "c.go([at('table')],{side:-190,far:400,up:60,sec:0})"], towers: ['6,18', "c.look([-1450,260,-900],[-840,110,-60],0)"] }
export default async (page, shot) => {
  await page.waitForFunction('window.ready', { timeout: 40000 }); const out = {}
  for (const [tag, w, h] of [['', 1920, 1080], ['-tall', 900, 1400], ['share', 1200, 630]]) {
    await page.setViewportSize({ width: w, height: h }); await page.waitForTimeout(250)
    for (const [n, [sun, go]] of Object.entries(W)) {
      if (tag === 'share' && n !== 'home') continue
      const name = tag === 'share' ? 'share' : n + tag
      out[name] = await page.evaluate(`c.size();c.setSun(${sun});c.explore(false);c.offset(0,${n.startsWith('home') && tag === '-tall' ? -.13 : 0});${go || ''};c.draw();c.draw();({w:innerWidth,h:innerHeight,pins:pins()})`)
      await shot(name, { type: 'png', quality: undefined })
    }
  }
  fs.writeFileSync('otaru-bake/stills.json', JSON.stringify(out))
}
