import fs from 'node:fs'
import {build} from 'esbuild'
import {TB,WORDS} from './tb.mjs'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const orbit=fs.readFileSync(require.resolve('three/addons/controls/OrbitControls.js'),'utf8').replaceAll("from 'three'","from 'three/src/Three.Core.js'")
fs.writeFileSync('orbit.js',orbit)
const src=fs.readFileSync('../source.js','utf8')
 .replace("from 'three/examples/jsm/controls/OrbitControls.js'","from './orbit.js'\nimport {studioDevice} from './kit/pixi3/device.js'\nimport math from './guide-math.js'")
 .replace('const gl = new WebGLRenderer({ canvas,', "const gpu = await studioDevice({theme:'page'}); if(!gpu) throw Error('WebGPU unavailable'); const gl = await WebGLRenderer.open({ canvas, studio:{gpu},")
 .replace('fly.t < .5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2','math.ease(fly.t)')
 .replace('gl.render(scene, cam); paint()', "gl.render(scene, cam); if(self.__studioGPU?.state==='webgpu' && !self.__studioGPU.missing)canvas.closest('.coast').classList.add('live'); paint()")
fs.writeFileSync('coast.js',src)
const math='export default new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob("'+fs.readFileSync('../guide.wasm').toString('base64')+'"),c=>c.charCodeAt(0)))).exports'
fs.writeFileSync('../site/guide.mjs',math)
fs.writeFileSync('guide-math.js',"export {default} from './guide.mjs'")
const core={name:'controls',setup(b){
 b.onResolve({filter:/^three\/src\/Three.Core.js$/},()=>({path:require.resolve('three/src/Three.Core.js')}))
}}
await build({...TB,plugins:[core,...TB.plugins],entryPoints:['coast.js'],bundle:true,format:'esm',minify:true,define:WORDS,external:['./guide.mjs'],outfile:'../site/coast.mjs'})
fs.copyFileSync('../home.js','../site/home.js')
fs.rmSync('../site/coast.js')
fs.cpSync('run','../site/run/threeblood',{recursive:true})
fs.writeFileSync('../site/run/shaders.json','{}')
