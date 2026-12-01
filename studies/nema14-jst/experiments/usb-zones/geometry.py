from pathlib import Path
import json,gzip,math,os
from shapely.geometry import Polygon,Point,box
from shapely import affinity
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-17';A.mkdir(exist_ok=True)
j=json.loads(gzip.decompress((R/'artifacts/iteration-15/datum.circuit.json.gz').read_bytes()));sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pc={e['pcb_component_id']:sc.get(e['source_component_id']) for e in j if e['type']=='pcb_component'};co={sc[e['source_component_id']]:e for e in j if e['type']=='pcb_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'}
poses={n:[p['display_offset_x'],p['display_offset_y'],p['rotation']] for n,p in co.items()};courts={pc[e['pcb_component_id']]:Polygon([(v['x'],v['y']) for v in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'};ports={(sc[sp[e['source_port_id']]['source_component_id']],sp[e['source_port_id']]['name']):(e['x'],e['y']) for e in j if e['type']=='pcb_port'}
contract=json.loads((R/'scripts/locality-contract.json').read_text())
def tr(g,n,p):
 old=poses[n];g=affinity.rotate(g,p[2]-old[2],origin=(old[0],old[1]));return affinity.translate(g,p[0]-old[0],p[1]-old[1])
def pin(n,pn,p):
 q=tr(Point(*ports[n,pn]),n,p);return [q.x,q.y]
group=['U_MCU','Y_MCU','R_XOUT','C_XIN','C_XOUT','R_DM','R_DP']+[q['a'] for q in contract if q['b']=='U_MCU' and q['a'].startswith('C_') and q['a'] not in ['C_IADC_A','C_IADC_B']]
protected={'U_DRV','R_SA','R_SB','R_SHUNT_A','R_SHUNT_B','U_IA','U_IB','C_IA','C_IB','C_VM','C_CP','C_VCP','C_VREG','J_MOTOR'}
def fixed(overhang):
 # Shift only shells from existing HRO datum. CAD shell .4655961 beyond outline at control.
 delta=overhang-.4655961;p={n:poses[n] for n in protected};p['J_PD']=[(-4.55 if os.getenv('ZONE_USB_SWAP')=='1' else .15),12.6155672+delta,180];p['J_DATA']=[(4.55 if os.getenv('ZONE_USB_SWAP')=='1' else -4.55),-12.6155672-delta,0];return p
