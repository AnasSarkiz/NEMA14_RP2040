import sys,json,math,copy; sys.path.insert(0,'/home/claude/scripts')
from conn import *
d=load('/home/claude/work/stage5.json')
P=(2.3,7.5,5.6,8.5)
def seg_in(a,b):
  # sample segment
  for k in range(21):
    t=k/20; x=a['x']+(b['x']-a['x'])*t; y=a['y']+(b['y']-a['y'])*t
    if P[0]<=x<=P[2] and P[1]<=y<=P[3]: return True
  return False
kn={e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'}
out=[];cut=0
for e in d:
  if e['type']=='pcb_trace' and kn.get(e['subcircuit_connectivity_map_key'])!='GND' and not e['pcb_trace_id'].startswith('usb_sym'):
    r=e['route'];bad={i for i in range(len(r)-1) if r[i]['layer']!='top' and seg_in(r[i],r[i+1])}
    if bad:
      pieces=[];cur=[r[0]]
      for i in range(len(r)-1):
        if i in bad:
          if len(cur)>1: pieces.append(cur)
          cur=[r[i+1]]; cut+=1
        else: cur.append(r[i+1])
      if len(cur)>1: pieces.append(cur)
      for k,p in enumerate(pieces):
        n=copy.deepcopy(e); n['pcb_trace_id']=f"{e['pcb_trace_id']}_k{k}"; n['route']=p
        n['pcb_port_ids']=[q.get(kk) for q in p for kk in('start_pcb_port_id','end_pcb_port_id') if q.get(kk)]
        out.append(n)
      print('cut',kn.get(e['subcircuit_connectivity_map_key']),e['pcb_trace_id'],sorted(bad))
      continue
  out.append(e)
json.dump(out,open('/home/claude/work/stage6.json','w'))
its,kn2=items(out); sites=[]
x=2.3
while x<=5.6:
  y=7.6
  while y<=8.5:
    v=('circle',x,y,0.225,ALL)
    if all(not(near(bbox(v),o['bb'],0.25 if o['kind']=='pcb_hole' else 0.15) and dist(v,o['shape'])<(0.25 if o['kind']=='pcb_hole' else 0.15)) for o in its if not(o['kind']=='seg' and kn2.get(o['net']) in ('PD_GOOD','STEP','LED_B','TEMP_SCL') and 'top' in layers(o['shape']))): sites.append((round(x,2),round(y,2)))
    y+=0.05
  x+=0.05
best=[]
for s in sorted(sites):
  if all(math.hypot(s[0]-b[0],s[1]-b[1])>=0.6 for b in best): best.append(s)
print('pocket sites',len(sites),'independent',best)
summary(out)
