import { createHash } from "node:crypto"
import type { AnyCircuitElement, PcbTrace, PcbVia } from "circuit-json"

// Reviewed traces carry the source-net and terminal assignments used in the copper audit.
export type ReviewedTrace = PcbTrace & { source_net_id: string, subcircuit_connectivity_map_key?: string, pcb_port_ids: string[] }

type Layer = "top" | "inner1" | "inner2" | "bottom"
type Vertex = [number, number]
type Track = { net: string, layer: Layer, width: number, points: Vertex[], start?: string, end?: string, sourceBranch?: string }
export interface ReviewedCopper {
  inputDigest: string
  tracks: Track[]
  vias: { net: string, at: Vertex, outer: number, hole: number }[]
  plane: { outer: Vertex[], holes: Vertex[][] }[]
}

function canonical(value: unknown): unknown {
  if (typeof value === "number") return Math.round(value * 100000) / 100000
  if (Array.isArray(value)) return value.map(canonical)
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0).map(([key, item]) => [key, canonical(item)]))
  }
  return value
}
export function routingInputDigest(board: AnyCircuitElement[]) {
  const inputs = new Set(["pcb_board", "pcb_component", "pcb_port", "pcb_smtpad", "pcb_plated_hole", "pcb_hole", "pcb_keepout", "pcb_trace", "source_net", "source_port"])
  return createHash("sha256").update(JSON.stringify(canonical(board.filter(record => inputs.has(record.type))))).digest("hex")
}

export function addReviewedCopper(board: AnyCircuitElement[], saved: ReviewedCopper) {
  if (saved.inputDigest !== routingInputDigest(board)) throw Error("Compact pads, placement, primary routes or net assignments changed. Review the saved copper against the new board.")
  const nets = board.filter(r => r.type === "source_net")
  const sources = board.filter(r => r.type === "source_trace")
  const ports = new Map(board.filter(r => r.type === "pcb_port").map(p => [p.pcb_port_id, p]))
  const sourcePins = new Map(board.filter(r => r.type === "source_port").map(p => [p.source_port_id, p]))
  const sourceBoard = board.find(r => r.type === "pcb_board")
  const identities = new Map(nets.map(net => {
    const trace = sources.find(t => !t.name && t.connected_source_net_ids?.includes(net.source_net_id))
    if (!trace) throw Error("No native net attachment for " + net.name)
    return [net.name, { source_net_id: net.source_net_id, source_trace_id: trace.source_trace_id, subcircuit_connectivity_map_key: net.subcircuit_connectivity_map_key, subcircuit_id: sourceBoard?.subcircuit_id }]
  }))
  function identity(name: string) {
    const found = identities.get(name)
    if (!found) throw Error("Unknown saved net " + name)
    return found
  }
  for (const [i, t] of saved.tracks.entries()) {
    const owner = identity(t.net)
    const route: PcbTrace["route"] = t.points.map(([x,y]) => ({ route_type: "wire", x, y, layer: t.layer, width: t.width }))
    const refs = [t.start, t.end].filter((p): p is string => Boolean(p))
    for (const ref of refs) {
      const port = ports.get(ref)
      if (!port || !port.layers.includes(t.layer) || sourcePins.get(port.source_port_id)?.subcircuit_connectivity_map_key !== owner.subcircuit_connectivity_map_key) throw Error("Saved copper contact changed at " + ref)
    }
    if (route.length < 2 || t.width < .16) throw Error("Invalid compact route")
    if (t.start) Object.assign(route[0], { start_pcb_port_id: t.start })
    if (t.end) Object.assign(route[route.length - 1], { end_pcb_port_id: t.end })
    const trace: ReviewedTrace = { type: "pcb_trace", pcb_trace_id: "compact_routed_trace_" + i, route, pcb_port_ids: refs, ...owner }
    if (t.sourceBranch) {
      const branch = sources.find(record => record.name === t.sourceBranch)
      const pins = refs.map(ref => ports.get(ref)?.source_port_id)
      if (!branch || branch.subcircuit_connectivity_map_key !== owner.subcircuit_connectivity_map_key ||
          pins.length !== 2 || branch.connected_source_port_ids.length !== 2 ||
          !branch.connected_source_port_ids.every(pin => pins.includes(pin))) {
        throw Error("Reviewed branch endpoints differ from schematic on " + t.sourceBranch)
      }
      trace.source_trace_id = branch.source_trace_id
    }
    board.push(trace)
  }
  for (const [i, v] of saved.vias.entries()) {
    if (v.outer !== .6 || v.hole !== .3) throw Error("Unreviewed through-via dimensions")
    const via: PcbVia = { type: "pcb_via", pcb_via_id: "compact_routed_via_" + i, x: v.at[0], y: v.at[1], outer_diameter: v.outer, hole_diameter: v.hole,
      layers: ["top", "inner1", "inner2", "bottom"], topmost_drill_layer: "top", bottommost_drill_layer: "bottom", through_hole: true, tented_on_top: true, tented_on_bottom: true, ...identity(v.net) }
    board.push(via)
  }
  const ring = (points: Vertex[]) => ({ vertices: points.map(([x,y]) => ({x,y})) })
  for (const [i, plane] of saved.plane.entries()) {
    const pour = { type: "pcb_copper_pour" as const, shape: "brep" as const, pcb_copper_pour_id: "compact_ground_" + i, layer: "inner1" as const, covered_with_solder_mask: true,
      brep_shape: { outer_ring: ring(plane.outer), inner_rings: plane.holes.map(ring) }, ...identity("GND") }
    board.push(pour)
  }
}
