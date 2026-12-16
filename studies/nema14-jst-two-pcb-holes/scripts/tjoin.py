import json,sys,math
d=json.load(open(sys.argv[1])); pts=[tuple(map(float,p.split(','))) for p in sys.argv[3:]]
def proj(px,py,a,b):
  dx,dy=b['x']-a['x'],b['y']-a['y']; L=dx*dx+dy*dy
  t=0 if L==0 else max(0,min(1,((px-a['x'])*dx+(py-a['y'])*dy)/L)); return a['x']+t*dx,a['y']+t*dy,t
for (px,py) in pts:
  done=False; owner=None
  for e in d:
    if e['type']!='pcb_trace' or done: continue
    r=e['route']
    if any(abs(p['x']-px)<1e-3 and abs(p['y']-py)<1e-3 for p in (r[0],r[-1])): owner=e
  for e in d:
    if e['type']!='pcb_trace' or done: continue
    r=e['route']
    for i in range(len(r)-1):
      a,b=r[i],r[i+1]
      if a.get('layer')!=b.get('layer'): continue
      x,y,t=proj(px,py,a,b)
      if owner is not None and e.get('subcircuit_connectivity_map_key')!=owner.get('subcircuit_connectivity_map_key'): continue
      if 0<t<1 and math.hypot(x-px,y-py)<a.get('width',0.15)/2+0.02 and not (e is owner):
        n=dict(a); n['x'],n['y']=px,py
        for k in ('start_pcb_port_id','end_pcb_port_id'): n.pop(k,None)
        r.insert(i+1,n); done=True; print('joined at',e['pcb_trace_id']); break
  if not done: print('no seg for',px,py)
json.dump(d,open(sys.argv[2],'w'))
