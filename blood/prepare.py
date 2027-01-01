"""Overlay the frozen ThreeBlood coast on the complete 82dcabc guide."""
import base64,hashlib,json,shutil,sys
from pathlib import Path
root=Path(__file__).resolve().parent
runtime,wasm,site=map(Path,sys.argv[1:])
assert not site.exists()
shutil.copytree(root.parent/'docs',site)
(site/'coast.js').unlink()
(site/'app.js').rename(site/'guide-app.js')
for item in (root/'runtime.sha256').read_text().splitlines():
    sha,name=item.split('  ')
    src=runtime/name
    if hashlib.sha256(src.read_bytes()).hexdigest()!=sha: raise ValueError(name)
    (site/name).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,site/name)
for name in ['home.js','main.js','coast.mjs','source.mjs']:
    shutil.copyfile(root/name,site/name)
for p in site.glob('*.html'):
    s=p.read_text().replace('src="app.js"', 'src="guide-app.js"')
    if p.name=='index.html':
        s=s.replace('</head>','<style>.coast canvas{width:100%!important;height:100%!important}</style></head>')
    p.write_text(s)
code=base64.b64encode(wasm.read_bytes()).decode()
(site/'guide.mjs').write_text('export default new WebAssembly.Instance(new WebAssembly.Module(Uint8Array.from(atob("'+code+'"),c=>c.charCodeAt(0)))).exports')
files=sorted(str(p.relative_to(site)) for p in site.rglob('*') if p.is_file() and 'img/full' not in str(p) and p.name not in ('sw.js','.packed','.nojekyll'))
digest=hashlib.sha256()
for f in files:
    digest.update(f.encode()+b'\0'+hashlib.sha256((site/f).read_bytes()).digest())
sw=site/'sw.js'
sw.write_text("const VERSION = 'akaiwa-blood-"+digest.hexdigest()[:20]+"';\nconst CORE = "+json.dumps(files)+";\n"+sw.read_text().split('];',1)[1])
