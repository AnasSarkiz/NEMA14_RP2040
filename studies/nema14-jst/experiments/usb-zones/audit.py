from pathlib import Path
import json,gzip,sys,importlib.util,math
from shapely.geometry import Polygon,Point,box
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-17';sys.path.insert(0,str(R/'scripts'));from routing_geometry import resolve_copper_nets
s=importlib.util.spec_from_file_location('cu',R/'scripts/inspect-copper.py');cu=importlib.util.module_from_spec(s);s.loader.exec_module(cu);pad=cu.pad_shape;cu.pad_shape=lambda e,drill=False:pad({**e,'x':e.get('x',0),'y':e.get('y',0)},drill)
def read(p):return json.loads(p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes()))
j=read(A/'candidate.circuit.json');old=read(R/'artifacts/iteration-16/routed-control.circuit.json');report=cu.inspect(A/'candidate.circuit.json');(A/'candidate-independent.json').write_text(json.dumps(report,indent=2)+'\n')
src={e['source_component_id']:e['name'] for e in j if e['type']=='source_component'};pc={e['pcb_component_id']:src.get(e['source_component_id']) for e in j if e['type']=='pcb_component'};courts={pc[e['pcb_component_id']]:Polygon([(v['x'],v['y']) for v in e['outline']]) for e in j if e['type']=='pcb_courtyard_outline' and e['layer']=='top'};pairs=[];screws=[]
for i,(n,g) in enumerate(courts.items()):
 for k,h in list(courts.items())[i+1:]:
  area=g.intersection(h).area
  if area>1e-7:pairs.append({'a':n,'b':k,'area_mm2':area})
 for hx in [-13,13]:
  for hy in [-13,13]:
   d=g.distance(Point(hx,hy))
   if d<3.2-1e-6:screws.append({'part':n,'screw':[hx,hy],'nearest_mm':d})
def routes(j):
 j=resolve_copper_nets(j);st={e['source_trace_id']:e.get('name') for e in j if e['type']=='source_trace'};ns={e['subcircuit_connectivity_map_key']:e['name'] for e in j if e['type']=='source_net'}
 return {st[e['source_trace_id']]:{'route':[{k:v for k,v in n.items() if k not in ['start_pcb_port_id','end_pcb_port_id']} for n in e['route']],'length':e.get('trace_length'),'net':ns.get(e.get('subcircuit_connectivity_map_key'))} for e in j if e['type']=='pcb_trace'}
a,z=routes(old),routes(j);changed=[n for n,r in z.items() if a.get(n)!=r];removed=[n for n in a if n not in z]
newvia=[{k:e[k] for k in ['x','y','layers','hole_diameter','outer_diameter']} for e in j if e['type']=='pcb_via'];oldvia=[{k:e[k] for k in ['x','y','layers','hole_diameter','outer_diameter']} for e in old if e['type']=='pcb_via'];viachange=[e for e in newvia if e not in oldvia]
sp={e['source_port_id']:e for e in j if e['type']=='source_port'};ports={(src.get(sp[e['source_port_id']]['source_component_id'],sp[e['source_port_id']]['source_component_id']),sp[e['source_port_id']]['name']):(e['x'],e['y']) for e in j if e['type']=='pcb_port'};local=[]
for c in read(R/'scripts/locality-contract.json'):
 p,q=ports[c['a'],c['pa']],ports[c['b'],c['pb']];d=sum(abs(x-y) for x,y in zip(p,q));local.append({**c,'distance_mm':d,'pass':d<=c['limit']+1e-6})
(A/'native-pad-locality.json').write_text(json.dumps(local,indent=2)+'\n');summary={'trace_count':report['pcb_traces'],'via_count':report['pcb_vias'],'shorts':len(report['shorts']),'spacing':len(report['clearance_violations']),'drill':len(report['drill_spacing_violations']),'copper_edge':len(report['board_edge_violations']),'screw_copper':len(report['screw_keepout_violations']),'open_nets':len(report['disconnected_nets']),'top_courtyard_pairs':pairs,'courtyard_screw_incursions':screws,'changed_retained_trace_geometry_width_layer_net':changed,'removed_trace_names':removed,'changed_retained_vias':viachange,'locality_passed':sum(q['pass'] for q in local),'locality_total':len(local),'routing_not_extended':True,'not_accepted':True};(A/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));native=read(A/'candidate-native.json');print('native placement',json.dumps(native['placement'],indent=2));print('short examples',json.dumps(report['shorts'][:4],indent=2))
