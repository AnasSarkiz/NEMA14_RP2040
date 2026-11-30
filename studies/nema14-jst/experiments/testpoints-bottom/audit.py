"""Independent full-board bottom test-point scope, net islands and underside clearance."""
from pathlib import Path
import sys,json,gzip,math,re,importlib.util,hashlib
from collections import Counter
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-19';sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
def read(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
j=read(A/'candidate.circuit.json');old=read(R/'artifacts/iteration-17/candidate.circuit.json');c=cu.inspect(A/'candidate.circuit.json');before=cu.inspect(R/'artifacts/iteration-17/candidate.circuit.json');(A/'copper-independent.json').write_text(json.dumps(c,indent=2)+'\n');spec=json.load(open(R/'experiments/testpoints-bottom/testpoints.json'));names={p['name'] for p in spec};sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};pcs={sc.get(e['source_component_id'],e['source_component_id']):e for e in j if e['type']=='pcb_component'};pcnames={p['pcb_component_id']:n for n,p in pcs.items()};ports={sc.get(sp[e['source_port_id']]['source_component_id']):e for e in j if e['type']=='pcb_port' and sc.get(sp[e['source_port_id']]['source_component_id']) in names};pad={pcnames[e['pcb_component_id']]:e for e in j if e['type']=='pcb_smtpad' and pcnames.get(e['pcb_component_id']) in names};source_tps={e['name'] for e in j if e['type']=='source_component' and e['ftype']=='simple_test_point'};tsx_tps=set(re.findall(r'<testpoint name="([^"]+)"',(R/'src/board.tsx').read_text()));assert names==source_tps==tsx_tps
netnames={e['subcircuit_connectivity_map_key']:e['name'] for e in resolve_copper_nets(j) if e['type']=='source_net'}
# Only test-point placement layer and its bottom-side primitive transform may change.
for typ in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_trace','pcb_via','pcb_hole','pcb_plated_hole','pcb_keepout']:
 assert [e for e in old if e['type']==typ]==[e for e in j if e['type']==typ],typ
for typ in ['pcb_component','pcb_port','pcb_smtpad','pcb_courtyard_outline','cad_component']:
 before_records={e[typ+'_id']:e for e in old if e['type']==typ};after={e[typ+'_id']:e for e in j if e['type']==typ};assert set(before_records)==set(after)
 for key,e in before_records.items():
  n=sc.get(e.get('source_component_id')) or pcnames.get(e.get('pcb_component_id'))
  if typ=='pcb_port':n=sc.get(sp[e['source_port_id']]['source_component_id'])
  if n not in names:assert e==after[key],(typ,key,n)
  elif typ=='pcb_component':
   q=dict(after[key]);q['layer']='top';assert q==e,n
  elif typ=='pcb_smtpad':
   q=dict(after[key]);q['layer']='top';assert q==e,n
# All existing ink remains; no test-point ink existed on top in the base custom footprints.
for typ in ['pcb_silkscreen_text','pcb_silkscreen_circle','pcb_silkscreen_path']:
 prior=[e for e in old if e['type']==typ];actual=[e for e in j if e['type']==typ];assert actual[:len(prior)]==prior
 assert not any(e.get('layer')=='top' and pcnames.get(e.get('pcb_component_id')) in names for e in actual)
newpaths=[e for e in j if e['type']=='pcb_silkscreen_path'][len([e for e in old if e['type']=='pcb_silkscreen_path']):];marks=json.load(open(R/'experiments/testpoints-bottom/marks.json'));flat=[(m,r) for m in marks for r in m['routes']];assert len(newpaths)==len(flat)
for e,(m,r) in zip(newpaths,flat):assert e['layer']=='bottom' and e['stroke_width']==m['stroke_width_mm'] and [(q['x'],q['y']) for q in e['route']]==[tuple(p) for p in r]
b=resolve_copper_nets(j);bottom=[]
for e in b:
 if e['type'] in ['pcb_smtpad','pcb_plated_hole','pcb_via'] and 'bottom' in e.get('layers',[e.get('layer')]):bottom.append(cu.pad_shape(e))
 if e['type']=='pcb_trace':
  for a,z in zip(e['route'],e['route'][1:]):
   if a['layer']==z['layer']=='bottom':bottom.append(LineString([(a['x'],a['y']),(z['x'],z['y'])]).buffer(max(a['width'],z['width'])/2,quad_segs=128))
