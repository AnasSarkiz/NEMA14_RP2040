import type { AnyCircuitElement, PcbSolderPastePill, PcbSolderPastePolygon } from "circuit-json"

// Development stencil for the populated BOM. The A4988 exposed-pad window is
// a separate assembly-process decision and is preserved as authored.
export function prepareCompactStencil(records: AnyCircuitElement[]): AnyCircuitElement[] {
  const parts = new Map(records.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
  const components = new Map(records.filter(e => e.type === "pcb_component").map(e => [e.pcb_component_id, e]))
  const pads = records.filter(e => e.type === "pcb_smtpad")
  const pasted = new Set(records.filter(e => e.type === "pcb_solder_paste").map(e => e.pcb_smtpad_id))
  const noStuff = new Set<string>()
  const additions: PcbSolderPastePill[] = []
  const peripheral = new Map([["U_DRV",28],["U_IA",8],["U_IB",8],["D_STATUS",4]])
  const found = new Map<string,number>()
  for (const pad of pads) {
    if (!pad.pcb_component_id) continue
    const component = components.get(pad.pcb_component_id)
    const name = component?.source_component_id && parts.get(component.source_component_id)
    if (!name || !component) continue
    if ((name === "C_ENCODER" || name === "C_ENCODER_BULK") && component.do_not_place) {
      noStuff.add(pad.pcb_smtpad_id)
      continue
    }
    if (!peripheral.has(name) || (pad.shape !== "pill" && pad.shape !== "rotated_pill")) continue
    found.set(name,(found.get(name) ?? 0) + 1)
    if (pasted.has(pad.pcb_smtpad_id)) continue
    const turn = pad.shape === "rotated_pill" ? pad.ccw_rotation / 90 : 0
    if (!Number.isInteger(turn)) throw Error("Review non-orthogonal stencil land on " + name)
    const swap = Math.abs(turn) % 2 === 1
    additions.push({
      type: "pcb_solder_paste", pcb_solder_paste_id: "compact_stencil_" + pad.pcb_smtpad_id,
      pcb_smtpad_id: pad.pcb_smtpad_id, pcb_component_id: pad.pcb_component_id,
      shape: "pill", layer: pad.layer, x: pad.x, y: pad.y,
      width: swap ? pad.height : pad.width, height: swap ? pad.width : pad.height,
      radius: Math.min(pad.width,pad.height)/2,
    })
  }
  for (const [name,count] of peripheral) {
    if (found.get(name) !== count) throw Error("Review changed peripheral lead geometry on " + name)
  }
  // A closed board-space contour preserves oblique rectangular apertures in
  // plot readers that do not implement Gerber aperture rotation (LR).
  const explicitContours = records.map((entry): AnyCircuitElement => {
    if (entry.type !== "pcb_solder_paste" || entry.shape !== "rotated_rect" || entry.ccw_rotation % 90 === 0) return entry
    const { x, y, width, height, ccw_rotation, shape, ...identity } = entry
    const angle = ccw_rotation * Math.PI / 180
    const cosine = Math.cos(angle), sine = Math.sin(angle)
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]]
    const points = corners.map(([sx, sy]) => ({
      x: x + sx * width / 2 * cosine - sy * height / 2 * sine,
      y: y + sx * width / 2 * sine + sy * height / 2 * cosine,
    }))
    return { ...identity, shape: "polygon", points } satisfies PcbSolderPastePolygon
  })
  return explicitContours.filter(e => e.type !== "pcb_solder_paste" || !e.pcb_smtpad_id || !noStuff.has(e.pcb_smtpad_id)).concat(additions)
}
