/** Full fixed-placement NEMA14 JST comparison. Six probe ties; original board copper unchanged. */
import React from 'react'
import {Via,Port} from '@tscircuit/core'
import Base from '../bottom-brand/candidate'
import paths from './paths.json'
import vias from './vias.json'
import controlPaths from './three-tie-control-paths.json'
import controlVias from './three-tie-control-vias.json'
function bind(v:Via|null){if(!v)return;for(const layer of ['inner1','inner2'] as const){if(v.children.some((p:any)=>p.props?.name===layer))continue;const p=new Port({name:layer,layer});p.registerMatch(v);v.add(p)}}
function renderProbe(paths:any[],vias:Record<string,{x:number,y:number,net:string}>,explicitTent:boolean){const root:any=Base();return React.cloneElement(root,{routingDisabled:true},[root.props.children,...Object.entries(vias).map(([name,v])=><via key={name} {...({ref:bind} as any)} name={name} pcbX={v.x} pcbY={v.y} fromLayer="top" toLayer="bottom" outerDiameter={.55} holeDiameter={.3} {...(explicitTent?{tented:'top_and_bottom_tented' as const}:{})} connectsTo={'net.'+v.net}/>),...paths.map(p=><trace key={p.name} name={p.name} from={p.from} to={p.to} thickness={p.width_mm} pcbPathRelativeTo={p.anchor} pcbPaths={[p.local_points]}/>)])}

export default function ProbeCandidate(){return renderProbe(paths,vias,true)}
export function ThreeTieControl(){return renderProbe(controlPaths,controlVias,false)}
