"""Independent placement-only USB edge audit; no routed/CAM/physical-fit claim."""
from pathlib import Path
import json,hashlib,math,sys,gzip,os,tempfile
from collections import Counter,defaultdict
from shapely.geometry import box,Point
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
import importlib.util
spec=importlib.util.spec_from_file_location('usb_copper',ROOT/'scripts/inspect-copper.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);original_pad_shape=mod.pad_shape
def pad_shape(e,drill=False):
 # Native polygon points are absolute and have no optional X/Y anchor; the existing helper reads X/Y before branching.
 return original_pad_shape({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
mod.pad_shape=pad_shape;inspect=mod.inspect
A=Path(os.environ.get('NEMA14_USB_ARTIFACTS',ROOT/'artifacts/iteration-15'))
def raw_bytes(p):return p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes())
def load(p):return json.loads(raw_bytes(p))
def sources(j):return {e['source_component_id']:e['name'] for e in j if e['type']=='source_component'}
def cadpoint(q,e):
 q=[q[k]-e['model_origin_position'][a] for k,a in enumerate('xyz')]
 for a in 'xyz':
  t=math.radians(e['rotation'][a]);c,s=math.cos(t),math.sin(t);x,y,z=q
  q=[x,c*y-s*z,s*y+c*z] if a=='x' else [c*x+s*z,y,-s*x+c*z] if a=='y' else [c*x-s*y,s*x+c*y,z]
 return [q[k]+e['position'][a] for k,a in enumerate('xyz')]
base=load(A/'baseline.circuit.json');catalog=load(ROOT/'src/jlcpcb-catalog.json');part=catalog['parts']['C165948'];obj=ROOT/next(p for p in part['modelFiles'] if p.endswith('.obj'));assert hashlib.sha256(obj.read_bytes()).hexdigest()==part['sha256']['obj'];verts=[list(map(float,l.split()[1:4])) for l in obj.read_text().splitlines() if l.startswith('v ')];pegs=[q for q in verts if 2.5<abs(q[0])<3.3 and q[2]<-.1];raw_peg_y=(min(q[1] for q in pegs)+max(q[1] for q in pegs))/2
out={'scope':__doc__,'missing_preview':'Only USB X/orientations were supplied. Other part placement is the public 9193b3c compact all-top study, not a verified reconstruction of the missing preview.','manufacturer_reference':'https://www.hestore.hu/prod_getfile.php?id=21618','fab_screen_reference':'https://jlcpcb.com/capabilities/Capabilities','manufacturer_mm':{'peg_to_edge':5.79,'peg_to_mating_face':6.28,'nominal_face_overhang':.49,'layout_tolerance':.05},'imported_slot_vs_drawing_mm':{'hole_width':[.7999984,.60],'copper_width':[1.1999976,.90],'front_hole_length':[1.1999976,1.40],'front_copper_length':[1.7999964,1.70],'rear_hole_length':[1.499997,1.70],'rear_copper_length':[1.999996,2.00]},'edge_budget_assumptions_mm':{'project_copper_edge_min':.25,'regular_routed_outline_inward':.20,'slot_position_outward':.075,'slot_positive_size_radial':.065,'copper_growth_screen':.05,'not_supplier_acceptance':True},'cases':{}}
bs=sources(base)
def keep(j,typ):
 sc=sources(j);cs={e['pcb_component_id']:sc[e['source_component_id']] for e in j if e['type']=='pcb_component'};r=[]
 for e in j:
  if e['type']!=typ:continue
  n=sc.get(e.get('source_component_id'),cs.get(e.get('pcb_component_id')))
  if n in ['J_PD','J_DATA']:continue
  q={k:v for k,v in e.items() if not k.endswith('_id') and k not in ['model_obj_url','model_step_url']};q['owner']=n;r.append(q)
 return r
for mode in ['baseline','flush','outward049','datum']:
 path=A/(mode+'.circuit.json');j=load(path);sc=sources(j);pcs={e['pcb_component_id']:sc[e['source_component_id']] for e in j if e['type']=='pcb_component'};pp={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};nets={e['subcircuit_connectivity_map_key']:e['name'] for e in j if e['type']=='source_net'}
 board=next(e for e in j if e['type']=='pcb_board');assert board==next(e for e in base if e['type']=='pcb_board');assert board['width']==board['height']==35 and board['min_board_edge_clearance']==.25
 for typ in ['pcb_component','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','cad_component']:assert keep(j,typ)==keep(base,typ),typ
 native=load(A/(mode+'-native.json'));native_bytes=raw_bytes(path)
 with tempfile.NamedTemporaryFile(suffix='.json') as f:
  f.write(native_bytes);f.flush();ind=inspect(f.name)
 (A/(mode+'-independent.json')).write_text(json.dumps(ind,indent=2)+'\n')
 r={'input_sha256':hashlib.sha256(native_bytes).hexdigest(),'unchanged_non_USB_physical_records':True,'traces':ind['pcb_traces'],'vias':ind['pcb_vias'],'native_source_errors':len(native['source_errors']),'native_placement':dict(Counter(e['type'] for e in native['placement'])),'native_selected':{k:len(v) for k,v in native['selected'].items()},'independent':{k:len(ind[k]) for k in ['shorts','clearance_violations','drill_spacing_violations','board_edge_violations','screw_keepout_violations','disconnected_nets']},'USB':{}}
 assert r['traces']==r['vias']==0;assert not any(e.get('is_allowed_to_be_off_board') for e in j if e['type']=='pcb_component')
 groups=defaultdict(list)
 for e in ind['clearance_violations']:
  refs=[e['a_ref'],e['b_ref']];other=next((x.split('.')[0] for x in refs if x and not x.startswith(('J_PD.','J_DATA.'))),'USB-vs-USB');groups[other].append(e)
 r['independent_clearance_by_other_component']={k:{'count':len(v),'minimum_gap_mm':min(x['clearance_mm'] for x in v),'pairs':v} for k,v in sorted(groups.items())}
 if mode!='baseline':
  for n,sign in [('J_PD',1),('J_DATA',-1)]:
   source=next(e for e in j if e['type']=='source_component' and e['name']==n);pc=next(e for e in j if e['type']=='pcb_component' and e['source_component_id']==source['source_component_id']);cad=next(e for e in j if e['type']=='cad_component' and e['source_component_id']==source['source_component_id']);assert source['manufacturer_part_number']=='TYPE-C-31-M-12' and source['supplier_part_numbers']=={'jlcpcb':['C165948']};pads=[e for e in j if e['type'] in ['pcb_smtpad','pcb_plated_hole'] and e.get('pcb_component_id')==pc['pcb_component_id']];holes=[e for e in j if e['type']=='pcb_hole' and e.get('pcb_component_id')==pc['pcb_component_id']];assert len(pads)==16 and len(holes)==2 and sum(e['type']=='pcb_plated_hole' for e in pads)==4
   rows=[]
   for e in pads+holes:
    g=pad_shape(e,e['type']=='pcb_hole');port=sp.get(pp.get(e.get('pcb_port_id'),{}).get('source_port_id'),{});gap=17.5-max(abs(v) for v in g.bounds);drill=pad_shape(e,True) if e['type'] in ['pcb_hole','pcb_plated_hole'] else None;dg=17.5-max(abs(v) for v in drill.bounds) if drill is not None else None;rows.append({'id':e[e['type']+'_id'],'kind':e['type'],'port':port.get('name'),'pin':port.get('pin_number'),'net':nets.get(port.get('subcircuit_connectivity_map_key'),port.get('subcircuit_connectivity_map_key')),'copper_or_NPTH_edge_mm':gap,'drill_edge_mm':dg,'copper_edge_after_outline_and_growth_mm':gap-.25 if e['type']!='pcb_hole' else None,'drill_edge_after_outline_position_size_mm':dg-.34 if dg is not None else None})
   vv=[cadpoint(q,cad) for q in verts];physicalpeg=cadpoint([0,raw_peg_y,0],cad);mouth=max(sign*q[1] for q in vv);peg_y=sum(e['y'] for e in holes)/2;slotrows=[x for x in rows if x['kind']=='pcb_plated_hole'];r['USB'][n]={'source_pose_mm_deg':[pc['display_offset_x'],pc['display_offset_y'],pc['rotation']],'pcb_center':pc['center'],'native_CAD_bounds':{'min':[min(q[k] for q in vv) for k in range(3)],'max':[max(q[k] for q in vv) for k in range(3)]},'physical_peg_vs_PCB_hole_y_error_mm':physicalpeg[1]-peg_y,'peg_to_edge_mm':17.5-sign*peg_y,'drawing_predicted_face_overhang_mm':6.28-(17.5-sign*peg_y),'CAD_face_overhang_mm':mouth-17.5,'CAD_peg_to_face_mm':mouth-sign*physicalpeg[1],'slot_copper_min_edge_mm':min(x['copper_or_NPTH_edge_mm'] for x in slotrows),'slot_drill_min_edge_mm':min(x['drill_edge_mm'] for x in slotrows),'all_copper_min_edge_mm':min(x['copper_or_NPTH_edge_mm'] for x in rows if x['kind']!='pcb_hole'),'all_drill_min_edge_mm':min(x['drill_edge_mm'] for x in rows if x['drill_edge_mm'] is not None),'lands_and_drills':rows}
   assert abs(physicalpeg[1]-peg_y)<.01
   assert r['USB'][n]['all_copper_min_edge_mm']>.25 and r['USB'][n]['all_drill_min_edge_mm']>.25
   if mode=='datum':assert abs(r['USB'][n]['peg_to_edge_mm']-5.79)<1e-8 and abs(r['USB'][n]['CAD_face_overhang_mm']-.4655961)<1e-8
 out['cases'][mode]=r
out['promotion']='REJECTED: copper/body/courtyard collisions remain. Outline checks and original placement are unchanged. No copper routing or enclosure/cable fit was verified.'
(A/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({m:{'native_placement':q['native_placement'],'independent':q['independent'],'USB':{n:{k:v for k,v in u.items() if k in ['source_pose_mm_deg','CAD_face_overhang_mm','slot_copper_min_edge_mm','slot_drill_min_edge_mm']} for n,u in q['USB'].items()}} for m,q in out['cases'].items()},indent=2))
