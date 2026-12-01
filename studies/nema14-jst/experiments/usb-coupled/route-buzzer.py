"""Bounded authored routes for the local placement coupon. Native TSX replay is mandatory.
No aggregate autorouter, no PCB rule change, all existing36 paths are obstacles/preserved.
"""
from pathlib import Path
import sys,json,math,heapq,itertools,importlib.util
import numpy as np,shapely
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
j=resolve_copper_nets(json.load(open(A/'buzzer-coupon.circuit.json')));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={(sc.get(sp[e['source_port_id']]['source_component_id'],''),sp[e['source_port_id']]['name']):e for e in j if e['type']=='pcb_port'};pcs={sc.get(e.get('source_component_id')):e for e in j if e['type']=='pcb_component'};ns={e['name']:e['subcircuit_connectivity_map_key'] for e in j if e['type']=='source_net'};records=[]
for e in j:
 if e['type'] in ['pcb_smtpad','pcb_plated_hole']:
  p=sp[next(v['source_port_id'] for v in ports.values() if v['pcb_port_id']==e['pcb_port_id'])] if e.get('pcb_port_id') else {};records.append((cu.pad_shape(e),e.get('layers',[e.get('layer','top')]),p.get('subcircuit_connectivity_map_key'),e['type']))
 elif e['type']=='pcb_via':records.append((cu.pad_shape(e),e['layers'],e.get('subcircuit_connectivity_map_key'),'pcb_via'))
 elif e['type']=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['layer']==b['layer']:records.append((LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']/2,quad_segs=64),[a['layer']],e.get('subcircuit_connectivity_map_key'),'pcb_trace'))
vias={'V_BUZ_GND_Q':{'x':-3.6,'y':4.6,'net':'GND'},'V_BUZ_GND_C':{'x':-14.8,'y':-4.8,'net':'GND'},'V_BUZ_PWM_MCU':{'x':-1.7,'y':-10.1,'net':'BUZZER_PWM'},'V_BUZ_PWM_R':{'x':-1.0,'y':.5,'net':'BUZZER_PWM'}}
for v in vias.values():records.append((Point(v['x'],v['y']).buffer(.275,quad_segs=64),['top','inner1','inner2','bottom'],ns[v['net']],'pcb_via'))
def terminal(selector):
 n,label=selector[1:].split(' > .')
 if n in vias:return [vias[n]['x'],vias[n]['y']],ns[vias[n]['net']],(n,0)
 hits=[e for (name,pin),e in ports.items() if name==n and (pin==label or label in sp[e['source_port_id']].get('port_hints',[]))];assert len(hits)==1,selector;p=hits[0];return [p['x'],p['y']],sp[p['source_port_id']]['subcircuit_connectivity_map_key'],(n,pcs[n]['rotation'])
routes=[('BUZ_FLYBACK_SUPPLY','.D_BUZZER > .cathode','.BZ1 > ._POS','top',.45),('BUZ_FLYBACK_SINK','.BZ1 > ._NEG','.D_BUZZER > .anode','top',.45),('BUZ_SWITCH_DRAIN','.BZ1 > ._NEG','.Q_BUZZER > .D','top',.45),('BUZ_SWITCH_SUPPLY','.C_BUZZER > .pin1','.BZ1 > ._POS','top',.45),('BUZ_SWITCH_RETURN__0','.Q_BUZZER > .S','.V_BUZ_GND_Q > .top','top',.45),('BUZ_SWITCH_RETURN__1','.V_BUZ_GND_Q > .inner2','.V_BUZ_GND_C > .inner2','inner2',.45),('BUZ_SWITCH_RETURN__2','.V_BUZ_GND_C > .top','.C_BUZZER > .pin2','top',.45),('BUZ_GATE_SERIES','.R_BUZZER_GATE > .pin2','.Q_BUZZER > .G','top',.16),('BUZ_GATE_PULLDOWN','.R_BUZZER_PD > .pin1','.Q_BUZZER > .G','top',.16),('BUZ_PULLDOWN_GND','.R_BUZZER_PD > .pin2','.V_BUZ_GND_Q > .top','top',.16),('BUZ_PWM_ESCAPE','.U_MCU > .GPIO16','.V_BUZ_PWM_MCU > .top','top',.16),('BUZ_PWM_INNER','.V_BUZ_PWM_MCU > .inner2','.V_BUZ_PWM_R > .inner2','inner2',.16),('BUZ_PWM_GATE','.V_BUZ_PWM_R > .top','.R_BUZZER_GATE > .pin1','top',.16)]
def canonical(selector):
 n,label=selector[1:].split(' > .')
 if n in vias:return selector
 hits=[e for (name,pin),e in ports.items() if name==n and (pin==label or label in sp[e['source_port_id']].get('port_hints',[]))];assert len(hits)==1,selector
 return '.'+n+' > .'+sp[hits[0]['source_port_id']]['name']
routes=[(name,canonical(fr),canonical(to),layer,width) for name,fr,to,layer,width in routes]
step=.05;xs=np.arange(-17.2,.050001,step);ys=np.arange(-11.0,9.700001,step);xx,yy=np.meshgrid(xs,ys);points=shapely.points(xx.ravel(),yy.ravel());W=len(xs);H=len(ys);directions=[(a,b,math.hypot(a,b)) for a in [-1,0,1] for b in [-1,0,1] if a or b];output=[]
def index(p):return (int(round((p[0]-xs[0])/step)),int(round((p[1]-ys[0])/step)))
def xy(p):return [float(xs[p[0]]),float(ys[p[1]])]
for name,fr,to,layer,width in routes:
 start,net,anchor=terminal(fr);end,net2,_=terminal(to);assert net==net2,name;prefix=[start]
 if width<.30:
  if fr[1:].split(' > .')[0] in vias:start=[start[0]-.2,start[1]];prefix=[start]
  if to[1:].split(' > .')[0] in vias:end=[end[0]-.2,end[1]]
 if name=='BUZ_PWM_INNER':start=[-1.9,-10.1];end=[-1.2,.5];prefix=[start]
 if name=='BUZ_PWM_GATE':start=[-1.2,.5];prefix=[start]
 margin=.18 if name.startswith('BUZ_PWM') else .26;shapes=[g.buffer(width/2+margin,quad_segs=32) for g,ls,key,kind in records if layer in ls and key!=net];shapes +=[box(e['center']['x']-e['radius'],e['center']['y']-e['radius'],e['center']['x']+e['radius'],e['center']['y']+e['radius']).buffer(width/2+.16) for e in j if e['type']=='pcb_keepout' and layer in e['layers']];obs=unary_union(shapes);safe=(~shapely.intersects(obs,points)).reshape((H,W));safe &= (xx>=-17.25+width/2)&(xx<=17.25-width/2)&(yy>=-17.25+width/2)&(yy<=17.25-width/2);a=index(start);b=index(end)
 if name=='BUZ_PWM_ESCAPE':
  mcu=next(e for e in j if e['type']=='pcb_smtpad' and e.get('pcb_port_id')==ports['U_MCU','GPIO16']['pcb_port_id']);cpads=[e for e in j if e['type']=='pcb_smtpad' and any(v['pcb_port_id']==e['pcb_port_id'] for (n,k),v in ports.items() if n=='C_IO22')];top=cu.pad_shape(mcu).bounds[1];bottom=max(cu.pad_shape(e).bounds[3] for e in cpads);channel=(top+bottom)/2;compressed=[start,[start[0],channel],[-2.5,channel],[-1.9,-10.1]];found=True
 else:
  compressed=None
 assert 0<=a[0]<W and 0<=a[1]<H and 0<=b[0]<W and 0<=b[1]<H,(name,a,b);assert compressed is not None or safe[a[1],a[0]] and safe[b[1],b[0]],(name,'blocked terminal');q=[(0,0,a)];dist={a:0};parents={};visited=set();found=False
 while q and compressed is None:
  _,g,p=heapq.heappop(q)
  if p in visited:continue
  visited.add(p)
  if p==b:found=True;break
  for dx,dy,cost in directions:
   z=(p[0]+dx,p[1]+dy)
   if not(0<=z[0]<W and 0<=z[1]<H) or not safe[z[1],z[0]]:continue
   if dx and dy and (not safe[p[1],z[0]] or not safe[z[1],p[0]]):continue
   ng=g+cost
   if ng<dist.get(z,math.inf):dist[z]=ng;parents[z]=p;heapq.heappush(q,(ng+math.hypot(z[0]-b[0],z[1]-b[1]),ng,z))
 if compressed is not None:pass
 elif not found:raise RuntimeError('No local route '+name)
 if compressed is None:
  path=[b]
  while path[-1]!=a:path.append(parents[path[-1]])
  path=list(reversed(path));world=prefix+[xy(p) for p in path]+[end];compressed=[]
  for p in world:
   if compressed and math.dist(p,compressed[-1])<1e-8:continue
   if len(compressed)>=2:
    u,v=compressed[-2:];cross=(v[0]-u[0])*(p[1]-v[1])-(v[1]-u[1])*(p[0]-v[0])
    if abs(cross)<1e-8:compressed[-1]=p;continue
   compressed.append(p)
 geom=LineString(compressed).buffer(width/2,quad_segs=128);actualgap=min((geom.distance(g) for g,ls,key,kind in records if layer in ls and key!=net),default=99);
 if actualgap<.15-1e-6:
  detail={'name':name,'points':compressed,'source_net':net,'offending':[(kind,key,list(g.bounds),geom.distance(g)) for g,ls,key,kind in records if layer in ls and key!=net and geom.distance(g)<.15]};(A/'route-blocker.json').write_text(json.dumps(detail,indent=2)+'\n');raise RuntimeError(json.dumps(detail))
 n,rot=anchor;origin=[vias[n][k] for k in ['x','y']] if n in vias else [pcs[n]['display_offset_x'],pcs[n]['display_offset_y']];angle=-math.radians(rot);local=[]
 for p in compressed:
  dx=p[0]-origin[0];dy=p[1]-origin[1];local.append({'x':dx*math.cos(angle)-dy*math.sin(angle),'y':dx*math.sin(angle)+dy*math.cos(angle),'layer':layer})
 row={'name':name,'from':fr,'to':to,'anchor':fr,'width_mm':width,'local_points':local,'world_points_mm':compressed,'wire_mm':LineString(compressed).length,'minimum_foreign_copper_gap_mm':actualgap,'net':net,'anchor_component_origin_mm':origin};output.append(row);records.append((geom,[layer],net,'pcb_trace'));print(name,row['wire_mm'],actualgap,flush=True)
(R/'experiments/usb-coupled/buzzer-paths.json').write_text(json.dumps(output,indent=2)+'\n');(R/'experiments/usb-coupled/buzzer-vias.json').write_text(json.dumps(vias,indent=2)+'\n');(A/'authored-route-plan.json').write_text(json.dumps({'paths':output,'vias':vias,'local_coupon_only':True,'native_validation_required':True},indent=2)+'\n')
