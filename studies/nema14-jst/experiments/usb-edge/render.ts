import {plugin} from 'bun'
import {Circuit} from '@tscircuit/core'
import * as checks from '@tscircuit/checks'
import {writeFileSync,mkdirSync} from 'node:fs'
const out=process.env.NEMA14_USB_ARTIFACTS||'artifacts/iteration-15';mkdirSync(out,{recursive:true})
plugin({name:'local-cad',setup(b){b.onLoad({filter:/\.(obj|step)$/},a=>({contents:'export default '+JSON.stringify(a.path),loader:'js'}))}})
const {default:Candidate}=await import('./candidate')
const modes=process.argv[2]?[process.argv[2]]:['baseline','flush','outward049','datum'];for(const mode of modes){const c=new Circuit({platform:{partsEngineDisabled:true,schematicDisabled:true}});c.pcbRoutingDisabled=true;c.add(Candidate({mode:mode as any}));await c.renderUntilSettled();const j=c.getCircuitJson();writeFileSync(out+'/'+mode+'.circuit.json',JSON.stringify(j,null,2)+'\n');const placement=await checks.runAllPlacementChecks(j,{consolidateOverlaps:false});const names=['checkPadPadClearance','checkPadTraceClearance','checkCopperToBoardEdgeClearance','checkDifferentNetViaSpacing','checkPcbCopperOverKeepout'];const result:any={source_errors:j.filter((e:any)=>e.type.includes('error')),placement,selected:{}};for(const n of names)result.selected[n]=await (checks as any)[n](j);writeFileSync(out+'/'+mode+'-native.json',JSON.stringify(result,null,2)+'\n');console.log(mode,{errors:result.source_errors.length,placement:placement.length,selected:Object.fromEntries(Object.entries(result.selected).map(([n,a]:any)=>[n,a.length]))})}
