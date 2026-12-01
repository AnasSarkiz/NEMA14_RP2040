/** Diagnostic CAM only. Existing routed board remains electrically incomplete. */
import {readFileSync,mkdirSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {convertCircuitJsonToGerberFiles} from 'circuit-json-to-gerber'
const root='artifacts/iteration-20/CAM-DO-NOT-FABRICATE'
for(const [name,input] of [['before',JSON.parse(readFileSync('artifacts/iteration-20/before.circuit.json','utf8'))],['after',JSON.parse(readFileSync('artifacts/iteration-20/candidate.circuit.json','utf8'))]] as const){mkdirSync(root+'/'+name,{recursive:true});writeFileSync(root+'/'+name+'/README-DO-NOT-FABRICATE.md','Digital CAM readback comparison only. 61 open nets, inherited spacing, VREG and process failures. No supplier approval, fabrication or ordering.\n');for(const [file,body] of Object.entries(convertCircuitJsonToGerberFiles(input)))writeFileSync(root+'/'+name+'/'+file,body)}
