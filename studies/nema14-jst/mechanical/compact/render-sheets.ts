/** Write a printable seven-page HTML document from the current native schematic. */
import { readFileSync } from "node:fs"
import { convertCircuitJsonToSchematicSvg } from "circuit-to-svg"
import type { AnyCircuitElement } from "circuit-json"

const board: AnyCircuitElement[] = JSON.parse(readFileSync("mechanical/compact/board.circuit.json", "utf8"))
const sheets = board.filter((element) => element.type === "schematic_sheet")
const style = "@page{size:A4 landscape;margin:0}body{margin:0}article{width:297mm;height:209.8mm;break-after:page}article:last-child{break-after:auto}svg{display:block;width:100%;height:100%}"
console.log(`<!doctype html><meta charset="utf-8"><title>NEMA14 JST schematic</title><style>${style}</style>`)
for (const sheet of sheets) {
  const svg = convertCircuitJsonToSchematicSvg(board, {
    schematicSheetId: sheet.schematic_sheet_id,
    width: 2970,
    height: 2100,
    grid: false,
  })
  const scalable = svg.replace("<svg ", '<svg viewBox="0 0 2970 2100" ')
  console.log(`<article>${scalable}</article>`)
}
