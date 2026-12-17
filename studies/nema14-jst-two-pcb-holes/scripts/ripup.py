import os,sys,json; os.environ.setdefault('RES','0.025'); sys.path.insert(0,'/home/claude/scripts'); sys.path.insert(0,'/home/claude/rr')
from conn import *
import rr, numpy as np
# Route a net ignoring (and then ripping) reroute traces created this session.
inp,outp,netname,w,tag=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),sys.argv[5]
PFX=tuple(os.environ.get('PFX','o_,n_,p_,u_,y_,z_,w_,v_,t_,q_,m_,s_,r_').split(','))
d=load(inp)
if os.environ.get('NOVIP'):
  _its,_=items(d); _pm=np.zeros((rr.H,rr.W),np.uint8)
  for _i in _its:
    if _i['kind']=='pcb_smtpad': rr.draw(_pm,_i['shape'],1)
  rr.VIA_BLOCK=rr.edt_mm(_pm>0)<0.22
sn=next(e for e in d if e['type']=='source_net' and e['name']==netname); key=sn['subcircuit_connectivity_map_key']
st=next((e['source_trace_id'] for e in d if e['type']=='pcb_trace' and e.get('subcircuit_connectivity_map_key')==key and e.get('source_trace_id')),None)
ign=set()
IGN=[x for x in os.environ.get('IGN_NETS','').split(',') if x]
ignkeys={e['subcircuit_connectivity_map_key'] for e in d if e['type']=='source_net' and e['name'] in IGN}
for e in d:
  i=e.get('pcb_trace_id') or e.get('pcb_via_id')
  if not i or e.get('subcircuit_connectivity_map_key')==key or i.startswith('h_'): continue
  if (IGN and e.get('subcircuit_connectivity_map_key') in ignkeys) or (not IGN and i.startswith(PFX)): ign.add(i)
bn,_=components(d); comps=sorted(bn[key],key=len); print('pieces',[len(c) for c in comps])
p=rr.route_net(d,key,w,comps[0],comps[1:],ignore=ign)
if not p: print('FAIL'); sys.exit(1)
n=0; segs=[[p[0]]]; new=[]
for q in p[1:]:
  if q[2]!=segs[-1][-1][2]:
    x,y=segs[-1][-1][0],segs[-1][-1][1]
    new.append({'type':'pcb_via','pcb_via_id':f'{tag}_v{n}','x':x,'y':y,'outer_diameter':0.45,'hole_diameter':0.3,'layers':['top','inner1','inner2','bottom'],'topmost_drill_layer':'top','bottommost_drill_layer':'bottom','through_hole':True,'tented_on_top':True,'tented_on_bottom':True,'source_net_id':sn['source_net_id'],'source_trace_id':st,'subcircuit_connectivity_map_key':key,'subcircuit_id':'subcircuit_source_group_0'}); n+=1
    segs.append([(x,y,q[2])])
  segs[-1].append(q)
for s in segs:
  if len(s)<2: continue
  new.append({'type':'pcb_trace','pcb_trace_id':f'{tag}_t{n}','source_trace_id':st,'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':key,'subcircuit_id':'subcircuit_source_group_0','route':[{'route_type':'wire','x':x,'y':y,'layer':L,'width':w} for x,y,L in s]}); n+=1
# find conflicts with ignored items
newits,_=items(new+[e for e in d if e['type'] in('source_net','source_trace','source_port','pcb_port','source_component','pcb_component')])
newits=[i for i in newits if i['kind'] in('seg','pcb_via')]
allits,kn=items(d)
rip=set(); rnets=set()
for i in allits:
  rid=i['id'][0] if i['kind']=='seg' else i['id']
  if rid not in ign: continue
  for j in newits:
    if dist(i['shape'],j['shape'])<rr.CLEAR-0.005: rip.add(rid); rnets.add(kn.get(i['net'])); break
d=[e for e in d if (e.get('pcb_trace_id') or e.get('pcb_via_id')) not in rip]+new
json.dump(d,open(outp,'w'))
print('RIPPED',','.join(sorted(x for x in rnets if x)))
summary(d)
