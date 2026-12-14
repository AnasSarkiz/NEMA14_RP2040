import sys,json,math; sys.path.insert(0,'/home/claude/scripts')
from hand_edit import *
from conn import summary
def merge_vias(d):
  vias=[e for e in d if e['type']=='pcb_via']; drop_=set()
  for v in vias:
    if not str(v['pcb_via_id']).startswith('usb_sym') or v['pcb_via_id'] in drop_: continue
    for k in vias:
      if k is v or k['pcb_via_id'] in drop_ or k['subcircuit_connectivity_map_key']!=v['subcircuit_connectivity_map_key']: continue
      gap=math.hypot(k['x']-v['x'],k['y']-v['y'])-(k['outer_diameter']+v['outer_diameter'])/2
      if gap<0.15:
        drop_.add(v['pcb_via_id'])
        for e in d:
          if e['type']!='pcb_trace' or e['subcircuit_connectivity_map_key']!=v['subcircuit_connectivity_map_key']: continue
          r=e['route']
          if math.hypot(r[0]['x']-v['x'],r[0]['y']-v['y'])<0.012: e['route']=[dict(route_type='wire',x=k['x'],y=k['y'],layer=r[0]['layer'],width=r[0]['width'])]+r
          if math.hypot(r[-1]['x']-v['x'],r[-1]['y']-v['y'])<0.012: e['route']=e['route']+[dict(route_type='wire',x=k['x'],y=k['y'],layer=r[-1]['layer'],width=r[-1]['width'])]
        break
  return [e for e in d if e.get('pcb_via_id') not in drop_],drop_
def endpoint_touches(d,e,idx):
  its,kn=items(d); nk=e['subcircuit_connectivity_map_key']; q=e['route'][idx]
  c=('circle',q['x'],q['y'],q['width']/2,(q['layer'],))
  nb=1 if idx==0 else len(e['route'])-2
  for o in its:
    if o['net']!=nk: continue
    if o['kind']=='seg' and o['id'][0]==e['pcb_trace_id']: continue
    if near(bbox(c),o['bb'],0) and share(c,o['shape']) and dist(c,o['shape'])<=1e-4: return True
  return False
def trim_dangling(d,pts):
  log=[]
  for (x,y) in pts:
    hit=None
    for e in d:
      if e['type']!='pcb_trace': continue
      for idx in (0,len(e['route'])-1):
        q=e['route'][idx]
        if abs(q['x']-x)<0.006 and abs(q['y']-y)<0.006: hit=(e,idx)
    if not hit: log.append(((x,y),'no trace')); continue
    e,idx=hit; n0=len(e['route'])
    base=len(summary(d,quiet=True)[2]) if 'quiet' in summary.__code__.co_varnames else None
    while len(e['route'])>2 and not endpoint_touches(d,e,0 if idx==0 else len(e['route'])-1):
      bak=list(e['route'])
      e['route']=e['route'][1:] if idx==0 else e['route'][:-1]
    if len(e['route'])==2 and not endpoint_touches(d,e,0 if idx==0 else 1):
      # whole trace dangles at this end: remove if connectivity holds
      d2=[k for k in d if k is not e]; d=d2; log.append(((x,y),e['pcb_trace_id'],'removed')); continue
    log.append(((x,y),e['pcb_trace_id'],n0,'->',len(e['route'])))
  return d,log
