Build in a private copy with Blood 0.0.23, WASI SDK 35 and blood-port 79969f0 on PATH. Use the frozen Otaru ThreeBlood runtime from the first build. Its compressed meshes and height field must match runtime.sha256. The output must be a new folder.

```sh
cd blood
bloodport wasm src guide.main out/guide.wasm
node check.mjs
python3 prepare.py /path/to/otaru-climbing-threeblood out/guide.wasm out/site
```

The overlay preserves the guide pages at 82dcabc. Serve the paths in .packed with Content-Encoding br. For the browser check put this folder beneath blood-port on the test host and serve the output at 127.0.0.1 port 18762. Run node blood/check.mjs there. The opening flight begins after the terrain draws. Check wall selection, pin motion, sun, search, route pages and offline reload.
