import * as A from "@tscircuit/capacity-autorouter"
import fs from "fs"
const srj=JSON.parse(fs.readFileSync(process.argv[2],"utf8"))
const outPath=process.argv[3]
const order=(process.argv[4]||"").split(",").filter(Boolean)
const perMs=+(process.argv[5]||150000), M=+(process.argv[6]||3)
const PIPES=(process.argv[7]||'AutoroutingPipelineSolver').split(',')
let conns=srj.connections
if(order.length) conns=order.map(n=>conns.find(c=>c.name===n)).filter(Boolean).concat(conns.filter(c=>!order.includes(c.name)))
const done=fs.existsSync(outPath)?JSON.parse(fs.readFileSync(outPath,"utf8")):{}
const extraObs=[]
const segObs=(t)=>{const o=[];const r=t.route.filter(p=>typeof p.x==='number'&&typeof p.y==='number'&&(p.route_type==='wire'||p.route_type==='via'));for(let i=0;i<r.length-1;i++){const a=r[i],b=r[i+1];
  if(a.route_type==="via"||b.route_type==="via") continue
  if(a.layer!==b.layer) { o.push({type:"rect",shape:"circle",layers:["top","inner1","inner2","bottom"],center:{x:b.x,y:b.y},width:0.6,height:0.6,connectedTo:[t.__net]}); continue }
  const L=Math.hypot(b.x-a.x,b.y-a.y), n=Math.max(1,Math.ceil(L/0.08)), w=a.width||0.16
  for(let j=0;j<n;j++){const ax=a.x+(b.x-a.x)*j/n, ay=a.y+(b.y-a.y)*j/n, bx=a.x+(b.x-a.x)*(j+1)/n, by=a.y+(b.y-a.y)*(j+1)/n
   o.push({type:"rect",layers:[a.layer],center:{x:(ax+bx)/2,y:(ay+by)/2},width:Math.abs(bx-ax)+w,height:Math.abs(by-ay)+w,connectedTo:[t.__net]})}}
  for(const p of r) if(p.route_type==="via") o.push({type:"rect",shape:"circle",layers:["top","inner1","inner2","bottom"],center:{x:p.x,y:p.y},width:p.via_diameter||0.6,height:p.via_diameter||0.6,connectedTo:[t.__net]})
  return o}
for(const k in done) for(const t of done[k]) extraObs.push(...segObs(t))
const base=n=>n.split('~')[0]
for(const c of conns){
  if(done[base(c.name)]) continue
  const xs=c.pointsToConnect.map(p=>p.x), ys=c.pointsToConnect.map(p=>p.y)
  const b={minX:Math.max(-15.7,Math.min(...xs)-M),maxX:Math.min(15.7,Math.max(...xs)+M),minY:Math.max(-15.7,Math.min(...ys)-M),maxY:Math.min(15.7,Math.max(...ys)+M)}
  const inb=o=>!(o.center.x+o.width/2<b.minX-0.5||o.center.x-o.width/2>b.maxX+0.5||o.center.y+o.height/2<b.minY-0.5||o.center.y-o.height/2>b.maxY+0.5)
  const obs=srj.obstacles.concat(extraObs).filter(inb)
  const sub={...srj,bounds:b,obstacles:obs,connections:[c]}; delete sub.outline
  let s=null,t0=Date.now(),okp=null
  for(const P of PIPES){
    s=new A[P](sub); t0=Date.now()
    try{ while(!s.solved&&!s.failed&&Date.now()-t0<perMs) s.step() }catch(e){ console.log(c.name,P,"THROW",e.message.slice(0,100)); continue }
    if(s.solved){okp=P;break}
    console.log(c.name,P,"NOT SOLVED",s.failed?String(s.error).slice(0,80):"timeout",Date.now()-t0,"ms obs",obs.length)
  }
  if(!okp) continue
  const tr=(s.getOutputSimpleRouteJson().traces||[]).map(t=>({...t,__net:c.netConnectionName,__conn:c.name}))
  const viaOK=(p)=>srj.obstacles.some(o=>o.shape==='circle'&&o.layers.length===4&&o.connectedTo.includes(c.netConnectionName)&&Math.hypot(o.center.x-p.start.x,o.center.y-p.start.y)<=o.width/2)
  if(tr.some(t=>t.route.some(p=>p.route_type==='through_obstacle'&&p.from_layer!==p.to_layer&&!viaOK(p)))){ console.log(c.name,'REJECT layer change through obstacle'); continue }
  done[base(c.name)]=tr; for(const t of tr) extraObs.push(...segObs(t))
  fs.writeFileSync(outPath,JSON.stringify(done))
  console.log(c.name,"OK",okp,Date.now()-t0,"ms traces",tr.length,"obs",obs.length)
}
