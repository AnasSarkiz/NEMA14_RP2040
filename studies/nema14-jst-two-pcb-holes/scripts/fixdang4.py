import json,sys,subprocess,math
sys.path.insert(0,'/home/claude/scripts')
from conn import *
d=load(sys.argv[1])
def splits(d):
  bn,_=components(d); return sum(1 for v in bn.values() if len(v)>1)
def dang(d):
  json.dump(d,open('/tmp/fd4.json','w'))
  return json.loads(subprocess.run(['bun','dang.mjs','/tmp/fd4.json'],cwd='/home/claude/tools',capture_output=True,text=True).stdout.strip().splitlines()[-1])
for rnd in range(30):
  dl=dang(d); print('round',rnd,len(dl))
  if not dl: break
  prog=False
  for it in dl:
    e=next((e for e in d if e.get('pcb_trace_id')==it['t']),None)
    if not e: continue
    R=e['route']; idx=0 if it['end']=='start' else len(R)-1
    b=R[idx]
    vids={v['pcb_via_id'] for v in d if v['type']=='pcb_via' and math.hypot(v['x']-b['x'],v['y']-b['y'])<1e-4}
    ne=dict(e); ne['route']=R[1:] if idx==0 else R[:-1]
    trial=[x for x in d if x is not e and x.get('pcb_via_id') not in vids]+([ne] if len(ne['route'])>=2 else [])
    if splits(trial)==0: d=trial; prog=True; print(' trimmed',it['t'],'vias',len(vids))
    else: print(' keep',it['t'])
  if not prog: break
json.dump(d,open(sys.argv[2],'w')); print('splits',splits(d),'dangling',dang(d))
