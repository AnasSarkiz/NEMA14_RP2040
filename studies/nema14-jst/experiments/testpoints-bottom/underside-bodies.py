"""Actual native supplier-mesh portions at/below PCB bottom; motor/fixture absent."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from shapely.geometry import MultiPoint,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-19';j=json.load(open(A/'candidate.circuit.json'));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};cat=json.load(open(R/'src/jlcpcb-catalog.json'));cache={};shadows=[];checked=[]
for e in j:
 if e['type']!='cad_component' or not e.get('model_obj_url'):continue
 n=sc[e['source_component_id']];part=cat['parts']['C165948' if n in ['J_PD','J_DATA'] else cat['components'][n]];p=Path(e['model_obj_url']);p=p if p.is_absolute() else (R/p).resolve();sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==part['sha256']['obj'],n
 if sha not in cache:
  vertices=[];faces=[]
  for line in p.read_text().splitlines():
   if line.startswith('v '):vertices.append([float(q) for q in line.split()[1:4]])
   elif line.startswith('f '):faces.append([int(q.split('/')[0])-1 for q in line.split()[1:]])
  cache[sha]=(np.array(vertices),faces)
 v,faces=cache[sha];v=v.copy();v-=np.array([e.get('model_origin_position',{}).get(k,0) for k in ['x','y','z']])
 for axis in ['z','y','x']:
  a=math.radians(e['rotation'][axis]);c,s=math.cos(a),math.sin(a);m={'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis];v=v@m.T
 v+=np.array([e['position'][k] for k in ['x','y','z']]);checked.append({'name':n,'OBJ_sha256':sha,'minimum_Z_mm':float(v[:,2].min())})
 if v[:,2].min()>-.8+1e-7:continue
 points=[]
 for face in faces:
  a=v[face[-1]]
  for idx in face:
   b=v[idx];ia=a[2]<=-.8;ib=b[2]<=-.8
   if ia!=ib:
    z=a+(-.8-a[2])/(b[2]-a[2])*(b-a);points.append(z[:2])
   if ib:points.append(b[:2])
   a=b
 if points:shadows.append((n,MultiPoint(points).convex_hull))
report=[]
for p in json.load(open(A/'summary.json'))['testpoints']:
 x,y=p['pad_center_mm'];approach=box(x-.7,y-.7,x+.7,y+.7);gaps=[{'body':n,'gap_mm':approach.distance(g)} for n,g in shadows];assert all(not approach.intersects(g) for n,g in shadows),p['name'];report.append({'testpoint':p['name'],'retained_1p4mm_courtyard_to_below_board_body_projections':gaps})
out={'native_source_sha256':hashlib.sha256((A/'candidate.circuit.json').read_bytes()).hexdigest(),'bottom_surface_Z_mm':-.8,'supplier_models_checked':len(checked),'models_with_geometry_at_or_below_bottom':[n for n,g in shadows],'conservative_XY_convex_hull_of_clipped_below_board_triangles':True,'probe_approach_scope':'Existing1.4mm land courtyard; not an approved physical probe barrel envelope','testpoints':report,'all_testpoint_approach_areas_clear_of_existing_supplier_bodies':True,'optional_encoder_measured_separately':True,'motor_case_shaft_magnet_screws_fixture_and_enclosure_not_supplied':True,'no_mounted_access_or_assembly_qualification':True,'pinned_models':checked};(A/'underside-bodies.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['pinned_models','testpoints']},indent=2))
