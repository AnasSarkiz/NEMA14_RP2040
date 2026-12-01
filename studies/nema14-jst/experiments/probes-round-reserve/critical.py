"""Physical shunt pad-cut and actual barrel-inclusive return checks on this candidate."""
from pathlib import Path
import sys,json,math,importlib.util
sys.path.insert(0,'scripts')
from routing_geometry import resolve_copper_nets,pad_cut_topology,shared_outside_pad
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
s=importlib.util.spec_from_file_location('cu','scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);_pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:_pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
j=resolve_copper_nets(json.load(open('artifacts/iteration-24/candidate.circuit.json')));src={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={(src.get(sp[e['source_port_id']]['source_component_id'],''),sp[e['source_port_id']]['name']):e for e in j if e['type']=='pcb_port'};pads={e['pcb_port_id']:e for e in j if e['type']=='pcb_smtpad'};st={e['source_trace_id']:e.get('name') for e in j if e['type']=='source_trace'};via=[e for e in j if e['type']=='pcb_via'];vnames=json.load(open('experiments/original-process/vias.json'));vs={n:next(e for e in via if math.dist([e['x'],e['y']],[q['x'],q['y']])<1e-9) for n,q in vnames.items() if not n.startswith('V_BUZ')}
def group(n):return [e for e in j if e['type']=='pcb_trace' and (st[e['source_trace_id']]==n or st[e['source_trace_id']].startswith(n+'__'))]
def shapes(ts):
 out={}
 for t in ts:
  for a,b in zip(t['route'],t['route'][1:]):
   if a['layer']==b['layer']:out.setdefault(a['layer'],[]).append(LineString([(a['x'],a['y']),(b['x'],b['y'])]).buffer(min(a['width'],b['width'])/2,quad_segs=128))
 return {l:unary_union(v) for l,v in out.items()}
pickups=[]
for phase in 'AB':
 for pole,pin,target,power in [('POS','pin1',('U_DRV','OUT1A' if phase=='A' else 'OUT2A'),'DRV'),('NEG','pin2',('J_MOTOR',phase+'_PLUS'),'COIL')]:
  name=f'KELVIN_{phase}_{pole}';p=ports['R_SHUNT_'+phase,pin];pad=cu.pad_shape(pads[p['pcb_port_id']]);amp=ports['U_I'+phase,'IN_'+pole];net=sp[p['source_port_id']]['subcircuit_connectivity_map_key'];topology=pad_cut_topology(j,net,p['pcb_port_id'],amp['pcb_port_id'],ports[target]['pcb_port_id'],pad,'top',cu.pad_shape);shared=shared_outside_pad(shapes(group(name)),shapes(group(f'POWER_{phase}_{power}')),pad,'top');assert topology['actual_shunt_pad_is_required_pickup'] and shared<1e-8
  pickups.append({'branch':name,'shared_planar_winding_copper_outside_pad_mm2':shared,**topology})
returns=[]
for phase in 'AB':
 ts=[t for suffix in ['TOP','INNER','EP'] for t in group('RETURN_'+phase+'_'+suffix)];assert len(ts)==3 and all(n['width']==.6 for t in ts for n in t['route']);wire=sum(math.dist([a['x'],a['y']],[b['x'],b['y']]) for t in ts for a,b in zip(t['route'],t['route'][1:]));end=group('RETURN_'+phase+'_TOP')[0]['route'][-1];start=group('RETURN_'+phase+'_EP')[0]['route'][0];access=math.dist([end['x'],end['y']],[vs['V_G'+phase]['x'],vs['V_G'+phase]['y']])+math.dist([start['x'],start['y']],[vs['V_STAR_'+phase]['x'],vs['V_STAR_'+phase]['y']]);total=wire+access+2*(.035/2+.1164+.0152/2);assert total<=5
 returns.append({'phase':phase,'wire_mm':wire,'axis_access_mm':access,'barrel_inclusive_mm':total,'width_mm':.6,'limit_mm':5,'geometry_net_and_all_original_drills_preserved_from_drill_subtracted_continuity_control':True})
Path('artifacts/iteration-24/critical.json').write_text(json.dumps({'four_actual_pad_pickups':pickups,'returns':returns,'not_fabrication_qualification':True},indent=2)+'\n');print('four real shunt pad cuts; two .60mm returns',returns)
