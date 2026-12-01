/** Isolated staged-placement comparison. Not promoted to accepted controller. */
import React from 'react'
import Base from '../loop-check/candidate'
import {SideUsb} from '../usb-edge/connector'
import poses from './corrected-poses.json'
export default function Candidate(){
 function visit(node:any):any{
  if(!React.isValidElement(node))return node
  const e=node as React.ReactElement<any>,n=e.props.name,q=(poses as Record<string,number[]>)[n]
  // Only the displaced buzzer paths and their two vias are removed deliberately.
  // Fixed driver/Kelvin/CP/VREG geometry remains exact and must be checked against new parts.
  if(typeof n==='string'&&(n.startsWith('BUZ_')||n.startsWith('V_BUZ_')))return null
  const props={...e.props,...(q?{pcbX:q[0],pcbY:q[1],pcbRotation:q[2]}:{})}
  if(n==='J_PD'||n==='J_DATA'){delete props.children;return <SideUsb {...props}/>}
  return React.cloneElement(e,{...(q?{pcbX:q[0],pcbY:q[1],pcbRotation:q[2]}:{}),...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})
 }
 return visit(Base())
}
