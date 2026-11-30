"""Exact pinned supplier STEP solids at native CAD transforms; no rendered/synthetic substitute.
Assembly-only: intentionally DNP bodies excluded, retained footprints remain in PCB checks.
"""
from pathlib import Path
import json,gzip,math,sys,hashlib,time
import cadquery as cq
import numpy as np
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';p=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R/'artifacts/iteration-17/candidate.circuit.json';out=Path(sys.argv[2]) if len(sys.argv)>2 else A/'control-CAD.json';j=json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pcs={e['pcb_component_id']:e for e in j if e['type']=='pcb_component'};cat=json.load(open(R/'src/jlcpcb-catalog.json'));cache={};parts=[];excluded=[];native_land_placeholders=[];t=time.monotonic()
for e in j:
 if e['type']!='cad_component':continue
 name=sc[e['source_component_id']];pc=pcs[e['pcb_component_id']]
 if pc.get('do_not_place'):excluded.append(name);continue
 if name not in ['J_PD','J_DATA'] and name not in cat['components']:
  source=next(s for s in j if s['type']=='source_component' and s['source_component_id']==e['source_component_id']);assert source['ftype']=='simple_test_point' and e.get('show_as_bounding_box'),name;native_land_placeholders.append(name);continue
 part=cat['parts']['C165948' if name in ['J_PD','J_DATA'] else cat['components'][name]];rel=next(s for s in part['modelFiles'] if s.endswith('.step'));f=(R/rel).resolve();sha=hashlib.sha256(f.read_bytes()).hexdigest();assert sha==part['sha256']['step'],name
 if sha not in cache:
  shapes=cq.importers.importStep(str(f)).vals();shape=cq.Compound.makeCompound(shapes);assert shape.isValid(),name;cache[sha]=shape
 shape=cache[sha];origin=e.get('model_origin_position',{'x':0,'y':0,'z':0});shape=shape.translate(tuple(-origin[k] for k in ['x','y','z']));rotation=e['rotation']
 for axis in ['z','y','x']:
  if rotation[axis]:shape=shape.rotate((0,0,0),{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis],rotation[axis])
 shape=shape.translate(tuple(e['position'][k] for k in ['x','y','z']));b=shape.BoundingBox()
 obj=(R/next(s for s in part['modelFiles'] if s.endswith('.obj'))).resolve();assert hashlib.sha256(obj.read_bytes()).hexdigest()==part['sha256']['obj'];vertices=np.array([[float(q) for q in line.split()[1:4]] for line in obj.read_text().splitlines() if line.startswith('v ')])-np.array([origin[k] for k in ['x','y','z']])
 for axis in ['z','y','x']:
  a=math.radians(rotation[axis]);c,s=math.cos(a),math.sin(a);matrix={'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis];vertices=vertices@matrix.T
 vertices+=np.array([e['position'][k] for k in ['x','y','z']]);objbounds=[*vertices.min(axis=0).tolist(),*vertices.max(axis=0).tolist()]
 parts.append({'name':name,'shape':shape,'bounds':[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax],'sha256_STEP':sha,'sha256_OBJ':part['sha256']['obj'],'native_OBJ_bounds':objbounds})
rows=[];broad=[];obj_broad=[]
for i,a in enumerate(parts):
 for b in parts[i+1:]:
  if all(a['native_OBJ_bounds'][k]<b['native_OBJ_bounds'][k+3]-1e-8 and b['native_OBJ_bounds'][k]<a['native_OBJ_bounds'][k+3]-1e-8 for k in range(3)):obj_broad.append([a['name'],b['name']])
  if not all(a['bounds'][k]<b['bounds'][k+3]-1e-8 and b['bounds'][k]<a['bounds'][k+3]-1e-8 for k in range(3)):continue
  broad.append([a['name'],b['name']]);common=a['shape'].intersect(b['shape']);volume=common.Volume()
  if volume>1e-7:rows.append({'a':a['name'],'b':b['name'],'intersection_mm3':volume})
report={'source':str(p.relative_to(R)),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'kernel':'CadQuery 2.6.1 / cadquery-ocp 7.8.1.1.post1','native_Euler_XYZ_applied_Z_then_Y_then_X':True,'native_bare_testpoint_placeholders_without_supplier_body':native_land_placeholders,'placed_bodies':len(parts),'DNP_bodies_excluded':excluded,'pinned_models':{x['name']:x['sha256_STEP'] for x in parts},'broad_phase_pairs':broad,'solid_intersections':rows,'native_OBJ_bound_intersection_pairs':obj_broad,'native_OBJ_bounds_prove_no_mesh_intersections':not obj_broad,'volume_reporting_threshold_mm3':1e-7,'elapsed_seconds':time.monotonic()-t,'no_enclosure_plug_or_thermal_signoff':True};out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['pinned_models','broad_phase_pairs']},indent=2))
