"""Six-probe bounded routing with exact MCU escapes. No component moves."""
from engine import *
from shapely import affinity
npth=unary_union([cu.pad_shape(e,True) for e in j if e['type']=='pcb_hole'])
all_bottom_ink=unary_union([LineString([(q['x'],q['y']) for q in e['route']]).buffer(e['stroke_width']/2,quad_segs=32) for e in j if e['type']=='pcb_silkscreen_path' and e.get('layer')=='bottom'])
logo=json.load(open(R/'experiments/bottom-brand/logo.json'));brand=unary_union([LineString(r).buffer(logo['stroke_width_mm']/2,quad_segs=32) for r in logo['routes']]);old_obstacles=obstacles
# Preserve all actual NPTHs and ink, including the corrected square mark.
def obstacles(layer,width,allowed):
 g=old_obstacles(layer,width,allowed).union(npth.buffer(width*.6+.315,quad_segs=64))
 if layer=='bottom':g=g.union(brand.buffer(width*.6+.15,quad_segs=64))
 return g

def twolegs(a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1;d=min(abs(dx),abs(dy))
 return [[a,[a[0]+sx*d,a[1]+sy*d],b],[a,[b[0]-sx*d,b[1]-sy*d],b],[a,[a[0],b[1]],b],[a,[b[0],a[1]],b]]
def clean(points):
 out=[]
 for p in points:
  p=list(map(float,p))
  if out and math.dist(out[-1],p)<1e-9:continue
  if len(out)>1:
   a,b=out[-2:]
   if abs((b[0]-a[0])*(p[1]-b[1])-(b[1]-a[1])*(p[0]-b[0]))<1e-9 and (b[0]-a[0])*(p[0]-b[0])+(b[1]-a[1])*(p[1]-b[1])>=0:out.pop()
  out.append(p)
 return out

def smooth(points,obs):
 # Octilinear string-pulling changes real geometry, checked against all existing
 # stressed copper and NPTH/ink obstacles. No style-warning filter is used.
 out=[points[0]];i=0
 while i<len(points)-1:
  chosen=None
  for k in range(len(points)-1,i,-1):
   options=twolegs(points[i],points[k])
   for option in options:
    z=clean(option)
    if not LineString(z).intersects(obs):chosen=(k,z);break
   if chosen:break
  if not chosen:chosen=(i+1,[points[i],points[i+1]])
  i,z=chosen;out+=z[1:]
 return clean(out)

def savepath(name,fr,to,width,layer,world):
 world=clean(world);allowed={terminal(fr)[1],terminal(to)[1]};obs=obstacles(layer,width,allowed);assert not LineString(world).intersects(obs),(name,'illegal route')
 # An actual via-layer port provides the physical layer; numeric point.layer is
 # ignored by pinned Core pcbPaths. Component anchors used only for top escapes.
 anchor=to if to.split(' > .')[0][1:] in newvias or to.split(' > .')[0][1:] in oldvias else fr
 n=anchor[1:].split(' > .')[0]
 if n in newvias or n in oldvias:
  v=(newvias|oldvias)[n];local=[{'x':x-v['x'],'y':y-v['y'],'layer':layer} for x,y in world]
 else:
  origin=[pcs[n]['display_offset_x'],pcs[n]['display_offset_y']];a=-math.radians(pcs[n]['rotation']);local=[{'x':(x-origin[0])*math.cos(a)-(y-origin[1])*math.sin(a),'y':(x-origin[0])*math.sin(a)+(y-origin[1])*math.cos(a),'layer':layer} for x,y in world]
 paths.append({'name':name,'from':fr,'to':to,'anchor':anchor,'width_mm':width,'local_points':local,'world_points_mm':world,'wire_mm':LineString(world).length});records.append({'id':name,'g':LineString(world).buffer(width*.6,quad_segs=64),'layers':[layer],'new':True});print(name,len(world),'points',LineString(world).length,flush=True)

def addvia(name,pos,net):
 point=Point(pos);current=unary_union([r['g'] for r in records]);margins={'stressed_copper_axis':point.distance(current),'body_or_bottom_DNP_axis':point.distance(courts),'all_holes_axis':point.distance(holes),'native_square_axis':point.distance(squares)}
 assert min(margins['stressed_copper_axis'],margins['all_holes_axis'])>=.60-1e-8,(name,margins)
 assert point.distance(all_bottom_ink)>=.425-1e-8,(name,'exposed annulus to existing silk')
 assert margins['body_or_bottom_DNP_axis']>=.30-1e-8 and margins['native_square_axis']>=.43-1e-8,(name,margins)
 newvias[name]={'x':pos[0],'y':pos[1],'net':net};records.append({'id':'new:'+name,'g':point.buffer(.275,quad_segs=64),'layers':['top','inner1','inner2','bottom'],'new':True});results.append({'via':name,'center_mm':pos,'site_margins_mm':margins});return name

def routed(name,fr,to,width,layer,local=False,seed=None):
 start,own=terminal(fr);end,endown=terminal(to)
 if fr.split(' > .')[0][1:] in newvias or fr.split(' > .')[0][1:] in oldvias:start[0]+=.2 if 'BGND' in fr else -.2
 if to.split(' > .')[0][1:] in newvias or to.split(' > .')[0][1:] in oldvias:end[0]-=.2
 obs=obstacles(layer,width,{own,endown})
 if seed is None:
  world,diag=route(start,end,layer,width,{own,endown},local);assert world,(name,diag)
 else:
  world=seed
  if LineString(world).intersects(obs):
   print(name,'prior prototype leg blocked by new geometry; bounded reroute',flush=True)
   world,diag=route(start,end,layer,width,{own,endown},local);assert world,(name,diag)
 assert not LineString(world).intersects(obs),(name,'seed collides')
 world=smooth(world,obs);savepath(name,fr,to,width,layer,world)

# Ordinary holes remain0.30/0.55. Move only a new experimental CLK via, not any
# original board element, to leave the second debug-pad escape accessible.
addvia('V_TP_CLK',[-5.25,-10.225],'SWCLK')
addvia('V_TP_3V3',[1.2,15.9],'V3V3')
addvia('V_TP_RUN',[-1.9,-9.5],'RUN')
addvia('V_TP_DIO',[-.3,-13.2],'SWDIO')
# Recheck exact pad-derived top escapes with all new via annuli present.
ymid=(cu.pad_shape(pads[ports['U_MCU','RUN']['pcb_port_id']]).bounds[1]+cu.pad_shape(pads[ports['C_IO22','pin1']['pcb_port_id']]).bounds[3])/2
xmid=(cu.pad_shape(pads[ports['R_XOUT','pin2']['pcb_port_id']]).bounds[2]+cu.pad_shape(pads[ports['C_DV23','pin2']['pcb_port_id']]).bounds[0])/2
clock=terminal('.U_MCU > .SWCLK')[0];bottom=cu.pad_shape(pads[ports['U_MCU','SWCLK']['pcb_port_id']]).bounds[1]
# Keep this intentional short fanout rather than smoothing across adjacent pads.
savepath('TP_CLK_TOP','.U_MCU > .SWCLK','.V_TP_CLK > .top',.16,'top',[clock,[clock[0],bottom-.06],[clock[0]-.18,bottom-.24],[-5.45,-10.225]])
savepath('TP_RUN_TOP','.U_MCU > .RUN','.V_TP_RUN > .top',.16,'top',[terminal('.U_MCU > .RUN')[0],[-3.873156,ymid],[-2.1,ymid],[-2.1,-9.5]])
savepath('TP_DIO_TOP','.U_MCU > .SWDIO','.V_TP_DIO > .top',.16,'top',[terminal('.U_MCU > .SWDIO')[0],[-4.272952,ymid],[xmid,ymid],[xmid,-12.95],[-.6,-12.95],[-.5,-13.2]])
controls=json.load(open(R/'experiments/probes-complete/three-tie-control-paths.json'))
for name in ['TP_3V3_TOP','TP_3V3_BOTTOM','TP_GND_STAR']:
 q=next(q for q in controls if q['name']==name);routed(name,q['from'],q['to'],q['width_mm'],q['local_points'][0]['layer'],seed=q['world_points_mm'])
# Compare a short bottom pickup plus inner-layer CLK branch; this frees the
# bottom exit from TP_RUN instead of crossing the two debug probe wires.

# Find nearby ordinary through-vias for three bottom-land pickups. Avoid every
# existing/new annulus, real supplier body, screw square and DNP/probe reserve.
for tag,tp,net,target,width in [('CLK','TP_SWCLK','SWCLK','V_TP_CLK',.16),('DIO','TP_SWDIO','SWDIO','V_TP_DIO',.16),('RUN','TP_RUN','RUN','V_TP_RUN',.16),('BGND','TP_BOOT_GND','GND','V_STAR_A',.45)]:
 start,own=terminal('.'+tp+' > .pin1');axis=np.arange(-16.9,16.9001,.1);xx,yy=np.meshgrid(axis,axis);mask=(abs(xx-start[0])<8)&(abs(yy-start[1])<8);xy=np.column_stack([xx[mask],yy[mask]]);vp=shapely.points(xy);current=unary_union([r['g'] for r in records]);ok=(shapely.distance(vp,current)>=.60)&(shapely.distance(vp,courts)>=.30)&(shapely.distance(vp,holes)>=.60)&(shapely.distance(vp,all_bottom_ink)>=.425)&(~shapely.intersects(squares.buffer(.43,join_style=2),vp));choices=sorted(xy[ok].tolist(),key=lambda q:math.dist(q,start));found=None
 hints={'CLK':[15,1.8],'DIO':[-16.8,-14.2],'RUN':[16.8,-8.5],'BGND':[-9.2,-14.2]}
 choices=sorted(choices,key=lambda p:math.dist(p,hints[tag]))
 for pos in choices[:100]:
  obs=obstacles('bottom',width,{own})
  for ox,oy in [(-.2,0),(.2,0),(0,-.2),(0,.2)]:
   pickup=[pos[0]+ox,pos[1]+oy];options=twolegs(start,pickup)
   world=next((clean(q) for q in options if not LineString(clean(q)).intersects(obs)),None)
   if world:found=(pos,world);break
  if found:break
 if not found:
  results.append({'testpoint':tp,'blocked_bottom_pickup':True,'legal_sites_in_bounded_zone':len(choices),'nearest_sites':choices[:8],'start_obstacle_distance_mm':Point(start).distance(obstacles('bottom',width,{own}))});print('NO_SOURCE_VIA',tp,results[-1],flush=True);continue
 pos,world=found;name='V_TP_'+tag+'_PAD';addvia(name,pos,net);savepath('TP_'+tag+'_BOTTOM','.'+tp+' > .pin1','.'+name+' > .bottom',width,'bottom',world);layer='inner2' if tag in ['BGND','RUN'] else 'inner1';seed=None
 if tag=='DIO':seed=[[pos[0]-.2,pos[1]],[-17,-16.7],[-9.4,-16.7],[newvias[target]['x']-.2,newvias[target]['y']]]
 routed('TP_'+tag+'_INNER','.'+name+' > .'+layer,'.'+target+' > .'+layer,width,layer,seed=seed)

(R/'experiments/probes-complete/paths.json').write_text(json.dumps(paths,indent=2)+'\n');(R/'experiments/probes-complete/vias.json').write_text(json.dumps(newvias,indent=2)+'\n');(A/'six-probe-plan.json').write_text(json.dumps({'base_commit':'96793eb4a93fd594bc048e217970b4ad2986b2c6','all_component_placement_unchanged':True,'original36trace20via_records_not_modified':True,'intended_ties':6,'BOOT_unrouted':True,'new_paths':len(paths),'new_vias':len(newvias),'site_screen':results,'native_and_independent_verification_required':True,'no_aggregate_router':True},indent=2)+'\n')
