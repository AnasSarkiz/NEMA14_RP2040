import json,math
def load(p): return json.load(open(p))
def maps(d):
  src={e['source_component_id']:e['name'] for e in d if e['type']=='source_component'}
  pc={e['pcb_component_id']:src[e['source_component_id']] for e in d if e['type']=='pcb_component'}
  cid={v:k for k,v in pc.items()}
  sp={e['source_port_id']:e for e in d if e['type']=='source_port'}
  pp={e['pcb_port_id']:e for e in d if e['type']=='pcb_port'}
  net={e['source_net_id']:e['name'] for e in d if e['type']=='source_net'}
  return src,pc,cid,sp,pp,net
# shapes as ('poly',pts,layers) or ('circle',x,y,r,layers) or ('seg',x1,y1,x2,y2,halfwidth,layers)
def rect_pts(x,y,w,h): return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
ALL=('top','inner1','inner2','bottom')
def pad_shape(e):
  t=e['type']
  if t=='pcb_smtpad':
    L=(e['layer'],)
    if e['shape'] in('rect','rotated_rect'):
      w,h=e['width'],e['height']
      if e['shape']=='rotated_rect':
        a=math.radians(e.get('ccw_rotation',0));c,s=math.cos(a),math.sin(a)
        pts=[(e['x']+px*c-py*s,e['y']+px*s+py*c) for px,py in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
        return ('poly',pts,L)
      return ('poly',rect_pts(e['x'],e['y'],w,h),L)
    if e['shape']=='circle': return ('circle',e['x'],e['y'],e['radius'],L)
    if e['shape']=='polygon': return ('poly',[(p['x'],p['y']) for p in e['points']],L)
    if e['shape']=='pill': 
      w,h=e['width'],e['height']; return ('pill',e['x'],e['y'],w,h,L)
    if e['shape']=='rotated_pill':
      w,h=e['width'],e['height']; rot=e.get('ccw_rotation',0)%180
      if abs(rot-90)<1e-6: w,h=h,w
      elif abs(rot)>1e-6:
        a=math.radians(rot); r=min(w,h)/2; L2=max(w,h)/2-r
        ux,uy=(math.cos(a),math.sin(a)) if w>=h else (-math.sin(a),math.cos(a))
        return ('seg',e['x']-ux*L2,e['y']-uy*L2,e['x']+ux*L2,e['y']+uy*L2,r,L)
      return ('pill',e['x'],e['y'],w,h,L)
  if t=='pcb_plated_hole':
    if e['shape']=='circle': return ('circle',e['x'],e['y'],e['outer_diameter']/2,ALL)
    if e['shape'] in('pill','oval'):return ('pill',e['x'],e['y'],e['outer_width'],e['outer_height'],ALL)
    if e['shape']=='circular_hole_with_rect_pad': return ('poly',rect_pts(e['x'],e['y'],e['rect_pad_width'],e['rect_pad_height']),ALL)
  if t=='pcb_via': return ('circle',e['x'],e['y'],e['outer_diameter']/2,ALL)
  if t=='pcb_hole':
    dd=e.get('hole_diameter') or e.get('hole_width'); return ('circle',e['x'],e['y'],dd/2,ALL)
  return None
def pill_seg(x,y,w,h):
  if w>=h: r=h/2; return (x-(w/2-r),y,x+(w/2-r),y,r)
  r=w/2; return (x,y-(h/2-r),x,y+(h/2-r),r)
def ps_dist(px,py,ax,ay,bx,by):
  dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
  t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
  return math.hypot(px-ax-t*dx,py-ay-t*dy)
def ss_dist(a,b,c,d_):
  def inter(p1,p2,p3,p4):
    def o(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    d1,d2,d3,d4=o(p3,p4,p1),o(p3,p4,p2),o(p1,p2,p3),o(p1,p2,p4)
    return d1*d2<0 and d3*d4<0
  if inter(a,b,c,d_): return 0.0
  return min(ps_dist(*a,*c,*d_),ps_dist(*b,*c,*d_),ps_dist(*c,*a,*b),ps_dist(*d_,*a,*b))
def pip(px,py,pts):
  ins=False;n=len(pts)
  for i in range(n):
    x1,y1=pts[i];x2,y2=pts[(i+1)%n]
    if (y1>py)!=(y2>py) and px<(x2-x1)*(py-y1)/(y2-y1+1e-15)+x1: ins=not ins
  return ins
def to_core(s):
  """return list of (kind,geom,radius): kind 'seg' (a,b,r) or 'poly' (pts,0)"""
  k=s[0]
  if k=='circle': return [('seg',((s[1],s[2]),(s[1],s[2])),s[3])]
  if k=='pill': x1,y1,x2,y2,r=pill_seg(*s[1:5]); return [('seg',((x1,y1),(x2,y2)),r)]
  if k=='seg': return [('seg',((s[1],s[2]),(s[3],s[4])),s[5])]
  if k=='poly': return [('poly',s[1],0)]
def layers(s): return s[-1]
def dist(s1,s2):
  best=1e9
  for k1,g1,r1 in to_core(s1):
    for k2,g2,r2 in to_core(s2):
      if k1=='seg' and k2=='seg': dd=ss_dist(g1[0],g1[1],g2[0],g2[1])
      else:
        if k1=='seg': g1,g2,k1,k2=g2,g1,k2,k1
        pts=g1
        if k2=='seg':
          if pip(*g2[0],pts) or pip(*g2[1],pts): dd=0
          else: dd=min(ss_dist(g2[0],g2[1],pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts)))
        else:
          if pip(*g2[0],pts) or pip(*pts[0],g2): dd=0
          else: dd=min(ss_dist(pts[i],pts[(i+1)%len(pts)],g2[j],g2[(j+1)%len(g2)]) for i in range(len(pts)) for j in range(len(g2)))
      best=min(best,dd-r1-r2)
  return best
def bbox(s):
  k=s[0]
  if k=='circle': return (s[1]-s[3],s[2]-s[3],s[1]+s[3],s[2]+s[3])
  if k=='pill': return (s[1]-s[3]/2,s[2]-s[4]/2,s[1]+s[3]/2,s[2]+s[4]/2)
  if k=='seg': return (min(s[1],s[3])-s[5],min(s[2],s[4])-s[5],max(s[1],s[3])+s[5],max(s[2],s[4])+s[5])
  if k=='poly': xs=[p[0] for p in s[1]];ys=[p[1] for p in s[1]]; return (min(xs),min(ys),max(xs),max(ys))
def trace_segs(t):
  r=t['route'];out=[]
  for i,(a,b) in enumerate(zip(r,r[1:])):
    if a.get('route_type')=='wire' and b.get('route_type')=='wire' and a.get('layer')==b.get('layer'):
      out.append((i,('seg',a['x'],a['y'],b['x'],b['y'],a.get('width',0.15)/2,(a['layer'],))))
  return out
