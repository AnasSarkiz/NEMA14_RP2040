import { Circuit } from "tscircuit"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { writeFileSync } from "node:fs"
import { addReviewedSeeds } from "./seeds"
import { prepareSchematic } from "./prepare-schematic"
import Board from "../../controller"
const circuit = new Circuit({platform:{partsEngineDisabled:true}})
circuit.pcbRoutingDisabled=true
circuit._featureMspSchematicTraceRouting=false
circuit.add(Board({routingDisabled:true}))
await circuit.renderUntilSettled()
const records=prepareSchematic(circuit.getCircuitJson())
addReviewedSeeds(records)
writeFileSync("mechanical/compact/board.circuit.json",JSON.stringify(records))
const findings=await runAllPlacementChecks(records,{consolidateOverlaps:false})
writeFileSync("mechanical/compact/placement.json",JSON.stringify(findings,null,2)+"\n")
console.log(records.length,findings.map(f=>f.message))

const ids = new Set(findings.map(f => f.message.split(" ")[1]))
if (findings.length !== 2 || !ids.has("J_PD") || !ids.has("J_DATA") || findings.some(f => !f.message.includes("outside board boundaries by 0.72mm"))) throw Error("Native placement findings changed; review placement.json")
