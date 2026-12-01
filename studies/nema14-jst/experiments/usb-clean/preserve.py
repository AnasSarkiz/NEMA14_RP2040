from pathlib import Path
import json,gzip,sys,hashlib
R=Path(__file__).resolve().parents[2];A=R/'artifacts/iteration-16';old=json.loads(gzip.decompress((R/'artifacts/iteration-14/candidate.circuit.json.gz').read_bytes()));q=A/'routed-control.circuit.json';new=json.loads(q.read_bytes() if q.exists() else gzip.decompress(Path(str(q)+'.gz').read_bytes()))
def owners(j):return {e['source_component_id']:e['name'] for e in j if e['type']=='source_component'}
def parts(j):
 s=owners(j);return {s[e['source_component_id']]:{k:v for k,v in e.items() if k not in ['pcb_component_id','source_component_id','subcircuit_id']} for e in j if e['type']=='pcb_component' and e.get('source_component_id') in s}
def paths(j):
 st={e['source_trace_id']:e.get('name') for e in j if e['type']=='source_trace'};so=owners(j)
 for e in j:
  if e['type']=='source_manually_placed_via':so[e['source_manually_placed_via_id']]=e['source_manually_placed_via_id']
 sp={e['source_port_id']:so[e['source_component_id']]+'.'+e['name'] for e in j if e['type']=='source_port'};pp={e['pcb_port_id']:sp[e['source_port_id']] for e in j if e['type']=='pcb_port'}
 def route(e):
  out=[]
  for q in e['route']:
   r=dict(q)
   for k in ['start_pcb_port_id','end_pcb_port_id']:
    if k in r:r[k]=pp[r[k]]
   out.append(r)
  return out
 return {st[e['source_trace_id']]:{'route':route(e),'length':e.get('trace_length')} for e in j if e['type']=='pcb_trace'}

a,z=parts(old),parts(new);pa,pz=paths(old),paths(new);r={'changed_non_USB_parts':[n for n,p in a.items() if n not in ['J_PD','J_DATA'] and p!=z[n]],'changed_fixed_paths':[n for n,p in pa.items() if p!=pz[n]],'port_annotation_IDs_compared_by_actual_owner_and_pin':True,'before_after_trace_count':[len(pa),len(pz)],'before_after_via_count':[sum(e['type']=='pcb_via' for e in j) for j in [old,new]],'changed_via_geometry':[(a['pcb_via_id'],b['pcb_via_id']) for a,b in zip([e for e in old if e['type']=='pcb_via'],[e for e in new if e['type']=='pcb_via']) if {k:a[k] for k in ['x','y','hole_diameter','outer_diameter','layers','from_layer','to_layer']}!={k:b[k] for k in ['x','y','hole_diameter','outer_diameter','layers','from_layer','to_layer']}]};(A/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if 'drill_geometry' not in k})
