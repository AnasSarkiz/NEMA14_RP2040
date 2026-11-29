import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {convertCircuitJsonToPcbSvg} from 'circuit-to-svg'
let data:Buffer;try{data=readFileSync('artifacts/iteration-15/datum.circuit.json')}catch{data=gunzipSync(readFileSync('artifacts/iteration-15/datum.circuit.json.gz'))}
const j=JSON.parse(data.toString())
for(const layer of ['top','bottom'] as const)writeFileSync(`artifacts/iteration-15/${layer}.svg`,convertCircuitJsonToPcbSvg(j,{layer,width:1200,height:1200}))
