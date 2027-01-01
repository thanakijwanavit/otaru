set -eu
mkdir -p result convert/bake/inputs
npm ci --no-fund --no-audit
mkdir -p site; cp -R docs/. site/
(cd convert; npm ci --no-fund --no-audit; npm install --no-save --no-fund --no-audit three@0.188.0; node guide.mjs)
python3 -m http.server 18768 --bind 127.0.0.1 -d site >result/http.log 2>&1 &
server=$!
trap 'kill "$server"' EXIT
node capture.mjs before
bash convert/bake/bake.sh "$PWD/result"
cp convert/bake/tables/otaru.json result/shaders.json
cp site/coast.mjs result/
mv result/otaru.programs result/first.programs
node offline.mjs
mkdir -p result/release; cp -R site/run site/{coast.mjs,guide.mjs,home.js,sw.js} result/release/
node capture.mjs after
python3 -m http.server 18771 --bind 127.0.0.1 -d docs >result/source.log 2>&1 &
reference=$!
trap 'kill "$server" "$reference"' EXIT
perf=0; node pairs.mjs >result/medians.log 2>&1 || { cat result/medians.log; echo "Hold performance"; perf=1; }
cd result
mkdir -p matched
(cd matched; ../../bloodport compare http://127.0.0.1:18771/ http://127.0.0.1:18768/) || { echo 'Hold: matched-host comparison failed'; perf=1; }
../bloodport compare https://otaru-climbing.tenxor.sh/ http://127.0.0.1:18768/
exit "$perf"
