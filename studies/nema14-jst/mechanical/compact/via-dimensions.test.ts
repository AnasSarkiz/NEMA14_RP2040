import { expect, test } from "bun:test"
import type { AnyCircuitElement } from "circuit-json"
import { readFileSync } from "node:fs"
import { addReviewedCopper, routingInputDigest } from "./reviewed-copper"

const board: AnyCircuitElement[] = JSON.parse(readFileSync(new URL("./board.circuit.json", import.meta.url), "utf8"))
const inputs = board.filter(row => row.type === "pcb_board" || row.type === "source_net" || row.type === "source_trace")

function emitVia(outer: number, hole: number) {
  const records = [...inputs]
  addReviewedCopper(records, {
    inputDigest: routingInputDigest(records), tracks: [], plane: [],
    vias: [{ net: "GND", at: [0, 0], outer, hole }],
  })
  return records.find(row => row.type === "pcb_via")
}

test("compact through vias accept the minimum and larger pads with the specified drill", () => {
  for (const pad of [0.45, 0.50, 0.60]) {
    expect(emitVia(pad, 0.30)).toMatchObject({
      outer_diameter: pad, hole_diameter: 0.30, through_hole: true,
      layers: ["top", "inner1", "inner2", "bottom"],
    })
  }
})

test("compact through vias reject undersized pads and changed drills", () => {
  for (const [pad, drill] of [[0.449, 0.30], [0.45, 0.29], [0.60, 0.31], [NaN, 0.30]]) {
    expect(() => emitVia(pad, drill)).toThrow("Invalid GND through via")
  }
})
