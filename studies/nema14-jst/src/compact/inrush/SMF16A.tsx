import React from "react"
import type { ChipProps } from "@tscircuit/props"

// KiCad Diode_SMD:D_SOD-123F nominal SMD lands, pin 1 is the banded end.
// Check against the manufacturer's solder land and paste before BOM release.
const pins = { pin1: ["K"], pin2: ["A"] } as const
export function SMF16A(props: ChipProps<typeof pins>) {
  return <chip {...props} manufacturerPartNumber="SMF16A" pinLabels={pins}
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX={-1.4} width={1.1} height={1.1} shape="rect" />
      <smtpad portHints={["pin2"]} pcbX={1.4} width={1.1} height={1.1} shape="rect" />
      <courtyardoutline outline={[{x:-2.2,y:-1.25},{x:2.2,y:-1.25},{x:2.2,y:1.25},{x:-2.2,y:1.25},{x:-2.2,y:-1.25}]} />
    </footprint>} />
}
