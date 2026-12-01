/** Separate native representation control; actual screw circle is never reduced. */
import React from 'react'
import {Via,Port} from '@tscircuit/core'
import Base from '../probes-complete/candidate'
import boot from './boot.json'
function bind(v:Via|null){if(!v)return;for(const layer of ['inner1','inner2'] as const){if(v.children.some((p:any)=>p.props?.name===layer))continue;const p=new Port({name:layer,layer});p.registerMatch(v);v.add(p)}}
function renderRound(useCover:boolean){let changed=0
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>
  if(useCover&&e.type==='keepout'&&e.props.shape==='circle'&&e.props.pcbX===-13&&e.props.pcbY===13){changed++;const r=e.props.radius,n=128,h=2*r/n,eps=1e-6;return Array.from({length:n},(_,i)=>{const lo=-r+i*h,hi=-r+(i+1)*h,near=lo<=0&&hi>=0?0:Math.min(Math.abs(lo),Math.abs(hi)),half=Math.sqrt(Math.max(0,r*r-near*near))+eps;return <keepout key={'NW_cover_'+i} shape="rect" pcbX={e.props.pcbX} pcbY={e.props.pcbY+(lo+hi)/2} width={2*half} height={h+2*eps} layers={e.props.layers} allowPlacements={false}/>})}
  return React.cloneElement(e,e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})
 }
 const root:any=visit(Base());if(useCover&&changed!==1)throw new Error('Expected exactly one unchanged-radius NW reserve')
 return React.cloneElement(root,{},[root.props.children,<via key="V_TP_BOOT" {...({ref:bind} as any)} name="V_TP_BOOT" pcbX={boot.via.x} pcbY={boot.via.y} fromLayer="top" toLayer="bottom" outerDiameter={.55} holeDiameter={.3} tented="top_and_bottom_tented" connectsTo="net.BOOT_PAD"/>,...boot.paths.map(p=><trace key={p.name} name={p.name} from={p.from} to={p.to} thickness={.16} pcbPathRelativeTo={p.anchor} pcbPaths={[p.local_points]}/>)])
}

export default function RoundReserveControl(){return renderRound(true)}
export function OriginalReserveControl(){return renderRound(false)}
