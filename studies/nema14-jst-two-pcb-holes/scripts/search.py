import sys,copy,math; sys.path.insert(0,'/home/claude/scripts')
from moves import *
BOARD=(-15.7,-15.7,15.7,15.7)
BOLTS=[(13,-13),(-13,13)]
BOSS_R=3.2
def part_conflicts(d,name,clear=0.15):
  its,kn=items(d); mine=[i for i in its if i['comp']==name]; ids={i['id'] for i in mine}
  v=violations(its,clear=clear,only=ids)
  rip=set();hard=[]
  for dd,a,b in v:
    o=b if a['id'] in ids else a
    if o['comp'] is None: rip.add((o['kind'],str(o['id'])))
    else: hard.append((o['comp'],dd))
  return rip,hard,kn,its
def search(d,name,region,step=0.1,rots=(0,1),partners=None,max_out=8,cy_gap=0.0):
  cy,lay=courtyards(d); base=copy.deepcopy(d)
  src,pc,cid,sp,pp,net=maps(d)
  comp=[e for e in d if e['type']=='pcb_component' and e['pcb_component_id']==cid[name]][0]
  cx,cyy=comp['center']['x'],comp['center']['y']; me=cy[name]
  hw0,hh0=(me[2]-me[0])/2,(me[3]-me[1])/2
  others=[(k,b) for k,b in cy.items() if k!=name and lay.get(k)==lay.get(name)]
  res=[]
  x0,y0,x1,y1=region
  for r in rots:
    hw,hh=(hh0,hw0) if r%2 else (hw0,hh0)
    nx=x0
    while nx<=x1+1e-9:
      ny=y0
      while ny<=y1+1e-9:
        A=(nx-hw,ny-hh,nx+hw,ny+hh)
        ok=A[0]>=BOARD[0]-0.0 and A[2]<=BOARD[2]+0.0 and A[1]>=BOARD[1] and A[3]<=BOARD[3]
        if ok:
          for k,b in others:
            if not(A[2]<=b[0]+cy_gap or b[2]<=A[0]+cy_gap or A[3]<=b[1]+cy_gap or b[3]<=A[1]+cy_gap): ok=False;break
        if ok:
          for hx,hy in BOLTS:
            qx=min(max(hx,A[0]),A[2]); qy=min(max(hy,A[1]),A[3])
            if math.hypot(qx-hx,qy-hy)<BOSS_R: ok=False;break
        if ok: res.append((r,round(nx,3),round(ny,3)))
        ny+=step
      nx+=step
  scored=[]
  for r,nx,ny in res:
    dd=place(copy.deepcopy(base),name,nx,ny,r)
    rip,hard,kn,its=part_conflicts(dd,name)
    if hard: continue
    dist_cost=0
    if partners:
      for (px,py) in partners: dist_cost+=math.hypot(nx-px,ny-py)
    scored.append((len(rip)+0.15*dist_cost,len(rip),r,nx,ny))
  scored.sort()
  return scored[:max_out],len(res)
