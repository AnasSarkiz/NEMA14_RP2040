import sys,json,math; sys.path.insert(0,'/home/claude/scripts')
from conn import *
ALTS=3
INFL=0.10
WID={'A_MINUS':0.45,'DATA_VBUS':0.45,'V3V3':0.25,'USB_DP':0.17,'USB_DM':0.17}
def build(path,out,bounds=None,only=None,margin=0.19):
  d=load(path); bn,kn,bad=summary(d,False)
  rk={v:k for k,v in kn.items()}
  conns=[];pts_all=[]
  def free_ends(c):
    out=[]
    for i in c:
      if i['kind']!='seg': continue
      s=i['shape']
      for (x,y) in ((s[1],s[2]),(s[3],s[4])):
        pt=('circle',x,y,0.0005,s[6]); hit=False
        for j in c:
          if j is i: continue
          if near(bbox(pt),j['bb'],0.002) and share(pt,j['shape']) and dist(pt,j['shape'])<=0.002: hit=True;break
        if not hit: out.append(dict(x=x,y=y,layer=s[6][0],_free=True))
    return out
  def rep_points(c):
    pts=[]
    for i in c:
      s=i['shape']
      if i['kind']=='pcb_smtpad': pts.append(dict(x=i['el']['x'] if 'x' in i['el'] else sum(p[0] for p in s[1])/len(s[1]),y=i['el']['y'] if 'y' in i['el'] else sum(p[1] for p in s[1])/len(s[1]),layer=i['el']['layer'],pcb_port_id=i['el'].get('pcb_port_id'),_pad=True))
      elif i['kind'] in('pcb_via','pcb_plated_hole'): pts.append(dict(x=i['el']['x'],y=i['el']['y'],layers=list(ALL)))
      elif i['kind']=='seg': pts+= [dict(x=s[1],y=s[2],layer=s[6][0]),dict(x=s[3],y=s[4],layer=s[6][0])]
    return pts
  for n,v in bn.items():
    if len(v)<2: continue
    name=kn[n]
    if only and name not in only: continue
    if name=='GND': continue
    v=sorted(v,key=len,reverse=True); main=v[0]; mp=free_ends(main)+[p for p in rep_points(main) if p.get('_pad') or 'layers' in p]
    if bounds: mp=[p for p in mp if bounds[0]<=p['x']<=bounds[2] and bounds[1]<=p['y']<=bounds[3]]
    for k,c in enumerate(v[1:]):
      sp_=rep_points(c)
      fe=free_ends(c)
      pads=[p for p in sp_ if p.get('_pad')]
      cand=fe+pads+[p for p in sp_ if 'layers' in p] or sp_
      pairs=sorted(((math.hypot(a['x']-b['x'],a['y']-b['y']),ia,ib) for ia,a in enumerate(cand) for ib,b in enumerate(mp)),key=lambda z:z[0])
      chosen=[];ua=set();ub=set()
      for dd,ia,ib in pairs:
        if len(chosen)>=ALTS: break
        if chosen and dd>min(pairs[0][0]*1.5+1.0,pairs[0][0]+3.0): break
        if chosen and (ia in ua and ib in ub): continue
        chosen.append((cand[ia],mp[ib])); ua.add(ia); ub.add(ib)
      for ai,(a,b) in enumerate(chosen):
        P=[{k2:v2 for k2,v2 in p.items() if not k2.startswith('_') and v2 is not None} for p in (a,b)]
        cn=f"{name}__{k}" + (f"~a{ai}" if ai else "")
        conns.append(dict(name=cn,netConnectionName=name,rootConnectionName=name,nominalTraceWidth=WID.get(name,0.16),pointsToConnect=P))
        pts_all+=P
  its,_=items(d)
  if bounds is None:
    xs=[p['x'] for p in pts_all];ys=[p['y'] for p in pts_all]
    bounds=(max(-15.7,min(xs)-2),max(-15.7,min(ys)-2),min(15.7,max(xs)+2),min(15.7,max(ys)+2))
  obs=[]
  def inb(bb): return not(bb[2]<bounds[0]-1 or bb[0]>bounds[2]+1 or bb[3]<bounds[1]-1 or bb[1]>bounds[3]+1)
  for i in its:
    if not inb(i['bb']): continue
    s=i['shape'];L=list(layers(s)); nm=kn.get(i['net'],i['net']) if i['net'] else None
    ct=[nm] if nm and not str(nm).startswith('__NPTH') else []
    ct+= [c['name'] for c in conns if c['netConnectionName']==nm]
    base=dict(type='rect',layers=L,connectedTo=ct)
    if i['kind']=='pcb_hole': base['isNonPlatedHole']=True
    if s[0]=='seg':
      x1,y1,x2,y2,r=s[1],s[2],s[3],s[4],s[5]; Ls=math.hypot(x2-x1,y2-y1); n=max(1,int(math.ceil(Ls/(0.08 if abs(x2-x1)>1e-6 and abs(y2-y1)>1e-6 else 1e9))))
      for j in range(n):
        ax,ay=x1+(x2-x1)*j/n,y1+(y2-y1)*j/n; bx,by=x1+(x2-x1)*(j+1)/n,y1+(y2-y1)*(j+1)/n
        obs.append(dict(base,center=dict(x=(ax+bx)/2,y=(ay+by)/2),width=abs(bx-ax)+2*r,height=abs(by-ay)+2*r))
    else:
      bb=i['bb']; o=dict(base,center=dict(x=(bb[0]+bb[2])/2,y=(bb[1]+bb[3])/2),width=bb[2]-bb[0],height=bb[3]-bb[1])
      if s[0]=='circle': o['shape']='circle'
      obs.append(o)
  srj=dict(layerCount=4,minTraceWidth=0.16,nominalTraceWidth=0.16,minViaHoleDiameter=0.3,minViaPadDiameter=0.45,min_via_hole_diameter=0.3,min_via_pad_diameter=0.45,
    defaultObstacleMargin=margin,minTraceToPadEdgeClearance=margin,minTraceToHoleEdgeClearance=0.25,minBoardEdgeClearance=0.3,minViaEdgeToPadEdgeClearance=margin,minPadEdgeToPadEdgeClearance=margin,
    allowViaInPad=False,obstacles=[dict(o,width=o['width']+INFL,height=o['height']+INFL) for o in obs],connections=conns,bounds=dict(minX=bounds[0],minY=bounds[1],maxX=bounds[2],maxY=bounds[3]),
    outline=[dict(x=-15.7,y=-15.7),dict(x=15.7,y=-15.7),dict(x=15.7,y=15.7),dict(x=-15.7,y=15.7)])
  json.dump(srj,open(out,'w'))
  print('connections',len(conns),'obstacles',len(obs),'bounds',[round(b,2) for b in bounds])
  for c in conns: print('  ',c['name'],c['nominalTraceWidth'],[(round(p['x'],2),round(p['y'],2),p.get('layer') or 'multi') for p in c['pointsToConnect']])
  return srj
if __name__=='__main__':
  build(sys.argv[1],sys.argv[2])
