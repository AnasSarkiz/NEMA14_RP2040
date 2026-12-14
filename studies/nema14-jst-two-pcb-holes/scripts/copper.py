import sys; sys.path.insert(0,'/home/claude/scripts')
from geom import *
def items(d):
  src,pc,cid,sp,pp,net=maps(d)
  keyname={e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'}
  out=[]
  for e in d:
    t=e['type']
    if t in('pcb_smtpad','pcb_plated_hole'):
      p=pp.get(e.get('pcb_port_id'));k=None
      if p: k=sp[p['source_port_id']].get('subcircuit_connectivity_map_key')
      s=pad_shape(e)
      if s: out.append(dict(id=e.get('pcb_smtpad_id') or e.get('pcb_plated_hole_id'),kind=t,shape=s,net=k,comp=pc.get(e.get('pcb_component_id')),el=e))
    elif t=='pcb_via': out.append(dict(id=e['pcb_via_id'],kind=t,shape=pad_shape(e),net=e.get('subcircuit_connectivity_map_key'),comp=None,el=e))
    elif t=='pcb_hole': out.append(dict(id=e['pcb_hole_id'],kind=t,shape=pad_shape(e),net='__NPTH__'+e['pcb_hole_id'],comp=pc.get(e.get('pcb_component_id')),el=e))
    elif t=='pcb_trace':
      for i,s in trace_segs(e): out.append(dict(id=(e['pcb_trace_id'],i),kind='seg',shape=s,net=e.get('subcircuit_connectivity_map_key'),comp=None,el=e))
  for it in out: it['bb']=bbox(it['shape'])
  return out,keyname
def near(a,b,m):
  return not(a[2]+m<b[0] or b[2]+m<a[0] or a[3]+m<b[1] or b[3]+m<a[1])
def share(a,b): return bool(set(layers(a))&set(layers(b)))
def violations(its,clear=0.15,only=None,hole_clear=0.2):
  """only: set of item ids to check against all; returns list (dist,a,b)"""
  res=[]
  A=[i for i in its if only is None or i['id'] in only]
  for a in A:
    for b in its:
      if a is b or (only is not None and b['id'] in only and id(b)<id(a)): continue
      if a['net'] is not None and a['net']==b['net']: continue
      if a['comp'] and a['comp']==b['comp'] and (a['kind']!='seg' and b['kind']!='seg'): continue
      c=hole_clear if 'pcb_hole' in (a['kind'],b['kind']) else clear
      if not near(a['bb'],b['bb'],c) or not share(a['shape'],b['shape']): continue
      dd=dist(a['shape'],b['shape'])
      if dd<c-1e-6: res.append((round(dd,4),a,b))
  return res
