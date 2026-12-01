"""Bounded real-pad escapes and native-authored bottom test branches; no aggregate router."""
from pathlib import Path
import json,sys,math,heapq,itertools,importlib.util,time
import numpy as np,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-23';sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
j=resolve_copper_nets(json.load(open(R/'artifacts/iteration-21/candidate.circuit.json')));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={(sc.get(sp[e['source_port_id']]['source_component_id']),sp[e['source_port_id']]['name']):e for e in j if e['type']=='pcb_port'};pcs={sc.get(e.get('source_component_id')):e for e in j if e['type']=='pcb_component'};pads={e['pcb_port_id']:e for e in j if e['type']=='pcb_smtpad'};ns={e['name']:e['subcircuit_connectivity_map_key'] for e in j if e['type']=='source_net'};oldvias=json.load(open(R/'experiments/original-process/vias.json'));records=[];newvias={};paths=[];results=[];T=time.monotonic()
for e in j:
 typ=e['type']
 if typ in ['pcb_smtpad','pcb_plated_hole','pcb_via']:
  records.append({'id':e[typ+'_id'],'g':cu.pad_shape(e),'layers':e.get('layers',[e.get('layer','top')]),'new':False})
 elif typ=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['layer']==b['layer']:records.append({'id':e['pcb_trace_id'],'g':LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(max(a['width'],b['width'])*.6,quad_segs=32),'layers':[a['layer']],'new':False})
allcu=unary_union([r['g'] for r in records]);courts=unary_union([Polygon([(q['x'],q['y']) for q in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline']);# A via is not an assembled component: use actual supplier-body projection, not assembly-only courtyard inflation.
actual_bodies=json.load(open(A/'body-projections.json'))['models'];reserved_pcs={e['pcb_component_id'] for e in j if e['type']=='pcb_component' and (e['layer']=='bottom' or e.get('do_not_place'))};courts=unary_union([Polygon(m['projection']) for m in actual_bodies]+[Polygon([(q['x'],q['y']) for q in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['pcb_component_id'] in reserved_pcs]);holes=unary_union([cu.pad_shape(e,True) for e in j if e['type'] in ['pcb_hole','pcb_plated_hole','pcb_via']]);squares=unary_union([box(e['center']['x']-e['radius'],e['center']['y']-e['radius'],e['center']['x']+e['radius'],e['center']['y']+e['radius']) for e in j if e['type']=='pcb_keepout']);markings=unary_union([LineString(r).buffer(m['stroke_width_mm']/2,quad_segs=32) for m in json.load(open(R/'experiments/testpoints-bottom/marks.json')) for r in m['routes']])
def terminal(ref):
 n,p=ref[1:].split(' > .')
 if n in newvias or n in oldvias:
  v=(newvias|oldvias)[n];return [v['x'],v['y']],('new:'+n if n in newvias else next(e['pcb_via_id'] for e in j if e['type']=='pcb_via' and math.dist([e['x'],e['y']],[v['x'],v['y']])<1e-8))
 q=ports[n,p];return [q['x'],q['y']],pads[q['pcb_port_id']]['pcb_smtpad_id']
def obstacles(layer,width,allowed):
 g=[r['g'] for r in records if layer in r['layers'] and r['id'] not in allowed]
 if layer=='bottom':g.append(markings)
 return unary_union(g).buffer(width*.6+.15,quad_segs=32).union(squares.buffer(width*.6+.15,join_style=2))
def route(start,end,layer,width,allowed,local=False):
 obs=obstacles(layer,width,allowed);step=.05
 if local:x0=max(-17.2,min(start[0],end[0])-1.5);x1=min(17.2,max(start[0],end[0])+1.5);y0=max(-17.2,min(start[1],end[1])-1.5);y1=min(17.2,max(start[1],end[1])+1.5)
 else:x0=y0=-17.2;x1=y1=17.2
 xs=np.arange(math.floor(x0/step)*step,x1+step/2,step);ys=np.arange(math.floor(y0/step)*step,y1+step/2,step);xx,yy=np.meshgrid(xs,ys);safe=(~shapely.intersects(obs,shapely.points(xx.ravel(),yy.ravel()))).reshape(xx.shape);safe&=(xx>=-17.25+width*.6)&(xx<=17.25-width*.6)&(yy>=-17.25+width*.6)&(yy<=17.25-width*.6);W=len(xs);H=len(ys)
 def xy(p):return [float(xs[p[0]]),float(ys[p[1]])]
 def index(p):
  cx,cy=int(round((p[0]-xs[0])/step)),int(round((p[1]-ys[0])/step));candidates=[]
  for a in range(cx-3,cx+4):
   for b in range(cy-3,cy+4):
    if 0<=a<W and 0<=b<H and safe[b,a] and not LineString([p,xy((a,b))]).intersects(obs):candidates.append((math.dist(p,xy((a,b))),(a,b)))
  return min(candidates)[1] if candidates else None
 a,b=index(start),index(end)
 if a is None or b is None:return None,{'blocked_endpoint':'start' if a is None else 'end','expanded_obstacle_distance_mm':Point(start if a is None else end).distance(obs)}
 q=[(0,0,a)];d={a:0};par={};visited=set();found=False
 while q and len(visited)<160000:
  _,cost,p=heapq.heappop(q)
  if p in visited:continue
  visited.add(p)
  if p==b:found=True;break
  for dx,dy in [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]:
   z=(p[0]+dx,p[1]+dy)
   if not(0<=z[0]<W and 0<=z[1]<H) or not safe[z[1],z[0]]:continue
   if dx and dy and(not safe[p[1],z[0]] or not safe[z[1],p[0]]):continue
   nc=cost+math.hypot(dx,dy)
   if nc<d.get(z,math.inf):d[z]=nc;par[z]=p;heapq.heappush(q,(nc+math.hypot(z[0]-b[0],z[1]-b[1]),nc,z))
 if not found:return None,{'blocked_or_budget':True,'visited':len(visited)}
 p=b;chain=[p]
 while p!=a:p=par[p];chain.append(p)
 world=[start]+[xy(p) for p in reversed(chain)]+[end];out=[]
 for p in world:
  if out and math.dist(out[-1],p)<1e-8:continue
  if len(out)>1:
   u,v=out[-2:]
   if abs((v[0]-u[0])*(p[1]-v[1])-(v[1]-u[1])*(p[0]-v[0]))<1e-9:out.pop()
  out.append(p)
 assert not LineString(out).intersects(obs),'Compressed route entered stressed obstacle'
 return out,{'visited':len(visited),'wire_mm':LineString(out).length}
def save(name,fr,to,anchor,width,layer,world):
 n=anchor[1:].split(' > .')[0];origin=[pcs[n]['display_offset_x'],pcs[n]['display_offset_y']];angle=-math.radians(pcs[n]['rotation']);local=[]
 for x,y in world:
  dx,dy=x-origin[0],y-origin[1];local.append({'x':dx*math.cos(angle)-dy*math.sin(angle),'y':dx*math.sin(angle)+dy*math.cos(angle),'layer':layer})
 paths.append({'name':name,'from':fr,'to':to,'anchor':anchor,'width_mm':width,'local_points':local,'world_points_mm':world,'wire_mm':LineString(world).length});records.append({'id':name,'g':LineString(world).buffer(width*.6,quad_segs=32),'layers':[layer],'new':True})
