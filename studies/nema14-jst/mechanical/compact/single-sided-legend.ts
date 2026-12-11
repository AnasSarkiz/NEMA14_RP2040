import type { AnyCircuitElement } from "circuit-json"

// These supplier outlines approach neighboring ink closer than the KiCad
// print clearance. The assembly layer retains their geometry and designators.
const assemblyOutlines = new Set(["BZ1", "C_ADC", "C_BUCK_IN", "C_BUCK_OUT1", "C_BUCK_OUT2", "C_BUZZER", "C_DRV_LOGIC", "C_DV23", "C_DV50", "C_ENCODER", "C_ESD", "C_IADC_A", "C_IB", "C_IO1", "C_IO10", "C_IO33", "C_IO42", "C_PD", "C_REF", "C_VM", "C_XOUT", "R_BUZZER_PD", "R_CC2", "R_DP", "R_ENABLE", "R_FLASH_CS", "R_IB", "R_PD", "R_PD_CFG", "R_PG", "R_REF_H", "R_SHUNT_A", "R_USB_SENSE_H", "R_USB_SENSE_L", "Y_MCU"])

export function singleSidedAssemblyLegend(records: AnyCircuitElement[], extraOutlines?: ReadonlySet<string>): AnyCircuitElement[] {
  const sources = new Map(records.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
  const parts = new Map(records.filter(e => e.type === "pcb_component").map(e => [e.pcb_component_id, e]))
  return records.map(e => {
    if (e.type === "pcb_silkscreen_path" && e.layer === "top" && e.pcb_component_id) {
      const part = parts.get(e.pcb_component_id)
      const name = part?.source_component_id && sources.get(part.source_component_id)
      if (name && (assemblyOutlines.has(name) || extraOutlines?.has(name))) {
        const { type, pcb_silkscreen_path_id, ...outline } = e
        return { ...outline, type: "pcb_fabrication_note_path", pcb_fabrication_note_path_id: "assembly_" + pcb_silkscreen_path_id }
      }
    }
    if (e.type !== "pcb_silkscreen_text" || e.layer !== "top" || !e.pcb_component_id) return e
    const part = parts.get(e.pcb_component_id)
    if (!part?.source_component_id) return e
    const name = sources.get(part.source_component_id)
    if (name === "BZ1" && (e.text === "+" || e.text === "-")) {
      const hint = e.text === "+" ? "pin1" : "pin2"
      const pad = records.find(p => p.type === "pcb_smtpad" && p.pcb_component_id === e.pcb_component_id && p.port_hints?.includes(hint))
      if (!pad || pad.type !== "pcb_smtpad" || pad.shape !== "rect") throw Error("Review buzzer polarity pads")
      return { ...e, anchor_alignment: "center", ccw_rotation: 0, font_size: 0.9,
        anchor_position: { x: part.center.x + 0.30 * (pad.x - part.center.x), y: part.center.y + 0.30 * (pad.y - part.center.y) } }
    }
    if (name !== e.text) return e
    const { type, pcb_silkscreen_text_id, ...label } = e
    return {
      ...label, layer: "top", anchor_alignment: "center", type: "pcb_fabrication_note_text", pcb_fabrication_note_text_id: "assembly_" + pcb_silkscreen_text_id,
      anchor_position: part.center, ccw_rotation: 0,
      font_size: Math.min(0.85, part.width / Math.max(1, e.text.length) * 1.15),
    }
  })
}
