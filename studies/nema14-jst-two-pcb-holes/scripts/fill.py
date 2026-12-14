import sys,json,math,copy,time; sys.path.insert(0,'/home/claude/scripts')
from gridroute import *
from srj import WID
src_path,out_path=sys.argv[1],sys.argv[2]
only=sys.argv[3].split(',') if len(sys.argv)>3 and sys.argv[3] else None
d=load(src_path)
def comp_points(c):
  pts=[]
  for i in c:
    s=i['shape']
    if i['kind']=='pcb_smtpad':
      x=i['el'].get('x',sum(p[0] for p in s[1])/len(s[1]) if s[0]=='poly' else 0); y=i['el'].get('y',sum(p[1] for p in s[1])/len(s[1]) if s[0]=='poly' else 0)
      pts.append(dict(x=x,y=y,layer=i['el']['layer']))
    elif i['kind'] in('pcb_via','pcb_plated_hole'): pts.append(dict(x=i['el']['x'],y=i['el']['y'],layers=LAY))
    elif i['kind']=='seg': pts+=[dict(x=s[1],y=s[2],layer=s[6][0]),dict(x=s[3],y=s[4],layer=s[6][0])]
  return pts
tag=0
for rnd in range(3):
  bn,kn,bad=summary(d,False)
  todo=[(n,v) for n,v in bn.items() if len(v)>1 and kn[n]!='GND' and (only is None or kn[n] in only)]
  if not todo: break
  for n,v in todo:
    bn,kn,_=summary(d,False); v=bn[n]
    if len(v)<2: continue
    name=kn[n]; w=WID.get(name,0.16)
    v=sorted(v,key=len,reverse=True); main=v[0]
    for c in v[1:]:
      A=comp_points(c); B=comp_points(main)
      pairs=sorted(((math.hypot(a['x']-b['x'],a['y']-b['y']),ia,ib) for ia,a in enumerate(A) for ib,b in enumerate(B)))[:40]
      done=False; tried=0
      for dd,ia,ib in pairs:
        if tried>=3: break
        a,b=A[ia],B[ib]; tried+=1
        for m,res in ((1.0,0.02),(1.5,0.04),(3.0,0.04),(5.0,0.05),(30,0.06)):
         win=(max(-15.6,min(a['x'],b['x'])-m),max(-15.6,min(a['y'],b['y'])-m),min(15.6,max(a['x'],b['x'])+m),min(15.6,max(a['y'],b['y'])+m))
         if done: break
         for ww in ([w] if w<=0.25 else [w,0.3,0.25]):
          t=time.time(); pts=route(d,name,a,b,ww,win,res=res)
          if not pts: continue
          tag+=1; els=to_elements(d,name,pts,ww,f'{name}_{tag}')
          d2=d+els; its,kn2=items(d2)
          new={i['id'] for i in its if (i['id'] if i['kind']!='seg' else i['id'][0]) in {e.get('pcb_via_id') or e.get('pcb_trace_id') for e in els}}
          vv=violations(its,clear=0.15,only=new)
          if vv: print('  ',name,'route had',len(vv),'violations, min',min(x[0] for x in vv)); continue
          d=d2; done=True
          print(name,'routed width',ww,'pts',len(pts),'vias',sum(1 for e in els if e['type']=='pcb_via'),f'{time.time()-t:.1f}s'); break
        if done: break
      if not done: print(name,'FAILED for a fragment of',len(c),'items')
json.dump(d,open(out_path,'w'))
summary(d)
