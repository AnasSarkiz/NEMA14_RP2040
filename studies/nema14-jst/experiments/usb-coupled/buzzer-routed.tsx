/** Local routed coupon only. The full controller source and draft baseline remain unchanged. */
import React from 'react'
import {Via,Port} from '@tscircuit/core'
import Base from './buzzer-coupon'
import paths from './buzzer-paths.json'
import vias from './buzzer-vias.json'
function bind(v:Via|null){if(!v)return;for(const layer of ['inner1','inner2'] as const){if(v.children.some((p:any)=>p.props?.name===layer))continue;const p=new Port({name:layer,layer});p.registerMatch(v);v.add(p)}}
export default function Coupon({full=false}:{full?:boolean}={}){const root:any=Base({full});return React.cloneElement(root,{routingDisabled:true},[root.props.children,...Object.entries(vias).map(([name,v])=><via key={name} {...({ref:bind} as any)} name={name} pcbX={v.x} pcbY={v.y} fromLayer="top" toLayer="bottom" outerDiameter={.55} holeDiameter={.3} connectsTo={'net.'+v.net}/>),...paths.map(p=><trace key={p.name} name={p.name} from={p.from} to={p.to} thickness={p.width_mm} pcbPathRelativeTo={p.anchor} pcbPaths={[p.local_points]}/>)])}
