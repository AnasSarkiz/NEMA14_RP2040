import React from "react"
import { SmallSignalTransistor } from "./sot523"

// TI RSE0010, native Y up. Trial bounding lands enclose KiCad's rounded pads.
// Channel 1 connects only when raw DATA VBUS supplies base drive.
// With a missing DATA cable the OE pull-up follows the switch's own supply.
export function DataIsolation() {
  return <>
    <chip name="U_DATA_GATE" manufacturerPartNumber="TS3USB221ARSER" pcbX={7.4} pcbY={9.0}
      pinLabels={{ pin1:"D1P",pin2:"D1M",pin3:"D2P",pin4:"D2M",pin5:"GND",
        pin6:"OE_N",pin7:"DM",pin8:"DP",pin9:"SEL",pin10:"VCC" }}
      noConnect={["pin3","pin4"]} connections={{
        pin1:"net.GATED_DP",pin2:"net.GATED_DM",pin5:"net.GND",pin6:"net.DATA_OE_N",
        pin7:"net.USB_DM",pin8:"net.USB_DP",pin9:"net.GND",pin10:"net.V3V3" }}
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX={-0.675} pcbY={0.75} width={0.55} height={0.25} shape="rect" />
        <smtpad portHints={["pin2"]} pcbX={-0.675} pcbY={0.25} width={0.55} height={0.2} shape="rect" />
        <smtpad portHints={["pin3"]} pcbX={-0.675} pcbY={-0.25} width={0.55} height={0.2} shape="rect" />
        <smtpad portHints={["pin4"]} pcbX={-0.675} pcbY={-0.75} width={0.55} height={0.25} shape="rect" />
        <smtpad portHints={["pin5"]} pcbX={0} pcbY={-0.9} width={0.3} height={0.6} shape="rect" />
        <smtpad portHints={["pin6"]} pcbX={0.675} pcbY={-0.75} width={0.55} height={0.25} shape="rect" />
        <smtpad portHints={["pin7"]} pcbX={0.675} pcbY={-0.25} width={0.55} height={0.2} shape="rect" />
        <smtpad portHints={["pin8"]} pcbX={0.675} pcbY={0.25} width={0.55} height={0.2} shape="rect" />
        <smtpad portHints={["pin9"]} pcbX={0.675} pcbY={0.75} width={0.55} height={0.25} shape="rect" />
        <smtpad portHints={["pin10"]} pcbX={0} pcbY={0.9} width={0.3} height={0.6} shape="rect" />
        <courtyardoutline outline={[{x:-1.2,y:-1.45},{x:1.2,y:-1.45},{x:1.2,y:1.45},{x:-1.2,y:1.45},{x:-1.2,y:-1.45}]} />
      </footprint>} />
    <SmallSignalTransistor name="Q_DATA_OE" pcbX={5} pcbY={7.5}
      connections={{pin1:"net.DATA_OE_BASE",pin2:"net.GND",pin3:"net.DATA_OE_N"}} />
    <resistor name="R_DATA_OE" resistance="10k" footprint="0402" pcbX={4} pcbY={6}
      connections={{pin1:"net.V3V3",pin2:"net.DATA_OE_N"}} />
    <resistor name="R_DATA_BASE" resistance="33k" footprint="0402" pcbX={6} pcbY={6}
      connections={{pin1:"net.DATA_VBUS",pin2:"net.DATA_OE_BASE"}} />
    <resistor name="R_DATA_BASE_OFF" resistance="10k" footprint="0402" pcbX={6} pcbY={5}
      connections={{pin1:"net.DATA_OE_BASE",pin2:"net.GND"}} />
    <resistor name="R_DATA_BLEED" resistance="4.7k" footprint="0402" pcbX={5} pcbY={5}
      connections={{pin1:"net.DATA_VBUS",pin2:"net.GND"}} />
    <capacitor name="C_DATA_GATE" capacitance="100nF" footprint="0402" pcbX={7.5} pcbY={7.25}
      connections={{pin1:"net.V3V3",pin2:"net.GND"}} />
  </>
}
