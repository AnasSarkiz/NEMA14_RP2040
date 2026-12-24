#!/bin/bash
# builds both circuits of publish/ into publish/dist. usage: enclosure/viewer/build.sh <folder with node_modules/@tscircuit/cli> [bun preload for offline models]
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); W=$(mktemp -d); tar -C "$R/publish" --exclude=dist -cf - . | tar xf - -C $W; ln -s "$1/node_modules" $W/node_modules
CL="bun ${2:+--preload $2} node_modules/@tscircuit/cli/dist/cli/main.js"; cd $W; $CL build enclosure.circuit.tsx 2>&1 | grep -iE "error|passed|failed"
python3 "$R/enclosure/viewer/sheets.py" dist/enclosure/circuit.json "$R/enclosure/viewer/board.circuit.json" index.circuit.json; cp dist/enclosure/circuit.json enc.json
$CL build index.circuit.json 2>&1 | grep -iE "error|passed|failed"
cat index.circuit.json > "$R/publish/index.circuit.json"; cat dist/index/circuit.json > "$R/publish/dist/index/circuit.json"; cat enc.json > "$R/publish/dist/enclosure/circuit.json"; ls -la "$R"/publish/dist/*/
