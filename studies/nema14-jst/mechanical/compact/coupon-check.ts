import { Circuit } from "tscircuit"
import { plugin } from "bun"
import { readFileSync, writeFileSync } from "node:fs"
import type { AnyCircuitElement } from "circuit-json"

plugin({ name: "coupon-models", setup(build) {
  build.onLoad({ filter: /\.(obj|step)$/i }, asset => ({
    contents: "export default " + JSON.stringify(asset.path), loader: "js",
  }))
} })
const { default: Coupon } = await import("./coupon")
const circuit = new Circuit({ platform: { partsEngineDisabled: true, schematicDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit.add(Coupon())
await circuit.renderUntilSettled()

const directory = "mechanical/compact/"
const actual = circuit.getCircuitJson()
const expected: AnyCircuitElement[] = JSON.parse(readFileSync(directory + "board.circuit.json", "utf8"))
const connectorNames = new Set(["J_PD", "J_DATA", "J_MOTOR"])
const round = (value: number) => Math.round(value * 1e5) / 1e5

function features(rows: AnyCircuitElement[]) {
  const board = rows.find(e => e.type === "pcb_board")
  if (!board) throw Error("Missing board")
  const sources = new Map(rows.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
  const parts = new Map(rows.filter(e => e.type === "pcb_component").map(e => [e.pcb_component_id, sources.get(e.source_component_id ?? "")]))
  const layers = ["top", ...Array.from({ length: board.num_layers - 2 }, (_, i) => "inner" + (i + 1)), "bottom"].sort()
  const geometry: string[] = []
  const counts: Record<string, number> = {}
  for (const e of rows) {
    if (e.type !== "pcb_smtpad" && e.type !== "pcb_plated_hole" && e.type !== "pcb_hole") continue
    const name = parts.get(e.pcb_component_id ?? "")
    const mount = e.type === "pcb_hole" && !e.pcb_component_id
    if (!mount && (!name || !connectorNames.has(name))) continue
    if (e.type === "pcb_plated_hole" && JSON.stringify([...e.layers].sort()) !== JSON.stringify(layers)) {
      throw Error("Connector stake does not span the complete " + board.num_layers + "-layer stack on " + name)
    }
    const owner = name ?? "mount"
    counts[owner] = (counts[owner] ?? 0) + 1
    // Preserve the entire physical pad or drill definition. IDs and net ownership are local to each board.
    const physical = Object.entries(e).filter(([key, value]) => value !== undefined && !key.endsWith("_id") && ![
      "layers", "subcircuit_connectivity_map_key", "port_hints",
    ].includes(key)).sort(([a], [b]) => a.localeCompare(b))
    geometry.push(JSON.stringify([owner, physical], (_, value) => typeof value === "number" ? round(value) : value))
  }
  return { board, counts, geometry: geometry.sort() }
}
const coupon = features(actual)
const source = features(expected)
if (JSON.stringify(coupon.board.outline) !== JSON.stringify(source.board.outline) || coupon.board.thickness !== source.board.thickness) {
  throw Error("Coupon outline or thickness differs from compact board")
}
if (actual.some(e => e.type === "pcb_trace" || e.type === "pcb_via" || e.type === "pcb_copper_pour")) {
  throw Error("Expected an unpowered, unrouted fit coupon")
}
for (const [name, count] of Object.entries({ J_PD: 18, J_DATA: 18, J_MOTOR: 6, mount: 2 })) {
  if (coupon.counts[name] !== count) throw Error("Incorrect number of features on " + name)
}
if (JSON.stringify(coupon.geometry) !== JSON.stringify(source.geometry)) throw Error("Coupon pads or drills differ")
const { mount, ...connectors } = coupon.counts
writeFileSync(directory + "motor-coupon.circuit.json", JSON.stringify(actual, null, 2))
writeFileSync(directory + "coupon-check.json", JSON.stringify({
  matching_connector_features: connectors, matching_mount_holes: mount, total: coupon.geometry.length,
}, null, 2))
console.log(coupon.geometry.length, "matching coupon features")
