// Standalone experimental build. Each invocation gets its own placement object and output directory.
import { createHash } from "node:crypto"
import { execFileSync } from "node:child_process"
import { mkdirSync, readFileSync, writeFileSync } from "node:fs"
import { join, resolve } from "node:path"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { Circuit } from "tscircuit"
import Board from "../../controller"
import { prepareCompactStencil } from "../../mechanical/compact/prepare-stencil"
import { prepareSchematic } from "../../mechanical/compact/prepare-schematic"
import { addReviewedSeeds } from "../../mechanical/compact/seeds"
import { addReviewedCopper, routingInputDigest, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"
import poses from "../../src/compact/supplier-placement.json"
import spec from "./geometry.json"

if (!process.argv[2]) throw Error("Supply a new scratch directory for the trial")
const out = resolve(process.argv[2])
mkdirSync(out)
const read = (f: string) => readFileSync(f)
const hash = (bytes: Buffer) => createHash("sha256").update(bytes).digest("hex")
const baseline = JSON.parse(read("mechanical/compact/board.circuit.json").toString())
// Core computes trace lengths using platform math. Round only those derived lengths.
for (const record of baseline) {
  if (record.type === "pcb_trace" && typeof record.trace_length === "number") {
    record.trace_length = Number(record.trace_length.toFixed(9))
  }
}
if (hash(Buffer.from(JSON.stringify(baseline))) !== spec.normalized_board_sha256) {
  throw Error("Review the candidate against the changed compact board")
}
const copperBytes = read("mechanical/compact/reviewed-copper.json")
if (hash(copperBytes) !== spec.baseline_routes_sha256) throw Error("The saved copper has changed")
Object.assign(poses, spec.placements)
const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
circuit.add(Board({ routingDisabled: true }))
await circuit.renderUntilSettled()
const records = prepareCompactStencil(prepareSchematic(circuit.getCircuitJson()))
addReviewedSeeds(records)
const sourceParts = new Map(records.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
const sourcePins = new Map(records.filter(e => e.type === "source_port").map(e => [e.source_port_id, (e.source_component_id && sourceParts.get(e.source_component_id)) + "." + e.name]))
const terminals = new Map(records.filter(e => e.type === "pcb_port").map(e => [sourcePins.get(e.source_port_id), e.pcb_port_id]))
const saved: ReviewedCopper = JSON.parse(copperBytes.toString())
const displaced = new Set(["USB_DP", "USB_DM", "MCU_DP", "MCU_DM"])
const sleep = saved.tracks[128]
if (sleep.net !== "SLEEP" || sleep.layer !== "top") throw Error("Changed SLEEP branch")
type Vertex = [number, number]
sleep.points.splice(spec.sleep_detour.splice_index, Infinity, ...spec.sleep_detour.points as Vertex[])
saved.tracks = saved.tracks.filter((track, i) =>
  (!displaced.has(track.net) || i === 9 || i === 132) && i !== 194 && i !== 223
)
saved.vias = saved.vias.filter(v => !displaced.has(v.net))
for (const r of spec.usb_routes) {
  const start = terminals.get(r.origin), end = terminals.get(r.destination)
  if (!start || !end) throw Error("Missing USB terminal")
  saved.tracks.push({ net: r.net, layer: "top", width: .16, points: r.top as Vertex[], start })
  saved.tracks.push({ net: r.net, layer: "bottom", width: .16, points: r.bottom as Vertex[], end })
  if (r.inner2.length || r.vias.length !== 1) throw Error("Review multi-via reference geometry")
  saved.vias.push({ net: r.net, at: r.vias[0] as Vertex, outer: .6, hole: .3 })
}
// Cut the two new antipads in the exact existing plane, including its original voids.
const python = process.env.NEMA14_GEOMETRY_PYTHON || "python3"
const clippedPlane = execFileSync(python, ["experiments/compact-usb-escape/plane.py"], {
  input: JSON.stringify({ plane: saved.plane, vias: spec.usb_routes.map(r => r.vias[0]) }),
  encoding: "utf8",
  maxBuffer: 4 * 1024 * 1024,
})
saved.plane = JSON.parse(clippedPlane)
saved.inputDigest = routingInputDigest(records)
addReviewedCopper(records, saved)
writeFileSync(join(out, "board.circuit.json"), JSON.stringify(records))
const findings = await runAllPlacementChecks(records, { consolidateOverlaps: false })
writeFileSync(join(out, "placement.json"), JSON.stringify(findings, null, 2))
console.log("Candidate", hash(read(join(out,"board.circuit.json"))), findings.map(f => f.message))
