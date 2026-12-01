/** Separate copper-bearing USB study. Existing accepted source and original boards remain untouched. */
import React from 'react'
import Base from '../loop-check/candidate'
import {SideUsb} from '../usb-edge/connector'
export default function Candidate(){
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>,n=e.props.name;if(n==='J_PD'||n==='J_DATA'){const props={...e.props,pcbX:n==='J_PD'?.15:-4.55,pcbY:n==='J_PD'?12.6155672:-12.6155672,pcbRotation:n==='J_PD'?180:0};delete props.children;return <SideUsb {...props}/>};return React.cloneElement(e,{...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})}
 return visit(Base())
}
