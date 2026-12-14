import sys; sys.path.insert(0,'/home/claude/scripts')
TOL=0.001
from copper import *
from pour import Pour
def components(d,nets=None):
  its,kn=items(d)
  its=[i for i in its if i['kind']!='pcb_hole' and i['net'] is not None and (nets is None or i['net'] in nets)]
  par=list(range(len(its)))
  def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
  def u(a,b): par[f(a)]=f(b)
  bynet={}
  for k,i in enumerate(its): bynet.setdefault(i['net'],[]).append(k)
  P=[e for e in d if e['type']=='pcb_copper_pour']
  pours=[(Pour(p),p['subcircuit_connectivity_map_key'],p['layer']) for p in P]
  POUR={}
  for net,ks in bynet.items():
    for x in range(len(ks)):
      a=its[ks[x]]
      for y in range(x+1,len(ks)):
        b=its[ks[y]]
        if not near(a["bb"],b["bb"],TOL) or not share(a['shape'],b['shape']): continue
        if dist(a["shape"],b["shape"])<=TOL: u(ks[x],ks[y])
    for po,pk,pl in pours:
      if pk!=net: continue
      anchor=None
      for k in ks:
        a=its[k]
        if pl not in layers(a['shape']): continue
        s=a['shape']
        pts=[]
        if s[0] in('circle',): pts=[(s[1],s[2])]
        elif s[0]=='pill': pts=[(s[1],s[2])]
        elif s[0]=='seg': pts=[(s[1],s[2]),(s[3],s[4])]
        elif s[0]=='poly': pts=[tuple(map(float,s[1][0]))]
        if any(po.inside(*p) for p in pts):
          if anchor is None: anchor=k
          else: u(k,anchor)
      POUR[net]=anchor
  comps={}
  for k,i in enumerate(its): comps.setdefault((i['net'],f(k)),[]).append(i)
  bn={}
  for (net,root),v in comps.items(): bn.setdefault(net,[]).append(v)
  return bn,kn
def summary(d,show=True):
  bn,kn=components(d)
  bad={kn.get(n,n):len(v) for n,v in bn.items() if len(v)>1}
  if show: print('nets',len(bn),'split nets',len(bad),bad)
  return bn,kn,bad
