import sys,json,math; sys.path.insert(0,'/home/claude/scripts')
from hand_edit import *
from geom import ALL
def vias_in_pads(d,only_new=True):
  its,kn=items(d); pads=[i for i in its if i['kind']=='pcb_smtpad']; out=[]
  for v in [e for e in d if e['type']=='pcb_via']:
    if only_new and not str(v['pcb_via_id']).startswith('usb_sym'): continue
    h=('circle',v['x'],v['y'],v.get('hole_diameter',0.3)/2,('top','bottom'))
    for p in pads:
      if near(bbox(h),p['bb'],0) and dist(h,p['shape'])<0.02: out.append((v,p)); break
  return out
def fix(d,v,p,R=1.6,step=0.025,tag='db',hole_gap=None):
  its,kn=items(d); nk=v['subcircuit_connectivity_map_key']; net=kn[nk]
  vid=v['pcb_via_id']
  # traces touching via
  touch=[]
  for e in d:
    if e['type']!='pcb_trace' or e['subcircuit_connectivity_map_key']!=nk: continue
    r=e['route']
    for idx in (0,len(r)-1):
      if math.hypot(r[idx]['x']-v['x'],r[idx]['y']-v['y'])<0.012: touch.append((e,idx,r[idx]['layer'],r[idx]['width']))
  others=[i for i in its if i['id']!=vid and not (i['kind']=='seg' and False)]
  od=v['outer_diameter']; best=None
  n=int(R/step)
  for i in range(-n,n+1):
    for j in range(-n,n+1):
      x=v['x']+i*step; y=v['y']+j*step; dd=math.hypot(x-v['x'],y-v['y'])
      if dd>R or (best and dd>=best[0]): continue
      vs=('circle',x,y,od/2,ALL)
      if hole_gap is None:
        if dist(vs,p['shape'])<0.10: continue
      elif dist(('circle',x,y,v.get('hole_diameter',0.3)/2,ALL),p['shape'])<hole_gap: continue
      shapes=[vs,('seg',p['el']['x'],p['el']['y'],x,y,0.085,('top',))]
      for e,idx,L,w in touch:
        if L!='top': shapes.append(('seg',v['x'],v['y'],x,y,w/2,(L,)))
      ok=True
      for o in others:
        if o['net']==nk and o['kind']!='pcb_smtpad': continue
        if o['net']==nk and o['kind']=='pcb_smtpad' and o is p: continue
        c=0.251 if o['kind'] in('pcb_hole',) else 0.151
        for s in shapes:
          if s is vs and o['net']==nk: cc=0.10
          elif o['net']==nk: continue
          else: cc=c
          if near(bbox(s),o['bb'],cc) and share(s,o['shape']) and dist(s,o['shape'])<cc: ok=False;break
        if not ok: break
      if ok: best=(dd,x,y)
  if not best: return d,None
  _,x,y=best
  d=[e for e in d if e.get('pcb_via_id')!=vid]
  d.append(V(d,f'usb_sym_{tag}_v',net,round(x,4),round(y,4),od,v.get('hole_diameter',0.3)))
  for e,idx,L,w in touch:
    pt=dict(route_type='wire',x=round(x,4),y=round(y,4),layer=L,width=w)
    if idx==0: e['route']=[pt]+e['route']
    else: e['route']=e['route']+[pt]
  t=T(d,f'usb_sym_{tag}_t',net,[(p['el']['x'],p['el']['y']),(round(x,4),round(y,4))],0.17,port=p['el'].get('pcb_port_id'))
  if v.get('source_trace_id'): t['source_trace_id']=v['source_trace_id']
  d.append(t)
  return d,(round(best[0],2),round(x,3),round(y,3))
