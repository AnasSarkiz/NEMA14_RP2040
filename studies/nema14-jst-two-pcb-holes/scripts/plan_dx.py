import sys,json,time; sys.path.insert(0,'/home/claude/scripts')
from search import *
DX=float(sys.argv[1]); XC=float(sys.argv[2])
d=load('/home/claude/work/index.circuit.json')
d=apply_moves(d,{'J_DATA':(DX,0)})
place(d,'C_IO10',XC,8.65,1)
place(d,'R_REF_L',XC,10.545,1)
place(d,'R_STATUS_PD_R',XC,12.485,1)
place(d,'R_USB_SENSE_L',XC,14.425,0)
place(d,'R_PG',100,100,0); place(d,'R_BUZZER_PD',110,100,0)
for n in ['C_IO10','R_REF_L','R_STATUS_PD_R','R_USB_SENSE_L','J_DATA']:
  rip,hard,kn,its=part_conflicts(d,n); print(n,'rip',len(rip),'hard',hard)
cy,lay=courtyards(d)
for a in ['C_IO10','R_REF_L','R_STATUS_PD_R','R_USB_SENSE_L','J_DATA']:
  for b,bb in cy.items():
    A=cy[a]
    if b!=a and lay[b]==lay[a] and not(A[2]<=bb[0] or bb[2]<=A[0] or A[3]<=bb[1] or bb[3]<=A[1]): print('overlap',a,b)
json.dump(d,open(f'/home/claude/work/dx{DX}-s1.json','w'))
t=time.time()
for n,partners,reg,step in [('R_BUZZER_PD',[(-4.3,4.2)],(-15.6,-15.6,15.6,15.6),0.25),('R_PG',[(2.8,7.0)],(-15.6,-15.6,15.6,15.6),0.25)]:
  best,nc=search(d,n,reg,step=step,partners=partners,max_out=6)
  print(n,nc,'cands',round(time.time()-t),'s'); [print('  ',b) for b in best]
