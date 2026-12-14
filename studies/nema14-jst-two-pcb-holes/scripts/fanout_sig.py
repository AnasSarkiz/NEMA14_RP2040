import sys,json,math; sys.path.insert(0,'/home/claude/scripts')
from conn import *
from srj import WID
d=load(sys.argv[1]); out=sys.argv[2]
bn,kn,bad=summary(d,False)
targets=[]
for n,v in bn.items():
  if len(v)<2 or kn[n]=='GND': continue
  for c in v:
    pads=[i for i in c if i['kind']=='pcb_smtpad']
    if len(c)==1 and pads: targets.append((kn[n],pads[0]))
pri={'R_STATUS_PD_R':0,'R_USB_SENSE_L':1}
targets.sort(key=lambda t:pri.get(t[1]['comp'],9))
print('single-pad fragments',[(t[0],t[1]['comp']) for t in targets])
placed=[]
for name,pad in targets:
  its,_=items(d); nk=pad['net']; w=WID.get(name,0.16)
  if 'x' not in pad['el'] or name in ('USB_DP','USB_DM'): print('skip',name,pad['comp']); continue
  px=pad['el']['x'];py=pad['el']['y']; best=None
  for r in [x*0.05 for x in range(9,40)]:
    for k in range(64):
      a=2*math.pi*k/64; vx,vy=px+r*math.cos(a),py+r*math.sin(a)
      if not(-15.2<vx<15.2 and -15.2<vy<15.2): continue
      via=('circle',vx,vy,0.225,ALL); tr=('seg',px,py,vx,vy,w/2,('top',)); ok=True
      for o in its:
        if o is pad:
          if dist(via,o['shape'])<0.1: ok=False;break
          continue
        if o['kind']=='pcb_smtpad' and near(bbox(via),o['bb'],0.155) and dist(via,o['shape'])<0.155: ok=False;break
        if o['net']==nk: continue
        c=0.255 if o['kind']=='pcb_hole' else 0.155
        for s in (via,tr):
          if near(bbox(s),o['bb'],c) and share(s,o['shape']) and dist(s,o['shape'])<c: ok=False;break
        if not ok: break
      if ok: best=(vx,vy,r);break
    if best: break
  print(name,pad['comp'],pad['el'].get('port_hints'),'->',best and (round(best[0],3),round(best[1],3),round(best[2],2)))
  if not best: continue
  sn=[e for e in d if e['type']=='source_net' and e['name']==name][0]
  vid=f"usb_sym_fvia_{pad['comp']}_{pad['el']['pcb_port_id']}"
  d.append({'type':'pcb_via','pcb_via_id':vid,'x':best[0],'y':best[1],'outer_diameter':0.45,'hole_diameter':0.3,'layers':list(ALL),'topmost_drill_layer':'top','bottommost_drill_layer':'bottom','through_hole':True,'tented_on_top':True,'tented_on_bottom':True,'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'})
  d.append({'type':'pcb_trace','pcb_trace_id':vid.replace('fvia','ftr'),'route':[{'route_type':'wire','x':px,'y':py,'layer':'top','width':w,'start_pcb_port_id':pad['el']['pcb_port_id']},{'route_type':'wire','x':best[0],'y':best[1],'layer':'top','width':w}],'pcb_port_ids':[pad['el']['pcb_port_id']],'source_net_id':sn['source_net_id'],'subcircuit_connectivity_map_key':sn['subcircuit_connectivity_map_key'],'subcircuit_id':'subcircuit_source_group_0'})
json.dump(d,open(out,'w'))
