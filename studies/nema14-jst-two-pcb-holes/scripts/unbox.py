import sys,json,math,copy; sys.path.insert(0,'/home/claude/scripts')
from conn import *
from srj import WID
d=load(sys.argv[1]); out=sys.argv[2]; want=sys.argv[3].split(',')
its,kn=items(d)
cuts=set()
for spec in want:
  comp,pin=spec.split('.')
  pad=[i for i in its if i['comp']==comp and i['el'].get('port_hints',[''])[0]==pin][0]
  name=kn[pad['net']]; w=WID.get(name,0.16); px,py=pad['el']['x'],pad['el']['y']
  cands=[]
  for r in [x*0.05 for x in range(9,30)]:
    for k in range(48):
      a=2*math.pi*k/48; vx,vy=px+r*math.cos(a),py+r*math.sin(a)
      if not(-15.2<vx<15.2 and -15.2<vy<15.2): continue
      via=('circle',vx,vy,0.225,ALL); tr=('seg',px,py,vx,vy,w/2,('top',)); blk=set(); hard=False
      for o in its:
        if o is pad:
          if dist(via,o['shape'])<0.1: hard=True;break
          continue
        if o['net']==pad['net'] and o['kind']!='pcb_smtpad': continue
        c=0.255 if o['kind']=='pcb_hole' else 0.155
        for s in (via,tr):
          if near(bbox(s),o['bb'],c) and share(s,o['shape']) and dist(s,o['shape'])<c:
            if o['kind']=='seg' and not str(o['id'][0]).startswith('usb_sym') and 'top' not in layers(o['shape']): blk.add(o['id'])
            else: hard=True
            break
        if hard: break
      if not hard: cands.append((len(blk),r,vx,vy,blk))
  cands.sort(key=lambda c:(c[0],c[1]))
  if not cands: print(spec,'no candidate'); continue
  n,r,vx,vy,blk=cands[0]
  print(spec,name,'site',(round(vx,3),round(vy,3)),'cuts',n,[ (kn.get([i for i in its if i['id']==b][0]['net']),b) for b in blk])
  cuts|=blk
  sn=[e for e in d if e['type']=='source_net' and e['name']==name][0]
  vid=f"usb_sym_fvia_{comp}_{pad['el']['pcb_port_id']}"
  d.append({'type':'pcb_via','pcb_via_id':vid,'x':vx,'y':vy,'outer_diameter':0.45,'hole_diameter':0.3,'layers':list(ALL),'topmost_drill_layer':'top','bottommost_drill_layer':'bottom','through_hole':True,'tented_on_top':True,'tented_on_bottom':True,'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'})
  d.append({'type':'pcb_trace','pcb_trace_id':vid.replace('fvia','ftr'),'route':[{'route_type':'wire','x':px,'y':py,'layer':'top','width':w,'start_pcb_port_id':pad['el']['pcb_port_id']},{'route_type':'wire','x':vx,'y':vy,'layer':'top','width':w}],'pcb_port_ids':[pad['el']['pcb_port_id']],'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'})
outd=[]
for e in d:
  if e['type']=='pcb_trace':
    idx={i for (tid,i) in cuts if tid==e['pcb_trace_id']}
    if idx:
      r=e['route'];pieces=[];cur=[r[0]]
      for i in range(len(r)-1):
        if i in idx:
          if len(cur)>1: pieces.append(cur)
          cur=[r[i+1]]
        else: cur.append(r[i+1])
      if len(cur)>1: pieces.append(cur)
      for k,p in enumerate(pieces):
        n_=copy.deepcopy(e); n_['pcb_trace_id']=f"{e['pcb_trace_id']}_u{k}"; n_['route']=p
        n_['pcb_port_ids']=[q.get(kk) for q in p for kk in('start_pcb_port_id','end_pcb_port_id') if q.get(kk)]
        outd.append(n_)
      continue
  outd.append(e)
json.dump(outd,open(out,'w'))
