import {plugin} from 'bun'
import {Circuit} from '@tscircuit/core'
import * as checks from '@tscircuit/checks'
import {writeFileSync} from 'node:fs'
plugin({name:'local-cad',setup(b){b.onLoad({filter:/\.(obj|step)$/},a=>({contents:'export default '+JSON.stringify(a.path),loader:'js'}))}})
const {default:Coupon}=await import('./vreg-coupon');const modes=process.argv[2]?[process.argv[2]]:['existing','shortest','wide-diagnostic','GND3-diagnostic','GND18-diagnostic'];for(const mode of modes){const c=new Circuit({platform:{partsEngineDisabled:true,schematicDisabled:true}});c.pcbRoutingDisabled=true;c.add(Coupon({mode}));await c.renderUntilSettled();const j=c.getCircuitJson();writeFileSync('artifacts/iteration-18/vreg-'+mode+'.circuit.json',JSON.stringify(j,null,2)+'\n');const errors=await checks.runAllRoutingChecks(j);writeFileSync('artifacts/iteration-18/vreg-'+mode+'-native.json',JSON.stringify({placement:await checks.runAllPlacementChecks(j),routing:errors},null,2)+'\n');console.log(mode,j.filter((e:any)=>e.type==='pcb_trace').map((e:any)=>({id:e.pcb_trace_id,length:e.trace_length})),errors.filter((e:any)=>e.type==='pcb_trace_too_long_error').length)}
