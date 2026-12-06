import { readFileSync } from "node:fs"
import type { AnyCircuitElement } from "circuit-json"
import {
  checkPadTraceClearance, checkHoleTraceClearance,
  checkPcbCopperOverKeepout, checkPcbTracesOutOfBoard, checkCopperToBoardEdgeClearance,
  checkCopperToCutoutClearance, checkPcbTraceSelfShorts, checkViaPadClearance,
  checkViaTraceClearance, checkViasInPads, checkViasOffBoard, checkCopperPourShorts,
} from "@tscircuit/checks"
import { checkEachPcbTraceNonOverlapping } from "@nema14/compact-trace-checks"

const board: AnyCircuitElement[] = JSON.parse(readFileSync("mechanical/compact/board.circuit.json", "utf8"))
const clearance = { minClearance: .15 }
const results = [
  ["pad to trace", checkPadTraceClearance(board, clearance)],
  ["hole to trace", checkHoleTraceClearance(board, { minClearance: .20 })],
  ["trace to trace and keepouts", checkEachPcbTraceNonOverlapping(board, clearance)],
  ["copper over keepouts", checkPcbCopperOverKeepout(board)],
  ["trace outside outline", checkPcbTracesOutOfBoard(board)],
  ["board edges", checkCopperToBoardEdgeClearance(board)],
  ["cutouts", checkCopperToCutoutClearance(board)],
  ["self shorts", checkPcbTraceSelfShorts(board)],
  ["via to pad", checkViaPadClearance(board, clearance)],
  ["via to trace", checkViaTraceClearance(board, clearance)],
  ["vias in pads", checkViasInPads(board)],
  ["vias outside outline", checkViasOffBoard(board)],
  ["pour shorts", checkCopperPourShorts(board)],
] as const
for (const [name, findings] of results) {
  if (findings.length) throw Error(name + "\n" + JSON.stringify(findings, null, 2))
}
console.log(results.length + " native copper checks passed.")
