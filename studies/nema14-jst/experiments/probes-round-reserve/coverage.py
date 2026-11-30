"""Conservative representation proof, original-circle counterexample retained."""
from pathlib import Path
import json,math,sys,importlib.util
from shapely.geometry import Point,box,LineString
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-24';base=json.load(open(R/'artifacts/iteration-21/candidate.circuit.json'));j=json.load(open(A/'candidate.circuit.json'));control=json.load(open(A/'original-reserve-control.circuit.json'));s=importlib.util.spec_from_file_location('rect_geometry',Path(__file__).with_name('rect-geometry.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);cu=m.copper
before=[e for e in base if e['type']=='pcb_keepout'];assert len(before)==4 and all(e['shape']=='circle' and e['radius']==3.2 for e in before);keeps=[e for e in j if e['type']=='pcb_keepout'];rects=sorted([e for e in keeps if e['shape']=='rect'],key=lambda e:e['center']['y']);circles=[e for e in keeps if e['shape']=='circle'];assert len(rects)==128 and len(circles)==3
ref=next(e for e in before if e['center']=={'x':-13,'y':13});r=ref['radius'];eps=1e-6;h=2*r/128;boxes=[]
for i,e in enumerate(rects):
 lo=-r+i*h;hi=-r+(i+1)*h;near=0 if lo<=0<=hi else min(abs(lo),abs(hi));required=math.sqrt(max(0,r*r-near*near));assert e['layers']==ref['layers'] and e['allow_placements'] is False;assert abs(e['center']['x']+13)<1e-12 and abs(e['center']['y']-(13+(lo+hi)/2))<1e-12 and abs(e['width']-2*(required+eps))<1e-12 and abs(e['height']-(h+2*eps))<1e-12
 boxes.append(box(e['center']['x']-e['width']/2,e['center']['y']-e['height']/2,e['center']['x']+e['width']/2,e['center']['y']+e['height']/2))
# Every exact y in each original band has |x|<=required. Thus its native
# rectangle covers the entire analytic circle section, including boundaries.
cover=unary_union(boxes);circle=Point(-13,13).buffer(r,quad_segs=4096);assert cover.covers(circle) and circle.difference(cover).area==0
max_excess=max(math.hypot(x+13,y-13)-r for b in boxes for x,y in b.exterior.coords);assert 0<=max_excess<.05001
shrunk=unary_union([box(b.bounds[0]+.01,b.bounds[1],b.bounds[2]-.01,b.bounds[3]) for b in boxes]);assert circle.difference(shrunk).area>0
stripid=lambda e:{k:v for k,v in e.items() if k!='pcb_keepout_id'}
assert sorted([stripid(e) for e in circles],key=lambda e:(e['center']['x'],e['center']['y']))==sorted([stripid(e) for e in before if e!=ref],key=lambda e:(e['center']['x'],e['center']['y']))
for typ in ['pcb_board','pcb_hole','pcb_plated_hole','pcb_smtpad','pcb_component','pcb_port','pcb_trace','pcb_via','pcb_silkscreen_path','pcb_silkscreen_text','pcb_solder_paste']:
 assert [e for e in control if e['type']==typ]==[e for e in j if e['type']==typ],typ
# Direct independent checks against all four original circles, in addition to
# the checked native rectangle cover. No smaller or re-centered reserve is used.
oldtrace={e['pcb_trace_id'] for e in base if e['type']=='pcb_trace'};oldvia={e['pcb_via_id'] for e in base if e['type']=='pcb_via'};newcu=[]
for e in j:
 if e['type']=='pcb_via' and e['pcb_via_id'] not in oldvia:newcu.append(cu.pad_shape(e))
 elif e['type']=='pcb_trace' and e['pcb_trace_id'] not in oldtrace:
  for a,b in zip(e['route'],e['route'][1:]):newcu.append(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(a['width']*.6,quad_segs=96))
original_circles=unary_union([Point(e['center']['x'],e['center']['y']).buffer(e['radius'],quad_segs=4096) for e in before]);gap=unary_union(newcu).distance(original_circles);assert gap>=.15
native_obstacles=unary_union([cover]+[box(e['center']['x']-e['radius'],e['center']['y']-e['radius'],e['center']['x']+e['radius'],e['center']['y']+e['radius']) for e in circles]);native_gap=unary_union(newcu).distance(native_obstacles);assert native_gap>=.15-1e-9
native=json.load(open(A/'candidate-native.json'));bad=json.load(open(A/'original-reserve-control-native.json'));new_failures=[e for e in bad['routing'] if 'keepout' in str(e).lower()];assert new_failures and not any('keepout' in str(e).lower() for e in native['routing'])
out={'separate_representation_diagnostic_not_accepted_source':True,'component_placement_unchanged':True,'original4_circle_centers_radius_and_layers_reference':before,'native_change':'Only NW circle is exported as128 outward rectangular bands. Other3 circles unchanged. No Core or clearance-threshold change.','analytic_circle_entirely_covered':True,'finite_grid_exhaustion_not_used':True,'circle_area_mm2':math.pi*r*r,'native_cover_area_mm2':cover.area,'extra_reserved_area_mm2':cover.area-math.pi*r*r,'maximum_outward_radial_extra_mm':max_excess,'original_bbox_area_mm2':4*r*r,'coverage_shrink_negative_control_rejected':True,'all_original_holes_pads_mask_paste_and_silk_unchanged':True,'same52trace29via_records_between_native_original_and_cover_controls':True,'new_Cu_under_widthstress_to_original_four_circles_mm':gap,'native_original_circle_control_keepout_failures':new_failures,'native_cover_keepout_failures':0,'new_Cu_under_widthstress_to_all_native_bounds_mm':native_gap,'requires_explicit_export_representation_review_before_promoting':True};(A/'reserve-coverage.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
