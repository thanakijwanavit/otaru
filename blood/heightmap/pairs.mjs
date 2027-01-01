import fs from 'node:fs'
import {launch,capture} from './compare.js'
import assert from 'node:assert/strict'
const results=[]
const median=a=>a.toSorted((x,y)=>x-y)[2]
for(const width of [390,1440]){
 const rows=[]
 for(let i=0;i<5;i++){
  const row=[]
  for(const reference of [true,false]){
   const browser=await launch(reference)
   try{
    const {info:s}=await capture(browser,'http://127.0.0.1:'+(reference?18771:18768)+'/',width,8,reference)
    assert.ok(s.zeroInputStart&&s.backend&&s.moving!=null&&!s.black)
    row.push({first:s.first,moving:s.moving,MB:s.MB,fps:s.frames/s.seconds})
   }finally{await browser.close()}
  }
  rows.push(row)
  fs.writeFileSync('result/pairs-'+width+'.json',JSON.stringify(rows))
 }
 for(const metric of ['first','moving','MB','fps']){
  const a=rows.map(r=>r[0][metric]),b=rows.map(r=>r[1][metric])
  const ok=['first','moving'].includes(metric)?median(b)<=median(a)+.050:
   metric==='MB'?median(b)<=Math.max(...a):median(b)>=Math.min(...a)
  results.push({width,metric,original:median(a),blood:median(b),low:Math.min(...a),high:Math.max(...a),ok})
 }
}
console.table(results)
fs.writeFileSync('result/medians.json',JSON.stringify(results))
assert.ok(results.every(r=>r.ok),'Performance regression')
