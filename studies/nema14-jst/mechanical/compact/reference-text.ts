import type { AnyCircuitElement } from "circuit-json"

// Offsets in board coordinates from the footprint centre. Angles are viewed
// from the top, including bottom-side lettering mirrored by the plotter.
const placements: [name: string, dx: number, dy: number, angle: number, size: number][] = [
  ["BZ1", 3.042653, -2.985480, 0, 1],
  ["C_ADC", 0.639697, -0.903555, 0, 1],
  ["C_DRV_LOGIC", -1.263555, 3.155303, 270, 1],
  ["C_DV23", -1.730381, 1.731445, 0, 1],
  ["C_DV50", 2.485016, 0.339349, 0, 1.0],
  ["C_IO22", -1.588555, 0.077610, 270, 1],
  ["C_IO33", -0.336155, -2.917981, 270, 1],
  ["C_IO42", 0.435437, 4.129809, 90, 1.67],
  ["C_PD", -0.275430, -3.484025, 270, 1.67],
  ["C_USB", -0.468931, -2.575179, 90, 1],
  ["C_VM", 1.916449, -1.420378, 270, 1.0],
  ["C_XIN", 2.191420, 1.011455, 0, 1],
  ["C_XOUT", 3.042284, 2.366435, 0, 1],
  ["D_DATA", 4.926553, 1.428809, 0, 1],
  ["D_PD", 4.539691, -0.248941, 0, 1],
  ["D_STATUS", 1.196666, 1.653944, 0, 1.0],
  ["D_TVS", 3.046449, -0.158838, 270, 1.0],
  ["J_DATA", -6.586059, -0.466969, 90, 1],
  ["J_MOTOR", -0.52, 3.95, 0, 1],
  ["L_BUCK", -2.563913, 4.863790, 90, 1.0],
  ["Q_BUZZER", 1.052023, -1.120437, 0, 1.67],
  ["Q_STATUS_R", -0.718554, -4.062467, 270, 1],
  ["R_BUZZER_PD", -0.065650, 3.241059, 0, 1],
  ["R_CC2", 1.320000, -2.085000, 270, 1.67],
  ["R_DP", 0.000000, -4.230000, 270, 1.67],
  ["R_ENABLE", -0.931439, 0.055551, 270, 1],
  ["R_IA", 3.566123, 1.422269, 0, 1.67],
  ["R_PD", -0.324842, 2.128754, 0, 1.0],
  ["R_PG", 1.318058, 7.113726, 90, 1],
  ["R_PWR_LED", -0.916439, -2.108780, 270, 1.0],
  ["R_RUN", -0.821846, -1.378941, 0, 1],
  ["R_SLEEP", 1.410949, 1.906886, 270, 1],
  ["R_STATUS_G", 2.170725, -0.817502, 270, 1.67],
  ["R_STATUS_PD_G", 3.329027, 1.233938, 0, 1.0],
  ["R_STATUS_PD_R", -1.138297, 1.053948, 0, 1],
  ["R_STATUS_R", 1.186446, -3.979688, 270, 1],
  ["R_TEMP_SCL", -0.893555, 2.189492, 270, 1],
  ["R_TEMP_SDA", 2.246446, 2.939415, 270, 1],
  ["R_USB_SENSE_L", 3.322362, 1.218947, 0, 1.0],
  ["R_VM_L", -1.521059, 1.459493, 90, 1],
  ["R_XOUT", -2.583879, 2.416446, 0, 1],
  ["U_BUCK", -0.059054, -3.492002, 90, 1.0],
  ["U_DRV", -3.668565, 1.447348, 90, 1.0],
  ["U_ENCODER", 3.116445, -3.522677, 270, 1],
  ["U_IA", 0.921426, 2.281059, 0, 1],
  ["U_IB", 3.104999, -0.127463, 0, 1.0],
  ["Y_MCU", 2.791445, 2.869190, 270, 1],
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
