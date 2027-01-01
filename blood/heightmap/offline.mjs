import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const files=['coast.mjs','guide.mjs','home.js','run/shaders.json',...fs.readdirSync('site/run/threeblood').sort().map(n=>'run/threeblood/'+n)]
const hash=createHash('sha256')
for(const name of files)hash.update(name).update(fs.readFileSync('site/'+name))
const sw=fs.readFileSync('docs/sw.js','utf8')
assert.match(sw,/"coast\.js",/)
assert.match(sw,/const VERSION = 'akaiwa-[^']+';/)
const output=sw.replace('"coast.js",',files.filter(n=>n!=='home.js').map(n=>JSON.stringify(n)+',').join('\n'))
 .replace(/const VERSION = 'akaiwa-[^']+';/,"const VERSION = 'akaiwa-blood-"+hash.update(sw).digest('hex').slice(0,12)+"';")
for(const name of files)assert.ok(output.includes(JSON.stringify(name)),name)
fs.writeFileSync('site/sw.js',output)