cu_bottom=unary_union(bottom);board=box(-17.5,-17.5,17.5,17.5);screws=unary_union([Point(x,y).buffer(3.2,quad_segs=128) for x in [-13,13] for y in [-13,13]]);courts=[(pcnames[e['pcb_component_id']],Polygon([(q['x'],q['y']) for q in e['outline']])) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='bottom'];encoder=next(g for n,g in courts if n=='U_ENCODER');rows=[]
for p in spec:
 n=p['name'];e=pad[n];g=cu.pad_shape(e);assert ports[n]['layers']==['bottom'] and [ports[n]['x'],ports[n]['y']]==[e['x'],e['y']];assert e['layer']=='bottom' and not e['is_covered_with_solder_mask'] and e['radius']==.55 and pcs[n]['layer']=='bottom';net=netnames[sp[ports[n]['source_port_id']]['subcircuit_connectivity_map_key']];assert net==p['net'];islands=next(q['islands'] for q in c['disconnected_nets'] if q['net']==net);island=next(v for v in islands if n+'.pin1' in v);prior=next(v for q in before['disconnected_nets'] if q['net']==net for v in q['islands'] if n+'.pin1' in v);assert island==prior==[n+'.pin1'];mark=unary_union([LineString(r).buffer(m['stroke_width_mm']/2,quad_segs=128) for m in marks if m['name']==n for r in m['routes']]);court=next(g for k,g in courts if k==n);conflicts=[k for k,h in courts if k!=n and court.intersection(h).area>1e-8];assert not conflicts and not court.intersects(screws)
 ink_to_cu=mark.distance(cu_bottom);assert ink_to_cu>=.15-1e-6,(n,'mark-copper',ink_to_cu);assert board.buffer(-.25).covers(mark),(n,'ink-edge');assert not mark.intersects(screws),(n,'ink-screw');assert not mark.intersects(encoder),(n,'ink-encoder')
 rows.append({'name':n,'declared_net':net,'copper_layer':e['layer'],'pad_center_mm':[e['x'],e['y']],'diameter_mm':1.1,'exposed_mask_open':True,'physical_island':island,'connected_to_upstream_copper':False,'existing_upstream_open_preserved':True,'transition_required_for_existing_trace':False,'upstream_other_islands': [v for v in islands if v!=island],'land_to_board_edge_mm':g.distance(board.boundary),'land_to_screw_reserve_mm':g.distance(screws),'courtyard_to_encoder_mm':court.distance(encoder),'courtyard_to_screw_reserve_mm':court.distance(screws),'courtyard_to_board_edge_mm':court.distance(board.boundary),'bottom_courtyard_conflicts':conflicts,'mark_layer':'bottom','mark_text':p['label'],'mark_to_bottom_copper_mm':ink_to_cu,'mark_to_board_edge_mm':mark.distance(board.boundary),'mark_to_screw_reserve_mm':mark.distance(screws),'approach_scope':'Retained1.4mm courtyard; actual probe shaft/enclosure/motor envelope not supplied'})
for field in ['shorts','clearance_violations','disconnected_nets','drill_spacing_violations','hole_trace_violations','board_edge_violations','screw_keepout_violations']:assert c[field]==before[field],field
assert len(c['shorts'])==0 and len(c['clearance_violations'])==1 and len(c['disconnected_nets'])==61
native=read(A/'candidate-native.json');report={'base_geometry_commit':'415f55cad82385379e2a5220805174ba22614bd8','complete_board':True,'dedicated_testpoints_TSX_and_native':len(names),'all_test_lands_and_role_marks_bottom':True,'unrelated_component_placement_unchanged':True,'all36_trace_and20_via_complete_native_records_unchanged':True,'new_transition_vias':0,'new_copper_shorts':0,'new_spacing_findings':0,'total_shorts':0,'total_spacing':1,'total_open_nets':61,'full_locality_unchanged':'47/59; accepted controller25/59','native_placement_types':dict(Counter(e['type'] for e in native['placement'])),'native_routing_types':dict(Counter(e['type'] for e in native['routing'])),'testpoints':rows,'remaining_clearance':c['clearance_violations'],'existing_full_board_open_nets':[v['net'] for v in c['disconnected_nets']],'encoder_remains_bottom_DNP_with_footprint_reserved':True,'all92_supplier_body_transforms_unchanged_from_CAD_checked_full_control':True,'actual_motor_shaft_magnet_probe_and_enclosure_envelopes_not_available':True,'not_fabrication_ready':True,'source_sha256':hashlib.sha256((A/'candidate.circuit.json').read_bytes()).hexdigest()};(A/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['testpoints','existing_full_board_open_nets']},indent=2))
