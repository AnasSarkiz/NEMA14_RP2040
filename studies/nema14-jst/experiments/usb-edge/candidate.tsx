/** Placement-only sideways USB comparison. No accepted source or original copper is edited. */
import React from 'react'
import Base from '../vreg-star/candidate'
import {SideUsb} from './connector'
export type Mode='baseline'|'flush'|'outward049'|'datum'
const y={flush:12.149971099999949,outward049:12.639971099999949,datum:12.6155672}
export default function Candidate({mode='datum'}:{mode?:Mode}={}){
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>,name=e.props.name;if(mode!=='baseline'&&(name==='J_PD'||name==='J_DATA')){const p={...e.props,pcbX:name==='J_PD'?.15:-4.55,pcbY:name==='J_PD'?y[mode]:-y[mode],pcbRotation:name==='J_PD'?180:0};delete p.children;return <SideUsb {...p}/>};return React.cloneElement(e,{...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})}
 return visit(Base({copper:false,vreg:false,routingDisabled:true}))
}
