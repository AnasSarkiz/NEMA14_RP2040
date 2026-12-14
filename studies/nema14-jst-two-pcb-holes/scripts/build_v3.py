import sys,json; sys.path.insert(0,'/home/claude/scripts')
from search import *
DX=-1.0; XC=3.47
d=load('/home/claude/work/index.circuit.json')
from swap_rpg import swap
d=swap(d)
d=apply_moves(d,{'J_DATA':(DX,0)})
place(d,'C_IO10',XC,9.53,1)
place(d,'R_REF_L',XC,11.425,1)
place(d,'R_STATUS_PD_R',XC,13.37,1)
place(d,'R_BUZZER_PD',15.13,8.75,0)
place(d,'R_PG',15.13,10.72,1)
place(d,'R_USB_SENSE_L',15.13,12.69,0)
MOVED=['J_DATA','C_IO10','R_REF_L','R_STATUS_PD_R','R_USB_SENSE_L','R_BUZZER_PD','R_PG']
cy,lay=courtyards(d); bad=False
for a in MOVED:
  for b,bb in cy.items():
    A=cy[a]
    if b!=a and lay[b]==lay[a] and not(A[2]<=bb[0] or bb[2]<=A[0] or A[3]<=bb[1] or bb[3]<=A[1]): print('overlap',a,b);bad=True
  A=cy[a]
  if A[2]>15.7 or A[3]>15.7: print('courtyard off board',a,A)
its,kn=items(d); ids={i['id'] for i in its if i['comp'] in MOVED}
v=violations(its,clear=0.15,only=ids); rip=set();hard=[]
for dd,a,b in v:
  o=b if a['id'] in ids else a
  if o['comp'] is None: rip.add((o['kind'],json.dumps(o['id'])))
  elif o['comp'] not in MOVED: hard.append((a['comp'],b['comp'],dd))
print('hard',hard,'rip',len(rip))
src,pc,cid,sp,pp,net=maps(d)
mp={p for p,e in pp.items() if pc.get(e['pcb_component_id']) in MOVED}
att=sorted({e['pcb_trace_id'] for e in d if e['type']=='pcb_trace' and (any(q.get('start_pcb_port_id') in mp or q.get('end_pcb_port_id') in mp for q in e['route']) or set(e.get('pcb_port_ids') or [])&mp)})
json.dump(d,open('/home/claude/work/stage2.json','w'))
json.dump({'rip':sorted(rip),'att':att,'moved':MOVED},open('/home/claude/work/rip.json','w'))
