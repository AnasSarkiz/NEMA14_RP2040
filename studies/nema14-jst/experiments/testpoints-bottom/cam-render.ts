import {plugin} from 'bun'
import {Circuit} from '@tscircuit/core'
import * as checks from '@tscircuit/checks'
import {writeFileSync} from 'node:fs'
plugin({name:'local-cad',setup(b){b.onLoad({filter:/\.(obj|step)$/},a=>({contents:'export default '+JSON.stringify(a.path),loader:'js'}))}})
const {default:Candidate,BeforeProbePasteControl}=await import('./candidate');const {default:old}=await import('../original-process/paths.json');const {default:vreg}=await import('../vreg-star/path.json');const {default:ground}=await import('../loop-check/path.json');const {bindEndpoints}=await import('../original-process/bind-endpoints');
const mode=process.argv[2]||'candidate';if(!['before','candidate'].includes(mode))throw new Error('mode');{const element=mode==='before'?BeforeProbePasteControl():Candidate();const c=new Circuit({platform:{partsEngineDisabled:true,schematicDisabled:true}});c.pcbRoutingDisabled=true;c.add(element);await c.renderUntilSettled();bindEndpoints(c,[...old,vreg,ground]);const j=c.getCircuitJson();writeFileSync('artifacts/iteration-20/'+mode+'.circuit.json',JSON.stringify(j,null,2)+'\n');writeFileSync('artifacts/iteration-20/'+mode+'-native.json',JSON.stringify({placement:await checks.runAllPlacementChecks(j),routing:await checks.runAllRoutingChecks(j)},null,2)+'\n')}
