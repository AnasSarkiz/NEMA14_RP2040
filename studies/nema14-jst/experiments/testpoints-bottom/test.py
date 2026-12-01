"""Full-board native API/CLI regression for bottom test lands, not routing acceptance."""
from pathlib import Path
import sys,json,gzip,subprocess,os,importlib.util,copy
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-19'
def read(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
def run(args):subprocess.run(args,cwd=R,check=True,stdout=subprocess.DEVNULL,timeout=90)
s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
def records(j,t):
 q=copy.deepcopy([e for e in j if e['type']==t])
 for e in q:e.pop('model_obj_url',None);e.pop('model_step_url',None)
 return q
archive=read(A/'candidate.circuit.json');marks=read(R/'experiments/testpoints-bottom/marks.json');run(['bun','experiments/testpoints-bottom/generate-marks.ts']);assert marks==read(R/'experiments/testpoints-bottom/marks.json')
run(['bun','experiments/usb-zones/render.ts']);run(['bun','experiments/testpoints-bottom/render.ts']);fresh=read(A/'candidate.circuit.json')
for t in ['source_component','source_port','source_net','source_trace','pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_courtyard_outline','pcb_keepout','pcb_trace','pcb_via','cad_component','pcb_silkscreen_path','pcb_silkscreen_text']:eq.assert_records(records(archive,t),records(fresh,t),t)
run([sys.executable,'experiments/testpoints-bottom/audit.py']);run(['bun','experiments/testpoints-bottom/encoder-render.ts']);run([sys.executable,'experiments/testpoints-bottom/encoder-access.py'])
result=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','experiments/testpoints-bottom/candidate.tsx','--routing-disabled','--disable-parts-engine'],cwd=R,env={**os.environ,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90);(A/'native-cli.log').write_text(result.stdout);assert result.returncode==1,result.stdout;cli=read(R/'experiments/testpoints-bottom/dist/candidate/circuit.json')
for t in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_courtyard_outline','pcb_keepout','pcb_via','cad_component','pcb_silkscreen_path','pcb_silkscreen_text']:eq.assert_records(records(fresh,t),records(cli,t),t)
def physical(j):
 q=records(j,'pcb_trace')
 for e in q:
  for v in e['route']:v.pop('start_pcb_port_id',None);v.pop('end_pcb_port_id',None)
 return q
eq.assert_records(physical(fresh),physical(cli),'pcb_trace')
sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill);c=cu.inspect(R/'experiments/testpoints-bottom/dist/candidate/circuit.json');assert [len(c[k]) for k in ['shorts','clearance_violations','disconnected_nets']]==[0,1,61];assert not c['board_edge_violations'] and not c['drill_spacing_violations'] and not c['screw_keepout_violations'];(A/'CLI-independent.json').write_text(json.dumps(c,indent=2)+'\n')
run([sys.executable,'experiments/testpoints-bottom/underside-bodies.py'])
entry=subprocess.run([str(R/'node_modules/.bin/tsci'),'build','--routing-disabled','--disable-parts-engine'],cwd=R/'experiments/testpoints-bottom',env={**os.environ,'XDG_CONFIG_HOME':str(R/'.config')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90);(A/'default-entry-cli.log').write_text(entry.stdout);assert entry.returncode==1 and 'Building 1 file(s)' in entry.stdout
entry_json=read(R/'experiments/testpoints-bottom/dist/index/circuit.json')
for t in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_courtyard_outline','pcb_keepout','pcb_via','cad_component','pcb_silkscreen_path','pcb_silkscreen_text']:eq.assert_records(records(fresh,t),records(entry_json,t),t)
eq.assert_records(physical(fresh),physical(entry_json),'pcb_trace');entry_c=cu.inspect(R/'experiments/testpoints-bottom/dist/index/circuit.json');(A/'default-entry-CLI-independent.json').write_text(json.dumps(entry_c,indent=2)+'\n');assert [len(entry_c[k]) for k in ['shorts','clearance_violations','disconnected_nets']]==[0,1,61]
summary=read(A/'summary.json');assert summary['native_placement_types']=={'pcb_component_outside_board_error':2};assert summary['native_routing_types']=={'pcb_port_not_connected_error':302,'pcb_trace_too_long_error':1,'pcb_pad_pad_clearance_error':1}
print('PASS: full board, all7 native test lands and role marks bottom; net graph and XY/diameter unchanged;36 exact fixed traces/20 vias, no transitions needed for previously isolated test lands; no new shorts/spacing/underside overlaps. Native API/CLI0 shorts/1 inherited spacing/61 inherited open nets,2 USB bounds and VREG diagnostics retained. Not fabrication ready; motor/fixture access unverified.')
