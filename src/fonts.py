"""Cut the two typefaces down to the letters this guide uses.  uv run --with fonttools --with brotli python src/fonts.py <node_modules>"""
import glob, subprocess, sys
from pathlib import Path
here = Path(__file__).parent
text = "".join(sorted(set("".join((here / f).read_text() for f in ("data.py", "build.py", "protection.py", "web/app.js", "web/home.js")))))
ja = "".join(c for c in text if ord(c) > 0x2E00)
out = here / "web/fonts"; out.mkdir(exist_ok=True)
nm = Path(sys.argv[1])
def cut(src, dst, unicodes=None, text=None):
    subprocess.run([sys.executable, "-m", "fontTools.subset", str(src), f"--output-file={out / dst}", "--flavor=woff2", "--layout-features=*", f"--unicodes={unicodes}" if unicodes else f"--text={text}"], check=True)
a = nm / "@fontsource-variable/archivo/files"
cut(a / "archivo-latin-standard-normal.woff2", "archivo.woff2", unicodes="20-7E,A0-FF,131,152-153,2013-2014,2018-201A,201C-201E,2022,2026,20AC,2212")
cut(a / "archivo-latin-ext-standard-normal.woff2", "archivo-ext.woff2", unicodes="100-17F,1E00-1EFF")
for w in (500, 700): cut(nm / f"@fontsource/zen-kaku-gothic-new/files/zen-kaku-gothic-new-japanese-{w}-normal.woff2", f"zen-{w}.woff2", text=ja + "★…–")
for p in sorted(out.iterdir()): print(p.name, p.stat().st_size // 1024, "KB")
