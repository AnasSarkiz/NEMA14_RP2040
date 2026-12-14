import sys,json,math,time,copy; sys.path.insert(0,'/home/claude/scripts')
from gridroute import *
from srj import WID
W2=(2.0,5.6,11.0,10.5)
def _inW2(e):
  if e['type']=='pcb_via': return W2[0]<=e['x']<=W2[2] and W2[1]<=e['y']<=W2[3]
  if e['type']=='pcb_trace': return all(W2[0]<=p['x']<=W2[2] and W2[1]<=p['y']<=W2[3] for p in e['route'])
  return False
SOFT0=lambda e:(e.get('pcb_trace_id') or e.get('pcb_via_id') or '').startswith(('usb_sym_rt','usb_sym_rvia','usb_sym_gtr','usb_sym_gvia','usb_sym_fvia','usb_sym_ftr'))
SOFT=lambda e: SOFT0(e) or (e['type'] in('pcb_trace','pcb_via') and str(e.get('pcb_trace_id') or e.get('pcb_via_id')).startswith('compact_routed') and _inW2(e))
def comp_points(c):
  pts=[]
  for i in c:
    s=i['shape']
    if i['kind']=='pcb_smtpad' and 'x' in i['el']: pts.append(dict(x=i['el']['x'],y=i['el']['y'],layer=i['el']['layer']))
    elif i['kind'] in('pcb_via','pcb_plated_hole'): pts.append(dict(x=i['el']['x'],y=i['el']['y'],layers=LAY))
    elif i['kind']=='seg': pts+=[dict(x=s[1],y=s[2],layer=s[6][0]),dict(x=s[3],y=s[4],layer=s[6][0])]
  return pts
PRI=['LED_B','USB_DM','DATA_CC1','VREF','DATA_CC2','DATA_VBUS','V3V3','STEP','TEMP_SCL','TEMP_SDA','LED_B','PD_GOOD','ENABLE_N','LED_R','VREF','I_B_RAW','DATA_PRESENT','BUZZER_SINK','BUZZER_GATE','A_MINUS']
NETNAME={}
def pr(n): return PRI.index(n) if n in PRI else 50
def rippable(e,name):
  return SOFT(e) and pr(NETNAME.get(e.get('subcircuit_connectivity_map_key'),''))>pr(name)
def try_route(d,name,A,B,w,soft_ok):
  base=[e for e in d if not(soft_ok and rippable(e,name))]
  pairs=sorted(((math.hypot(a['x']-b['x'],a['y']-b['y']),ia,ib) for ia,a in enumerate(A) for ib,b in enumerate(B)))[:3]
  for dd,ia,ib in pairs:
    a,b=A[ia],B[ib]
    for m,res in ((1.0,0.02),(2.5,0.04),(6.0,0.05)) + (((30,0.06),) if dd>4 else ()):
      win=(max(-15.6,min(a['x'],b['x'])-m),max(-15.6,min(a['y'],b['y'])-m),min(15.6,max(a['x'],b['x'])+m),min(15.6,max(a['y'],b['y'])+m))
      pts=route(base,name,a,b,w,win,res=res)
      if pts: return pts
  return None
def main(src,out,rounds=12):
  d=load(src); tag=0
  NETNAME.update({e['subcircuit_connectivity_map_key']:e['name'] for e in d if e['type']=='source_net'})
  for rnd in range(rounds):
    bn,kn,_=summary(d,False)
    todo=sorted([(n,v) for n,v in bn.items() if len(v)>1 and kn[n]!='GND'],key=lambda t:pr(kn[t[0]]))
    print('round',rnd,'split',[kn[n] for n,_ in todo])
    if not todo: break
    for n,_ in todo:
      bn,kn,_=summary(d,False); v=bn.get(n)
      if not v or len(v)<2: continue
      name=kn[n]; w=WID.get(name,0.16)
      if name in('A_MINUS','DATA_VBUS'): w=0.3
      v=sorted(v,key=len,reverse=True)
      A=comp_points(v[1]); B=comp_points(v[0])
      pts=try_route(d,name,A,B,w,False); soft=False
      if not pts: pts=try_route(d,name,A,B,w,True); soft=True
      if not pts: print('  ',name,'no path even with rip-up'); continue
      tag+=1; els=to_elements(d,name,pts,w,f'rr{rnd}_{tag}')
      d2=d+els; its,kn2=items(d2); ids={e.get('pcb_via_id') or e.get('pcb_trace_id') for e in els}
      new={i['id'] for i in its if (i['id'] if i['kind']!='seg' else i['id'][0]) in ids}
      vv=violations(its,clear=0.15,only=new)
      rip=set();hard=False
      for dd,a,b in vv:
        o=b if a['id'] in new else a
        e=o['el']
        if rippable(e,name): rip.add(e.get('pcb_trace_id') or e.get('pcb_via_id'))
        else: hard=True
      if hard: print('  ',name,'path collides with fixed copper'); continue
      d=[e for e in d2 if (e.get('pcb_trace_id') or e.get('pcb_via_id')) not in rip]
      print('  ',name,'routed', 'with rip-up of %d items'%len(rip) if soft else '', 'vias',sum(1 for e in els if e['type']=='pcb_via'))
      json.dump(d,open(out,'w'))
  json.dump(d,open(out,'w')); summary(d)
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
