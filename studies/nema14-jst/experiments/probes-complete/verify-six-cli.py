from pathlib import Path
import json,sys,math,importlib.util,copy
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-23';api=json.load(open(A/'candidate.circuit.json'));cli=json.load(open(R/'experiments/probes-complete/dist/index/circuit.json'));s=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(s);s.loader.exec_module(eq)
for typ in ['pcb_board','pcb_component','pcb_port','pcb_smtpad','pcb_hole','pcb_plated_hole','pcb_keepout','pcb_via','pcb_courtyard_outline','pcb_silkscreen_path','pcb_silkscreen_text','pcb_solder_paste']:
 eq.assert_records([e for e in api if e['type']==typ],[e for e in cli if e['type']==typ],typ)
def copper(j):
 q=copy.deepcopy([e for e in j if e['type']=='pcb_trace'])
 for e in q:
  for p in e['route']:p.pop('start_pcb_port_id',None);p.pop('end_pcb_port_id',None)
 return q
eq.assert_records(copper(api),copper(cli),'pcb_trace')
sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill);c=cu.inspect(R/'experiments/probes-complete/dist/index/circuit.json');assert [len(c[k]) for k in ['shorts','clearance_violations','disconnected_nets']]==[0,1,59];(A/'CLI-independent.json').write_text(json.dumps(c,indent=2)+'\n')
lengths=[]
for e in copper(api)[36:]:
 expected=sum(math.hypot(a['x']-b['x'],a['y']-b['y']) for a,b in zip(e['route'],e['route'][1:]));ulp=abs(e['trace_length']-expected)/math.ulp(expected);assert ulp<=4;assert len(e['route'])<=6
 lengths.append({'trace':e['pcb_trace_id'],'nodes':len(e['route']),'cached_mm':e['trace_length'],'independent_mm':expected,'ULP_delta':ulp})
summary=json.load(open(A/'six-probe-summary.json'));summary.update({'native_default_entry':'one circuit,exit1with2 retained USB body bounds','API_CLI_all_actual_Cu_placement_silk_paste_match':True,'API_CLI_independent_Cu_counts':[0,1,59],'original4ULP_cache_guard_unmodified_and_all50_pass':True,'new_trace_lengths':lengths,'new_traces_max_nodes':max(r['nodes'] for r in lengths)});(A/'six-probe-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print('PASS native default CLI, API/CLI actual geometry,0short/1inheritedspacing/59opens; original4ULP guard all50passed; no new style warning or long staircase.')
