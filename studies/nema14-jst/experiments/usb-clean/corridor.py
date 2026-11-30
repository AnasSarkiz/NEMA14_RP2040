"""Optimistic orthogonal pad-distance bound; other parts/copper/screws are deliberately ignored."""
from pathlib import Path
import json,gzip,math,itertools
from shapely.geometry import Polygon,Point
from shapely import affinity
R=Path(__file__).resolve().parents[2];j=json.loads(gzip.decompress((R/'artifacts/iteration-15/datum.circuit.json.gz').read_bytes()));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};co={sc[e['source_component_id']]:e for e in j if e['type']=='pcb_component'};pc={e['pcb_component_id']:sc[e['source_component_id']] for e in j if e['type']=='pcb_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={(sc[sp[e['source_port_id']]['source_component_id']],sp[e['source_port_id']]['name']):(e['x'],e['y']) for e in j if e['type']=='pcb_port'};courts={pc[e['pcb_component_id']]:Polygon([(v['x'],v['y']) for v in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'}
def local(g,n,rot):
 p=co[n];x,y=p['display_offset_x'],p['display_offset_y'];g=affinity.rotate(g,rot-p['rotation'],origin=(x,y));return affinity.translate(g,-x,-y)
def interval(side,b,z,limits):
 loX,loY,hiX,hiY=limits
 if side=='left':hiX=min(hiX,b[0]-z[2])
 elif side=='right':loX=max(loX,b[2]-z[0])
 elif side=='below':hiY=min(hiY,b[1]-z[3])
 else:loY=max(loY,b[3]-z[1])
 return [loX,loY,hiX,hiY]
out={'scope':__doc__,'fixed_MCU_courtyard':courts['U_MCU'].bounds,'fixed_Power_USB_courtyard':courts['J_PD'].bounds,'sides':['left','right','below','above'],'rows':[]}
for name,pin in [('R_DM','USB_DM'),('R_DP','USB_DP')]:
 target=ports['U_MCU',pin];rows=[];heights=[]
 for rot in [0,90,180,270]:
  z=local(courts[name],name,rot).bounds;p=local(Point(*ports[name,'pin1']),name,rot);heights.append(z[3]-z[1])
  for a,b in itertools.product(out['sides'],repeat=2):
   limits=[-17.5-z[0],-17.5-z[1],17.5-z[2],17.5-z[3]];limits=interval(a,courts['U_MCU'].bounds,z,limits);limits=interval(b,courts['J_PD'].bounds,z,limits)
   if limits[0]>limits[2]+1e-10 or limits[1]>limits[3]+1e-10:continue
   dx=max(limits[0]+p.x-target[0],target[0]-(limits[2]+p.x),0);dy=max(limits[1]+p.y-target[1],target[1]-(limits[3]+p.y),0);rows.append({'rotation':rot,'MCU_side':a,'USB_side':b,'optimistic_L1_mm':dx+dy})
 best=min(rows,key=lambda q:q['optimistic_L1_mm']);gap=courts['J_PD'].bounds[1]-courts['U_MCU'].bounds[3];out['rows'].append({'part':name,'MCU_pin':pin,'engineering_limit_mm':3,'minimum_optimistic_orthogonal_pad_distance_mm':best['optimistic_L1_mm'],'best_region':best,'north_strip_gap_mm':gap,'minimum_resistor_courtyard_height_mm':min(heights),'necessary_additional_north_strip_mm':max(0,min(heights)-gap),'all_other_parts_ignored':True,'full_layout_solution':False})
(R/'artifacts/iteration-16/USB-resistor-corridor.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
