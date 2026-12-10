import React, { cloneElement } from "react"
import { TYPE_C_31_M_12 } from "./supplier/usb"
import { SM04B_SRSS_TB_LF__SN_ } from "./supplier/jst"
type InterfaceProps = { name:string; pcbX:number; pcbY:number; pcbRotation:number; connections:Record<string,string>; noConnect?:string[] }
export function SideUsb({ drawingShellSlots = false, ...props }: InterfaceProps & { drawingShellSlots?: boolean }){
 const part=TYPE_C_31_M_12({name:props.name,pcbRotation:props.pcbRotation,drawingShellSlots})
 const pinLabels={...part.props.pinLabels,pin1:["EH2","SHELL2"],pin2:["EH1","SHELL1"],pin3:["EH4","SHELL4"],pin4:["EH3","SHELL3"],pin7:["DM2","DN2","B7"],pin9:["DM1","DN1","A7"]}
 return <connector {...part.props} {...props} standard="usb_c" pinLabels={pinLabels} footprint={cloneElement(part.props.footprint,{insertionDirection:"from_y_neg"})}/>
}
export function MotorHeader(props:InterfaceProps){
 const part=SM04B_SRSS_TB_LF__SN_({name:props.name,pcbRotation:props.pcbRotation})
 const pinLabels={pin1:["A_PLUS"],pin2:["A_MINUS"],pin3:["B_PLUS"],pin4:["B_MINUS"],pin5:["MOUNT1"],pin6:["MOUNT2"]}
 return <connector {...part.props} {...props} standard="jst_sh" pinCount={4} pinLabels={pinLabels} footprint={cloneElement(part.props.footprint,{insertionDirection:"from_y_neg"})}/>
}
