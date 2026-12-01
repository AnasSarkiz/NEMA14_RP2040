"""Regression preserves a rejected real-copper control; no clean or routed-board acceptance claim."""
from pathlib import Path
import json,gzip,subprocess,os,tempfile
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-16'
def load(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
r=load(A/'copper-comparison.json');p=load(A/'preservation.json')
assert p['changed_non_USB_parts']==p['changed_fixed_paths']==p['changed_via_geometry']==[]
assert p['before_after_trace_count']==[45,45] and p['before_after_via_count']==[22,22]
for name in ['API_control','CLI_control']:
 c=r[name];assert c['shorts']==48 and c['clearance_violations']==62 and c['disconnected_nets']==59 and c['drill_spacing_violations']==1
 assert c['pcb_traces']==45 and c['pcb_vias']==22 and c['board_edge_violations']==c['screw_keepout_violations']==0
 assert c['VREG_source_max_mm']==1 and 4.96096<c['VREG_wire_length_mm']<4.96097
 assert r['net_identity_changes'][name]==[]
for q in load(A/'USB-resistor-corridor.json')['rows']:
 assert q['minimum_optimistic_orthogonal_pad_distance_mm']>q['engineering_limit_mm'] and q['necessary_additional_north_strip_mm']>.5986
j=load(A/'routed-control.circuit.json');src={e['source_component_id']:e for e in j if e['type']=='source_component'};nets={e['subcircuit_connectivity_map_key']:e['name'] for e in j if e['type']=='source_net'}
for n in ['J_PD','J_DATA']:
 s=next(e for e in src.values() if e['name']==n);assert s['manufacturer_part_number']=='TYPE-C-31-M-12';pc=next(e for e in j if e['type']=='pcb_component' and e.get('source_component_id')==s['source_component_id']);assert pc['is_allowed_to_be_off_board'] is False
 for e in j:
  if e['type']=='source_port' and e['source_component_id']==s['source_component_id'] and e['name'] in ['DP1','DP2','DM1','DM2']:
   assert nets.get(e.get('subcircuit_connectivity_map_key'))==(None if n=='J_PD' else ('USB_DM' if e['name'].startswith('DM') else 'USB_DP'))
print('PASS: real45-trace/22-via control remains rejected with48shorts/62spacing/59opens, exact copper geometry/endpoints/net identity, active edge and VREG limits. No promotion.')

# Fresh native source and real copper, including the user's CLI entry point. The known errors must remain visible.
import copy,importlib.util
sys=__import__('sys');sys.path.insert(0,str(R/'scripts'))
spec=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(spec);spec.loader.exec_module(cu);pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
def records(data,typ):
 out=copy.deepcopy([e for e in data if e['type']==typ])
 for e in out:
  e.pop('model_obj_url',None);e.pop('model_step_url',None)
 return out
with tempfile.TemporaryDirectory(prefix='nema14-jst-usb-copper-') as tmp:
 temp=Path(tmp)/'fresh.json';env={**os.environ,'NEMA14_USB_ROUTED_OUT':str(temp)}
 subprocess.run(['bun','experiments/usb-clean/render.ts'],cwd=R,env=env,check=True,stdout=subprocess.DEVNULL,timeout=75)
 fresh=json.load(open(temp))
 spec_diff=importlib.util.spec_from_file_location('field_diff',R/'experiments/usb-zones/diagnose-equality.py');field_diff=importlib.util.module_from_spec(spec_diff);spec_diff.loader.exec_module(field_diff)
 for typ in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_trace','pcb_via','cad_component']:field_diff.assert_records(records(j,typ),records(fresh,typ),typ)
 command=[str(R/'node_modules/.bin/tsci'),'build','experiments/usb-clean/candidate.tsx','--routing-disabled','--disable-parts-engine'];result=subprocess.run(command,cwd=R,env={**env,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90);assert result.returncode==1,result.stdout
 cli=load(R/'experiments/usb-clean/dist/candidate/circuit.json')
 for typ in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_plated_hole','pcb_hole','pcb_keepout','pcb_courtyard_outline','pcb_via','cad_component']:assert records(cli,typ)==records(fresh,typ),('CLI',typ)
 for name,path in [('API',temp),('CLI',R/'experiments/usb-clean/dist/candidate/circuit.json')]:
  actual=cu.inspect(path);assert len(actual['shorts'])==48 and len(actual['clearance_violations'])==62 and len(actual['disconnected_nets'])==59 and len(actual['drill_spacing_violations'])==1,name
print('PASS: fresh API and pinned native CLI reproduce actual copper failures; source/physical data exact; no gate suppression or clean-board claim.')
