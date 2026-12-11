import { existsSync, readFileSync, writeFileSync } from "node:fs"
import { gunzipSync } from "node:zlib"
import { runAllPlacementChecks } from "@tscircuit/checks"
import { Circuit } from "@tscircuit/core"
import Board from "../../controller"
import { prepareSchematic } from "../../mechanical/compact/prepare-schematic"
import { addReviewedCopper, type ReviewedCopper } from "../../mechanical/compact/reviewed-copper"
import { singleSidedAssemblyLegend } from "../../mechanical/compact/single-sided-legend"
import { singleSidedStencil } from "../../mechanical/compact/single-sided-stencil"
import { trimUsbFrontSilkscreen } from "../../mechanical/compact/usb-front-silkscreen"
import placement from "../../src/compact/single-sided-placement.json"
import { driverStencil } from "../paired-shunt-returns/driver-stencil"
import filterPlacement from "../regulator-filter-routing/positions.json"
import overrides from "./placement-overrides.json"

const [output, option, slotOption, legendOption] = process.argv.slice(2)
if (!output || (option && option !== "--conditional-fill") ||
    (slotOption && slotOption !== "--drawing-usb-shell-slots") || (legendOption && legendOption !== "--usb-port-legends") || process.argv.length > 6) {
  throw Error("Usage: bun build.ts OUTPUT [--conditional-fill [--drawing-usb-shell-slots [--usb-port-legends]]]")
}
const locations = { ...placement }
type Pose = Partial<(typeof placement)[keyof typeof placement]>
for (const changes of [filterPlacement, overrides]) {
  for (const [reference, pose] of Object.entries(changes)) {
    const name = reference as keyof typeof placement
    if (!locations[name]) throw Error("Unknown component " + name)
    Object.assign(locations, { [name]: { ...locations[name], ...pose as Pose } })
  }
}

const circuit = new Circuit({ platform: { partsEngineDisabled: true } })
circuit.pcbRoutingDisabled = true
circuit._featureMspSchematicTraceRouting = false
const probeFile = new URL("./bottom-probe-labels.json", import.meta.url)
const probeOverrides = existsSync(probeFile)
  ? { bottomProbeMarks: JSON.parse(readFileSync(probeFile, "utf8")) }
  : {}
circuit.add(Board({ singleSidedPlacement: locations, usbPortLegends: legendOption === "--usb-port-legends", drawingUsbShellSlots: slotOption === "--drawing-usb-shell-slots", ...probeOverrides }))
await circuit.renderUntilSettled()

// Keep these supplier outlines on the assembly drawing to preserve silkscreen clearance.
const trialLegend = new URL("./assembly-outlines.json", import.meta.url)
const extraAssemblyOutlines: string[] = existsSync(trialLegend) ? JSON.parse(readFileSync(trialLegend, "utf8")) : []
const assemblyOutlines = new Set([
  ...extraAssemblyOutlines,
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

const file = option === "--conditional-fill" ? "conditional-copper.json.gz" : "copper.json.gz"
const copper: ReviewedCopper & { phaseBStencilVia?: number } = JSON.parse(
  gunzipSync(readFileSync(new URL(file, import.meta.url))).toString("utf8"),
)
addReviewedCopper(board, copper)
const phaseBVia = copper.phaseBStencilVia === undefined ? undefined : copper.vias[copper.phaseBStencilVia]
if (copper.phaseBStencilVia !== undefined && phaseBVia?.net !== "GND") {
  throw Error("Phase B stencil requires the reviewed driver ground via")
}
writeFileSync(output, JSON.stringify(driverStencil(board, phaseBVia?.at)))
