import {lineAlphabet} from '@tscircuit/alphabet'
import {writeFileSync} from 'node:fs'
import points from './testpoints.json'
const size=.6,advance=.7,stroke=.15
const marks=points.map(p=>{const routes:number[][][]=[];const width=(p.label.length-1)*advance+size;for(let i=0;i<p.label.length;i++){for(const line of (lineAlphabet as any)[p.label[i]]){const a=[p.mark_center[0]-(i*advance+line.x1*size-width/2),p.mark_center[1]-(line.y1-.5)*size],b=[p.mark_center[0]-(i*advance+line.x2*size-width/2),p.mark_center[1]-(line.y2-.5)*size];const last=routes.at(-1);if(last&&Math.hypot(last.at(-1)![0]-a[0],last.at(-1)![1]-a[1])<1e-10)last.push(b);else routes.push([a,b])}}return {...p,layer:'bottom',stroke_width_mm:stroke,viewed_from_bottom_reads_normally:true,routes}})
writeFileSync('experiments/testpoints-bottom/marks.json',JSON.stringify(marks,null,2)+'\n')
