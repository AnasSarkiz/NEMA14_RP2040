import React from "react"
import { MMBT3904 } from "./MMBT3904"
import { MMBT3906LT1G } from "./MMBT3906LT1G"

// Diodes Inc. DS30271 p. 5: two 0.40 x 0.51 lands at 1.00 pitch,
// 1.30 between rows. Native Y points up in the manufacturer's top view.
export function SmallSignalTransistor({pnp = false, ...props}: {
  pnp?: boolean, name: string, pcbX: number, pcbY: number,
  connections: Record<string,string>
}) {
  const SymbolPart = pnp ? MMBT3906LT1G : MMBT3904
  return <SymbolPart {...props}
    manufacturerPartNumber={pnp ? "MMBT3906T-7-F" : "MMBT3904T-7-F"}
    cadModel={undefined} supplierPartNumbers={{}}
    footprint={<footprint>
      <smtpad portHints={["pin1"]} pcbX={-0.5} pcbY={-0.65} width={0.4} height={0.51} shape="rect" />
      <smtpad portHints={["pin2"]} pcbX={0.5} pcbY={-0.65} width={0.4} height={0.51} shape="rect" />
      <smtpad portHints={["pin3"]} pcbX={0} pcbY={0.65} width={0.4} height={0.51} shape="rect" />
      <courtyardoutline outline={[{x:-1.1,y:-1.16},{x:1.1,y:-1.16},
        {x:1.1,y:1.16},{x:-1.1,y:1.16},{x:-1.1,y:-1.16}]} />
    </footprint>} />
}
