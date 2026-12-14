import sys,json,copy,math; sys.path.insert(0,'/home/claude/scripts')
from conn import *
d=load('/home/claude/work/stage2.json'); R=json.load(open('/home/claude/work/rip.json'))
src,pc,cid,sp,pp,net=maps(d)
DX=-1.0
jd_ports={p for p,e in pp.items() if pc.get(e['pcb_component_id'])=='J_DATA'}
tr={t['pcb_trace_id']:t for t in d if t['type']=='pcb_trace'}
translate=[];rip_whole=[]
for tid in R['att']:
  t=tr[tid]; ends=[q.get(k) for q in t['route'] for k in('start_pcb_port_id','end_pcb_port_id') if q.get(k)]
  if len(ends)>=2 and all(e in jd_ports for e in ends): translate.append(tid)
  else: rip_whole.append(tid)
for tid in translate:
  for q in tr[tid]['route']: q['x']+=DX
print('translated',translate)
rip_segs={};rip_vias=set()
for k,idj in R['rip']:
  idv=json.loads(idj)
  if k=='seg':
    if idv[0] in translate: continue
    rip_segs.setdefault(idv[0],set()).add(idv[1])
  else: rip_vias.add(idv)
vias={v['pcb_via_id']:v for v in d if v['type']=='pcb_via'}
# segments touching ripped vias
for vid in rip_vias:
  v=vias[vid]
  for t in tr.values():
    for i,(a,b) in enumerate(zip(t['route'],t['route'][1:])):
      for p in (a,b):
        if math.hypot(p['x']-v['x'],p['y']-v['y'])<=v['outer_diameter']/2+1e-3: rip_segs.setdefault(t['pcb_trace_id'],set()).add(i)
for tid in rip_whole: rip_segs[tid]=set(range(len(tr[tid]['route'])-1))
# rebuild traces
out=[];cut_points=[];removed_len=0
for e in d:
  if e['type']=='pcb_via' and e['pcb_via_id'] in rip_vias: continue
  if e['type']=='pcb_trace' and e['pcb_trace_id'] in rip_segs:
    r=e['route'];bad=rip_segs[e['pcb_trace_id']]
    pieces=[];cur=[r[0]]
    for i in range(len(r)-1):
      if i in bad:
        removed_len+=math.hypot(r[i+1]['x']-r[i]['x'],r[i+1]['y']-r[i]['y'])
        if len(cur)>1: pieces.append(cur)
        cur=[r[i+1]]
      else: cur.append(r[i+1])
    if len(cur)>1: pieces.append(cur)
    for j,pc_ in enumerate(pieces):
      n=copy.deepcopy(e); n['pcb_trace_id']=f"{e['pcb_trace_id']}_keep{j}"; n['route']=copy.deepcopy(pc_)
      ports=[q.get(k) for q in n['route'] for k in('start_pcb_port_id','end_pcb_port_id') if q.get(k)]
      n['pcb_port_ids']=ports
      out.append(n)
    continue
  out.append(e)
print('ripped traces',len(rip_segs),'vias',len(rip_vias),'removed length',round(removed_len,2),'mm')
json.dump(out,open('/home/claude/work/stage3.json','w'))
json.dump({'rip_vias':sorted(rip_vias),'rip_traces':sorted(rip_segs),'translated':translate},open('/home/claude/work/rip-detail.json','w'))
bn,kn,bad=summary(out)
