from engine import *
from shapely import affinity
# Do not assume the first trial CLK via can be preserved if it blocks another
# debug escape. Compare manual centerlines against original board copper first.
npth=unary_union([cu.pad_shape(e,True) for e in j if e['type']=='pcb_hole'])
def screen(world,allowed,width=.16):
 line=LineString(world);bad=[]
 for r in records:
  if 'top' not in r['layers'] or r['id'] in allowed:continue
  gap=line.distance(r['g'])-width*.6
  if gap<.15-1e-8:bad.append({'object':r['id'],'gap_after_widthstress':gap})
 return sorted(bad,key=lambda r:r['gap_after_widthstress'])
mcubottom=pads[ports['U_MCU','RUN']['pcb_port_id']];g1=cu.pad_shape(mcubottom);g2=cu.pad_shape(pads[ports['C_IO22','pin1']['pcb_port_id']]);ymid=(g1.bounds[1]+g2.bounds[3])/2
xmid=(cu.pad_shape(pads[ports['R_XOUT','pin2']['pcb_port_id']]).bounds[2]+cu.pad_shape(pads[ports['C_DV23','pin2']['pcb_port_id']]).bounds[0])/2
trials={}
for name,world in [('RUN',[terminal('.U_MCU > .RUN')[0],[-3.873156,ymid],[-2.1,ymid],[-2.1,-9.5]]),('DIO',[terminal('.U_MCU > .SWDIO')[0],[-4.272952,ymid],[xmid,ymid],[xmid,-12.95],[-.3,-12.95]])]:
 own=terminal('.U_MCU > .'+('RUN' if name=='RUN' else 'SWDIO'))[1];trials[name]={'world':world,'collisions':screen(world,{own})}
axis=np.arange(-16.9,16.9001,.1);xx,yy=np.meshgrid(axis,axis);xy=np.column_stack([xx.ravel(),yy.ravel()]);vp=shapely.points(xy);eligible=(shapely.distance(vp,allcu)>=.60)&(shapely.distance(vp,courts)>=.30)&(shapely.distance(vp,holes)>=.60)&(~shapely.intersects(squares.buffer(.43,join_style=2),vp))
for name,hint in [('RUN',[-1.9,-9.5]),('DIO',[-.1,-12.95])]:trials[name]['nearest_ordinary_via_sites']=sorted(xy[eligible].tolist(),key=lambda p:math.dist(p,hint))[:8]
# Continuous free space around R_BOOT pin2: use exact stressed width, native
# square screw reserves and edge inset. Record the bounding obstacles/escapes.
boot,own=terminal('.R_BOOT > .pin2');obs=obstacles('top',.16,{own});free=box(-17.154,-17.154,17.154,17.154).difference(obs);pocket=next((g for g in getattr(free,'geoms',[free]) if g.covers(Point(boot))),None)
trials['BOOT']={'pad':boot,'free_component_bounds':list(pocket.bounds) if pocket else None,'free_component_area':pocket.area if pocket else None,'ordinary_via_sites_in_component':[p for p in xy[eligible].tolist() if pocket and pocket.covers(Point(p))]}
out={'ymid':ymid,'xmid':xmid,'trials':trials};(A/'endpoint-diagnostics.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
