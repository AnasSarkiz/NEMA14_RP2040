import { Circuit } from "@tscircuit/core"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { mkdirSync, writeFileSync } from "node:fs"
import { join } from "node:path"
import { convertCircuitJsonToGerberFiles } from "circuit-json-to-gerber"
import Candidate from "./candidate"

const circuit = new Circuit({platform:{partsEngineDisabled:true}})
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
circuit.add(Candidate())
await circuit.renderUntilSettled()
const board = circuit.getCircuitJson()
if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(board))
const plotIndex = process.argv.indexOf("--plot")
if (plotIndex >= 0) {
  const directory = process.argv[plotIndex + 1]
  if (!directory || directory.startsWith("--")) throw Error("--plot needs a new directory")
  mkdirSync(directory)
  const files = convertCircuitJsonToGerberFiles(board, {flip_y_axis:false})
  for (const [name, content] of Object.entries(files)) writeFileSync(join(directory, name), content)
}
const findings = await runAllPlacementChecks(board, {consolidateOverlaps:false})
console.log(JSON.stringify(findings.map(x=>x.message),null,2))
// Diagnostic output is useful on a rejected placement. The qualification mode
// must fail on every finding except the two intentional USB shell overhangs.
if (process.argv.includes("--require-fit")) {
  const unexpected = findings.filter(({message}) => !["J_PD","J_DATA"].some(name =>
    message === "Component "+name+" extends outside board boundaries by 0.72mm. Try moving it 0.72mm down to fit within the board edge."))
  if (unexpected.length) throw Error(unexpected.length+" placement findings block routing")
}
