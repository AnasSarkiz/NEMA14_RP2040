/** Full NEMA14 JST board; official single-color bottom brand; copper unchanged. */
import React from 'react'
import Base from '../testpoints-bottom/candidate'
import logo from './logo.json'
export default function Candidate(){const root:any=Base();return React.cloneElement(root,{},[root.props.children,...logo.routes.map((route,i)=><React.Fragment key={'tsbrand'+i}><silkscreenpath layer="bottom" strokeWidth={logo.stroke_width_mm} route={route.map(([x,y])=>({x,y}))}/></React.Fragment>)])}
