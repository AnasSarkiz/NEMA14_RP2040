/** Full 415f55c side-entry comparison, only dedicated testpoints and their labels changed. */
import React from 'react'
import Base from '../usb-zones/candidate'
import points from './testpoints.json'
import marks from './marks.json'
const names=new Set(points.map(p=>p.name))
// Pinned Core has no no-paste flag for circle pads. A -radius margin emits no
// paste record, while leaving copper and the exposed solder-mask opening intact.
function bareProbeFootprint(node:any):any{
 if(!React.isValidElement(node))return node
 const e=node as React.ReactElement<any>
 if(e.type==='smtpad'){
  if(e.props.shape!=='circle'||typeof e.props.radius!=='number')throw new Error('Review probe paste suppression for changed pad geometry')
  return React.cloneElement(e,{solderPasteMargin:-e.props.radius})
 }
 return React.cloneElement(e,e.props.children!==undefined?{children:React.Children.map(e.props.children,bareProbeFootprint)}:{})
}
function renderCandidate(legacyProbePaste=false){
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>;return React.cloneElement(e,{...(names.has(e.props.name)?{layer:'bottom',footprint:legacyProbePaste?e.props.footprint:bareProbeFootprint(e.props.footprint)}:{}),...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})}
 const root:any=visit(Base())
 return React.cloneElement(root,{},[root.props.children,...marks.flatMap(m=>m.routes.map((r,i)=><React.Fragment key={m.name+'_'+i}><silkscreenpath layer="bottom" strokeWidth={m.stroke_width_mm} route={r.map(([x,y])=>({x,y}))}/></React.Fragment>))])
}

export default function Candidate(){return renderCandidate(false)}
/** Diagnostic control only; never the default review entry. */
export function BeforeProbePasteControl(){return renderCandidate(true)}
