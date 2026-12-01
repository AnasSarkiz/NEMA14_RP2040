"""Official square mark → single-color native silk strokes; no bitmap/CAM image dependency."""
from pathlib import Path
import json,math,hashlib,sys,importlib.util,xml.etree.ElementTree as ET
from svgpathtools import parse_path
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.affinity import affine_transform,translate
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-21';root=ET.parse(Path(__file__).with_name('official-icon.svg')).getroot();d=root.find('{*}path').attrib['d'];glyph=[]
for part in parse_path(d).continuous_subpaths():
 pts=[]
 for seg in part:
  n=max(2,math.ceil(seg.length()/.35));pts += [(seg.point(i/n).real,seg.point(i/n).imag) for i in range(n)]
 glyph.append(Polygon(pts))
size=4.2;scale=size/460;stroke=.15;pitch=.06
outer=box(94,94,366,366).buffer(94,quad_segs=192)
circle=root.find('{*}circle').attrib;dot=Point(float(circle['cx']),float(circle['cy'])).buffer(float(circle['r']),quad_segs=192)
shape=outer.difference(unary_union(glyph+[dot]));shape=affine_transform(shape,[-scale,0,0,-scale,230*scale,230*scale]);core=shape.buffer(-stroke/2,quad_segs=128);lines=[]
for p in ([core] if core.geom_type=='Polygon' else core.geoms):
 lines.append(list(p.exterior.coords));lines += [list(r.coords) for r in p.interiors]
y=-size/2
while y<=size/2:
 g=LineString([[-size,y],[size,y]]).intersection(core)
 for line in ([g] if g.geom_type=='LineString' else getattr(g,'geoms',[])):
  if line.geom_type=='LineString' and line.length>1e-9:lines.append(list(line.coords))
 y+=pitch
# Node the hatch and contour graph, then walk each edge twice. This merges
# contiguous native strokes without introducing any connecting ink across holes.
from shapely import set_precision
from collections import defaultdict
network=unary_union([set_precision(LineString(r),1e-7) for r in lines]);edges=[];adj=defaultdict(list)
for g in getattr(network,'geoms',[network]):
 if g.geom_type!='LineString':continue
 coords=list(g.coords)
 for aa,bb in zip(coords,coords[1:]):
  a,b=tuple(aa),tuple(bb)
  if a==b:continue
  i=len(edges);edges.append((a,b));adj[a].append((i,b));adj[b].append((i,a))
used=set();walks=[]
for seed in adj:
 if all(i in used for i,_ in adj[seed]):continue
 walk=[seed];stack=[(seed,iter(adj[seed]))]
 while stack:
  p,it=stack[-1]
  try:i,q=next(it)
  except StopIteration:
   stack.pop()
   if stack:walk.append(stack[-1][0])
   continue
  if i in used:continue
  used.add(i);walk.append(q);stack.append((q,iter(adj[q])))
 walks.append(list(LineString(walk).simplify(.0005).coords))
assert len(used)==len(edges)
lines=walks
ink=unary_union([LineString(r).buffer(stroke/2,quad_segs=64) for r in lines]);assert ink.symmetric_difference(shape).area/shape.area<.02
j=json.load(open(R/'artifacts/iteration-20/candidate.circuit.json'));sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
ob=[];oldink=[];encoder=[]
for e in j:
 t=e['type']
 if t in ['pcb_smtpad','pcb_plated_hole','pcb_via'] and 'bottom' in e.get('layers',[e.get('layer')]):ob.append(cu.pad_shape(e))
 elif t=='pcb_trace':
  for a,b in zip(e['route'],e['route'][1:]):
   if a['layer']==b['layer']=='bottom':ob.append(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(max(a['width'],b['width'])/2,quad_segs=64))
 elif t=='pcb_silkscreen_path' and e.get('layer')=='bottom':oldink.append(LineString([(p['x'],p['y']) for p in e['route']]).buffer(e['stroke_width']/2,quad_segs=64))
 elif t=='pcb_courtyard_outline' and e.get('layer')=='bottom':encoder.append(Polygon([(p['x'],p['y']) for p in e['outline']]))
drills=unary_union([cu.pad_shape(e,True) for e in j if e['type'] in ['pcb_hole','pcb_plated_hole','pcb_via']]);cuall=unary_union(ob);oldink=unary_union(oldink);enc=unary_union(encoder);screws=unary_union([Point(x,y).buffer(3.2,quad_segs=128) for x in [-13,13] for y in [-13,13]]);square=unary_union([box(x-3.2,y-3.2,x+3.2,y+3.2) for x in [-13,13] for y in [-13,13]]);board=box(-17.5,-17.5,17.5,17.5);candidates=[]
for x,y in sorted([(xi/10,yi/10) for xi in range(-85,-29) for yi in range(105,146)],key=lambda p:math.dist(p,[-6.5,11.5])):
 g=translate(ink,x,y);bounds=box(x-size/2,y-size/2,x+size/2,y+size/2)
 if not board.covers(bounds) or bounds.distance(square)<.25 or bounds.distance(enc)<.25:continue
 gaps={'all_drill_openings':g.distance(drills),'bottom_copper':g.distance(cuall),'existing_bottom_ink':g.distance(oldink),'bottom_courtyards':g.distance(enc),'screw_circle':g.distance(screws),'screw_square':g.distance(square),'edge':g.distance(board.boundary)}
 if min(gaps.values())>=.25:
  candidates.append((math.dist([x,y],[-6.5,11.5]),x,y,gaps));break
assert candidates,'No screened space for4.2mm brand';_,x,y,gaps=min(candidates);routes=[[[round(a+x,8),round(b+y,8)] for a,b in r] for r in lines];out={'source':'https://raw.githubusercontent.com/tscircuit/tscircuit-desktop/main/branding/icon.svg','source_sha256':hashlib.sha256(Path(__file__).with_name('official-icon.svg').read_bytes()).hexdigest(),'size_mm':size,'center_mm':[x,y],'stroke_width_mm':stroke,'hatch_pitch_mm':pitch,'layer':'bottom','treatment':'Single-color positive rounded-square field with official-source ts glyph and pin1-dot knockouts; native round-stroke corner approximation. Native vector strokes; X mirrored for underside reading. Not typed TS.','routes':routes,'nominal_margins_mm':gaps,'area_difference_fraction':ink.symmetric_difference(shape).area/shape.area,'no_copper_or_component_change':True};Path(__file__).with_name('logo.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='routes'})
