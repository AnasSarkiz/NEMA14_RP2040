import type { AnyCircuitElement } from "circuit-json"

export function driverStencil(
  records: AnyCircuitElement[],
  phaseBDrill: [number, number] = [-4.392036183805682, -10.4838698],
): AnyCircuitElement[] {
  const driver = records.find(e => e.type === "source_component" && e.name === "U_DRV")
  if (driver?.type !== "source_component") throw Error("Missing motor driver")
  const pin = records.find(e => e.type === "source_port" && e.source_component_id === driver.source_component_id && e.name === "EP")
  if (pin?.type !== "source_port") throw Error("Missing driver exposed pad")
  const port = records.find(e => e.type === "pcb_port" && e.source_port_id === pin.source_port_id)
  if (port?.type !== "pcb_port") throw Error("Missing driver exposed-pad PCB port")
  const land = records.find(e => e.type === "pcb_smtpad" && e.pcb_port_id === port.pcb_port_id)
  if (land?.type !== "pcb_smtpad" || land.shape !== "rect" || land.layer !== "top") throw Error("Review the driver footprint")
  const apertures = records.filter(e => e.type === "pcb_solder_paste" && e.pcb_smtpad_id === land.pcb_smtpad_id)
  const original = apertures[0]
  if (apertures.length !== 1 || original?.type !== "pcb_solder_paste" || original.shape !== "rect" ||
      original.layer !== "top" || original.x !== land.x || original.y !== land.y ||
      Math.abs(land.width - 3.2) > 0.001 || Math.abs(land.height - 3.2) > 0.001 ||
      Math.abs(original.width - 2.24) > 0.001 || Math.abs(original.height - 2.24) > 0.001) {
    throw Error("Review the driver exposed-pad stencil")
  }

  const gap = 0.52
  const height = 2.2
  const secondVia = records.find(e => e.type === "pcb_via" && Math.hypot(e.x - phaseBDrill[0], e.y - phaseBDrill[1]) < 0.00001)
  if (secondVia?.type !== "pcb_via" || secondVia.hole_diameter !== 0.3 || secondVia.outer_diameter !== 0.6 ||
      Math.abs(secondVia.x - land.x) + 0.30 > land.width / 2 ||
      Math.abs(secondVia.y - land.y) + 0.30 > land.height / 2) {
    throw Error("Review the stencil against the phase-B drill")
  }
  // Centre the web on the drill. Both windows together retain the original paste area and centroid.
  const gapCentre = secondVia.x - land.x
  const totalWidth = original.width * original.height / height
  const outerWidth = totalWidth + gap
  const outerCentre = gap * gapCentre / outerWidth
  const left = outerCentre - outerWidth / 2
  const right = outerCentre + outerWidth / 2
  const leftEnd = gapCentre - gap / 2
  const rightStart = gapCentre + gap / 2
  const leftWidth = leftEnd - left
  const rightWidth = right - rightStart
  const rightOffsetY = 0.13
  const leftWindow = { ...original, x: land.x + (left + leftEnd) / 2, y: land.y - rightOffsetY * rightWidth / leftWidth, width: leftWidth, height }
  const rightWindow = { ...original, pcb_solder_paste_id: original.pcb_solder_paste_id + "_right", x: land.x + (rightStart + right) / 2, y: land.y + rightOffsetY, width: rightWidth, height }
  const index = records.indexOf(original)
  return [...records.slice(0, index), leftWindow, rightWindow, ...records.slice(index + 1)]
}
