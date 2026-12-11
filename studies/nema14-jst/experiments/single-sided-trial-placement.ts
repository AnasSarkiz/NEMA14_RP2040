import placement from "../src/compact/single-sided-placement.json"

// These archived copper deltas predate the D− series resistor rotation.
export const trialPlacement = { ...placement, R_DM: { ...placement.R_DM, pcbRotation: 90 } }
