import { readFileSync, writeFileSync } from "node:fs"
import { gunzipSync } from "node:zlib"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { Circuit } from "tscircuit"
import Board from "../../controller"
import { prepareSchematic } from "../../mechanical/compact/prepare-schematic"
import { addReviewedCopper, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"
import { singleSidedAssemblyLegend } from "../../mechanical/compact/single-sided-legend"
import { singleSidedStencil } from "../../mechanical/compact/single-sided-stencil"
import { trimUsbFrontSilkscreen } from "../../mechanical/compact/usb-front-silkscreen"
import placement from "../../src/compact/single-sided-placement.json"
import { driverStencil } from "../paired-shunt-returns/driver-stencil"
import positions from "./positions.json"
import probePositions from "../mcu-probe-routing/positions.json"

const usePairedDriverInputs = process.argv[2] === "--paired-driver-inputs"
const usePhaseAWinding = usePairedDriverInputs || process.argv[2] === "--phase-a-winding"
const usePairedReturns = usePhaseAWinding || process.argv[2] === "--paired-returns"
const useShuntReturn = usePairedReturns || process.argv[2] === "--shunt-return"
const useRegulatorFilter = useShuntReturn || process.argv[2] === "--regulator-filter"
const useOutputFeed = process.argv[2] === "--output-feed"
const useProbePlacement = useOutputFeed || process.argv[2] === "--probe-access"
const hasMode = useProbePlacement || useRegulatorFilter
const output = process.argv[hasMode ? 3 : 2]
if (!output || process.argv.length !== (hasMode ? 4 : 3)) {
  throw Error("Provide an output Circuit JSON filename")
}

const trialDirectory = new URL(useProbePlacement ? "../mcu-probe-routing/" : "./", import.meta.url)
const regulatorDirectory = new URL("../regulator-filter-routing/", import.meta.url)
const placementOverrides = useRegulatorFilter
  ? JSON.parse(readFileSync(new URL("positions.json", regulatorDirectory), "utf8")) as typeof positions
  : useProbePlacement
  ? { ...positions, ...probePositions }
  : positions
const locations = { ...placement }
for (const [reference, pose] of Object.entries(placementOverrides)) {
  const name = reference as keyof typeof placement
  if (!locations[name]) throw Error("Unknown placement reference " + name)
  Object.assign(locations, { [name]: { ...locations[name], ...pose } })
}

if (usePhaseAWinding) {
  locations.R_PWR_LED = { ...locations.R_PWR_LED, pcbX: -11.8, pcbY: -1, pcbRotation: 180 }
}

if (usePairedDriverInputs) {
  locations.TP_GND = { ...locations.TP_GND, pcbX: -3.4, pcbY: -7.65 }
}

const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
circuit.add(Board({ singleSidedPlacement: locations }))
await circuit.renderUntilSettled()

// Keep these supplier outlines on the assembly drawing to preserve silkscreen clearance.
const assemblyOutlines = new Set([
  "C_VREG", "L_BUCK", "R_BOOT", "R_DM", "R_IA", "R_REF_L",
  "R_SA", "R_SB", "R_SHUNT_B", "R_TEMP_SCL",
])
const board = singleSidedAssemblyLegend(
  singleSidedStencil(prepareSchematic(circuit.getCircuitJson())),
  assemblyOutlines,
)
trimUsbFrontSilkscreen(board)

const findings = await runAllPlacementChecks(board, { consolidateOverlaps: false })
const expected = ["J_DATA", "J_PD"].map(name =>
  "Component " + name + " extends outside board boundaries by 0.72mm. Try moving it 0.72mm down to fit within the board edge.",
)
if (JSON.stringify(findings.map(f => f.message).sort()) !== JSON.stringify(expected)) {
  throw Error("Unexpected placement findings: " + findings.map(f => f.message).join(", "))
}

const routedDirectory = usePairedDriverInputs ? new URL("../paired-driver-inputs/", import.meta.url) : usePhaseAWinding ? new URL("../phase-a-winding/", import.meta.url) : usePairedReturns ? new URL("../paired-shunt-returns/", import.meta.url) : useShuntReturn ? new URL("../shunt-return-routing/", import.meta.url) : regulatorDirectory
const copper: ReviewedCopper = useRegulatorFilter
  ? JSON.parse(gunzipSync(readFileSync(new URL("copper.json.gz", routedDirectory))).toString("utf8"))
  : JSON.parse(readFileSync(new URL("copper.json", trialDirectory), "utf8"))
if (useOutputFeed) {
  const folder = new URL("../mcu-output-routing/", import.meta.url)
  type Track = ReviewedCopper["tracks"][number]
  type OutputFeed = Pick<ReviewedCopper, "tracks" | "vias"> & { voltageSense: { index: number, previous: Track, updated: Track } }
  const feed: OutputFeed = JSON.parse(readFileSync(new URL("feed.json", folder), "utf8"))
  const sense = feed.voltageSense
  if (JSON.stringify(copper.tracks[sense.index]) !== JSON.stringify(sense.previous)) {
    throw Error("Voltage-sense copper differs from the reviewed control")
  }
  copper.tracks[sense.index] = sense.updated
  copper.tracks.push(...feed.tracks)
  copper.vias.push(...feed.vias)
  copper.plane = JSON.parse(gunzipSync(readFileSync(new URL("inner1-plane.json.gz", folder))).toString("utf8"))
}
addReviewedCopper(board, copper)
writeFileSync(output, JSON.stringify(usePairedReturns ? driverStencil(board) : board))
