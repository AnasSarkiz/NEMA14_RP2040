/** Explicit local coupon, not a complete controller: other support parts intentionally unplaced. */
import React from 'react'
import Base from '../usb-zones/candidate'
import componentNames from './component-names.json'
import keep from './keep-components.json'
import poses from './manual-poses.json'
export default function Coupon({full=false}:{full?:boolean}={}){
 function visit(node:any):any{if(!React.isValidElement(node))return node;const e=node as React.ReactElement<any>,n=e.props.name;if(!full&&componentNames.includes(n)&&!keep.includes(n))return null;const q=(poses as Record<string,number[]>)[n];return React.cloneElement(e,{...(q?{pcbX:q[0],pcbY:q[1],pcbRotation:q[2]}:{}),...(e.props.children!==undefined?{children:React.Children.map(e.props.children,visit)}:{})})}
 return visit(Base())
}
