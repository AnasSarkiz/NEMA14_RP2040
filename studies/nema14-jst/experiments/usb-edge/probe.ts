import {Circuit} from '@tscircuit/core'
import {writeFileSync} from 'node:fs'
import Fixture from './fixture'
const c=new Circuit({platform:{partsEngineDisabled:true,schematicDisabled:true}});c.pcbRoutingDisabled=true;c.add(Fixture());await c.renderUntilSettled();writeFileSync('artifacts/iteration-15/fixture.circuit.json',JSON.stringify(c.getCircuitJson(),null,2)+'\n')
