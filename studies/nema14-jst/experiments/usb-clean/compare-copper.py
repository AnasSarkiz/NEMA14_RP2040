from pathlib import Path
import json,gzip,importlib.util,sys,tempfile
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);f=cu.pad_shape;cu.pad_shape=lambda e,drill=False:f({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
def read(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
paths={'prior':R/'artifacts/iteration-14/candidate.circuit.json','API_control':R/'artifacts/iteration-16/routed-control.circuit.json','CLI_control':R/'experiments/usb-clean/dist/candidate/circuit.json'};out={};netmaps={}
for name,p in paths.items():
 raw=p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes());j=json.loads(raw)
 with tempfile.NamedTemporaryFile(suffix='.json') as temp:
  temp.write(raw);temp.flush();q=cu.inspect(temp.name)
 out[name]={k:(len(v) if isinstance(v,list) else v) for k,v in q.items() if k in ['pcb_traces','pcb_vias','shorts','clearance_violations','disconnected_nets','board_edge_violations','drill_spacing_violations','screw_keepout_violations']}
 (R/'artifacts/iteration-16'/(name+'-independent.json')).write_text(json.dumps(q,indent=2)+'\n')
 jj=resolve_copper_nets(j);st={e['source_trace_id']:e.get('name') for e in jj if e['type']=='source_trace'};ns={e['subcircuit_connectivity_map_key']:e['name'] for e in jj if e['type']=='source_net'};netmaps[name]={st[e['source_trace_id']]:ns.get(e.get('subcircuit_connectivity_map_key'),e.get('subcircuit_connectivity_map_key')) for e in jj if e['type']=='pcb_trace'}
 r=next(e for e in jj if e['type']=='pcb_trace' and st[e['source_trace_id']]=='VREG_GROUND_LOOP');out[name]['VREG_wire_length_mm']=r['trace_length'];out[name]['VREG_source_max_mm']=next(e['max_length'] for e in jj if e['type']=='source_trace' and e.get('name')=='VREG_GROUND_LOOP')
out['net_identity_changes']={name:[n for n,v in netmaps['prior'].items() if netmaps[name][n]!=v] for name in ['API_control','CLI_control']};out['no_clean_board_claim']=True;(R/'artifacts/iteration-16/copper-comparison.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));assert all(not v for v in out['net_identity_changes'].values())
