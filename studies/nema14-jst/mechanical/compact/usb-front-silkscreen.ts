import type { AnyCircuitElement } from "circuit-json"

// Trim the supplier's mouth outlines after placement. These lines also define
// native footprint bounds before placement, including the physical overhang.
export function trimUsbFrontSilkscreen(records: AnyCircuitElement[]) {
  const board = records.find(e => e.type === "pcb_board")
  if (board?.height === undefined) throw Error("Missing compact board height")
  const names = new Set(records.filter(e => e.type === "source_component")
    .filter(e => e.name === "J_PD" || e.name === "J_DATA").map(e => e.source_component_id))
  const ports = new Set(records.filter(e => e.type === "pcb_component")
    .filter(e => e.source_component_id && names.has(e.source_component_id)).map(e => e.pcb_component_id))
  const edgeY = board.center.y + board.height / 2
  for (const mark of records) {
    if (mark.type !== "pcb_silkscreen_path" || !mark.pcb_component_id ||
        !ports.has(mark.pcb_component_id) || mark.layer !== "top") continue
    const limit = edgeY - 0.25 - mark.stroke_width / 2
    const first = mark.route.findIndex(point => point.y <= limit)
    if (first === 0 && mark.route.every(point => point.y <= limit)) continue
    // Each mouth graphic enters the board once, ending at its shell tab.
    if (first <= 0 || mark.route.slice(first).some(point => point.y > limit)) {
      throw Error("Review changed USB mouth outline before clipping its legend")
    }
    const outer = mark.route[first - 1], inner = mark.route[first]
    const ratio = (limit - outer.y) / (inner.y - outer.y)
    mark.route = [{ x: outer.x + ratio * (inner.x - outer.x), y: limit }, ...mark.route.slice(first)]
  }
}
