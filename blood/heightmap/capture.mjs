import {launch} from './compare.js'
import fs from 'node:fs'
const browser=await launch(), shaders=new Map()
try{
 for(const width of [390,1440]){
  const page=await browser.newPage({viewport:{width,height:width===390?844:900}})
  const errors=new Set()
  page.on('pageerror',e=>errors.add(e.stack?.slice(0,500)))
  page.on('console',m=>{if(m.type()==='error')errors.add(m.text().slice(0,280))})
  await page.goto('http://127.0.0.1:18768/')
  await page.waitForFunction(()=>window.__studioMissing?.length||(window.__studioGPU?.frames>4&&document.querySelector('.coast.live')),null,{timeout:10000}).catch(()=>{})
  const state=await page.evaluate(()=>({frames:self.__studioGPU?.frames,draws:self.__studioGPU?.draws,missing:self.__studioMissing||[],live:!!document.querySelector('.coast.live')}))
  for(const sh of state.missing)shaders.set(sh.vs+'\0'+sh.fs,sh)
  console.log(width,state.frames,state.draws,state.live,state.missing.length,[...errors].slice(0,4))
  await page.screenshot({path:'result/'+width+'-'+process.argv[2]+'.png'})
  await page.close()
  if(process.argv[2]==='after' && (!state.live || state.missing.length || !state.draws || errors.size))throw Error('Failed terrain presentation '+width)
 }
 fs.writeFileSync('result/otaru.programs',JSON.stringify([...shaders.values()]))
}finally{await browser.close()}
