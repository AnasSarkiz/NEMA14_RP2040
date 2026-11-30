"""Native API+CLI regression of a rejected improved-placement study, never acceptance."""
from pathlib import Path
import json,gzip,os,copy,tempfile,subprocess,importlib.util,math,sys
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-17';sys.path.insert(0,str(R/'scripts'))
def load(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
def records(j,typ):
 out=copy.deepcopy([e for e in j if e['type']==typ])
 for e in out:e.pop('model_obj_url',None);e.pop('model_step_url',None)
 return out
s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
archived=load(A/'candidate.circuit.json');summary=load(A/'summary.json');assert summary['shorts']==0 and summary['spacing']==1 and summary['open_nets']==61 and summary['trace_count']==36 and summary['via_count']==20
assert summary['top_courtyard_pairs']==summary['courtyard_screw_incursions']==summary['changed_retained_trace_geometry_width_layer_net']==summary['changed_retained_vias']==[]
assert len(summary['removed_trace_names'])==9 and all(n.startswith('BUZ_') for n in summary['removed_trace_names']);assert summary['locality_passed']==47 and summary['locality_total']==59 and summary['not_accepted']
critical=load(A/'critical.json');assert len(critical['four_actual_pad_pickups'])==4 and all(q['actual_shunt_pad_is_required_pickup'] for q in critical['four_actual_pad_pickups']);assert all(q['barrel_inclusive_mm']<=5 and q['width_mm']==.6 for q in critical['returns'])
board=next(e for e in archived if e['type']=='pcb_board');assert board['width']==board['height']==35 and board['min_trace_to_pad_edge_clearance']==.15 and board['min_board_edge_clearance']==.25
sc={e['source_component_id']:e['name'] for e in archived if e['type']=='source_component'}
for e in archived:
 if e['type']=='pcb_via':assert e['hole_diameter']==.3 and e['outer_diameter']==.55
 if e['type']=='pcb_component' and sc.get(e.get('source_component_id')) in ['J_PD','J_DATA']:assert e['is_allowed_to_be_off_board'] is False
 if e['type']=='pcb_component' and sc.get(e.get('source_component_id'))=='U_ENCODER':assert e['layer']=='bottom' and e['do_not_place']
# Redundant length-cache ULP handling must never conceal any physical coordinate mutation.
a=records(archived,'pcb_trace');b=copy.deepcopy(a);b[0]['route'][0]['x']=math.nextafter(b[0]['route'][0]['x'],math.inf)
try:eq.assert_records(a,b,'pcb_trace')
except AssertionError:pass
else:raise AssertionError('Representable copper mutation accepted')
with tempfile.TemporaryDirectory(prefix='nema14-jst-zones-') as temp:
 p=Path(temp)/'fresh.json';env={**os.environ,'NEMA14_ZONES_OUT':str(p)};subprocess.run(['bun','experiments/usb-zones/render.ts'],cwd=R,env=env,check=True,stdout=subprocess.DEVNULL,timeout=75);fresh=load(p)
 for typ in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_trace','pcb_via','cad_component']:eq.assert_records(records(archived,typ),records(fresh,typ),typ)
 result=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','experiments/usb-zones/candidate.tsx','--routing-disabled','--disable-parts-engine'],cwd=R,env={**env,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90);assert result.returncode==1,result.stdout
 cli=load(R/'experiments/usb-zones/dist/candidate/circuit.json')
 for typ in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_via','cad_component']:eq.assert_records(records(fresh,typ),records(cli,typ),typ)
 # CLI does not apply the API's explicitly proven terminal-contact annotations.
 def physical_traces(data):
  q=records(data,'pcb_trace')
  for e in q:
   for n in e['route']:n.pop('start_pcb_port_id',None);n.pop('end_pcb_port_id',None)
  return q
 eq.assert_records(physical_traces(fresh),physical_traces(cli),'pcb_trace')
 for name,path in [('API',p),('CLI',R/'experiments/usb-zones/dist/candidate/circuit.json')]:
  q=cu.inspect(path);assert len(q['shorts'])==0 and len(q['clearance_violations'])==1 and len(q['disconnected_nets'])==61,name
  assert not q['board_edge_violations'] and not q['drill_spacing_violations'] and not q['screw_keepout_violations'],name
print('PASS: fresh API+native CLI; 101 top courtyards without overlaps, 36 exact retained traces/20 original-hole vias, four shunt-pad cuts/two returns; 0 shorts/1 spacing/61 opens. Rejected, 9 buzzer paths intentionally absent, full locality/DFM retained.')
