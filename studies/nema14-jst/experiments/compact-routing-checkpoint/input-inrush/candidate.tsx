import { readFileSync } from "node:fs"
import Board from "../../../src/compact/inrush/candidate-board"
import placement from "../../../src/compact/single-sided-placement.json"
import filterPlacement from "../../regulator-filter-routing/positions.json"
import driverTrial from "../no-via-in-pad/individual-poses.json"
import overrides from "../placement-overrides.json"

type Pose = Partial<(typeof placement)[keyof typeof placement]>
type Trial = { placements: Record<string, Pose>, base_trial?: string, probe_labels_file?: string }
const trialJson = (file: string) => JSON.parse(readFileSync(new URL("../trials/" + file, import.meta.url), "utf8"))

// Replay the released physical placement without importing copper assigned to the old power nets.
export default function Candidate() {
  const locations = structuredClone(placement)
  const changes: Array<Record<string, Pose>> = [filterPlacement, overrides]
  const chain: Trial[] = []
  let file: string | undefined = "signal-via-escapes"
  while (file) {
    const trial: Trial = trialJson(file + ".json")
    chain.unshift(trial)
    file = trial.base_trial
  }
  let probes
  for (const trial of chain) {
    changes.push(trial.placements)
    if (trial.probe_labels_file) probes = trialJson(trial.probe_labels_file)
  }
  if (process.env.NEMA14_TRIAL_DRIVER === "individual") changes.push(driverTrial)
  for (const change of changes) {
    for (const [name, pose] of Object.entries(change)) {
      Object.assign(locations[name as keyof typeof locations], pose)
    }
  }
  return Board({ usbPortLegends: true, drawingUsbShellSlots: true,
    singleSidedPlacement: locations, bottomProbeMarks: probes })
}
