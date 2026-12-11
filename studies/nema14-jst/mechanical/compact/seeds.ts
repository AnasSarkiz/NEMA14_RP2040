import { checkPadTraceClearance,checkHoleTraceClearance,checkEachPcbTraceNonOverlapping,checkPcbCopperOverKeepout,checkPcbTracesOutOfBoard,checkCopperToBoardEdgeClearance,checkCopperToCutoutClearance,checkPcbTraceSelfShorts } from "@tscircuit/checks"
import type { AnyCircuitElement } from "circuit-json"
import type { ReviewedTrace } from "./reviewed-copper"
import saved from "./seed-geometry.json"

export function addReviewedSeeds(board:AnyCircuitElement[]) {
 const refs=board.filter(e=>e.type==="source_component")
 const pinDefs=board.filter(e=>e.type==="source_port")
 const pads=board.filter(e=>e.type==="pcb_port")
 const traces=board.filter(e=>e.type==="source_trace")
 const net=board.find(e=>e.type==="source_net"&&e.name==="V3V3")
 if(!net || net.type!=="source_net")throw Error("V3V3 missing")
 for(const seed of saved){
  const part=refs.find(e=>e.name===seed.part)
  const ends=seed.pins.map(pin=>{
   const p=pinDefs.find(e=>e.source_component_id===part?.source_component_id && e.pin_number===pin)
   const pad=pads.find(e=>e.source_port_id===p?.source_port_id)
   const trace=traces.find(e=>p && e.connected_source_port_ids?.includes(p.source_port_id)&&e.connected_source_net_ids?.includes(net.source_net_id))
   if(!pad || !trace || !pad.layers.includes(seed.layer as "top"|"bottom"))throw Error("Seed anchor changed")
   return {pad,trace}
  })
  const route=seed.points.map(([x,y])=>({route_type:"wire" as const,layer:seed.layer as "top"|"bottom",x,y,width:seed.width}))
  for(const [i,r]of [route[0],route[route.length-1]].entries()){
   const pad=ends[i].pad
   // The WAGO route terminates inside the physical pad; anchor centre stays fixed.
   if(Math.hypot(pad.x-seed.centers[i][0],pad.y-seed.centers[i][1])>1e-4)throw Error("Seed pad moved")
   Object.assign(r,i===0?{start_pcb_port_id:pad.pcb_port_id}:{end_pcb_port_id:pad.pcb_port_id})
  }
  const seedTrace:ReviewedTrace={type:"pcb_trace",pcb_trace_id:seed.id,source_net_id:net.source_net_id,source_trace_id:ends[0].trace.source_trace_id,
    subcircuit_connectivity_map_key:ends[0].trace.subcircuit_connectivity_map_key,pcb_port_ids:ends.map(e=>e.pad.pcb_port_id),route}
  const combined=[...board,seedTrace]
  const findings=[...checkPadTraceClearance(combined,{minClearance:.15}),...checkHoleTraceClearance(combined,{minClearance:.2}),...checkEachPcbTraceNonOverlapping(combined,{minClearance:.15}),...checkPcbCopperOverKeepout(combined),...checkPcbTracesOutOfBoard(combined),...checkCopperToBoardEdgeClearance(combined),...checkCopperToCutoutClearance(combined),...checkPcbTraceSelfShorts(combined)]
  if(findings.length) throw Error(JSON.stringify(findings))
  board.push(seedTrace)
 }
}
