import type { AnyCircuitElement } from "circuit-json"
import { prepareCompactStencil } from "./prepare-stencil"

export function singleSidedStencil(raw: AnyCircuitElement[]): AnyCircuitElement[] {
  const records = prepareCompactStencil(raw)
  const names = new Map(records.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
  const parts = records.filter(e => e.type === "pcb_component")
  const usb = parts.filter(p => ["J_PD", "J_DATA"].includes(names.get(p.source_component_id!) ?? ""))
  const anchors = records.filter(e => e.type === "pcb_plated_hole" && usb.some(p => p.pcb_component_id === e.pcb_component_id))
  if (usb.length !== 2 || anchors.length !== 8) throw Error("Review USB shell anchors for single-sided reflow")
  const omitted = new Set<string>()
  const result = records.filter(e => {
    if (e.type !== "pcb_solder_paste" || e.layer !== "bottom") return true
    if (!("x" in e) || !("y" in e)) throw Error("Unexpected bottom paste geometry")
    const hits = anchors.filter(h => h.type === "pcb_plated_hole" && Math.hypot(e.x - h.x, e.y - h.y) < 0.000001)
    const hit = hits[0]
    if (hits.length !== 1 || hit.type !== "pcb_plated_hole" || omitted.has(hit.pcb_plated_hole_id))
      throw Error("Unexpected bottom paste outside a unique through-board USB shell anchor")
    omitted.add(hit.pcb_plated_hole_id)
    return false
  })
  if (omitted.size !== 8) throw Error("Review the changed USB stencil")
  return result
}
