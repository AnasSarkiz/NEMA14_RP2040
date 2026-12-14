import sys,math; sys.path.insert(0,'/home/claude/scripts')
from geom import pip,ps_dist
class Pour:
  def __init__(s,P):
    s.P=P; b=P['brep_shape']
    s.rings=[[(v['x'],v['y']) for v in b['outer_ring']['vertices']]]+[[(v['x'],v['y']) for v in r['vertices']] for r in b['inner_rings']]
    s.bb=[(min(p[0] for p in r),min(p[1] for p in r),max(p[0] for p in r),max(p[1] for p in r)) for r in s.rings]
  def inside(s,x,y):
    if not pip(x,y,s.rings[0]): return False
    for r,b in zip(s.rings[1:],s.bb[1:]):
      if b[0]<=x<=b[2] and b[1]<=y<=b[3] and pip(x,y,r): return False
    return True
  def edge_dist(s,x,y,maxd=3):
    best=1e9
    for r,b in zip(s.rings,s.bb):
      if x<b[0]-maxd or x>b[2]+maxd or y<b[1]-maxd or y>b[3]+maxd: continue
      n=len(r)
      for i in range(n):
        a=r[i];c=r[(i+1)%n]
        if abs(a[0]-x)>maxd and abs(c[0]-x)>maxd: continue
        best=min(best,ps_dist(x,y,a[0],a[1],c[0],c[1]))
    return best
  def seg_min_dist(s,ax,ay,bx,by,maxd=3):
    # min distance between segment and pour boundary (approx: sample)
    L=math.hypot(bx-ax,by-ay); n=max(2,int(L/0.05)+1); best=1e9
    for i in range(n+1):
      t=i/n; best=min(best,s.edge_dist(ax+t*(bx-ax),ay+t*(by-ay),maxd))
    return best
