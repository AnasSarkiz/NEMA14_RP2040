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
const emit = (copper: ReviewedCopper) => addReviewedCopper([...base], copper)
emit(original)

for (const branch of ["POWER_A_DRV", "POWER_B_DRV", "KELVIN_B_POS", "KELVIN_B_NEG", "ROUTE_B_ADC", "ROUTE_QSPI_SD3", "ROUTE_QSPI_SCLK"]) {
  const path = (copper: ReviewedCopper) => copper.tracks.filter(track => track.sourceBranch === branch)
  const segments = path(original)
  const transitions = segments.flatMap((track, i) =>
    i > 0 && track.layer !== segments[i - 1].layer ? [i] : [])
  assert.ok(transitions.length > 0, "Expected layer transitions on " + branch)

  for (const i of transitions) {
    const joint = segments[i].points[0]
    const withoutVia = structuredClone(original)
    withoutVia.vias = withoutVia.vias.filter(via =>
      via.net !== segments[i].net || Math.hypot(via.at[0] - joint[0], via.at[1] - joint[1]) > 1e-6)
    assert.throws(() => emit(withoutVia), /Disconnected reviewed route segments/)
  }

  const moved = structuredClone(original)
  path(moved)[transitions[0]].points[0][0] += 0.1
  assert.throws(() => emit(moved), /Disconnected reviewed route segments/)

  const wrongPin = structuredClone(original)
  const changed = path(wrongPin)
  changed[changed.length - 1].end = changed[0].start
  assert.throws(() => emit(wrongPin), /endpoints differ/)
  console.log(branch + " rejects individual missing barrels, a shifted joint and a wrong terminal.")
}
