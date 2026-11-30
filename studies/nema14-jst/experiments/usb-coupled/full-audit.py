"""Rejected complete-population placement/copper comparison, not promotion."""
from pathlib import Path
import json,sys,importlib.util,hashlib,gzip
from collections import Counter
from shapely.geometry import Polygon
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-18';sys.path.insert(0,str(R/'scripts'));s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pd=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pd({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
p=A/'full-candidate.circuit.json';j=json.load(open(p));c=cu.inspect(p);(A/'full-independent.json').write_text(json.dumps(c,indent=2)+'\n');sc={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pc={e['pcb_component_id']:sc.get(e['source_component_id'],e['source_component_id']) for e in j if e['type']=='pcb_component'};cs={pc[e['pcb_component_id']]:Polygon([(p['x'],p['y']) for p in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'};pairs=[]
for i,(n,g) in enumerate(cs.items()):
 for k,h in list(cs.items())[i+1:]:
  if g.intersection(h).area>1e-7:pairs.append({'a':n,'b':k,'intersection_mm2':g.intersection(h).area})
base=R/'artifacts/iteration-17/candidate.circuit.json';old=json.loads(base.read_bytes() if base.exists() else gzip.decompress(Path(str(base)+'.gz').read_bytes()));fixed={e[e['type']+'_id']:e for e in old if e['type'] in ['pcb_trace','pcb_via']};current={e[e['type']+'_id']:e for e in j if e['type'] in ['pcb_trace','pcb_via']};changed=[k for k,e in fixed.items() if current.get(k)!=e];
if changed:
 diagnostic=importlib.util.spec_from_file_location('eq',R/'experiments/usb-zones/diagnose-equality.py');eq=importlib.util.module_from_spec(diagnostic);diagnostic.loader.exec_module(eq);differences=[eq.first_diff(fixed[k],current.get(k),k) for k in changed];raise AssertionError(json.dumps(differences,sort_keys=True))
native=json.load(open(A/'full-native.json'));out={'promoted':False,'complete_population':True,'unchanged_native_fixed_traces':36,'unchanged_native_fixed_vias':20,'source_parts':len(sc),'native_traces':c['pcb_traces'],'native_vias':c['pcb_vias'],'shorts':len(c['shorts']),'spacing':len(c['clearance_violations']),'opens':len(c['disconnected_nets']),'edge':len(c['board_edge_violations']),'drill_spacing':len(c['drill_spacing_violations']),'screw_copper':len(c['screw_keepout_violations']),'courtyard_conflicts':pairs,'native_placement_types':dict(Counter(e['type'] for e in native['placement'])),'native_routing_types':dict(Counter(e['type'] for e in native['routing'])),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()};(A/'full-summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
