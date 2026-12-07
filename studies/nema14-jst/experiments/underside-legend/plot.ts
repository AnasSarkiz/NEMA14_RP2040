import { createHash } from "node:crypto"
import { mkdirSync, readFileSync, writeFileSync } from "node:fs"
import { join } from "node:path"
import type { AnyCircuitElement } from "circuit-json"
import { convertCircuitJsonToGerberFiles } from "circuit-json-to-gerber"

const [input, directory] = process.argv.slice(2)
if (!input || !directory) throw new Error("Usage: bun plot.ts <compact board JSON> <new output directory>")
const bytes = readFileSync(input)
const hash = createHash("sha256").update(bytes).digest("hex")
const board: AnyCircuitElement[] = JSON.parse(bytes.toString("utf8"))
// These six assembly references account for all underside ink on exposed copper
// in the measured board. Probe labels, polarity marks and the square ts stay on silk.
const names = ["Q_STATUS_B", "R_BUZZER_GATE", "R_PD_CFG", "R_STATUS_B", "R_STATUS_PD_B", "R_USB_SENSE_H"]
const footprints = new Map(board.filter(e => e.type === "pcb_component").map(e => [e.pcb_component_id, e]))
const sources = new Map(board.filter(e => e.type === "source_component").map(e => [e.source_component_id, e.name]))
const seen = new Set<string>()
const locations: { ref: string, key: number, x: number, y: number }[] = []
const trial: AnyCircuitElement[] = []
for (const entry of board) {
  if (entry.type !== "pcb_silkscreen_text" || entry.layer !== "bottom" || !names.includes(entry.text)) {
    trial.push(entry)
    continue
  }
  const part = entry.pcb_component_id && footprints.get(entry.pcb_component_id)
  if (!part || !part.source_component_id || sources.get(part.source_component_id) !== entry.text || seen.has(entry.text)) {
    throw new Error("Ambiguous assembly reference " + entry.text)
  }
  seen.add(entry.text)
  const key = names.indexOf(entry.text) + 1
  const note = {
    type: "pcb_fabrication_note_text" as const, font: entry.font, layer: entry.layer,
    anchor_alignment: "center" as const, pcb_component_id: part.pcb_component_id,
    subcircuit_id: entry.subcircuit_id, ccw_rotation: 0,
  }
  // The assembly document uses the component centre for its locator and an
  // off-outline index for the full name. Neither belongs in a printed ink plot.
  trial.push({ ...note, pcb_fabrication_note_text_id: "underside_legend_locator_" + key,
    anchor_position: part.center, font_size: 0.70, text: String(key) })
  trial.push({ ...note, pcb_fabrication_note_text_id: "underside_legend_index_" + key,
    anchor_position: { x: 27, y: 9 - 2 * key }, font_size: 1.2, text: key + " " + entry.text })
  locations.push({ ref: entry.text, key, ...part.center })
}
if (seen.size !== names.length) throw new Error("Missing underside assembly references")
mkdirSync(directory)
writeFileSync(join(directory, "trial.circuit.json"), JSON.stringify(trial))
for (const [name, records] of [["control", board], ["trial", trial]] as const) {
  const dir = join(directory, name)
  mkdirSync(dir)
  const files = convertCircuitJsonToGerberFiles(records, { flip_y_axis: false })
  for (const [filename, content] of Object.entries(files)) writeFileSync(join(dir, filename), content)
}
writeFileSync(join(directory, "locations.json"), JSON.stringify({ board_sha256: hash, locations: locations.sort((a,b) => a.key-b.key) }, null, 2) + "\n")
