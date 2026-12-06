import { strict as assert } from "node:assert"
import { readFileSync } from "node:fs"
import type { AnyCircuitElement } from "circuit-json"
import { addReviewedCopper, type ReviewedCopper } from "./reviewed-copper"

const read = (name: string) => JSON.parse(readFileSync("mechanical/compact/" + name, "utf8"))
const board: AnyCircuitElement[] = read("board.circuit.json")
const base = board.filter(row =>
  !(row.type === "pcb_trace" && row.pcb_trace_id.startsWith("compact_routed_")) &&
  !(row.type === "pcb_via" && row.pcb_via_id.startsWith("compact_routed_")) &&
  !(row.type === "pcb_copper_pour" && row.pcb_copper_pour_id.startsWith("compact_ground_")))
const original: ReviewedCopper = read("reviewed-copper.json")
const path = (c: ReviewedCopper) => c.tracks.filter(t => t.sourceBranch === "POWER_A_DRV")
const emit = (c: ReviewedCopper) => addReviewedCopper([...base], c)
const firstTransition = path(original).findIndex((track, i, group) => i > 0 && track.layer !== group[i - 1].layer)
assert.ok(firstTransition > 0, "Expected the motor power branch to cross layers")
emit(original)
const withoutVia = structuredClone(original)
const joint = path(withoutVia)[firstTransition].points[0]
withoutVia.vias = withoutVia.vias.filter(v => Math.hypot(v.at[0]-joint[0],v.at[1]-joint[1]) > 1e-6)
assert.throws(() => emit(withoutVia), /Disconnected reviewed route segments/)
const moved = structuredClone(original)
path(moved)[firstTransition].points[0][0] += .1
assert.throws(() => emit(moved), /Disconnected reviewed route segments/)
const wrongPin = structuredClone(original)
path(wrongPin)[path(wrongPin).length - 1].end = path(wrongPin)[0].start
assert.throws(() => emit(wrongPin), /endpoints differ/)
console.log("Named motor branch passed. Missing via, moved joint and wrong shunt terminal were all rejected.")

