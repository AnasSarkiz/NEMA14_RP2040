import { createHash } from "node:crypto"
import { readFileSync, writeFileSync } from "node:fs"
import type { AnyCircuitElement } from "circuit-json"
import { addReviewedCopper, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"

const destination = process.argv[2]
if (!destination) throw Error("Supply an unused output file for the conditional trial")
const compact = new URL("../../mechanical/compact/", import.meta.url)
const baseline = readFileSync(new URL("board.circuit.json", compact), "utf8")
const digest = (data: string) => createHash("sha256").update(data).digest("hex")
if (digest(baseline) !== "673ded60e2a378f013c9d0f914e38937ee503583eda934a0bb626fb9aa736368") {
  throw Error("Reassess this trial against the changed board")
}
const board: AnyCircuitElement[] = JSON.parse(baseline)
const source = board.filter(record => {
  if (record.type === "pcb_trace") return !record.pcb_trace_id.startsWith("compact_routed_trace_")
  if (record.type === "pcb_via") return !record.pcb_via_id.startsWith("compact_routed_via_")
  if (record.type === "pcb_copper_pour") return !record.pcb_copper_pour_id.startsWith("compact_ground_")
  return true
})
const copper: ReviewedCopper = JSON.parse(readFileSync(new URL("reviewed-copper.json", compact), "utf8"))
const replay = [...source]
addReviewedCopper(replay, copper)
if (JSON.stringify(replay) !== baseline) throw Error("Baseline copper replay differs")

const sourceBarrel: [number, number] = [1.2473905609788354, -12.992515783469129]
const exposedPadBarrel: [number, number] = [5.2133822, -11.7119968]
copper.vias[130] = { ...copper.vias[130], at: sourceBarrel, outer: 0.45 }
copper.tracks[475].points = [[1.046636, -12.3], sourceBarrel]
copper.vias.push({ net: "GND", at: exposedPadBarrel, outer: 0.45, hole: 0.30 })
copper.tracks.push({
  net: "GND", layer: "inner1", width: 0.60,
  points: [[1.24739056, -12.99251578], [1.61810243, -13.07976748], exposedPadBarrel],
})
addReviewedCopper(source, copper)
const trial = JSON.stringify(source)
if (digest(trial) !== "db5fafed7cf53fd67fca6a1d5398edf86c2403579e3cd976488d9b01c393be46") {
  throw Error("Replayed trial differs from the board that was measured")
}
writeFileSync(destination, trial, { flag: "wx" })
