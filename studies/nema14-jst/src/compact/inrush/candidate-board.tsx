import React from "react"
import Board from "../board"
import { InputPowerPath } from "./power-path"
import { SMF16A } from "./SMF16A"

// Apply only these net changes to the released native footprints before rendering.
const changes: Record<string, Record<string, string>> = {
  R_DP: {pin2:"GATED_DP"}, R_DM: {pin2:"GATED_DM"},
  U_PD: { PG: "CH224_PG_N" },

  U_DRV: { VBB1: "MOTOR_VM", VBB2: "MOTOR_VM" },
  C_BULK: { pin1: "MOTOR_VM" }, C_VM: { pin1: "MOTOR_VM" },
  C_VCP: { pin2: "MOTOR_VM" }, R_VM_H: { pin1: "MOTOR_VM" },
}

type Props = {
  name?: string, connections?: Record<string,string>, children?: React.ReactNode,
  pcbX?: number, pcbY?: number, pcbRotation?: number,
}
function update(node: React.ReactNode): React.ReactNode {
  if (!React.isValidElement<Props>(node)) return node
  const { name, children, pcbX, pcbY, pcbRotation } = node.props
  // Each raw port has its own reverse-blocking logic eFuse. Either old diode would bypass it.
  if (name === "D_PD" || name === "D_DATA") return null
  if (name === "D_TVS") return <SMF16A name={name} pcbX={pcbX} pcbY={pcbY}
    pcbRotation={pcbRotation} connections={{ K:"net.PD_VBUS", A:"net.GND" }} />
  if (name && changes[name]) {
    const connections = { ...node.props.connections }
    for (const [pin, net] of Object.entries(changes[name])) {
      if (!(pin in connections)) throw Error("Unknown released pin " + name + "." + pin)
      connections[pin] = "net." + net
    }
    return React.cloneElement(node, {connections})
  }
  if (!children) return node
  const updated = React.Children.map(children, update)
  return node.type === "schematicsheet"
    ? React.cloneElement(node, {}, updated, <InputPowerPath />)
    : React.cloneElement(node, {}, updated)
}
export default function CandidateBoard(props: Parameters<typeof Board>[0]) {
  return update(Board(props)) as React.ReactElement
}
