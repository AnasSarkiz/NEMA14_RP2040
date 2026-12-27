#!/bin/bash
# builds both circuits of publish/ into publish/dist. usage: enclosure/viewer/build.sh <folder with node_modules/@tscircuit/cli> [bun preload for offline models]
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); W=$(mktemp -d); tar -C "$R/publish" --exclude=dist -cf - . | tar xf - -C $W; ln -s "$1/node_modules" $W/node_modules
CL="bun ${2:+--preload $2} node_modules/@tscircuit/cli/dist/cli/main.js"; cd $W; $CL build enclosure.circuit.tsx 2>&1 | grep -iE "error|passed|failed"
python3 "$R/enclosure/viewer/sheets.py" dist/enclosure/circuit.json "$R/enclosure/viewer/board.circuit.json" index.circuit.json; cp dist/enclosure/circuit.json enc.json
$CL build index.circuit.json 2>&1 | grep -iE "error|passed|failed"
mini(){ python3 -c "import json,sys; json.dump(json.load(open(sys.argv[1])), open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)" "$1" "$2"; }
mini index.circuit.json "$R/publish/index.circuit.json"; mini dist/index/circuit.json "$R/publish/dist/index/circuit.json"; mini enc.json "$R/publish/dist/enclosure/circuit.json"
# the registry answers 413 above about 4.5 MB per request, and tsci sends the text files as escaped JSON and the others as base64
python3 - "$R/publish" <<'P'
import base64, gzip, json, os, sys
worst = []
for d, _, fs in os.walk(sys.argv[1]):
    for f in fs:
        b = open(os.path.join(d, f), 'rb').read(); n = len(b) * 4 / 3 if f.endswith('.glb') else len(json.dumps(b.decode(), ensure_ascii=False).encode()); worst.append((n / 1e6, f))
J = json.dumps([[f, base64.b64encode(open(os.path.join(d, f), 'rb').read()).decode() if f.endswith('.glb') else open(os.path.join(d, f)).read()] for d, _, fs in os.walk(sys.argv[1]) for f in fs]); a = len(gzip.compress(J.encode(), 9)) * 4 / 3e6; worst.sort(reverse=True)
print('upload sizes, MB: archive about %.2f, largest file' % a, ['%.2f %s' % w for w in worst[:3]]); assert worst[0][0] < 4.2 and a < 4.2, 'too big for the registry'
P
