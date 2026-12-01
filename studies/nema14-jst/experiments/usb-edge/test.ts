/** Protect physical USB pin mapping, real pad/drill edge clearance and rejection evidence. */
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import * as checks from '@tscircuit/checks'
const load=(p:string)=>{try{return JSON.parse(readFileSync(p,'utf8'))}catch{return JSON.parse(gunzipSync(readFileSync(p+'.gz')).toString())}}
const root=(process.env.NEMA14_USB_ARTIFACTS||'artifacts/iteration-15')+'/',j:any[]=load(root+'datum.circuit.json'),base:any[]=load(root+'baseline.circuit.json'),audit=load(root+'audit.json')
const nets=new Map(j.filter(e=>e.type==='source_net').map(e=>[e.subcircuit_connectivity_map_key,e.name]))
for(const n of ['J_PD','J_DATA']){
 const s=j.find(e=>e.type==='source_component'&&e.name===n),ports=j.filter(e=>e.type==='source_port'&&e.source_component_id===s.source_component_id),pc=j.find(e=>e.type==='pcb_component'&&e.source_component_id===s.source_component_id)
 assert.equal(s.manufacturer_part_number,'TYPE-C-31-M-12');assert.equal(ports.length,16);assert.equal(pc.is_allowed_to_be_off_board,false)
 const expectations:Record<number,string|undefined>={1:'GND',2:'GND',3:'GND',4:'GND',5:undefined,6:n==='J_PD'?'PD_CC1':'DATA_CC1',7:n==='J_PD'?undefined:'USB_DM',8:n==='J_PD'?undefined:'USB_DP',9:n==='J_PD'?undefined:'USB_DM',10:n==='J_PD'?undefined:'USB_DP',11:undefined,12:n==='J_PD'?'PD_CC2':'DATA_CC2',13:'GND',14:'GND',15:n==='J_PD'?'PD_VBUS':'DATA_VBUS',16:n==='J_PD'?'PD_VBUS':'DATA_VBUS'}
 for(const p of ports)assert.equal(nets.get(p.subcircuit_connectivity_map_key),expectations[p.pin_number],n+'.'+p.name)
 const old=base.find(e=>e.type==='source_component'&&e.name===n),np=base.filter(e=>e.type==='source_port'&&e.source_component_id===old.source_component_id)
 for(const p of ports){const op=np.find(e=>e.name===p.name);assert(op,n+'.'+p.name);assert.equal(p.subcircuit_connectivity_map_key,op.subcircuit_connectivity_map_key)}
 const u=audit.cases.datum.USB[n];assert(Math.abs(u.peg_to_edge_mm-5.79)<1e-8);assert(Math.abs(u.CAD_face_overhang_mm-.4655961)<1e-8);assert(u.all_copper_min_edge_mm>.25);assert(u.all_drill_min_edge_mm>.25);assert(Math.abs(u.physical_peg_vs_PCB_hole_y_error_mm)<.01)
}
assert.equal((await checks.checkCopperToBoardEdgeClearance(j)).length,0)
const bad=structuredClone(j),usb=bad.find(e=>e.type==='source_component'&&e.name==='J_PD'),pc=bad.find(e=>e.type==='pcb_component'&&e.source_component_id===usb.source_component_id)
// A too-large outward move must still produce copper-edge DRC; never enable allowOffBoard.
for(const e of bad){if(e.pcb_component_id!==pc.pcb_component_id||!['pcb_smtpad','pcb_plated_hole','pcb_hole'].includes(e.type))continue;if(e.y!==undefined)e.y+=2;if(e.points)for(const p of e.points)p.y+=2}
assert((await checks.checkCopperToBoardEdgeClearance(bad)).length>0)
for(const mode of ['flush','outward049','datum']){const a=audit.cases[mode];assert.equal(a.independent.clearance_violations,37);assert.equal(a.independent.board_edge_violations,0);assert.equal(a.independent.screw_keepout_violations,0);assert.equal(a.traces,0);assert.equal(a.vias,0);assert.equal(a.native_placement.pcb_component_outside_board_error,2);assert.equal(a.independent.disconnected_nets,70)}
assert.equal(audit.cases.baseline.independent.clearance_violations,0)
console.log('PASS: HRO physical port/net contract; manufacturer datum and CAD peg alignment; all lands/4 slots/2 pegs per USB on board; off-board copper negative control rejected. Candidate remains placement-rejected with37 spacing conflicts; no routed or fit claim.')
