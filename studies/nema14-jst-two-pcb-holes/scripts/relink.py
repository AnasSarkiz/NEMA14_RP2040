import sys,json,math; sys.path.insert(0,'/home/claude/scripts')
from hand_edit import *
from geom import ALL
def relink(d,net,polyA,layerA,wA,topPts,wT,pads_nk,drop_ids,R=0.9,step=0.02,maxback=12,tag='rl'):
  """polyA: list of (x,y) ending at old via; find i (truncate polyA[:i+1]) and S such that via at S,
  seg polyA[i]->S on layerA, seg S->topPt on top all clear. pads_nk: pads of same net to keep hole off."""
  d0=drop(d,drop_ids); its,kn=items(d0); nk=[k for k,v in kn.items() if v==net][0]
  obst=[o for o in its if o['net']!=nk]
  samepads=[o for o in its if o['net']==nk and o['kind']=='pcb_smtpad']
  best=None
  for back in range(0,min(maxback,len(polyA)-1)+1):
    P=polyA[len(polyA)-1-back]
    n=int(R/step)
    for i in range(-n,n+1):
      for j in range(-n,n+1):
        x=P[0]+i*step;y=P[1]+j*step
        if math.hypot(x-P[0],y-P[1])>R: continue
        for tp in topPts:
          cost=back*0.05+math.hypot(x-P[0],y-P[1])+math.hypot(x-tp[0],y-tp[1])
          if best and cost>=best[0]: continue
          h=('circle',x,y,0.15,ALL)
          if any(near(bbox(h),o['bb'],0.02) and dist(h,o['shape'])<0.02 for o in samepads): continue
          shapes=[('circle',x,y,0.225,ALL),('seg',P[0],P[1],x,y,wA/2,(layerA,)),('seg',x,y,tp[0],tp[1],wT/2,('top',))]
          ok=True
          for o in obst:
            c=0.251 if o['kind']=='pcb_hole' else 0.151
            for s in shapes:
              if near(bbox(s),o['bb'],c) and share(s,o['shape']) and dist(s,o['shape'])<c: ok=False;break
            if not ok: break
          if ok: best=(cost,back,x,y,tp)
  return best
