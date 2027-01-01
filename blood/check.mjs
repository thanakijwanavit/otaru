import assert from 'node:assert/strict'
import fs from 'node:fs'
const {instance:{exports:w}}=await WebAssembly.instantiate(fs.readFileSync('out/guide.wasm'))
for(let i=0;i<=1440;i++){
 const h=i/60
 assert.equal(w.room(h),[[5,3],[9,7],[17,12],[21.5,18],[24.1,3]].find(([t])=>h<t)[1])
 for(const moves of [4,5,6])assert.equal(w.step(i-200,150,moves),Math.max(0,Math.min(moves,Math.floor((i-200)/150+.5))))
 for(const d of [-63,-62,-61,0,60,62])assert.equal(w.hit(d,i-720),+(Math.hypot(d,i-720)<62))
}
for(let i=0;i<4;i++)assert.equal(w.kit(i&1,i>>1),i&1?2:i>>1?0:1)
console.log('Mitake route, kit, hours and hold bounds passed')
for(let i=0;i<=10000;i++){
 const p=i/10000
 assert.ok(Math.abs(w.ease(p)-(p<.5?4*p*p*p:1-(-2*p+2)**3/2))<1e-14)
 assert.equal(w.bound(i/100,2.2,17.2),Math.min(17.2,Math.max(2.2,i/100)))
 assert.equal(w.overlap(0,0,10,10,p*20,0,40,40),+(p*20<10))
}
console.log('Relief and Akaiwa camera, limits and pin collisions passed')
