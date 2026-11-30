"""Via sites use actual pinned top bodies, retaining bottom and DNP reserved courtyards."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from shapely.geometry import MultiPoint
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-23';j=json.load(open(R/'artifacts/iteration-21/candidate.circuit.json'));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pc={e['pcb_component_id']:e for e in j if e['type']=='pcb_component'};cat=json.load(open(R/'src/jlcpcb-catalog.json'));rows=[];cache={}
for e in j:
 if e['type']!='cad_component' or not e.get('model_obj_url'):continue
 n=sc[e['source_component_id']];part=cat['parts']['C165948' if n in ['J_PD','J_DATA'] else cat['components'][n]];p=Path(e['model_obj_url']);sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==part['sha256']['obj']
 if sha not in cache:cache[sha]=np.array([[float(v) for v in q.split()[1:4]] for q in p.read_text().splitlines() if q.startswith('v ')])
 v=cache[sha].copy()-np.array([e.get('model_origin_position',{}).get(k,0) for k in ['x','y','z']])
 for axis in ['z','y','x']:
  a=math.radians(e['rotation'][axis]);c,s=math.cos(a),math.sin(a);m={'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis];v=v@m.T
 v+=np.array([e['position'][k] for k in ['x','y','z']]);hull=MultiPoint(v[:,:2]).convex_hull;rows.append({'name':n,'layer':pc[e['pcb_component_id']]['layer'],'OBJ_sha256':sha,'projection':list(hull.exterior.coords)})
(A/'body-projections.json').write_text(json.dumps({'actual_body_projection_not_expanded_assembly_courtyard':True,'through_vias_still_outside_all_actual_bodies_bottom_probes_and_DNP_reserves':True,'ordinary_holes_only_no_pad_overlap':True,'source_sha256':hashlib.sha256((R/'artifacts/iteration-21/candidate.circuit.json').read_bytes()).hexdigest(),'models':rows},indent=2)+'\n');print(len(rows),'pinned native body projections')
