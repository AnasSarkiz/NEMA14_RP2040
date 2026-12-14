import sys,json,time; sys.path.insert(0,'/home/claude/scripts')
from search import *
d=load(sys.argv[1])
for n,partners in [('R_PG',[(2.8,7.0),(-14.6,8.7)]),('R_BUZZER_PD',[(-4.3,4.2)])]:
  best,nc=search(d,n,(-15.6,-15.6,15.6,15.6),step=0.25,partners=partners,max_out=8)
  print(n,nc); [print('  ',b) for b in best]
