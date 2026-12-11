import { placeAssemblyReferenceText } from "./assembly-reference-text"
import { Circuit } from "tscircuit"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { writeFileSync } from "node:fs"
import { addReviewedSeeds } from "./seeds"
import { trimUsbFrontSilkscreen } from "./usb-front-silkscreen"
import { placeCompactReferenceText } from "./reference-text"
import { prepareCompactStencil } from "./prepare-stencil"
import { prepareSchematic } from "./prepare-schematic"
import { addReviewedCopper, type ReviewedCopper } from "./reviewed-copper"
import routedCopper from "./reviewed-copper.json"
import Board from "../../controller"
const circuit = new Circuit({platform:{partsEngineDisabled:true}})
circuit.pcbRoutingDisabled=true
circuit._featureMspSchematicTraceRouting=false
circuit.add(Board({routingDisabled:true, routedCheckpoint:true}))
await circuit.renderUntilSettled()
const layout=prepareCompactStencil(prepareSchematic(circuit.getCircuitJson()))
placeCompactReferenceText(layout)
const records=placeAssemblyReferenceText(layout)
trimUsbFrontSilkscreen(records)
addReviewedSeeds(records)
addReviewedCopper(records, routedCopper as ReviewedCopper)
writeFileSync("mechanical/compact/board.circuit.json",JSON.stringify(records))
const findings=await runAllPlacementChecks(records,{consolidateOverlaps:false})
writeFileSync("mechanical/compact/placement.json",JSON.stringify(findings,null,2)+"\n")
console.log(records.length,findings.map(f=>f.message))

const ids = new Set(findings.map(f => f.message.split(" ")[1]))
if (findings.length !== 2 || !ids.has("J_PD") || !ids.has("J_DATA") || findings.some(f => !f.message.includes("outside board boundaries by 0.72mm"))) throw Error("Native placement findings changed; review placement.json")
