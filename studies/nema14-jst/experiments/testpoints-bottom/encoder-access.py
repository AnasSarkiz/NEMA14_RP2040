"""Native supplier OBJ projection clearance for the optional bottom encoder, not motor fit."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from shapely.geometry import MultiPoint,Point,box
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-19';j=json.load(open(A/'encoder-diagnostic.circuit.json'));cad=next(e for e in j if e['type']=='cad_component');cat=json.load(open(R/'src/jlcpcb-catalog.json'));part=cat['parts'][cat['components']['U_ENCODER']];p=(R/next(f for f in part['modelFiles'] if f.endswith('.obj'))).resolve();sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==part['sha256']['obj'];v=np.array([[float(q) for q in line.split()[1:4]] for line in p.read_text().splitlines() if line.startswith('v ')]);v-=np.array([cad['model_origin_position'][k] for k in ['x','y','z']])
for axis in ['z','y','x']:
 a=math.radians(cad['rotation'][axis]);c,s=math.cos(a),math.sin(a);m={'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis];v=v@m.T
v+=np.array([cad['position'][k] for k in ['x','y','z']]);body=MultiPoint(v[:,:2]).convex_hull;summary=json.load(open(A/'summary.json'));rows=[]
for tp in summary['testpoints']:
 x,y=tp['pad_center_mm'];court=box(x-.7,y-.7,x+.7,y+.7);gap=court.distance(body);assert gap>0;rows.append({'name':tp['name'],'retained1_4mm_land_courtyard_to_optional_encoder_body_projection_mm':gap})
out={'mechanical_diagnostic_only':True,'full_board_encoder_remains_DNP':True,'native_encoder_CAD_transform':{k:cad[k] for k in ['position','rotation','model_origin_position']},'supplier_OBJ_sha256':sha,'body_XY_convex_projection_bounds_mm':list(body.bounds),'body_Z_range_mm':[float(v[:,2].min()),float(v[:,2].max())],'testpoints':rows,'minimum_courtyard_to_encoder_body_projection_mm':min(r['retained1_4mm_land_courtyard_to_optional_encoder_body_projection_mm'] for r in rows),'floating_power_ground_errors_in_unconnected_mechanical_coupon_expected':sum(e['type']=='source_pin_must_be_connected_error' for e in j),'actual_motor_case_shaft_magnet_fixture_probe_and_enclosure_not_available':True,'no_assembled_probe_access_claim':True};(A/'encoder-access.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
