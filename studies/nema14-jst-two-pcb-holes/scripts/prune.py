import sys,json,math; sys.path.insert(0,'/home/claude/scripts')
from conn import *
def prune(d,protect_prefix=('usb_sym_',),nets=None,win=None,max_iter=2,max_len=2.0):
  removed=0;it_=0
  while it_<max_iter:
    it_+=1
    its,kn=items(d)
    segs=[i for i in its if i['kind']=='seg']
    bynet={}
    for i in its:
      if i['kind']!='pcb_hole': bynet.setdefault(i['net'],[]).append(i)
    dead=set()
    for s in segs:
      if str(s['el']['pcb_trace_id']).startswith(protect_prefix): continue
      if nets is not None and s['net'] not in nets: continue
      sh=s['shape']
      if math.hypot(sh[3]-sh[1],sh[4]-sh[2])>max_len: continue
      if win and not any(win[0]<=x<=win[2] and win[1]<=y<=win[3] for x,y in ((sh[1],sh[2]),(sh[3],sh[4]))): continue
      for (x,y) in ((sh[1],sh[2]),(sh[3],sh[4])):
        pt=('circle',x,y,0.0005,sh[6]); hit=False
        for j in bynet.get(s['net'],[]):
          if j is s: continue
          if near(bbox(pt),j['bb'],0.002) and share(pt,j['shape']) and dist(pt,j['shape'])<=0.002: hit=True;break
        if not hit: dead.add(s['id']);break
    if not dead: break
    removed+=len(dead)
    out=[]
    for e in d:
      if e['type']=='pcb_trace':
        idx={i for (tid,i) in dead if tid==e['pcb_trace_id']}
        if idx:
          r=e['route'];pieces=[];cur=[r[0]]
          for i in range(len(r)-1):
            if i in idx:
              if len(cur)>1: pieces.append(cur)
              cur=[r[i+1]]
            else: cur.append(r[i+1])
          if len(cur)>1: pieces.append(cur)
          for k,p in enumerate(pieces):
            n=dict(e); n['pcb_trace_id']=f"{e['pcb_trace_id']}_p{k}"; n['route']=p
            n['pcb_port_ids']=[q.get(kk) for q in p for kk in('start_pcb_port_id','end_pcb_port_id') if q.get(kk)]
            out.append(n)
          continue
      out.append(e)
    d=out
  return d,removed
if __name__=='__main__':
  d=load(sys.argv[1]); bn,kn,bad=summary(d,False)
  nets={n for n,v in bn.items() if len(v)>1}
  d,r=prune(d,nets=nets,win=(1.0,3.0,15.7,15.7)); print('pruned segments',r)
  # remove vias that now connect to nothing on their net except pour? keep.
  json.dump(d,open(sys.argv[2],'w')); summary(d)
