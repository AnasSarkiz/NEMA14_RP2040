import React from "react"
import { DataIsolation } from "./data-isolation"
import { TPS259470ARPWR } from "./TPS259470ARPWR"
import { SMF16A } from "./SMF16A"
import { SmallSignalTransistor } from "./sot523"

const n = (net: string) => "net." + net
const stages = [
  { id: "LOGIC", input: "DATA_VBUS", output: "LOGIC_IN", enableFrom: "DATA_VBUS", upper: "390k", lower: "200k", limit: "6.65k" },
  { id: "PD_BOOT", input: "PD_VBUS", output: "LOGIC_IN", enableFrom: "PD_VBUS", upper: "390k", lower: "200k", limit: "6.65k" },
  { id: "VM", input: "PD_VBUS", output: "MOTOR_VM", enableFrom: "PD_ACCEPTED", upper: "100k", lower: "10k", limit: "3.32k" },
] as const

// Explicit trial poses. The board-level fit screen reports conflicts before copper is routed.
export const powerPoses: Record<string, [number, number]> = {
  U_LIMIT_LOGIC: [3.7, -5.6], R_UV_H_LOGIC: [1.8, -5.4], R_UV_L_LOGIC: [1.8, -6.5],
  R_OV_H_LOGIC: [8.2, -5.1], R_OV_L_LOGIC: [5.9, -6.2], R_ILIM_LOGIC: [5.3, -7.7],
  C_RAMP_LOGIC: [3.7, -7.7], C_LIMIT_IN_LOGIC: [3.3, -3.6],
  U_LIMIT_PD_BOOT: [-11.7, -5.0], R_UV_H_PD_BOOT: [-13.8,-4.0], R_UV_L_PD_BOOT: [-13.8,-5.1],
  R_OV_H_PD_BOOT: [-9.5,-4.0], R_OV_L_PD_BOOT: [-9.5,-5.1], R_ILIM_PD_BOOT: [-11.7,-7.2],
  C_RAMP_PD_BOOT: [-11.7,-3.0],
  R_RAMP_VM: [-9.2,-10.6],
  D_VM_CLAMP: [-10.8, -10.1],
  U_LIMIT_VM: [-9, -7.3], R_UV_H_VM: [-11.2, -7.1], R_UV_L_VM: [-11.2, -8.3],
  R_OV_H_VM: [-5.0, -5.15], R_OV_L_VM: [-5.0, -6.2], R_ILIM_VM: [-7.6, -9.4],
  C_RAMP_VM: [-9.2, -9.4], Q_PD_ACCEPT: [-7.9, 9.4], Q_PD_STATUS: [-5.3, 9.5],
  R_PG_BASE: [-7.9, 11.5], R_PG_OFF: [-9.4, 9.3], R_STATUS_BASE: [-5.2, 11.5],
  R_STATUS_OFF: [-3.8, 9.5],
}
function pose(name: string) {
  const [pcbX, pcbY] = powerPoses[name]
  return { name, pcbX, pcbY, layer: "top" as const }
}
function resistor(name: string, resistance: string, from: string, to: string) {
  return <resistor {...pose(name)} resistance={resistance} tolerance="1%" footprint="0402"
    connections={{ pin1: n(from), pin2: n(to) }} />
}
function capacitor(name: string, capacitance: string, from: string) {
  return <capacitor {...pose(name)} capacitance={capacitance} maxVoltageRating={50}
    footprint={capacitance==="4.7nF" ? "0402" : "0603"}
    manufacturerPartNumber={capacitance==="4.7nF" ? "GRM155R71H472KA01D" : undefined}
    connections={{ pin1: n(from), pin2: n("GND") }} />
}
export function InputPowerPath() {
  return <>
    {["MOTOR_VM","UV_PD_BOOT","OV_PD_BOOT","ILIM_PD_BOOT","RAMP_PD_BOOT","CH224_PG_N","PG_BASE","PD_ACCEPTED","STATUS_BASE",
      "UV_LOGIC","OV_LOGIC","ILIM_LOGIC","RAMP_LOGIC","UV_VM","OV_VM","ILIM_VM","RAMP_VM","RAMP_VM_RC","GATED_DP","GATED_DM","DATA_OE_N","DATA_OE_BASE"].map(name =>
      <React.Fragment key={name}><net name={name} isPowerNet={name==="MOTOR_VM"}
        nominalTraceWidth={name==="MOTOR_VM" ? 0.45 : 0.16} /></React.Fragment>)}
    <DataIsolation />
    {resistor("R_RAMP_VM","100","RAMP_VM","RAMP_VM_RC")}
    <SMF16A {...pose("D_VM_CLAMP")} connections={{K:n("MOTOR_VM"), A:n("GND")}} />
    <SmallSignalTransistor pnp {...pose("Q_PD_ACCEPT")} connections={{pin1:n("PG_BASE"),pin2:n("PD_VBUS"),pin3:n("PD_ACCEPTED")}} />
    {resistor("R_PG_BASE","150k","CH224_PG_N","PG_BASE")}
    {resistor("R_PG_OFF","47k","PG_BASE","PD_VBUS")}
    <SmallSignalTransistor {...pose("Q_PD_STATUS")} connections={{pin1:n("STATUS_BASE"),pin2:n("GND"),pin3:n("PD_GOOD")}} />
    {resistor("R_STATUS_BASE","100k","PD_ACCEPTED","STATUS_BASE")}
    {resistor("R_STATUS_OFF","100k","STATUS_BASE","GND")}
    {capacitor("C_LIMIT_IN_LOGIC","100nF","DATA_VBUS")}
    {stages.map(({id,input,output,enableFrom,upper,lower,limit}) =>
      <React.Fragment key={id}>
        <TPS259470ARPWR {...pose("U_LIMIT_"+id)} noConnect={["pin3","pin4","pin10"]} connections={{
          pin1:n("UV_"+id), pin2:n("OV_"+id), pin5:n(input), pin6:n(output),
          pin7:n("RAMP_"+id), pin8:n("GND"), pin9:n("ILIM_"+id),
        }} />
        {resistor("R_UV_H_"+id,upper,enableFrom,"UV_"+id)}
        {resistor("R_UV_L_"+id,lower,"UV_"+id,"GND")}
        {resistor("R_OV_H_"+id,"140k",input,"OV_"+id)}
        {resistor("R_OV_L_"+id,"10k","OV_"+id,"GND")}
        {resistor("R_ILIM_"+id,limit,"ILIM_"+id,"GND")}
        {capacitor("C_RAMP_"+id,id==="VM" ? "22nF" : "4.7nF",id==="VM" ? "RAMP_VM_RC" : "RAMP_"+id)}
      </React.Fragment>)}
  </>
}
