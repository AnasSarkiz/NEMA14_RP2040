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
  plane: { layer?: "inner1" | "inner2" | "bottom", outer: Vertex[], holes: Vertex[][] }[]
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
  // A named route may cross layers. Its ordered segments must join at real vias
  // and its two physical endpoints must match the schematic branch.
  const branchTracks = new Map<string, Track[]>()
  for (const track of saved.tracks) {
    if (!track.sourceBranch) continue
    const group = branchTracks.get(track.sourceBranch) ?? []
    group.push(track)
    branchTracks.set(track.sourceBranch, group)
  }
  const branchIds = new Map<string, string>()
  const samePoint = (a: Vertex, b: Vertex) => Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.000001
  for (const [name, group] of branchTracks) {
    const branch = sources.find(record => record.name === name)
    const first = group[0]
    const last = group[group.length - 1]
    const pins = [first.start, last.end].map(ref => ref && ports.get(ref)?.source_port_id)
    if (!branch || branch.connected_source_port_ids.length !== 2 ||
        !branch.connected_source_port_ids.every(pin => pins.includes(pin)) ||
        group.some(track => identity(track.net).subcircuit_connectivity_map_key !== branch.subcircuit_connectivity_map_key)) {
      throw Error("Reviewed branch endpoints differ from schematic on " + name)
    }
    for (let index = 1; index < group.length; index++) {
      const previous = group[index - 1]
      const next = group[index]
      const joint = next.points[0]
      if (!joint || !previous.points.length || previous.end || next.start ||
          !samePoint(previous.points[previous.points.length - 1], joint) ||
          (previous.layer !== next.layer && !saved.vias.some(via => via.net === next.net && samePoint(via.at, joint)))) {
        throw Error("Disconnected reviewed route segments on " + name)
      }
    }
    branchIds.set(name, branch.source_trace_id)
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
    if (t.sourceBranch) trace.source_trace_id = branchIds.get(t.sourceBranch)!
    board.push(trace)
  }
  const minPadDiameter = sourceBoard?.min_via_pad_diameter
  const drillDiameter = sourceBoard?.min_via_hole_diameter
  if (minPadDiameter !== 0.45 || drillDiameter !== 0.30) {
    throw Error("Expected the compact through-via rules of 0.45 mm minimum pad and 0.30 mm drill")
  }
  for (const [i, v] of saved.vias.entries()) {
    if (!Number.isFinite(v.outer) || v.outer < minPadDiameter || v.hole !== drillDiameter) {
      throw Error(`Invalid ${v.net} through via: pad ${v.outer} mm, drill ${v.hole} mm`)
    }
    const via: PcbVia = { type: "pcb_via", pcb_via_id: "compact_routed_via_" + i, x: v.at[0], y: v.at[1], outer_diameter: v.outer, hole_diameter: v.hole,
      layers: ["top", "inner1", "inner2", "bottom"], topmost_drill_layer: "top", bottommost_drill_layer: "bottom", through_hole: true, tented_on_top: true, tented_on_bottom: true, ...identity(v.net) }
    board.push(via)
  }
  const ring = (points: Vertex[]) => ({ vertices: points.map(([x,y]) => ({x,y})) })
  for (const [i, plane] of saved.plane.entries()) {
    const pour = { type: "pcb_copper_pour" as const, shape: "brep" as const, pcb_copper_pour_id: "compact_ground_" + i, layer: plane.layer ?? "inner1", covered_with_solder_mask: true,
      brep_shape: { outer_ring: ring(plane.outer), inner_rings: plane.holes.map(ring) }, ...identity("GND") }
    board.push(pour)
  }
}
