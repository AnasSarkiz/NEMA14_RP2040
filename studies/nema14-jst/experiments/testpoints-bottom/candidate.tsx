/** Full 415f55c side-entry comparison, only dedicated testpoints and their labels changed. */
import React from 'react'
import Base from '../usb-zones/candidate'
import points from './testpoints.json'
import marks from './marks.json'
const names=new Set(points.map(p=>p.name))
export default function Candidate(){
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>;return React.cloneElement(e,{...(names.has(e.props.name)?{layer:'bottom'}:{}),...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})}
 const root:any=visit(Base())
 return React.cloneElement(root,{},[root.props.children,...marks.flatMap(m=>m.routes.map((r,i)=><React.Fragment key={m.name+'_'+i}><silkscreenpath layer="bottom" strokeWidth={m.stroke_width_mm} route={r.map(([x,y])=>({x,y}))}/></React.Fragment>))])
}
