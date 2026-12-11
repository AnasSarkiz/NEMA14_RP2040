import { Circuit } from "tscircuit"
import { createHash } from "node:crypto"
import { readFileSync, writeFileSync } from "node:fs"
import Board from "../../controller"
import activeCopper from "../../mechanical/compact/single-sided-routed-copper"
import { addReviewedCopper, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"
import { prepareSchematic } from "../../mechanical/compact/prepare-schematic"
import { singleSidedStencil } from "../../mechanical/compact/single-sided-stencil"
import { singleSidedAssemblyLegend } from "../../mechanical/compact/single-sided-legend"
import { trimUsbFrontSilkscreen } from "../../mechanical/compact/usb-front-silkscreen"
import { runAllPlacementChecks } from "@tscircuit/checks"

const output = process.argv[2]
const option = process.argv[3]
const variants = new Map<string, string[]>([
  ["--four-fill", ["four-fill"]],
  ["--phase-b-pickoffs", ["phase-b-pickoffs"]],
  ["--phase-b-power", ["phase-b-pickoffs", "phase-b-power"]],
])
if (!output || process.argv.length > 4 || (option && !variants.has(option)))
  throw Error("Provide an output path and optionally --four-fill, --phase-b-pickoffs or --phase-b-power")
const hash = (value: string | Buffer) => createHash("sha256").update(value).digest("hex")
type Track = ReviewedCopper["tracks"][number]
type Via = ReviewedCopper["vias"][number]
type Ring = ReviewedCopper["plane"][number]["outer"]
type RingShift = { ring: number, start: number }
type Delta = {
  baseCopperSha256: string
  trialBoardSha256: string
  boardDigest: string
  tracks: (number | Track)[]
  vias: (number | Via)[]
  planeOuter: Ring | RingShift | null
  planeHoles: (number | Ring | RingShift)[]
}
const delta: Delta = JSON.parse(readFileSync(new URL("./candidate.json", import.meta.url), "utf8"))
const source = new URL("../../mechanical/compact/single-sided-routed-copper.ts", import.meta.url)
if (hash(readFileSync(source)) !== delta.baseCopperSha256) throw Error("Reassess the trial against the changed active copper")
function restore<T>(baseline: readonly T[], entries: (number | T)[]): T[] {
  return entries.map(entry => {
    if (typeof entry !== "number") return entry
    if (!Number.isInteger(entry) || entry < 0 || entry >= baseline.length) throw Error("Invalid baseline index")
    return baseline[entry]
  })
}
const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
circuit.add(Board())
await circuit.renderUntilSettled()
const board = singleSidedAssemblyLegend(singleSidedStencil(prepareSchematic(circuit.getCircuitJson())))
trimUsbFrontSilkscreen(board)
const findings = await runAllPlacementChecks(board, { consolidateOverlaps: false })
if (findings.length !== 2 || String(findings.map(e => e.message).sort()) !==
    String(["J_DATA", "J_PD"].map(name => "Component " + name + " extends outside board boundaries by 0.72mm. Try moving it 0.72mm down to fit within the board edge."))) {
  throw Error("Unexpected placement finding")
}
function restoreCopper(saved: ReviewedCopper, change: Delta): ReviewedCopper {
  const plane = saved.plane[0]
  const rings = [plane.outer, ...plane.holes]
  function restoreRing(entry: Ring | RingShift): Ring {
    if (Array.isArray(entry)) return entry
    const ring = rings[entry.ring]
    if (!ring || !Number.isInteger(entry.start) || entry.start < 0 || entry.start >= ring.length)
      throw Error("Invalid ground boundary reference")
    return [...ring.slice(entry.start), ...ring.slice(0, entry.start)]
  }
  return {
    inputDigest: change.boardDigest,
    tracks: restore(saved.tracks, change.tracks),
    vias: restore(saved.vias, change.vias),
    plane: [{
      layer: "inner1",
      outer: change.planeOuter ? restoreRing(change.planeOuter) : plane.outer,
      holes: change.planeHoles.map(hole => typeof hole === "number" ? restoreRing({ ring: hole + 1, start: 0 }) : restoreRing(hole)),
    }],
  }
}

let copper = restoreCopper(activeCopper, delta)
let expected = delta.trialBoardSha256
for (const variant of variants.get(option ?? "") ?? []) {
  const path = "./" + variant + "/delta.json"
  const alternative: Delta = JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"))
  if (alternative.baseCopperSha256 !== expected) throw Error("Incompatible trial route delta")
  copper = restoreCopper(copper, alternative)
  expected = alternative.trialBoardSha256
}
addReviewedCopper(board, copper)
const serialized = JSON.stringify(board)
if (hash(serialized) !== expected) throw Error("Trial build differs from the board checked in CAM")
writeFileSync(output, serialized)
