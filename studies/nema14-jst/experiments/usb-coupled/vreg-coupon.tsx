/** Native two-component control only. Does not change the controller or its VREG contract. */
import React from 'react'
import Base from '../usb-zones/candidate'
import componentNames from './component-names.json'
import direct from './vreg-modes.json'
import positive from '../vreg-star/path.json'
import existing from '../loop-check/path.json'
export default function Coupon({mode=process.env.NEMA14_VREG_MODE||'shortest'}:{mode?:string}={}){
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>,n=e.props.name;if(componentNames.includes(n)&&!['U_DRV','C_VREG'].includes(n))return null;if(e.type==='trace'||e.type==='via'||typeof n==='string'&&n.startsWith('V_'))return null;return React.cloneElement(e,{...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})}
 const root:any=visit(Base()),ground=mode==='existing'?existing:(direct as any)[mode];if(!ground)throw Error('Unknown VREG mode');const branch=(p:any)=><trace key={p.name} name={p.name} from={p.from} to={p.to} thickness={p.width_mm} pcbPathRelativeTo={p.anchor} pcbPaths={[p.local_points]}/>
 return React.cloneElement(root,{routingDisabled:true},[root.props.children,branch(positive),branch(ground)])
}
