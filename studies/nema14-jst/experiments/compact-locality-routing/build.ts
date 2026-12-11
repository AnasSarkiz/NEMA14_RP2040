import { Circuit } from "tscircuit"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { readFileSync, writeFileSync } from "node:fs"
import Board from "../../controller"
import placement from "../../src/compact/single-sided-placement.json"
import positions from "./positions.json"
import { addReviewedCopper, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"
import { singleSidedStencil } from "../../mechanical/compact/single-sided-stencil"
import { singleSidedAssemblyLegend } from "../../mechanical/compact/single-sided-legend"
import { prepareSchematic } from "../../mechanical/compact/prepare-schematic"
import { trimUsbFrontSilkscreen } from "../../mechanical/compact/usb-front-silkscreen"

const output = process.argv[2]
if (!output || process.argv.length !== 3) throw Error("Provide an output Circuit JSON filename")
const locations = { ...placement, ...Object.fromEntries(Object.entries(positions).map(([name, pose]) => {
  const original = placement[name as keyof typeof placement]
  if (!original) throw Error("Unknown placement reference " + name)
  return [name, { ...original, ...pose }]
})) }
const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
circuit.add(Board({ singleSidedPlacement: locations }))
await circuit.renderUntilSettled()
// Keep these nine overlapping supplier outlines on the assembly drawing.
const outlines = new Set(["C_VREG", "L_BUCK", "R_BOOT", "R_DM", "R_IA", "R_REF_L", "R_SA", "R_SHUNT_B", "R_TEMP_SCL"])
const board = singleSidedAssemblyLegend(singleSidedStencil(prepareSchematic(circuit.getCircuitJson())), outlines)
trimUsbFrontSilkscreen(board)
const findings = await runAllPlacementChecks(board, { consolidateOverlaps: false })
const expected = ["J_DATA", "J_PD"].map(name =>
  "Component " + name + " extends outside board boundaries by 0.72mm. Try moving it 0.72mm down to fit within the board edge.")
if (JSON.stringify(findings.map(f => f.message).sort()) !== JSON.stringify(expected))
  throw Error("Unexpected placement findings: " + findings.map(f => f.message).join(", "))
const copper: ReviewedCopper = JSON.parse(readFileSync(new URL("./copper.json", import.meta.url), "utf8"))
addReviewedCopper(board, copper)
writeFileSync(output, JSON.stringify(board))
