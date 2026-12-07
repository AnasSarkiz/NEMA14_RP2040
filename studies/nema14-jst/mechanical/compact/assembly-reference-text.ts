import type { AnyCircuitElement } from "circuit-json"

const drawingReferences: Record<"top" | "bottom", readonly string[]> = {
  top: [
    "C_BOOTSTRAP", "C_BUCK_IN", "C_BUCK_OUT1", "C_BUCK_OUT2", "C_BULK",
    "C_BUZZER", "C_CP", "C_ENCODER", "C_ENCODER_BULK", "C_ESD",
    "C_FLASH", "C_IADC_A", "C_IADC_B", "C_IB", "C_IO49",
    "C_TEMP", "C_VCP", "C_VM_SENSE", "C_VREG_OUT", "D_BUZZER",
    "D_PWR", "Q_STATUS_G", "R_DM", "R_FLASH_CS",
    "R_SHUNT_A", "R_SHUNT_B", "U_FLASH", "U_MCU", "U_TEMP", "C_IO42",
  ],
  bottom: [
    "Q_STATUS_B", "R_BUZZER_GATE", "R_PD_CFG", "R_STATUS_B", "R_STATUS_PD_B",
    "R_USB_SENSE_H", "C_USB", "R_BOOT", "C_IA",
  ],
}

export function placeAssemblyReferenceText(records: AnyCircuitElement[]): AnyCircuitElement[] {
  const parts = new Map(records.filter(r => r.type === "pcb_component").map(r => [r.pcb_component_id, r]))
  const sources = new Map(records.filter(r => r.type === "source_component").map(r => [r.source_component_id, r.name]))
  const seen = new Set<string>()
  const result: AnyCircuitElement[] = []
  for (const entry of records) {
    if (entry.type !== "pcb_silkscreen_text" || !entry.pcb_component_id) {
      result.push(entry)
      continue
    }
    const index = drawingReferences[entry.layer].indexOf(entry.text)
    if (index < 0) {
      result.push(entry)
      continue
    }
    const part = parts.get(entry.pcb_component_id)
    if (!part?.source_component_id || sources.get(part.source_component_id) !== entry.text || seen.has(entry.text)) {
      throw Error("Ambiguous assembly reference " + entry.text)
    }
    seen.add(entry.text)
    const key = index + 1
    const note = {
      type: "pcb_fabrication_note_text" as const, font: entry.font, layer: entry.layer,
      anchor_alignment: "center" as const, pcb_component_id: part.pcb_component_id,
      subcircuit_id: entry.subcircuit_id, ccw_rotation: 0,
    }
    result.push({ ...note, pcb_fabrication_note_text_id: "compact_locator_" + entry.text,
      anchor_position: part.center, font_size: 0.70, text: String(key) })
    // Keep full names outside the outline in the component-side fabrication drawing.
    result.push({ ...note, pcb_fabrication_note_text_id: "compact_index_" + entry.text,
      anchor_position: { x: index < 15 ? 26 : -26, y: 14 - (index < 15 ? index : index - 15) * 2 },
      font_size: 1.20, text: key + " " + entry.text })
  }
  if (seen.size !== drawingReferences.top.length + drawingReferences.bottom.length) {
    throw Error("A component-side assembly reference is missing")
  }
  return result
}
