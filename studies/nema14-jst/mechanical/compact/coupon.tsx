import React from "react"
import { MotorHeader, SideUsb } from "../../src/compact/interfaces"
import placement from "../../src/compact/supplier-placement.json"
import geometry from "../../src/compact/geometry.json"

// Unpowered mechanical coupon. Use the base, lid, rigid sleeves and bench receiver.
export default function MotorServiceCoupon() {
  return <board outline={geometry.outline.map(([x,y]) => ({x,y}))} thickness={1.6} layers={2} routingDisabled>
    <hole name="B_FRONT" pcbX={-13} pcbY={13} diameter={4.4}/>
    <hole name="B_BACK" pcbX={13} pcbY={-13} diameter={4.4}/>
    <SideUsb name="J_PD" {...placement.J_PD} connections={{}}/>
    <SideUsb name="J_DATA" {...placement.J_DATA} connections={{}}/>
    <MotorHeader name="J_MOTOR" {...placement.J_MOTOR} connections={{}}/>
  </board>
}
