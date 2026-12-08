import React from "react"
import { Circuit } from "tscircuit"
import { createHash } from "node:crypto"
import { readFileSync, writeFileSync } from "node:fs"
import Board from "../../controller"
import { trialPlacement } from "../single-sided-trial-placement"
import activeCopper from "../../mechanical/compact/single-sided-copper"
import { addReviewedCopper, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"
import { prepareSchematic } from "../../mechanical/compact/prepare-schematic"
import { singleSidedStencil } from "../../mechanical/compact/single-sided-stencil"
import { singleSidedAssemblyLegend } from "../../mechanical/compact/single-sided-legend"
import { trimUsbFrontSilkscreen } from "../../mechanical/compact/usb-front-silkscreen"
import { runAllPlacementChecks } from "@tscircuit/checks"

const output = process.argv[2]
if (!output) throw Error("Provide a trial Circuit JSON output path")
const hash = (value: string | Buffer) => createHash("sha256").update(value).digest("hex")
type Track = ReviewedCopper["tracks"][number]
type Via = ReviewedCopper["vias"][number]
type Ring = ReviewedCopper["plane"][number]["outer"]
type Delta = {
  baseCopperSha256: string
  trialBoardSha256: string
  boardDigest: string
  tracks: (number | Track)[]
  vias: (number | Via)[]
  planeOuter: Ring | null
  planeHoles: (number | Ring)[]
}
const delta: Delta = JSON.parse(readFileSync(new URL("./candidate.json", import.meta.url), "utf8"))
const source = new URL("../../mechanical/compact/single-sided-copper.ts", import.meta.url)
if (hash(readFileSync(source)) !== delta.baseCopperSha256) throw Error("Reassess the trial against the changed active copper")
function restore<T>(baseline: readonly T[], entries: (number | T)[]): T[] {
  return entries.map(entry => {
    if (typeof entry !== "number") return entry
    if (!Number.isInteger(entry) || entry < 0 || entry >= baseline.length) throw Error("Invalid baseline index")
    return baseline[entry]
  })
}
const rotations = new Map([["R_SA", 90], ["R_SB", 180]])
const found = new Set<string>()
type PlacementProps = { name?: string, pcbRotation?: number, children?: React.ReactNode }
function rotateSenseResistors(node: React.ReactNode): React.ReactNode {
  if (Array.isArray(node)) return node.map(rotateSenseResistors)
  if (!React.isValidElement<PlacementProps>(node)) return node
  const { name, pcbRotation, children } = node.props
  if (name && rotations.has(name)) {
    if (found.has(name) || typeof pcbRotation !== "number" || pcbRotation !== rotations.get(name)) throw Error("Unexpected native pose for " + name)
    found.add(name)
    return React.cloneElement(node, { pcbRotation: (pcbRotation + 180) % 360 })
  }
  return children === undefined ? node : React.cloneElement(node, { children: rotateSenseResistors(children) })
}

const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
const layout = rotateSenseResistors(Board({ singleSidedPlacement: trialPlacement }))
if (!React.isValidElement(layout) || found.size !== 2) throw Error("Expected two native sense resistor rotations")
circuit.add(layout)
await circuit.renderUntilSettled()
const board = singleSidedAssemblyLegend(singleSidedStencil(prepareSchematic(circuit.getCircuitJson())))
trimUsbFrontSilkscreen(board)
const findings = await runAllPlacementChecks(board, { consolidateOverlaps: false })
if (findings.length !== 2 || String(findings.map(e => e.message).sort()) !==
    String(["J_DATA", "J_PD"].map(name => "Component " + name + " extends outside board boundaries by 0.72mm. Try moving it 0.72mm down to fit within the board edge."))) {
  throw Error("Unexpected placement finding")
}
const saved: ReviewedCopper = activeCopper
const plane = saved.plane[0]
addReviewedCopper(board, {
  inputDigest: delta.boardDigest,
  tracks: restore(saved.tracks, delta.tracks),
  vias: restore(saved.vias, delta.vias),
  plane: [{ layer: "inner1", outer: delta.planeOuter ?? plane.outer, holes: restore(plane.holes, delta.planeHoles) }],
})
const serialized = JSON.stringify(board)
if (hash(serialized) !== delta.trialBoardSha256) throw Error("Trial build differs from the board checked in CAM")
writeFileSync(output, serialized)
