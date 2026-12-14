import * as C from "@tscircuit/checks"
import fs from "fs"
const cj=JSON.parse(fs.readFileSync(process.argv[2],"utf8"))
const fns=["checkEachPcbTraceNonOverlapping","checkPadPadClearance","checkPadTraceClearance","checkViaPadClearance","checkViaTraceClearance","checkDifferentNetViaSpacing","checkSameNetViaSpacing","checkHoleTraceClearance","checkViasInPads","checkViasOffBoard","checkPcbTracesOutOfBoard","checkCopperToBoardEdgeClearance","checkPcbComponentOverlap","checkPcbComponentsOutOfBoard","checkPcbCopperOverKeepout","checkPcbCourtyardOverKeepout","checkTracesAreContiguous","checkEachPcbPortConnectedToPcbTraces","checkSameNameNetsAreConnected","checkPcbTraceSelfShorts","checkDanglingTraces"]
const out={}
for(const f of fns){try{let r=C[f](cj);if(r&&r.then)r=await r;r=r||[];out[f]=r.map(e=>e.message||e.type)}catch(e){out[f]=["CHECK_FAILED: "+e.message]}}
fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1))
for(const [k,v] of Object.entries(out)) console.log(String(v.length).padStart(4),k)
