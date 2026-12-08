import { Circuit } from "tscircuit"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { writeFileSync } from "node:fs"
import { addReviewedCopper } from "./reviewed-copper"
import copper from "./single-sided-routed-copper"
import Board from "../../controller"
import { prepareSchematic } from "./prepare-schematic"
import { singleSidedAssemblyLegend } from "./single-sided-legend"
import { trimUsbFrontSilkscreen } from "./usb-front-silkscreen"
import { singleSidedStencil } from "./single-sided-stencil"

const path = process.argv[2]
if (!path) throw Error("Provide the output Circuit JSON path")
const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
circuit.add(Board())
await circuit.renderUntilSettled()
const board = singleSidedAssemblyLegend(singleSidedStencil(prepareSchematic(circuit.getCircuitJson())))
trimUsbFrontSilkscreen(board)
const findings = await runAllPlacementChecks(board, { consolidateOverlaps: false })
const expected = ["J_DATA", "J_PD"]
const mouths = findings.filter(f =>
  f.type === "pcb_component_outside_board_error" && f.message.includes("outside board boundaries by 0.72mm")
).map(f => f.message.split(" ")[1]).sort()
if (findings.length !== expected.length || String(mouths) !== String(expected))
  throw Error("Review single-sided placement findings: " + JSON.stringify(findings))
addReviewedCopper(board, copper)
writeFileSync(path, JSON.stringify(board))
