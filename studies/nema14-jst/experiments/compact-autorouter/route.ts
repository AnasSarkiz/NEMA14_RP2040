import { readFileSync, writeFileSync } from "node:fs"
import { createHash } from "node:crypto"
import { AUTOROUTER_VERSION, AutoroutingPipelineSolver } from "@tscircuit/capacity-autorouter"
const [input, prefix, budget="120", effort="2"] = process.argv.slice(2)
const bytes = readFileSync(input)
const definition = JSON.parse(bytes.toString())
const solver = new AutoroutingPipelineSolver(definition, { effort: Number(effort) })
const start = performance.now()
const phases: any[] = []
let exception: string | undefined
let last = -1000
function checkpoint() {
  const elapsed = performance.now() - start
  const phase = solver.getCurrentPhase?.()
  if (phase !== phases.at(-1)?.phase) phases.push({ phase, elapsed_ms: Math.round(elapsed) })
  const state = { input_sha256: createHash("sha256").update(bytes).digest("hex"), router: AUTOROUTER_VERSION, effort: Number(effort), seconds_budget: Number(budget), elapsed_ms: Math.round(elapsed), solved: solver.solved, failed: solver.failed, error: solver.error, exception, phase, phases }
  writeFileSync(prefix+".status.json",JSON.stringify(state,null,2))
  last = elapsed
}
checkpoint()
try {
  while (!solver.solved && !solver.failed && performance.now()-start < Number(budget)*1000) {
    solver.step()
    if (performance.now()-start-last > 500) checkpoint()
  }
  if (solver.solved) writeFileSync(prefix+".output.srj.json", JSON.stringify(solver.getOutputSimpleRouteJson()))
} catch (e) { exception=String(e) }
checkpoint()
