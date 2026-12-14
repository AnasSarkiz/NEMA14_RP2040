import sys,json,math,copy; sys.path.insert(0,'/home/claude/scripts')
from conn import *
d=load('/home/claude/work/stage3.json')
bn,kn,bad=summary(d,False)
# drop pad-less fragments of split nets
drop_tr=set();drop_v=set()
for n,v in bn.items():
  if len(v)<2: continue
  for c in v:
    if not any(i['kind'] in('pcb_smtpad','pcb_plated_hole') for i in c) and len(c)<60:
      for i in c:
        if i['kind']=='seg': drop_tr.add(i['el']['pcb_trace_id'])
        elif i['kind']=='pcb_via': drop_v.add(i['id'])
d=[e for e in d if not((e['type']=='pcb_trace' and e['pcb_trace_id'] in drop_tr) or (e['type']=='pcb_via' and e['pcb_via_id'] in drop_v))]
print('dropped fragments: traces',len(drop_tr),'vias',drop_v)
gk=[k for k,nm in kn.items() if nm=='GND'][0]
src,pc,cid,sp,pp,net=maps(d)
GNDPADS=[('C_IO10','pin2'),('R_REF_L','pin2'),('R_STATUS_PD_R','pin2'),('R_BUZZER_PD','pin2'),('R_USB_SENSE_L','pin2')]
VIA_OD,VIA_HD,TW=0.45,0.3,0.25
new=[]
for comp,pin in GNDPADS:
  its,_=items(d)
  pad=[i for i in its if i['comp']==comp and i['el'].get('port_hints',[''])[0]==pin][0]
  px,py=pad['el']['x'],pad['el']['y']
  best=None
  for r in [x*0.05 for x in range(8,26)]:
    for k in range(48):
      a=2*math.pi*k/48; vx,vy=px+r*math.cos(a),py+r*math.sin(a)
      if not(-15.2<vx<15.2 and -15.2<vy<15.2): continue
      via=('circle',vx,vy,VIA_OD/2,ALL); tr=('seg',px,py,vx,vy,TW/2,('top',))
      ok=True
      for o in its:
        if o is pad: 
          if dist(via,o['shape'])<0.1: ok=False;break
          continue
        c=0.25 if o['kind']=='pcb_hole' else 0.15
        if o['net']==gk and o['kind']!='pcb_smtpad': continue
        if o['net']==gk and o['kind']=='pcb_smtpad':
          if near(bbox(via),o['bb'],0.1) and dist(via,o['shape'])<0.1: ok=False;break
          continue
        for s in (via,tr):
          if near(bbox(s),o['bb'],c) and share(s,o['shape']) and dist(s,o['shape'])<c: ok=False;break
        if not ok: break
      if ok: best=(r,vx,vy);break
    if best: break
  print(comp,pin,'via at',best and (round(best[1],3),round(best[2],3)),'r',best and round(best[0],2))
  if not best: continue
  _,vx,vy=best
  vid=f'usb_sym_gnd_via_{comp}'
  d.append({'type':'pcb_via','pcb_via_id':vid,'x':vx,'y':vy,'outer_diameter':VIA_OD,'hole_diameter':VIA_HD,'layers':list(ALL),'topmost_drill_layer':'top','bottommost_drill_layer':'bottom','through_hole':True,'tented_on_top':True,'tented_on_bottom':True,'source_net_id':[e['source_net_id'] for e in d if e['type']=='source_net' and e['name']=='GND'][0],'subcircuit_connectivity_map_key':gk,'subcircuit_id':'subcircuit_source_group_0'})
  d.append({'type':'pcb_trace','pcb_trace_id':f'usb_sym_gnd_trace_{comp}','route':[{'route_type':'wire','x':px,'y':py,'layer':'top','width':TW,'start_pcb_port_id':pad['el']['pcb_port_id']},{'route_type':'wire','x':vx,'y':vy,'layer':'top','width':TW}],'pcb_port_ids':[pad['el']['pcb_port_id']],'source_net_id':[e['source_net_id'] for e in d if e['type']=='source_net' and e['name']=='GND'][0],'subcircuit_connectivity_map_key':gk,'subcircuit_id':'subcircuit_source_group_0'})
json.dump(d,open('/home/claude/work/stage4.json','w'))
