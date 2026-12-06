import { Circuit } from "tscircuit"
import { plugin } from "bun"
import { readFileSync,writeFileSync } from "node:fs"
plugin({name:"coupon-models",setup(build){build.onLoad({filter:/\.(obj|step)$/i},asset=>({contents:"export default "+JSON.stringify(asset.path),loader:"js"}))}})
const coupon = await import("./coupon")
const circuit = new Circuit({platform:{partsEngineDisabled:true,schematicDisabled:true}})
circuit.pcbRoutingDisabled=true
circuit.add(coupon.default())
await circuit.renderUntilSettled()
const records = circuit.getCircuitJson()
const board = JSON.parse(readFileSync("mechanical/compact/board.circuit.json","utf8"))
function footprint(j:any[]){
 const sources=new Map(j.filter(e=>e.type==="source_component").map(e=>[e.source_component_id,e.name]))
 const parts=new Map(j.filter(e=>e.type==="pcb_component").map(e=>[e.pcb_component_id,sources.get(e.source_component_id)]))
 const round=(v:number)=>Math.round(v*1e5)/1e5
 return j.filter(e=>["pcb_smtpad","pcb_plated_hole","pcb_hole"].includes(e.type) && (["J_MOTOR","J_PD","J_DATA"].includes(parts.get(e.pcb_component_id) as string) || (e.type==="pcb_hole" && !e.pcb_component_id)))
 .map(e=>JSON.stringify([parts.get(e.pcb_component_id),e.type,e.shape??e.hole_shape,e.x===undefined?null:round(e.x),e.y===undefined?null:round(e.y),e.width,e.height,e.hole_width,e.hole_height,e.outer_width,e.outer_height,e.hole_diameter,e.ccw_rotation,e.points?.map((p:any)=>[round(p.x),round(p.y)])])).sort()
}
const actual=footprint(records), expected=footprint(board)
if(!actual.length || JSON.stringify(actual)!==JSON.stringify(expected))throw Error("Coupon pads or drills differ")
const counts=Object.fromEntries(["J_PD","J_DATA","J_MOTOR"].map(name=>[name,actual.filter(row=>JSON.parse(row)[0]===name).length]))
if(counts.J_MOTOR!==6 || counts.J_PD!==counts.J_DATA || counts.J_PD<18 || actual.length!==2+6+2*counts.J_PD)throw Error("Coupon features incomplete")
writeFileSync("mechanical/compact/motor-coupon.circuit.json",JSON.stringify(records,null,2))
writeFileSync("mechanical/compact/coupon-check.json",JSON.stringify({matching_connector_features:counts,matching_mount_holes:2,total:actual.length},null,2))
console.log(actual.length,"matching coupon features")
