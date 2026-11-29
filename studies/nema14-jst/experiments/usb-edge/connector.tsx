/** Horizontal C165948 study adapter. Imported land geometry/CAD remain unchanged. */
import React from 'react'
import {TYPE_C_31_M_12} from '../../imports/supplier/TYPE_C_31_M_12/TYPE_C_31_M_12'
const source:any=TYPE_C_31_M_12({name:'USB'} as any)
const labels={...source.props.pinLabels,pin7:['DM2','DN2','B7'],pin9:['DM1','DN1','A7']}
export function SideUsb(props:any){const source:any=TYPE_C_31_M_12({name:props.name,pcbRotation:props.pcbRotation} as any);const connections={...props.connections};for(const n of ['GND3','GND4','VBUS3','VBUS4'])delete connections[n];return <connector {...source.props} {...props} standard="usb_c" pinLabels={labels} connections={connections} footprint={React.cloneElement(source.props.footprint,{insertionDirection:'from_y_neg'})}/>}
