import type { AnyCircuitElement } from "circuit-json"

// Offsets in board coordinates from the footprint centre. Angles are viewed
// from the top, including bottom-side lettering mirrored by the plotter.
const placements: [name: string, dx: number, dy: number, angle: number, size: number][] = [
  ["C_DV50", 2.485016, 0.339349, 0, 1.0],
  ["C_IO42", 1.425430, 3.189809, 90, 1.67],
  ["C_PD", -0.275430, -3.484025, 270, 1.67],
  ["C_VM", 1.916449, -1.420378, 270, 1.0],
  ["D_STATUS", 1.196666, 1.653944, 0, 1.0],
  ["D_TVS", 3.046449, -0.158838, 270, 1.0],
  ["L_BUCK", -2.563913, 4.863790, 90, 1.0],
  ["Q_BUZZER", 1.052023, -1.120437, 0, 1.67],
  ["R_CC2", -0.017079, -1.065430, 0, 1.67],
  ["R_DM", 1.567269, -0.759612, 270, 1.67],
  ["R_IA", 3.566123, 1.422269, 0, 1.67],
  ["R_PD", -0.324842, 2.128754, 0, 1.0],
  ["R_PWR_LED", -0.916439, -2.108780, 270, 1.0],
  ["R_STATUS_PD_G", 3.329027, 1.233938, 0, 1.0],
  ["R_TEMP_SCL", -1.734492, 1.926449, 0, 1.0],
  ["R_USB_SENSE_L", 3.322362, 1.218947, 0, 1.0],
  ["U_BUCK", -0.059054, -3.492002, 90, 1.0],
  ["U_DRV", -3.668565, 1.447348, 90, 1.0],
  ["U_IB", 3.104999, -0.127463, 0, 1.0],
]

export function placeCompactReferenceText(records: AnyCircuitElement[]) {
  const components = new Map(records.filter(e => e.type === "pcb_component").map(e => [e.pcb_component_id, e]))
  const names = new Map(records.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
  const pending = new Map(placements.map(row => [row[0], row]))
  for (const label of records) {
    if (label.type !== "pcb_silkscreen_text" || !label.pcb_component_id) continue
    const part = components.get(label.pcb_component_id)
    const placement = pending.get(label.text)
    if (!part?.source_component_id || !placement || names.get(part.source_component_id) !== label.text) continue
    const [name, dx, dy, angle, size] = placement
    label.anchor_position = { x: part.center.x + dx, y: part.center.y + dy }
    label.ccw_rotation = angle
    label.font_size = size
    pending.delete(name)
  }
  if (pending.size > 0) throw Error("Missing compact reference text for " + [...pending.keys()].join(", "))
}
