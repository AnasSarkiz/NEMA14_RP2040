from pathlib import Path
import json,gzip,tempfile,sys,importlib.util,math
from shapely.geometry import box,Point,MultiPoint
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-17';sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
def load(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
old=load(R/'artifacts/iteration-16/routed-control.circuit.json');new=load(A/'candidate.circuit.json');names={e['source_trace_id']:e.get('name','') for e in old if e['type']=='source_trace'};removedvias={(7.46,-12),(0.58,-12)};targetvias={(e['x'],e['y']) for e in new if e['type']=='pcb_via'}
fair=[e for e in old if not (e['type']=='pcb_trace' and names[e['source_trace_id']].startswith('BUZ_')) and not(e['type']=='pcb_via' and (e['x'],e['y']) not in targetvias)]
with tempfile.NamedTemporaryFile(suffix='.json') as p:
 p.write(json.dumps(fair).encode());p.flush();f=cu.inspect(p.name)
r={'fair_same_36_trace_20_via_control':{k:(len(v) if isinstance(v,list) else v) for k,v in f.items() if k in ['pcb_traces','pcb_vias','shorts','clearance_violations','drill_spacing_violations','board_edge_violations','screw_keepout_violations','disconnected_nets']},'candidate':load(A/'summary.json'),'not_complete_routing':True}
(A/'fair-comparison.json').write_text(json.dumps(r,indent=2)+'\n')
src={e['source_component_id']:e['name'] for e in new if e['type']=='source_component'};pc={e['pcb_component_id']:src.get(e['source_component_id']) for e in new if e['type']=='pcb_component'};outline=box(-17.5,-17.5,17.5,17.5);mechanical={}
for n in ['J_PD','J_DATA']:
 es=[e for e in new if pc.get(e.get('pcb_component_id'))==n];cad=next(e for e in new if e['type']=='cad_component' and src.get(e.get('source_component_id'))==n);verts=[];rot=math.radians(cad['rotation']['z']);origin=cad['model_origin_position'];position=cad['position']
 for line in Path(cad['model_obj_url']).read_text().splitlines():
  if line.startswith('v '):
   q=[float(x) for x in line.split()[1:4]];x=q[0]-origin['x'];y=q[1]-origin['y'];verts.append((position['x']+x*math.cos(rot)-y*math.sin(rot),position['y']+x*math.sin(rot)+y*math.cos(rot)))
 mesh=MultiPoint(verts).envelope;land=[cu.pad_shape(e) for e in es if e['type'] in ['pcb_smtpad','pcb_plated_hole']];drills=[cu.pad_shape(e,True) for e in es if e['type'] in ['pcb_plated_hole','pcb_hole']];mechanical[n]={'native_source_pose_mm':load(R/'experiments/usb-zones/corrected-poses.json')[n],'supplier_OBJ_shell_overhang_mm':max(mesh.bounds[3]-17.5,-17.5-mesh.bounds[1]),'minimum_copper_to_board_edge_mm':min(g.distance(outline.boundary) for g in land),'minimum_drill_to_board_edge_mm':min(g.distance(outline.boundary) for g in drills),'SMT_lands':sum(e['type']=='pcb_smtpad' for e in es),'retention_slots':sum(e['type']=='pcb_plated_hole' for e in es),'NPTH_pegs':sum(e['type']=='pcb_hole' for e in es),'all_copper_and_drills_inside_outline':all(outline.covers(g) for g in land+drills),'shell_bbox_minimum_screw_reserve_gap_mm':min(mesh.distance(Point(x,y))-3.2 for x in [-13,13] for y in [-13,13]),'actual_plug_enclosure_fit_verified':False}
(A/'USB-mechanical.json').write_text(json.dumps(mechanical,indent=2)+'\n');print('same-copper control',r['fair_same_36_trace_20_via_control']);print(json.dumps(mechanical,indent=2))
