import sys,json,math,heapq; sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from conn import *
LAY=['top','inner1','inner2','bottom']
def dist_field(shape,X,Y):
  k=shape[0]
  def segd(x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1;L=dx*dx+dy*dy
    t=np.zeros_like(X) if L==0 else np.clip(((X-x1)*dx+(Y-y1)*dy)/L,0,1)
    return np.hypot(X-x1-t*dx,Y-y1-t*dy)
  if k=='circle': return np.hypot(X-shape[1],Y-shape[2])-shape[3]
  if k=='seg': return segd(*shape[1:5])-shape[5]
  if k=='pill':
    x1,y1,x2,y2,r=pill_seg(*shape[1:5]); return segd(x1,y1,x2,y2)-r
  if k=='poly':
    pts=shape[1]; n=len(pts); dd=np.full(X.shape,1e9)
    for i in range(n): dd=np.minimum(dd,segd(*pts[i],*pts[(i+1)%n]))
    # inside test
    ins=np.zeros(X.shape,bool)
    for i in range(n):
      (x1,y1),(x2,y2)=pts[i],pts[(i+1)%n]
      c=((y1>Y)!=(y2>Y)) & (X<(x2-x1)*(Y-y1)/((y2-y1) if y2!=y1 else 1e-15)+x1)
      ins^=c
    return np.where(ins,-dd,dd)
def route(d,net_name,pa,pb,width,win,res=0.04,clear=0.155,via_od=0.45,via_cost=1.2,allowed_layers=LAY,extra_block=()):
  its,kn=items(d); nk=[k for k,v in kn.items() if v==net_name][0]
  x0,y0,x1,y1=win; xs=np.arange(x0,x1+1e-9,res); ys=np.arange(y0,y1+1e-9,res); X,Y=np.meshgrid(xs,ys)
  free={L:np.ones(X.shape,bool) for L in LAY}; vfree=np.ones(X.shape,bool)
  for o in its+list(extra_block):
    if o['net']==nk: continue
    b=o['bb']
    if b[2]<x0-1 or b[0]>x1+1 or b[3]<y0-1 or b[1]>y1+1: continue
    df=dist_field(o['shape'],X,Y)
    c=0.255 if o['kind']=='pcb_hole' else clear
    for L in layers(o['shape']):
      free[L]&=df>=c+width/2
    vfree&=df>=c+via_od/2
  # board edge 0.3
  edge=np.minimum(np.minimum(X+15.7,15.7-X),np.minimum(Y+15.7,15.7-Y))
  for L in LAY: free[L]&=edge>=0.3+width/2
  vfree&=edge>=0.3+via_od/2
  for L in LAY:
    if L not in allowed_layers: free[L][:]=False
  # via also requires each layer free for via pad
  def idx(x,y): return int(round((y-y0)/res)),int(round((x-x0)/res))
  starts=[(idx(pa['x'],pa['y']),L) for L in (pa.get('layers') or [pa['layer']])]
  goals={(idx(pb['x'],pb['y']),L) for L in (pb.get('layers') or [pb['layer']])}
  # allow start/goal cells
  for (ij,L) in list(starts)+list(goals):
    i,j=ij; free[L][max(0,i-2):i+3,max(0,j-2):j+3]=True
  H,W=X.shape
  gx,gy=pb['x'],pb['y']
  def h(i,j): return math.hypot(x0+j*res-gx,y0+i*res-gy)
  pq=[];g={};prev={}
  for s in starts:
    if 0<=s[0][0]<H and 0<=s[0][1]<W: g[s]=0;heapq.heappush(pq,(h(*s[0]),s))
  nb=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
  found=None
  while pq:
    f,s=heapq.heappop(pq); (i,j),L=s; gs=g[s]
    if f-h(i,j)>gs+1e-9: continue
    if s in goals: found=s;break
    for di,dj in nb:
      ni,nj=i+di,j+dj
      if 0<=ni<H and 0<=nj<W and free[L][ni,nj]:
        ns=((ni,nj),L); c=gs+res*math.hypot(di,dj)
        if c<g.get(ns,1e9): g[ns]=c;prev[ns]=s;heapq.heappush(pq,(c+h(ni,nj),ns))
    if vfree[i,j] or s in starts:
      for L2 in LAY:
        if L2==L or not free[L2][i,j]: continue
        if not vfree[i,j]: continue
        ns=((i,j),L2); c=gs+via_cost
        if c<g.get(ns,1e9): g[ns]=c;prev[ns]=s;heapq.heappush(pq,(c+h(i,j),ns))
  if not found: return None
  path=[found]
  while path[-1] in prev: path.append(prev[path[-1]])
  path=path[::-1]
  pts=[(x0+p[0][1]*res,y0+p[0][0]*res,p[1]) for p in path]
  # simplify collinear
  out=[pts[0]]
  for k in range(1,len(pts)-1):
    a,b,c=out[-1],pts[k],pts[k+1]
    if a[2]==b[2]==c[2] and abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0]))<1e-9: continue
    out.append(b)
  out.append(pts[-1])
  # snap ends exactly
  out[0]=(pa['x'],pa['y'],out[0][2]); out[-1]=(pb['x'],pb['y'],out[-1][2])
  return out
def to_elements(d,net_name,pts,width,tag):
  sn=[e for e in d if e['type']=='source_net' and e['name']==net_name][0]
  els=[];cur=[]
  for k,(x,y,L) in enumerate(pts):
    if cur and cur[-1]['layer']!=L:
      if len(cur)>1: els.append(cur)
      els.append(('via',x,y)); cur=[]
    cur.append({'route_type':'wire','x':x,'y':y,'layer':L,'width':width})
  if len(cur)>1: els.append(cur)
  out=[];n=0
  for e in els:
    n+=1
    if isinstance(e,tuple):
      out.append({'type':'pcb_via','pcb_via_id':f'usb_sym_gvia_{tag}_{n}','x':e[1],'y':e[2],'outer_diameter':0.45,'hole_diameter':0.3,'layers':LAY,'topmost_drill_layer':'top','bottommost_drill_layer':'bottom','through_hole':True,'tented_on_top':True,'tented_on_bottom':True,'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'})
    else:
      out.append({'type':'pcb_trace','pcb_trace_id':f'usb_sym_gtr_{tag}_{n}','route':e,'pcb_port_ids':[],'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'})
  return out
