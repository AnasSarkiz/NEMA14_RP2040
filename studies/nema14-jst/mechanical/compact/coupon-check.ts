import { Circuit } from "tscircuit"
import { plugin } from "bun"
import { readFileSync,writeFileSync } from "node:fs"
plugin({name:"coupon-models",setup(build){build.onLoad({filter:/\.(obj|step)$/i},asset=>({contents:"export default "+JSON.stringify(asset.path),loader:"js"}))}})
const motor = true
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
 return j.filter(e=>["pcb_smtpad","pcb_plated_hole","pcb_hole"].includes(e.type) && (motor ? parts.get(e.pcb_component_id)==="J_MOTOR" || (e.type==="pcb_hole" && !e.pcb_component_id) : ["J_PD","J_DATA"].includes(parts.get(e.pcb_component_id) as string)))
 .map(e=>JSON.stringify([parts.get(e.pcb_component_id),e.type,e.shape??e.hole_shape,e.x===undefined?null:round(e.x),e.y===undefined?null:round(e.y),e.width,e.height,e.hole_width,e.hole_height,e.outer_width,e.outer_height,e.hole_diameter,e.ccw_rotation,e.points?.map((p:any)=>[round(p.x),round(p.y)])])).sort()
}
const actual=footprint(records), expected=footprint(board)
if(!actual.length || JSON.stringify(actual)!==JSON.stringify(expected))throw Error("Coupon pads or drills differ")
if(motor && actual.length!==8)throw Error("Expected six JST copper pads and two mount holes")
writeFileSync(motor ? "mechanical/compact/motor-coupon.circuit.json" : "coupon.circuit.json",JSON.stringify(records,null,2))
writeFileSync(motor ? "mechanical/compact/coupon-check.json" : "coupon-check.json",JSON.stringify(motor ? {matching_jst_pads:6,matching_mount_holes:2,outline:records.find(e=>e.type==="pcb_board")?.outline} : {matching_usb_pads_stakes_and_peg_drills:actual.length,board_strip_y_mm:[7.5,15.7],intent:"Unpowered fit coupon, mounted only for bench fit screening"},null,2))
console.log(actual.length,"matching coupon features")
