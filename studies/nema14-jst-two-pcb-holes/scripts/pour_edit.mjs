import fs from "fs"
import Flatten from "@flatten-js/core"
const {Polygon,point,BooleanOperations:BO}=Flatten
const [,,inPath,outPath,wx0,wy0,wx1,wy1]=process.argv
const W=[+wx0,+wy0,+wx1,+wy1]
const d=JSON.parse(fs.readFileSync(inPath,"utf8"))
const P=d.find(e=>e.type==="pcb_copper_pour")
const gk=P.subcircuit_connectivity_map_key
const sarea=pts=>{let a=0;for(let i=0;i<pts.length;i++){const p=pts[i],q=pts[(i+1)%pts.length];a+=p.x*q.y-q.x*p.y}return a/2}
const orient=(vs,ccw)=>{const a=sarea(vs);return (a>0)===ccw?vs:[...vs].reverse()}
const poly=new Polygon()
poly.addFace(orient(P.brep_shape.outer_ring.vertices,true).map(v=>point(v.x,v.y)))
for(const r of P.brep_shape.inner_rings) poly.addFace(orient(r.vertices,false).map(v=>point(v.x,v.y)))
console.log("input area",poly.area().toFixed(2))
const rect=(x0,y0,x1,y1)=>new Polygon([point(x0,y0),point(x1,y0),point(x1,y1),point(x0,y1)])
const circle=(x,y,r,n=24)=>new Polygon(Array.from({length:n},(_,i)=>point(x+r*Math.cos(2*Math.PI*i/n),y+r*Math.sin(2*Math.PI*i/n))))
const capsule=(x1,y1,x2,y2,r,n=12)=>{const a=Math.atan2(y2-y1,x2-x1);const pts=[];for(let i=0;i<=n;i++){const t=a+Math.PI/2+Math.PI*i/n;pts.push(point(x1+r*Math.cos(t),y1+r*Math.sin(t)))}for(let i=0;i<=n;i++){const t=a-Math.PI/2+Math.PI*i/n;pts.push(point(x2+r*Math.cos(t),y2+r*Math.sin(t)))}return new Polygon(pts)}
const E=15.445
const fill=rect(Math.max(W[0],-E),Math.max(W[1],-E),Math.min(W[2],E),Math.min(W[3],E))
let out=(Math.min(W[2],E)>Math.max(W[0],-E)&&Math.min(W[3],E)>Math.max(W[1],-E))?BO.unify(poly,fill):poly
const inW=(x,y,m=1)=>x>=W[0]-m&&x<=W[2]+m&&y>=W[1]-m&&y<=W[3]+m
const cuts=[]
const portKey={}; for(const e of d) if(e.type==="pcb_port"){const sp=d.find(s=>s.type==="source_port"&&s.source_port_id===e.source_port_id); portKey[e.pcb_port_id]=sp&&sp.subcircuit_connectivity_map_key}
for(const e of d){
  if(e.type==="pcb_via"&&e.subcircuit_connectivity_map_key!==gk&&inW(e.x,e.y)) cuts.push(circle(e.x,e.y,e.outer_diameter/2+0.2))
  if(e.type==="pcb_hole"&&inW(e.x,e.y)) cuts.push(circle(e.x,e.y,e.hole_diameter/2+0.25,32))
  if(e.type==="pcb_plated_hole"&&inW(e.x,e.y)&&portKey[e.pcb_port_id]!==gk){const r=Math.max(e.outer_width||0,e.outer_height||0)/2+0.2; cuts.push(circle(e.x,e.y,r))}
  if(e.type==="pcb_trace"&&e.subcircuit_connectivity_map_key!==gk){const r=e.route;for(let i=0;i<r.length-1;i++){const a=r[i],b=r[i+1];if(a.layer!=="inner1"||b.layer!=="inner1")continue;if(!inW(a.x,a.y)&&!inW(b.x,b.y))continue;cuts.push(capsule(a.x,a.y,b.x,b.y,(a.width||0.16)/2+0.2))}}
}
for(const c of cuts){ try{ out=BO.subtract(out,c) }catch(e){ console.log("cut fail",e.message) } }
// rebuild: outer faces (positive signed area) with holes assigned by containment
const faces=[...out.faces].map(f=>{const pts=[...f.edges].map(e=>({x:e.start.x,y:e.start.y}));return {pts,a:sarea(pts),f}})
console.log("output area",out.area().toFixed(2),"faces",faces.length,"cuts",cuts.length)
const outers=faces.filter(f=>f.a>0), holes=faces.filter(f=>f.a<=0)
const pip=(x,y,pts)=>{let ins=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){const a=pts[i],b=pts[j];if((a.y>y)!==(b.y>y)&&x<(b.x-a.x)*(y-a.y)/(b.y-a.y+1e-15)+a.x)ins=!ins}return ins}
const gndPts=d.filter(e=>(e.type==="pcb_via"&&e.subcircuit_connectivity_map_key===gk)).map(e=>({x:e.x,y:e.y}))
const pours=[]
outers.sort((a,b)=>b.a-a.a)
for(const o of outers){
  const hs=holes.filter(h=>pip(h.pts[0].x,h.pts[0].y,o.pts)&&!outers.some(o2=>o2!==o&&o2.a<o.a&&pip(h.pts[0].x,h.pts[0].y,o2.pts)&&pip(o2.pts[0].x,o2.pts[0].y,o.pts)))
  const inside=(x,y)=>pip(x,y,o.pts)&&!hs.some(h=>pip(x,y,h.pts))
  const anchored=gndPts.some(p=>inside(p.x,p.y))
  console.log("outer area",o.a.toFixed(2),"holes",hs.length,"anchored",anchored)
  if(anchored) pours.push({outer:o.pts,holes:hs.map(h=>h.pts)})
}
const base={...P}
const idx=d.indexOf(P); d.splice(idx,1)
pours.forEach((p,i)=>d.push({...base,pcb_copper_pour_id:i?base.pcb_copper_pour_id+"_island"+i:base.pcb_copper_pour_id,brep_shape:{outer_ring:{vertices:p.outer},inner_rings:p.holes.map(h=>({vertices:h}))}}))
fs.writeFileSync(outPath,JSON.stringify(d))
