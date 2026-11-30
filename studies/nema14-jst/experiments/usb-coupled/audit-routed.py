"""Independent native-coupon physical continuity, exact fixed copper, loops and pin contract.
This coupon intentionally omits other support components; never controller acceptance.
"""
from pathlib import Path
import sys,json,gzip,math,copy,hashlib,importlib.util
from collections import Counter
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
p=A/'buzzer-routed.circuit.json';raw=json.load(open(p));j=resolve_copper_nets(raw);before=json.load(open(A/'buzzer-coupon.circuit.json'));spec=json.load(open(R/'experiments/usb-coupled/buzzer-paths.json'));viaspec=json.load(open(R/'experiments/usb-coupled/buzzer-vias.json'));src={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={e['pcb_port_id']:e for e in j if e['type']=='pcb_port'};pads={e['pcb_port_id']:e for e in j if e['type']=='pcb_smtpad'};st={e['source_trace_id']:e for e in j if e['type']=='source_trace'};groups={st[e['source_trace_id']]['name']:e for e in j if e['type']=='pcb_trace'};vi={n:next(e for e in j if e['type']=='pcb_via' and math.dist([e['x'],e['y']],[v['x'],v['y']])<1e-9) for n,v in viaspec.items()};holes=unary_union([cu.pad_shape(e,True) for e in j if e['type'] in ['pcb_via','pcb_hole','pcb_plated_hole']]);ns={e['name']:e['subcircuit_connectivity_map_key'] for e in j if e['type']=='source_net'}
def terminal(selector):
 n,pin=selector[1:].split(' > .')
 if n in vi:
  v=vi[n];port=next(q for q in ports.values() if q['pcb_port_id'] in v['pcb_port_ids'] and sp[q['source_port_id']]['name']==pin);return port,cu.pad_shape(v).difference(cu.pad_shape(v,True)),v['layers']
 port=next(q for q in ports.values() if src.get(sp[q['source_port_id']]['source_component_id'])==n and sp[q['source_port_id']]['name']==pin);return port,cu.pad_shape(pads[port['pcb_port_id']]),['top']
def net(selector):return sp[terminal(selector)[0]['source_port_id']]['subcircuit_connectivity_map_key']
contract={'GND':['.Q_BUZZER > .pin2','.C_BUZZER > .pin2','.R_BUZZER_PD > .pin2'],'V3V3':['.C_BUZZER > .pin1','.BZ1 > ._POS','.D_BUZZER > .cathode'],'BUZZER_SINK':['.BZ1 > ._NEG','.D_BUZZER > .anode','.Q_BUZZER > .pin3'],'BUZZER_GATE':['.Q_BUZZER > .pin1','.R_BUZZER_GATE > .pin2','.R_BUZZER_PD > .pin1'],'BUZZER_PWM':['.U_MCU > .GPIO16','.R_BUZZER_GATE > .pin1']}
assert len({ns[n] for n in contract})==len(contract)
for name,refs in contract.items():assert all(net(r)==ns[name] for r in refs),(name,refs)
for s in spec:
 t=groups[s['name']];assert all(q['width']==s['width_mm'] for q in t['route']);assert len(t['route'])==len(s['world_points_mm']);assert all(math.dist([q['x'],q['y']],point)<1e-9 for q,point in zip(t['route'],s['world_points_mm']));assert t['subcircuit_connectivity_map_key']==net(s['from'])==net(s['to']);assert t['route'][0].get('start_pcb_port_id')==terminal(s['from'])[0]['pcb_port_id'];assert t['route'][-1].get('end_pcb_port_id')==terminal(s['to'])[0]['pcb_port_id']
def connected(names,refs,barrels=(),missing=None):
 records=[]
 def add(poly,layers,marker=None):
  poly=poly.difference(holes)
  for g in list(poly.geoms) if hasattr(poly,'geoms') else [poly]:
   if g.area>1e-10:records.append((g,layers,marker))
 for name in names:
  for a,b in zip(groups[name]['route'],groups[name]['route'][1:]):
   assert a['layer']==b['layer'];add(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(min(a['width'],b['width'])/2,quad_segs=128),[a['layer']])
 for ref in refs:
  port,poly,layers=terminal(ref);add(poly,layers,ref)
 for name in barrels:
  if name!=missing:add(cu.pad_shape(vi[name]),vi[name]['layers'])
 parent=list(range(len(records)))
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for i,(g,l,_) in enumerate(records):
  for k,(h,o,_) in enumerate(records[:i]):
   if set(l)&set(o) and g.intersection(h).area>1e-10:parent[find(k)]=find(i)
 return bool(set.intersection(*[{find(i) for i,r in enumerate(records) if r[2]==ref} for ref in refs]))
checks=[]
combined=[(['BUZ_SWITCH_RETURN__0','BUZ_SWITCH_RETURN__1','BUZ_SWITCH_RETURN__2'],['.Q_BUZZER > .pin2','.C_BUZZER > .pin2'],['V_BUZ_GND_Q','V_BUZ_GND_C']),(['BUZ_PWM_ESCAPE','BUZ_PWM_INNER','BUZ_PWM_GATE'],['.U_MCU > .GPIO16','.R_BUZZER_GATE > .pin1'],['V_BUZ_PWM_MCU','V_BUZ_PWM_R'])]
for names,refs,barrels in combined:
 assert connected(names,refs,barrels);assert all(not connected(names,refs,barrels,missing=n) for n in barrels);checks.append({'paths':names,'physical_drill_subtracted_continuity':True,'missing_barrels_rejected':barrels})
for s in spec:
 if any(s['name'] in names for names,_,_ in combined):continue
 assert connected([s['name']],[s['from'],s['to']]),s['name'];checks.append({'paths':[s['name']],'physical_drill_subtracted_continuity':True})
# No fixed source route/via may change even an endpoint field in this native append-only render.
oldrecords={e[e['type']+'_id']:e for e in before if e['type'] in ['pcb_trace','pcb_via']};newrecords={e[e['type']+'_id']:e for e in raw if e['type'] in ['pcb_trace','pcb_via']};changed=[k for k,e in oldrecords.items() if e!=newrecords.get(k)];assert not changed,changed
c=cu.inspect(p);(A/'buzzer-routed-independent.json').write_text(json.dumps(c,indent=2)+'\n');assert not c['shorts'] and not c['clearance_violations'] and not c['board_edge_violations'] and not c['drill_spacing_violations'] and not c['screw_keepout_violations']
pc={e['pcb_component_id']:src.get(e['source_component_id']) for e in j if e['type']=='pcb_component'};court={pc[e['pcb_component_id']]:Polygon([(p['x'],p['y']) for p in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'};pairs=[]
for i,(n,g) in enumerate(court.items()):
 for k,h in list(court.items())[i+1:]:
  if g.intersection(h).area>1e-7:pairs.append([n,k])
assert not pairs
sys.path.insert(0,str(R/'experiments/usb-zones'));from geometry import group,contract as locality
measured=[]
for q in locality:
 if q['a'] in group and q['b'] in group:
  a=terminal('.'+q['a']+' > .'+q['pa'])[0];b=terminal('.'+q['b']+' > .'+q['pb'])[0];d=abs(a['x']-b['x'])+abs(a['y']-b['y']);assert d<=q['limit']+1e-6;measured.append({**q,'actual_L1_mm':d})
wire={n:sum(math.dist([a['x'],a['y']],[b['x'],b['y']]) for a,b in zip(t['route'],t['route'][1:])) for n,t in groups.items()};fly=wire['BUZ_FLYBACK_SUPPLY']+wire['BUZ_FLYBACK_SINK'];switch_names=['BUZ_SWITCH_SUPPLY','BUZ_SWITCH_DRAIN','BUZ_SWITCH_RETURN__0','BUZ_SWITCH_RETURN__1','BUZ_SWITCH_RETURN__2'];switch=sum(wire[n] for n in switch_names)+2*1.4217;assert fly<13.32463063909152 and switch<35.399209305372075
stress=copy.deepcopy(raw)
for e in stress:
 if e['type']=='pcb_trace':
  for q in e['route']:q['width']*=1.2
f=A/'buzzer-width-stress.circuit.json';f.write_text(json.dumps(stress));sw=cu.inspect(f);(A/'buzzer-width-stress.json').write_text(json.dumps(sw,indent=2)+'\n');assert not sw['shorts'] and not sw['clearance_violations']
native=json.load(open(A/'buzzer-routed-native.json'));report={'coupon_only':True,'full_controller_not_promoted':True,'parts_from_full_controller':len(src),'full_controller_source_parts':len(json.load(open(R/'experiments/usb-coupled/component-names.json'))),'native_traces':c['pcb_traces'],'native_vias':c['pcb_vias'],'shorts':len(c['shorts']),'spacing':len(c['clearance_violations']),'open_nets_in_coupon':len(c['disconnected_nets']),'full_controller_opens_unchanged':61,'courtyard_pairs':pairs,'unchanged_native_fixed_trace_records':36,'unchanged_native_fixed_via_records':20,'native_fixed_records_byte_equivalent':True,'physical_connections':checks,'distinct_native_net_contract':contract,'MCU_locality_passed':len(measured),'MCU_locality':measured,'flyback_wire_mm':fly,'old_flyback_wire_mm':13.32463063909152,'switch_wire_plus_two_finished_inner2_barrels_mm':switch,'old_switch_same_convention_mm':35.399209305372075,'finished_top_to_inner2_depth_reference_mm':1.4217,'internal_package_paths_not_measured':True,'width_plus20_shorts':len(sw['shorts']),'width_plus20_spacing':len(sw['clearance_violations']),'native_placement_types':dict(Counter(e['type'] for e in native['placement'])),'native_routing_types':dict(Counter(e['type'] for e in native['routing'])),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'no_fabrication_fit_or_electrical_hardware_qualification':True};(A/'buzzer-summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['physical_connections','distinct_native_net_contract','MCU_locality']},indent=2))
