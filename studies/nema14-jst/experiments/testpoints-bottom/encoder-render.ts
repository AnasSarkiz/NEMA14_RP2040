import {plugin} from 'bun'
import {Circuit} from '@tscircuit/core'
import {writeFileSync} from 'node:fs'
plugin({name:'local-cad',setup(b){b.onLoad({filter:/\.(obj|step)$/},a=>({contents:'export default '+JSON.stringify(a.path),loader:'js'}))}})
const {default:Encoder}=await import('./encoder-diagnostic');const c=new Circuit({platform:{partsEngineDisabled:true,schematicDisabled:true}});c.pcbRoutingDisabled=true;c.add(Encoder());await c.renderUntilSettled();writeFileSync('artifacts/iteration-19/encoder-diagnostic.circuit.json',JSON.stringify(c.getCircuitJson(),null,2)+'\n')
